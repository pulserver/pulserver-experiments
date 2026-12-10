"""A 2D multiband EPI run reconstructed by split-slice GRAPPA, then in-plane GRAPPA, in place of the plugin's joint solve of each band group (diagnostic prototype).

python hcpgrappa.py RUN_DIR REF.npz OUT_PREFIX [SG_LINES SG_READ IP_LINES IP_READ]

Reconstructs RUN_DIR by ``EpiRecon`` with ``EpiRecon._solved`` replaced for every multiband unit; every other unit and
every later step (Fermi filter, unwarping, receive field, output) is the plugin's own.

- The bands are separated on the acquired lines by split-slice GRAPPA (``bartorch.tools.slice_grappa_kernel`` /
  ``bartorch.tools.slice_grappa``), kernel SG_LINES x SG_READ (default 7 x 7) on the acquired-line lattice. It is
  calibrated on each band's own SBRef (set 4, read with the scan's train, so distorted as the scan), at the same
  acquired lines. The weight band b takes on line l is the plugin's own band encoding: the unit is a volume of its
  bands, a partition each, read at partition kz(l) on line l, and transformed by the centred unitary FFT over the band
  axis (``pulserver ... sense_combined``), so w_b(l) = F[kz(l), b] (``bartorch.fft`` of the identity).
- Each band's lines are then completed in plane by GRAPPA (``bartorch.tools.lattice_cell`` /
  ``bartorch.tools.grappa_kernel`` / ``bartorch.tools.grappa``), kernel 1 x IP_LINES x IP_READ (default 9 x 9),
  calibrated on that slice's own calibration (the fully sampled central lines the plugin keeps in
  ``slice_calibrations``), kept within the acquired box (the lines partial Fourier skips stay empty).
- Each band is then solved by the plugin's own ``_solved`` as a fully encoded slice: its partial-Fourier solve and coil
  combination with that band's maps.

Fit and apply run on the GPU where DEVICE=cuda (T4EMU=1: 16 GiB device memory, 16 threads); kernels are fitted once.
Prints fit and per-unit apply times and peak memory. Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import json
import os
import resource
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
import bartorch  # noqa: E402
from bartorch import tools  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run, ref, prefix, sg_l=7, sg_r=7, ip_l=9, ip_r=9):
    sg, ip = (int(sg_l), int(sg_r)), (1, int(ip_l), int(ip_r))
    if os.environ.get("T4EMU") == "1" and torch.cuda.is_available():
        torch.cuda.set_per_process_memory_fraction(16 / 48)
        torch.set_num_threads(16)
        print("T4 emulation: 16 GiB device memory fraction, 16 threads", flush=True)
    dev = torch.device("cuda") if os.environ.get("DEVICE") == "cuda" and torch.cuda.is_available() else torch.device("cpu")
    sync = (lambda: torch.cuda.synchronize(dev)) if dev.type == "cuda" else (lambda: None)
    image_fn, solved_fn = E.EpiRecon.image, E.EpiRecon._solved
    sbref, held, stats, units = {}, {}, dict(sg_fit_s=0.0, ip_fit_s=0.0), []
    sg_kernels, ip_kernels = {}, {}

    def near(table, position):
        found = [v for p, v in table.items() if abs(p - position) <= E.BAND_TOLERANCE_MM]
        return found[-1] if found else None

    def image(self, kspace, shape, context, data):
        held["data"] = data
        if int(data.counters.get("set", 0)) == E.SBREF_SET and np.ndim(kspace) == 3:
            p = float(E.plane_positions(data.data.reference, data.data.space, 1)[0])
            sbref[p] = torch.from_numpy(np.ascontiguousarray(kspace, dtype=np.complex64))
        return image_fn(self, kspace, shape, context, data)

    def solved(self, volume, maps, context, reference=None, bands=False, *a, **k):
        if not bands:
            return solved_fn(self, volume, maps, context, reference, bands, *a, **k)
        buf = held["data"].data
        nb = volume.shape[1]
        positions = [float(p) for p in E.plane_positions(buf.reference, buf.space, nb)]
        refs = [near(sbref, p) for p in positions]
        cals = [next((v for pol, al, v in self.slice_calibrations if pol == 0 and abs(al - p) <= E.BAND_TOLERANCE_MM), None)
                for p in positions]
        if any(r is None for r in refs) or any(c is None for c in cals):
            print("SLICE-GRAPPA: no SBRef or slice calibration for some band; plugin solve", flush=True)
            return solved_fn(self, volume, maps, context, reference, bands, *a, **k)
        sync(); t0 = time.perf_counter()
        sampled = volume.abs().sum(0) > 0                                   # (bands, y, x)
        lines = torch.nonzero(sampled.any(dim=(0, 2))).flatten()
        kz = torch.stack([torch.nonzero(sampled[:, int(l)].any(-1)).flatten()[0] for l in lines])
        F = bartorch.fft(torch.eye(nb, dtype=torch.complex64), 0, unitary=True)   # F[kz, band]
        enc = F[kz].T.contiguous().to(dev)                                  # (bands, lines)
        collapsed = volume[:, kz, lines, :].to(dev, torch.complex64)        # (coils, lines, x)
        key = (tuple(lines.tolist()), tuple(kz.tolist()))
        kern = sg_kernels.get(key)
        if kern is None:
            sync(); t = time.perf_counter()
            train = torch.stack([r[:, lines, :] for r in refs]).to(dev)    # (bands, coils, lines, x)
            kern = tools.slice_grappa_kernel(train, enc, sg, 1e-3)
            sync(); stats["sg_fit_s"] += time.perf_counter() - t
            sg_kernels[key] = kern
        sync(); t = time.perf_counter()
        sep = tools.slice_grappa(collapsed, kern, sg) / enc[:, None, :, None]   # (bands, coils, lines, x), weights removed
        sync(); sg_apply = time.perf_counter() - t
        out, ip_apply = [], 0.0
        for b in range(nb):
            k_b = torch.zeros((volume.shape[0], 1, *volume.shape[2:]), dtype=torch.complex64, device=dev)
            k_b[:, 0, lines] = sep[b]
            mask = (k_b.abs().sum(0) > 0)
            cell = tools.lattice_cell(mask.cpu())
            ck = (round(positions[b], 1), tuple(cell.shape), cell.numpy().tobytes())
            kb = ip_kernels.get(ck)
            if kb is None:
                sync(); t = time.perf_counter()
                cal = torch.as_tensor(E._acquired_region(np.asarray(cals[b])[:, None])).to(dev, torch.complex64)
                kb = tools.grappa_kernel(cal, cell, ip, 1e-3)
                sync(); stats["ip_fit_s"] += time.perf_counter() - t
                ip_kernels[ck] = kb
            sync(); t = time.perf_counter()
            filled = tools.grappa(k_b, kb, cell) * E._acquired_box(mask.cpu()).to(dev)
            sync(); ip_apply += time.perf_counter() - t
            out.append(solved_fn(self, filled.to(volume.device), maps[:, b:b + 1], context))
        image = torch.cat([torch.as_tensor(o).reshape(1, *volume.shape[2:]) for o in out]).to(torch.complex64)
        sync()
        units.append(dict(sg_apply_s=round(sg_apply, 4), ip_apply_s=round(ip_apply, 4),
                          unit_s=round(time.perf_counter() - t0, 3)))
        print(f"SLICE-GRAPPA unit {tuple(volume.shape)}: {len(lines)} lines, kz cycle {kz[:nb].tolist()}, "
              f"split-slice {sg} + in-plane {ip}, {json.dumps(units[-1])}", flush=True)
        return image

    E.EpiRecon.image, E.EpiRecon._solved = image, solved
    if dev.type == "cuda":
        torch.cuda.reset_peak_memory_stats(dev)
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=int(i.getHead().repetition),
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    stats["peak_rss_GiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    if dev.type == "cuda":
        stats["peak_vram_GiB"] = torch.cuda.max_memory_allocated(dev) / 2**30
    print(f"slice-grappa {sg} + {ip}: recon {seconds:.1f} s, {len(units)} units, {json.dumps(stats)} -> {prefix}.npz", flush=True)
    if not units:
        print("SLICE-GRAPPA NOT APPLIED", flush=True)
        sys.exit(4)


if __name__ == "__main__":
    main(*sys.argv[1:])
