"""One allfx.py 3D raw reconstructed with the pair's or the phantom's true susceptibility field, and the production,
finer-z-grid or true coil maps, at production coil compression (diagnostic prototype).

python effarms.py RUN_DIR EPI.npz PROTOCOL OUT_PREFIX FIELD MAPS      FIELD in pair, true; MAPS in prod, pad3, true

Reconstructs RUN_DIR by ``EpiRecon(shot_motion=False)`` (production geometric compression) with:

- FIELD=pair: the displacement field the plugin fits to its field pair (``susceptibility_field``, HySCO), recorded;
  FIELD=true: the phantom's own off-resonance (``fieldarms.true_hz``, density-weighted water frequency on the EPI grid)
  times the pair's mm per Hz, oriented and padded onto the pair's stack as fieldarms.py does (best correlation with
  the fitted field), in place of the fitted one, through the same correction path;
- MAPS=prod: the plugin's maps; pad3: fitted on a 3x finer z grid (padmaps.py's zero-fill, every third partition);
  true: the phantom coil's sensitivities projected onto the stream's virtual channels (padmaps.py ``true``).

``WARPMAPS=+1`` (or -1, the sign check) resamples the slab's maps into the EPI's distorted frame by the plugin's
field before the plugin's own solve. ``SHOTSEARCH=N`` raises ``SHOT_PHASE_SEARCH_SHOTS`` to N (units of up to N shots get their constant shot
phases searched instead of being solved as one). ``GRAPPA=1`` fills the slab's lattice by closed-form GRAPPA (grappaarm.install) before the plugin's own solve.

Writes OUT_PREFIX.npz (images, as allfx.py) and OUT_PREFIX_field.npz (fitted displacement in mm and in Hz, the true
field in Hz on the same stack, the pair image), and prints the time of the recon.
"""
import glob
import inspect
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import fieldarms  # noqa: E402
import harness as H  # noqa: E402
import truemaps  # noqa: E402
from padmaps import corr, unit  # noqa: E402
from pulserver import virtual  # noqa: E402
from pulserver.recon import _calibration as C  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def true_on_pair(p, epi_npz, zs_mm, shape, fov_mm):
    """Density-weighted mean water off-resonance (Hz) of the phantom on the pair's stack: planes at ``zs_mm`` along the
    slice (each as thick as their spacing), in-plane ``shape`` ``(phase, read)`` over ``fov_mm``, centred and
    oriented as the EPI images of ``epi_npz``."""
    t = allfx.tissue(p, gre=False)
    f = np.asarray(t.frequency, np.float64).reshape(len(t.positions), -1)[:, 0]
    rho = np.abs(np.asarray(t.density)).reshape(len(t.positions), -1)[:, 0]
    water = f > -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
    pos = np.asarray(t.positions)[water] * 1e3; f, rho = f[water], rho[water]
    h0 = json.loads(str(np.load(epi_npz, allow_pickle=True)["heads"]))[0]
    read, phase = np.asarray(h0["read"]), np.asarray(h0["phase"])
    c = np.array([h0["position"][0], h0["position"][1], 0.0])
    zs = np.asarray(zs_mm, float); dz = float(np.median(np.diff(zs))) if len(zs) > 1 else 1.0
    nz = len(zs); ny, nx = shape
    dy, dx = fov_mm[0] / ny, fov_mm[1] / nx
    iz = np.rint((pos[:, 2] - zs[0]) / dz).astype(int)
    col = np.floor((pos - c) @ read / dx + nx / 2).astype(int)
    row = np.floor((pos - c) @ phase / dy + ny / 2).astype(int)
    ok = (iz >= 0) & (iz < nz) & (col >= 0) & (col < nx) & (row >= 0) & (row < ny)
    flat = np.ravel_multi_index((iz[ok], row[ok], col[ok]), (nz, ny, nx))
    w = np.bincount(flat, rho[ok], nz * ny * nx)
    s = np.bincount(flat, rho[ok] * f[ok], nz * ny * nx)
    return np.where(w > 0, s / np.maximum(w, 1e-30), 0.0).reshape(nz, ny, nx)


