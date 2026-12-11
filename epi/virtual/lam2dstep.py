"""The lam2d posterior darkening against the recon's own maps, both MB2 partner planes (diagnostic, no simulation).

python lam2dstep.py OUT_PREFIX GRE.npz EPI.npz DUMP_DIR

EPI.npz is the lam2d close-out recon, DUMP_DIR the same raw reconstructed again with unfoldarm.py DUMP= (pulserver
main): the coil maps of the volumes (EpiRecon._maps, last call), the unwarp's displacement (undistorted, last call),
the susceptibility field from the pair (susceptibility_field), the N4 receive fields measured on the calibration
slices (receive_field), and the image the unwarp takes and returns (before the N4 division), each over the GRE. Each recon-grid map is brought onto the
displayed plane by the flip/transpose that best matches its plane to the displayed EPI; the pair-grid maps (108 x 124)
are resampled onto it (scipy.ndimage.zoom, order 1, display only).

Per plane: the A-P profile (median over the brain's L-R) of EPI / GRE (registered) and of every map. The step is
the row, median over the brain's L-R columns, where the ratio first falls below 0.8 going posterior (from a third of
the way down); a map "has an edge there" when its own largest jump between 8-pixel means lies within 4 pixels of it. Writes OUT_PREFIX.png and OUT_PREFIX.json.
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
from render08 import registered, views, volume  # noqa: E402

PLANES = (("deep grey nuclei plane", 0.0), ("MB2 partner plane (DGN -16 mm)", -16.0))


def last(d, name, key):
    f = sorted(glob.glob(os.path.join(d, f"{name}_*.npz")))
    return np.load(f[-1])[key] if f else None


def orient(a, ref):
    """``a`` (2D, recon grid) flipped/transposed onto ``ref``'s layout, by the best correlation of magnitudes."""
    best, out = -2.0, None
    for t in (False, True):
        b = a.T if t else a
        if b.shape != ref.shape:
            continue
        for f0 in (False, True):
            for f1 in (False, True):
                c = b[::-1] if f0 else b
                c = c[:, ::-1] if f1 else c
                r = np.corrcoef(np.abs(c).ravel(), np.abs(ref).ravel())[0, 1]
                if r > best:
                    best, out = r, (t, f0, f1)
    return out, best


def apply(a, how):
    t, f0, f1 = how
    b = a.T if t else a
    b = b[::-1] if f0 else b
    return b[:, ::-1] if f1 else b


def jump(profile, w=8):
    p = np.asarray(profile, float)
    j = np.full(p.shape, np.nan)
    for i in range(w, len(p) - w):
        a, b = p[i - w:i], p[i:i + w]
        if np.isfinite(a).sum() > w // 2 and np.isfinite(b).sum() > w // 2:
            j[i] = np.nanmean(b) - np.nanmean(a)
    return j


