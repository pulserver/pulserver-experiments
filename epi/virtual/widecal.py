"""A 3D EPI slab unfolded with coil maps from a calibration of twice its z FOV (diagnostic prototype).

python widecal.py RUN_DIR WIDE_RUN_DIR REF.npz OUT_PREFIX [ARM]      ARM in widecal (default), nocc

RUN_DIR is the slab's run; WIDE_RUN_DIR a run of the same protocol and phantom (``TISSUEZ``) whose z FOV, and so
whose calibration's, is twice the slab's at the same partition thickness (its kz step half the slab's). Both are
reconstructed by ``EpiRecon`` without channel compression (``virtual_coils=None``: the compression basis is fitted to
each stream, so two streams' virtual channels do not match). The wide run's 3D calibration k-space is caught where
the plugin hands it to ``epi_nlinv_estimate``; the slab's run is then reconstructed with ``EpiRecon._solved`` replaced
for the undersampled slab: its kz go on every other kz of the wide grid (centre on centre), the maps are fitted to the
wide calibration by the plugin's own ``epi_nlinv_estimate`` (``bartorch.apps.nlinv_maps``), the slab is unfolded on
the wide grid by ``bartorch.apps.SenseUnfolding`` at the plugin's Tikhonov weight, and the central half of z is kept.
Every later step is the plugin's. ``WIDEMODE=central`` (geometry check) keeps the wide maps' central partitions
and unfolds on the slab's own grid. ``WIDECROP`` (e.g. 0.8) crops the wide maps to their ESPIRiT support
(the plugin's ``EPI_MAP_CROP``, ``bartorch.apps.nlinv_maps`` ``crop``). ``nocc``: the slab's run as production but without channel compression (baseline).

Prints the time and peak VRAM of the maps and the solve. Writes OUT_PREFIX.npz as allfx.py does.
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
from bartorch import apps  # noqa: E402
from extfov import doubled, peak  # noqa: E402
from grappaarm import cell_of  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


class Caught(Exception):
    pass


def seq_of(run):
    return glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]


def main(run, wide, ref, prefix, arm="widecal"):
    E.EPI_MAP_CROP = None
    estimate = E.epi_nlinv_estimate
    caught = {}
    if arm == "widecal":
        def catch(kspace, voxel_mm=None, *a, **k):
            t = torch.as_tensor(kspace)
            if t.ndim == 4 and t.shape[1] > 1:
                caught.update(cal=t.detach().cpu().to(torch.complex64), voxel=voxel_mm)
                raise Caught
            return estimate(kspace, voxel_mm, *a, **k)
        E.epi_nlinv_estimate = catch
        try:
            H.recon(E.EpiRecon(shot_motion=False, virtual_coils=None), os.path.join(wide, "raw.h5"), seq_of(wide))
        except Caught:
            pass
        E.epi_nlinv_estimate = estimate
        print(f"wide calibration {tuple(caught['cal'].shape)}", flush=True)

        solved = E.EpiRecon._solved
        stats = {}

        def wrapped(self, volume, maps, context, *a, **k):
            sampled = volume.abs().sum(dim=0) > 0
            cell = cell_of(sampled.cpu()) if volume.shape[1] > 8 else None
            if stats or cell is None or bool(cell.all()):
                return solved(self, volume, maps, context, *a, **k)
            on = torch.device(context.device) if context.device else volume.device
            n, cal = volume.shape[1], caught["cal"]
            assert cal.shape[1] == 2 * n and cal.shape[0] == volume.shape[0], (tuple(cal.shape), tuple(volume.shape))
            if on.type == "cuda":
                torch.cuda.synchronize(on); torch.cuda.reset_peak_memory_stats(on)
            t = time.perf_counter()
            crop = os.environ.get("WIDECROP")      # ESPIRiT-support crop of the wide maps (plugin EPI_MAP_CROP), e.g. 0.8
            if crop:
                E.EPI_MAP_CROP = float(crop)
            maps2 = torch.as_tensor(estimate(cal, caught["voxel"], crop=bool(crop))).to(torch.complex64)
            E.EPI_MAP_CROP = None
            maps2 = maps2.reshape(maps2.shape[0], *maps2.shape[-3:]).to(on)
            if on.type == "cuda": torch.cuda.synchronize(on)
            stats["maps_s"], stats["maps_GiB"] = time.perf_counter() - t, peak(on)
            t = time.perf_counter()
            if os.environ.get("WIDEMODE") == "central":
                # geometry check: the wide maps' central partitions (the slab's own FOV), unfolded on the slab's grid
                inner = maps2[:, n - n // 2:n - n // 2 + n]
                v = volume.to(on, torch.complex64)
                pattern = v.abs().sum(0) > 0
                image = apps.SenseUnfolding(inner.contiguous(), pattern, max(float(self.l2), E.CG_MIN_L2))(v * pattern)
            else:
                v2 = doubled(volume.to(on, torch.complex64))
                pattern = v2.abs().sum(0) > 0
                image = apps.SenseUnfolding(maps2, pattern, max(float(self.l2), E.CG_MIN_L2))(v2 * pattern)
                image = image[n - n // 2:n - n // 2 + n]
            if on.type == "cuda": torch.cuda.synchronize(on)
            stats["solve_s"], stats["peak_GiB"] = time.perf_counter() - t, peak(on)
            print(f"widecal: slab {tuple(volume.shape)} on a z grid of {2 * n}, {json.dumps(stats)}", flush=True)
            return image.to(volume.device)
        E.EpiRecon._solved = wrapped

    images, seconds = H.recon(E.EpiRecon(shot_motion=False, virtual_coils=None), os.path.join(run, "raw.h5"), seq_of(run))
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"{arm}: recon {seconds:.0f} s -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
