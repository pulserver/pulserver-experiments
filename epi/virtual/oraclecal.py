"""Oracle GRAPPA calibration: the central lines of a fully sampled imaging train of the same protocol, on the imaging
stream's virtual channels (diagnostic prototype).

python oraclecal.py IMAGING_RUN ORACLE_RUN OUT.pt [LINES]      LINES: calibration lines along the phase encode (36)

IMAGING_RUN is the undersampled scan; ORACLE_RUN a run of the same protocol sampled in full (allfx.py ``RY=1``,
``SHOTS=ry*shots``, ``RZ=1``: the same lines per shot, echo time and echo shifting, every line and partition). The
imaging stream is reconstructed until its channel compression basis is fitted (``geometric_basis_of``, caught and
the reconstruction stopped); the oracle stream is then reconstructed with that basis in place of its own, so both are
on the same virtual channels, and its slab k-space is caught where ``EpiRecon._solved`` receives it. The central LINES
phase-encode lines over every partition and readout sample are saved as ``(coils, z, LINES, x)`` complex64 to OUT.pt,
the calibration region grappaarm.py takes through ``GRAPPA_CAL``.
"""
import glob
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver.recon import gadgets as G  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


class Done(Exception):
    pass


def seq_of(run):
    return glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]


def main(imaging, oracle, out, lines="36"):
    lines = int(lines)
    fitted = G.geometric_basis_of
    held = {}

    def catch(*a, **k):
        b = fitted(*a, **k)
        held["basis"] = b
        raise Done
    G.geometric_basis_of = catch
    try:
        H.recon(E.EpiRecon(shot_motion=False), os.path.join(imaging, "raw.h5"), seq_of(imaging))
    except Done:
        pass
    basis = held["basis"]
    print(f"imaging basis {basis.matrix.shape}", flush=True)
    G.geometric_basis_of = lambda *a, **k: basis

    solved = E.EpiRecon._solved

    def grab(self, volume, maps, context, *a, **k):
        sampled = volume.abs().sum(0) > 0
        if volume.shape[1] > 8 and "k" not in held:
            frac = float(sampled.float().mean())
            n = volume.shape[2]; c = n // 2
            region = volume[:, :, c - lines // 2:c - lines // 2 + lines].detach().cpu().to(torch.complex64).contiguous()
            filled = float((region.abs().sum(0) > 0).float().mean())
            held["k"] = region
            print(f"oracle slab {tuple(volume.shape)}, sampled fraction {frac:.3f}; region {tuple(region.shape)}, "
                  f"sampled fraction of the region {filled:.3f}", flush=True)
            raise Done
        return solved(self, volume, maps, context, *a, **k)
    E.EpiRecon._solved = grab
    try:
        H.recon(E.EpiRecon(shot_motion=False), os.path.join(oracle, "raw.h5"), seq_of(oracle))
    except Done:
        pass
    torch.save(held["k"], out)
    print(f"oracle calibration -> {out}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
