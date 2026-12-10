"""A 2D multiband unit against its own SBRefs: which band encoding the data follow, and the unit rebuilt from them (diagnostic).

python mbcal.py RUN_DIR REF.npz OUT_PREFIX ARM      ARM in fit, synthetic

Reconstructs RUN_DIR by ``EpiRecon`` (pulserver >= 0.4.68, GRAPPA default, 12 virtual channels). At the multiband unit
(``EpiRecon._planes_grappa_filled`` with bands), with ``lines`` its acquired lines, ``kz(l)`` the band partition each
line was read at, and ``S_b`` the SBRef k-space of band b at those lines (``single_band_kspace``, polarity-matched):

- fit: the unit's collapsed lines ``y(l)`` are fitted, by least squares over every coil and readout sample, as
  ``sum_b a_b w_b(l) S_b(l)`` under several encodings w: the plugin's (``bartorch.fft`` of the identity over the band
  axis, centred unitary, row kz(l)), its conjugate, the bands in reverse order, and the kz cycle shifted by +-1; with a
  free complex constant a_b per band. Prints, for each, the relative residual and |a_b|, angle(a_b), the per-band
  constant left between the unit and its SBRefs. The plugin's own separation then runs unchanged.
- synthetic: the unit's collapsed lines are replaced by the plugin's encoding of the SBRefs themselves,
  ``sum_b w_b(l) S_b(l)``, and the plugin separates and reconstructs that; a clean result means the separation is right
  and the acquired multiband data differ from their SBRefs.

Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import json
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
import bartorch  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def lstsq_fit(y, basis):
    """``y`` (n,), ``basis`` (n, bands): complex least squares; returns (coefficients, relative residual)."""
    a = torch.linalg.lstsq(basis, y[:, None]).solution[:, 0]
    return a, float((y - basis @ a).norm() / y.norm())


def main(run, ref, prefix, arm):
    if os.environ.get("CCBASIS"):
        import ccbasis
        ccbasis.install()
    import logging
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    planes_fn = E.EpiRecon._planes_grappa_filled
    done = []

    def wrapped(self, volume, data, bands, device=None):
        if not bands:
            return planes_fn(self, volume, data, bands, device)
        sampled = volume.abs().sum(dim=0) > 0
        nb = volume.shape[1]
        reversed_ = int(data.counters.get("set", 0)) in E.REVERSED_SETS
        positions = [float(p) for p in E.plane_positions(data.data.reference, data.data.space, nb)]
        lines = sampled.any(dim=(0, 2)).nonzero().flatten()
        kz = sampled[:, lines].any(dim=2).to(torch.int8).argmax(dim=0)
        stored = [(s - E.SBREF_SET, a, k) for s, a, k in self.single_band_kspace]
        refs = [E._slice_calibration(stored, p, 1 if reversed_ else 0) for p in positions]
        if any(r is None for r in refs):
            print("MBCAL: an SBRef is missing", flush=True)
            return planes_fn(self, volume, data, bands, device)
        S = torch.stack([torch.as_tensor(np.asarray(r))[:, lines] for r in refs]).to(torch.complex128)   # (b, c, l, x)
        y = volume[:, kz, lines].to(torch.complex128)                                                   # (c, l, x)
        F = bartorch.fft(torch.eye(nb, dtype=torch.complex64), (0,), unitary=True).to(torch.complex128)  # F[kz, band]
        print(f"MBCAL unit {tuple(volume.shape)}, bands at {positions} mm, kz cycle {kz[:2 * nb].tolist()}, "
              f"{len(lines)} lines", flush=True)
        if arm == "fit":
            hyps = {"plugin": F[kz], "conjugate": F[kz].conj(), "reversed bands": F[kz].flip(1),
                    "kz +1": F[(kz + 1) % nb], "kz -1": F[(kz - 1) % nb]}
            for name, w in hyps.items():                                                               # w (l, b)
                basis = (w.T[:, None, :, None] * S).permute(1, 2, 3, 0).reshape(-1, nb)                 # (c*l*x, b)
                a, res = lstsq_fit(y.reshape(-1), basis)
                plain = float((y.reshape(-1) - basis.sum(1)).norm() / y.norm())
                print(f"MBCAL encoding '{name}': residual with a per-band constant {res:.3f} (with none {plain:.3f}); "
                      f"|a| {[round(float(v), 3) for v in a.abs()]}, angle(a) deg "
                      f"{[round(float(v), 1) for v in torch.rad2deg(torch.angle(a))]}", flush=True)
            done.append(1)
            return planes_fn(self, volume, data, bands, device)
        syn = (F[kz].T[:, None, :, None] * S).sum(0).to(volume.dtype)                                  # (c, l, x)
        synthetic = torch.zeros_like(volume)
        synthetic[:, kz, lines] = syn
        print(f"MBCAL synthetic: the unit replaced by its SBRefs collapsed with the plugin's encoding "
              f"(relative difference to the acquired {float((syn - y.to(syn.dtype)).norm() / y.norm()):.3f})", flush=True)
        done.append(1)
        filled = planes_fn(self, synthetic, data, bands, device)
        # reference: the same split-slice fit on band subsets of this group (bartorch.tools.slice_grappa_kernel /
        # slice_grappa at the plugin's kernel and weight), each scored on its own SBRefs
        from bartorch import tools
        dev = filled.device
        groups = ((f"MB{nb}", list(range(nb))),) + ((("MB4", [1, 2, 3, 4]), ("MB3", [0, 2, 4])) if nb == 5 else ())
        for name, idx in groups:
            Sb = S[idx].to(dev, torch.complex64)
            enc = F[kz][:, idx].T.contiguous().to(dev, torch.complex64)
            coll = (enc[:, None, :, None] * Sb).sum(0)
            kern = tools.slice_grappa_kernel(Sb, enc, tuple(E.EPI_GRAPPA_KERNEL), E.EPI_GRAPPA_LAMBDA)
            sep = tools.slice_grappa(coll, kern, tuple(E.EPI_GRAPPA_KERNEL)) / enc[:, None, :, None]
            fid = [round(float((sep[i] - Sb[i]).norm() / Sb[i].norm()), 4) for i in range(len(idx))]
            print(f"MBCAL subset {name} bands {[positions[i] for i in idx]}: separated vs own SBRef {fid}", flush=True)
        # the separated, in-plane-filled bands against the SBRefs they were built from (acquired lines, and all lines)
        planes = bartorch.fft(filled.to(torch.complex64), (1,), inverse=True, unitary=True).to(torch.complex128)
        for b in range(nb):
            sep = planes[:, b, lines]
            print(f"MBCAL synthetic band {b} ({positions[b]:+.1f} mm): separated vs its SBRef at the acquired lines "
                  f"{float((sep - S[b]).norm() / S[b].norm()):.4f}", flush=True)
        return filled

    E.EpiRecon._planes_grappa_filled = wrapped
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=int(i.getHead().repetition),
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"{arm}: recon {seconds:.1f} s, {len(done)} multiband units -> {prefix}.npz", flush=True)
    if not done:
        print("MBCAL NOT APPLIED", flush=True)
        sys.exit(4)


if __name__ == "__main__":
    main(*sys.argv[1:5])
