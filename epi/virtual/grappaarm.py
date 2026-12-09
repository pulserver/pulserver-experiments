"""Lattice GRAPPA in place of the SENSE unfold of a 3D EPI slab, on one allfx.py raw (diagnostic prototype).

python grappaarm.py RUN_DIR REF.npz OUT_PREFIX

Reconstructs RUN_DIR by ``EpiRecon`` (crop off) with ``EpiRecon._solved`` wrapped: the imaging slab's undersampled
k-space (``(coils, z, y, x)``, as the plugin holds it after compression, ramp regridding and phase correction) has
the samples its lattice skips filled by ``bartorch.tools.grappa`` (kernels from ``bartorch.tools.grappa_kernel``,
fitted on the fully sampled centre of the 3D calibration scan the plugin hands ``epi_nlinv_estimate``); the filled
k-space then goes through the plugin's own solve, now fully sampled, so coil combination by its maps, the partial
Fourier handling, field correction and every later step stay the production ones. The lattice cell is read from the
unit's own sampling (one period along z and y, extent 1 along the readout). Prints the kernel-fit and apply times. ``GRAPPA_CAL`` (a .pt of ``(coils, z, y, x)`` k-space on the same virtual
channels) replaces the calibration region. ``SHOTMOTION=0`` reconstructs without the shot-pose fit (col32, as allfx.py).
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
from bartorch import tools  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402

SIZE = tuple(int(v) for v in os.environ.get("GRAPPA_SIZE", "0,5,5").split(","))   # 0: the cell's z period + 1, made odd
LAMBDA = float(os.environ.get("GRAPPA_LAMBDA", 1e-3))


def cell_of(sampled):
    """The smallest (pz, py, 1) lattice cell of a (z, y, x) sampling mask, anchored at the grid origin.

    The period is read inside the bounding box of the sampled (z, y) lines (partial Fourier leaves the box's outside
    empty) and must hold exactly over every whole period there; the cell is then rolled so that cell[a, b] is the
    sampling of every (z, y) with z % pz == a and y % py == b.
    """
    zy = (sampled.any(-1) if sampled.ndim == 3 else sampled).numpy().astype(bool)
    zs, ys = np.where(zy.any(1))[0], np.where(zy.any(0))[0]
    z0, y0 = int(zs[0]), int(ys[0])
    box = zy[z0:int(zs[-1]) + 1, y0:int(ys[-1]) + 1]
    nz, ny = box.shape
    for pz in range(1, nz + 1):
        for py in range(1, ny + 1):
            fz, fy = (nz // pz) * pz, (ny // py) * py
            if (fz < 2 * pz and pz < nz) or (fy < 2 * py and py < ny):
                continue
            tile = box[:pz, :py]
            if not tile.any():
                continue
            block = box[:fz, :fy].reshape(fz // pz, pz, fy // py, py)
            if bool((block == tile[None, :, None, :]).all()):
                cell = np.roll(tile, (z0 % pz, y0 % py), axis=(0, 1))
                return torch.from_numpy(cell.copy())[..., None]
    return None


def install():
    """Wrap ``epi_nlinv_estimate`` (to catch the 3D calibration) and ``EpiRecon._solved`` (lattice GRAPPA fill of the
    first undersampled slab unit) in place; return the dict the fit and apply times are written to."""
    calibration = {}
    estimate = E.epi_nlinv_estimate

    def catch(kspace, *a, **k):
        if torch.as_tensor(kspace).ndim == 4 and torch.as_tensor(kspace).shape[1] > 1 and "k" not in calibration:
            calibration["k"] = torch.as_tensor(kspace).detach().cpu().to(torch.complex64)
        return estimate(kspace, *a, **k)
    E.epi_nlinv_estimate = catch

    solved = E.EpiRecon._solved
    stats = {}

    def wrapped(self, volume, maps, context, *a, **k):
        sampled = volume.abs().sum(dim=0) > 0
        if volume.shape[1] > 8 and "k" in calibration and not stats and not bool(sampled.all()):
            cal = calibration["k"]
            box = cal.abs().sum(0) > 0
            sl = tuple(slice(int(np.where(box.any(axis=tuple(j for j in range(3) if j != i)))[0][0]),
                             int(np.where(box.any(axis=tuple(j for j in range(3) if j != i)))[0][-1]) + 1) for i in range(3))
            region = cal[(slice(None), *sl)].contiguous()
            if os.environ.get("GRAPPA_CAL"):                 # an external calibration region (oraclecal.py), same channels
                region = torch.load(os.environ["GRAPPA_CAL"]).to(torch.complex64).contiguous()
                print(f"GRAPPA calibration from {os.environ['GRAPPA_CAL']}: {tuple(region.shape)}", flush=True)
            cell = cell_of(sampled.cpu())
            assert cell is not None, "no lattice period found"
            lines = sampled.any(-1).sum().item()
            print(f"GRAPPA: unit {tuple(volume.shape)}, lattice cell {tuple(cell.shape)} with {int(cell.sum())} sample(s), "
                  f"calibration region {tuple(region.shape)}, kernel {SIZE}, sampled (z, y) lines {lines}", flush=True)
            cuda = volume.device.type == "cuda"
            if cuda:
                torch.cuda.synchronize(volume.device); torch.cuda.reset_peak_memory_stats(volume.device)
                base_gib = torch.cuda.memory_allocated(volume.device) / 2**30
            t = time.perf_counter()
            size = tuple(SIZE)
            if size[0] == 0:
                size = (cell.shape[0] + 1 + cell.shape[0] % 2, *size[1:])
            print(f"GRAPPA kernel extent {size}", flush=True)
            kernels = tools.grappa_kernel(region.to(volume.device), cell.to(torch.bool), size, LAMBDA)
            if cuda:
                torch.cuda.synchronize(volume.device)
            stats["fit_s"] = time.perf_counter() - t
            t = time.perf_counter()
            filled = tools.grappa(volume.to(torch.complex64), kernels, cell.to(torch.bool))
            if cuda:
                torch.cuda.synchronize(volume.device)
                stats["peak_GiB"] = torch.cuda.max_memory_allocated(volume.device) / 2**30
                stats["extra_GiB"] = stats["peak_GiB"] - base_gib    # above what was allocated before the fit
            stats["apply_s"] = time.perf_counter() - t
            print(f"GRAPPA kernel fit {stats['fit_s']:.2f} s ({len(kernels)} kernels), apply {stats['apply_s']:.2f} s", flush=True)
            # partial-Fourier lines the lattice never reached stay empty, as the plugin's zero fill expects
            return solved(self, filled.to(volume.dtype), maps, context, *a, **k)
        return solved(self, volume, maps, context, *a, **k)
    E.EpiRecon._solved = wrapped
    return stats



def main(run, ref, prefix):
    E.EPI_MAP_CROP = None
    stats = install()
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    shot_motion = os.environ.get("SHOTMOTION", "1") == "1"      # 0 for col32, which allfx.py reconstructs without the pose fit
    images, seconds = H.recon(E.EpiRecon(shot_motion=shot_motion), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"grappa: recon {seconds:.0f} s, {json.dumps(stats)} -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
