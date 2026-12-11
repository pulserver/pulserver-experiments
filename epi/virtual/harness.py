"""EPI sim harness: design -> virtual scanner -> raw MRD; recon with any plugin."""
import dataclasses, tempfile, time, logging, os
FIELD = float(os.environ.get("FIELD", 3.0))
from pathlib import Path
import ismrmrd, numpy as np
import pypulseqpp as pp
from pypulseqpp import sequences
from pulserver import virtual
if os.environ.get("MAXT"):
    import pulserver.virtual._fourier as _fo; _fo.MAX_TERMS = int(os.environ["MAXT"])
if os.environ.get("TERMSLOG"):  # q48 (review C): how many terms each station's basis keeps against MAX_TERMS, printed at exit
    import atexit, collections, pulserver.virtual._fourier as _fo2
    _TERMS = collections.Counter(); _sp = _fo2.FourierPlayer._spanning
    def _spanning(self, *a, **k):
        r = _sp(self, *a, **k); _TERMS[int(r.shape[0])] += 1; return r
    _fo2.FourierPlayer._spanning = _spanning
    atexit.register(lambda: print("TERMSLOG MAX_TERMS", _fo2.MAX_TERMS, "terms kept: count", dict(sorted(_TERMS.items())), flush=True))
from pulserver.host._blocks import format_import
from pulserver.host._server import answer
from pulserver.host._store import new_scan

GMAX = float(os.environ.get("GMAX", 40.0))     # GMAX (mT/m), SMAX (T/m/s): the design's gradient limits
SMAX = float(os.environ.get("SMAX", 150.0))
LIMITS = f"""[Limits]
max_grad: {GMAX}
grad_unit: mT/m
max_slew: {SMAX}
slew_unit: T/m/s
B0: {FIELD}
[Limits End]
"""
SYSTEM = pp.Opts(max_grad=GMAX, grad_unit="mT/m", max_slew=SMAX, slew_unit="T/m/s", B0=FIELD)
ROOT = Path(__file__).parent / "runs"; ROOT.mkdir(exist_ok=True)

def design(chain, work):
    raw = work / "epi.seq"
    sequences.write(raw, chain)
    store, scan = work / "store", new_scan()
    status, reply = answer({"call": "import", "limits": LIMITS, "store": str(store), "scan": scan,
                            "push": None, "input": format_import(raw.absolute())})
    assert status == 0, reply
    did = reply.split()[1]
    return store / scan / did / "sequence.seq", scan, did

def phantom(zs, coils, three_d=False, thick=None):
    ells = []
    for z in zs:
        ells += [virtual.Ellipse((0.0, 0.0, z), (0.07, 0.05), 0.3, t1=1.0, t2=0.08, t2_prime=0.05),
                 virtual.Ellipse((0.03, 0.02, z), (0.02, 0.015), 0.0, 0.5, t1=1.5, t2=0.2, t2_prime=0.1)]
    import os
    return virtual.Phantom(ells, coils=coils, period=float(os.environ.get("PERIOD", 0.5)), depth=float(os.environ.get("DEPTH", 0.5)))

def focal_field(positions, scale=1.0):
    """7T-like off-resonance (Hz): a smooth background and susceptibility lobes at the sinus and ear canals."""
    p = np.asarray(positions, dtype=np.float64)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    lobe = lambda c, a, s: a * np.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) / (2 * s ** 2))
    f = 30.0 * (x / 0.07) ** 2 - 20.0 * (y / 0.05) ** 2 + 15.0 * (z / 0.04)
    f = f + lobe((0.0, 0.055, 0.0), 200.0, 0.025) + lobe((0.07, -0.01, -0.01), -120.0, 0.02) + lobe((-0.07, -0.01, -0.01), -120.0, 0.02)
    return (scale * f).astype(np.float32)

def axis_girf(spec):
    """GIRF from "dx,dy,dz:tau" (us): a delay per physical axis, then a first-order low pass of time constant tau, unit gain (K20 harness)."""
    delays, tau = spec.split(":"); delays = [1e-6 * float(d) for d in delays.split(",")]; tau = 1e-6 * float(tau); dt = 1e-6
    t = np.arange(0.0, max(delays) + 8 * tau + dt, dt)
    taps = np.stack([np.where(t >= d, np.exp(-(t - d) / tau), 0.0) for d in delays], 1)
    taps /= taps.sum(0, keepdims=True)
    return virtual.Girf(taps / dt, dt)

