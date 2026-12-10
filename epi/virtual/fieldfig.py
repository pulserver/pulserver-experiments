"""Fitted (pair) against true field, Hz, every plane of the pair stack side by side (diagnostic).

python fieldfig.py FIELD.npz OUT.png TITLE   (FIELD.npz from effarms.py: fitted_hz, true_hz, mask)
"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

d = np.load(sys.argv[1], allow_pickle=True)
fit, true = np.asarray(d["fitted_hz"]), np.asarray(d["true_hz"]) if "true_hz" in d.files else None
mask = np.asarray(d["mask"]) if "mask" in d.files else np.ones(fit.shape, bool)
n = fit.shape[0]
cols = 3 if true is not None else 1
fig, ax = plt.subplots(n, cols, figsize=(3.4 * cols, 3.2 * n), squeeze=False)
lim = float(np.percentile(np.abs(fit[mask]), 99)) if mask.any() else 100.0
for k in range(n):
    panels = [("fitted from the pair", fit[k])]
    if true is not None:
        panels += [("true (phantom)", true[k]), ("fitted - true", fit[k] - true[k])]
    for c, (lab, img) in enumerate(panels):
        im = ax[k, c].imshow(np.where(mask[k], img, np.nan), cmap="RdBu_r", vmin=-lim, vmax=lim)
        ax[k, c].set_title(f"{lab}, plane {k}", fontsize=8); ax[k, c].set_xticks([]); ax[k, c].set_yticks([])
    fig.colorbar(im, ax=ax[k, :].tolist(), shrink=0.8, label="Hz")
fig.suptitle(sys.argv[3], fontsize=10)
fig.savefig(sys.argv[2], dpi=110)
print("wrote", sys.argv[2], "corr", float(d["corr"]) if "corr" in d.files else None,
      "rms fitted-true Hz", float(np.sqrt(np.mean((fit - true)[mask] ** 2))) if true is not None else None, flush=True)
