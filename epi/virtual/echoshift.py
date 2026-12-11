"""Local echo shift along the phase encode from the phantom's true field, as a fraction of k_max (diagnostic).

python echoshift.py OUT_PREFIX

A field gradient g (Hz/m) along the phase-encode axis shifts the echo in k-space by g * TE cycles/m by the echo time,
a fraction 2 g TE dy of k_max = 1 / (2 dy), dy the phase-encode voxel. The field is the water frequency of allfx.tissue
(lam2d geometry, the shimmed field) on the deep-grey plane, binned on 1 mm in plane and smoothed over the voxel; the
phase encode is L-R (physical x) for lam2d and col2d. The partial-Fourier margin is the k-space the train acquires
before the centre, 2 (PF - 1/2) of k_max: an echo shifted further that way leaves the acquired part.
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

os.environ["PELR"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402

ARMS = [("lam2d R3 PF 5/8, TE 25 ms", 0.8e-3, 0.025, 5 / 8), ("lam2d R4 PF 6/8, TE 29.5 ms", 0.8e-3, 0.0295, 6 / 8),
        ("lam2d R4 PF 5/8, TE ~25 ms", 0.8e-3, 0.025, 5 / 8), ("col2d R4 PF 5/8, TE 35 ms", 0.5e-3, 0.0351, 5 / 8)]


def main(prefix):
    p = dict(allfx.PROTOCOLS["lam2d"])
    p.update(n_slices=40, slice_spacing=0.0, centre_z=allfx.DGN_Z)
    t = allfx.tissue(p, gre=True)
    pos = np.asarray(t.positions) * 1e3
    f = np.asarray(t.frequency, float)
    rho = np.abs(np.asarray(t.density, float)).reshape(len(f), -1)[:, 0]
    t1 = np.asarray(t.t1, float)
    plane = allfx.DGN_Z - p["centre_z"]
    sl = (np.abs(pos[:, 2] - plane) <= 0.5) & (rho > 0)
    brain = (t1 > 0.5) & (t1 < 2.5)
    ix, iy = np.floor(pos[sl, 0]).astype(int), np.floor(pos[sl, 1]).astype(int)
    x0, y0 = ix.min(), iy.min(); nx, ny = ix.max() - x0 + 1, iy.max() - y0 + 1
    flat = (iy - y0) * nx + (ix - x0)
    w = np.bincount(flat, rho[sl], nx * ny)
    fmap = np.where(w > 0, np.bincount(flat, rho[sl] * f[sl], nx * ny) / np.maximum(w, 1e-30), np.nan).reshape(ny, nx)
    bmask = (np.bincount(flat[brain[sl]], minlength=nx * ny) > 0).reshape(ny, nx)
    gx = np.gradient(fmap, axis=1) * 1e3                  # Hz/m along x (L-R), the phase encode
    out, fig = {}, plt.figure(figsize=(4.2 * len(ARMS), 4.2))
    for c, (name, dy, te, pf) in enumerate(ARMS):
        frac = 2 * gx * te * dy                           # signed fraction of k_max
        margin = 2 * (pf - 0.5)
        v = np.abs(frac[bmask & np.isfinite(frac)])
        out[name] = dict(pe_voxel_mm=1e3 * dy, te_ms=1e3 * te, pf=pf, margin_of_kmax=margin,
                         median_abs_shift=float(np.median(v)), p90=float(np.percentile(v, 90)), p99=float(np.percentile(v, 99)),
                         brain_fraction_beyond_margin=float(np.mean(v > margin)))
        a_ = fig.add_subplot(1, len(ARMS), c + 1)
        im = a_.imshow(np.where(bmask, frac, np.nan), cmap="RdBu_r", vmin=-0.6, vmax=0.6, extent=[x0, x0 + nx, y0 + ny, y0])
        a_.contour(np.arange(nx) + x0 + 0.5, np.arange(ny) + y0 + 0.5, np.where(bmask, np.abs(frac), 0), [margin], colors="k", linewidths=0.6)
        a_.set_title(f"{name}\n{100 * out[name]['brain_fraction_beyond_margin']:.1f} % of brain beyond the PF margin {margin:.2f}", fontsize=8)
        a_.set_xticks([]); a_.set_yticks([])
    fig.colorbar(im, ax=fig.axes, shrink=0.8, label="echo shift along PE / k_max")
    fig.suptitle("Echo shift along the L-R phase encode from the phantom's field gradient, deep grey nuclei (black: the partial-Fourier margin)", fontsize=10)
    fig.savefig(prefix + ".png", dpi=110)
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    print(json.dumps(out, indent=1), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
