"""Field-pair images and fitted fields with and without fat (diagnostic render).

python pairfat.py FAT_FIELD.npz NOFAT_FIELD.npz OUT.png TITLE      the _field.npz effarms.py writes (image, reverse,
fitted_hz, true_hz, mask)

Rows: with fat, without fat. Columns: forward and reversed pair images (middle plane, root sum of squares as the plugin
fits them), the fitted (HySCO) field, the true field, fitted - true, in Hz on one colour scale.
"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def main(fat, nofat, out, title):
    rows = [np.load(p, allow_pickle=True) for p in (fat, nofat)]
    k = rows[0]["fitted_hz"].shape[0] // 2
    lim = float(np.percentile(np.abs(rows[0]["true_hz"][rows[0]["mask"].astype(bool)]), 99))
    fig, ax = plt.subplots(2, 5, figsize=(15, 6.4))
    import os
    labels = os.environ.get("ROWS", "with fat|no fat").split("|")      # ROWS: the two row labels, "|"-separated
    for r, (d, lab) in enumerate(zip(rows, labels)):
        m = d["mask"].astype(bool)[k]
        for c, img in enumerate((d["image"][k], d["reverse"][k])):
            ax[r, c].imshow(img, cmap="gray", vmin=0, vmax=np.percentile(d["image"], 99.5))
        for c, img in zip((2, 3, 4), (d["fitted_hz"][k], d["true_hz"][k], d["fitted_hz"][k] - d["true_hz"][k])):
            im = ax[r, c].imshow(np.where(m, img, np.nan), cmap="RdBu_r", vmin=-lim, vmax=lim, interpolation="nearest")
        ax[r, 0].set_ylabel(lab, fontsize=11)
    for c, lab in enumerate(("pair forward", "pair reversed", "pair fit (HySCO), Hz", "true field, Hz", "fit - true, Hz")):
        ax[0, c].set_title(lab, fontsize=10)
    for a in ax.ravel():
        a.set_xticks([]); a.set_yticks([])
    fig.colorbar(im, ax=ax[:, 2:], shrink=0.8, label="Hz")
    fig.suptitle(title, fontsize=12)
    fig.savefig(out, dpi=130, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:5])
