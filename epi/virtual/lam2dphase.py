"""lam2d posterior darkening through the recon's stages, odd/even phase correction on and off (diagnostic, recon only).

python lam2dphase.py OUT_PREFIX GRE.npz EPI_PC.npz EPI_NOPC.npz DUMP_PC DUMP_NOPC

EPI_PC / EPI_NOPC: the lam2d close-out raw reconstructed on pulserver main with the odd/even phase correction on and
off (unfoldarm.py NOPHASECORR=1: reversed lines flipped only); DUMP_*: their unfoldarm.py DUMP directories. Per plane
(deep grey nuclei and its MB2 partner): the SBRef (EpiRecon.image, set 4), the single-band calibration image (the image
the calibration slice's N4 receive field is measured on), the MB image after the slice/GRAPPA unfold (EpiRecon.image,
set 0, last repetition) and the final image, each over the registered GRE, with phase correction on and off; then the
same images windowed at 10 % of the brain maximum (ghosts), and the A-P profiles (median over the brain's L-R) of every
ratio. Every recon-grid image is laid onto the displayed plane by the flip/transpose (and, for single-plane images, the
slice) that best matches the displayed final EPI, and scaled onto the GRE over the brain (least squares, no shift).
Also the odd/even phase the correction applied to every reversed line (EpiPhaseCorrection._corrected's coefficients,
c0 + c1 x over the readout coordinate x in [-1, 1], bartorch.tools.correct_lines), drawn along the readout (A-P).
"""
import glob
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lam2dstep import apply, orient  # noqa: E402
from render08 import registered, views, volume  # noqa: E402

PLANES = (("deep grey nuclei plane", 0.0), ("MB2 partner (DGN -16 mm)", -16.0))


def best(cands, ref):
    """The candidate (2D, recon grid) and orientation that best match ``ref``: (image on ref's layout, r)."""
    top = None
    for a in cands:
        how, r = orient(a, ref)
        if how is not None and (top is None or r > top[1]):
            top = (apply(a, how), r)
    return top


def planes_of(path):
    a = np.load(path)[list(np.load(path).files)[0]]
    a = np.abs(np.asarray(a))
    a = a.reshape(-1, *a.shape[-2:])
    return [a[i] for i in range(a.shape[0])]


