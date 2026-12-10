"""lam2d echo spacing against the readout bandwidth: what sets the 1.2 ms (design only)."""
import os
os.environ["NFRAMES"] = "2"; os.environ["PELR"] = "1"
import allfx  # noqa: E402

for bw in (0.5e6, 0.7e6, 1.0e6, 1.4e6, 2.0e6, 3.0e6):
    p = dict(allfx.PROTOCOLS["lam2d"]); p["readout_bandwidth_hz"] = bw; p.pop("pe", None)
    try:
        seq = allfx.epi_chain(p)[-1]
        d = dict(seq.definitions)
        print(f"bandwidth {bw / 1e6:.1f} MHz: echo spacing {1e3 * d['TrainEchoSpacing'][0]:.3f} ms, TE {1e3 * allfx.epi_te(allfx.epi_chain(p)):.2f} ms", flush=True)
    except Exception as e:
        print(f"bandwidth {bw / 1e6:.1f} MHz: refused: {str(e)[:150]}", flush=True)
import harness as H  # noqa: E402
s = H.SYSTEM
print("system max_grad", s.max_grad / s.gamma * 1e3, "mT/m, max_slew", s.max_slew / s.gamma, "T/m/s", flush=True)
