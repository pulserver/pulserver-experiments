"""Scan-clock latency of a paced replay (unfoldarm.py TIMELINE + PACE): how far the recon trails the scanner.

python paced_latency.py OUT.json "label|TIMELINE.json|PACE.npy" ...

The scan clock starts at the first acquisition's release (scan time of readout k = start + times[k] - times[0]).
Per imaging volume (set 0): the readout lag when it closed (release of its last readout against that readout's scan
time: how far the input is behind the scanner) and the latency from its last readout's scan time to its image.
"""
import json
import sys

import numpy as np


def main(out, *specs):
    res = {}
    for spec in specs:
        lab, path, pace = spec.split("|")
        tl = json.load(open(path)); times = np.load(pace)
        rel = np.array(tl["released"]); start = rel[0] - times[0]
        due = start + times[:len(rel)]
        lag = rel - due
        rows = []
        for s in sorted((s for s in tl["submit"] if s["set"] == 0), key=lambda s: s["t"]):
            k = int(np.searchsorted(rel, s["t"], side="right") - 1)
            r1 = max(r["t1"] for r in tl["recon"] if r["set"] == 0 and r["repetition"] == s["repetition"] and r["slice"] == s["slice"])
            rows.append(dict(rep=s["repetition"], slice=s["slice"], input_lag_s=round(float(lag[k]), 3),
                             latency_last_readout_to_image_s=round(float(r1 - due[k]), 3)))
        res[lab] = dict(scan_s=float(times[-1] - times[0]), last_release_lag_s=round(float(lag[-1]), 3), volumes=rows)
    json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
