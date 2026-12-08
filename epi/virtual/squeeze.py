"""Geometry check of a 3D EPI against its GRE ideal (allfx.py outputs): head extents per axis and an outline render.

python squeeze.py GRE.npz EPI.npz OUT.png TITLE

Both are placed on the patient's LPS axes from their image headers (render08.volume). The head is each image above
``THRESH`` (default 0.1) of its 99th percentile, holes filled, largest part kept. Prints the extent (mm) along x
(L-R), y (A-P) and z (S-I) of each, over the whole volume and in the mid-axial plane, and the scale along each
axis that best maps the EPI's head profile onto the GRE's (least squares over 0.85-1.15). Draws the GRE and the EPI
in the axial, sagittal and coronal planes of render08, with the GRE head outline in red over both.
"""
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

from render08 import views, volume  # noqa: E402

TH = float(os.environ.get("THRESH", 0.1))


def head(v):
    m = v > TH * np.percentile(v, 99)
    m = np.stack([nd.binary_fill_holes(p) for p in m])
    lab, _ = nd.label(m)
    return lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)


def extent(m, coords, axis):
    idx = np.where(m.any(axis=tuple(i for i in range(m.ndim) if i != axis)))[0]
    return coords[idx[-1]] - coords[idx[0]] + abs(coords[1] - coords[0])


def scale(mg, me, axis):
    """Scale s along ``axis`` that best maps the EPI's head profile onto the GRE's (profiles about their centres)."""
    pg = mg.sum(axis=tuple(i for i in range(mg.ndim) if i != axis)).astype(float)
    pe = me.sum(axis=tuple(i for i in range(me.ndim) if i != axis)).astype(float)
    n = len(pg); c = (n - 1) / 2; u = np.arange(n) - c
    best = min(np.linspace(0.85, 1.15, 301), key=lambda s: np.sum((np.interp(u / s + c, np.arange(n), pe) - pg) ** 2))
    return best


def main(gre, epi, out, title):
    G, z, y, x, d = volume(gre); E, *_ = volume(epi)
    mg, me = head(G), head(E)
    k = int(np.argmin(np.abs(z - (float(d["dgn_z"]) - float(d["centre_z"])))))
    for name, axis, c in (("x (L-R, PE)", 2, x), ("y (A-P, read)", 1, y), ("z (S-I, partitions)", 0, z)):
        print(f"{name}: extent GRE {extent(mg, c, axis):.1f} mm, EPI {extent(me, c, axis):.1f} mm; "
              f"profile scale EPI->GRE {scale(mg, me, axis):.3f}", flush=True)
    for name, axis, c in (("x (L-R, PE)", 1, x), ("y (A-P, read)", 0, y)):
        print(f"mid-axial {name}: GRE {extent(mg[k], c, axis):.1f} mm, EPI {extent(me[k], c, axis):.1f} mm; "
              f"profile scale {scale(mg[k], me[k], axis):.3f}", flush=True)
    a = float((E[mg] @ G[mg]) / (E[mg] @ E[mg]))       # EPI scaled (no shift) onto the GRE over the head
    gv, ev, mv = views(G, z, y, x, z[k], True), views(a * E, z, y, x, z[k], True), views(mg.astype(float), z, y, x, z[k], True)
    rows = 3 if os.environ.get("DIFF", "1") == "1" else 2
    fig, ax = plt.subplots(rows, 3, figsize=(13, 4.25 * rows))
    for c, ((name, g), (_, e), (_, m)) in enumerate(zip(gv, ev, mv)):
        asp = 1.0 if name == "axial" else abs(z[1] - z[0]) / abs(y[1] - y[0])
        top = np.percentile(g, 99.5)
        for r, img in enumerate((g, e, 5 * np.abs(e - g))[:rows]):
            ax[r, c].imshow(img, cmap="gray", vmin=0, vmax=top, aspect=asp, interpolation="nearest")
            if r < 2:
                ax[r, c].contour(m, levels=[0.5], colors="r", linewidths=0.7)
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
        ax[0, c].set_title(name)
    ax[0, 0].set_ylabel("GRE ideal"); ax[1, 0].set_ylabel("EPI (red: GRE head outline)")
    if rows == 3:
        ax[2, 0].set_ylabel("|EPI - GRE| x 5 (same scale)")
    fig.suptitle(title); fig.tight_layout(); fig.savefig(out, dpi=140); print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
