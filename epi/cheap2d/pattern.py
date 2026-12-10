"""Write the k-space lattice a 2D EPI protocol plays: the (partition, line) of every imaging and SBRef readout of one volume.

Run with the pypulseqpp under test; cheap2d.py reads the npz, so the ideal check samples what the sequence plays.

python pattern.py PROTOCOL OUT.npz        PROTOCOL in hcp
"""
import sys
import numpy as np
import pypulseqpp as pp
from pypulseqpp import sequences

PROTOCOLS = {
    # HCP 7T fMRI resolution: 1.6 mm, iPAT 2, PF 7/8 (Vu et al., NeuroImage 2017), at MB4 (10 Dec 2026: MB5 band separation at 12 VC left a deep-grey residue), over a FOV that
    # holds the simulated head with margin (cheap2d.FOV_MARGIN), rectangular, phase encoding A-P (10 Dec 2026, as the 7T HCP protocol). Eight slices (two band groups) suffice for the lattice.
    "hcp": dict(fov_x=217.6e-3, fov_y=249.6e-3, n_x=136, n_y=156, n_slices=8, slice_thickness=1.6e-3,
                multiband=4, ry=2, partial_fourier_y=7 / 8, flip_angle_deg=45.0, n_dummy=0),
}


def lattice(seq):
    found = seq.evaluate_labels(evolution="adc")
    keep = found["NAV"] == 0
    slc = found.get("SLC", np.zeros_like(found["LIN"]))
    first = keep & (slc == slc[keep][0])
    par = found.get("PAR", np.zeros_like(found["LIN"]))
    return np.stack([par[first], found["LIN"][first]], 1)


def main(name, out):
    system = pp.Opts(max_grad=70, grad_unit="mT/m", max_slew=200, slew_unit="T/m/s", B0=7.0)
    chain = sequences.epi2D_sequence(system, **PROTOCOLS[name], readout_bandwidth_hz=1.4e6)
    named = {s.definitions["Name"]: s for s in chain}
    scan = chain[-1]
    sbref = named.get("epi_2d_sbref")
    np.savez(out, scan=lattice(scan), sbref=lattice(sbref) if sbref is not None else np.zeros((0, 2), int),
             te=scan.definitions["TE"][0], esp=scan.definitions["EchoSpacing"][0],
             sbref_te=sbref.definitions["TE"][0] if sbref is not None else np.nan,
             version=pp.__version__ if hasattr(pp, "__version__") else "")
    print(name, "TE", scan.definitions["TE"][0], "SBRef TE", None if sbref is None else sbref.definitions["TE"][0],
          "lines", len(np.unique(lattice(scan)[:, 1])))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
