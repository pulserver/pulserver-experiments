"""Oracle removal of the played physiological field from chosen encoding spaces of an allfx.py raw (diagnostic prototype).

python physio_oracle.py RUN_DIR OUT_DIR SPACES [PHYSIO]      SUBSEQUENCES e.g. 1,2 (the field pair of a 3D run: calibration 0, pair 1 and 2, slab 3); PHYSIO as allfx.py, "4,1"

Rebuilds the ``pulserver.virtual.PhysiologicalField`` allfx.py played (same amplitudes, periods and seed), takes each
readout's offset at its excitation and its sample times from the simulator's own ``_physiological`` on the run's
sequence, and multiplies every readout of the named subsequences (the playout's, read from the sequence: the raw stores every
readout in encoding space 0) by the conjugate of the phase the simulator
applied, ``exp(+2 pi i f (t - t_exc))``. Readouts of the other subsequences are copied as they are. Writes OUT_DIR/raw.h5 and
links the run's ``store``, so OUT_DIR reconstructs as the run does.

ORACLE env: ``full`` (default) the whole phase; ``const`` only each excitation's constant, ``2 pi f tbar`` with tbar the
mean sample time from that excitation over its readouts (its train's centre); ``linear`` only the rest,
``2 pi f (t - tbar)``, the phase that grows along the train and shifts the image along its phase encode.
"""
import glob
import os
import sys

import ismrmrd
import numpy as np
from pulserver import virtual
from pulserver.virtual import _fourier as P
from pulserver.virtual._timeline import Timeline


def main(run, out, spaces, physio="4,1"):
    spaces = {int(s) for s in spaces.split(",")}
    a_resp, a_card = (float(v) for v in physio.split(","))
    field = virtual.PhysiologicalField([a_resp, a_card], [4.0, 1.0], seed=3)
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    timeline = Timeline(seq, ".pseg")
    offset_hz, start_s, dwell_s = P._physiological(timeline, field)
    subsequence = np.asarray(timeline.played["subsequence"])[timeline.readouts.block]
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(os.path.join(out, "store")):
        os.symlink(os.path.abspath(os.path.join(run, "store")), os.path.join(out, "store"))
    src = ismrmrd.Dataset(os.path.join(run, "raw.h5"), "dataset", create_if_needed=False)
    dst = ismrmrd.Dataset(os.path.join(out, "raw.h5"), "dataset", create_if_needed=True)
    dst.write_xml_header(src.read_xml_header())
    n = src.number_of_acquisitions()
    print(f"{n} acquisitions, {len(offset_hz)} simulated readouts", flush=True)
    assert n == len(offset_hz), "raw acquisitions do not map one to one onto the simulated readouts"
    mode = os.environ.get("ORACLE", "full")
    # excitations: a readout starting no later after its excitation than the one before starts a new train
    train = np.cumsum(np.r_[1, np.diff(start_s) <= 0]) - 1
    touched, phases = 0, []
    tbar = {}
    for i in range(n):
        acq = src.read_acquisition(i)
        if int(subsequence[i]) in spaces:
            data = acq.data
            since = start_s[i] + dwell_s[i] * (np.arange(data.shape[1]) + 0.5)
            if train[i] not in tbar:
                same = np.where(train == train[i])[0]
                tbar[train[i]] = float(np.mean(start_s[same] + dwell_s[same] * 0.5 * data.shape[1]))
            if mode == "const":
                since = np.full_like(since, tbar[train[i]])
            elif mode == "linear":
                since = since - tbar[train[i]]
            acq.data[:] = data * np.exp(2j * np.pi * offset_hz[i] * since).astype(np.complex64)
            touched += 1
            phases.append(offset_hz[i])
        dst.append_acquisition(acq)
    dst.close(); src.close()
    f = np.asarray(phases)
    print(f"{len(tbar)} trains touched, mean centre {1e3 * np.mean(list(tbar.values())):.1f} ms after excitation; mode {mode}", flush=True)
    print(f"physiological phase removed from {touched} readouts of subsequences {sorted(spaces)}; their offsets "
          f"{f.min():+.2f} .. {f.max():+.2f} Hz -> {out}/raw.h5", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
