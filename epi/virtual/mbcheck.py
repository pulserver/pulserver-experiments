"""lam2d posterior darkening: the close-out MB2 arm beside MB1 and MB2 with the field off (diagnostic).

[TITLE=...] python mbcheck.py OUT_PREFIX "label|GRE.npz|EPI.npz" ...

Deep grey nuclei plane, last volume. Per arm: EPI / GRE (EPI rigidly registered onto its own GRE, render08.registered:
bartorch register_affine + affine_transform; scaled onto it over the brain, least squares, no shift), the EPI windowed
at 10 % of the brain maximum (ghosts), and the A-P profile of the ratio (median over the brain's L-R); the medians over
anterior (y -60..-10 mm) and posterior (y +20..+70 mm) go to OUT_PREFIX.json.
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

from render08 import registered, views, volume  # noqa: E402


def main(prefix, *specs):
    arms, out = [], {}
    for spec in specs:
        lab, gre, epi = spec.split("|")
        G, z, y, x, dg = volume(gre); G = np.nan_to_num(G)
        E, *_ = volume(epi); E = registered(G, np.nan_to_num(E))
        z0 = float(dg["dgn_z"]) - float(dg["centre_z"])
        g, e = dict(views(G, z, y, x, z0, False))["axial"], dict(views(E, z, y, x, z0, False))["axial"]
        brain = nd.binary_erosion(g > 0.15 * np.percentile(g, 99), iterations=6)
        e = e * float(e[brain] @ g[brain] / (e[brain] @ e[brain]))
        ratio = np.where(brain, e / np.maximum(g, 1e-30), np.nan)
        prof = np.nanmedian(ratio, axis=1)
        out[lab] = dict(anterior=round(float(np.nanmedian(prof[(y > -60) & (y < -10)])), 3),
                        posterior=round(float(np.nanmedian(prof[(y > 20) & (y < 70)])), 3))
        arms.append((lab, ratio, np.clip(e / (0.1 * np.percentile(e[brain], 99)), 0, 1), prof))
    fig, ax = plt.subplots(2, len(arms) + 1, figsize=(3.2 * (len(arms) + 1), 7), squeeze=False)
    for c, (lab, ratio, win, prof) in enumerate(arms):
        ax[0, c].imshow(ratio, cmap="RdBu_r", vmin=0.5, vmax=1.5); ax[0, c].set_title(f"{lab}: EPI / GRE", fontsize=8)
        ax[1, c].imshow(win, cmap="gray"); ax[1, c].set_title(f"{lab}: EPI, 10 % window", fontsize=8)
        ax[0, -1].plot(prof, np.arange(len(prof)), lw=0.9, label=lab)
        for a in (ax[0, c], ax[1, c]):
            a.set_xticks([]); a.set_yticks([])
    ax[0, -1].invert_yaxis(); ax[0, -1].set_xlim(0.2, 1.6); ax[0, -1].legend(fontsize=6); ax[0, -1].set_title("A-P profiles of EPI / GRE", fontsize=8)
    ax[1, -1].axis("off")
    fig.suptitle(os.environ.get("TITLE", "lam2d deep grey nuclei, last of 8 volumes: close-out MB2 against MB1 and MB2 with the field off"), fontsize=9)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=110)
    json.dump(out, open(prefix + ".json", "w"), indent=1); print(json.dumps(out, indent=1), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
