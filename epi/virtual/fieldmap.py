"""The phantom's off-resonance (Hz) on one 2D slice of an allfx.py protocol, as the simulator plays it (diagnostic).

python fieldmap.py PROTOCOL OUT_PREFIX Z_OFFSET_MM

The water entries of the phantom (``allfx.tissue``: shimmed BrainWeb with cavities at FIELD, the fat removed by its
chemical shift) within half the slice thickness of the plane Z_OFFSET_MM from the deep grey nuclei are binned on a
2 mm in-plane grid, density-weighted mean frequency per cell (``numpy.bincount``: a display average, not a numerical
routine of the reconstruction). Writes OUT_PREFIX.png (radiological, colour bar in Hz) and OUT_PREFIX.json with the
extremes in the regions of the ear canals (|x| > 45 mm, |y| < 30 mm) and of the frontal / sphenoid sinuses
(|x| < 25 mm, anterior of y = -35 mm), physical axes as allfx places the head (x L-R, y A-P with +y posterior).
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
import harness as H  # noqa: E402


def main(protocol, prefix, offset_mm):
    p = dict(allfx.PROTOCOLS[protocol])
    t = allfx.tissue(p, gre=False)
    pos = np.asarray(t.positions) * 1e3
    f = np.asarray(t.frequency, float)
    rho = np.abs(np.asarray(t.density, float))
    plane = allfx.DGN_Z - p["centre_z"] + float(offset_mm)
    water = f > -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
    sel = water & (np.abs(pos[:, 2] - plane) <= 0.5e3 * p["slice_thickness"]) & (rho > 0)
    x, y = pos[sel, 0], pos[sel, 1]
    edges = np.arange(-120, 121, 2.0)                  # 2 mm cells: the 1 mm entry lattice leaves empty 1 mm cells
    ix, iy = np.digitize(x, edges) - 1, np.digitize(y, edges) - 1
    n = len(edges) - 1
    flat = iy * n + ix
    w = np.bincount(flat, rho[sel], n * n); s = np.bincount(flat, rho[sel] * f[sel], n * n)
    hz = np.where(w > 0, s / np.maximum(w, 1e-30), np.nan).reshape(n, n)
    cx = 0.5 * (edges[1:] + edges[:-1])
    X, Y = np.meshgrid(cx, cx)
    regions = {"ear canals (|x| > 45, |y| < 30 mm)": (np.abs(X) > 45) & (np.abs(Y) < 30),
               "frontal / sphenoid sinuses (|x| < 25 mm, y < -35 mm)": (np.abs(X) < 25) & (Y < -35)}
    out = dict(plane_mm_from_deep_grey=float(offset_mm), field_t=H.FIELD)
    for name, m in regions.items():
        v = np.where(m, hz, np.nan)
        if np.all(np.isnan(v)):
            continue
        lo, hi = np.nanargmin(v), np.nanargmax(v)
        out[name] = dict(min_hz=float(np.nanmin(v)), at_min_mm=[float(X.flat[lo]), float(Y.flat[lo])],
                         max_hz=float(np.nanmax(v)), at_max_mm=[float(X.flat[hi]), float(Y.flat[hi])],
                         p1_hz=float(np.nanpercentile(v, 1)), p99_hz=float(np.nanpercentile(v, 99)))
    out["whole slice"] = dict(p1_hz=float(np.nanpercentile(hz, 1)), p99_hz=float(np.nanpercentile(hz, 99)))
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    lim = float(np.nanpercentile(np.abs(hz), 99.5))
    fig, ax = plt.subplots(figsize=(6.2, 5.6))
    im = ax.imshow(hz, cmap="RdBu_r", vmin=-lim, vmax=lim, extent=(edges[0], edges[-1], edges[-1], edges[0]))
    for name, m in regions.items():
        ax.contour(cx, cx, m.astype(float), [0.5], colors="k", linewidths=0.6)
    ax.set_xlabel("x (mm), patient right on the left"); ax.set_ylabel("y (mm), anterior up")
    ax.text(-115, -110, "R"); ax.text(108, -110, "L")
    fig.colorbar(im, ax=ax, label="off-resonance (Hz)")
    ax.set_title(f"{protocol}: phantom field, slice {float(offset_mm):+.1f} mm from the deep grey nuclei", fontsize=9)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=120)
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