def subject_motion(spec, seq=None):
    """Rigid motion from "drift:nod:period": a drift along z (mm/min) and a nod about x (deg peak) at the period (s), by pulserver's
    virtual-scan motion (K20). With ``seq``, the subject rests until the first imaging excitation (first readout of the chain's last
    file minus TE) and moves from there, pose continuous (K20 MOTIONSTART=imaging)."""
    import argparse
    from pulserver.virtual._motion import subject_motion as motion, RigidMotion
    drift, nod, period = (float(v) for v in spec.split(":"))
    m0 = motion(argparse.Namespace(nod=(nod, period) if nod else None, drift=(0.0, 0.0, drift) if drift else None, jumps=None))
    if seq is None:
        return m0
    from pulserver.virtual._timeline import Timeline
    tl = Timeline(str(seq)); sub = tl.played["subsequence"][tl.readouts.block]
    t0 = float(tl.readouts.echo_us[sub == sub.max()].min()) * 1e-6 - float(os.environ.get("TE", 0.025))
    print(f"MOTIONSTART imaging at t0 = {t0:.3f} s (chain file {sub.max()})", flush=True)
    return RigidMotion(lambda t: np.eye(3) if t < t0 else m0.transform(t - t0)[0], lambda t: np.zeros(3) if t < t0 else m0.transform(t - t0)[1])

