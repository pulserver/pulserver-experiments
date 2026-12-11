"""Native-pixel zoom tiles of an allfx.py 3D run beside its GRE: occipital cortex and insula, axial plane of render_loo.

python zoomtiles.py OUT.png GRE.npz EPI.npz [ZOOM]

Each tile is a TILE_MM (default 48 mm) square of the axial plane through the deep grey nuclei, cut from the grid the
images are on, enlarged by the integer ZOOM (default 4) with nearest-neighbour repetition, so one image pixel is
ZOOM x ZOOM screen pixels; the figure is drawn with ``figimage`` at its own pixel size (no resampling by matplotlib).
Tiles: occipital cortex (midline, posterior edge of the head), the patient's right and left insula (half way from
the midline to the head's lateral edge, at the head's A-P middle). The EPI is scaled (no shift) onto the GRE over the
head; both are divided by the GRE's N4 receive field and share the GRE's grey scale. Columns: GRE | EPI per region.
"""
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pulserver.recon._correct import receive_field  # noqa: E402
from render08 import views, volume  # noqa: E402


def main(out, gre_path, epi_path, zoom=4):
    zoom, tile_mm = int(zoom), float(os.environ.get("TILE_MM", 48.0))
    G, z, y, x, dg = volume(gre_path)
    E, *_ = volume(epi_path)
    if os.environ.get("REGISTER"):                       # REGISTER: the EPI rigidly registered onto its GRE first (render08.registered)
        from render08 import registered
        G = np.nan_to_num(G); E = registered(G, E)
    head3 = G > 0.08 * np.percentile(G, 99)
    E = E * float((E[head3] @ G[head3]) / (E[head3] @ E[head3]))
    z0 = float(dg["dgn_z"]) - float(dg["centre_z"])
    g, e = dict(views(G, z, y, x, z0, True))["axial"], dict(views(E, z, y, x, z0, True))["axial"]
    field = receive_field(g)
    field = np.ones_like(g) if field is None else np.maximum(field, 0.2)
    g, e = g / field, e / field
    head = g > 0.08 * np.percentile(g, 99)
    rows, cols = np.nonzero(head)
    dy, dx = abs(float(y[1] - y[0])), abs(float(x[1] - x[0]))
    h, w = int(round(tile_mm / dy)), int(round(tile_mm / dx))
    mid_c, mid_r = int(round(0.5 * (cols.min() + cols.max()))), int(round(0.5 * (rows.min() + rows.max())))
    half_w = 0.5 * (cols.max() - cols.min())
    centres = {"occipital": (rows.max() - h // 2, mid_c),
               "right insula": (mid_r, int(round(mid_c - 0.5 * half_w))),
               "left insula": (mid_r, int(round(mid_c + 0.5 * half_w)))}
    vmax = float(np.percentile(g[head], 99.5))
    tiles = []
    for name, (r, c) in centres.items():
        r0 = int(np.clip(r - h // 2, 0, g.shape[0] - h)); c0 = int(np.clip(c - w // 2, 0, g.shape[1] - w))
        for label, img in (("GRE", g), ("EPI", e)):
            t = np.clip(img[r0:r0 + h, c0:c0 + w] / vmax, 0, 1)
            tiles.append((f"{name}: {label}", np.kron(t, np.ones((zoom, zoom), np.float32))))
        print(f"{name}: rows {r0}:{r0 + h}, cols {c0}:{c0 + w} of the {g.shape} axial plane "
              f"({dy:.2f} x {dx:.2f} mm pixels, x{zoom})", flush=True)
    gap, top = 8, 28
    th, tw = tiles[0][1].shape
    W, H = len(tiles) * tw + (len(tiles) + 1) * gap, th + top + gap
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="black")
    for i, (label, t) in enumerate(tiles):
        x0 = gap + i * (tw + gap)
        fig.figimage(np.stack([t] * 3, -1), xo=x0, yo=gap, origin="upper")
        fig.text((x0 + 2) / W, (H - 4) / H, label, color="white", fontsize=9, va="top")
    fig.savefig(out, dpi=100, facecolor="black")


if __name__ == "__main__":
    main(*sys.argv[1:])
