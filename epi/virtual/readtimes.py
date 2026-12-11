"""Scan time of every readout of an allfx run, from its stored Pulseq chain (for a paced replay of its raw).

python readtimes.py WORKDIR OUT.npy

The chain starts at the stored epi.seq and follows each file's NextSequence definition; the files are played back to
back. A readout's time is the end of its ADC block (block durations in BlockDurationRaster units). Prints the readouts
per file, which must add up to the raw's acquisitions.
"""
import glob
import os
import sys

import numpy as np


def parse(path):
    defs, blocks, section = {}, [], None
    for line in open(path):
        s = line.strip()
        if s.startswith("["):
            section = s; continue
        if not s or s.startswith("#"):
            continue
        if section == "[DEFINITIONS]":
            k, *v = s.split(); defs[k] = v
        elif section == "[BLOCKS]":
            f = s.split()
            if f[0].isdigit():
                blocks.append((int(f[1]), int(f[6])))
    return defs, blocks


def main(workdir, out):
    store = os.path.dirname(glob.glob(os.path.join(workdir, "store", "*", "*", "manifest.json"))[0])
    name, t, times = "epi.seq", 0.0, []
    seen = set()
    while name and name not in seen:
        seen.add(name)
        defs, blocks = parse(os.path.join(store, name))
        raster = float(defs["BlockDurationRaster"][0])
        n = 0
        for dur, adc in blocks:
            t += dur * raster
            if adc:
                times.append(t); n += 1
        print(f"{name}: {n} readouts, ends at {t:.3f} s", flush=True)
        name = defs.get("NextSequence", [None])[0]
    np.save(out, np.array(times))
    print(f"{len(times)} readouts over {times[-1]:.2f} s -> {out}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
