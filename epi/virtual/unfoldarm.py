"""One allfx.py 3D raw reconstructed with the plugin's own slab unfold set to SENSE or GRAPPA (pulserver branch
claude/epi-grappa-unfold, ``EPI_UNFOLD``), at production coil compression (diagnostic driver).

python unfoldarm.py RUN_DIR REF.npz PROTOCOL OUT_PREFIX UNFOLD      UNFOLD in sense, grappa

Reconstructs RUN_DIR by ``EpiRecon(shot_motion=...)`` as allfx.py does for PROTOCOL, with
``pulserver.recon.handlers.epi.EPI_UNFOLD`` set to UNFOLD. ``bartorch.tools.grappa_kernel`` and ``bartorch.tools.grappa``
are timed where the plugin calls them, and so is every unit the plugin solves (``EpiRecon.image``), the
calibration maps (``epi_nlinv_estimate``) and the field estimate (``_field_from_pair``): ``TIMESPLIT`` lines; a GRAPPA arm whose slab was not filled (the plugin fills only a slab solved
without a shot-pose fit) is reported as such and exits 4. Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import harness as H  # noqa: E402
from bartorch import tools  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run, ref, protocol, prefix, unfold):
    p = allfx.PROTOCOLS[protocol]
    if os.environ.get("NOUNWARP"):                     # NOUNWARP: the images before the susceptibility unwarp
        E.undistorted = lambda image, *a, **k: image
        print("NOUNWARP: susceptibility unwarp skipped", flush=True)
    if os.environ.get("GKERNEL"):                      # GKERNEL "ny,nx": the plugin's EPI_GRAPPA_KERNEL; GLAMBDA its EPI_GRAPPA_LAMBDA
        E.EPI_GRAPPA_KERNEL = tuple(int(v) for v in os.environ["GKERNEL"].split(","))
    if os.environ.get("GLAMBDA"):
        E.EPI_GRAPPA_LAMBDA = float(os.environ["GLAMBDA"])
    print("EPI_GRAPPA_KERNEL", E.EPI_GRAPPA_KERNEL, "EPI_GRAPPA_LAMBDA", E.EPI_GRAPPA_LAMBDA, flush=True)
    if os.environ.get("EPIPHASEORDER"):                # EPIPHASEORDER: polynomial order of the odd/even phase fits (bartorch estimators)
        import functools
        from bartorch import tools as _t
        order = int(os.environ["EPIPHASEORDER"])
        _t.estimate_epi_phase = functools.partial(_t.estimate_epi_phase, polynomial_order=order)
        _t.estimate_epi_echo_phase = functools.partial(_t.estimate_epi_echo_phase, polynomial_order=order)
        print("EPIPHASEORDER", order, flush=True)
    if os.environ.get("NOPAIRTEMPLATE"):                # NOPAIRTEMPLATE: segmented 2D without the field-pair shot-phase template
        E.EpiRecon._pair_template = lambda self, data, volume: None   # (the pair's matrix differs from the scan's: pulserver reshapes it as the scan's)
        print("NOPAIRTEMPLATE", flush=True)
    if os.environ.get("PFFILL"):                       # PFFILL: the plugin's PARTIAL_FOURIER_FILL (zero, margosian, pocs, ...)
        E.PARTIAL_FOURIER_FILL = os.environ["PFFILL"]
        print("PARTIAL_FOURIER_FILL", E.PARTIAL_FOURIER_FILL, flush=True)
    if unfold != "default":                             # default: the installed plugin's own EPI_UNFOLD
        E.EPI_UNFOLD = unfold
    import logging
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    print("EPI_UNFOLD", E.EPI_UNFOLD, flush=True)

    if os.environ.get("T4EMU") == "1" and torch.cuda.is_available():
        # T4-class recon host: 16 GiB of device memory, 16 threads
        torch.cuda.set_per_process_memory_fraction(16 / 48)
        torch.set_num_threads(16)
        print("T4 emulation: 16 GiB device memory fraction, 16 threads", flush=True)
    stats = dict(fit_s=0.0, fits=0, apply_s=0.0, applies=0)
    fit, fill = tools.grappa_kernel, tools.grappa

    def timed_fit(*a, **k):
        t = time.perf_counter(); out = fit(*a, **k)
        stats["fit_s"] += time.perf_counter() - t; stats["fits"] += 1
        return out

    def timed_fill(*a, **k):
        t = time.perf_counter(); out = fill(*a, **k)
        import torch
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        stats["apply_s"] += time.perf_counter() - t; stats["applies"] += 1
        return out
    tools.grappa_kernel, tools.grappa = timed_fit, timed_fill
    if hasattr(tools, "slice_grappa"):                  # 2D multiband: split-slice GRAPPA fit / apply, same counters
        sfit, sfill = tools.slice_grappa_kernel, tools.slice_grappa

        def timed_sfit(*a, **k):
            t = time.perf_counter(); out = sfit(*a, **k)
            stats["fit_s"] += time.perf_counter() - t; stats["fits"] += 1
            return out

        def timed_sfill(*a, **k):
            t = time.perf_counter(); out = sfill(*a, **k)
            if torch.cuda.is_available():
                torch.cuda.synchronize()
            stats["apply_s"] += time.perf_counter() - t; stats["applies"] += 1
            return out
        tools.slice_grappa_kernel, tools.slice_grappa = timed_sfit, timed_sfill

    # timing split: every unit the plugin solves (EpiRecon.image, with its set/slice/repetition counters and k-space
    # shape), the calibration maps inside it (epi_nlinv_estimate) and the field estimate from the pair
    units, sync = [], (torch.cuda.synchronize if torch.cuda.is_available() else (lambda: None))
    image_fn, estimate_fn, field_fn = E.EpiRecon.image, E.epi_nlinv_estimate, E.EpiRecon._field_from_pair
    inner = dict(maps_s=0.0, field_s=0.0)

    def timed(fn, key):
        def wrapper(*a, **k):
            sync(); t = time.perf_counter(); out = fn(*a, **k); sync()
            inner[key] += time.perf_counter() - t
            return out
        return wrapper
    E.epi_nlinv_estimate = timed(estimate_fn, "maps_s")
    E.EpiRecon._field_from_pair = timed(field_fn, "field_s")

    def timed_image(self, kspace, shape, context, data):
        before = dict(inner); sync(); t = time.perf_counter()
        out = image_fn(self, kspace, shape, context, data)
        sync()
        c = data.counters
        units.append(dict(set=int(c.get("set", 0)), slice=int(c.get("slice", 0)), rep=int(c.get("repetition", 0)),
                          shape=list(np.shape(kspace)), s=round(time.perf_counter() - t, 3),
                          end=round(time.perf_counter() - T0, 3),     # wall clock at the unit's end, from the recon's start
                          maps_s=round(inner["maps_s"] - before["maps_s"], 3)))
        return out
    E.EpiRecon.image = timed_image

    if os.environ.get("DUMP"):
        # DUMP: a directory; the recon's intermediate maps saved there call by call (diagnostic): the N4 receive fields
        # (receive_field, body_coil_receive_field: input image and field), the coil maps (EpiRecon._maps), the
        # susceptibility field from the pair (susceptibility_field), the unwarp (undistorted: image, field, result),
        # the pair template (EpiRecon._pair_template) and the partial-Fourier fill (_partial_fourier_filled)
        dump_dir = os.environ["DUMP"]; os.makedirs(dump_dir, exist_ok=True)
        calls = {}

        def host(a):
            if isinstance(a, torch.Tensor):
                a = a.detach().cpu().numpy()
            return np.asarray(a) if isinstance(a, np.ndarray) else None

        def dumped(name, fn, method=False):
            def wrapper(*a, **k):
                out = fn(*a, **k)
                n = calls[name] = calls.get(name, 0) + 1
                args = a[1:] if method else a
                arrays = {f"arg{i}": host(v) for i, v in enumerate(args) if host(v) is not None}
                outs = out if isinstance(out, tuple) else (out,)
                arrays.update({f"out{i}": host(v) for i, v in enumerate(outs) if host(v) is not None})
                np.savez_compressed(os.path.join(dump_dir, f"{name}_{n:03d}.npz"), **arrays)
                return out
            return wrapper
        for nm in ("receive_field", "body_coil_receive_field", "susceptibility_field", "undistorted", "_partial_fourier_filled"):
            if hasattr(E, nm):
                setattr(E, nm, dumped(nm, getattr(E, nm)))
        for nm in ("_maps", "_pair_template"):
            setattr(E.EpiRecon, nm, dumped(nm, getattr(E.EpiRecon, nm), method=True))
        # every solved unit's image (EpiRecon.image), named by its set, slice and repetition (set 4: SBRef, 0: imaging)
        image_inner = E.EpiRecon.image

        def image_dumped(self, kspace, shape, context, data):
            out = image_inner(self, kspace, shape, context, data)
            try:
                _save_image(out, data)
            except Exception as error:                  # noqa: BLE001  (a diagnostic must not stop the recon)
                print("DUMP image failed:", repr(error), flush=True)
            return out

        def _save_image(out, data):
            c = data.counters
            arr = out[0] if isinstance(out, (tuple, list)) else out
            if host(arr) is not None:
                np.savez_compressed(os.path.join(dump_dir, f"image_set{int(c.get('set', 0) or 0)}_slice{int(c.get('slice', 0) or 0)}_rep{int(c.get('repetition', 0) or 0):02d}.npz"), out0=host(arr))
            else:
                print("DUMP image: not an array:", type(arr), flush=True)
        E.EpiRecon.image = image_dumped
        # the odd/even phase fitted to each slice's reference train (EpiPhaseCorrection.references: echo -> coefficients)
        close_inner = E.EpiPhaseCorrection._close_references

        def close_dumped(self):
            close_inner(self)
            for location, (table, last) in self.references.items():
                echoes = sorted(table)
                np.savez_compressed(os.path.join(dump_dir, f"oddeven_slice{int(location)}.npz"), echoes=np.array(echoes),
                                    coefficients=np.stack([host(table[e]) if host(table[e]) is not None else np.asarray(table[e]) for e in echoes]))
        E.EpiPhaseCorrection._close_references = close_dumped
        # the odd/even phase every reversed line is corrected with (EpiPhaseCorrection._corrected's phase), in call order
        phases_seen = []
        corrected_dump_inner = E.EpiPhaseCorrection._corrected

        def corrected_dumped(self, data, reverse, phase):
            if reverse and phase is not None and host(phase) is not None:
                phases_seen.append(np.asarray(host(phase), dtype=np.float64).ravel())
            return corrected_dump_inner(self, data, reverse, phase)
        E.EpiPhaseCorrection._corrected = corrected_dumped
        import atexit

        def phases_out():
            if phases_seen:
                n = max(len(p) for p in phases_seen)
                np.savez_compressed(os.path.join(dump_dir, "oddeven_lines.npz"),
                                    coefficients=np.stack([np.pad(p, (0, n - len(p))) for p in phases_seen]))
        atexit.register(phases_out)
        print("DUMP to", dump_dir, flush=True)
    if os.environ.get("NOPHASECORR"):                   # NOPHASECORR: reversed lines flipped only, no odd/even phase removed (diagnostic)
        corrected_inner = E.EpiPhaseCorrection._corrected
        E.EpiPhaseCorrection._corrected = lambda self, data, reverse, phase: corrected_inner(self, data, reverse, None)
        print("NOPHASECORR: odd/even phase correction off", flush=True)
    if os.environ.get("TIMELINE"):
        # TIMELINE: a JSON path; time.perf_counter stamps of every receive() (main thread), every unit submitted to the
        # worker (_submitted: counters, backlog), every wait for the worker (_collected with wait > 0) and every
        # EpiRecon.recon on the worker (start, end, counters). PACE: a .npy of per-readout scan times (s); the raw is
        # replayed with each acquisition released at its scan time (offline._acquisitions paced).
        import threading
        from pulserver.recon import plugin as P
        from pulserver.recon._runtime import offline as OFF
        base = next(c for c in E.EpiRecon.__mro__ if "receive" in c.__dict__)
        tl = dict(receive=[], submit=[], wait=[], recon=[], released=[])
        receive_inner, submitted_inner, collected_inner, recon_inner = base.receive, base._submitted, base._collected, E.EpiRecon.recon

        def counters(data):
            c = getattr(data, "counters", {}) or {}
            return {k: int(c.get(k, 0) or 0) for k in ("set", "slice", "repetition")}

        def receive_t(self, acquisition, context):
            t0 = time.perf_counter(); out = receive_inner(self, acquisition, context); tl["receive"].append((t0, time.perf_counter())); return out

        def submitted_t(self, context, data):
            t0 = time.perf_counter(); out = submitted_inner(self, context, data)
            tl["submit"].append(dict(t=t0, t_end=time.perf_counter(), backlog=len(self._pending), **counters(data))); return out

        def collected_t(self, wait=0):
            t0 = time.perf_counter(); out = collected_inner(self, wait)
            if wait > 0:
                tl["wait"].append((t0, time.perf_counter(), int(wait)))
            return out

        def recon_t(self, context, branch, data):
            t0 = time.perf_counter(); out = recon_inner(self, context, branch, data)
            tl["recon"].append(dict(t0=t0, t1=time.perf_counter(), thread=threading.current_thread().name, **counters(data))); return out
        base.receive, base._submitted, base._collected, E.EpiRecon.recon = receive_t, submitted_t, collected_t, recon_t
        if os.environ.get("PACE"):
            times = np.load(os.environ["PACE"])
            acq_inner = OFF._acquisitions

            def paced(dataset):
                start = None
                for k, acquisition in enumerate(acq_inner(dataset)):
                    if start is None:
                        start = time.perf_counter() - float(times[0])
                    due = start + float(times[min(k, len(times) - 1)])
                    lag = due - time.perf_counter()
                    if lag > 0:
                        time.sleep(lag)
                    tl["released"].append(time.perf_counter())
                    yield acquisition
            OFF._acquisitions = paced
            print(f"PACE: {len(times)} readout times over {float(times[-1] - times[0]):.1f} s", flush=True)
        import atexit
        atexit.register(lambda: json.dump(tl, open(os.environ["TIMELINE"], "w")))
    if os.environ.get("SWITCH"):                        # SWITCH: sys.setswitchinterval (s) for the recon (CPython's default 0.005)
        sys.setswitchinterval(float(os.environ["SWITCH"]))
        print("switch interval", sys.getswitchinterval(), flush=True)
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    T0 = time.perf_counter()
    if os.environ.get("PROFILE"):                       # PROFILE: the recon under cProfile, its stats written to PREFIX.prof
        import cProfile
        prof = cProfile.Profile(); prof.enable()
    images, seconds = H.recon(E.EpiRecon(shot_motion=p.get("shot_motion", True)), os.path.join(run, "raw.h5"), seq)
    if os.environ.get("PROFILE"):
        prof.disable(); prof.dump_stats(prefix + ".prof")
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=int(i.getHead().repetition),
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    import resource
    stats["peak_rss_GiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    if torch.cuda.is_available():
        stats["peak_vram_GiB"] = torch.cuda.max_memory_allocated() / 2**30
    print(f"{protocol} {unfold}: recon {seconds:.1f} s, {json.dumps(stats)} -> {prefix}.npz", flush=True)
    stats.update(inner)
    print("TIMESPLIT units", json.dumps(units), flush=True)
    print(f"TIMESPLIT total {seconds:.1f} s, calibration maps {inner['maps_s']:.1f} s, field from pair {inner['field_s']:.1f} s, "
          f"{len(units)} units solved in {sum(u['s'] for u in units):.1f} s", flush=True)
    if E.EPI_UNFOLD == "grappa" and stats["applies"] == 0:
        print("GRAPPA NOT APPLIED: no slab was filled (shot-pose fit on, or no forward slab calibration)", flush=True)
        sys.exit(4)


if __name__ == "__main__":
    main(*sys.argv[1:6])
