"""Wall-time split of one allfx run's Bloch simulation (diagnostic): python prof.py PROTOCOL OUT (allfx env switches).

Wraps pulserver.virtual._fourier.FourierPlayer's _temporal (blochsim EPG per station), _image (station images),
_acquire_station (coil x term transforms per station) and the module's _transform (NUFFT operator build) with
CUDA-synchronised timers; prints seconds, call counts and the per-station sizes at the end.
"""
import atexit
import collections
import json
import runpy
import sys
import time

import numpy as np
import torch
import pulserver.virtual._fourier as F

T = collections.defaultdict(float)
N = collections.Counter()
INFO = collections.defaultdict(list)


def sync():
    if torch.cuda.is_available():
        torch.cuda.synchronize()


def timed(name, fn, after=None):
    def wrap(*a, **k):
        sync()
        t = time.perf_counter()
        out = fn(*a, **k)
        sync()
        T[name] += time.perf_counter() - t
        N[name] += 1
        if after:
            after(a, k, out)
        return out
    return wrap


def on_temporal(a, k, basis):
    if basis is not None:
        INFO["temporal"].append(dict(station=int(a[1]), readouts=int(len(basis.readouts)),
                                     terms=int(basis.temporal.shape[0]), atoms=int(basis.atoms.numel()),
                                     groups=int(basis.members.numel())))


def on_image(a, k, grid):
    shapes = {}
    for n, v in vars(grid).items() if hasattr(grid, "__dict__") else []:
        if hasattr(v, "shape"):
            shapes[n] = list(v.shape)
    INFO["image"].append(shapes)


P = F.FourierPlayer
P._temporal = timed("a_temporal_epg", P._temporal, on_temporal)
P._image = timed("b_image", P._image, on_image)
P._acquire_station = timed("c_acquire_station", P._acquire_station)
F._transform = timed("c1_transform_build", F._transform)
P._acquired = timed("total_acquired", P._acquired)
P.__init__ = timed("d_player_init", P.__init__)
t0 = time.perf_counter()


@atexit.register
def report():
    tmp = INFO["temporal"]
    terms = [d["terms"] for d in tmp]
    out = dict(wall_s=round(time.perf_counter() - t0, 1), seconds={k: round(v, 1) for k, v in sorted(T.items())},
               calls=dict(N), stations=len({d["station"] for d in tmp}), temporal_calls=len(tmp),
               readouts_in_bases=sum(d["readouts"] for d in tmp),
               readouts_per_basis=dict(min=min((d["readouts"] for d in tmp), default=0),
                                       max=max((d["readouts"] for d in tmp), default=0)),
               terms=dict(min=min(terms, default=0), median=float(np.median(terms)) if terms else 0,
                          max=max(terms, default=0)),
               atoms_max=max((d["atoms"] for d in tmp), default=0), image_shapes=INFO["image"][:2])
    print("PROFILE " + json.dumps(out), flush=True)


sys.argv = ["allfx.py"] + sys.argv[1:]
runpy.run_path("allfx.py", run_name="__main__")
