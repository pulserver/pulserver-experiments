"""Temporal mean, temporal standard deviation and tSNR of a multi-volume allfx.py 2D run, every slice of its band group.

python tsnr.py OUT.png RUN.npz [DROP]

The images of the run's last series are grouped by slice position and stacked over repetitions; the first DROP
(default 2) volumes, still approaching the steady state, are left out. Rows: temporal mean, temporal standard
deviation, tSNR (mean / std) inside the head (mean above 8 % of its 99th percentile). Columns: slices, inferior to
superior. Radiological orientation as render08 draws it.
"""
import json
import os
import sys
import textwrap

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def main(out, path, drop=2):
    d = np.load(path, allow_pickle=True)
    heads = json.loads(str(d["heads"]))
    last = max(h["series"] for h in heads)
    by = {}
    for data, h in zip(d["images"], heads):
        if h["series"] != last:
            continue
        a = np.abs(np.asarray(data)).astype(np.float32)
        a = np.sqrt((a.reshape(-1, *a.shape[-2:]) ** 2).sum(0))
        by.setdefault(round(float(np.dot(h["position"], h["slice_dir"])), 1), []).append((h["rep"], a))
    zs = sorted(by)
    n = min(len(by[z]) for z in zs)
    fig, ax = plt.subplots(3, len(zs), figsize=(3.0 * len(zs), 9.6), squeeze=False)
    for c, z in enumerate(zs):
        stack = np.stack([a for _, a in sorted(by[z], key=lambda e: e[0])][int(drop):])
        mean, std = stack.mean(0), stack.std(0)
        head = mean > 0.08 * np.percentile(mean, 99)
        t = np.where(head, mean / np.maximum(std, 1e-12), 0.0)
        for r, (img, cmap, vmax) in enumerate(((mean, "gray", np.percentile(mean, 99.5)),
                                               (std, "magma", np.percentile(std[head], 99) if head.any() else None),
                                               (t, "viridis", np.percentile(t[head], 99) if head.any() else None))):
            im = ax[r, c].imshow(img, cmap=cmap, vmin=0, vmax=vmax, interpolation="nearest")
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if c == len(zs) - 1:
                fig.colorbar(im, ax=ax[r, c], fraction=0.046)
        ax[0, c].set_title(f"z {z:+.1f} mm")
        print(f"slice z {z:+.1f} mm: {len(stack)} volumes, median tSNR in the head {float(np.median(t[head])):.1f}", flush=True)
    for r, name in enumerate(("temporal mean", "temporal std", "tSNR")):
        ax[r, 0].set_ylabel(name)
    fig.suptitle(textwrap.fill(os.environ.get("TITLE", f"{os.path.basename(path)}: {n} volumes, first {drop} dropped"), 110))
    fig.tight_layout()
    fig.savefig(out, dpi=110)


if __name__ == "__main__":
    main(*sys.argv[1:])
