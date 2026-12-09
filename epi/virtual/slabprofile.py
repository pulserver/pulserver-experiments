"""Slab profile of the 3D EPI excitation for a few spatial time-bandwidth products and slab coverages (diagnostic).

python slabprofile.py PROTOCOL OUT.png OUT.json "TBW:COVERAGE" ...      e.g. col32 prof.png prof.json 4:0.9 8:0.9 8:0.8

For each arm, the excitation the 3D EPI plays (``pypulseqpp.sequences.make_excitation``, the protocol's flip, kind
``spsp``, thickness ``COVERAGE * fov_z``, the spsp subpulses' ``spatial_time_bw_product`` set to TBW) is simulated on
water across z by ``blochsim.compose_spinor``: one rotation per RF sample about (B1, gamma G(t) z), the selection
gradient interpolated onto the RF raster and played on after the pulse (the merged rephaser); the transverse
magnetisation is ``2 conj(a) b``. Reports the 10-90 % transition width of each edge, the profile at the edges of the
encoded FOV (``fov_z (1 + z_oversampling)``), the fraction of the excited water signal that lies beyond them within
the phantom's tissue (``SLAB_PAD`` 4 mm past the slab), the profile at the prescribed slab's edge and its mean
over the prescribed slab, peak B1 (uT) and the RF energy (integral of B1^2, uT^2 ms).
"""
import functools
import json
import math
import os
import sys

import blochsim as bs
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import harness as H  # noqa: E402
import pypulseqpp.sequences.excitation._choose as C  # noqa: E402
from pypulseqpp import sequences  # noqa: E402

ZOS = float(os.environ.get("ZOS", 0.125))


def profile(rf, gz, z_m):
    dt = float(np.median(np.diff(rf.t)))
    t_rf = rf.delay + np.asarray(rf.t)
    end = gz.delay + float(np.asarray(gz.tt)[-1])
    t = np.concatenate([t_rf, np.arange(t_rf[-1] + dt, end, dt)])
    b1 = np.concatenate([np.asarray(rf.signal), np.zeros(len(t) - len(t_rf))])          # Hz
    g = np.interp(t, gz.delay + np.asarray(gz.tt), np.asarray(gz.waveform), left=0.0, right=0.0)   # Hz/m
    drive = torch.as_tensor(2 * math.pi * b1 * dt, dtype=torch.complex128)
    z = torch.as_tensor(z_m, dtype=torch.float64)
    turns = [2 * math.pi * float(gi) * dt * z for gi in g]
    a, b = bs.compose_spinor(drive, turns)
    mxy = (2 * torch.conj(a) * b).abs().numpy()
    return mxy, b1, dt


def width(z, m, side):
    """10-90 % transition width (mm) of the edge on ``side`` (+1 or -1) of a profile normalised to its centre."""
    sel = (np.sign(z) == side)
    zz, mm = np.abs(z[sel]), m[sel]
    order = np.argsort(zz); zz, mm = zz[order], mm[order]
    z90 = zz[np.argmax(mm < 0.9)]; z10 = zz[np.argmax(mm < 0.1)]
    return 1e3 * (z10 - z90), 1e3 * z90, 1e3 * z10


def main(protocol, out_png, out_json, *arms):
    p = allfx.PROTOCOLS[protocol]
    fov = p["fov"][0] * 1e-3
    enc = fov * (1 + ZOS) / 2                      # encoded half FOV: the partitions beyond fov_z
    tissue = fov / 2 + float(os.environ.get("SLAB_PAD", 4.0e-3))
    half = 1.4 * max(enc, tissue)
    z = np.linspace(-half, half, 2401)
    orig = C.SpspExcitation
    rows = []
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt  # noqa: E401,E702
    fig, ax = plt.subplots(figsize=(7, 4))
    for arm in arms:
        tbw, cov = (float(v) for v in arm.split(":"))
        C.SpspExcitation = functools.partial(orig, spatial_time_bw_product=tbw)
        try:
            x = sequences.make_excitation(H.SYSTEM, "spsp", p["flip"], cov * fov)
        except ValueError as error:
            rows.append(dict(arm=arm, error=str(error)))
            print(f"{arm}: refused: {error}", flush=True)
            continue
        finally:
            C.SpspExcitation = orig
        m, b1, dt = profile(x.rf, x.gz, z)
        m = m / m[len(z) // 2]
        wp, z90, z10 = width(z, m, +1)
        wm, _, _ = width(z, m, -1)
        inside = np.abs(z) <= enc
        beyond = (np.abs(z) > enc) & (np.abs(z) <= tissue)
        frac = float(m[beyond].sum() / m[inside].sum())
        edge = float(np.interp(enc, z, m))
        prescribed = np.abs(z) <= fov / 2
        at_prescribed = float(np.interp(fov / 2, z, m))
        mean_prescribed = float(m[prescribed].mean())
        peak_ut = float(np.abs(b1).max() / H.SYSTEM.gamma * 1e6)
        energy = float((np.abs(b1) / H.SYSTEM.gamma * 1e6) ** 2 @ np.full(len(b1), dt) * 1e3)
        gmax = float(np.abs(np.asarray(x.gz.waveform)).max() / H.SYSTEM.gamma * 1e3)
        row = dict(arm=arm, tbw=tbw, coverage=cov, thickness_mm=cov * fov * 1e3, pulse_ms=float(x.gz.shape_dur) * 1e3,
                   width_mm=[round(wm, 2), round(wp, 2)], z90_mm=round(z90, 2), z10_mm=round(z10, 2),
                   encoded_edge_mm=round(enc * 1e3, 2), profile_at_encoded_edge=round(edge, 3),
                   profile_at_prescribed_edge=round(at_prescribed, 3), mean_over_prescribed=round(mean_prescribed, 3),
                   beyond_fraction=round(frac, 4), peak_b1_ut=round(peak_ut, 2), energy_ut2_ms=round(energy, 3),
                   gz_max_mT_m=round(gmax, 2))
        rows.append(row)
        print(json.dumps(row), flush=True)
        ax.plot(z * 1e3, m, label=f"spsp TBW {tbw:g}, coverage {cov:g}")
    for e in (enc, -enc):
        ax.axvline(e * 1e3, color="k", ls="--", lw=0.8)
    for e in (tissue, -tissue):
        ax.axvline(e * 1e3, color="0.6", ls=":", lw=0.8)
    ax.set_xlabel("z (mm)"); ax.set_ylabel("|Mxy| / centre"); ax.set_xlim(-half * 1e3, half * 1e3)
    ax.set_title(f"{protocol} slab profile (water)\ndashed: encoded FOV edge (zos {ZOS:g}); dotted: tissue edge", fontsize=10)
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(out_png, dpi=130)
    json.dump(rows, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