def main(run, epi_npz, protocol, prefix, field_arm, maps_arm):
    E.EPI_MAP_CROP = None
    if os.environ.get("UNFOLD"):                         # UNFOLD: the plugin's EPI_UNFOLD (grappa, sense)
        E.EPI_UNFOLD = os.environ["UNFOLD"]
        print("EPI_UNFOLD", E.EPI_UNFOLD, flush=True)
    p = dict(allfx.PROTOCOLS[protocol])

    if os.environ.get("T4EMU") == "1" and torch.cuda.is_available():
        # T4-class recon host: 16 GiB of device memory, 16 threads
        torch.cuda.set_per_process_memory_fraction(16 / 48)
        torch.set_num_threads(16)
        print("T4 emulation: 16 GiB device memory fraction, 16 threads", flush=True)
    record = {}

    # --- field --------------------------------------------------------------------------------------------------
    T = None
    if field_arm == "true" or os.environ.get("TRUEFIELD", "1") == "1":
        t0 = time.perf_counter(); T, _ = fieldarms.true_hz(p, epi_npz)
        print(f"true field binned in {time.perf_counter() - t0:.0f} s, grid {T.shape}", flush=True)
    estimate_field = E.susceptibility_field

    def field(*a, **k):
        try:
            return field_of(*a, **k)
        except Exception as error:                       # the plugin catches it and sends the images uncorrected
            if field_arm == "true":
                import traceback; traceback.print_exc()
                print("FATAL: true field arm failed:", error, flush=True)
                os._exit(3)
            raise

    def field_of(image, reverse, voxel, device=None, **jac):
        caller = inspect.currentframe().f_back.f_back.f_locals
        recon, space = caller["self"], caller["space"]
        mm_per_hz = recon.pair_geometry.pair_mm_per_hz(1e3 * float(space.recon_fov[-2]))
        fitted = np.asarray(estimate_field(image, reverse, voxel, device, **jac))
        record.update(fitted_mm=fitted, fitted_hz=fitted / mm_per_hz, image=np.abs(np.asarray(image)),
                      reverse=np.abs(np.asarray(reverse)), mm_per_hz=mm_per_hz)
        nonlocal T
        if T is not None and (T.shape[0] != fitted.shape[0] or T.shape[1] > fitted.shape[1] or T.shape[2] > fitted.shape[2]):
            planes = caller.get("planes")
            zs = [float(pl[0]) for pl in planes]
            fov = [1e3 * float(v) for v in space.recon_fov][-2:]
            mat = [int(v) for v in space.recon_matrix][-2:]
            print(f"pair stack {fitted.shape}: {len(zs)} planes at {zs[0]:.1f}..{zs[-1]:.1f} mm, in-plane matrix {mat}, "
                  f"fov {fov} mm: true field binned on the pair's grid", flush=True)
            t0 = time.perf_counter(); T = true_on_pair(p, epi_npz, zs, tuple(mat), tuple(fov))
            print(f"true field on the pair's grid {T.shape} in {time.perf_counter() - t0:.0f} s", flush=True)
        if T is not None and T.shape[0] == fitted.shape[0]:
            mag = np.pad(np.abs(np.asarray(image)), [(0, f - m) for f, m in zip(fitted.shape, np.shape(image))], mode="edge")
            mask = mag > 0.1 * np.percentile(mag, 99)
            best = None
            for pr in range(fitted.shape[1] - T.shape[1] + 1):
                for pc in range(fitted.shape[2] - T.shape[2] + 1):
                    Tp = np.pad(T, ((0, 0), (pr, fitted.shape[1] - T.shape[1] - pr), (pc, fitted.shape[2] - T.shape[2] - pc)), mode="edge")
                    for name, flip in (("none", lambda a: a), ("rows", lambda a: a[:, ::-1]), ("cols", lambda a: a[:, :, ::-1]),
                                       ("both", lambda a: a[:, ::-1, ::-1])):
                        cand = flip(Tp)
                        cc = np.corrcoef(cand[mask] * mm_per_hz, fitted[mask])[0, 1]
                        if best is None or cc > best[0]:
                            best = (cc, f"{name}, pad {pr},{pc}", cand)
            record.update(true_hz=best[2], mask=mask, corr=best[0], flip=best[1])
            print(f"pair mm/Hz {mm_per_hz:.4f}; true field '{best[1]}', correlation with the fitted {best[0]:.3f}; "
                  f"fitted rms {np.sqrt(np.mean(fitted[mask] ** 2)):.2f} mm, true rms "
                  f"{np.sqrt(np.mean((best[2][mask] * mm_per_hz) ** 2)):.2f} mm", flush=True)
        else:
            print("true field grid", None if T is None else T.shape, "vs the pair stack", fitted.shape, flush=True)
        if field_arm == "smooth":                        # the fitted field smoothed in plane (SMOOTH_VOX voxels sigma)
            from scipy.ndimage import gaussian_filter
            sv = float(os.environ.get("SMOOTH_VOX", 4.0))
            print(f"smooth: fitted field smoothed in plane, sigma {sv} voxels", flush=True)
            return gaussian_filter(fitted, sigma=(0, sv, sv))
        if field_arm == "true":
            if "true_hz" not in record:
                print("FATAL: true field asked for but not placed on the pair's stack", flush=True)
                os._exit(3)
            return record["true_hz"] * mm_per_hz
        return fitted
    E.susceptibility_field = field

    # --- maps ---------------------------------------------------------------------------------------------------
    estimate_maps = E.epi_nlinv_estimate
    coil = virtual.Coil("head", receive_model=("HELMET", int(os.environ.get("HEADCOIL", 32))))
    bases = []
    geometric = C.geometric_basis_of

    def catch_basis(*a, **k):
        b = geometric(*a, **k); bases.append(b); return b
    for mod in [m for m in list(sys.modules.values()) if getattr(m, "geometric_basis_of", None) is geometric]:
        mod.geometric_basis_of = catch_basis

    def maps(kspace, *a, **k):
        t = torch.as_tensor(kspace)
        base = torch.as_tensor(estimate_maps(kspace, *a, **k))
        if maps_arm == "prod" or not (t.ndim == 4 and t.shape[1] > 1):
            return base
        b = base.reshape(base.shape[0], *base.shape[-3:]).detach().cpu().numpy()
        n = t.shape[1]
        Tm = unit(C._projected(truemaps.true_on(epi_npz, b.shape[1:], coil), bases[-1]))
        print(f"production maps: correlation with the compressed true maps {corr(b, Tm):.4f}", flush=True)
        if maps_arm == "true":
            out = Tm
        else:
            N = int(maps_arm[3:])
            padded = torch.zeros((t.shape[0], N * n, *t.shape[2:]), dtype=t.dtype, device=t.device)
            a0 = N * n // 2 - n // 2
            padded[:, a0:a0 + n] = t
            m = torch.as_tensor(estimate_maps(padded, *a, **k))
            m = m.reshape(m.shape[0], *m.shape[-3:]).detach().cpu().numpy()
            out = unit(m[:, 0::N][:, :n])
            print(f"{maps_arm} maps: correlation with the compressed true maps {corr(out, Tm):.4f}", flush=True)
        return torch.from_numpy(np.ascontiguousarray(out)).to(base.dtype).reshape(base.shape).to(base.device)
    E.epi_nlinv_estimate = maps

    if os.environ.get("SHOTSEARCH"):                    # search the constant phase of every shot of a unit up to this many shots
        E.SHOT_PHASE_SEARCH_SHOTS = int(os.environ["SHOTSEARCH"])
        print("SHOT_PHASE_SEARCH_SHOTS", E.SHOT_PHASE_SEARCH_SHOTS, flush=True)
    if os.environ.get("WARPMAPS"):
        # distortion-matched SENSE: the slab's maps resampled into the distorted frame of the EPI by the plugin's own
        # field (PlaneField.at on the slab's solve grid, the train's mm/Hz), out(q) = maps(q - sign * d(q)) along the
        # phase encode (bartorch.tools.warp), then the plugin's own solve
        from bartorch import tools as _bt
        sign = float(os.environ["WARPMAPS"])
        image_fn, solved_fn, held = E.EpiRecon.image, E.EpiRecon._solved, {}

        def image_hold(self, kspace, shape, context, data):
            held["data"] = data
            return image_fn(self, kspace, shape, context, data)

        def solved_warp(self, volume, maps, context, *a, **k):
            sampled = volume.abs().sum(0) > 0
            buf = getattr(held.get("data"), "data", None)
            if volume.shape[1] > 8 and not bool(sampled.all()) and self.field is None:
                # the plugin holds the pair planes until the slab's maps exist and estimates the field when the first
                # later unit reaches recon(), after that unit's solve; do both here with the plugin's own
                # _release_pairs and _field_from_pair (recon() then finds nothing left to do)
                if self.held_pairs:
                    self._release_pairs(context)
                if self.field_pair:
                    self._field_from_pair(context)
            if volume.shape[1] > 8 and not bool(sampled.all()) and (self.field is None or buf is None):
                print(f"WARPMAPS: slab {tuple(volume.shape)} NOT warped: field {self.field is not None}, "
                      f"buffer {buf is not None}", flush=True)
            if volume.shape[1] > 8 and not bool(sampled.all()) and self.field is not None and buf is not None:
                nz, ny, nx = volume.shape[1:]
                fov = tuple(1e3 * float(f) for f in buf.space.recon_fov[-2:])
                pos = np.asarray(E.plane_positions(buf.reference, buf.space, nz), float)
                pos = np.clip(pos, self.field.positions[0], self.field.positions[-1])
                d, why = self.field.at(pos, E._train(buf), getattr(buf.reference, "slice_dir", (0, 0, 1)), (ny, nx),
                                       mm_per_hz=self.pair_geometry.train_mm_per_hz(fov[0]), fov=fov)
                if d is None:
                    print("WARPMAPS: no displacement:", why, flush=True)
                else:
                    # bartorch.tools.warp takes the trailing axes: (phase encode, readout), readout component zero
                    dy = torch.from_numpy(np.ascontiguousarray(-sign * np.asarray(d) / (fov[0] / ny))).float()
                    disp = torch.stack((dy, torch.zeros_like(dy)), dim=-1)
                    m = torch.as_tensor(maps)
                    shp = m.shape
                    m4 = m.reshape(shp[0], nz, ny, nx).to(torch.complex64).cpu()
                    warped = torch.complex(_bt.warp(m4.real.contiguous(), disp, (-2, -1), order=3),
                                           _bt.warp(m4.imag.contiguous(), disp, (-2, -1), order=3))
                    print(f"WARPMAPS {sign:+g}: maps {tuple(shp)} warped along PE, |d| rms {float(np.sqrt(np.mean(np.asarray(d) ** 2))):.2f} mm "
                          f"(max {float(np.abs(d).max()):.1f} mm = {float(dy.abs().max()):.2f} voxels), "
                          f"maps changed by {float((warped - m4).abs().norm() / m4.abs().norm()):.3f} (relative)", flush=True)
                    maps = warped.reshape(shp).to(m.dtype).to(m.device)
            return solved_fn(self, volume, maps, context, *a, **k)
        E.EpiRecon.image, E.EpiRecon._solved = image_hold, solved_warp

    grappa = None
    if os.environ.get("GRAPPA") == "1":                 # closed-form lattice GRAPPA in place of the SENSE unfold
        import grappaarm
        grappa = grappaarm.install()
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(epi_npz, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    if record:
        np.savez_compressed(prefix + "_field.npz", **{k: v for k, v in record.items() if isinstance(v, np.ndarray)},
                            mm_per_hz=record.get("mm_per_hz"), flip=record.get("flip", ""), corr=record.get("corr", np.nan))
    import resource
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    vram = torch.cuda.max_memory_allocated() / 2**30 if torch.cuda.is_available() else float("nan")
    print(f"{field_arm}/{maps_arm}{' + GRAPPA ' + json.dumps(grappa) if grappa is not None else ''}: recon {seconds:.1f} s, "
          f"peak host RSS {rss:.1f} GiB, peak VRAM {vram:.1f} GiB -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:7])
