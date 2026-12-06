"""Second-order spherical-harmonic shim of BrainWeb's field over the brain, as a 7T head shim leaves it."""
import functools, numpy as np

def second_order(field, brain):
    z, y, x = (a.astype(np.float64) - a[brain].mean() for a in np.indices(field.shape))
    terms = [np.ones_like(x), x, y, z, x * x - y * y, x * y, x * z, y * z, 2 * z * z - x * x - y * y]
    basis = np.column_stack([t[brain] for t in terms])
    c, *_ = np.linalg.lstsq(basis, field[brain].astype(np.float64), rcond=None)
    return (field - sum(ci * t for ci, t in zip(c, terms))).astype(np.float32)

def shimmed(cls):
    class Shimmed(cls):
        @functools.cached_property
        def field_ppm(self):
            f = cls.field_ppm.func(self)
            brain = self.fractions[..., 1:4].sum(-1) > 0.5
            f = second_order(f, brain)
            import os
            if os.environ.get("FIELDFILL"):
                from scipy import ndimage as nd
                tissue = self.fractions[..., 0] < float(os.environ["FIELDFILL"])
                idx = nd.distance_transform_edt(~tissue, return_distances=False, return_indices=True)
                f = f[tuple(idx)]
            return f
    return Shimmed

#: Air cavities of the head, in BrainWeb's (Talairach-like) mm: centre (x, y, z) and semi-axes.
#: Right +x, anterior +y, superior +z. Brain voxels are never turned to air.
CAVITIES = {
    "frontal sinus": ((0, 80, 6), (13, 5, 10)),
    "ethmoid cells": ((0, 48, -20), (8, 14, 9)),
    "sphenoid sinus": ((0, 15, -32), (13, 11, 9)),
    "nasal cavity": ((0, 62, -45), (9, 20, 15)),
    "maxillary sinus R": ((30, 45, -52), (12, 15, 14)),
    "maxillary sinus L": ((-30, 45, -52), (12, 15, 14)),
    "ear canal R": ((72, -18, -42), (13, 4, 4)),
    "ear canal L": ((-72, -18, -42), (13, 4, 4)),
    "mastoid cells R": ((55, -35, -45), (9, 10, 10)),
    "mastoid cells L": ((-55, -35, -45), (9, 10, 10)),
    "oral cavity": ((0, 40, -68), (25, 20, 5)),
}

def with_cavities(cls):
    class Cavities(cls):
        @functools.cached_property
        def fractions(self):
            from pulserver.virtual._brainweb import _FIRST_VOXEL_MM as O
            f = np.array(cls.fractions.func(self))
            z, y, x = (np.arange(n, dtype=np.float32) + O[a] for n, a in zip(f.shape[:3], "zyx"))
            z, y, x = z[:, None, None], y[None, :, None], x[None, None, :]
            air = np.zeros(f.shape[:3], bool)
            for (cx, cy, cz), (ax, ay, az) in CAVITIES.values():
                air |= ((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2 + ((z - cz) / az) ** 2 <= 1
            air &= f[..., 1:4].sum(-1) < 0.5
            f[air] = 0.0; f[air, 0] = 1.0
            import os
            # NOFAT removes fat signal only; the susceptibility field reads the background
            # fraction, so fat must stay tissue there.
            if os.environ.get("NOFAT"): f[..., 4] = 0.0
            # FATZ=in|out keeps fat only inside|outside the slab (|z_phys| <= FATSLAB/2, z_phys = z + ZSHIFT): K7(b)
            if os.environ.get("FATZ"):
                zp = (z[:, 0, 0] * 1e-3 + float(os.environ.get("ZSHIFT", 0)) * 1e-3)
                inside = np.abs(zp) <= float(os.environ.get("FATSLAB", 0.1152)) / 2
                f[(~inside if os.environ["FATZ"] == "in" else inside), :, :, 4] = 0.0
            return f
    return Cavities
