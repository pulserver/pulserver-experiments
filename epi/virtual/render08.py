"""08-layout render of an all-effects EPI against its fully sampled GRE ideal (allfx.py outputs), no error numbers.

python render08.py OUT.png GRE.npz EPI.npz [TITLE]

Rows: the fully sampled GRE ideal, the EPI reconstruction, then |EPI - GRE| x 5. Columns: the axial plane through the
deep grey nuclei and, for a 3D protocol, the central sagittal and coronal planes. Every image is placed by its own
header (position, read, phase and slice directions on the patient's LPS axes) and shown in the radiological views:
axial with anterior at the top and the patient's right on the left, coronal with superior at the top and the patient's
right on the left, sagittal with superior at the top and anterior on the left. The EPI is scaled (no shift) onto the
GRE over the head; both are divided by the N4 receive field of the GRE (``pulserver.recon._correct.receive_field``).
``SERIES`` picks the image series of each file (default: the last one, the plugin's final images).
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

from pulserver.recon._correct import receive_field  # noqa: E402


def volume(path):
    """Magnitude on the physical voxel grid of the file's images: (values (z, y, x), z mm, y mm, x mm)."""
    d = np.load(path, allow_pickle=True)
    heads = json.loads(str(d["heads"]))
    series = sorted({h["series"] for h in heads})
    pick = int(os.environ["SERIES"]) if os.environ.get("SERIES") else series[-1]
    pts, vals = [], []
    for data, h in zip(d["images"], heads):
        if h["series"] != pick:
            continue
        data = np.asarray(data, dtype=np.complex64) if np.iscomplexobj(np.asarray(data)) else np.asarray(data, dtype=np.float32)
        a = np.abs(data).astype(np.float32).reshape(-1, *data.shape[-3:])
        a = np.sqrt((a ** 2).sum(0))                     # (z, y, x) of the image, channels combined if any
        nz, ny, nx = a.shape
        fx, fy, fz = h["fov"]
        dx, dy, dz = fx / nx, fy / ny, fz / max(nz, 1)
        r, p, s = (np.asarray(h[k], float) for k in ("read", "phase", "slice_dir"))
        iz, iy, ix = np.meshgrid(np.arange(nz) - (nz - 1) / 2, np.arange(ny) - (ny - 1) / 2,
                                 np.arange(nx) - (nx - 1) / 2, indexing="ij")
        xyz = (np.asarray(h["position"], float)[None] + (ix.ravel() * dx)[:, None] * r[None]
               + (iy.ravel() * dy)[:, None] * p[None] + (iz.ravel() * dz)[:, None] * s[None])
        pts.append(xyz)
        vals.append(a.ravel())
    pts, vals = np.concatenate(pts), np.concatenate(vals)
    axes = []
    for c in range(3):
        u = np.unique(np.round(pts[:, c], 2))
        axes.append(u)
    grid = np.zeros((len(axes[2]), len(axes[1]), len(axes[0])), np.float32)
    ix = np.searchsorted(axes[0], np.round(pts[:, 0], 2))
    iy = np.searchsorted(axes[1], np.round(pts[:, 1], 2))
    iz = np.searchsorted(axes[2], np.round(pts[:, 2], 2))
    grid[iz, iy, ix] = vals
    return grid, axes[2], axes[1], axes[0], d


def views(g, z, y, x, z0, three_d):
    """Radiological planes: (name, 2D array) for axial at z0, and sagittal at x=0, coronal at y=0 for 3D."""
    k = int(np.argmin(np.abs(z - z0)))
    out = [("axial", g[k])]                              # rows +y (posterior down), cols +x (patient left on the right)
    if three_d:
        i = int(np.argmin(np.abs(x - 0.0)))
        out.append(("sagittal", g[::-1, :, i]))           # rows -z (superior up), cols +y (anterior left)
        j = int(np.argmin(np.abs(y - 0.0)))
        out.append(("coronal", g[::-1, j, :]))            # rows -z (superior up), cols +x (patient right on the left)
    return out


