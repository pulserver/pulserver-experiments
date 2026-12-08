import sys, os, glob, time, collections, atexit
sys.path.insert(0, os.getcwd())
import harness as H
from pulserver.recon import gadgets as Gd
from pulserver.recon.handlers import epi as E
from pulserver.recon._units import carries
from pulserver.recon.gadgets import CALIBRATION
from pulserver.mrd._metadata import acquisition_label
E.EPI_MAP_CROP = None
seen = collections.Counter(); info = {}
_call = Gd.CompressChannels.__call__
def call(self, acquisition, data):
    info["slices"] = dict(self._slices)
    sp = int(acquisition_label(acquisition, "encoding_space_ref", 0) or 0); sl = int(acquisition_label(acquisition, "slice", 0) or 0)
    seen[(sp, sl, bool(carries(acquisition, CALIBRATION)))] += 1
    if "basis_at" not in info and self.context.coil_compression is not None: info["basis_at"] = sum(seen.values())
    return _call(self, acquisition, data)
Gd.CompressChannels.__call__ = call
def report():
    cal = sorted({(sp, sl) for (sp, sl, c) in seen if c}); spaces = collections.Counter()
    for (sp, sl, c), n in seen.items(): spaces[sp] += n
    print("HEADER slice counts per space (_slice_counts):", info.get("slices"))
    print("readouts through CompressChannels per space:", dict(spaces), "total", sum(seen.values()))
    print("calibration readouts carry (space, slice):", cal[:20], "... distinct", len(cal))
    print("coil-compression basis first set after readout", info.get("basis_at"))
atexit.register(report)
run = sys.argv[1]; seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
t = time.perf_counter(); H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq); print(f"recon wall {time.perf_counter()-t:.0f} s")
