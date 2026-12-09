"""fieldarms 'fitted' with navcheck's PAIRSCALE patch in place (diagnostic): python navarm.py RUN EPI.npz PROTOCOL PREFIX"""
import os, sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
import navcheck, fieldarms
from pulserver.recon.handlers import epi as E
scale, spaces = float(os.environ["PAIRSCALE"]), {int(s) for s in os.environ["PAIRSPACES"].split(",")}
startup, excitation = E.EpiPhaseCorrection.startup, E.EpiPhaseCorrection._excitation_phase
def st(self, context):
    startup(self, context); self.slabs = set(self.slabs) | spaces
    print("slabs now", sorted(self.slabs), "pair navigator scale", scale, flush=True)
def ex(self, acquisition):
    space = int(getattr(acquisition, "encoding_space_ref", 0) or 0); keep = self.echo_scale
    if space in spaces: self.echo_scale = scale
    try: return excitation(self, acquisition)
    finally: self.echo_scale = keep
E.EpiPhaseCorrection.startup, E.EpiPhaseCorrection._excitation_phase = st, ex
run, epi, protocol, prefix = sys.argv[1:5]
fieldarms.main(run, epi, protocol, "fitted", prefix)
