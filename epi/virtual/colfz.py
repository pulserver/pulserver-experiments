"""Native-pixel tiles of the reduced-FOV col2d (Feinberg 2018) beside the whole-head col2d, deep grey nuclei plane.

python colfz.py OUT_FOV.png OUT_OCC.png FZ_GRE.npz FZ_EPI.npz COL_GRE.npz COL_EPI.npz [ZOOM]

The reduced FOV is centred at the isocentre, so the head folds into it along the A-P phase encode; a FOV placed over
the occipital pole is the same k-space with the image shifted circularly, so the planes are rolled along A-P until the
posterior scalp sits ROLL_MARGIN_MM (default 5) inside the posterior edge. The posterior scalp is read from the
whole-head col2d GRE (same plane, same physical frame). Every EPI is rigidly registered onto its own GRE
(render08.registered: bartorch.tools.register_affine + affine_transform), scaled onto it over the head, and both are
divided by the GRE's N4 receive field (pulserver.recon._correct.receive_field); one image pixel is ZOOM x ZOOM screen
pixels (nearest-neighbour repetition, figimage, no resampling).
OUT_FOV: the whole reduced FOV, GRE | EPI | |EPI - GRE| x 5. OUT_OCC: a TILE_MM square at the occipital pole (midline,
posterior edge), GRE | EPI of the whole-head col2d and of the reduced FOV.
"""
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pulserver.recon._correct import receive_field  # noqa: E402
from render08 import registered, views, volume  # noqa: E402


def plane(gre_path, epi_path):
    G, z, y, x, dg = volume(gre_path)
    E, *_ = volume(epi_path)
    G = np.nan_to_num(G); E = registered(G, np.nan_to_num(E))
    head3 = G > 0.08 * np.percentile(G, 99)
    E = E * float((E[head3] @ G[head3]) / (E[head3] @ E[head3]))
    z0 = float(dg["dgn_z"]) - float(dg["centre_z"])
    g, e = dict(views(G, z, y, x, z0, False))["axial"], dict(views(E, z, y, x, z0, False))["axial"]
    field = receive_field(g)
    field = np.ones_like(g) if field is None else np.maximum(field, 0.2)
    return g / field, e / field, y, x


def show(out, tiles, zoom):
    tiles = [(lab, np.kron(t, np.ones((zoom, zoom), np.float32))) for lab, t in tiles]
    gap, top = 8, 28
    W = sum(t.shape[1] for _, t in tiles) + (len(tiles) + 1) * gap
    H = max(t.shape[0] for _, t in tiles) + top + gap
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="black")
    x0 = gap
    for label, t in tiles:
        fig.figimage(np.stack([t] * 3, -1), xo=x0, yo=H - top - t.shape[0], origin="upper")
        fig.text((x0 + 2) / W, (H - 4) / H, label, color="white", fontsize=9, va="top")
        x0 += t.shape[1] + gap
    fig.savefig(out, dpi=100, facecolor="black")


def main(out_fov, out_occ, fz_gre, fz_epi, col_gre, col_epi, zoom=4):
    zoom, tile_mm, margin = int(zoom), float(os.environ.get("TILE_MM", 48.0)), float(os.environ.get("ROLL_MARGIN_MM", 5.0))
    cg, ce, cy, cx = plane(col_gre, col_epi)
    chead = cg > 0.08 * np.percentile(cg, 99)
    y_post = float(cy[np.nonzero(chead.any(1))[0].max()])          # rows +y: posterior down
    g, e, y, x = plane(fz_gre, fz_epi)
    dy, dx = abs(float(y[1] - y[0])), abs(float(x[1] - x[0]))
    ny, fov = len(y), len(y) * dy
    y_w = (y_post - y[0]) % fov + y[0]                             # the posterior scalp folded into the FOV
    k = (ny - 1 - int(round(margin / dy))) - int(np.argmin(np.abs(y - y_w)))
    g, e = np.roll(g, k, 0), np.roll(e, k, 0)
    print(f"posterior scalp at y {y_post:.1f} mm folds to {y_w:.1f} mm; rolled {k} rows ({k * dy:.1f} mm)", flush=True)
    head = g > 0.08 * np.percentile(g, 99)
    vmax = float(np.percentile(g[head], 99.5))
    n = lambda a, v: np.clip(a / v, 0, 1)                           # noqa: E731
    show(out_fov, [("reduced FOV: GRE", n(g, vmax)), ("reduced FOV: EPI", n(e, vmax)),
                   ("|EPI - GRE| x 5", n(5 * np.abs(e - g), vmax))], zoom)
    tiles = []
    for name, (gi, ei, xi, r_post) in (("whole-head col2d", (cg, ce, cx, np.nonzero(chead.any(1))[0].max())),
                                       ("Feinberg reduced FOV", (g, e, x, ny - 1 - int(round(margin / dy))))):
        hi = gi > 0.08 * np.percentile(gi, 99)
        vi = float(np.percentile(gi[hi], 99.5))
        h, w = int(round(tile_mm / dy)), int(round(tile_mm / dx))
        r0 = int(np.clip(r_post - h + int(round(margin / dy)), 0, gi.shape[0] - h))
        c0 = int(np.clip(int(np.argmin(np.abs(xi))) - w // 2, 0, gi.shape[1] - w))
        for lab, img in (("GRE", gi), ("EPI", ei)):
            tiles.append((f"{name}: {lab}", n(img[r0:r0 + h, c0:c0 + w], vi)))
        print(f"{name}: rows {r0}:{r0 + h}, cols {c0}:{c0 + w} of {gi.shape}", flush=True)
    show(out_occ, tiles, zoom)


if __name__ == "__main__":
    main(*sys.argv[1:])
