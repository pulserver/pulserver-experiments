"""Field-map row: the pair's fitted (HySCO) field against the phantom's true field, in Hz, on the pair's stack.

python fieldrow.py FIELD.npz OUT.png TITLE      FIELD.npz as effarms.py writes it (fitted_hz, true_hz, mask)

Shows the middle plane of the stack: fitted, true, fitted - true, each masked to the pair image's support, on one
colour scale (the true field's 1st-99th percentile, symmetric), and prints the rms of each and of the difference.
"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def main(path, out, title):
    d = np.load(path, allow_pickle=True)
    f, t, m = d["fitted_hz"], d["true_hz"], d["mask"].astype(bool)
    k = f.shape[0] // 2
    lim = float(np.percentile(np.abs(t[m]), 99))
    rms = lambda a: float(np.sqrt(np.mean(a[m] ** 2)))  # noqa: E731
    print(f"fitted rms {rms(f):.1f} Hz, true rms {rms(t):.1f} Hz, difference rms {rms(f - t):.1f} Hz; "
          f"correlation {float(d['corr']):.3f}, orientation {d['flip']}, mm/Hz {float(d['mm_per_hz']):.4f}")
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.8))
    for a, img, lab in zip(ax, (f[k], t[k], f[k] - t[k]), ("pair fit (HySCO)", "true field", "fit - true")):
        im = a.imshow(np.where(m[k], img, np.nan), cmap="RdBu_r", vmin=-lim, vmax=lim, interpolation="nearest")
        a.set_title(lab, fontsize=10); a.set_xticks([]); a.set_yticks([])
    fig.colorbar(im, ax=ax, shrink=0.8, label="Hz")
    fig.suptitle(title, fontsize=11)
    fig.savefig(out, dpi=130, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:4])