def simulate(chain, zs, coils=int(__import__("os").environ.get("COILS", 8)), b0=0.0, delay_us=0.0, noise=0.0, seed=0):
    work = Path(tempfile.mkdtemp(dir=ROOT))
    seq, scan, did = design(chain, work)
    import os
    if os.environ.get("BRAINWEB"):
        # BrainWeb and its 7 T relaxation are pulserver's (pulserver.virtual.BrainWeb)
        # BrainWeb at FIELD; its own susceptibility field is the B0 map (BWFIELD=1), the head coil receives
        head = virtual.Coil("head", transmit_model=(Path(os.environ["TXMAP"]) if os.environ.get("TXMAP") else None), receive_model=(Path(os.environ["COILMAP"]) if os.environ.get("COILMAP") else ("HEAD_3D_64CH", int(os.environ.get("HEADCOIL", 32)))))
        lo, hi = min(zs) - 0.5e-3, max(zs) + 0.5e-3
        BW = virtual.BrainWeb
        if os.environ.get("SHIM2"):
            from shim import shimmed, with_cavities; BW = shimmed(with_cavities(virtual.BrainWeb) if os.environ.get("CAVITIES") else virtual.BrainWeb)
        bw = BW(susceptibility=bool(os.environ.get("BWFIELD")), **({"diffusion": virtual.BrainWeb.DIFFUSION} if os.environ.get("DIFF") else {}), **({"fat_peaks": virtual.BrainWeb.FAT_PEAKS} if os.environ.get("FATPEAKS") else {}))
        sh = float(os.environ.get("ZSHIFT", 0)) * 1e-3
        tissue = bw.tissue(float(os.environ.get("BWSP", 1e-3)), field_t=FIELD, coil=head, region=lambda p, f: (p[:, 2] + sh >= lo) & (p[:, 2] + sh <= hi))
        if sh:
            tissue = dataclasses.replace(tissue, positions=tissue.positions + np.array([0.0, 0.0, sh]))
        if os.environ.get("YSHIFT"):
            tissue = dataclasses.replace(tissue, positions=tissue.positions + np.array([0.0, float(os.environ["YSHIFT"]), 0.0]))
        import fovguard; fovguard.check(seq, tissue)
        if os.environ.get("BRAINONLY"):
            from subz import brain_only_field; tissue = brain_only_field(tissue, bw, FIELD)
        if os.environ.get("SPLIT3"):
            from split3 import split3; tissue = split3(tissue, int(os.environ["SPLIT3"])); print("SPLIT3 atoms", len(tissue.positions), flush=True)
        if os.environ.get("IVD"):
            from ivd import ivd; tissue = ivd(tissue, bw, FIELD)
        if os.environ.get("SUBZ"):
            from subz import split_z; tissue = split_z(tissue, bw, FIELD, int(os.environ["SUBZ"]))
        if (os.environ.get("LAMEMBED") or os.environ.get("RIBBON")) and tissue.spacing > 0.75e-3:  # q48: BWSP=0.0005 samples 0.5 mm with an interpolated field (pulserver BrainWeb), no split
            sub = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) * tissue.spacing / 4
            n0 = len(tissue.positions)
            split = {name: np.repeat(np.asarray(getattr(tissue, name)), 8, axis=0) for name in ("density", "t1", "t2", "t2_prime", "frequency")}
            split["density"] = split["density"] / 8
            split["positions"] = (np.asarray(tissue.positions)[:, None, :] + sub[None]).reshape(-1, 3)
            transmit = None
            if os.environ.get("RIBBON"):  # the split keeps the head coil's transmit field (LAMEMBED drops it)
                from pulserver.virtual._tissue import transmitted; transmit = transmitted(head, split["positions"])
            tissue = dataclasses.replace(tissue, spacing=tissue.spacing / 2, transmit=transmit, diffusion=None, **split)
        elif os.environ.get("LAMEMBED") or os.environ.get("RIBBON"):
            tissue = dataclasses.replace(tissue, diffusion=None)  # as the 1 mm split left it
        if os.environ.get("RIBBON"):
            # RIBBON=x_outer,y0,y1,z0,z1 (mm, physical): ribbon.py's layered cortex as a tissue override on the 0.5 mm split
            import ribbon; xo, y0, y1, z0, z1 = (1e-3 * float(v) for v in os.environ["RIBBON"].split(","))
            tissue, info = ribbon.override(tissue, xo, (y0, y1), (z0, z1)); print("RIBBON", info, flush=True)
        elif os.environ.get("LAMEMBED"):
            import lam
            half = float(os.environ.get("LAMHALF", 0.01)); centre = np.array([float(os.environ.get("LAMCX", 0)), float(os.environ.get("LAMCY", -0.06)), 0.0])
            patch = lam.tissue(tissue, half, min(zs) - 0.5e-3, max(zs) + 0.5e-3, tissue.spacing, active=bool(os.environ.get("LAMON")))
            inside = np.all(np.abs(tissue.positions[:, :2] - centre[:2]) < half, axis=1)
            keep = ~inside
            fields = {}
            for name in ("positions", "density", "t1", "t2", "t2_prime", "frequency"):
                a, b = getattr(tissue, name), getattr(patch, name)
                if name == "positions": b = b + centre
                if name == "density":
                    near = np.asarray(tissue.density)[inside]; near = near[near > 0]
                    b = b * (np.median(near) / np.median(np.asarray(patch.density)) if near.size else 1e-9)
                fields[name] = np.concatenate([np.asarray(a)[keep], np.asarray(b)])
            tissue = dataclasses.replace(tissue, **fields)
            print("LAMEMBED atoms", len(tissue.positions), "patch", len(patch.positions), flush=True)
    elif os.environ.get("LAMINAR"):
        import lam
        head = virtual.Coil("head", receive_model=(Path(os.environ["COILMAP"]) if os.environ.get("COILMAP") else ("HEAD_3D_64CH", int(os.environ.get("HEADCOIL", 32)))))
        template = phantom([0.0], 1).tissue(1e-3, field_t=FIELD, coil=head)
        tissue = lam.tissue(template, float(os.environ.get("LAMHALF", 0.03)), min(zs), max(zs), float(os.environ.get("LAMSP", 4e-4)), active=bool(os.environ.get("LAMON")))
        print("LAMINAR atoms", len(tissue.positions), flush=True)
    elif os.environ.get("HEADCOIL"):
        head = virtual.Coil("head", receive_model=("HEAD_3D_64CH", int(os.environ["HEADCOIL"])))
        tissue = phantom(zs, 1).tissue(1e-3, field_t=FIELD, coil=head)
    else:
        tissue = phantom(zs, coils).tissue(1e-3, field_t=FIELD)
    if os.environ.get("NORELAX"):  # q40: no T2/T2' decay during the trains (T1 kept), to isolate distortion from relaxation
        tissue = dataclasses.replace(tissue, t2=np.full_like(np.asarray(tissue.t2), 1e3), t2_prime=np.full_like(np.asarray(tissue.t2_prime), 1e3))
    if os.environ.get("NOT2P"):  # q44: T2' off (T2 kept)
        tissue = dataclasses.replace(tissue, t2_prime=np.full_like(np.asarray(tissue.t2_prime), 1e3))
    if os.environ.get("NOT2"):  # q44: T2 off (T2' kept)
        tissue = dataclasses.replace(tissue, t2=np.full_like(np.asarray(tissue.t2), 1e3))
    if os.environ.get("UNIFORMHZ"):  # q43: a uniform off-resonance (Hz) in place of the tissue field, to measure a pair's mm/Hz
        tissue = dataclasses.replace(tissue, frequency=np.full_like(np.asarray(tissue.frequency), float(os.environ["UNIFORMHZ"])))
    if os.environ.get("FLATZ"):  # q41: the field made constant along z, each (x, y) column at its mean over the slab, to remove through-plane dephasing
        p_ = np.asarray(tissue.positions); f_ = np.asarray(tissue.frequency, np.float64)
        _, col = np.unique(np.round(p_[:, :2] / (0.25 * tissue.spacing)).astype(np.int64), axis=0, return_inverse=True); col = col.ravel()
        tissue = dataclasses.replace(tissue, frequency=(np.bincount(col, f_) / np.bincount(col))[col].astype(np.float32))
    if b0:
        tissue = dataclasses.replace(tissue, frequency=tissue.frequency + b0 * 100.0 * tissue.positions[:, 1])
    if os.environ.get("B0MAP"):
        tissue = dataclasses.replace(tissue, frequency=tissue.frequency + focal_field(tissue.positions, float(os.environ["B0MAP"])))
    if os.environ.get("OFFRES"):
        tissue = dataclasses.replace(tissue, frequency=tissue.frequency + float(os.environ["OFFRES"]))
    if os.environ.get("LIN"):
        ax_, g_ = os.environ["LIN"].split(":"); tissue = dataclasses.replace(tissue, frequency=tissue.frequency + float(g_) * tissue.positions[:, int(ax_)])
    global LAST; LAST = dict(p=np.asarray(tissue.positions), f=np.asarray(tissue.frequency))
    # the field this run plays, entry by entry (physical m, Hz, density): the truth any field estimate of the run is scored against
    np.savez(work / "played_field.npz", positions=np.asarray(tissue.positions, np.float32), frequency=np.asarray(tissue.frequency, np.float32),
             density=np.abs(np.asarray(tissue.density)).reshape(len(tissue.positions), -1)[:, 0].astype(np.float32),
             env=np.array(" ".join(f"{k}={os.environ[k]}" for k in ("NOFAT", "FATPEAKS", "TXMAP", "GIRF", "MOTION", "MOTIONSTART", "PHYSIO", "CAVITIES", "SHIM2", "BWFIELD", "FLATZ", "NORELAX", "UNIFORMHZ", "ZSHIFT", "YSHIFT") if k in os.environ)))
    girf = virtual.Girf.delay_lowpass(1e-6 * delay_us, 0.0) if delay_us else None
    t = time.perf_counter()
    # ROT=1: prescription turned 90 deg about z (logical read -> physical y/A-P, phase -> physical -x/R-L), as a swapped phase/frequency
    ROT = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]) if __import__("os").environ.get("ROT") else None
    MOT = __import__("mot").build(seq, ROT) if os.environ.get("MOTION") and ":" not in os.environ["MOTION"] else None  # q30: per-shot rigid motion (mot.py)
    if os.environ.get("GIRF"):
        girf = axis_girf(os.environ["GIRF"])
    if os.environ.get("MOTION") and ":" in os.environ["MOTION"]:
        MOT = subject_motion(os.environ["MOTION"], seq if os.environ.get("MOTIONSTART") == "imaging" else None)
    PHYS = None
    if os.environ.get("PHYSIO"):  # PHYSIO=a1,a2:T1,T2 (Hz peak : s), e.g. respiration 0.3:4 and cardiac 0.1:1 -> 0.3,0.1:4,1
        amps, pers = (tuple(float(v) for v in part.split(",")) for part in os.environ["PHYSIO"].split(":"))
        PHYS = virtual.PhysiologicalField(amps, pers, seed=int(os.environ.get("PHYSIOSEED", 0)))
    readouts = virtual.simulate(seq, tissue, device=__import__("os").environ.get("DEVICE", "cpu"), girf=girf, rotation=ROT, motion=MOT, physiology=PHYS,
                                 noise=virtual.ReceiveNoise(np.load(os.environ["NOISECOV"]), float(os.environ["SIMNOISE"]), seed=int(os.environ.get("SEED", 0))) if os.environ.get("SIMNOISE") else None)  # SIMNOISE: coloured noise in the simulator (the pair arm, recon outside EpiRecon)
    if noise:
        rng = np.random.default_rng(seed)
        scale = float(__import__('os').environ['NOISEABS']) if __import__('os').environ.get('NOISEABS') else noise * max(np.abs(r).max() for r in readouts)
        print('NOISE_SCALE', scale, 'KMAX', max(np.abs(r).max() for r in readouts), flush=True)
        readouts = [r + scale * (rng.standard_normal(r.shape) + 1j * rng.standard_normal(r.shape)).astype(np.complex64) for r in readouts]
    sim_t = time.perf_counter() - t
    global LASTSIM; LASTSIM = dict(work=work, scan=scan, did=did, readouts=readouts)
    raw = work / "raw.h5"
    virtual.record(raw, scan, did, readouts, frequency_hz=SYSTEM.gamma * FIELD, rotation=ROT)
    return raw, seq, sim_t

