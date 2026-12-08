"""Coil-map crop variants on one HCP all-effects run, reconstructed on the CPU, against its GRE ideal (prototype).

python cropvariants.py RUN_DIR GRE.npz OUT_DIR OUT.png

Four reconstructions of RUN_DIR (an allfx.py work directory) by ``EpiRecon`` on the CPU: the crop off
(``EPI_MAP_CROP`` None), the crop at 0.8 as ``bartorch.apps._calibration._support`` builds it, and two prototype
supports patched over ``_support``, each from the same ESPIRiT eigenvalue map (``tools.ecalib``, the calibration
size and kernel ``_support`` uses) above 0.8, then grown by the margin pulserver passes (a ball, as ``_support``):

- V1: each plane's mask replaced by its convex hull (``scipy.spatial.ConvexHull``);
- V2: each plane's mask closed with a disc of ``CLOSE`` voxels (default 10) and its holes filled.

Rows: the GRE ideal, the EPI, |EPI - GRE| x 5 inside the brain (render_loo.arm: head mask eroded 6 mm) on the
deep-grey slice, and the support of the inferior slice of the band group (the map fit whose SBRef matches the
lowest EPI slice). These supports are harness prototypes, not pulserver or bartorch code.
"""
import glob
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from scipy import ndimage as nd  # noqa: E402
from scipy.spatial import ConvexHull  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))
import bartorch  # noqa: E402
import harness as H  # noqa: E402
from bartorch import apps, tools  # noqa: E402
from bartorch.apps import _calibration as C  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402
from render_loo import arm  # noqa: E402

CLOSE = int(os.environ.get("CLOSE", 10))
_SUPPORT = C._support
SUPPORTS = []                                            # (eigen-mask plane, final support plane, SBRef RSS) per fit


def eigen_mask(volume, size, crop):
    calib = min(size, C.CROP_CALIBRATION, *(n for n in volume.shape[1:] if n > 1))
    _, eig = tools.ecalib(volume, maps=1, calib_size=calib, kernel_size=min(C.CROP_KERNEL, (calib - 1) // 2),
                          return_eigenvalues=True)
    return eig.reshape(volume.shape[1:]).abs().numpy() > crop


def hull(plane):
    pts = np.argwhere(plane)
    if len(pts) < 3:
        return plane
    h = ConvexHull(pts)
    yy, xx = np.mgrid[:plane.shape[0], :plane.shape[1]]
    return MPath(pts[h.vertices]).contains_points(np.c_[yy.ravel(), xx.ravel()], radius=0.5).reshape(plane.shape) | plane


def closed(plane):
    disc = np.hypot(*np.mgrid[-CLOSE:CLOSE + 1, -CLOSE:CLOSE + 1]) <= CLOSE
    return nd.binary_fill_holes(nd.binary_closing(np.pad(plane, CLOSE), structure=disc)[CLOSE:-CLOSE, CLOSE:-CLOSE])


def variant(shape_fn):
    def support(volume, size, crop, margin):
        mask = eigen_mask(volume, size, crop)
        if shape_fn is not None:
            mask = np.stack([shape_fn(p) for p in mask])
        if margin > 0:
            ball = np.hypot(*np.mgrid[-margin:margin + 1, -margin:margin + 1]) <= margin
            mask = np.stack([nd.binary_dilation(p, structure=ball) for p in mask])
        out = torch.from_numpy(mask.astype(np.float32))[None]
        rss = bartorch.fft(volume, (-1, -2), inverse=True, unitary=True).abs().square().sum(0).sqrt().numpy()
        SUPPORTS.append((out[0, 0].numpy(), rss[0]))
        return out.to(volume.device)
    return support


def recon(run, out_npz):
    raw = os.path.join(run, "raw.h5")
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), raw, seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    ref = np.load(os.environ["REF_NPZ"], allow_pickle=True)
    np.savez_compressed(out_npz, images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=ref["centre_z"], dgn_z=ref["dgn_z"], head_ap=ref["head_ap"])
    print(f"{out_npz}: recon {seconds:.0f} s", flush=True)


def inferior_support(epi_npz):
    """The support of the fit whose SBRef best matches the lowest EPI slice (second pass when there are two)."""
    if not SUPPORTS:
        return None
    d = np.load(epi_npz, allow_pickle=True)
    heads = json.loads(str(d["heads"]))
    low = int(np.argmin([h["position"][2] for h in heads]))
    e = np.abs(np.asarray(d["images"][low], dtype=np.complex64)).squeeze()
    scores = [np.corrcoef(e.ravel(), rss.ravel())[0, 1] if rss.shape == e.shape else -1 for _, rss in SUPPORTS]
    best = max(i for i in range(len(scores)) if scores[i] >= max(scores) - 0.05)
    return SUPPORTS[best][0]


def main(run, gre_npz, out_dir, out_png):
    os.environ["DEVICE"] = "cpu"
    os.makedirs(out_dir, exist_ok=True)
    arms = [("crop off", None, None), ("crop 0.8 as is", 0.8, _SUPPORT), ("V1: convex hull", 0.8, variant(hull)),
            ("V2: close r" + str(CLOSE) + " + fill", 0.8, variant(closed))]
    rows = []
    for label, crop, support in arms:
        SUPPORTS.clear()
        E.EPI_MAP_CROP = crop
        if crop is not None and support is _SUPPORT:
            def support(volume, size, crop, margin):          # bartorch's own support, recorded
                out = _SUPPORT(volume, size, crop, margin)
                rss = bartorch.fft(volume, (-1, -2), inverse=True, unitary=True).abs().square().sum(0).sqrt().numpy()
                SUPPORTS.append((out[0, 0].cpu().numpy(), rss[0]))
                return out
        C._support = support if support is not None else _SUPPORT
        npz = os.path.join(out_dir, label.split(":")[0].replace(" ", "_").replace(".", "") + ".npz")
        recon(run, npz)
        rows.append((label, *arm(gre_npz, npz), inferior_support(npz)))
    top = np.percentile(rows[0][1][rows[0][4]], 99.5)
    fig, ax = plt.subplots(4, len(rows), figsize=(3.0 * len(rows), 11.6), squeeze=False)
    for c, (label, g, e, d, _, sup) in enumerate(rows):
        for r, img in enumerate((g, e, 5 * d)):
            ax[r, c].imshow(img, cmap="gray", vmin=0, vmax=top, interpolation="nearest")
        if sup is not None:
            ax[3, c].imshow(sup, cmap="gray", vmin=0, vmax=1, interpolation="nearest")
        else:
            ax[3, c].text(0.5, 0.5, "no crop", ha="center", va="center", transform=ax[3, c].transAxes)
        ax[0, c].set_title(label, fontsize=10)
        for r in range(4):
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
        ax[0, c].text(0.03, 0.97, "R", color="w", transform=ax[0, c].transAxes, va="top", fontsize=8)
        ax[0, c].text(0.97, 0.97, "L", color="w", transform=ax[0, c].transAxes, va="top", ha="right", fontsize=8)
    for r, lab in enumerate(("GRE ideal", "EPI", "|EPI - GRE| x 5\n(brain, scalp 6 mm off)",
                             "support, inferior slice\n(SBRef frame)")):
        ax[r, 0].set_ylabel(lab, fontsize=10)
    fig.suptitle("2D HCP 1.6 mm MB5 x R2, all effects, 7 T: coil-map crop variants (CPU recon)", fontsize=12)
    fig.tight_layout()
    fig.savefig(out_png, dpi=140)
    print("wrote", out_png, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
