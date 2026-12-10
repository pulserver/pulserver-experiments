"""Residual fat at each excitation of the whole 2D stack, CHESS against shared SPAIR with k shots per inversion (diagnostic).

python fatnull.py OUT_PREFIX

For each arm, the imaging file of allfx's HCP A-P protocol at full coverage (84 slices, a time series so every slice
sits in one TR, at the arm's shortest TR) is read for its last TR: the fat pulses (non-selective, with a ppm offset)
and the excitations, in time order. A fat spin of slice group j sees every fat pulse and only its own group's
excitation. Each fat pulse turns the spin's longitudinal magnetisation by blochsim (``blochsim.compose_spinor``:
Mz -> (|a|^2 - |b|^2) Mz, the transverse part crushed), its own excitation by the flip times B1, and T1
(``pypulseqpp.sequences.FAT_T1_S``) recovers it in between; the steady state is iterated to convergence. The residual is
the fat signal at the excitation, Mz before it times sin(flip B1), over the fully relaxed fat's sin(flip), on a grid of
B1 (0.5-1.3) and off-resonance of the fat (-300..+300 Hz around its -3.45 ppm peak). Shot position: the excitation's
index since the last fat pulse (CHESS: always 1). Writes OUT_PREFIX.png (per arm: worst shot position's B1 x B0 map),
OUT_PREFIX_shots.png (residual against shot position) and OUT_PREFIX.json.
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

os.environ["NFRAMES"] = "2"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import harness as H  # noqa: E402
import torch  # noqa: E402
import blochsim as bs  # noqa: E402
from pypulseqpp import sequences  # noqa: E402

ARMS = [("CHESS 2 ppm", {"CHESS": "1"}, 1.37), ("SPAIR k=2", {"FATSHARE": "2"}, 1.86),
        ("SPAIR k=4", {"FATSHARE": "4"}, 1.42), ("SPAIR k=6", {"FATSHARE": "6"}, 1.34)]
B1 = np.linspace(0.5, 1.3, 17)
DF = np.linspace(-300.0, 300.0, 61)
FAT_HZ = -3.45e-6 * H.SYSTEM.gamma * H.FIELD
T1 = sequences.FAT_T1_S


def events(env, tr):
    for k in ("CHESS", "FATSHARE", "PELR", "SPAIR_SHOTS"):
        os.environ.pop(k, None)
    os.environ.update(env)
    p = dict(allfx.PROTOCOLS["hcp"]); p.update(n_slices=84, slice_spacing=0.0, tr=tr)
    p["fov_x"], p["fov_y"], p["n_x"], p["n_y"] = p["fov_y"], p["fov_x"], p["n_y"], p["n_x"]   # A-P
    seq = allfx.epi_chain(p)[-1]
    t, out = 0.0, []
    for i in range(1, len(seq.block_events) + 1):
        b = seq.get_block(i)
        rf = getattr(b, "rf", None)
        if rf is not None:
            ppm = float(getattr(rf, "freq_ppm", 0.0) or 0.0)
            sig = np.asarray(rf.signal, complex); dt = float(np.median(np.diff(np.asarray(rf.t, float))))
            centre = t + float(rf.delay) + float(rf.center)
            if abs(ppm) > 1:
                out.append(("fat", centre, sig, dt, ppm * 1e-6 * H.SYSTEM.gamma * H.FIELD, None))
            else:
                flip = float(np.abs(np.sum(sig)) * dt * 360.0)
                out.append(("exc", centre, None, dt, 0.0, (round(float(rf.freq_offset), 1), flip)))
        t += float(b.block_duration)
    total = t
    tr_s = float(dict(seq.definitions)["TR"][0])
    last = [e for e in out if e[1] >= total - tr_s - 1e-9]
    return last, tr_s


def fat_factor(sig, dt, carrier_hz, b1):
    """(|a|^2 - |b|^2) of a fat pulse over the off-resonance grid, for B1 scale b1."""
    drive = torch.from_numpy(2 * np.pi * b1 * sig * dt).to(torch.complex128)
    turn = torch.from_numpy(2 * np.pi * (FAT_HZ + DF - carrier_hz) * dt)
    a, b = bs.compose_spinor(drive, turn)
    return (a.abs() ** 2 - b.abs() ** 2).numpy()


def residual(ev, tr_s, b1):
    """Residual fat signal at each excitation (in time order) over DF, steady state, for B1 scale b1."""
    t0 = ev[0][1]
    factors = [fat_factor(e[2], e[3], e[4], b1) if e[0] == "fat" else None for e in ev]
    excs = [i for i, e in enumerate(ev) if e[0] == "exc"]
    res, pos = [], []
    for j in excs:
        flip = np.deg2rad(ev[j][5][1]) * b1
        mz = np.ones_like(DF)
        for _ in range(40):                               # steady state over TRs
            t_prev = t0
            for i, e in enumerate(ev):
                mz = 1 - (1 - mz) * np.exp(-(e[1] - t_prev) / T1); t_prev = e[1]
                if e[0] == "fat":
                    mz = mz * factors[i]
                elif i == j:
                    before = mz.copy()
                    mz = mz * np.cos(flip)
            mz = 1 - (1 - mz) * np.exp(-(t0 + tr_s - t_prev) / T1)
        res.append(np.abs(before) * np.sin(flip) / np.sin(np.deg2rad(ev[j][5][1])))
        last_fat = max([i for i in range(j) if ev[i][0] == "fat"], default=None)
        pos.append(sum(1 for i in excs if last_fat is not None and last_fat < i <= j) if last_fat is not None else 0)
    return np.array(res), np.array(pos)


def main(prefix):
    out, fig, ax = {}, *plt.subplots(1, len(ARMS), figsize=(4.0 * len(ARMS), 3.6), squeeze=False)
    fig2, ax2 = plt.subplots(figsize=(6.5, 4.0))
    for c, (name, env, tr) in enumerate(ARMS):
        ev, tr_s = events(env, tr)
        maps = []
        for b1 in B1:
            r, pos = residual(ev, tr_s, b1)
            maps.append(r)
        R = np.array(maps)                                # (b1, excitation, df)
        shots = sorted(set(pos.tolist()))
        per = {s: R[:, pos == s, :].max(axis=1) for s in shots}          # worst slice group of each shot position
        worst_s = max(shots, key=lambda s: float(np.median(per[s])))
        im = ax[0, c].imshow(per[worst_s], origin="lower", aspect="auto", cmap="magma", vmin=0, vmax=0.5,
                             extent=[DF[0], DF[-1], B1[0], B1[-1]])
        ax[0, c].set_title(f"{name}, TR {tr_s:.2f} s: shot {worst_s}", fontsize=9)
        ax[0, c].set_xlabel("fat off-resonance (Hz)"); ax[0, c].set_ylabel("B1+ scale")
        inner = (np.abs(DF) <= 150)[None, :] & ((B1 >= 0.7) & (B1 <= 1.2))[:, None]
        ax2.plot(shots, [float(per[s][inner].mean()) for s in shots], "o-", label=name)
        out[name] = dict(tr_s=tr_s, excitations=int(R.shape[1]), shot_positions=shots,
                         mean_residual_by_shot_b1_0p7_1p2_df_150={str(s): float(per[s][inner].mean()) for s in shots},
                         max_residual_by_shot_whole_grid={str(s): float(per[s].max()) for s in shots},
                         nominal_residual_by_shot={str(s): float(per[s][np.argmin(abs(B1 - 1)), np.argmin(abs(DF))]) for s in shots})
        print(name, json.dumps(out[name]), flush=True)
    fig.colorbar(im, ax=ax[0, :].tolist(), shrink=0.85, label="residual fat signal / relaxed fat")
    fig.suptitle("HCP A-P 84 slices: residual fat at the worst shot position of a sharing packet (blochsim pulses, steady state)", fontsize=10)
    fig.savefig(prefix + ".png", dpi=120)
    ax2.set_xlabel("shot position after the fat pulse"); ax2.set_ylabel("residual fat, B1 0.7-1.2, |df| <= 150 Hz")
    ax2.legend(fontsize=8); fig2.tight_layout(); fig2.savefig(prefix + "_shots.png", dpi=120)
    json.dump(out, open(prefix + ".json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
