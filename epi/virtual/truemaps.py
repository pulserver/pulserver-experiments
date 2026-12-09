"""A 3D EPI slab reconstructed with the phantom's true coil sensitivities in place of the fitted maps (diagnostic).

python truemaps.py RUN_DIR EPI.npz OUT_PREFIX [ARM]      ARM in true (default), nlinv

Both arms reconstruct RUN_DIR by ``EpiRecon(shot_motion=False, virtual_coils=None)``: no channel compression, so the
maps are those of the receive channels the simulator played. ``nlinv``: the plugin's own maps (baseline at 32
channels). ``true``: ``epi_nlinv_estimate`` is wrapped: its maps are computed as usual, and the receive sensitivities
of the phantom's coil (``pulserver.virtual.Coil("head", receive_model=("HELMET", HEADCOIL)).receive``) are evaluated
at the centres of the same grid, ``(coils, z, phase, read)``, from EPI.npz's image headers (positions in mm, read and
phase directions, extended by the encoded partitions beyond the slab). Of the eight orientations of the array (a flip
of each axis), the one whose magnitudes correlate best with the fitted maps' is taken; the true maps are normalised to
unit root sum of squares and returned in place of the fitted ones. Writes OUT_PREFIX.npz as allfx.py does.
"""
import glob
import itertools
import json
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver import virtual  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def grid_points(epi_npz, shape):
    """Physical points (m) of the centres of a ``(z, phase, read)`` grid of ``shape`` from the image headers."""
    heads = sorted(json.loads(str(np.load(epi_npz, allow_pickle=True)["heads"])), key=lambda h: h["position"][2])
    h0 = heads[0]
    nr, npe = h0["matrix"][0], h0["matrix"][1]
    assert (npe, nr) == tuple(shape[1:]), (h0["matrix"], shape)
    dr, dp = h0["fov"][0] / nr, h0["fov"][1] / npe
    zs = np.array([h["position"][2] for h in heads]); dz = zs[1] - zs[0]
    nz = shape[0]; extra = (nz - len(zs)) // 2
    zc = zs[0] + dz * (np.arange(nz) - extra)
    read, phase = np.asarray(h0["read"]), np.asarray(h0["phase"])
    c = np.asarray(h0["position"])
    j = (np.arange(nr) - nr / 2) * dr
    i = (np.arange(npe) - npe / 2) * dp
    P = np.empty((nz, npe, nr, 3))
    P[...] = c
    P[..., 2] = zc[:, None, None]
    P += i[None, :, None, None] * phase + j[None, None, :, None] * read      # read and phase lie in the axial plane
    return P * 1e-3


def true_on(epi_npz, shape, coil):
    """The coil's receive sensitivities ``(coils, *shape)`` at the centres of the ``(z, phase, read)`` grid of
    ``shape``: the model is slow per point and smooth, so it is evaluated every ``TRUEMAPS_STEP`` voxels in-plane (every
    partition) and interpolated linearly."""
    from scipy.interpolate import RegularGridInterpolator
    P = grid_points(epi_npz, shape)
    step = int(os.environ.get("TRUEMAPS_STEP", 8))
    ii = np.unique(np.r_[np.arange(0, P.shape[1], step), P.shape[1] - 1])
    jj = np.unique(np.r_[np.arange(0, P.shape[2], step), P.shape[2] - 1])
    coarse = np.asarray(coil.receive(P[:, ii][:, :, jj].reshape(-1, 3))).reshape(P.shape[0], len(ii), len(jj), -1)
    zi, yi, xi = np.meshgrid(np.arange(P.shape[0]), np.arange(P.shape[1]), np.arange(P.shape[2]), indexing="ij")
    q = np.stack([zi.ravel(), yi.ravel(), xi.ravel()], -1)
    S = np.empty((coarse.shape[-1], *P.shape[:3]), np.complex64)
    for c in range(coarse.shape[-1]):
        S[c] = RegularGridInterpolator((np.arange(P.shape[0]), ii, jj), coarse[..., c])(q).reshape(P.shape[:3])
    return S


def main(run, epi_npz, prefix, arm="true"):
    E.EPI_MAP_CROP = None
    estimate = E.epi_nlinv_estimate
    if arm == "true":
        coil = virtual.Coil("head", receive_model=("HELMET", int(os.environ.get("HEADCOIL", 32))))

        def true_maps(kspace, voxel_mm=None, *a, **k):
            fitted = estimate(kspace, voxel_mm, *a, **k)
            t = torch.as_tensor(kspace)
            if not (t.ndim == 4 and t.shape[1] > 1):
                return fitted
            M = torch.as_tensor(fitted)
            m = M.reshape(M.shape[0], *M.shape[-3:]).detach().cpu().numpy()
            S = true_on(epi_npz, m.shape[1:], coil)
            S = S / np.maximum(np.sqrt((np.abs(S) ** 2).sum(0, keepdims=True)), 1e-12)
            am = np.abs(m).reshape(m.shape[0], -1)
            best = None
            for flips in itertools.product((False, True), repeat=3):
                axes = tuple(1 + a for a, f in enumerate(flips) if f)
                Sf = np.flip(S, axes) if axes else S
                cc = np.mean([np.corrcoef(np.abs(Sf[c]).ravel(), am[c])[0, 1] for c in range(m.shape[0])])
                print(f"true maps, flips (z, phase, read) {flips}: mean magnitude correlation with fitted {cc:+.3f}", flush=True)
                if best is None or cc > best[0]:
                    best = (cc, flips, Sf)
            print(f"true maps: orientation {best[1]}, correlation {best[0]:.3f}, grid {m.shape}", flush=True)
            return torch.from_numpy(np.ascontiguousarray(best[2])).to(M.dtype).reshape(M.shape).to(M.device)
        E.epi_nlinv_estimate = true_maps

    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(shot_motion=False, virtual_coils=None), os.path.join(run, "raw.h5"), seq)
    heads = [dict(series=int(i.getHead().image_series_index), slice=int(i.getHead().slice), rep=0,
                  position=list(i.getHead().position), read=list(i.getHead().read_dir),
                  phase=list(i.getHead().phase_dir), slice_dir=list(i.getHead().slice_dir),
                  fov=list(i.getHead().field_of_view), matrix=list(i.getHead().matrix_size)) for i in images]
    r = np.load(epi_npz, allow_pickle=True)
    np.savez_compressed(prefix + ".npz", images=np.array([np.asarray(i.data) for i in images], dtype=object),
                        heads=json.dumps(heads), centre_z=r["centre_z"], dgn_z=r["dgn_z"], head_ap=r["head_ap"])
    print(f"{arm}: recon {seconds:.0f} s -> {prefix}.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
