"""Split BrainWeb's 1 mm cubes into thinner planes along z, each precessing at the field the field's z gradient gives it there."""
import dataclasses, numpy as np

def split_z(tissue, bw, field_t, planes):
    from pulserver.virtual._brainweb import _FIRST_VOXEL_MM as O
    hz = 1e-6 * 42.577478518e6 * field_t
    gz = np.gradient(bw.field_ppm, axis=0) * hz  # Hz per mm along z
    p = tissue.positions
    iz = np.clip(np.round(1e3 * p[:, 2] - O["z"]).astype(int), 0, gz.shape[0] - 1)
    iy = np.clip(np.round(-1e3 * p[:, 1] - O["y"]).astype(int), 0, gz.shape[1] - 1)
    ix = np.clip(np.round(-1e3 * p[:, 0] - O["x"]).astype(int), 0, gz.shape[2] - 1)
    g = gz[iz, iy, ix] if bw.susceptibility else np.zeros(len(p))
    step = tissue.spacing / planes
    offsets = (np.arange(planes) - (planes - 1) / 2) * step
    rep = lambda a: None if a is None else np.concatenate([a] * planes)
    pos = np.concatenate([p + np.array([0, 0, o]) for o in offsets])
    freq = np.concatenate([tissue.frequency + g * 1e3 * o for o in offsets])
    return dataclasses.replace(tissue, positions=pos, frequency=freq, density=rep(tissue.density) / planes,
        t1=rep(tissue.t1), t2=rep(tissue.t2), t2_prime=rep(tissue.t2_prime), transmit=rep(tissue.transmit),
        diffusion=rep(tissue.diffusion), spacing=step)

def brain_only_field(tissue, bw, field_t):
    """Keep the field only where the voxel is mostly brain (CSF, grey and white matter)."""
    from pulserver.virtual._brainweb import _FIRST_VOXEL_MM as O
    hz = 1e-6 * 42.577478518e6 * field_t
    p = tissue.positions
    iz = np.clip(np.round(1e3 * p[:, 2] - O["z"]).astype(int), 0, bw.fractions.shape[0] - 1)
    iy = np.clip(np.round(-1e3 * p[:, 1] - O["y"]).astype(int), 0, bw.fractions.shape[1] - 1)
    ix = np.clip(np.round(-1e3 * p[:, 0] - O["x"]).astype(int), 0, bw.fractions.shape[2] - 1)
    brain = bw.fractions[..., 1:4].sum(-1)[iz, iy, ix] > 0.5
    field = bw.field_ppm[iz, iy, ix] * hz
    return dataclasses.replace(tissue, frequency=tissue.frequency - np.where(brain, 0.0, field))
