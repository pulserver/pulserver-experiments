"""Residual displacement after unwarp against unrecoverable signal loss, on one slice (diagnostic).

python frontal.py OUT.png OUT.json "label|GRE.npz|GRE_FIELDOFF.npz|EPI.npz|Z0OFF|PE_AXIS|VOXEL_MM" ...

PE_AXIS is the phase-encode axis of the displayed plane, "row" or "col". Per case: the EPI's residual displacement
against its GRE ideal (bartorch.tools.register_nonrigid, greedy SyN, on magnitudes; the phase-encode component, mm),
and the GRE's dropout, |GRE field on| / |GRE field off| (the through-slice and intravoxel dephasing every gradient echo
at that TE loses, not recoverable by unwarping). Writes the panels and, per case, the share of brain voxels displaced
by more than one voxel and the share of those inside dropout (ratio < 0.5).
"""
import json
import os
import sys

import matplotlib
import numpy as np
import torch

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from bartorch import tools  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_loo as R  # noqa: E402


def plane(gre, epi, z0off):
    os.environ["Z0OFF"] = str(z0off)
    g, e, _, mask = R.arm(gre, epi)
    return g, e, mask


def main(out_png, out_json, *specs):
    cases = [s.split("|") for s in specs]
    fig, ax = plt.subplots(len(cases), 4, figsize=(14, 3.6 * len(cases)), squeeze=False)
    out = {}
    for r, (lab, gre, gre0, epi, z0, pe, vox) in enumerate(cases):
        vox = float(vox)
        g, e, mask = plane(gre, epi, float(z0))
        g0, _, _ = plane(gre0, epi, float(z0))
        from scipy import ndimage as nd
        brain = nd.binary_erosion(mask, iterations=4)
        a = torch.as_tensor(g / max(np.percentile(g[brain], 99), 1e-30), dtype=torch.float32)
        b = torch.as_tensor(e / max(np.percentile(e[brain], 99), 1e-30), dtype=torch.float32)
        disp, _ = tools.register_nonrigid(a, b, (0, 1))
        d = np.asarray(disp, float)
        ax_ = [i for i, s in enumerate(d.shape) if s == 2]
        d = np.moveaxis(d, ax_[-1], 0) if ax_ else d
        comp = d[0 if pe == "row" else 1]
        dmm = np.abs(comp) * vox
        ratio = np.where(g0 > 1e-6 * g0.max(), np.abs(g) / np.maximum(np.abs(g0), 1e-30), np.nan)
        ratio = ratio / np.nanmedian(ratio[brain])          # the TE's global T2* decay divided out
        moved = brain & (dmm > vox)
        drop = brain & (ratio < 0.5)
        out[lab] = dict(brain_voxels=int(brain.sum()), displaced_over_1_voxel=float(moved.sum() / max(brain.sum(), 1)),
                        displaced_and_in_dropout=float((moved & drop).sum() / max(moved.sum(), 1)),
                        dropout_fraction=float(drop.sum() / brain.sum()), displacement_p90_mm=float(np.percentile(dmm[brain], 90)),
                        displacement_p99_mm=float(np.percentile(dmm[brain], 99)))
        for c, (img, t, kw) in enumerate(((e, "EPI", dict(cmap="gray")), (g, "GRE ideal", dict(cmap="gray")),
                                          (np.where(brain, dmm, np.nan), "residual displacement along PE (mm)", dict(cmap="magma", vmin=0, vmax=3 * vox)),
                                          (np.where(brain, ratio, np.nan), "GRE dropout: field on / off", dict(cmap="viridis", vmin=0, vmax=1.2)))):
            im = ax[r, c].imshow(img, **kw); ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            ax[r, c].set_title(f"{lab}: {t}", fontsize=8)
            if c >= 2:
                fig.colorbar(im, ax=ax[r, c], fraction=0.046)
        ax[r, 2].contour(drop.astype(float), [0.5], colors="cyan", linewidths=0.6)
    fig.suptitle("Residual displacement after unwarp (EPI against GRE ideal) against the GRE's own dropout (cyan: below half signal)", fontsize=10)
    fig.tight_layout(); fig.savefig(out_png, dpi=110)
    json.dump(out, open(out_json, "w"), indent=1)
    print(json.dumps(out, indent=1), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
