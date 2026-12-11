"""Per-volume recon timeline from unfoldarm.py TIMELINE dumps: receive busy time, solve, blocking, overlap, latency.

python timeline.py OUT_PREFIX "label|TIMELINE.json|TR_S" ...

Imaging units are set 0. Per volume r (repetition): its solve is the worker's EpiRecon.recon of that unit (start to
end); its receive busy time is the summed duration of the main thread's receive() calls between the submission of
volume r-1 and that of volume r (the readouts that fill volume r); its blocking is the time the main thread spent
waiting for the worker (_collected with wait > 0) in that span; its overlap is the share of its solve during which the
main thread was inside receive(); its latency is from its submission (the receive() of the readout that closed the
unit) to the end of its solve; its backlog is the units queued on the worker after it was submitted. GIL: the median
receive() duration while a solve runs against while none does. Writes OUT_PREFIX.json and OUT_PREFIX.md.
"""
import json
import sys

import numpy as np


def covered(a0, a1, intervals):
    s = 0.0
    for b0, b1 in intervals:
        lo, hi = max(a0, b0), min(a1, b1)
        if hi > lo:
            s += hi - lo
    return s


def main(prefix, *specs):
    res, md = {}, []
    for spec in specs:
        label, path, tr = spec.split("|"); tr = float(tr)
        tl = json.load(open(path))
        rec = np.array(tl["receive"]); sub = [s for s in tl["submit"] if s["set"] == 0]
        sol = {(r["repetition"], r["slice"]): r for r in tl["recon"] if r["set"] == 0}
        solves = [(r["t0"], r["t1"]) for r in tl["recon"]]
        waits = [(w[0], w[1]) for w in tl["wait"]]
        reps = sorted({s["repetition"] for s in sub})
        vols = []
        for i, r in enumerate(reps):
            mine = [s for s in sub if s["repetition"] == r]
            t_sub = max(s["t"] for s in mine)
            t_prev = max(s["t"] for s in sub if s["repetition"] == reps[i - 1]) if i else rec[0, 0]
            span = (rec[:, 0] >= t_prev) & (rec[:, 0] < t_sub)
            busy = float((rec[span, 1] - rec[span, 0]).sum())
            u = [sol[(r, s["slice"])] for s in mine if (r, s["slice"]) in sol]
            s0, s1 = min(x["t0"] for x in u), max(x["t1"] for x in u)
            solve = float(sum(x["t1"] - x["t0"] for x in u))
            vols.append(dict(rep=r, receive_busy_s=busy, span_s=float(t_sub - t_prev), solve_s=solve,
                             blocked_s=covered(t_prev, t_sub, waits),
                             overlap=covered(s0, s1, [tuple(x) for x in rec]) / max(s1 - s0, 1e-9),
                             latency_s=float(s1 - min(s["t"] for s in mine)), backlog=max(s["backlog"] for s in mine)))
        dur = rec[:, 1] - rec[:, 0]
        during = np.array([any(a <= t0 < b for a, b in solves) for t0 in rec[:, 0]])
        steady = vols[1:] if len(vols) > 1 else vols
        med = lambda k: float(np.median([v[k] for v in steady]))  # noqa: E731
        res[label] = dict(volume_tr_s=tr, volumes=vols, receive_calls=int(len(rec)),
                          receive_ms_median_during_solve=float(1e3 * np.median(dur[during])) if during.any() else None,
                          receive_ms_median_no_solve=float(1e3 * np.median(dur[~during])) if (~during).any() else None,
                          receive_ms_mean_during_solve=float(1e3 * dur[during].mean()) if during.any() else None,
                          receive_ms_mean_no_solve=float(1e3 * dur[~during].mean()) if (~during).any() else None,
                          waits=len(waits), waited_s=float(sum(b - a for a, b in waits)))
        md.append(f"| {label} | {tr:.2f} | {med('receive_busy_s'):.2f} | {med('solve_s'):.2f} | {med('blocked_s'):.2f} | "
                  f"{med('overlap'):.2f} | {med('latency_s'):.2f} | {max(v['backlog'] for v in vols)} | "
                  f"{res[label]['receive_ms_mean_no_solve']:.2f} / {res[label]['receive_ms_mean_during_solve'] or float('nan'):.2f} |")
    with open(prefix + ".md", "w") as h:
        h.write("| run | volume TR (s) | receive busy per volume (s) | solve per volume (s) | blocked on the worker per volume (s) | "
                "solve overlapped by receive | latency submit to image (s) | max backlog | receive() mean ms, no solve / during solve |\n")
        h.write("|---|---|---|---|---|---|---|---|---|\n")
        h.write("\n".join(md) + "\n")
    json.dump(res, open(prefix + ".json", "w"), indent=1)
    print(open(prefix + ".md").read(), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
