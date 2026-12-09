"""Coil maps reaching past a 3D EPI slab's encoded FOV, in place of the plugin's solve of the slab (diagnostic prototype).

python extfov.py RUN_DIR REF.npz ARM OUT_PREFIX      ARM in nlinv2x, espirit2

Reconstructs RUN_DIR by ``EpiRecon`` (crop off) with ``EpiRecon._solved`` replaced for the undersampled slab, every
later step (filter, receive field, output) the plugin's own. The slab's 3D calibration k-space is caught where the
plugin hands it to ``epi_nlinv_estimate``.

- nlinv2x: the calibration and the slab k-space are put on a z grid of twice the partitions, each acquired kz on every
  other kz of it (the same kz step over twice the FOV). The maps are fitted on it by the plugin's own
  ``epi_nlinv_estimate`` (``bartorch.apps.nlinv_maps``), which extrapolates them over the doubled z FOV; the slab is
  unfolded on the doubled grid by ``bartorch.apps.SenseUnfolding`` at the plugin's Tikhonov weight, and the central
  half of z (the encoded FOV) is kept.
- espirit2: two sets of ESPIRiT maps (``bartorch.tools.ecalib(maps=2)``) from the calibration's fully sampled centre,
  and the soft-SENSE solve over both sets (``bartorch.linop.CartesianSense`` with a sets axis, ``bartorch.optim.cg``,
  ``EPI_LINEAR_ITERATIONS`` steps at ``EPI_LINEAR_L2``); the image is the root sum of squares of the two sets.

Prints the time and peak VRAM of the maps and of the solve. Writes OUT_PREFIX.npz as allfx.py does.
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
from bartorch import apps, linop, optim, tools  # noqa: E402
from grappaarm import cell_of  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def doubled(k):
    """``(coils, z, y, x)`` k-space with its kz on every other kz of a grid of twice the partitions, centre on centre."""
    n = k.shape[1]
    out = torch.zeros((k.shape[0], 2 * n, *k.shape[2:]), dtype=k.dtype, device=k.device)
    out[:, (n - 2 * (n // 2)) + 2 * torch.arange(n, device=k.device)] = k
    return out


def peak(device):
    return torch.cuda.max_memory_allocated(device) / 2**30 if device.type == "cuda" else float("nan")


def main(run, ref, arm, prefix):
    E.EPI_MAP_CROP = None
    caught = {}
    estimate = E.epi_nlinv_estimate

    def catch(kspace, voxel_mm=None, *a, **k):
        t = torch.as_tensor(kspace)
        if t.ndim == 4 and t.shape[1] > 1 and "cal" not in caught:
            caught.update(cal=t.detach().cpu().to(torch.complex64), voxel=voxel_mm)
        return estimate(kspace, voxel_mm, *a, **k)
    E.epi_nlinv_estimate = catch

    solved = E.EpiRecon._solved
    stats = {}

    def wrapped(self, volume, maps, context, *a, **k):
        sampled = volume.abs().sum(dim=0) > 0
        cell = cell_of(sampled.cpu()) if volume.shape[1] > 8 else None
        if stats or "cal" not in caught or cell is None or bool(cell.all()):
            return solved(self, volume, maps, context, *a, **k)
        on = torch.device(context.device) if context.device else volume.device
        cal, n = caught["cal"], volume.shape[1]
        if on.type == "cuda":
            torch.cuda.synchronize(on); torch.cuda.reset_peak_memory_stats(on)
        t = time.perf_counter()
        if arm == "nlinv2x":
            maps2 = torch.as_tensor(estimate(doubled(cal), caught["voxel"], crop=False)).to(torch.complex64)
            maps2 = maps2.reshape(maps2.shape[0], *maps2.shape[-3:]).to(on)
            if on.type == "cuda": torch.cuda.synchronize(on)
            stats["maps_s"], stats["maps_GiB"] = time.perf_counter() - t, peak(on)
            t = time.perf_counter()
            v2 = doubled(volume.to(on, torch.complex64))
            pattern = v2.abs().sum(0) > 0
            unfolding = apps.SenseUnfolding(maps2, pattern, max(float(self.l2), E.CG_MIN_L2))
            image = unfolding(v2 * pattern)
            a0 = n - n // 2
            image = image[a0:a0 + n]
        else:
            box = cal.abs().sum(0) > 0
            size = tuple(int(box.any(dim=tuple(j for j in range(3) if j != i)).sum()) for i in range(3))
            sets = tools.ecalib(cal.to(on), maps=2, calib_size=size).to(torch.complex64)
            if on.type == "cuda": torch.cuda.synchronize(on)
            stats["maps_s"], stats["maps_GiB"], stats["calib_size"] = time.perf_counter() - t, peak(on), size
            t = time.perf_counter()
            pattern = sampled.to(on).to(torch.complex64)
            A = linop.CartesianSense(sets, (2, *volume.shape[1:]), pattern)
            x = optim.cg((volume.to(on, torch.complex64) * pattern), A, E.EPI_LINEAR_L2,
                         maxiter=E.EPI_LINEAR_ITERATIONS)
            image = x.abs().pow(2).sum(0).sqrt().to(torch.complex64)
        if on.type == "cuda": torch.cuda.synchronize(on)
        stats["solve_s"], stats["peak_GiB"] = time.perf_counter() - t, peak(on)
        print(f"{arm}: slab {tuple(volume.shape)}, {json.dumps(stats)}", flush=True)
        return image.to(volume.device)

    E.EpiRecon._solved = wrapped
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"{arm}: recon {seconds:.0f} s, {json.dumps(stats)} -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
