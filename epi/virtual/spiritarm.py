"""SPIRiT completion of a 3D EPI slab after the plugin's GRAPPA fill (diagnostic prototype).

python spiritarm.py RUN_DIR REF.npz OUT_PREFIX ITERS LAMBDA [ITERS LAMBDA ...]

Reconstructs RUN_DIR by ``EpiRecon(shot_motion=False)`` with ``EPI_UNFOLD = "grappa"`` (pulserver 0.4.66: 9 x 9 kernels on
the forward slab calibration) and ``EpiRecon._grappa_filled`` wrapped: the GRAPPA-filled k-space ``x0`` starts
conjugate gradients (``bartorch.optim.CG``) on

    min_k || P k - y ||^2 + lambda || (G - I) k ||^2

with ``P`` the slab's sampling (``bartorch.linop.Diagonal``), ``y`` its acquired samples and ``G - I`` the SPIRiT
inconsistency (``bartorch.linop.spirit_consistency``) of a kernel fitted on the same calibration the plugin's GRAPPA
uses (``bartorch.tools.spirit_kernel``, extent (pz, 9, 9) with pz the GRAPPA kernel's, Tikhonov 1e-3). The solution is
kept within the slab's acquired box (the plugin's ``_acquired_box``: lines partial Fourier skips stay empty, as its
zero fill expects) and handed on; every later step is the plugin's. Each (ITERS, LAMBDA) pair is one reconstruction
of the same raw: OUT_PREFIX_it{ITERS}_lam{LAMBDA}.npz. Prints the kernel fit, per-iteration and total times, and peak
memory (``torch.cuda`` on a GPU, ``resource`` on the host).

T4EMU=1 on a GPU limits the process to 16 GiB of device memory (``torch.cuda.set_per_process_memory_fraction``) and
torch to 16 threads, as a T4-class recon host would.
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
from bartorch import linop, optim, tools  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def run(run_dir, ref, prefix, iters, lam):
    E.EPI_MAP_CROP = None
    E.EPI_UNFOLD = "grappa"
    stats = {}
    filled_fn = E.EpiRecon._grappa_filled

    def spirit_filled(self, volume, sampled):
        x0 = filled_fn(self, volume, sampled)
        if x0 is None:
            return None
        # the plugin holds the slab on the host; the solve runs on the reconstruction's GPU where there is one
        dev = torch.device("cuda") if os.environ.get("DEVICE") == "cuda" and torch.cuda.is_available() else volume.device
        cuda = dev.type == "cuda"
        if cuda:
            torch.cuda.synchronize(dev); torch.cuda.reset_peak_memory_stats(dev)
        cal = torch.as_tensor(self.grappa_calibration).to(dev, torch.complex64)
        pz = min(3, cal.shape[1] - (1 - cal.shape[1] % 2))
        size = (pz, *E.EPI_GRAPPA_KERNEL)
        t = time.perf_counter()
        kernel = self.__dict__.setdefault("_spirit_kernels", {}).get(size)
        if kernel is None:
            kernel = tools.spirit_kernel(cal, size, 1e-3)
            self._spirit_kernels[size] = kernel
            if cuda:
                torch.cuda.synchronize(dev)
            stats["kernel_fit_s"] = time.perf_counter() - t
        grid = tuple(volume.shape[1:])
        mask = sampled.to(dev).to(torch.complex64)[None]
        P = linop.Diagonal(mask, tuple(volume.shape))
        GI = linop.spirit_consistency(kernel, grid)
        y = (volume.to(dev, torch.complex64) * mask)
        t = time.perf_counter()
        solver = optim.CG(terms=optim.Tikhonov(float(lam), GI), maxiter=int(iters))
        k = solver(y, P, x0=x0.to(dev, torch.complex64))
        if cuda:
            torch.cuda.synchronize(dev)
        stats["solve_s"] = time.perf_counter() - t
        stats["per_iteration_s"] = stats["solve_s"] / max(int(iters), 1)
        if cuda:
            stats["peak_vram_GiB"] = torch.cuda.max_memory_allocated(dev) / 2**30
        stats["kernel_size"] = list(size)
        print(f"SPIRiT {iters} iterations, lambda {lam}: {json.dumps(stats)}", flush=True)
        return (k * E._acquired_box(sampled).to(k.device)).to(volume.device, volume.dtype)

    E.EpiRecon._grappa_filled = spirit_filled
    try:
        seq = glob.glob(os.path.join(run_dir, "store", "*", "*", "sequence.seq"))[0]
        images, seconds = H.recon(E.EpiRecon(shot_motion=False), os.path.join(run_dir, "raw.h5"), seq)
    finally:
        E.EpiRecon._grappa_filled = filled_fn
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    out = f"{prefix}_it{iters}_lam{lam}"
    np.savez_compressed(out + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    print(f"spirit it{iters} lam{lam}: recon {seconds:.0f} s, peak host RSS {rss:.1f} GiB -> {out}.npz", flush=True)


def main(run_dir, ref, prefix, *pairs):
    if os.environ.get("T4EMU") == "1" and torch.cuda.is_available():
        torch.cuda.set_per_process_memory_fraction(16 / 48)
        torch.set_num_threads(16)
        print("T4 emulation: 16 GiB device memory fraction, 16 threads", flush=True)
    for i in range(0, len(pairs), 2):
        run(run_dir, ref, prefix, pairs[i], pairs[i + 1])


if __name__ == "__main__":
    main(*sys.argv[1:])
