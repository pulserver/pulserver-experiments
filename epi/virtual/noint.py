"""Reconstruct an allfx.py raw with the EPI plugin's intensity (N4 receive-field) correction off (diagnostic);
``INTENSITY=1`` keeps it on, ``SOBOLEV`` sets the slab maps' ``EPI_SOBOLEV``.

python noint.py RUN_DIR REF.npz OUT_PREFIX

``EpiRecon(shot_motion=False, intensity_correction=False)`` (col32 as allfx.py reconstructs it), everything else production (crop off). Writes OUT_PREFIX.npz as
allfx.py does.
"""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def main(run, ref, prefix):
    E.EPI_MAP_CROP = None
    if os.environ.get("SOBOLEV"):                      # the slab maps' Sobolev weight (pulserver EPI_SOBOLEV)
        E.EPI_SOBOLEV = float(os.environ["SOBOLEV"])
    intensity = os.environ.get("INTENSITY", "0") == "1"
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False, intensity_correction=intensity), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(ref, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"noint: recon {seconds:.0f} s -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