def main(prefix, gre, epi_pc, epi_nopc, dump_pc, dump_nopc):
    G, z, y, x, dg = volume(gre)
    G = np.nan_to_num(G)
    finals = {}
    for tag, path in (("on", epi_pc), ("off", epi_nopc)):
        E, *_ = volume(path)
        E = registered(G, np.nan_to_num(E))
        finals[tag] = E
    reps = sorted(glob.glob(os.path.join(dump_pc, "image_set0_slice0_rep*.npz")))
    mb_on = planes_of(reps[-1])
    mb_off = planes_of(sorted(glob.glob(os.path.join(dump_nopc, "image_set0_slice0_rep*.npz")))[-1])
    sb = sum((planes_of(f) for f in sorted(glob.glob(os.path.join(dump_pc, "image_set4_*.npz")))), [])
    sb_off = sum((planes_of(f) for f in sorted(glob.glob(os.path.join(dump_nopc, "image_set4_*.npz")))), [])
    cal = [np.load(f)["arg0"] for f in sorted(glob.glob(os.path.join(dump_pc, "receive_field_*.npz")))]
    out, rows = {}, []
    for name, off in PLANES:
        z0 = float(dg["dgn_z"]) - float(dg["centre_z"]) + off
        g = dict(views(G, z, y, x, z0, False))["axial"]
        ref = dict(views(finals["on"], z, y, x, z0, False))["axial"]
        brain = nd.binary_erosion(g > 0.15 * np.percentile(g, 99), iterations=6)
        fit = lambda a: np.abs(a) * float(np.abs(a)[brain] @ g[brain] / max(np.abs(a)[brain] @ np.abs(a)[brain], 1e-30))  # noqa: E731
        stages = [("SBRef", best(sb, ref)), ("single-band calibration", best(cal, ref)),
                  ("MB after unfold", best(mb_on, ref)), ("final (phase corr. on)", (ref, 1.0)),
                  ("SBRef, phase corr. off", best(sb_off, ref)), ("MB after unfold, phase corr. off", best(mb_off, ref)),
                  ("final, phase corr. off", (dict(views(finals["off"], z, y, x, z0, False))["axial"], 1.0))]
        imgs = [(lab, fit(a), r) for lab, (a, r) in stages]
        prof = {lab: np.nanmedian(np.where(brain, a / np.maximum(g, 1e-30), np.nan), axis=1) for lab, a, _ in imgs}
        post, ant = (y > 20) & (y < 70), (y > -60) & (y < -10)
        out[name] = {lab: dict(match_r=round(float(r), 3), anterior_median=round(float(np.nanmedian(prof[lab][ant])), 3),
                               posterior_median=round(float(np.nanmedian(prof[lab][post])), 3)) for lab, _, r in imgs}
        rows.append((name, g, brain, imgs, prof))
    ph = np.load(os.path.join(dump_pc, "oddeven_lines.npz"))["coefficients"]
    xr = np.linspace(-1, 1, 310)
    curves = np.angle(np.exp(1j * (ph[:, :1] + ph[:, 1:2] * xr[None]))) if ph.shape[1] >= 2 else None
    out["odd_even_phase"] = dict(lines=int(ph.shape[0]),
                                 linear_term_rad_p50=float(np.median(np.abs(ph[:, 1]))) if ph.shape[1] >= 2 else None,
                                 linear_term_rad_max=float(np.max(np.abs(ph[:, 1]))) if ph.shape[1] >= 2 else None,
                                 constant_wrapped_rad_p50=float(np.median(np.abs(np.angle(np.exp(1j * ph[:, 0]))))))
    n = len(rows[0][3])
    fig, ax = plt.subplots(2 * len(rows) + 1, n + 1, figsize=(2.6 * (n + 1), 2.9 * (2 * len(rows) + 1)), squeeze=False)
    for r_, (name, g, brain, imgs, prof) in enumerate(rows):
        for c, (lab, a, r) in enumerate(imgs):
            rat = np.where(brain, a / np.maximum(g, 1e-30), np.nan)
            ax[2 * r_, c].imshow(rat, cmap="RdBu_r", vmin=0.5, vmax=1.5)
            ax[2 * r_, c].set_title(f"{lab} / GRE", fontsize=7)
            ax[2 * r_ + 1, c].imshow(np.clip(a / (0.1 * np.percentile(a[brain], 99)), 0, 1), cmap="gray")
            ax[2 * r_ + 1, c].set_title(f"{lab}, 10 % window", fontsize=7)
        for lab, v in prof.items():
            ax[2 * r_, n].plot(v, np.arange(len(v)), lw=0.8, label=lab)
        ax[2 * r_, n].invert_yaxis(); ax[2 * r_, n].set_xlim(0.2, 1.6); ax[2 * r_, n].set_title("A-P profiles of the ratios", fontsize=7)
        ax[2 * r_, n].legend(fontsize=4.5, loc="lower left")
        ax[2 * r_, 0].set_ylabel(name, fontsize=8); ax[2 * r_ + 1, n].axis("off")
        for a_ in ax[2 * r_].tolist()[:n] + ax[2 * r_ + 1].tolist()[:n]:
            a_.set_xticks([]); a_.set_yticks([])
    a_ = ax[-1, 0]
    if curves is not None:
        a_.plot(xr, curves.T, color="k", alpha=0.05, lw=0.5)
        a_.set_xlabel("readout coordinate (A-P across the FOV)", fontsize=7); a_.set_ylabel("odd/even phase (rad)", fontsize=7)
        a_.set_title(f"odd/even phase applied to each of {ph.shape[0]} reversed lines", fontsize=7)
    for a_ in ax[-1, 1:]:
        a_.axis("off")
    fig.suptitle("lam2d posterior darkening through the recon's stages, odd/even phase correction on and off (each over its registered GRE)", fontsize=9)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=110)
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    print(json.dumps(out, indent=1), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
