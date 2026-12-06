"""Pre-launch field-of-view guard. Two tests, both printed on every launch, either refusing (raising) the launch:
1. the phantom head (scalp and fat included) sits at least GUARD_MM (default 15 mm) inside the prescribed in-plane FOV on every side;
2. once each point is displaced along phase encoding by the played field (and, when fat is not suppressed, the fat shift),
   d = |df| * ESP * FOV_pe / R, the share of the head's signal (density-weighted) that lands past a PE edge of the FOV and wraps
   stays under GUARD_WRAP (default 0.5 %).
The displacement test is a signal fraction, not the largest displacement: the largest comes from a few points next to the sinuses
and ear canals, whose offset (above 1 kHz at 7 T) moves them by a third of the FOV at any realistic protocol.
EchoSpacing and FOV come from the .seq header, R from env GUARD_RY (default 1), the PE axis from env PEDIR. GUARD=0 skips the refusal."""
import os, numpy as np

def _head(seq):
    h = {}
    for line in open(seq):
        if line.startswith("[") and h: break
        w = line.split()
        if len(w) >= 2 and w[0][:1].isupper(): h[w[0]] = w[1:]
    return h

def _dump_tissue(tissue, path):
    """GUARD_TISSUE: what the slices receive, entry by entry: position, played B0 (Hz), density, |B1+| relative to nominal, receive RSS."""
    p = np.asarray(tissue.positions, np.float32); n = len(p)
    f = np.asarray(tissue.frequency, np.float32).reshape(n, -1)[:, 0]; rho = np.abs(np.asarray(tissue.density)).reshape(n, -1).sum(1)
    tx = np.abs(np.asarray(tissue.transmit)).reshape(n, -1)[:, 0] if tissue.transmit is not None else np.ones(n, np.float32)
    sens = tissue.receive(p) if callable(tissue.receive) else tissue.receive
    rx = np.sqrt((np.abs(np.asarray(sens)).reshape(n, -1) ** 2).sum(1)) if sens is not None else np.ones(n, np.float32)
    np.savez(path, p=p, f=f, rho=rho.astype(np.float32), tx=tx.astype(np.float32), rx=rx.astype(np.float32))
    print("FOVGUARD tissue dumped to", path, "receive RSS from", type(tissue.receive).__name__, flush=True)

def check(seq, tissue):
    if os.environ.get("GUARD_TISSUE"):
        _dump_tissue(tissue, os.environ["GUARD_TISSUE"])
        if os.environ.get("GUARD_TISSUEONLY"): raise SystemExit("FOVGUARD: tissue dumped, stopping (GUARD_TISSUEONLY)")
    h = _head(seq); fov = [float(v) for v in h.get("FOV", [])]
    if len(fov) < 2: print("FOVGUARD no FOV in the sequence header, skipped", flush=True); return
    esp = float(h["EchoSpacing"][0]) if "EchoSpacing" in h else 0.0
    ry = float(os.environ.get("GUARD_RY", 1)); need = float(os.environ.get("GUARD_MM", 15)) * 1e-3
    wrap_max = float(os.environ.get("GUARD_WRAP", 0.5)) / 100
    p = np.asarray(tissue.positions, float); rho = np.abs(np.asarray(tissue.density)); f = np.asarray(tissue.frequency, float)
    if rho.ndim > 1: rho = rho.reshape(len(p), -1).sum(1)
    if f.ndim > 1: f = f.reshape(len(p), -1)[:, 0]
    fat_suppressed = bool(os.environ.get("FS") or os.environ.get("FI") or os.environ.get("NOFAT"))
    keep = rho > 0
    if fat_suppressed: keep &= f > -600.0          # fat points (about -1 kHz at 7 T) do not show
    p, f, rho = p[keep], f[keep], rho[keep]
    if os.environ.get("GUARD_DUMP"): np.savez(os.environ["GUARD_DUMP"], p=p, f=f, rho=rho)
    pe = 0 if os.environ.get("PEDIR", "y") == "x" else 1   # physical axis of phase encoding (logical y); the readout runs along the other
    ro = 1 - pe
    d = np.abs(f) * esp * fov[1] / ry                # m along PE
    m = dict(ro_minus=fov[0] / 2 + p[:, ro].min(), ro_plus=fov[0] / 2 - p[:, ro].max(),
             pe_minus=fov[1] / 2 + p[:, pe].min(), pe_plus=fov[1] / 2 - p[:, pe].max())
    wrap = float((rho * ((np.abs(p[:, pe]) + d) > fov[1] / 2)).sum() / rho.sum())
    w = rho / rho.sum(); o = np.argsort(d); d99 = d[o][np.searchsorted(np.cumsum(w[o]), 0.99)]
    print("FOVGUARD PE along physical %s; FOV readout %.1f x PE %.1f mm; head readout %.1f..%.1f PE %.1f..%.1f mm; margins mm %s (need %.0f); "
          "PE displacement (ESP %.3g ms, R %g, fat %s) signal-weighted p99 %.1f mm, max %.1f mm; signal wrapping past the PE edge %.2f %% (limit %.2f %%)"
          % ("xy"[pe], fov[0] * 1e3, fov[1] * 1e3, p[:, ro].min() * 1e3, p[:, ro].max() * 1e3, p[:, pe].min() * 1e3, p[:, pe].max() * 1e3,
             {k: round(float(v) * 1e3, 1) for k, v in m.items()}, need * 1e3, esp * 1e3, ry, "suppressed" if fat_suppressed else "shown",
             d99 * 1e3, d.max() * 1e3, 100 * wrap, 100 * wrap_max), flush=True)
    bad = {k: round(float(v) * 1e3, 1) for k, v in m.items() if v < need}
    if os.environ.get("GUARD", "1") == "0": return
    if bad: raise RuntimeError(f"FOVGUARD: head within {need * 1e3:.0f} mm of the FOV edge {bad}; widen the FOV (GUARD=0 to override)")
    if wrap > wrap_max: raise RuntimeError(f"FOVGUARD: {100 * wrap:.2f} % of the signal wraps past the PE edge; widen the PE FOV or raise R (GUARD=0 to override)")
