"""Position of the background ghosts of a 3D EPI image along its phase encode (diagnostic).

python ghostpos.py EPI.npz OUT.png TITLE [EPI2.npz LABEL2]

For each central partition, the image's high-pass (minus a 3-voxel Gaussian) background, more than 12 voxels outside
the head, is correlated with the head's high-pass image shifted circularly along the phase encode (the axial view's
columns, L-R) by every shift; the mean over partitions is plotted against the shift as a fraction of the PE FOV, with
FOV/2, FOV/3, FOV/4 and FOV/6 marked, next to the middle partition windowed to 10 % of its brain maximum, the head's
edge shifted by FOV/4 and FOV/2 drawn over it.
"""
import sys

import matplotlib
import numpy as np
from scipy import ndimage as nd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from render08 import volume  # noqa: E402


def curve(path):
    E, *_ = volume(path)
    out = []
    for k in range(4, E.shape[0] - 4):
        S = E[k]
        head = nd.binary_fill_holes(S > 0.08 * np.percentile(S, 99))
        bg = ~nd.binary_dilation(head, iterations=12)
        hp = S - nd.gaussian_filter(S, 3)
        H = np.where(head, hp, 0)
        out.append([np.corrcoef(hp[bg], np.roll(H, s, axis=1)[bg])[0, 1] for s in range(1, S.shape[1])])
    return E, np.nanmean(out, 0)


def main(path, out, title, path2=None, label2=None):
    E, c = curve(path)
    N = E.shape[2]
    k = E.shape[0] // 2
    S = E[k]
    head = nd.binary_fill_holes(S > 0.08 * np.percentile(S, 99))
    edge = head ^ nd.binary_erosion(head)
    fig, ax = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw=dict(width_ratios=[1, 1.4]))
    ax[0].imshow(S, cmap="gray", vmin=0, vmax=0.1 * np.percentile(S[head], 99.5))
    for frac, col in ((4, "tab:orange"), (2, "tab:red")):
        for sgn in (1, -1):
            yy, xx = np.nonzero(np.roll(edge, sgn * int(round(N / frac)), axis=1))
            ax[0].plot(xx, yy, ",", color=col, alpha=0.5)
    ax[0].set_title("middle partition, window 10 % of brain max\nhead edge shifted by FOV/4 (orange), FOV/2 (red)", fontsize=9)
    ax[0].set_xticks([]); ax[0].set_yticks([])
    f = np.arange(1, N) / N
    ax[1].plot(f, c, label=title.split(":")[0] if path2 else "image")
    if path2:
        _, c2 = curve(path2)
        ax[1].plot(f, c2, label=label2)
        ax[1].legend(fontsize=8)
    for k_ in (2, 3, 4, 6):
        for v in (1 / k_, 1 - 1 / k_):
            ax[1].axvline(v, color="0.6", ls=":", lw=0.8)
        ax[1].text(1 / k_, ax[1].get_ylim()[1], f"FOV/{k_}", fontsize=8, ha="center", va="bottom")
    ax[1].set_xlabel("shift along PE / PE FOV"); ax[1].set_ylabel("correlation (high-pass background vs shifted head)")
    fig.suptitle(title, fontsize=11)
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
