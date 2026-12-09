"""Navigator phase the EPI plugin fits per excitation against the physiological phase allfx.py played (diagnostic prototype).

python navcheck.py RUN_DIR [PHYSIO]

Reconstructs RUN_DIR with ``EpiRecon`` while ``EpiPhaseCorrection`` is watched: at startup it prints the header's
encoding spaces (recon matrix), the user parameters and which spaces it treats as slabs, with its echo scale; for every
excitation it records the navigator's constant phase (before the echo scale), its encoding space and slice, and
whether the correction is applied (only to a slab space). Excitations are matched in play order to the simulator's
trains (``pulserver.virtual`` ``_physiological`` on the run's sequence): each is compared with the played phase
difference against the first excitation of its location, ``2 pi (f - f_first)``, as an effective time (s) the
navigator read it at, next to the train's navigator time and its centre.

PAIRSCALE env (diagnostic arm): a float replaces the echo scale of the excitations of the encoding spaces listed in
PAIRSPACES (e.g. ``3,5``), and those spaces are corrected as a slab's are. The run's images are then written to
OUT_PREFIX.npz (third argument) as allfx.py writes them.
"""
import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver import virtual  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402
from pulserver.virtual import _fourier as P  # noqa: E402
from pulserver.virtual._timeline import Timeline  # noqa: E402


def main(run, physio="4,1", prefix=None):
    a_resp, a_card = (float(v) for v in physio.split(","))
    field = virtual.PhysiologicalField([a_resp, a_card], [4.0, 1.0], seed=3)
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    tl = Timeline(seq, ".pseg")
    offset_hz, start_s, dwell_s = P._physiological(tl, field)
    sub = np.asarray(tl.played["subsequence"])[tl.readouts.block]
    train = np.cumsum(np.r_[1, np.diff(start_s) <= 0]) - 1
    trains = []
    for k in np.unique(train):
        idx = np.where(train == k)[0]
        trains.append(dict(sub=int(sub[idx[0]]), f=float(offset_hz[idx[0]]), t_nav=float(start_s[idx[:3]].mean()),
                           t_bar=float(np.mean(start_s[idx]))))
    print(f"{len(trains)} trains; per subsequence:", {s: sum(t["sub"] == s for t in trains) for s in set(t["sub"] for t in trains)}, flush=True)

    pair_scale = float(os.environ["PAIRSCALE"]) if os.environ.get("PAIRSCALE") else None
    pair_spaces = {int(s) for s in os.environ.get("PAIRSPACES", "").split(",") if s}
    calls = []
    startup = E.EpiPhaseCorrection.startup

    def watched_startup(self, context):
        startup(self, context)
        h = context.header
        for i, e in enumerate(h.encoding):
            m = e.reconSpace.matrixSize
            print(f"header encoding space {i}: recon matrix {m.x} x {m.y} x {m.z}", flush=True)
        up = h.userParameters
        for kind in ("userParameterLong", "userParameterDouble", "userParameterString"):
            for p in (getattr(up, kind, None) or []):
                print(f"header {kind} {p.name} = {p.value}", flush=True)
        print(f"slab spaces {sorted(self.slabs)}, echo scale {self.echo_scale:.3f} (stated {self.echo_scale_stated})", flush=True)
        if pair_scale is not None:
            self.slabs = set(self.slabs) | pair_spaces
            print(f"PAIRSCALE {pair_scale} on spaces {sorted(pair_spaces)}, now corrected as slabs", flush=True)

    excitation = E.EpiPhaseCorrection._excitation_phase

    def watched(self, acquisition):
        space = int(getattr(acquisition, "encoding_space_ref", 0) or 0)
        scale = self.echo_scale
        if pair_scale is not None and space in pair_spaces:
            self.echo_scale = pair_scale
        try:
            phase = excitation(self, acquisition)
        finally:
            self.echo_scale = scale
        location = (space, int(E.acquisition_label(acquisition, "slice", 0) or 0))
        used = pair_scale if (pair_scale is not None and space in pair_spaces) else scale
        calls.append(dict(location=location, applied=space in self.slabs,
                          raw=None if phase is None else float(phase[0]) / used))
        return phase

    E.EpiPhaseCorrection.startup = watched_startup
    E.EpiPhaseCorrection._excitation_phase = watched
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    print(f"recon {seconds:.0f} s, {len(calls)} navigator fits for {len(trains)} trains", flush=True)

    # in play order, the k-th navigator fit is the k-th train with a navigator; a location's first fit is its reference
    n = min(len(calls), len(trains))
    first = {}
    rows = []
    for c, t in zip(calls[:n], trains[:n]):
        key = c["location"]
        if key not in first:
            first[key] = t
            continue
        df = t["f"] - first[key]["f"]
        if c["raw"] is None or abs(df) < 0.2:
            continue
        measured = math.remainder(c["raw"], 2 * math.pi)
        rows.append((t["sub"], key[0], c["applied"], measured / (2 * math.pi * df), t["t_nav"], t["t_bar"]))
    for s in sorted(set(r[0] for r in rows)):
        r = np.array([x[3:] for x in rows if x[0] == s])
        spaces = sorted(set(x[1] for x in rows if x[0] == s))
        applied = sorted(set(x[2] for x in rows if x[0] == s))
        print(f"subsequence {s} (spaces {spaces}, correction applied {applied}): {len(r)} excitations; navigator-read time "
              f"median {1e3 * np.median(r[:, 0]):.1f} ms (IQR {1e3 * np.percentile(r[:, 0], 25):.1f}..{1e3 * np.percentile(r[:, 0], 75):.1f}); "
              f"navigator at {1e3 * np.median(r[:, 1]):.1f} ms, train centre {1e3 * np.median(r[:, 2]):.1f} ms", flush=True)
    if prefix:
        heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                      position=list(i.getHead().position), read=list(i.getHead().read_dir),
                      phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                      fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
        np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                            heads=json.dumps(heads))


if __name__ == "__main__":
    main(*sys.argv[1:])
