"""One figure of the released EPI chain on the four fMRI protocols, from the cheap harness outputs.

Columns: 2D HCP-style SMS (cheap2d hcp), 3D 2 mm CAIPI (cheap3d caipi2mm), laminar 3D (lam3d), columnar
3D (col32). Rows: ideal (every line, same coil chain), production solve, |solve - ideal| x5. Axial views,
anterior up, patient right on the left (radiological), as the harness renders draw them.

Usage: python final_figure.py OUT_PNG HCP_NPZ CAIPI2MM_NPZ LAM3D_NPZ COL32_NPZ
"""

import sys

import numpy as np


def axial_2d(path):
    d = np.load(path)
    truth, recon = np.abs(d["truth"]), np.abs(d["production"])
    b = truth.shape[0] // 2                               # middle band of the group through the deep grey nuclei
    # cheap2d hcp reads PE L-R: back to (A-P, L-R), as its own render does
    return np.swapaxes(truth[b], -1, -2), np.swapaxes(recon[b], -1, -2)


def axial_3d(path):
    d = np.load(path)
    truth, recon = np.abs(d["truth"]), np.abs(d["recon"])
    iz = truth.shape[0] // 2
    return truth[iz].T, recon[iz].T


def main(out, hcp, caipi, lam, col):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    columns = [("2D SMS, 1.6 mm\nMB5 x R2, PF", axial_2d(hcp)),
               ("3D EPI, 2 mm\nRy2 x Rz3 CAIPI", axial_3d(caipi)),
               ("laminar 3D, 0.8 mm\nRy3 x Rz2, PF 6/8", axial_3d(lam)),
               ("columnar 3D, 0.5 x 0.5 x 0.8 mm\nR4 x 2, 3 shots, PF 6/8", axial_3d(col))]
    rows = ["ideal", "released chain", "|difference| x5"]
    fig, ax = plt.subplots(3, 4, figsize=(16, 12.5))
    for c, (title, (truth, recon)) in enumerate(columns):
        s = np.quantile(truth, 0.995)
        for r, im in enumerate([truth / s, recon / s, np.abs(recon - truth) / s * 5]):
            a = ax[r, c]
            a.imshow(im, cmap="gray", vmin=0, vmax=1, interpolation="nearest")
            a.set_xticks([]), a.set_yticks([])
            if r == 0:
                a.set_title(title, fontsize=11)
                a.text(3, 10, "R", color="w", fontsize=9)
                a.text(im.shape[1] - 10, 10, "L", color="w", fontsize=9)
            if c == 0:
                a.set_ylabel(rows[r], fontsize=11)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
