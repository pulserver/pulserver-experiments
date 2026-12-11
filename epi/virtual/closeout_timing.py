"""Per-volume reconstruction time, peak host and device memory of each protocol against its volume TR (diagnostic).

python closeout_timing.py OUT_PREFIX "label|RECON_LOG|WORKDIR[|GROUPS|TR_S]" ...

RECON_LOG is unfoldarm.py's log (T4EMU=1: 16 GiB of the A40, 16 threads), WORKDIR the allfx run directory. The volume
TR is the TR definition of the run's imaging sequence (the stored .seq whose Name is neither calibration nor field).
Units are EpiRecon.image calls (TIMESPLIT); the imaging units are set 0. Per volume: the wall time between the ends of
the last imaging units of consecutive repetitions (repetitions 1 on; the first carries calibration), its solve (the
image calls of that repetition) and the rest (outside the solve). A 2D arm simulates one band group of its stack:
GROUPS (default 1) scales its per-volume times to the whole stack, TR_S gives the stack's volume TR (the simulated
sequence's TR covers its one group). Writes OUT_PREFIX.json and OUT_PREFIX.md.
"""
import glob
import json
import os
import re
import sys

import numpy as np


def volume_tr(workdir):
    best = None
    for f in glob.glob(os.path.join(workdir, "store", "*", "*", "*.seq")):
        defs = {}
        with open(f) as h:
            on = False
            for line in h:
                if line.startswith("[DEFINITIONS]"):
                    on = True; continue
                if on and line.startswith("["):
                    break
                if on and line.strip() and not line.startswith("#"):
                    k, *v = line.split()
                    defs[k] = v
        name = " ".join(defs.get("Name", [""]))
        if "TR" in defs and "calibration" not in name and "field" not in name:
            best = (name, float(defs["TR"][0]))
    return best


def main(prefix, *specs):
    rows = []
    for spec in specs:
        label, log, workdir, *extra = spec.split("|")
        groups = int(extra[0]) if extra else 1
        text = open(log).read()
        units = json.loads(re.search(r"TIMESPLIT units (\[.*\])", text).group(1))
        stats = json.loads(re.search(r"recon [0-9.]+ s, (\{.*\}) ->", text).group(1))
        total = float(re.search(r"recon ([0-9.]+) s,", text).group(1))
        img = [u for u in units if u["set"] == 0]
        reps = sorted({u["rep"] for u in img})
        end = {r: max(u["end"] for u in img if u["rep"] == r) for r in reps}
        solve = {r: sum(u["s"] for u in img if u["rep"] == r) for r in reps}
        per = [end[r] - end[reps[i - 1]] for i, r in enumerate(reps) if i >= 1]
        sol = [solve[r] for r in reps[1:]]
        name, tr = volume_tr(workdir)
        if len(extra) > 1:
            tr = float(extra[1])
        per, sol = [groups * v for v in per], [groups * v for v in sol]
        rows.append(dict(label=label, sequence=name, band_groups=groups, volume_tr_s=tr, volumes=len(reps), recon_total_s=total,
                         first_volume_ready_s=end[reps[0]], per_volume_s=float(np.median(per)) if per else None,
                         per_volume_solve_s=float(np.median(sol)) if sol else None,
                         per_volume_outside_solve_s=float(np.median(per) - np.median(sol)) if per else None,
                         peak_rss_gib=stats.get("peak_rss_GiB"), peak_vram_gib=stats.get("peak_vram_GiB")))
    json.dump(rows, open(prefix + ".json", "w"), indent=1)
    with open(prefix + ".md", "w") as h:
        h.write("| protocol | volume TR (s) | per-volume recon (s) | of which solve (s) | outside the solve (s) | first volume ready (s) | peak host RAM (GiB) | peak VRAM (GiB) |\n")
        h.write("|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f = lambda v, d=2: "-" if v is None else f"{v:.{d}f}"  # noqa: E731
            h.write(f"| {r['label']} | {f(r['volume_tr_s'])} | {f(r['per_volume_s'])} | {f(r['per_volume_solve_s'])} | "
                    f"{f(r['per_volume_outside_solve_s'])} | {f(r['first_volume_ready_s'], 1)} | {f(r['peak_rss_gib'], 1)} | {f(r['peak_vram_gib'], 1)} |\n")
    print(open(prefix + ".md").read(), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
