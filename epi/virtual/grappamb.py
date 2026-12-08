"""Lattice GRAPPA in place of the SENSE unfold of a 2D multiband EPI unit, on one allfx.py raw (diagnostic prototype).

python grappamb.py RUN_DIR REF.npz OUT_PREFIX

Reconstructs RUN_DIR by ``EpiRecon`` (crop off) with ``EpiRecon._solved`` wrapped for every multiband unit. The
plugin holds a unit as ``(coils, bands, y, x)`` k-space, its bands a partition axis (centred unitary
``bartorch.fft``) on which blipped CAIPI is a lattice. The lattice holes are filled by ``bartorch.tools.grappa``
with kernels from ``bartorch.tools.grappa_kernel``, fitted on the bands' own calibration slices (the plugin's
``slice_calibrations``, stacked by its ``_band_planes`` and taken to band k-space by ``bartorch.fft`` along the band
axis). The band axis of a DFT is periodic, so both are wrapped circularly along it before the fit and the fill and
cropped after. The filled unit then goes through the plugin's own solve. Prints the cell, the calibration block and
the kernel-fit and apply times (first unit, and the totals).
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
import bartorch  # noqa: E402
from bartorch import tools  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402
from grappaarm import cell_of  # noqa: E402

SIZE = tuple(int(v) for v in os.environ.get("GRAPPA_SIZE", "0,7,5").split(","))
LAMBDA = float(os.environ.get("GRAPPA_LAMBDA", 1e-3))


def central_block(cal):
    """The contiguous run of fully sampled lines (all coils, every readout sample nonzero somewhere) about the centre of ``(coils, bands, y, x)``."""
    full = (cal.abs().sum((0, 1, 3)) > 0).numpy()
    c = len(full) // 2
    if not full[c]:
        return None
    a = c
    while a > 0 and full[a - 1]:
        a -= 1
    b = c
    while b < len(full) - 1 and full[b + 1]:
        b += 1
    return slice(a, b + 1)


def wrap(v, w):
    return torch.cat([v[:, -w:], v, v[:, :w]], dim=1) if w else v


def main(run, ref, prefix):
    E.EPI_MAP_CROP = None
    current = {}
    stats = dict(units=0, fit_s=0.0, apply_s=0.0)
    kernels_of = {}

    image = E.EpiRecon.image

    def image_wrapped(self, kspace, shape, context, data):
        current["data"] = data
        current["self"] = self
        try:
            return image(self, kspace, shape, context, data)
        finally:
            current.clear()

    solved = E.EpiRecon._solved

    def wrapped(self, volume, maps, context, reference=None, bands=False, *a, **k):
        sampled = volume.abs().sum(dim=0) > 0
        if not bands or "data" not in current or bool(sampled.all()):
            return solved(self, volume, maps, context, reference, bands, *a, **k)
        data = current["data"]
        stack = E._band_planes(self.slice_calibrations, data, tuple(volume.shape))
        assert stack is not None, "no calibration slice at some band"
        cal = bartorch.fft(torch.from_numpy(stack).to(torch.complex64), (-3,), unitary=True)
        rows = central_block(cal)
        cell = cell_of(sampled.cpu())
        assert cell is not None, "no lattice period found"
        pz = cell.shape[0]
        size = (pz + 1 + pz % 2, *SIZE[1:]) if SIZE[0] == 0 else SIZE
        w = size[0] // 2
        # tools.grappa anchors the cell at index 0 of the array it is given, and the wrap prepends w partitions
        wrapped_cell = torch.roll(cell, w, dims=0).to(torch.bool)
        key = (int(data.counters.get("slice", 0)), int(data.counters.get("set", 0)))
        t = time.perf_counter()
        if key not in kernels_of:
            region = wrap(cal[:, :, rows], w).contiguous().to(volume.device)
            kernels_of[key] = tools.grappa_kernel(region, wrapped_cell, size, LAMBDA)
            stats["fit_s"] += time.perf_counter() - t
            if not stats["units"]:
                print(f"GRAPPA MB: unit {tuple(volume.shape)}, lattice cell {tuple(cell.shape)} with {int(cell.sum())} "
                      f"sample(s), calibration lines {rows.start}:{rows.stop} of {cal.shape[2]}, kernel {size}, "
                      f"{len(kernels_of[key])} kernels, fit {time.perf_counter() - t:.2f} s", flush=True)
        t = time.perf_counter()
        filled = tools.grappa(wrap(volume.to(torch.complex64), w), kernels_of[key], wrapped_cell)[:, w:w + volume.shape[1]]
        stats["apply_s"] += time.perf_counter() - t
        if os.environ.get("GRAPPA_DUMP") and not stats["units"]:
            torch.save(dict(volume=volume.cpu(), cal=cal, rows=(rows.start, rows.stop), cell=cell, size=size,
                            filled=filled.cpu()), os.environ["GRAPPA_DUMP"])
        stats["units"] += 1
        # partial-Fourier lines the lattice never reached stay empty, as the plugin's zero fill expects
        return solved(self, filled.to(volume.dtype).contiguous(), maps, context, reference, bands, *a, **k)

    E.EpiRecon.image = image_wrapped
    E.EpiRecon._solved = wrapped
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"grappa MB: recon {seconds:.0f} s, {json.dumps(stats)}, {len(kernels_of)} kernel sets -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
