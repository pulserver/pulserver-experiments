"""Reconstruct a public 3T 3D-EPI blip-up/blip-down pair with the pulserver EPI chain.

The data are the in vivo 3D-BUDA example (1 mm isotropic, 224 x 224 x 128,
an undersampled phase-encode axis per polarity, 32 channels; MATLAB files
k_3d.mat with ``k_ap_3d`` and ``k_pa_3d`` of shape (x, y, coil, kz),
ky_idx.mat, fieldmap.mat). Each polarity is compressed to virtual channels
(geometric, ``bartorch.tools.cc -G``), its maps fitted by nlinv on its own
k-space (``pulserver.recon.handlers.epi.epi_nlinv_estimate``), and solved
by the production linear Tikhonov SENSE (``bartorch.apps.pics``, CG, l2 at
``EPI_LINEAR_L2``). The pair is then unwarped by HySCO
(``bartorch.tools.correct_susceptibility``).

Usage: python -I buda3t.py DATA_DIR OUT_PREFIX [SLAB_PARTITIONS]
DATA_DIR holds the extracted .mat files (read as data, nothing executed).
"""

import os
import sys
import time

import numpy as np
import scipy.io
import torch

import bartorch as bt
from pulserver.recon.handlers import epi


def load(directory):
    k = scipy.io.loadmat(os.path.join(directory, "k_3d.mat"))
    idx = scipy.io.loadmat(os.path.join(directory, "ky_idx.mat"))
    field = scipy.io.loadmat(os.path.join(directory, "fieldmap.mat"))["fieldmap"]
    return k["k_ap_3d"], k["k_pa_3d"], idx["ky_idx_ap"].ravel(), idx["ky_idx_pa"].ravel(), field


def to_kspace(k, device):
    """(x, y, coil, kz) data -> (coil, kz, ky, kx) k-space.

    The reference recon transforms only kz (one 2D k-space per partition),
    so the readout is k-space; ``READOUT=image`` transforms it back from x.
    """
    k = torch.as_tensor(np.ascontiguousarray(np.transpose(k, (2, 3, 1, 0)))).to(torch.complex64).to(device)
    readout = os.environ.get("READOUT", "k")
    print(f"readout axis taken as {readout} space", flush=True)
    if readout == "image":
        k = bt.fft(k, (3,), unitary=True)
    return k


def solve(k, label, device):
    """Compress, fit maps on the polarity's own k-space and solve it by linear SENSE."""
    pattern = (k.abs().sum(dim=(0, 1, 3)) > 0).to(torch.float32)          # sampled ky lines
    lines = int(pattern.sum())
    r = k.shape[2] / max(lines, 1)
    nvc = epi.virtual_coils_for(epi.VIRTUAL_COILS, r)
    t = time.time()
    mat = bt.tools.cc(k, p=nvc, M=True, G=True, A=True)   # every sampled line: no fully sampled centre
    kc = bt.tools.ccapply(k, mat, p=nvc, G=True)
    print(f"{label}: {lines} of {k.shape[2]} lines (R {r:.2f}), {nvc} virtual coils, cc {time.time()-t:.0f} s", flush=True)
    t = time.time()
    maps = torch.as_tensor(epi.epi_nlinv_estimate(kc)).reshape(kc.shape).to(torch.complex64).to(device)
    print(f"{label}: nlinv maps {time.time()-t:.0f} s", flush=True)
    t = time.time()
    mask = pattern[None, None, :, None].expand(1, kc.shape[1], kc.shape[2], kc.shape[3]).contiguous()
    image = bt.apps.pics(kc, maps, solver="cg", l2=epi.EPI_LINEAR_L2,
                         maxiter=epi.EPI_LINEAR_ITERATIONS, pattern=mask)
    print(f"{label}: linear SENSE {time.time()-t:.0f} s", flush=True)
    return image.squeeze(), maps


def render(out, ap, pa, corr, disp, their_field):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    vol = {"AP (blip up)": ap, "PA (blip down)": pa, "HySCO mean of the pair": corr}
    nz, ny, nx = ap.shape
    cuts = [("axial", lambda v: v[nz // 2]), ("coronal", lambda v: v[::-1, ny // 2]),
            ("sagittal", lambda v: v[::-1, :, nx // 2])]
    rows = list(vol) + ["displacement (mm)", "their field map (Hz)"]
    fig, ax = plt.subplots(len(rows), 3, figsize=(9, 3 * len(rows)))
    for i, name in enumerate(rows):
        for j, (cut, f) in enumerate(cuts):
            a = ax[i, j]
            if name in vol:
                v = np.abs(vol[name])
                a.imshow(f(v), cmap="gray", vmin=0, vmax=np.quantile(v, 0.995))
            elif name.startswith("displacement"):
                a.imshow(f(disp), cmap="RdBu_r", vmin=-5, vmax=5)
            else:
                a.imshow(f(their_field), cmap="RdBu_r", vmin=-100, vmax=100)
            a.set_xticks([]), a.set_yticks([])
            if i == 0:
                a.set_title(cut)
            if j == 0:
                a.set_ylabel(name)
    fig.tight_layout()
    fig.savefig(out + ".png", dpi=110)


def main():
    directory, out = sys.argv[1], sys.argv[2]
    device = os.environ.get("DEVICE", "cpu")
    k_ap, k_pa, idx_ap, idx_pa, field = load(directory)
    print(f"k_ap {k_ap.shape}, ky_idx ap {idx_ap.min():.0f}-{idx_ap.max():.0f} ({idx_ap.size}), "
          f"pa {idx_pa.min():.0f}-{idx_pa.max():.0f} ({idx_pa.size}), field {field.shape}", flush=True)
    ap_k, pa_k = to_kspace(k_ap, device), to_kspace(k_pa, device)
    del k_ap, k_pa
    ap, _ = solve(ap_k, "AP", device)
    pa, _ = solve(pa_k, "PA", device)
    ap, pa = ap.cpu(), pa.cpu()
    np.savez_compressed(out + "_images.npz", ap=ap.numpy(), pa=pa.numpy())
    t = time.time()
    # (z, y, x) images: y is the phase-encoding axis; HySCO wants it among the first two axes.
    up, down = ap.abs().permute(1, 0, 2).double(), pa.abs().permute(1, 0, 2).double()
    fit = bt.tools.correct_susceptibility(up, down, voxel_size=(1.0, 1.0, 1.0), phase_encoding_axis=0,
                                          device=device)
    corr = (0.5 * (fit.blip_up + fit.blip_down)).permute(1, 0, 2).cpu().numpy()
    disp = fit.field_map[:-1].permute(1, 0, 2).cpu().numpy()
    print(f"HySCO {time.time()-t:.0f} s", flush=True)
    their = np.transpose(field, (2, 1, 0))
    np.savez_compressed(out + "_hysco.npz", corrected=corr, displacement=disp)
    render(out, ap.numpy(), pa.numpy(), corr, disp, their)
    print(f"wrote {out}.png", flush=True)


if __name__ == "__main__":
    main()
