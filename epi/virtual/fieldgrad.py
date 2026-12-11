"""In-plane field gradient of the allfx phantom and the echo shift it causes in a partial-Fourier EPI (no simulation).

python fieldgrad.py CACHE.npz sagittal OUT.png                 the midline sagittal (grey matter, field) to pick planes
python fieldgrad.py CACHE.npz planes OUT_PREFIX Z_DGN Z_CALC    the figure and the numbers on two axial planes

The field is the water frequency of the tissue allfx.tissue builds for the col2dfz arm, exactly as simulated (BrainWeb
with cavities, 2nd-order shim, 1 mm entries, 7 T), on a slab of 1 mm slices around the deep grey nuclei. Each 1 mm
pixel of an axial plane holds the density-weighted mean frequency of its entries; the gradient is numpy.gradient
(central differences, one-sided at the edges) in Hz/mm, along A-P and L-R.

Echo shift: a field gradient g (Hz/mm) along the phase encode moves the echo by g TE cycles/mm in k-space; acquired
lines are R / FOV apart, so the shift is g TE FOV / R acquired lines. The partial-Fourier margin is the lines acquired
before the k-space centre, N (PF - 1/2) / R with N = FOV / voxel. An echo shifted further than the margin towards the
omitted side leaves the acquired k-space. The ratio shift / margin = g TE voxel / (PF - 1/2) does not depend on FOV or R.

Occipital cortex: grey-matter entries (T1 within 0.15 s of act.GM_T1_FIT) in the posterior OCC_MM (default 40 mm) of
the brain on that plane (BrainWeb +y is posterior). Pixels are 1 mm, entries binned to the nearest millimetre.
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402

TE = 29.9e-3
GEOMS = [("Feinberg: PE A-P, FOV 80 mm, R2", 80.0, 2, "ap"), ("whole-head col2d: FOV 216 mm, R4, gradient A-P", 216.0, 4, "ap"),
         ("whole-head col2d: its own PE L-R, FOV 216 mm, R4", 216.0, 4, "lr")]
VOX, PF = 0.5, 5 / 8


def build(cache):
    if os.path.exists(cache):
        return dict(np.load(cache))
    p = dict(allfx.PROTOCOLS["col2dfz"])
    p.update(n_slices=61, slice_thickness=1e-3, slice_spacing=0.0, multiband=1, centre_z=allfx.DGN_Z)
    t = allfx.tissue(p, gre=True)
    pos = np.asarray(t.positions) * 1e3
    pos[:, 2] += allfx.DGN_Z                          # back to BrainWeb z (tissue shifts the slab centre to 0)
    pos[:, 1] += allfx.HEAD_AP                        # and BrainWeb A-P
    rho = np.abs(np.asarray(t.density, float)).reshape(len(pos), -1)[:, 0]
    d = dict(pos=pos, rho=rho, f=np.asarray(t.frequency, float), t1=np.asarray(t.t1, float))
    np.savez_compressed(cache, **d)
    return d


def plane(d, z):
    sl = (np.abs(d["pos"][:, 2] - z) <= 0.5) & (d["rho"] > 0)
    ix, iy = np.round(d["pos"][sl, 0]).astype(int), np.round(d["pos"][sl, 1]).astype(int)
    x0, y0 = ix.min(), iy.min(); nx, ny = ix.max() - x0 + 1, iy.max() - y0 + 1
    flat = (iy - y0) * nx + (ix - x0)
    w = np.bincount(flat, d["rho"][sl], nx * ny)
    fmap = np.where(w > 0, np.bincount(flat, d["rho"][sl] * d["f"][sl], nx * ny) / np.maximum(w, 1e-30), np.nan).reshape(ny, nx)
    gm_t1 = float(getattr(allfx.act, "GM_T1_FIT", 1.781)) if hasattr(allfx, "act") else 1.781
    gm = np.abs(d["t1"][sl] - gm_t1) < 0.15
    brain_t1 = (d["t1"][sl] > 0.5) & (d["t1"][sl] < 2.5)
    gmw = np.bincount(flat[gm], d["rho"][sl][gm], nx * ny).reshape(ny, nx)
    brain = (np.bincount(flat[brain_t1], minlength=nx * ny) > 0).reshape(ny, nx)
    return fmap, gmw / np.maximum(w.reshape(ny, nx), 1e-30), brain, x0, y0


def sagittal(d, out):
    sl = (np.abs(d["pos"][:, 0]) <= 0.5) & (d["rho"] > 0)
    iy, iz = np.round(d["pos"][sl, 1]).astype(int), np.round(d["pos"][sl, 2]).astype(int)
    y0, z0 = iy.min(), iz.min(); ny, nz = iy.max() - y0 + 1, iz.max() - z0 + 1
    flat = (iz - z0) * ny + (iy - y0)
    gm = np.abs(d["t1"][sl] - 1.781) < 0.15
    img = np.bincount(flat[gm], d["rho"][sl][gm], ny * nz).reshape(nz, ny)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.imshow(img[::-1], cmap="gray", extent=[y0, y0 + ny, z0, z0 + nz], aspect="equal")
    ax.set_xlabel("BrainWeb y (mm)"); ax.set_ylabel("BrainWeb z (mm)"); ax.grid(alpha=0.3)
    ax.set_title("Midline sagittal grey matter of the simulated slab")
    fig.savefig(out, dpi=110)


def planes(d, prefix, z_dgn, z_calc):
    occ_mm = float(os.environ.get("OCC_MM", 40.0))
    thr = (PF - 0.5) / (TE * VOX)                    # Hz/mm at which the shift equals the margin, any FOV and R
    out, rows = {"threshold_hz_per_mm": thr, "te_ms": TE * 1e3, "voxel_mm": VOX, "pf": PF}, []
    for name, z in (("deep grey nuclei", z_dgn), ("calcarine", z_calc)):
        fmap, gmf, brain, x0, y0 = plane(d, z)
        gy, gx = np.gradient(fmap)                    # rows: BrainWeb y (A-P), cols: x (L-R); Hz/mm (1 mm pixels)
        ys = np.arange(fmap.shape[0]) + y0
        rows_brain = np.nonzero(brain.any(1))[0]
        post_low = False                               # BrainWeb +y is posterior (cerebellum and occipital pole at high y)
        yb = ys[rows_brain.max()]
        within = (ys <= yb + occ_mm) if post_low else (ys >= yb - occ_mm)
        occ = (gmf > 0.5) & brain & within[:, None] & np.isfinite(gy)
        res = {"plane_z_mm": z, "occipital_pixels": int(occ.sum()), "posterior_is_low_y": bool(post_low)}
        for g, lab in ((gy, "ap"), (gx, "lr")):
            v = g[occ]
            res[f"grad_{lab}_abs_median"] = float(np.median(np.abs(v)))
            res[f"grad_{lab}_abs_p95"] = float(np.percentile(np.abs(v), 95))
            res[f"grad_{lab}_frac_over_threshold_pos"] = float(np.mean(v > thr))
            res[f"grad_{lab}_frac_over_threshold_neg"] = float(np.mean(v < -thr))
            res[f"grad_{lab}_frac_over_threshold_abs"] = float(np.mean(np.abs(v) > thr))
        for gname, fov, r, ax_ in GEOMS:
            g = gy if ax_ == "ap" else gx
            shift = g * TE * fov / r
            m = fov / VOX * (PF - 0.5) / r
            res[gname] = dict(margin_lines=m, shift_p95_lines=float(np.percentile(np.abs(shift[occ]), 95)),
                              frac_beyond_margin_either_sign=float(np.mean(np.abs(shift[occ]) > m)))
        out[name] = res
        rows.append((name, z, fmap, gy, gx, brain, occ, x0, y0))
    ncol = 2 + len(GEOMS)
    fig, ax = plt.subplots(len(rows), ncol, figsize=(4.0 * ncol, 4.4 * len(rows)), squeeze=False)
    for r, (name, z, fmap, gy, gx, brain, occ, x0, y0) in enumerate(rows):
        ext = [x0, x0 + fmap.shape[1], y0 + fmap.shape[0], y0]
        bm = lambda a: np.where(brain, a, np.nan)    # noqa: E731
        im = ax[r, 0].imshow(bm(fmap), cmap="RdBu_r", vmin=-150, vmax=150, extent=ext)
        fig.colorbar(im, ax=ax[r, 0], fraction=0.046, label="Hz"); ax[r, 0].set_title(f"{name} (z {z:g} mm): field", fontsize=9)
        im = ax[r, 1].imshow(bm(np.abs(gy)), cmap="magma", vmin=0, vmax=12, extent=ext)
        ax[r, 1].contour(np.arange(fmap.shape[1]) + x0 + 0.5, np.arange(fmap.shape[0]) + y0 + 0.5, np.nan_to_num(bm(np.abs(gy))), [4.0], colors="cyan", linewidths=0.6)
        ax[r, 1].contour(np.arange(fmap.shape[1]) + x0 + 0.5, np.arange(fmap.shape[0]) + y0 + 0.5, occ.astype(float), [0.5], colors="lime", linewidths=0.5)
        fig.colorbar(im, ax=ax[r, 1], fraction=0.046, label="Hz/mm"); ax[r, 1].set_title("|dB0/dy| A-P (cyan 4 Hz/mm, green occipital GM)", fontsize=9)
        for c, (gname, fov, rr, ax_) in enumerate(GEOMS):
            g = gy if ax_ == "ap" else gx
            m = fov / VOX * (PF - 0.5) / rr
            im = ax[r, 2 + c].imshow(bm(g * TE * fov / rr), cmap="RdBu_r", vmin=-2 * m, vmax=2 * m, extent=ext)
            ax[r, 2 + c].contour(np.arange(fmap.shape[1]) + x0 + 0.5, np.arange(fmap.shape[0]) + y0 + 0.5, np.nan_to_num(bm(np.abs(g * TE * fov / rr))), [m], colors="k", linewidths=0.6)
            fig.colorbar(im, ax=ax[r, 2 + c], fraction=0.046, label="acquired lines")
            ax[r, 2 + c].set_title(f"echo shift, {gname}\n(black: margin {m:.1f} lines)", fontsize=8)
        for a in ax[r]:
            a.set_xticks([]); a.set_yticks([])
    fig.suptitle(f"Phantom field as simulated (2nd-order shim) and the echo shift at TE {TE * 1e3:.1f} ms, 0.5 mm voxel, PF 5/8: "
                 f"the margin is crossed at {thr:.1f} Hz/mm for any FOV and R", fontsize=10)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=110)
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    print(json.dumps(out, indent=1), flush=True)


if __name__ == "__main__":
    d = build(sys.argv[1])
    if sys.argv[2] == "sagittal":
        sagittal(d, sys.argv[3])
    else:
        planes(d, sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))
