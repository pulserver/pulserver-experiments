"""The HCP fat-saturation pulse's spectral band against where the phantom's fat actually precesses (diagnostic).

python fatband.py OUT_PREFIX [Z_OFFSET_MM ...]

The fat-saturation RF of the protocol's chain (allfx.py hcp, the pulse carrying a ppm offset) is played on spins over a
range of frequencies by blochsim (``blochsim.compose_spinor``: one Cayley-Klein rotation per RF sample, the offset as
a longitudinal turn), giving the longitudinal magnetisation left after the pulse, Mz = |a|^2 - |b|^2, against
frequency. Beside it, histograms of the frequency of the phantom's fat entries (``allfx.tissue``: chemical shift plus
the susceptibility field) on the planes Z_OFFSET_MM from the deep grey nuclei (default 0 and -33.6), in three regions
of the physical frame (x L-R, y A-P with +y posterior): orbits (|x| 15-50 mm, y < -55 mm), ear canals (|x| > 45 mm,
|y| < 30 mm) and the rest of the scalp. Writes OUT_PREFIX.png and OUT_PREFIX.json (fraction of each region's fat
density left above Mz 0.5, i.e. less than half saturated).
"""
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allfx  # noqa: E402
import harness as H  # noqa: E402


def fat_pulse(p):
    """(complex RF in Hz, raster s, offset Hz) of the chain's first RF that carries a ppm offset."""
    for seq in allfx.epi_chain(p):
        for i in range(1, len(seq.block_events) + 1):
            b = seq.get_block(i)
            rf = getattr(b, "rf", None)
            if rf is not None and abs(float(getattr(rf, "freq_ppm", 0.0) or 0.0)) > 1:
                t = np.asarray(rf.t, float)
                return np.asarray(rf.signal, complex), float(np.median(np.diff(t))), float(rf.freq_ppm) * 1e-6 * H.SYSTEM.gamma * H.FIELD
    raise SystemExit("no fat pulse in the chain")


def main(prefix, *offsets):
    import torch
    import blochsim as bs

    offsets = [float(o) for o in offsets] or [0.0, -33.6]
    p = dict(allfx.PROTOCOLS["hcp"])
    f = np.linspace(-2000, 600, 1301)

    def band(ppm=None):
        os.environ["CHESS"] = "1"                                                           # the 2D default is SPAIR
        if ppm is not None:
            os.environ["CHESS_PPM"] = str(ppm)
        signal, dt, centre = fat_pulse(p)
        os.environ.pop("CHESS_PPM", None); os.environ.pop("CHESS", None)
        drive = torch.from_numpy(2 * np.pi * signal * dt).to(torch.complex128)             # rad per sample
        turn = torch.from_numpy(2 * np.pi * (f - centre) * dt)                              # rad per sample, per spin
        a, b = bs.compose_spinor(drive, turn)
        return (a.abs() ** 2 - b.abs() ** 2).numpy(), centre, dt, len(signal)

    mz, centre, dt, n = band()
    wide = float(os.environ.get("ALT_PPM", 3.0))                                            # the wide CHESS passband
    mz_wide, _, _, n_wide = band(wide)
    signal = np.zeros(n)
    t = allfx.tissue(p, gre=False)
    pos = np.asarray(t.positions) * 1e3
    freq = np.asarray(t.frequency, float)
    rho = np.abs(np.asarray(t.density, float))
    fat = freq < -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
    water = ~fat & (rho > 0)
    out = dict(pulse_centre_hz=centre, pulse_samples=n, pulse_samples_wide=n_wide, raster_s=dt, planes={},
               water_mz_min_default=float(np.interp(freq[water], f, mz).min()),
               water_fraction_below_mz_0p9_wide=float(rho[water][np.interp(freq[water], f, mz_wide) < 0.9].sum() / rho[water].sum()),
               water_fraction_below_mz_0p9_default=float(rho[water][np.interp(freq[water], f, mz) < 0.9].sum() / rho[water].sum()))
    fig, ax = plt.subplots(len(offsets), 1, figsize=(8.5, 3.0 * len(offsets)), squeeze=False)
    for row, off in enumerate(offsets):
        plane = allfx.DGN_Z - p["centre_z"] + off
        on = fat & (np.abs(pos[:, 2] - plane) <= 0.5e3 * p["slice_thickness"] + 1.0)
        x, y = pos[:, 0], pos[:, 1]
        regions = {"orbits": on & (np.abs(x) > 15) & (np.abs(x) < 50) & (y < -55),
                   "ear canals": on & (np.abs(x) > 45) & (np.abs(y) < 30)}
        regions["rest of the scalp"] = on & ~regions["orbits"] & ~regions["ear canals"]
        a_ = ax[row, 0]
        a_.plot(f, mz, "k", lw=1.2, label="Mz after CHESS, 2 ppm (default)")
        a_.plot(f, mz_wide, "k--", lw=1.0, label=f"Mz after CHESS, {wide:g} ppm")
        a_.axhline(0.5, color="0.6", lw=0.6, ls=":")
        a2 = a_.twinx()
        stats = {}
        for name, m in regions.items():
            if not m.any():
                continue
            h, e = np.histogram(freq[m], bins=f[::10], weights=rho[m])
            a2.step(e[:-1], h / max(h.max(), 1e-30), where="post", label=name)
            left = np.interp(freq[m], f, mz)
            left_wide = np.interp(freq[m], f, mz_wide)
            stats[name] = dict(fraction_less_than_half_saturated_wide=float(rho[m][left_wide > 0.5].sum() / rho[m].sum()),
                               entries=int(m.sum()), median_hz=float(np.median(freq[m])),
                               p5_hz=float(np.percentile(freq[m], 5)), p95_hz=float(np.percentile(freq[m], 95)),
                               fraction_less_than_half_saturated=float(rho[m][left > 0.5].sum() / rho[m].sum()))
        out["planes"][f"{off:+.1f} mm"] = stats
        a_.set_xlabel("frequency from water (Hz)"); a_.set_ylabel("Mz / M0")
        a2.set_ylabel("fat density (normalised)")
        a_.set_title(f"slice {off:+.1f} mm from the deep grey nuclei", fontsize=9)
        lines = a_.get_legend_handles_labels(); lines2 = a2.get_legend_handles_labels()
        a_.legend(lines[0] + lines2[0], lines[1] + lines2[1], fontsize=7, loc="lower left")
    fig.suptitle("HCP MB4 fat-saturation bands (CHESS 2 ppm and wide) against the phantom's fat frequencies (chemical shift plus field)", fontsize=10)
    fig.tight_layout(); fig.savefig(prefix + ".png", dpi=120)
    json.dump(out, open(prefix + ".json", "w"), indent=1)
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
