"""Quasi-static Biot-Savart receive maps of an n-loop helmet array, written as a pulserver coil map file."""
import json, sys, numpy as np
n = int(sys.argv[1]) if len(sys.argv) > 1 else 32
out = sys.argv[2] if len(sys.argv) > 2 else f"helmet{n}.npz"
a, b, c = 0.095, 0.115, 0.120          # helmet semi-axes (m): left-right, anterior-posterior, head-foot
zmin = -0.45                            # lowest loop centre, as a fraction of c
radius = float(__import__("os").environ.get("LOOPR", 0.035))
# loop centres: Fibonacci points on the ellipsoid cap above zmin
pts = []; k = 0; N = 4 * n
while len(pts) < n:
    i = k + 0.5; zz = 1 - i / N * 2; k += 1
    if zz < zmin: break
    t = np.pi * (1 + 5 ** 0.5) * i; r = np.sqrt(1 - zz * zz)
    pts.append((r * np.cos(t), r * np.sin(t), zz))
pts = np.array(pts)
# respace: pick n points evenly by farthest-point sampling from a dense cap set
dense = []; Nd = 4000
for i in range(Nd):
    zz = 1 - (i + 0.5) / Nd * 2
    if zz < zmin: break
    t = np.pi * (1 + 5 ** 0.5) * (i + 0.5); r = np.sqrt(1 - zz * zz); dense.append((r * np.cos(t), r * np.sin(t), zz))
dense = np.array(dense) * [a, b, c]
sel = [int(np.argmax(dense[:, 2]))]; d = np.linalg.norm(dense - dense[sel[0]], axis=1)
for _ in range(n - 1):
    j = int(np.argmax(d)); sel.append(j); d = np.minimum(d, np.linalg.norm(dense - dense[j], axis=1))
centres = dense[sel]
normals = centres / np.array([a, b, c]) ** 2; normals /= np.linalg.norm(normals, axis=1, keepdims=True)
step = 0.003; fov = 0.27; m = int(round(fov / step))
ax = (np.arange(m) - m // 2) * step
X, Y, Z = np.meshgrid(ax, ax, ax, indexing="ij"); P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
plus = np.zeros((n, P.shape[0]), np.complex64)
nseg = 48; phi = np.linspace(0, 2 * np.pi, nseg + 1)
for ch, (cc, nn) in enumerate(zip(centres, normals)):
    u = np.cross(nn, [0, 0, 1.0]) if abs(nn[2]) < 0.9 else np.cross(nn, [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(nn, u)
    wire = cc + radius * (np.cos(phi)[:, None] * u + np.sin(phi)[:, None] * v)
    B = np.zeros((P.shape[0], 3))
    for s in range(nseg):
        mid = 0.5 * (wire[s] + wire[s + 1]); dl = wire[s + 1] - wire[s]
        R = P - mid; d = np.maximum(np.linalg.norm(R, axis=1), 0.005)
        B += np.cross(dl, R) / d[:, None] ** 3
    plus[ch] = (B[:, 0] + 1j * B[:, 1]).astype(np.complex64)
plus = plus.reshape(n, m, m, m)
meta = dict(resolution=step, origin=[float(ax[0])] * 3, channels=[f"loop{i}" for i in range(n)], frequency_hz=297.2e6,
            model=f"{n}-loop helmet, {2*radius*1e3:.0f} mm loops, quasi-static Biot-Savart")
np.savez(out, plus=plus, minus=np.conj(plus), mask=np.ones((m, m, m), bool), metadata=json.dumps(meta))
print("wrote", out, plus.shape, "centres z range", centres[:, 2].min(), centres[:, 2].max())
