"""The coil-map crop support of an HCP all-effects run, slice by slice, against the crop-off EPI.

python cropmask.py RUN_DIR EPI.npz OUT.png

Reconstructs RUN_DIR (an allfx.py work directory: raw.h5 and the designed sequence) with ``EpiRecon`` on the CPU at
``EPI_MAP_CROP`` 0.8, catching every full-resolution ``bartorch.apps.nlinv_maps`` call (the SPIRiT-filled SBRef of
each slice, ``full_resolution_maps``) with the crop and margin pulserver passes. For each slice it draws the support
``bartorch.apps._calibration._support`` builds from that k-space (ESPIRiT eigenvalue above the crop, grown by the
margin), and the eigenvalue map itself (``bartorch.tools.ecalib``, the same calibration size and kernel as
``_support``). Rows: the support mask; its outline over the crop-off EPI of the slice (EPI.npz, allfx.py output);
the eigenvalue map with its crop contour. Radiological (patient right on the left), anterior at the top.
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

sys.path.insert(0, os.path.dirname(__file__))
import harness as H  # noqa: E402
from bartorch import apps, tools  # noqa: E402
from bartorch.apps import _calibration as C  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402

CAUGHT = []
_maps = apps.nlinv_maps


def caught(kspace, *a, **k):
    if k.get("crop") is not None and kspace.ndim == 3:   # the full-resolution SBRef maps of one slice
        CAUGHT.append((kspace.detach().cpu().clone(), float(k["crop"]), int(k.get("margin", 0)), int(k.get("size", 24))))
    return _maps(kspace, *a, **k)


def main(run, epi_npz, out):
    apps.nlinv_maps = caught
    E.EPI_MAP_CROP = 0.8
    raw = os.path.join(run, "raw.h5")
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    os.environ["DEVICE"] = "cpu"
    H.recon(E.EpiRecon(), raw, seq)
    print("caught", len(CAUGHT), "full-resolution map fits", [tuple(k.shape) for k, *_ in CAUGHT], flush=True)
    d = np.load(epi_npz, allow_pickle=True)
    heads = json.loads(str(d["heads"]))
    order = np.argsort([h["position"][2] for h in heads])
    epis = [np.abs(np.asarray(d["images"][i], dtype=np.complex64)).squeeze() for i in order]
    import bartorch
    rows = []
    for k, crop, margin, size in CAUGHT:
        rss = bartorch.fft(k.to(torch.complex64), (-1, -2), inverse=True, unitary=True).abs().square().sum(0).sqrt().numpy()
        vol = k.to(torch.complex64)[:, None]
        mask = C._support(vol, size, crop, margin)[0, 0].numpy()
        calib = min(size, C.CROP_CALIBRATION, *(n for n in vol.shape[1:] if n > 1))
        _, eig = tools.ecalib(vol, maps=1, calib_size=calib, kernel_size=min(C.CROP_KERNEL, (calib - 1) // 2),
                              return_eigenvalues=True)
        # the crop-off EPI slice this fit belongs to: highest correlation with the SBRef's coil-combined magnitude
        best = max(range(len(epis)), key=lambda i: np.corrcoef(epis[i].ravel(), rss.ravel())[0, 1]
                   if epis[i].shape == rss.shape else -1)
        r = np.corrcoef(epis[best].ravel(), rss.ravel())[0, 1] if epis[best].shape == rss.shape else 0.0
        print(f"fit -> EPI slice {best}, correlation {r:.2f}", flush=True)
        rows.append((mask, np.abs(eig.reshape(vol.shape[2:]).numpy()), crop, margin, rss, epis[best] if r > 0.5 else None))
    n = len(rows)
    fig, ax = plt.subplots(4, n, figsize=(2.9 * n, 11.6), squeeze=False)
    for c in range(n):
        mask, eig, crop, margin, rss, e = rows[c]
        ax[0, c].imshow(mask, cmap="gray", vmin=0, vmax=1, interpolation="nearest")
        ax[1, c].imshow(rss, cmap="gray", vmin=0, vmax=np.percentile(rss, 99.5), interpolation="nearest")
        ax[1, c].contour(mask, levels=[0.5], colors="r", linewidths=0.8)
        if e is not None:
            ax[2, c].imshow(e, cmap="gray", vmin=0, vmax=np.percentile(e, 99.5), interpolation="nearest")
            ax[2, c].contour(mask, levels=[0.5], colors="r", linewidths=0.8)
        im = ax[3, c].imshow(eig, cmap="viridis", vmin=0, vmax=1, interpolation="nearest")
        ax[3, c].contour(eig, levels=[crop], colors="w", linewidths=0.8)
        ax[0, c].set_title(f"fit {c + 1}: crop {crop:g}, margin {margin} vox", fontsize=9)
        for r in range(4):
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
    for r, lab in enumerate(("crop support", "outline over the\nSPIRiT-filled SBRef", "outline over the\ncrop-off EPI", "ESPIRiT eigenvalue\n(white: crop level)")):
        ax[r, 0].set_ylabel(lab, fontsize=10)
    fig.colorbar(im, ax=ax[3, :].tolist(), shrink=0.8)
    fig.suptitle("2D HCP all effects: coil-map crop support of each slice's SPIRiT-filled SBRef", fontsize=12)
    fig.savefig(out, dpi=140)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
