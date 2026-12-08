"""Fitted vs true susceptibility field for one allfx.py 3D run: the same raw reconstructed with the pair's field, the
phantom's true field, or no correction (diagnostic prototype).

python fieldarms.py RUN_DIR EPI.npz PROTOCOL ARM OUT_PREFIX      ARM in fitted, negated, true, true_geom, none

Reconstructs RUN_DIR's raw by ``EpiRecon`` (crop off) with ``susceptibility_field`` wrapped:

- fitted: the pair's estimate, as production (recorded);
- true: the phantom's own off-resonance (allfx.tissue, water entries, density-weighted mean per voxel of the image
  grid of EPI.npz, in Hz) times the pair's mm per Hz (``pair_geometry.pair_mm_per_hz``), in the in-plane orientation
  (of four flips) that best matches the fitted field;
- none: the estimate refused, so the plugin sends the images uncorrected (its own fallback).

Writes OUT_PREFIX.npz (images and headers, as allfx.py) and OUT_PREFIX_field.npz (fitted and true displacement, mm,
on the stack the plugin estimates, with the pair image).
"""
import glob
import inspect
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import harness as H  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def true_hz(p, epi_npz):
    """Density-weighted mean off-resonance (Hz) of the phantom's water on the image grid of ``epi_npz`` (z, row, col)."""
    t = allfx.tissue(p, gre=False)
    f = np.asarray(t.frequency, np.float64).reshape(len(t.positions), -1)[:, 0]
    rho = np.abs(np.asarray(t.density)).reshape(len(t.positions), -1)[:, 0]
    water = f > -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
    pos = np.asarray(t.positions)[water] * 1e3; f, rho = f[water], rho[water]
    heads = json.loads(str(np.load(epi_npz, allow_pickle=True)["heads"]))
    heads = sorted(heads, key=lambda h: h["position"][2])
    h0 = heads[0]; ny, nx = h0["matrix"][1], h0["matrix"][0]
    dy, dx = h0["fov"][1] / ny, h0["fov"][0] / nx
    zs = np.array([h["position"][2] for h in heads]); dz = abs(zs[1] - zs[0])
    r, ph = np.asarray(h0["read"]), np.asarray(h0["phase"])
    c = np.asarray(h0["position"])
    iz = np.rint((pos[:, 2] - zs[0]) / dz).astype(int)
    col = np.rint((pos - c) @ r / dx + (nx - 1) / 2).astype(int)
    row = np.rint((pos - c) @ ph / dy + (ny - 1) / 2).astype(int)
    ok = (iz >= 0) & (iz < len(zs)) & (col >= 0) & (col < nx) & (row >= 0) & (row < ny)
    flat = np.ravel_multi_index((iz[ok], row[ok], col[ok]), (len(zs), ny, nx))
    w = np.bincount(flat, rho[ok], len(zs) * ny * nx)
    s = np.bincount(flat, rho[ok] * f[ok], len(zs) * ny * nx)
    out = np.where(w > 0, s / np.maximum(w, 1e-30), 0.0).reshape(len(zs), ny, nx)
    return out, (w > 0).reshape(out.shape)


def main(run, epi_npz, protocol, arm, prefix):
    p = allfx.PROTOCOLS[protocol]
    E.EPI_MAP_CROP = float(os.environ["MAPCROP"]) if os.environ.get("MAPCROP") else None
    record = {}
    T = None
    if arm == "true" or os.environ.get("TRUEFIELD", "1") == "1":
        t0 = time.perf_counter(); T, held = true_hz(p, epi_npz); print(f"true field binned in {time.perf_counter()-t0:.0f} s", flush=True)
    estimate = E.susceptibility_field

    def wrapped(image, reverse, voxel, device=None, **jac):
        caller = inspect.currentframe().f_back.f_locals
        recon, space = caller["self"], caller["space"]
        mm_per_hz = recon.pair_geometry.pair_mm_per_hz(1e3 * float(space.recon_fov[-2]))
        fitted = np.asarray(estimate(image, reverse, voxel, device, **jac))
        record.update(fitted=fitted, image=np.abs(np.asarray(image)), mm_per_hz=mm_per_hz)
        if T is not None and T.shape[0] == fitted.shape[0]:
            mag = np.abs(np.asarray(image))
            mag = np.pad(mag, [(0, f - m) for f, m in zip(fitted.shape, mag.shape)], mode="edge")   # field on PE edges: n + 1
            mask = mag > 0.1 * np.percentile(mag, 99)
            best = None
            # the pair's stack may hold a row or column more than the image grid: pad the true field at either end
            pads = [(a, b) for a in range(fitted.shape[1] - T.shape[1] + 1) for b in range(fitted.shape[2] - T.shape[2] + 1)]
            for (pr, pc) in pads:
                Tp = np.pad(T, ((0, 0), (pr, fitted.shape[1] - T.shape[1] - pr), (pc, fitted.shape[2] - T.shape[2] - pc)), mode="edge")
                for name, flip in (("none", lambda a: a), ("rows", lambda a: a[:, ::-1]), ("cols", lambda a: a[:, :, ::-1]),
                                   ("both", lambda a: a[:, ::-1, ::-1])):
                    cand = flip(Tp) * mm_per_hz
                    cc = np.corrcoef(cand[mask], fitted[mask])[0, 1]
                    print(f"   true field as '{name}', pad {pr},{pc}: correlation with the fitted {cc:+.3f}", flush=True)
                    if name == "none" and (pr, pc) == pads[-1]:
                        record["true_geom"] = cand          # the image grid's own orientation, sign as binned, no flip
                    if best is None or cc > best[0]:
                        best = (cc, f"{name}, pad {pr},{pc}", cand)
            record.update(true=best[2], flip=best[1], corr=best[0])
            print(f"pair mm/Hz {mm_per_hz:.4f}; true field orientation '{best[1]}', correlation with the fitted {best[0]:.3f}; "
                  f"fitted rms {np.sqrt(np.mean(fitted[mask] ** 2)):.2f} mm, true rms {np.sqrt(np.mean(best[2][mask] ** 2)):.2f} mm", flush=True)
        else:
            print("true field grid", None if T is None else T.shape, "vs the pair stack", fitted.shape, flush=True)
        if arm == "true":
            return record["true"]
        if arm == "true_geom":
            return record["true_geom"]
        if arm == "negated":
            return -fitted
        if arm == "none":
            raise RuntimeError("fieldarms: correction left out")
        return fitted

    E.susceptibility_field = wrapped
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    ref = np.load(epi_npz, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=ref["centre_z"], dgn_z=ref["dgn_z"], head_ap=ref["head_ap"])
    if record:
        np.savez_compressed(prefix + "_field.npz", **{k: v for k, v in record.items() if isinstance(v, np.ndarray)},
                            mm_per_hz=record.get("mm_per_hz"), flip=record.get("flip", ""), corr=record.get("corr", np.nan))
    print(f"{arm}: recon {seconds:.0f} s -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:6])
