"""Offset of each patch's activation (t-weighted centroid of t > 4 within 12 mm) from its true centre, per axis (mm)."""
import sys

import numpy as np

import tsact

recon, truth = sys.argv[1], sys.argv[2]
tr = np.load(truth)
V, z, y, x = tsact.series(recon)
drop = int(tr["drop"]); on = np.asarray(tr["on"])[drop:V.shape[0]]; V = V[drop:]
b0, b1, t, sd = tsact.glm(V, on, None)
Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
print("grid: z", z[0], "..", z[-1], len(z), "| y", round(y[0], 1), "..", round(y[-1], 1), len(y), "| x", round(x[0], 1), "..", round(x[-1], 1), len(x))
for c, a in zip(tr["centres"], tr["amplitudes"]):
    near = (X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2 <= 12.0 ** 2
    w = np.where(near & (t > 4), t, 0.0)
    if w.sum() == 0:
        print(f"patch {100 * a:.0f} % at {np.round(c, 1)}: no t > 4 within 12 mm"); continue
    cen = np.array([(w * X).sum(), (w * Y).sum(), (w * Z).sum()]) / w.sum()
    pk = np.unravel_index(np.argmax(np.where(near, t, -1e9)), t.shape)
    print(f"patch {100 * a:.0f} % at {np.round(c, 1)}: centroid offset dx {cen[0] - c[0]:+.1f} dy {cen[1] - c[1]:+.1f} dz {cen[2] - c[2]:+.1f} mm; "
          f"peak t {t[pk]:.1f} at ({X[pk]:.1f}, {Y[pk]:.1f}, {Z[pk]:.1f})")