def main(out, gre_path, epi_path, title=""):
    G, z, y, x, dg = volume(gre_path)
    E, ze, ye, xe, de = volume(epi_path)
    assert G.shape == E.shape, (G.shape, E.shape)
    three_d = len(z) > 8
    z0 = float(dg["dgn_z"]) - float(dg["centre_z"])     # deep grey nuclei, physical mm
    head = G > 0.08 * np.percentile(G, 99)
    a = float((E[head] @ G[head]) / (E[head] @ E[head]))
    E = a * E
    gv, ev = views(G, z, y, x, z0, three_d), views(E, z, y, x, z0, three_d)
    cols = len(gv)
    fig, ax = plt.subplots(3, cols, figsize=(max(3.6 * cols, 6.0), 10.2), squeeze=False)
    for c, ((name, g), (_, e)) in enumerate(zip(gv, ev)):
        field = receive_field(g)
        field = np.ones_like(g) if field is None else np.maximum(field, 0.2)
        gn, en = g / field, e / field
        mask = nd.binary_fill_holes(nd.binary_closing(g > 0.08 * np.percentile(g, 99), iterations=3))
        top = np.percentile(gn[mask], 99.5) if mask.any() else gn.max()
        for r, (img, vmax, lab) in enumerate(((gn, top, "GRE ideal"), (en, top, "EPI all effects"),
                                              (np.abs(en - gn) * 5, top, "|EPI - GRE| x 5"))):
            ax[r, c].imshow(img, cmap="gray", vmin=0, vmax=vmax, interpolation="nearest",
                            aspect=(abs(z[1] - z[0]) / abs(y[1] - y[0]) if name != "axial" and len(z) > 1 else 1.0))
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if c == 0:
                ax[r, c].set_ylabel(lab, fontsize=11)
            if r == 0:
                ax[r, c].set_title(name, fontsize=11)
        if name != "sagittal":
            ax[0, c].text(0.02, 0.97, "R", color="w", transform=ax[0, c].transAxes, va="top", fontsize=10)
            ax[0, c].text(0.98, 0.97, "L", color="w", transform=ax[0, c].transAxes, va="top", ha="right", fontsize=10)
        else:
            ax[0, c].text(0.02, 0.97, "A", color="w", transform=ax[0, c].transAxes, va="top", fontsize=10)
            ax[0, c].text(0.98, 0.97, "P", color="w", transform=ax[0, c].transAxes, va="top", ha="right", fontsize=10)
    fig.suptitle(title, fontsize=12)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print("wrote", out, "EPI scale", a, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4], *(sys.argv[4:5] or [""]))


def registered(G, E):
    """E rigidly registered onto G before any differencing (bartorch.tools.register_affine, mutual information, then
    affine_transform, cubic): a slab (more than 8 partitions) in 3D, a 2D stack slice by slice in plane; slices of G
    without signal are left as they are. Magnitudes in, magnitude out."""
    import torch
    from bartorch import tools as bt_tools

    G = np.nan_to_num(np.abs(G)).astype(np.float32); E = np.nan_to_num(np.abs(E)).astype(np.float32)
    if G.shape[0] > 8:
        m = bt_tools.register_affine(torch.from_numpy(G), torch.from_numpy(E), transform="rigid")
        return np.abs(bt_tools.affine_transform(torch.from_numpy(E), m, axes=(-3, -2, -1), order=3).numpy()).astype(np.float32)
    out = E.copy()
    for k in range(G.shape[0]):
        if G[k].max() <= 0 or E[k].max() <= 0:
            continue
        m = bt_tools.register_affine(torch.from_numpy(G[k]), torch.from_numpy(E[k]), transform="rigid")
        out[k] = np.abs(bt_tools.affine_transform(torch.from_numpy(E[k]), m, axes=(-2, -1), order=3).numpy())
    return out
