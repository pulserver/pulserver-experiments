"""Fitted vs true susceptibility correction of a 3D EPI (fieldarms.py outputs) against its GRE ideal.

python render_fieldarms.py PREFIX GRE.npz OUT_FIELDS.png OUT_IMAGES.png TITLE

OUT_FIELDS: the pair's fitted displacement, the phantom's true one (both mm along the phase encode, on the stack the
plugin estimates, arrays as the plugin holds them) and fitted - true, in the middle plane of each axis of the stack,
one shared scale. OUT_IMAGES: GRE ideal / EPI fitted field / EPI true field / EPI no correction, axial, sagittal and
coronal (render08.views, radiological), the GRE head outline in red over each, with the best profile scale of each
EPI onto the GRE along x (L-R, phase encode), y (A-P, read) and z in the column titles (squeeze.scale).
"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from render08 import views, volume  # noqa: E402
from squeeze import head, scale  # noqa: E402


def fields(prefix, out, title):
    d = np.load(prefix + "_fitted_field.npz", allow_pickle=True)
    f, t = d["fitted"], d["true"]
    mag = np.pad(d["image"], [(0, a - b) for a, b in zip(f.shape, d["image"].shape)], mode="edge")
    mask = mag > 0.1 * np.percentile(mag, 99)
    lim = np.percentile(np.abs(np.r_[f[mask], t[mask]]), 99)
    planes = [("plane z mid", lambda a: a[a.shape[0] // 2]), ("plane rows mid", lambda a: a[:, a.shape[1] // 2]),
              ("plane cols mid", lambda a: a[:, :, a.shape[2] // 2])]
    fig, ax = plt.subplots(3, 3, figsize=(12, 10))
    for c, (name, cut) in enumerate(planes):
        for r, (lab, a) in enumerate((("fitted (pair)", f), ("true (phantom)", t), ("fitted - true", f - t))):
            im = ax[r, c].imshow(np.where(cut(mask), cut(a), np.nan), cmap="RdBu_r", vmin=-lim, vmax=lim,
                                 aspect="auto", interpolation="nearest")
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if c == 0:
                ax[r, c].set_ylabel(lab)
        ax[0, c].set_title(name)
    fig.colorbar(im, ax=ax, shrink=0.6, label="displacement along PE (mm)")
    fig.suptitle(f"{title}: pair field vs true field (orientation '{d['flip']}', correlation {float(d['corr']):.2f}, "
                 f"pair {float(d['mm_per_hz']):.4f} mm/Hz)")
    fig.savefig(out, dpi=130)
    print("wrote", out)


def images(prefix, gre, out, title):
    G, z, y, x, dg = volume(gre)
    mg = head(G)
    z0 = float(dg["dgn_z"]) - float(dg["centre_z"])
    cols = [("GRE ideal", G, "")]
    arms = [("fitted", "EPI, pair field"), ("negated", "EPI, negated pair field"), ("true_geom", "EPI, true field (grid orientation)"),
            ("true", "EPI, true field (best-correlated flip)"), ("none", "EPI, no correction")]
    import os
    for arm, lab in [a for a in arms if os.path.exists(f"{prefix}_{a[0]}.npz")]:
        E, *_ = volume(f"{prefix}_{arm}.npz")
        me = head(E)
        s = [scale(mg, me, a) for a in (2, 1, 0)]
        cols.append((lab, E, f"\nscale x {s[0]:.3f}, y {s[1]:.3f}, z {s[2]:.3f}"))
    outline = views(mg.astype(float), z, y, x, z0, True)
    fig, ax = plt.subplots(3, len(cols), figsize=(4.2 * len(cols), 11))
    for c, (lab, V, sub) in enumerate(cols):
        for r, ((name, img), (_, m)) in enumerate(zip(views(V, z, y, x, z0, True), outline)):
            asp = 1.0 if name == "axial" else abs(z[1] - z[0]) / abs(y[1] - y[0])
            ax[r, c].imshow(img, cmap="gray", vmin=0, vmax=np.percentile(img, 99.5), aspect=asp, interpolation="nearest")
            ax[r, c].contour(m, levels=[0.5], colors="r", linewidths=0.6)
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if c == 0:
                ax[r, c].set_ylabel(name)
        ax[0, c].set_title(lab + sub, fontsize=10)
    fig.suptitle(title + " (red: GRE head outline; scale: best EPI->GRE profile scale per axis)")
    fig.tight_layout(); fig.savefig(out, dpi=130)
    print("wrote", out)


if __name__ == "__main__":
    prefix, gre, out_f, out_i, title = sys.argv[1:6]
    fields(prefix, out_f, title)
    images(prefix, gre, out_i, title)