def renoise(seed, relative):
    """Write the last simulated scan again with fresh complex noise; return the raw file."""
    import os
    r0 = LASTSIM["readouts"]; kmax = max(np.abs(r).max() for r in r0)
    scale = float(os.environ["NOISEABS"]) if os.environ.get("NOISEABS") else relative * kmax
    rng = np.random.default_rng(seed)
    noisy = [r + scale * (rng.standard_normal(r.shape) + 1j * rng.standard_normal(r.shape)).astype(np.complex64) for r in r0]
    import tempfile as _tf
    raw = Path(_tf.mkdtemp(dir=LASTSIM["work"])) / "raw.h5"
    virtual.record(raw, LASTSIM["scan"], LASTSIM["did"], noisy, frequency_hz=SYSTEM.gamma * FIELD)
    print("RENOISE", seed, scale, kmax, flush=True)
    return raw

if __import__("os").environ.get("TOL"):
    from pulserver.virtual import _fourier as _F
    _init = _F.FourierPlayer.__init__
    def _tight(self, *a, **k):
        k["tolerance"] = float(__import__("os").environ["TOL"]); return _init(self, *a, **k)
    _F.FourierPlayer.__init__ = _tight

RECON_STATS = {}
def recon(plugin, raw, seq):
    import threading, psutil, torch, gc
    gc.collect()
    proc = psutil.Process(); base = proc.memory_info().rss; peak = [base]; done = threading.Event()
    def watch():
        while not done.is_set():
            peak[0] = max(peak[0], proc.memory_info().rss); done.wait(0.02)
    th = threading.Thread(target=watch, daemon=True); th.start()
    if torch.cuda.is_available(): torch.cuda.reset_peak_memory_stats()
    t = time.perf_counter()
    emitted = plugin.run(str(raw), design=str(seq), device=__import__("os").environ.get("DEVICE"))
    rt = time.perf_counter() - t
    done.set(); th.join()
    RECON_STATS.update(seconds=rt, peak_ram_mb=(peak[0] - base) / 2**20,
                       peak_vram_mb=(torch.cuda.max_memory_allocated() / 2**20) if torch.cuda.is_available() else None)
    print("RECON_STATS", RECON_STATS)
    imgs = [i for i in emitted if isinstance(i, ismrmrd.Image)]
    return imgs, rt

def ghost(im):
    im = np.abs(im).astype(float); n = im.shape[-2]
    obj = im > 0.15 * im.max()
    g = np.roll(obj, n // 2, axis=-2) & ~obj
    return im[g].mean() / im[obj].mean()
if __import__("os").environ.get("SHIFTC"):
    from pulserver.virtual import _fourier as _F2
    _F2.SHIFT_CYCLES = float(__import__("os").environ["SHIFTC"])
