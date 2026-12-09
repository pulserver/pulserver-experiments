"""3D EPI slab maps fitted on a finer partition grid of the same z FOV (diagnostic prototype).

python padmaps.py RUN_DIR EPI.npz OUT_PREFIX [FACTOR]      FACTOR: partitions of the fitting grid per encoded one (2)

Reconstructs RUN_DIR by ``EpiRecon(shot_motion=False, virtual_coils=None)`` (32 channels, as truemaps.py) with
``epi_nlinv_estimate`` wrapped for the slab calibration: its k-space ``(coils, z, y, x)`` is zero-filled along kz to
FACTOR times the partitions (centre on centre: the same z FOV on a grid FACTOR times finer), the plugin's own
``epi_nlinv_estimate`` (``bartorch.apps.nlinv_maps``, at ``EPI_SOBOLEV``, settable by ``SOBOLEV``) fits the maps
there, and every FACTOR-th partition is kept, the one whose centre is the encoded partition's (partition ``i`` of
the encoded grid lies at ``FACTOR * i`` of the fine one under the centred FFT). The kept maps are compared, per
partition offset 0..FACTOR-1, with the phantom coil's true sensitivities on the encoded grid (truemaps.true_on) to
check that alignment, and are renormalised to unit root sum of squares. Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import json
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
import truemaps  # noqa: E402
from pulserver import virtual  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run, epi_npz, prefix, factor="2"):
    factor = int(factor)
    E.EPI_MAP_CROP = None
    if os.environ.get("SOBOLEV"):
        E.EPI_SOBOLEV = float(os.environ["SOBOLEV"])
    estimate = E.epi_nlinv_estimate
    coil = virtual.Coil("head", receive_model=("HELMET", int(os.environ.get("HEADCOIL", 32))))

    def fine(kspace, voxel_mm=None, *a, **k):
        t = torch.as_tensor(kspace)
        if not (t.ndim == 4 and t.shape[1] > 1):
            return estimate(kspace, voxel_mm, *a, **k)
        n = t.shape[1]
        padded = torch.zeros((t.shape[0], factor * n, *t.shape[2:]), dtype=t.dtype, device=t.device)
        a0 = factor * n // 2 - n // 2
        padded[:, a0:a0 + n] = t
        vox = None if voxel_mm is None else (voxel_mm[0] / factor, *voxel_mm[1:])
        M = torch.as_tensor(estimate(padded, vox, *a, **k))
        m = M.reshape(M.shape[0], *M.shape[-3:])
        print(f"fine maps {tuple(m.shape)} from calibration {tuple(t.shape)} zero-filled to {factor * n} partitions", flush=True)
        S = truemaps.true_on(epi_npz, (n, *m.shape[2:]), coil)
        S = S / np.maximum(np.sqrt((np.abs(S) ** 2).sum(0, keepdims=True)), 1e-12)    # unit RSS, as the fitted maps
        best = None
        for off in range(factor):
            kept = m[:, off::factor][:, :n].detach().cpu().numpy()
            cc = np.mean([np.corrcoef(np.abs(kept[c]).ravel(), np.abs(S[c]).ravel())[0, 1] for c in range(kept.shape[0])])
            print(f"partition offset {off}: mean magnitude correlation with the true maps {cc:.4f}", flush=True)
            if off == 0:
                best = kept
        base = torch.as_tensor(estimate(kspace, voxel_mm, *a, **k))
        b = base.reshape(base.shape[0], *base.shape[-3:]).detach().cpu().numpy()
        cc = np.mean([np.corrcoef(np.abs(b[c]).ravel(), np.abs(S[c]).ravel())[0, 1] for c in range(b.shape[0])])
        print(f"maps fitted on the encoded grid: mean magnitude correlation with the true maps {cc:.4f}", flush=True)
        best = best / np.maximum(np.sqrt((np.abs(best) ** 2).sum(0, keepdims=True)), 1e-12)
        return torch.from_numpy(np.ascontiguousarray(best)).to(base.dtype).reshape(base.shape).to(base.device)
    E.epi_nlinv_estimate = fine

    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False, virtual_coils=None), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(epi_npz, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"pad{factor}: recon {seconds:.0f} s -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