def main(prefix, gre, epi, dump):
    G, z, y, x, dg = volume(gre)
    E, *_ = volume(epi)
    G, E = np.nan_to_num(G), registered(np.nan_to_num(G), np.nan_to_num(E))
    head = G > 0.08 * np.percentile(G, 99)
    E = E * float((E[head] @ G[head]) / (E[head] @ E[head]))
    maps = last(dump, "_maps", "out0")                    # (coils, planes, PE, RO)
    disp = last(dump, "undistorted", "arg1")              # (planes, PE+1, RO)
    unw = last(dump, "undistorted", "out0")               # (planes, PE, RO)
    sus = np.load(sorted(glob.glob(os.path.join(dump, "susceptibility_field_*.npz")))[0])["out0"]
    rfs = [np.load(f)["out0"] for f in sorted(glob.glob(os.path.join(dump, "receive_field_*.npz")))]
    pre = last(dump, "undistorted", "arg0")               # the image before the unwarp (and before N4)
    out, rows = {}, []
    for name, off in PLANES:
        z0 = float(dg["dgn_z"]) - float(dg["centre_z"]) + off
        g, e = dict(views(G, z, y, x, z0, False))["axial"], dict(views(E, z, y, x, z0, False))["axial"]
        brain = nd.binary_erosion(g > 0.15 * np.percentile(g, 99), iterations=6)
        ratio = np.where(brain, e / np.maximum(g, 1e-30), np.nan)
        # which recon plane is this, and how is the recon grid laid onto the display
        cands = []
        for p in range(unw.shape[0]):
            how, r = orient(unw[p], e)
            cands.append((r, p, how))
        r, p, how = max(cands)
        scaled = lambda a: np.abs(a) * float(np.abs(a)[brain] @ g[brain] / (np.abs(a)[brain] @ np.abs(a)[brain]))  # noqa: E731
        recon = lambda a: apply(np.asarray(a)[..., :unw.shape[1], :], how)  # noqa: E731  (crop the displacement's extra row)
        up = lambda a: apply(nd.zoom(np.asarray(a, float), (unw.shape[1] / a.shape[0], unw.shape[2] / a.shape[1]), order=1), how)  # noqa: E731
        panels = [("EPI / GRE (registered)", ratio, dict(cmap="RdBu_r", vmin=0.5, vmax=1.5)),
                  ("unwarp displacement (pixels, PE)", np.where(brain, recon(disp[p]), np.nan), dict(cmap="RdBu_r", vmin=-6, vmax=6)),
                  ("pair field (pair grid, resampled)", np.where(brain, up(sus[min(p, sus.shape[0] - 1)][:sus.shape[1] - 1]), np.nan), dict(cmap="RdBu_r")),
                  ("coil maps, |RSS|", np.where(brain, recon(np.sqrt((np.abs(maps[:, p]) ** 2).sum(0))), np.nan), dict(cmap="viridis", vmin=0, vmax=1.2)),
                  ("N4 receive field (calibration)", np.where(brain, recon(rfs[min(p, len(rfs) - 1)]), np.nan), dict(cmap="viridis")),
                  ("EPI before unwarp / GRE", np.where(brain, scaled(apply(pre[p], how)) / np.maximum(g, 1e-30), np.nan), dict(cmap="RdBu_r", vmin=0.5, vmax=1.5)),
                  ("EPI unwarped, before N4 / GRE", np.where(brain, scaled(apply(unw[p], how)) / np.maximum(g, 1e-30), np.nan), dict(cmap="RdBu_r", vmin=0.5, vmax=1.5))]
        prof = {lab: np.nanmedian(a, axis=1) for lab, a, _ in panels}
        js = {lab: jump(v) for lab, v in prof.items()}
        cross = []
        for c in range(g.shape[1]):
            if brain[:, c].sum() > 120:
                rr = nd.uniform_filter1d(np.nan_to_num(ratio[:, c], nan=1.0), 5)
                idx = np.flatnonzero((rr < 0.8) & brain[:, c] & (np.arange(len(rr)) > len(rr) // 3))
                if idx.size:
                    cross.append(idx[0])
        step = int(np.median(cross))
        res = {"recon_plane": int(p), "orientation_match_r": float(r), "step_row": step, "step_y_mm": float(y[step]),
               "step_row_iqr_over_columns": [float(np.percentile(cross, 25)), float(np.percentile(cross, 75))],
               "ratio_profile_every_6_rows": {int(i): round(float(prof["EPI / GRE (registered)"][i]), 3)
                                              for i in range(0, len(y), 6) if np.isfinite(prof["EPI / GRE (registered)"][i])}}
        for lab, j in js.items():
            if lab.startswith("EPI"):
                continue
            k = int(np.nanargmax(np.abs(j))) if np.isfinite(j).any() else -1
            scale = float(np.nanmax(np.abs(prof[lab][np.isfinite(prof[lab])]))) if np.isfinite(prof[lab]).any() else 1.0
            res[lab] = dict(largest_jump_row=k, at_step=bool(k >= 0 and abs(k - step) <= 4),
                            jump_at_step_rel=float(j[step] / max(scale, 1e-30)) if np.isfinite(j[step]) else None,
                            largest_jump_rel=float(j[k] / max(scale, 1e-30)) if k >= 0 else None)
        out[name] = res
        rows.append((name, panels, prof, step))
    ncol = len(rows[0][1]) + 1
    fig, ax = plt.subplots(len(rows), ncol, figsize=(3.0 * ncol, 3.6 * len(rows)), squeeze=False)
    for r_, (name, panels, prof, step) in enumerate(rows):
        for c, (lab, a, kw) in enumerate(panels):
            im = ax[r_, c].imshow(a, **kw); ax[r_, c].axhline(step, color="k", lw=0.6, ls="--")
            ax[r_, c].set_title(f"{lab}", fontsize=7); ax[r_, c].set_xticks([]); ax[r_, c].set_yticks([])
            fig.colorbar(im, ax=ax[r_, c], fraction=0.046)
        a_ = ax[r_, -1]
        for lab, v in prof.items():
            v = np.asarray(v, float); s = np.nanmax(np.abs(v)) if np.isfinite(v).any() else 1
            a_.plot(v / max(s, 1e-30), np.arange(len(v)), lw=0.8, label=lab)
        a_.axhline(step, color="k", lw=0.6, ls="--"); a_.invert_yaxis(); a_.set_title("A-P profiles (each / its max)", fontsize=7)
        a_.legend(fontsize=4.5, loc="lower left")
        ax[r_, 0].set_ylabel(name, fontsize=8)
    fig.suptitle("lam2d deep grey nuclei: the EPI's posterior darkening against the recon's own maps (dashed: the step in EPI / GRE)", fontsize=9)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=120)
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    print(json.dumps(out, indent=1), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
