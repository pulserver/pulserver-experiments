"""Band-separation variants of a 2D multiband EPI run on the installed plugin's GRAPPA default (diagnostic prototype).

python sgarms.py RUN_DIR REF.npz OUT_PREFIX ARM      ARM in split, joint

Reconstructs RUN_DIR by ``EpiRecon`` (pulserver >= 0.4.68: 2D multiband units separated by split-slice GRAPPA on their
SBRefs, then each band filled in plane, ``EpiRecon._planes_grappa_filled``), at the production 12 virtual channels,
with one change to how the bands of a multiband unit are separated:

- split: the split-slice kernel (``bartorch.tools.slice_grappa_kernel`` / ``bartorch.tools.slice_grappa``) at
  SG_KERNEL x SG_KERNEL (env, default the plugin's) and Tikhonov SG_LAMBDA (env, default the plugin's); the in-plane
  fill keeps the plugin's kernel and weight.
- joint: the columnar recipe on the unit as the plugin holds it, a CAIPI lattice over (band k, ky, kx) on the centred
  unitary band axis: one lattice GRAPPA (``bartorch.tools.lattice_cell`` / ``grappa_kernel`` / ``grappa``), kernel
  (5, 9, 9) (JOINT_KERNEL env), calibrated on the band-axis FFT (``bartorch.fft``, unitary) of the stacked slice
  calibrations of the unit's bands (the plugin's ``slice_calibrations``, polarity-matched). The band axis of a DFT is
  periodic, so calibration and unit are wrapped by one whole period on both sides (``torch.cat`` of index slices)
  before the fit and the fill, and the middle period is kept, within the acquired box. Slices (no bands) keep the
  plugin's own fill.

Prints fit and apply times per unit. Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import json
import os
import resource
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
import bartorch  # noqa: E402
from bartorch import tools  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run, ref, prefix, arm):
    import logging
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    stats = dict(fit_s=0.0, apply_s=0.0, units=0)
    sync = torch.cuda.synchronize if torch.cuda.is_available() else (lambda: None)
    if arm == "split":
        size = (int(os.environ["SG_KERNEL"]),) * 2 if os.environ.get("SG_KERNEL") else tuple(E.EPI_GRAPPA_KERNEL)
        lam = float(os.environ.get("SG_LAMBDA", E.EPI_GRAPPA_LAMBDA))
        fit, fill = tools.slice_grappa_kernel, tools.slice_grappa

        def sfit(bands, encoding, _size=None, _lam=None):
            sync(); t = time.perf_counter(); out = fit(bands, encoding, size, lam); sync()
            stats["fit_s"] += time.perf_counter() - t
            return out

        def sfill(collapsed, kernels, _size=None):
            sync(); t = time.perf_counter(); out = fill(collapsed, kernels, size); sync()
            stats["apply_s"] += time.perf_counter() - t; stats["units"] += 1
            return out
        tools.slice_grappa_kernel, tools.slice_grappa = sfit, sfill
        print(f"split-slice kernel {size}, lambda {lam}", flush=True)
    else:
        size = tuple(int(v) for v in os.environ.get("JOINT_KERNEL", "5,9,9").split(","))
        planes_fn, kernels = E.EpiRecon._planes_grappa_filled, {}

        def joint(self, volume, data, bands, device=None):
            if not bands:
                return planes_fn(self, volume, data, bands, device)
            sampled = volume.abs().sum(dim=0) > 0
            home = volume.device
            on = torch.device(device) if device else home
            reversed_ = int(data.counters.get("set", 0)) in E.REVERSED_SETS
            positions = E.plane_positions(data.data.reference, data.data.space, volume.shape[1])
            nb = volume.shape[1]
            wrap = lambda x: torch.cat((x[:, -nb:], x, x[:, :nb]), dim=1)   # noqa: E731  one period each side
            key = (tuple(positions), reversed_)
            sync(); t = time.perf_counter()
            if key not in kernels:
                cals = [E._slice_calibration(self.slice_calibrations, p, 1 if reversed_ else 0) for p in positions]
                if any(c is None for c in cals):
                    print("JOINT: no slice calibration for some band; plugin fill", flush=True)
                    return planes_fn(self, volume, data, bands, device)
                stacked = torch.stack([torch.as_tensor(np.asarray(c)) for c in cals], dim=1)          # (coils, bands, y, x)
                region = torch.as_tensor(E._acquired_region(stacked.numpy()))
                cal = bartorch.fft(region.to(on, torch.complex64), (1,), unitary=True)              # band axis -> band k
                pattern = wrap(sampled[None].to(on))[0]
                cell = tools.lattice_cell(pattern.cpu())
                kernels[key] = (tools.grappa_kernel(wrap(cal), cell, size, E.EPI_GRAPPA_LAMBDA), cell)
                sync(); stats["fit_s"] += time.perf_counter() - t
                print(f"JOINT: calibration {tuple(cal.shape)} (wrapped {nb} each side), lattice cell {tuple(cell.shape)}, "
                      f"kernel {size}, fitted in {time.perf_counter() - t:.2f} s", flush=True)
            k, cell = kernels[key]
            sync(); t = time.perf_counter()
            filled = tools.grappa(wrap(volume.to(on, torch.complex64)), k, cell)[:, nb:2 * nb]
            filled = filled * E._acquired_box(sampled).to(on)
            sync(); stats["apply_s"] += time.perf_counter() - t; stats["units"] += 1
            return filled.to(home, volume.dtype)
        E.EpiRecon._planes_grappa_filled = joint

    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=int(i.getHead().repetition),
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    stats["peak_rss_GiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    if torch.cuda.is_available():
        stats["peak_vram_GiB"] = torch.cuda.max_memory_allocated() / 2**30
    print(f"{arm}: recon {seconds:.1f} s, {json.dumps(stats)} -> {prefix}.npz", flush=True)
    if stats["units"] == 0:
        print("BAND SEPARATION NOT APPLIED", flush=True)
        sys.exit(4)


if __name__ == "__main__":
    main(*sys.argv[1:5])
