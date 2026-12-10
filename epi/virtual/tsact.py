"""Time-series render of an activated allfx.py run (act.py): temporal mean / std / tSNR, block-regressor t-map with the
true patches and their alias partners, recovery against the true signal change, leakage at the partners.

python tsact.py OUT_PREFIX RECON.npz TRUTH.npz "TITLE"

RECON.npz: the reconstructed series (images of every repetition, as unfoldarm.py writes them); TRUTH.npz: act.py's
patches and volume states. The first ``drop`` volumes are left out. Per voxel, the magnitude series is fitted by
ordinary least squares to [1, block] (the block regressor is the volumes' on/off state, no haemodynamic delay: the
simulated R2' change is instantaneous), numpy.linalg.lstsq; signal change = slope / intercept, t = slope / its standard
error, tSNR = mean / residual std. This GLM is a harness metric, not reconstruction. Patch masks are the image voxels
whose centre lies within the patch radius plus half a voxel of the true centre; partners likewise.

Writes OUT_PREFIX_axial.png (and _sagittal.png, _coronal.png for a slab), OUT_PREFIX_recovery.png,
OUT_PREFIX_leakage.png and OUT_PREFIX.json (per-patch recovery and per-partner leakage values, for the notes).
"""
import json
import sys
import textwrap

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402


def series(path):
    """Magnitude (T, z, y, x) on the physical grid of the run's last series, and its z, y, x axes (mm)."""
    d = np.load(path, allow_pickle=True)
    heads = json.loads(str(d["heads"]))
    last = max(h["series"] for h in heads)
    rows = []
    for data, h in zip(d["images"], heads):
        if h["series"] != last:
            continue
        a = np.abs(np.asarray(data)).astype(np.float32)
        a = np.sqrt((a.reshape(-1, *a.shape[-3:]) ** 2).sum(0))
        nz, ny, nx = a.shape
        fx, fy, fz = h["fov"]
        r, p, s = (np.asarray(h[k], float) for k in ("read", "phase", "slice_dir"))
        iz, iy, ix = np.meshgrid(np.arange(nz) - (nz - 1) / 2, np.arange(ny) - (ny - 1) / 2,
                                 np.arange(nx) - (nx - 1) / 2, indexing="ij")
        xyz = (np.asarray(h["position"], float)[None] + (ix.ravel() * fx / nx)[:, None] * r[None]
               + (iy.ravel() * fy / ny)[:, None] * p[None] + (iz.ravel() * fz / max(nz, 1))[:, None] * s[None])
        rows.append((h["rep"], xyz, a.ravel()))
    pts = np.concatenate([x for _, x, _ in rows])
    axes = [np.unique(np.round(pts[:, c], 2)) for c in range(3)]
    reps = sorted({r for r, _, _ in rows})
    out = np.zeros((len(reps), len(axes[2]), len(axes[1]), len(axes[0])), np.float32)
    for r, xyz, v in rows:
        ix, iy, iz = (np.searchsorted(axes[c], np.round(xyz[:, c], 2)) for c in range(3))
        out[reps.index(r), iz, iy, ix] = v
    return out, axes[2], axes[1], axes[0]


def glm(Y, on):
    """OLS of (T, ...) on [1, on]: (intercept, slope, t of the slope, residual std)."""
    T = Y.shape[0]
    X = np.stack([np.ones(T), on.astype(float)], 1)
    flat = Y.reshape(T, -1).astype(np.float64)
    beta, *_ = np.linalg.lstsq(X, flat, rcond=None)
    res = flat - X @ beta
    sigma2 = (res ** 2).sum(0) / (T - 2)
    se = np.sqrt(sigma2 * np.linalg.inv(X.T @ X)[1, 1])
    shape = Y.shape[1:]
    return (beta[0].reshape(shape), beta[1].reshape(shape), (beta[1] / np.maximum(se, 1e-30)).reshape(shape),
            np.sqrt(sigma2).reshape(shape))


