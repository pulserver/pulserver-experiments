"""Which path each single-band 2D EPI unit takes through the plugin, and its image scale (diagnostic).

python mb1probe.py RUN_DIR

Reconstructs RUN_DIR by ``EpiRecon`` and logs, per imaging unit (set, slice, repetition): the acquired lines (count,
first, parity), a hash of the sampling pattern, whether ``_planes_grappa_filled`` returned a fill and whether its
kernel was already held (the plugin's ``grappa_kernels`` grew or not), which slice calibration it took (position,
polarity), whether ``_unfolded`` returned an image (cached unfold) or the conjugate-gradient path ran, and the norm of
the filled k-space and of the image.
"""
import glob
import hashlib
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run):
    rec = {}
    image_fn, fill_fn, unf_fn, solved_fn = (E.EpiRecon.image, E.EpiRecon._planes_grappa_filled, E.EpiRecon._unfolded,
                                            E.EpiRecon._solved)
    calib_fn = E._slice_calibration

    def image(self, kspace, shape, context, data):
        c = data.counters
        rec.clear(); rec.update(set=int(c.get("set", 0)), slice=int(c.get("slice", 0)), rep=int(c.get("repetition", 0)))
        out = image_fn(self, kspace, shape, context, data)
        if rec["set"] == 0:
            print("UNIT", {k: v for k, v in rec.items()}, "image norm", f"{float(np.linalg.norm(np.asarray(out))):.4e}", flush=True)
        return out

    def fill(self, volume, data, bands, device=None):
        s = volume.abs().sum(0) > 0
        lines = torch.nonzero(s.any(dim=-1).reshape(-1, s.shape[-2]).any(0)).flatten()
        before = len(self.grappa_kernels)
        out = fill_fn(self, volume, data, bands, device)
        rec.update(lines=int(lines.numel()), first=int(lines[0]), parity=int(lines[0]) % 2,
                   pattern=hashlib.md5(s.cpu().numpy().tobytes()).hexdigest()[:8], filled=out is not None,
                   kernel_fit=len(self.grappa_kernels) > before,
                   k_in=f"{float(volume.abs().pow(2).sum().sqrt()):.3e}",
                   k_out=None if out is None else f"{float(out.abs().pow(2).sum().sqrt()):.3e}")
        return out

    def unfolded(self, volume, maps, sampled, context, l2):
        out = unf_fn(self, volume, maps, sampled, context, l2)
        rec.update(unfold="cached SenseUnfolding" if out is not None else "None -> CG")
        return out

    def calib(stored, position, polarity):
        out = calib_fn(stored, position, polarity)
        rec.setdefault("calib", []).append((round(float(position), 1), polarity, out is not None))
        return out

    def solved(self, volume, maps, context, *a, **k):
        s = volume.abs().sum(0) > 0
        rec.setdefault("solve_sampled_frac", round(float(s.float().mean()), 3))
        return solved_fn(self, volume, maps, context, *a, **k)

    E.EpiRecon.image, E.EpiRecon._planes_grappa_filled, E.EpiRecon._unfolded, E.EpiRecon._solved = image, fill, unfolded, solved
    E._slice_calibration = calib
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, _ = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    for im in images:
        h = im.getHead()
        print("OUT series", int(h.image_series_index), "slice", int(h.slice), "rep", int(h.repetition),
              "mean", f"{float(np.abs(np.asarray(im.data)).mean()):.4e}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
