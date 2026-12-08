"""Isolate a segmented 3D EPI recon fault on one allfx.py raw (diagnostic prototype).

python col32iso.py RUN_DIR REF.npz MODE OUT_PREFIX      MODE in base, search

base: ``EpiRecon`` as production (crop off). search: ``SHOT_PHASE_SEARCH_SHOTS`` raised to the unit's shot count, so a
unit of more than 3 shots has its constant shot phases searched and fitted (pulserver epi ``_shot_phases``) instead of
being solved as one. In both, the first segmented unit's k-space, maps, sampling and shot masks are caught at
``EpiRecon._shot_phases`` and the constant phase of each shot against the first (pulserver ``shot_constants``, the
residual-minimising constant per shot) is printed in degrees, with the shot count and the lines per shot.
Writes OUT_PREFIX.npz (images and headers, as allfx.py).
"""
import glob
import json
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run, ref, mode, prefix):
    E.EPI_MAP_CROP = None
    if os.environ.get("PFFILL"):                       # partial-Fourier fill of the linear solve (pulserver PARTIAL_FOURIER_FILL)
        E.PARTIAL_FOURIER_FILL = os.environ["PFFILL"]
    print("PARTIAL_FOURIER_FILL", E.PARTIAL_FOURIER_FILL, flush=True)
    caught = {}
    shots = E.EpiRecon._shot_phases

    def wrapped(self, volume, maps, sampled, masks, templates, context, l2):
        if not caught:
            caught.update(volume=volume.detach().cpu(), maps=maps.detach().cpu(), sampled=sampled.detach().cpu(),
                          masks=masks.detach().cpu())
            n = int(masks.shape[0])
            lines = [int(m.sum()) for m in masks.reshape(n, -1)]
            print(f"first segmented unit: k-space {tuple(volume.shape)}, {n} shots, lines (samples) per shot {lines}, "
                  f"templates {[t[0] for t in templates]}", flush=True)
            if mode == "search":
                E.SHOT_PHASE_SEARCH_SHOTS = max(E.SHOT_PHASE_SEARCH_SHOTS, n)
            phases = E.shot_constants(volume, maps, sampled, masks, context.device).cpu()
            mean = [float(np.degrees(np.angle(np.exp(1j * p.numpy()).mean()))) for p in phases]
            print("constant phase per shot against the first (deg):", [round(v, 1) for v in mean], flush=True)
        return shots(self, volume, maps, sampled, masks, templates, context, l2)

    E.EpiRecon._shot_phases = wrapped
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"{mode}: recon {seconds:.0f} s -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
