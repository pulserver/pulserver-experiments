"""Turn and shift ratios of a cheap3d motion series: for every shot whose played turn relative to its frame's first shot
exceeds MINTURN deg (0.3), fitted / played turn angle and fitted / played shift norm, both relative to the frame's first
shot (played and fitted alike), and the residual each fit reported (OUT_fits.json of posefit_arms.py).

python posefit_table.py OUT_PREFIX [OUT_PREFIX ...]
"""
import json, os, sys

import numpy as np

MINTURN = float(os.environ.get("MINTURN", 0.3))


def relative(row):
    """(shots, 12) rows of 9 rotation entries and 3 shifts -> turn angle (deg) and shift norm (mm) against shot 0."""
    R, d = row[:, :9].reshape(-1, 3, 3), row[:, 9:]
    Rr = R @ R[:1].transpose(0, 2, 1)
    dr = d - np.einsum("sij,j->si", Rr, d[0])
    turn = np.degrees(np.arccos(np.clip((np.einsum("sii->s", Rr) - 1) / 2, -1, 1)))
    return turn, np.linalg.norm(dr, axis=1) * 1e3


for out in sys.argv[1:]:
    m = np.load(out + "_motion.npz")
    fits = json.load(open(out + "_fits.json")) if os.path.exists(out + "_fits.json") else []
    print(f"== {os.path.basename(out)}")
    print("frame shot | played turn deg  fitted | turn ratio | played shift mm  fitted | shift ratio")
    for f, (pl, ft) in enumerate(zip(m["played"], m["fitted"])):
        pt, ps = relative(pl)
        ftu, fsh = relative(ft)
        for s in range(len(pt)):
            if pt[s] > MINTURN:
                print(f"{f:5d} {s:4d} | {pt[s]:15.3f} {ftu[s]:7.3f} | {ftu[s] / pt[s]:10.3f} | {ps[s]:15.3f} {fsh[s]:7.3f} | {fsh[s] / ps[s]:11.3f}")
    for e in fits:
        print(f"fit {e['call']} (frame {e['call']}): residual {e['residual']:.5f}, {e['wall_s']:.1f} s")
