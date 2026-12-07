"""One figure of the released EPI chain on the four fMRI protocols, from the cheap harness outputs.

Blocks: 2D HCP-style SMS (cheap2d hcp, axial), 3D 2 mm CAIPI (cheap3d caipi2mm), laminar 3D (lam3d),
columnar 3D (col32), the 3D ones in axial, coronal and sagittal views. Rows per block: ideal (every line,
same coil chain), production solve, |solve - ideal| x5. Axial anterior up, patient right on the left
(radiological); coronal and sagittal superior up, as the harness renders draw them.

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


def views_3d(path):
    """Axial (centre partition), coronal (10 mm posterior of centre) and sagittal (centre), as cheap3d renders them."""
    d = np.load(path)
    truth, recon = np.abs(d["truth"]), np.abs(d["recon"])
    vz, vy, vx = (float(v) for v in d["voxel"])
    nz, ny, nx = truth.shape
    iz, ipe, iro = nz // 2, ny // 2, nx // 2 + int(round(10 / vx))

    def cut(v):
        return [v[iz].T, v[:, :, iro][::-1], v[:, ipe, :][::-1]]

    return cut(truth), cut(recon), [vx / vy, vz / vx, vz / vy]


def main(out, hcp, caipi, lam, col):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t2, r2 = axial_2d(hcp)
    blocks = [("2D SMS, 1.6 mm, MB5 x R2, PF", [t2], [r2], [1.0]),
              ("3D EPI, 2 mm, Ry2 x Rz4 CAIPI", *views_3d(caipi)),
              ("laminar 3D, 0.8 mm, Ry3 x Rz2, PF 6/8", *views_3d(lam)),
              ("columnar 3D, 0.5 x 0.5 x 0.8 mm, R4 x 2, 3 shots, PF 6/8", *views_3d(col))]
    rows = ["ideal", "released chain", "|difference| x5"]
    titles = ["axial", "coronal", "sagittal"]
    fig, ax = plt.subplots(3 * len(blocks), 3, figsize=(13, 4.0 * 3 * len(blocks) / 1.6))
    for b, (name, truths, recons, aspects) in enumerate(blocks):
        s = np.quantile(truths[0], 0.995)
        for v in range(3):
            for r in range(3):
                a = ax[3 * b + r, v]
                a.set_xticks([]), a.set_yticks([])
                if v >= len(truths):
                    a.axis("off")
                    continue
                truth, recon = truths[v], recons[v]
                im = [truth / s, recon / s, np.abs(recon - truth) / s * 5][r]
                a.imshow(im, cmap="gray", vmin=0, vmax=1, aspect=aspects[v], interpolation="nearest")
                if r == 0:
                    a.set_title(f"{name}: {titles[v]}" if v == 0 else titles[v], fontsize=10, loc="left" if v == 0 else "center")
                if v == 0:
                    a.set_ylabel(rows[r], fontsize=10)
                if r == 0 and v == 0:
                    a.text(3, 10, "R", color="w", fontsize=9)
                    a.text(im.shape[1] - 10, 10, "L", color="w", fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
