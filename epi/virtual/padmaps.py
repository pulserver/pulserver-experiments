"""3D EPI slab maps fitted on a finer partition grid of the same z FOV, or the phantom's true coil maps, at production
coil compression (diagnostic prototype).

python padmaps.py RUN_DIR EPI.npz OUT_PREFIX ARM      ARM: pad1, pad2, pad3, ... (FACTOR) or true

Reconstructs RUN_DIR by ``EpiRecon(shot_motion=False)`` at the production channel compression (the stream's geometric
basis, ``VIRTUAL_COILS`` virtual channels) with ``epi_nlinv_estimate`` wrapped for the slab calibration
``(virtual channels, z, y, x)``:

- padN: the calibration k-space is zero-filled along kz to N times its partitions, centre on centre (the same z FOV
  on a grid N times finer); the plugin's own ``epi_nlinv_estimate`` (``bartorch.apps.nlinv_maps``, at
  ``EPI_SOBOLEV``) fits the maps there and every N-th partition is kept (encoded partition ``i`` lies at fine
  partition ``N i`` under the centred FFT), renormalised to unit root sum of squares. pad1 is production.
- true: the receive sensitivities of the phantom's coil (truemaps.true_on, physical channels) projected onto the
  stream's virtual channels by the plugin's own ``pulserver.recon._calibration._projected`` with the stream's basis
  (caught where ``geometric_basis_of`` returns it), renormalised to unit root sum of squares.

Every arm prints the mean magnitude correlation of its maps with the compressed true maps (for padN, per partition
offset 0..N-1, the alignment check) and the time of the maps. Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
import truemaps  # noqa: E402
from pulserver import virtual  # noqa: E402
from pulserver.recon import _calibration as C  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def unit(m):
    return m / np.maximum(np.sqrt((np.abs(m) ** 2).sum(0, keepdims=True)), 1e-12)


def corr(a, b):
    return float(np.mean([np.corrcoef(np.abs(a[c]).ravel(), np.abs(b[c]).ravel())[0, 1] for c in range(a.shape[0])]))


def main(run, epi_npz, prefix, arm):
    E.EPI_MAP_CROP = None
    estimate = E.epi_nlinv_estimate
    coil = virtual.Coil("head", receive_model=("HELMET", int(os.environ.get("HEADCOIL", 32))))
    bases = []
    geometric = C.geometric_basis_of

    def catch_basis(*a, **k):
        b = geometric(*a, **k)
        bases.append(b)
        return b
    C.geometric_basis_of = catch_basis
    for mod in [m for m in list(sys.modules.values()) if getattr(m, "geometric_basis_of", None) is geometric]:
        mod.geometric_basis_of = catch_basis
    stats = {}

    def wrapped(kspace, voxel_mm=None, *a, **k):
        t = torch.as_tensor(kspace)
        if not (t.ndim == 4 and t.shape[1] > 1):
            return estimate(kspace, voxel_mm, *a, **k)
        n = t.shape[1]
        start = time.perf_counter()
        base = torch.as_tensor(estimate(kspace, voxel_mm, *a, **k))
        b = base.reshape(base.shape[0], *base.shape[-3:]).detach().cpu().numpy()
        stats["maps_production_s"] = time.perf_counter() - start
        basis = bases[-1]
        S = truemaps.true_on(epi_npz, b.shape[1:], coil)                       # physical channels
        print(f"basis {basis.matrix.shape}, true maps {S.shape}", flush=True)
        if basis.matrix.ndim == 3 and basis.matrix.shape[0] != S.shape[-1]:
            raise SystemExit(f"basis readout grid {basis.matrix.shape[0]} differs from the maps' {S.shape[-1]}")
        T = unit(C._projected(S, basis))                                           # the stream's virtual channels
        print(f"production maps: correlation with the compressed true maps {corr(b, T):.4f}", flush=True)
        if arm == "true":
            out = T
        else:
            N = int(arm[3:])
            if N == 1:
                out = b
            else:
                start = time.perf_counter()
                padded = torch.zeros((t.shape[0], N * n, *t.shape[2:]), dtype=t.dtype, device=t.device)
                a0 = N * n // 2 - n // 2
                padded[:, a0:a0 + n] = t
                vox = None if voxel_mm is None else (voxel_mm[0] / N, *voxel_mm[1:])
                M = torch.as_tensor(estimate(padded, vox, *a, **k))
                m = M.reshape(M.shape[0], *M.shape[-3:]).detach().cpu().numpy()
                stats["maps_s"] = time.perf_counter() - start
                for off in range(N):
                    print(f"pad{N}, partition offset {off}: correlation with the compressed true maps "
                          f"{corr(unit(m[:, off::N][:, :n]), T):.4f}", flush=True)
                out = unit(m[:, 0::N][:, :n])
        return torch.from_numpy(np.ascontiguousarray(out)).to(base.dtype).reshape(base.shape).to(base.device)
    E.epi_nlinv_estimate = wrapped

    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(epi_npz, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"{arm}: recon {seconds:.0f} s, {json.dumps(stats)} -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
