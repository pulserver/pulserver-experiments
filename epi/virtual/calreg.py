"""z registration of two runs' 3D calibrations (diagnostic prototype): python calreg.py RUN_A RUN_B

Catches each run's 3D calibration k-space where ``EpiRecon`` (no channel compression) hands it to
``epi_nlinv_estimate``, takes its root-sum-of-squares image (``bartorch.fft``, centred unitary), and prints, for B's
partitions against A's grid (B may hold twice the partitions, same thickness), the correlation of A with B's central
partitions shifted by -6..6 partitions, unflipped and flipped in z.
"""
import glob
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bartorch  # noqa: E402
import harness as H  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


class Caught(Exception):
    pass


def calibration_image(run):
    estimate, caught = E.epi_nlinv_estimate, {}

    def catch(kspace, *a, **k):
        t = torch.as_tensor(kspace)
        if t.ndim == 4 and t.shape[1] > 1:
            caught["k"] = t.detach().cpu().to(torch.complex64)
            raise Caught
        return estimate(kspace, *a, **k)
    E.epi_nlinv_estimate = catch
    try:
        seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
        H.recon(E.EpiRecon(shot_motion=False, virtual_coils=None), os.path.join(run, "raw.h5"), seq)
    except Caught:
        pass
    E.epi_nlinv_estimate = estimate
    k = caught["k"]
    return bartorch.fft(k, (-3, -2, -1), inverse=True, unitary=True).abs().pow(2).sum(0).sqrt().numpy()


def main(a, b):
    A, B = calibration_image(a), calibration_image(b)
    n, m = A.shape[0], B.shape[0]
    print(f"A {A.shape}, B {B.shape}", flush=True)
    prof = lambda v: v.reshape(v.shape[0], -1).sum(1)  # noqa: E731
    print("A z profile", np.round(prof(A) / prof(A).max(), 2).tolist())
    print("B z profile", np.round(prof(B) / prof(B).max(), 2).tolist())
    o = (m - n) // 2
    for flip in (False, True):
        Bf = B[::-1] if flip else B
        best = []
        for s in range(-6, 7):
            if o + s < 0 or o + s + n > m:
                continue
            c = np.corrcoef(A.ravel(), Bf[o + s:o + s + n].ravel())[0, 1]
            best.append((round(float(c), 4), s))
        print(f"flip {flip}: correlation by shift (partitions) {sorted(best, reverse=True)[:4]}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
