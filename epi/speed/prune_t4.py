"""Per-volume time, device memory and host memory of the pruned EPI recon under a T4-class budget.

Runs a cheap harness (epi/cheap2d/cheap2d.py or epi/cheap3d/cheap3d.py) unchanged, with

  * torch.cuda.set_per_process_memory_fraction(T4_FRACTION, default 16/48) before any CUDA allocation, so the
    caching allocator refuses past a 16 GB share of the A40 (OutOfMemoryError, recorded, not hidden);
  * timing wrappers around the production entry points of pulserver EpiRecon:
      _grappa_filled         3D lattice GRAPPA (first call fits the kernels from the slab calibration)
      _planes_grappa_filled  2D split-slice + in-plane GRAPPA (first call fits the kernels per band position)
      _solved                SENSE path (first call builds the unfolding cache)
    and epi.coil_combined when it follows a fill (the GRAPPA path's combine). Each call is bracketed by
    torch.cuda.synchronize(). T4_REPEAT (default 1) calls the outermost wrapped method that many times on the same
    volume, so a harness that solves one volume (cheap3d) yields a first call and repeats;
  * the host peak of the recon phase: VmHWM is reset (/proc/self/clear_refs 5) at the first recon call and read at the
    end (recon calls plus the harness's npz and render after them); the reset also resets getrusage maxrss, so the
    whole-process peak is the larger of maxrss before the reset (object synthesis, coils, compression) and after.

python prune_t4.py HARNESS.py ARGS...   (harness arguments as the harness takes them; its env applies)
The last line printed is a JSON record: calls (name, seconds), peaks, OOM flag.
python prune_t4.py --table LOG...         the records of the logs as the plain table of prune_t4.txt
"""
import json
import os
import resource
import runpy
import statistics
import sys
import time


def table(logs):
    """One row per log: build (first call) and per-volume (median of the repeats) seconds, peaks; 2D x17 band groups."""
    rows = [f"{'run':<18}{'path':<8}{'build s':>9}{'vol s':>9}{'groups':>7}{'vol total s':>12}{'VRAM GiB':>10}"
            f"{'RSS recon GiB':>14}{'RSS proc GiB':>13}  OOM"]
    for log in logs:
        line = [l for l in open(log) if l.startswith("T4RECORD ")]
        if not line:
            rows.append(f"{os.path.basename(log):<18}no record (crashed?)")
            continue
        r = json.loads(line[-1][9:])
        s = r["summary"]
        grappa = "_grappa_filled" in s or "_planes_grappa_filled" in s
        fill = s.get("_grappa_filled") or s.get("_planes_grappa_filled") or s["_solved"]
        comb = s.get("coil_combined") if grappa else None
        build = fill["first_s"] + (comb["first_s"] if comb else 0)
        vol = fill["repeat_median_s"] + (comb["repeat_median_s"] if comb else 0)
        groups = 17 if r["script"] == "cheap2d.py" else 1
        rows.append(f"{os.path.basename(log)[:-4]:<18}{'grappa' if grappa else 'sense':<8}{build:>9.3f}{vol:>9.3f}{groups:>7}"
                    f"{vol * groups:>12.3f}{r['vram_max_allocated_gib']:>10.2f}{r['host_peak_recon_phase_gib']:>14.2f}"
                    f"{max(r['host_maxrss_process_gib'], r['host_maxrss_before_recon_gib'] or 0):>13.2f}  {'yes' if r['oom'] else 'no'}")
    return "\n".join(rows)


if __name__ == "__main__" and sys.argv[1:2] == ["--table"]:
    print(table(sys.argv[2:]))
    sys.exit(0)

import torch  # noqa: E402

FRACTION = eval(os.environ.get("T4_FRACTION", "16/48"))
torch.cuda.set_per_process_memory_fraction(FRACTION, 0)

from pulserver.recon.handlers import epi  # noqa: E402

REPEAT = int(os.environ.get("T4_REPEAT", 1))
calls, state = [], {"depth": 0, "armed": False, "hwm_reset": False, "maxrss_before": None}


def _sync():
    if torch.cuda.is_initialized():
        torch.cuda.synchronize()


def _status(key):
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith(key + ":"):
                return int(line.split()[1]) / 2**20       # kB -> GiB
    return float("nan")


def _reset_hwm():
    if not state["hwm_reset"]:
        state["maxrss_before"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
        state["rss_before"] = _status("VmRSS")
        with open("/proc/self/clear_refs", "w") as f:
            f.write("5")
        state["hwm_reset"] = True


def _timed(name, fn, fill):
    def wrapper(*args, **kwargs):
        if state["depth"]:                                  # nested inside another wrapped call: not timed on its own
            return fn(*args, **kwargs)
        if name == "coil_combined" and not state["armed"]:  # ground-truth combines of the harness, not the recon
            return fn(*args, **kwargs)
        _reset_hwm()
        out = None
        for _ in range(REPEAT if fill or name == "coil_combined" else 1):
            state["depth"] += 1
            try:
                _sync()
                t = time.perf_counter()
                out = fn(*args, **kwargs)
                _sync()
                calls.append((name, time.perf_counter() - t))
            finally:
                state["depth"] -= 1
        state["armed"] = name in ("_grappa_filled", "_planes_grappa_filled")
        return out
    return wrapper


for method in ("_grappa_filled", "_planes_grappa_filled", "_solved"):
    setattr(epi.EpiRecon, method, _timed(method, getattr(epi.EpiRecon, method), True))
epi.coil_combined = _timed("coil_combined", epi.coil_combined, False)

script, sys.argv = sys.argv[1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
oom = None
try:
    runpy.run_path(script, run_name="__main__")
except torch.OutOfMemoryError as error:
    oom = str(error).splitlines()[0]
    print("OUT OF MEMORY:", oom, flush=True)

by = {}
for name, seconds in calls:
    by.setdefault(name, []).append(seconds)
summary = {name: {"first_s": v[0], "repeat_median_s": statistics.median(v[1:]) if len(v) > 1 else None, "calls": v}
           for name, v in by.items()}
record = {
    "script": os.path.basename(script), "args": sys.argv[1:],
    "env": {k: os.environ.get(k) for k in ("RECON_PATH", "MAPS", "REPS", "RZ", "NOISE", "DEVICE", "THREADS", "OPENBLAS_NUM_THREADS")},
    "fraction": FRACTION, "cap_gib": FRACTION * torch.cuda.get_device_properties(0).total_memory / 2**30,
    "summary": summary,
    "vram_max_allocated_gib": torch.cuda.max_memory_allocated() / 2**30 if torch.cuda.is_initialized() else 0.0,
    "vram_max_reserved_gib": torch.cuda.max_memory_reserved() / 2**30 if torch.cuda.is_initialized() else 0.0,
    "host_maxrss_process_gib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20,
    "host_maxrss_before_recon_gib": state["maxrss_before"],
    "host_rss_at_recon_start_gib": state.get("rss_before"),
    "host_peak_recon_phase_gib": _status("VmHWM") if state["hwm_reset"] else None,
    "oom": oom,
}
print("T4RECORD " + json.dumps(record), flush=True)
