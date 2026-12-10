"""The virtual-channel basis of a 2D multiband EPI stream, chosen from other readouts than production's (diagnostic).

python ccbasis.py capture RUN_DIR OUT.npz     one recon by the installed plugin; records the readouts the production
                                              basis is fitted on (``geometric_basis_of`` input) and, on the same grid
                                              (``CompressChannels._on_grid``), every calibration and SBRef readout
                                              with its set and slice
``import ccbasis; ccbasis.install()``         with CCBASIS (env) set and CCCAPTURE (env) naming the capture file:
                                              the stream's basis is fitted on those readouts instead

CCBASIS:
- cal5: ``geometric_basis_of`` (BART ``cc -G``) on the calibration readouts of all five slices of the band group
- sbref5: the same on the SBRef readouts of all five slices
- svd: one basis for every readout position (``pulserver.recon._calibration.basis_of``, BART ``cc``) on the calibration
  and SBRef readouts of all five slices, held as a geometric basis (the same projection at every position)
Every arm keeps 12 virtual channels.
"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def install():
    from pulserver.recon import _calibration as C, gadgets as Gd

    arm, path = os.environ["CCBASIS"], os.environ["CCCAPTURE"]
    cap = np.load(path)
    lines, kind = cap["lines"], cap["kind"]                          # (coils, n, readout), n: 0 calibration, 1 SBRef
    produce = Gd.geometric_basis_of

    def chosen(_lines, n_virtual):
        if arm == "cal5":
            use = lines[:, kind == 0]
        elif arm == "sbref5":
            use = lines[:, kind == 1]
        else:
            use = lines
        if arm in ("cal5", "sbref5"):
            basis = produce(use, n_virtual)
        else:
            plain = C.basis_of(use.reshape(use.shape[0], -1), n_virtual)
            m = np.asarray(plain.matrix)
            projection = m[:, :n_virtual].conj().T if m.shape[0] == use.shape[0] else m[:n_virtual]
            basis = C.Basis(np.ascontiguousarray(np.broadcast_to(projection, (use.shape[2], *projection.shape))
                                                 ).astype(np.complex64), n_virtual, plain.id + "-svd")
        print(f"CCBASIS {arm}: fitted on {use.shape[1]} readouts (production would use {_lines.shape[1]}), "
              f"{n_virtual} virtual channels", flush=True)
        return basis
    Gd.geometric_basis_of = chosen


def capture(run, out):
    import harness as H
    from pulserver.recon import gadgets as Gd
    from pulserver.recon.handlers import epi as E

    produce, seen, rows = Gd.geometric_basis_of, {}, []

    def logged(lines, n_virtual):
        seen["shape"] = lines.shape
        print(f"PRODUCTION BASIS: geometric_basis_of on {lines.shape} (coils, readouts, columns)", flush=True)
        return produce(lines, n_virtual)
    Gd.geometric_basis_of = logged
    call = Gd.CompressChannels.__call__

    def record(self, acquisition, data):
        if Gd.carries(acquisition, Gd.AcquisitionFlag.IS_NOISE_MEASUREMENT):
            return call(self, acquisition, data)
        calib = Gd.carries(acquisition, Gd.CALIBRATION)
        s = int(Gd.acquisition_label(acquisition, "set", 0) or 0)
        if (calib or s == E.SBREF_SET) and not Gd.carries(acquisition, Gd._FOLLOWING):
            rows.append((0 if calib else 1, int(Gd.acquisition_label(acquisition, "slice", 0) or 0),
                         self._on_grid(acquisition, np.asarray(data))))
        return call(self, acquisition, data)
    Gd.CompressChannels.__call__ = record
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    width = max(r[2].shape[-1] for r in rows)
    rows = [r for r in rows if r[2].shape[-1] == width]
    kinds = np.array([r[0] for r in rows]); slices = np.array([r[1] for r in rows])
    for k, name in ((0, "calibration"), (1, "SBRef")):
        print(f"captured {name}: {int((kinds == k).sum())} readouts over slices {sorted(set(slices[kinds == k].tolist()))}",
              flush=True)
    np.savez(out, lines=np.stack([r[2] for r in rows], axis=1).astype(np.complex64), kind=kinds, slice=slices)


if __name__ == "__main__":
    if sys.argv[1] == "capture":
        capture(sys.argv[2], sys.argv[3])
