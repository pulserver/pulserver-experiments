"""Leave-one-out montage of 2D all-effects arms (allfx.py outputs): a column per arm, the 08 rows, one slice, one scale.

python render_loo.py OUT.png "label|GRE.npz|EPI.npz" ...

Rows: the arm's GRE ideal (its own field), the EPI, and |EPI - GRE| x 5 inside the brain. The difference is shown only
inside the GRE's head mask eroded by ``ERODE_MM`` (default 6 mm): the scalp and its fat, which the ideal does not
hold and the EPI suppresses, are left out, so what remains is the brain's error. Every column is shown on the grey
scale of the first column's GRE, divided by that column's own GRE N4 receive field; each EPI is scaled (no shift)
onto its GRE over the head. Axial plane through the deep grey nuclei, radiological (patient right on the left).
"""
import os
import sys
import textwrap

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

from pulserver.recon._correct import receive_field  # noqa: E402
from render08 import views, volume  # noqa: E402

ERODE_MM = float(__import__("os").environ.get("ERODE_MM", 6.0))
# BGROW: fraction for an extra background-windowed EPI row; VIEW: axial (default), or for a 3D protocol sagittal or coronal (render08.views); TITLE: the figure's title


def arm(gre_path, epi_path, z0off=None):
    G, z, y, x, dg = volume(gre_path)
    E, *_ = volume(epi_path)
    G, E = np.nan_to_num(G), np.nan_to_num(E)            # slices played on no tissue (KEEPZ) reconstruct as NaN
    if os.environ.get("REGISTER"):                       # REGISTER: the EPI rigidly registered onto its GRE first (render08.registered)
        from render08 import registered
        E = registered(G, E)
    head = G > 0.08 * np.percentile(G, 99)
    E = E * float((E[head] @ G[head]) / (E[head] @ E[head]))
    z0 = float(dg["dgn_z"]) - float(dg["centre_z"]) + (float(z0off) if z0off not in (None, "") else float(os.environ.get("Z0OFF", 0.0)))   # Z0OFF: axial plane offset (mm); a column's own 4th field overrides it
    view = os.environ.get("VIEW", "axial")
    g = dict(views(G, z, y, x, z0, len(z) > 8))[view]
    e = dict(views(E, z, y, x, z0, len(z) > 8))[view]
    field = receive_field(g)
    field = np.ones_like(g) if field is None else np.maximum(field, 0.2)
    g, e = g / field, e / field
    mask = nd.binary_fill_holes(nd.binary_closing(g > 0.08 * np.percentile(g, 99), iterations=3))
    pitch = abs(x[1] - x[0])
    brain = nd.binary_erosion(mask, iterations=max(1, int(round(ERODE_MM / pitch))))
    if os.environ.get("NORMCOL"):                        # NORMCOL: every column on its own GRE's brain 99th percentile (protocols of different signal scale)
        s = float(np.percentile(g[brain], 99)) if brain.any() else 1.0
        g, e = g / s, e / s
    return g, e, np.where(brain, np.abs(e - g), 0.0), mask


def main(out, *specs):
    cols = [s.split("|") for s in specs]
    data = [(c[0], *arm(c[1], c[2], c[3] if len(c) > 3 else None)) for c in cols]
    top = np.percentile(data[0][1][data[0][4]], 99.5)
    bg = float(os.environ.get("BGROW", 0))     # BGROW: a fourth row, the EPI windowed to this fraction of the brain max (ghosts)
    rows = 4 if bg > 0 else 3
    fig, ax = plt.subplots(rows, len(data), figsize=(2.7 * len(data), 2.8 * rows), squeeze=False)
    for c, (lab, g, e, d, _) in enumerate(data):
        for r, img in enumerate((g, e, 5 * d)):
            ax[r, c].imshow(img, cmap="gray", vmin=0, vmax=top, interpolation="nearest")
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
        if bg > 0:
            ax[3, c].imshow(e, cmap="gray", vmin=0, vmax=bg * top, interpolation="nearest")
            ax[3, c].set_xticks([]); ax[3, c].set_yticks([])
        ax[0, c].set_title(lab, fontsize=10)
        left, right = ("A", "P") if os.environ.get("VIEW") == "sagittal" else ("R", "L")      # sagittal columns run +y (posterior)
        ax[0, c].text(0.03, 0.97, left, color="w", transform=ax[0, c].transAxes, va="top", fontsize=8)
        ax[0, c].text(0.97, 0.97, right, color="w", transform=ax[0, c].transAxes, va="top", ha="right", fontsize=8)
    labels = ["GRE ideal", "EPI", f"|EPI - GRE| x 5\n(brain, scalp {ERODE_MM:g} mm off)"]
    if bg > 0:
        labels.append(f"EPI, window {100 * bg:g} %\nof brain max (ghosts)")
    for r, lab in enumerate(labels):
        ax[r, 0].set_ylabel(lab, fontsize=10)
    fig.suptitle(textwrap.fill(os.environ.get("TITLE", "2D HCP 1.6 mm MB5 x R2, 7 T: all effects and each effect left out"),
                              width=18 * max(len(data), 2)), fontsize=12)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