def disc(z, y, x, centre, radius):
    """Mask of the voxels whose centre lies within ``radius`` of ``centre`` (mm, x y z)."""
    dz = abs(z[1] - z[0]) if len(z) > 1 else 1.6
    half = 0.5 * max(abs(y[1] - y[0]), abs(x[1] - x[0]), dz if len(z) > 1 else 0)
    Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
    return (X - centre[0]) ** 2 + (Y - centre[1]) ** 2 + (Z - centre[2]) ** 2 <= (radius + half) ** 2


def main(prefix, recon, truth, title):
    tr = np.load(truth)
    V, z, y, x = series(recon)
    drop = int(tr["drop"])
    on = np.asarray(tr["on"])[drop:V.shape[0]]
    V = V[drop:]
    b0, b1, t, sd = glm(V, on)
    mean = V.mean(0)
    head = mean > 0.08 * np.percentile(mean, 99)
    pct = np.where(head, 100 * b1 / np.maximum(b0, 1e-30), 0.0)
    tsnr = np.where(head, mean / np.maximum(sd, 1e-30), 0.0)
    centres, amps, radius, partners = tr["centres"], 100 * tr["amplitudes"], float(tr["radius"]), tr["partners"]
    plane = float(tr["plane_z"])
    k = int(np.argmin(np.abs(z - plane)))
    three_d = len(z) > 8
    rec = []
    for c, a in zip(centres, amps):
        m = disc(z, y, x, c, radius)
        rec.append(dict(true_pct=float(a), estimated_pct=float(pct[m].mean()), t_mean=float(t[m].mean()),
                        t_max=float(t[m].max()), voxels=int(m.sum())))
    leak = []
    for c, a, parts in zip(centres, amps, partners):
        for q in parts:
            m = disc(z, y, x, q, radius)
            if m.any():
                leak.append(dict(source_pct=float(a), partner_mm=[round(float(v), 1) for v in q],
                                 estimated_pct=float(pct[m].mean()), t_mean=float(t[m].mean())))
    json.dump(dict(volumes=int(V.shape[0]), dropped=drop, on=int(on.sum()), recovery=rec, leakage=leak,
                   median_tsnr_head=float(np.median(tsnr[head]))), open(prefix + ".json", "w"), indent=1)

    def marks(ax, plane_of, coord):
        """Circles at the patches and crosses at the partners lying in this plane: plane_of picks (row, col) mm."""
        for c, a in zip(centres, amps):
            rc = plane_of(c)
            if rc is not None:
                ax.add_patch(Circle(coord(rc), radius / abs(x[1] - x[0]), fill=False, ec="cyan", lw=0.9))
                ax.text(*coord(rc), f" {a:g}%", color="cyan", fontsize=6, va="bottom")
        for parts in partners:
            for q in parts:
                rc = plane_of(q)
                if rc is not None:
                    ax.plot(*coord(rc), "x", color="magenta", ms=5, mew=1)

    def views():
        """(name, slicer of a (z, y, x) array, plane_of a point -> (row mm, col mm) or None, row axis, col axis)."""
        yield ("axial", lambda A: A[k], lambda q: (q[1], q[0]) if abs(q[2] - z[k]) < 1.0 else None, y, x)
        if three_d:
            c = centres[int(np.argmax(amps))]
            i = int(np.argmin(np.abs(x - c[0])))
            j = int(np.argmin(np.abs(y - c[1])))
            yield ("sagittal", lambda A: A[::-1, :, i], lambda q: (q[2], q[1]) if abs(q[0] - x[i]) < 1.5 else None, z[::-1], y)
            yield ("coronal", lambda A: A[::-1, j, :], lambda q: (q[2], q[0]) if abs(q[1] - y[j]) < 1.5 else None, z[::-1], x)

    for name, cut, plane_of, rows_ax, cols_ax in views():
        coord = lambda rc, ra=rows_ax, ca=cols_ax: (float(np.interp(rc[1], ca, np.arange(len(ca)))) if ca[0] < ca[-1] else  # noqa: E731
                                                    float(np.interp(rc[1], ca[::-1], np.arange(len(ca))[::-1])),
                                                    float(np.interp(rc[0], ra, np.arange(len(ra)))) if ra[0] < ra[-1] else
                                                    float(np.interp(rc[0], ra[::-1], np.arange(len(ra))[::-1])))
        panels = [("temporal mean", cut(mean), "gray", 0, np.percentile(mean[head], 99.5)),
                  ("residual temporal std", cut(sd), "magma", 0, np.percentile(sd[head], 99)),
                  ("tSNR", cut(tsnr), "viridis", 0, np.percentile(tsnr[head], 99)),
                  ("block t-map", cut(np.where(head, t, 0)), "RdBu_r", -8, 8)]
        fig, ax = plt.subplots(1, 4, figsize=(17, 4.9))
        for a_, (lab, img, cmap, lo, hi) in zip(ax, panels):
            im = a_.imshow(img, cmap=cmap, vmin=lo, vmax=hi, interpolation="nearest")
            a_.set_title(lab, fontsize=10); a_.set_xticks([]); a_.set_yticks([])
            fig.colorbar(im, ax=a_, fraction=0.046)
            if lab == "block t-map":
                marks(a_, plane_of, coord)
        if name != "sagittal":
            ax[0].text(2, 8, "R", color="w"); ax[0].text(img.shape[1] - 10, 8, "L", color="w")
        fig.suptitle(textwrap.fill(f"{title} ({name}): circles = true patches, crosses = their alias partners", 140))
        fig.tight_layout(); fig.savefig(f"{prefix}_{name}.png", dpi=110); plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    ax.plot([0, max(amps) * 1.1], [0, max(amps) * 1.1], "k--", lw=0.8, label="identity")
    ax.plot([r["true_pct"] for r in rec], [r["estimated_pct"] for r in rec], "o-", label="patch mean")
    ls = [l_ for l_ in leak]
    ax.plot([l_["source_pct"] for l_ in ls], [l_["estimated_pct"] for l_ in ls], "x", color="magenta", label="at its alias partners")
    ax.set_xlabel("true signal change (%)"); ax.set_ylabel("estimated signal change (%)")
    ax.legend(fontsize=8); ax.set_title(textwrap.fill(f"{title}: recovery", 50), fontsize=9)
    fig.tight_layout(); fig.savefig(prefix + "_recovery.png", dpi=110); plt.close(fig)

    zs = sorted({round(float(q[2]), 1) for parts in partners for q in parts} | {round(float(c[2]), 1) for c in centres})
    planes = [p_ for p_ in zs if np.min(np.abs(z - p_)) < 1.0][:6]
    fig, ax = plt.subplots(1, max(len(planes), 1), figsize=(3.6 * max(len(planes), 1), 4.0), squeeze=False)
    for a_, p_ in zip(ax[0], planes):
        kk = int(np.argmin(np.abs(z - p_)))
        im = a_.imshow(pct[kk], cmap="RdBu_r", vmin=-max(amps), vmax=max(amps), interpolation="nearest")
        a_.set_title(f"signal change, z {z[kk]:+.1f} mm", fontsize=9); a_.set_xticks([]); a_.set_yticks([])
        plane_of = lambda q, zk=z[kk]: (q[1], q[0]) if abs(q[2] - zk) < 1.0 else None  # noqa: E731
        coord = lambda rc: (float(np.interp(rc[1], x, np.arange(len(x)))), float(np.interp(rc[0], y, np.arange(len(y)))))  # noqa: E731
        marks(a_, plane_of, coord)
    fig.colorbar(im, ax=ax[0, -1], fraction=0.046)
    fig.suptitle(textwrap.fill(f"{title}: estimated signal change at the patches and at their alias partners", 140), fontsize=10)
    fig.tight_layout(); fig.savefig(prefix + "_leakage.png", dpi=110); plt.close(fig)
    print(json.dumps(dict(recovery=rec, median_tsnr_head=float(np.median(tsnr[head])))), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
