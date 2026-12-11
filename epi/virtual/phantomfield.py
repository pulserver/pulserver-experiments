"""The phantom's B0 field (Hz) and its in-plane and through-slice gradients (Hz/mm) on axial planes (diagnostic).

python phantomfield.py OUT_PREFIX Z_OFFSET_MM ...   (offsets from the deep grey nuclei; HCP preset, the shimmed field)

The water entries of allfx.tissue (HCP geometry, the shimmed, cavity-bearing BrainWeb field) in a slab of +-6 mm around
each plane are binned on a 1 mm grid in plane, density-weighted; the field is the water frequency (chemical shift
excluded), the in-plane gradient the magnitude of its in-plane derivative, the through-slice gradient the slope of a
density-weighted linear fit of frequency against z within each in-plane bin. Writes OUT_PREFIX.png and OUT_PREFIX.json
(percentiles over brain tissue, and over the posterior fossa: |x| < 60 mm, y > 0 posterior, on the inferior planes).
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

os.environ.setdefault("NSLICES", "84")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import harness as H  # noqa: E402


def main(prefix, *offsets):
    offsets = [float(o) for o in offsets] or [-33.6, -20.0, 0.0]
    p = dict(allfx.PROTOCOLS["hcp"])
    # whole-stack tissue around every requested plane: 84 contiguous slices
    p.update(n_slices=84, slice_spacing=0.0, centre_z=allfx.DGN_Z - 0.8)
    t = allfx.tissue(p, gre=True)                            # GRE: no fat entries, water only
    pos = np.asarray(t.positions) * 1e3
    f = np.asarray(t.frequency, float)
    rho = np.abs(np.asarray(t.density, float)).reshape(len(f), -1)[:, 0]
    t1 = np.asarray(t.t1, float)
    brain = (t1 > 0.5) & (t1 < 2.5) & (rho > 0)
    out, fig = {}, plt.figure(figsize=(13, 3.6 * len(offsets)))
    for r, off in enumerate(offsets):
        plane = allfx.DGN_Z - p["centre_z"] + off
        sl = np.abs(pos[:, 2] - plane) <= 6.0
        x, y, z = pos[sl, 0], pos[sl, 1], pos[sl, 2] - plane
        ff, w, b = f[sl], rho[sl], brain[sl]
        ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
        x0, y0 = ix.min(), iy.min()
        nx, ny = ix.max() - x0 + 1, iy.max() - y0 + 1
        flat = (iy - y0) * nx + (ix - x0)
        n = nx * ny
        sw = np.bincount(flat, w, n); swz = np.bincount(flat, w * z, n); swzz = np.bincount(flat, w * z * z, n)
        swf = np.bincount(flat, w * ff, n); swzf = np.bincount(flat, w * z * ff, n)
        inplane = np.abs(z) <= 0.8
        fi = np.bincount(flat[inplane], (w * ff)[inplane], n) / np.maximum(np.bincount(flat[inplane], w[inplane], n), 1e-30)
        fmap = np.where(np.bincount(flat[inplane], w[inplane], n) > 0, fi, np.nan).reshape(ny, nx)
        var = sw * swzz - swz ** 2
        gz = np.where(var > 1e-9, (sw * swzf - swz * swf) / np.where(var > 1e-9, var, 1), np.nan).reshape(ny, nx)
        gy, gx = np.gradient(fmap)                           # Hz per 1 mm bin
        gxy = np.hypot(gx, gy)
        bmask = (np.bincount(flat[inplane & b], np.ones(int((inplane & b).sum())), n) > 0).reshape(ny, nx)
        X, Y = np.meshgrid(np.arange(nx) + x0 + 0.5, np.arange(ny) + y0 + 0.5)
        fossa = bmask & (np.abs(X) < 60) & (Y > 0)
        def stats(a, m):
            v = np.abs(a[m & np.isfinite(a)])
            return {q: round(float(np.percentile(v, q)), 1) for q in (50, 90, 99)} if v.size else None
        out[f"{off:+.1f} mm"] = dict(brain=dict(field_hz=stats(fmap, bmask), inplane_hz_per_mm=stats(gxy, bmask),
                                                 throughslice_hz_per_mm=stats(gz, bmask)),
                                     posterior=dict(field_hz=stats(fmap, fossa), inplane_hz_per_mm=stats(gxy, fossa),
                                                    throughslice_hz_per_mm=stats(gz, fossa)))
        ext = [x0, x0 + nx, y0 + ny, y0]
        for c, (img, lab, lim) in enumerate(((fmap, "field (Hz)", 200), (gxy, "|in-plane gradient| (Hz/mm)", 20),
                                             (gz, "through-slice gradient (Hz/mm)", 20))):
            a_ = fig.add_subplot(len(offsets), 4, 4 * r + c + 1)
            im = a_.imshow(np.where(bmask, img, np.nan), cmap="RdBu_r" if c != 1 else "magma",
                           vmin=-lim if c != 1 else 0, vmax=lim, extent=ext)
            a_.set_title(f"{lab}, {off:+.1f} mm", fontsize=8); a_.set_xticks([]); a_.set_yticks([])
            fig.colorbar(im, ax=a_, fraction=0.046)
        a_ = fig.add_subplot(len(offsets), 4, 4 * r + 4)
        for img, lab in ((np.abs(gxy), "in-plane"), (np.abs(gz), "through-slice")):
            v = img[bmask & np.isfinite(img)]
            a_.hist(v, bins=np.linspace(0, 30, 61), histtype="step", label=lab, density=True)
        a_.set_xlabel("|gradient| (Hz/mm), brain"); a_.legend(fontsize=7)
    fig.suptitle("Phantom B0 (HCP geometry, shimmed BrainWeb field with cavities): field and gradients over brain tissue; "
                 "rows: planes relative to the deep grey nuclei", fontsize=10)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=110)
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
