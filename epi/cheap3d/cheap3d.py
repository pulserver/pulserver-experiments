"""Ideal check of a 3D EPI protocol: its no-effects image through its own encoding operator, reconstructed by the production solve.

The object is BrainWeb's steady-state RF-spoiled gradient echo at the EPI's TE, shot TR and flip (blochsim ``spgr_sim``, T2*
at TE, water only: the spsp pulse excites no fat), resampled to the protocol's grid in k-space (``bartorch.resize``), with
the slab cut sharp in z. It is received by the 32-loop helmet (``helmet.py``), Fourier encoded (``bartorch.fft``),
compressed first (``bartorch.tools.cc`` / ``ccapply``, geometric, to the virtual coils ``EpiRecon`` takes at the protocol's
acceleration), sampled on the sequence's own CAIPI lattice with its partial Fourier, and solved by
``pulserver EpiRecon._solved`` with maps from ``epi_nlinv_estimate`` and the full-k reference the scan plays.

No B0, no T2* along the train, no ramp, no odd/even phase, no motion, no fat; thermal noise only with NOISE > 0. What is
left against the same chain fully sampled (``coil_combined``) is unfolding, partial Fourier, compression and maps.
Each reduction is safe for that question because every removed effect enters through the data, not through the
solve this run exercises; the grid, coils, acceleration and solver are those of the full protocol.

python cheap3d.py PROTOCOL OUT_PREFIX     PROTOCOL in caipi2mm, lam3d, col32
env: FRAMES, ACT, ACTX, ACTY (activation series, see series()), RECON_PATH (grappa: lattice GRAPPA + coil_combined, the single-shot slab path; else the SENSE solve), DEVICE (cuda: solve on the GPU, reports peak VRAM), TRUEMAPS (solve with the compressed sensitivities that made the data instead of fitted maps), MAPCROP / MAPMARGIN (bartorch nlinv_maps crop and margin of the fitted maps), SLABCOV (share of FOVz excited, sharp edges; 0.9 as epi3D_sequence; 1 puts signal in the edge partitions), RY, RZ, PF, SHOTS override the protocol; WAV fixes the wavelet lambda (0: no wavelet solve); ITER the solve's iterations; START the conjugate-gradient start image's;
     NOISE (complex std relative to the 99th percentile coil-combined magnitude per k-space sample, 0),
     HELMET (helmet32.npz), THREADS, CGL2 (l2 floor of the CG start and PF fill), FIXSCALE=1 (every series frame solved with the first frame's data scalings, bartorch optim.data_scaling).
"""
import inspect, json, os, sys, time, types
import numpy as np, torch
from scipy import ndimage
import bartorch as bt, blochsim as bs
from pulserver import virtual
from pulserver.recon.handlers import pics

try:                                                       # the 3D handler of the split recon, else the released one
    from pulserver.recon.handlers import epi3d as epi
    EpiRecon = epi.Epi3dRecon
except ImportError:
    from pulserver.recon.handlers import epi
    EpiRecon = epi.EpiRecon
    if not hasattr(epi, "coil_combined"):                 # pulserver 0.4.72 names it sense_combined
        epi.coil_combined = epi.sense_combined
from pypulseqpp.sequences.sequence.epi3D_sequence import caipi_shift

# fov_mm: (z, pe = physical x L-R, ro = physical y A-P); centre_mm: physical (x, y, z) of the FOV centre
PROTOCOLS = {
    "caipi2mm": dict(fov=(180, 256, 256), matrix=(90, 128, 128), ry=2, rz=3, pf=1.0, shots=1, te=0.027, tr=0.037, flip=11.0, centre=(0, 0, 18), zgrid=180),
    "lam3d": dict(fov=(32, 216, 248), matrix=(40, 270, 310), ry=3, rz=2, pf=0.75, shots=1, te=0.028, tr=0.060, flip=15.0, centre=(0, 0, 5), zgrid=200),
    "col32": dict(fov=(25.6, 216, 248), matrix=(32, 432, 496), ry=4, rz=2, pf=0.75, shots=3, te=0.028, tr=0.060, flip=15.0, centre=(0, 0, 5), zgrid=200),
    "col32lo": dict(fov=(25.6, 228, 260), matrix=(32, 114, 130), ry=4, rz=2, pf=0.75, shots=3, te=0.028, tr=0.060, flip=15.0, centre=(0, 0, 5), zgrid=200),
    # col32 sampling (R 4 x 2, 3 shots, PF 6/8, 32 partitions) at 2 mm in-plane: the pose-fit questions in minutes
}


#: Least distance (mm) from any signal of the object to the in-plane FOV edge; a run with less is refused.
FOV_MARGIN = 15.0


def head_centre(img, first, cz, thickness):
    """Physical (x L-R, y A-P) mm of the middle of the head's in-plane extent over the slab ``cz`` +- ``thickness``/2."""
    z = first[0] + np.arange(img.shape[0])
    signal = img[(z >= cz - thickness / 2) & (z <= cz + thickness / 2)] > 0.02 * img.max()
    y = np.where(signal.any(axis=(0, 2)))[0] + first[1]
    x = np.where(signal.any(axis=(0, 1)))[0] + first[2]
    return float(round((x.min() + x.max()) / 2)), float(round((y.min() + y.max()) / 2))


def fov_guard(obj, pos):
    """Refuse a run whose object comes within ``FOV_MARGIN`` of an in-plane FOV edge (pe = x L-R, ro = y A-P)."""
    a = obj.abs().numpy()
    signal = a > 0.02 * a.max()
    for axis, name, coords in ((1, "L-R (pe)", pos["x"]), (2, "A-P (ro)", pos["y"])):
        held = np.where(signal.any(axis=tuple(i for i in (0, 1, 2) if i != axis)))[0]
        pitch = abs(coords[1] - coords[0])
        low, high = (held.min() + 0.5) * pitch, (len(coords) - held.max() - 0.5) * pitch
        print(f"FOV margin {name}: {low:.1f} / {high:.1f} mm", flush=True)
        if min(low, high) < FOV_MARGIN:
            raise SystemExit(f"FOV guard: the object comes within {min(low, high):.1f} mm of the {name} FOV edge "
                             f"(margin {FOV_MARGIN} mm); widen or recentre the FOV")


def ideal_object(p):
    """Complex image (z, pe, ro) on the protocol grid; the slab is the cut of a whole-head volume resampled in k-space."""
    bw = virtual.BrainWeb()
    frac = bw.fractions                                   # (z, y, x, tissue), 1 mm, model index order
    relax = bw.relaxation(7.0)
    from pulserver.virtual._brainweb import TISSUES
    names = list(TISSUES)
    t1 = torch.tensor([relax.get(n, (1.0, 0.05, 0.05))[0] for n in names])
    t2 = torch.tensor([relax.get(n, (1.0, 0.05, 0.05))[1] for n in names])
    t2p = torch.tensor([relax.get(n, (1.0, 0.05, 0.05))[2] for n in names])
    t2s = 1.0 / (1.0 / t2.clamp_min(1e-4) + 1.0 / t2p.clamp_min(1e-4))
    pd = torch.tensor([TISSUES[n][3] for n in names])
    sig = bs.spgr_sim(np.deg2rad(p["flip"]), p["te"], p["tr"], t1.clamp_min(1e-3), t2s).abs().reshape(-1) * pd
    for n in ("background", "skull", "fat"):
        sig[names.index(n)] = 0.0
    img = np.tensordot(frac, sig.numpy().astype(np.float32), axes=([3], [0]))   # (z, y, x) model order
    # model index -> physical: z up, y posterior = -(index), x left = -(index) (pulserver _brainweb positions mapping)
    img = img[:, ::-1, ::-1]                               # physical ascending: z -72.., y -90..126, x -90..90 mm
    first = np.array([-72.0, -(217 - 1 - 126.0), -(181 - 1 - 90.0)])   # mm of index 0 along (z, y, x) after the flips
    # 1 mm physical grid of the FOV (z over zgrid mm, pe = x, ro = y), centred at the prescription centre
    cz, cx, cy = p["centre"][2], p["centre"][0], p["centre"][1]
    if os.environ.get("AUTOCENTRE", "1") == "1":          # in-plane FOV centre on the head over the slab, as an operator prescribes it
        cx, cy = head_centre(img, first, cz, p["fov"][0])
    n1 = (int(p["zgrid"]), int(round(p["fov"][1])), int(round(p["fov"][2])))
    zz = cz + np.arange(n1[0]) - n1[0] // 2
    xx = cx + np.arange(n1[1]) - n1[1] // 2
    yy = cy + np.arange(n1[2]) - n1[2] // 2
    grid = np.zeros(n1, np.float32)
    iz, ix, iy = (zz - first[0]).astype(int), (xx - first[2]).astype(int), (yy - first[1]).astype(int)
    okz, okx, oky = (iz >= 0) & (iz < img.shape[0]), (ix >= 0) & (ix < img.shape[2]), (iy >= 0) & (iy < img.shape[1])
    sub = img[np.ix_(iz[okz], iy[oky], ix[okx])]          # (z, y, x)
    grid[np.ix_(np.where(okz)[0], np.where(okx)[0], np.where(oky)[0])] = sub.transpose(0, 2, 1)
    # resample to the protocol pitch in k-space over the whole zgrid, then cut the slab
    dz = p["fov"][0] / p["matrix"][0]
    nz_full = int(round(p["zgrid"] / dz))
    k = bt.fft(torch.from_numpy(grid).to(torch.complex64), (0, 1, 2), unitary=True)
    k = bt.resize(k, (nz_full, p["matrix"][1], p["matrix"][2]))
    scale = np.sqrt(np.prod(k.shape) / np.prod(n1))
    full = bt.fft(k, (0, 1, 2), inverse=True, unitary=True) * scale
    z0 = nz_full // 2 - p["matrix"][0] // 2
    obj = full[z0:z0 + p["matrix"][0]].contiguous()
    coverage = float(os.environ.get("SLABCOV", 0.9))      # epi3D_sequence SLAB_COVERAGE: the slab excites this share of FOVz
    if coverage < 1:
        z = (np.arange(p["matrix"][0]) - p["matrix"][0] // 2 + 0.5) * dz
        obj[torch.from_numpy(np.abs(z) > coverage * p["fov"][0] / 2)] = 0
    pos = dict(z=(np.arange(nz_full) - nz_full // 2)[z0:z0 + p["matrix"][0]] * dz + cz,
               x=(np.arange(p["matrix"][1]) - p["matrix"][1] // 2) * p["fov"][1] / p["matrix"][1] + cx,
               y=(np.arange(p["matrix"][2]) - p["matrix"][2] // 2) * p["fov"][2] / p["matrix"][2] + cy)
    return obj, pos


def data_phase(p, spec):
    """exp(i phi) on the (z, pe, ro) grid, phi = c + a_z z + a_pe y with z, y running -1/2..1/2 over the FOV; spec "c,a_z,a_pe" in rad."""
    c, az, ape = (float(v) for v in spec.split(","))
    nz, ny, nx = p["matrix"]
    z = (np.arange(nz) / nz - 0.5)[:, None, None]
    y = (np.arange(ny) / ny - 0.5)[None, :, None]
    phi = np.broadcast_to(c + az * z + ape * y, (nz, ny, nx))
    return torch.from_numpy(np.exp(1j * phi).astype(np.complex64))


def coil_sensitivities(pos, path):
    """(coils, z, pe, ro) receive sensitivities of the helmet sampled at the grid's physical points (linear interpolation)."""
    f = np.load(path)
    meta = json.loads(str(f["metadata"]))
    step, origin = meta["resolution"], np.array(meta["origin"])
    minus = f["minus"]                                    # (coils, x, y, z) on the helmet grid, metres
    Z, X, Y = np.meshgrid(pos["z"] * 1e-3, pos["x"] * 1e-3, pos["y"] * 1e-3, indexing="ij")
    coords = np.stack([(X - origin[0]) / step, (Y - origin[1]) / step, (Z - origin[2]) / step])
    out = np.empty((minus.shape[0],) + Z.shape, np.complex64)
    for c in range(minus.shape[0]):
        out[c] = ndimage.map_coordinates(minus[c].real, coords, order=1) + 1j * ndimage.map_coordinates(minus[c].imag, coords, order=1)
    return torch.from_numpy(out / np.abs(out).max())


def sampling(p):
    """(z, pe, ro) boolean pattern: the sequence's CAIPI lattice (epi3D_sequence: lattice through the centre line and
    partition, shift ``caipi_shift``), lines from the partial-Fourier start, every readout point; shots interleave lines."""
    nz, ny, nx = p["matrix"]
    ry, rz, pf = p["ry"], p["rz"], p["pf"]
    shift = caipi_shift(ry, rz)
    first = ny - int(round(pf * ny)) if pf < 1 else 0
    lines = np.arange(ny)
    lines = lines[(lines >= first) & ((lines - ny // 2) % ry == 0)]
    m = np.zeros((nz, ny), bool)
    for y in lines:
        z0 = nz // 2 + shift * ((y - ny // 2) // ry)
        m[(np.arange(nz) - z0) % rz == 0, y] = True
    return torch.from_numpy(np.repeat(m[:, :, None], nx, axis=2))


def _reference(r, truth, p):
    """The ``reference`` keyword of the released handler's solve; the 3D handler of the split recon takes none."""
    if "reference" not in inspect.signature(r._solved).parameters:
        return {}
    return {"reference": truth if p["pf"] < 1 else None}


def main(name, out):
    p = dict(PROTOCOLS[name])
    for key in ("ry", "rz", "pf", "shots"):     # bisection overrides, e.g. PF=1 RZ=1
        if os.environ.get(key.upper()):
            p[key] = type(p[key])(os.environ[key.upper()])
    torch.set_num_threads(int(os.environ.get("THREADS", os.cpu_count())))
    t = time.time()
    obj, pos = ideal_object(p)
    fov_guard(obj, pos)
    sens = coil_sensitivities(pos, os.environ.get("HELMET", "helmet32.npz"))
    k32 = bt.fft(sens * obj[None], (1, 2, 3), unitary=True)
    noise = float(os.environ.get("NOISE", 0))
    k32_clean = k32
    if noise > 0:                                          # per coil, in place: the full-size temporaries do not fit 16 GB
        level = noise * float(torch.quantile(obj.abs().flatten()[::97], 0.99))
        g = torch.Generator().manual_seed(1)
        k32 = k32.clone()
        for c in range(k32.shape[0]):
            k32[c] += (level / np.sqrt(2)) * torch.complex(torch.randn(k32.shape[1:], generator=g), torch.randn(k32.shape[1:], generator=g))
    r_total = p["ry"] * p["rz"]
    nvc = epi.virtual_coils_for(epi.VIRTUAL_COILS, r_total)
    mat = bt.tools.cc(k32, p=nvc, M=True, G=True)
    k = bt.tools.ccapply(k32, mat, p=nvc, G=True)
    del k32
    kclean = bt.tools.ccapply(k32_clean, mat, p=nvc, G=True) if os.environ.get("WARMSWEEP") and noise > 0 else k
    del k32_clean
    true_maps = None
    if os.environ.get("TRUEMAPS"):                         # the sensitivities that made the data, through the same compression
        true_maps = bt.fft(bt.tools.ccapply(bt.fft(sens, (1, 2, 3), unitary=True), mat, p=nvc, G=True), (1, 2, 3), inverse=True, unitary=True)
        if os.environ["TRUEMAPS"] != "raw":                # unit RSS, as the fitted maps; raw keeps the receive profile in the maps
            true_maps = true_maps / true_maps.abs().square().sum(0).sqrt().clamp_min(1e-6)
        true_maps = true_maps.to(torch.complex64)
    sens_c = None
    if os.environ.get("POSES"):                            # compressed sensitivities, not normalised: the posed data are made with them
        sens_c = bt.fft(bt.tools.ccapply(bt.fft(sens, (1, 2, 3), unitary=True), mat, p=nvc, G=True), (1, 2, 3), inverse=True, unitary=True).to(torch.complex64)
    del sens
    print(f"{name}: object+coils+cc {time.time()-t:.0f} s, {nvc} virtual coils, matrix {p['matrix']}", flush=True)
    t = time.time()
    cal = int(os.environ.get("CAL", 32))                  # maps from the central CAL x CAL (z, pe) lines, as the 32x32 calibration scan
    kcal = k
    if cal:
        kcal = torch.zeros_like(k)
        nz, ny = k.shape[1:3]
        kcal[:, nz // 2 - cal // 2:nz // 2 + cal // 2, ny // 2 - cal // 2:ny // 2 + cal // 2] = k[:, nz // 2 - cal // 2:nz // 2 + cal // 2, ny // 2 - cal // 2:ny // 2 + cal // 2]
    calregion = kcal[:, max(nz // 2 - cal // 2, 0):nz // 2 + cal // 2, ny // 2 - cal // 2:ny // 2 + cal // 2].clone() if cal else k.clone()
    if true_maps is not None:
        maps = true_maps
    elif os.environ.get("MAPCROP"):                       # the production fit (pics.CALIBRATION_LINES, EPI_SOBOLEV) cropped to its support, grown by MAPMARGIN voxels
        maps = bt.apps.nlinv_maps(kcal, size=pics.CALIBRATION_LINES, sobolev=epi.EPI_SOBOLEV, crop=float(os.environ["MAPCROP"]),
                                  margin=int(os.environ.get("MAPMARGIN", 0))).to(torch.complex64)
    else:
        maps = torch.as_tensor(epi.epi_nlinv_estimate(kcal)).reshape(k.shape).to(torch.complex64)
    del kcal
    print(f"maps {time.time()-t:.0f} s", flush=True)
    truth = epi.coil_combined(k, maps)
    mask = sampling(p)
    if os.environ.get("PHASE"):                            # data phase moved against the calibration and full-k reference
        k = bt.fft(bt.fft(k, (1, 2, 3), inverse=True, unitary=True) * data_phase(p, os.environ["PHASE"])[None], (1, 2, 3), unitary=True)
    vol = k * mask[None]
    options = {}
    if os.environ.get("ITER"):
        options["iterations"] = int(os.environ["ITER"])
    if os.environ.get("L2"):                               # Tikhonov weight of the linear solve (EpiRecon l2)
        options["l2"] = float(os.environ["L2"])
    for item in filter(None, os.environ.get("EPICONST", "").split(",")):   # NAME=value: an epi module constant
        name, value = item.split("=")
        setattr(epi, name, type(getattr(epi, name))(value))
    from pulserver.recon.handlers import pics as _pics_module
    for item in filter(None, os.environ.get("PICSCONST", "").split(",")):  # NAME=value: a pics module constant ("None" is None)
        name, value = item.split("=")
        setattr(_pics_module, name, None if value == "None" else type(getattr(_pics_module, name))(value))
    if os.environ.get("RANDSHIFT") == "0":                 # wavelet cycle-spin off (bartorch priors.Wavelet randshift)
        _init = bt.priors.Wavelet.__init__
        def _fixed(self, *a, **kw):
            kw["randshift"] = False
            _init(self, *a, **kw)
        bt.priors.Wavelet.__init__ = _fixed
    _scaling, scales = bt.optim.data_scaling, {"log": [], "replay": None}
    def _scaled(*a, **kw):                                 # print every data scaling; FIXSCALE=1 replays frame 0's in later frames
        v = _scaling(*a, **kw)
        if scales["replay"] is not None:
            i = scales["i"]; scales["i"] += 1
            print(f"data_scaling {float(v or 0):.9e} -> frame 0's {float(scales['replay'][i] or 0):.9e}", flush=True)
            return scales["replay"][i]
        scales["log"].append(v)
        print(f"data_scaling {float(v or 0):.9e}", flush=True)
        return v
    bt.optim.data_scaling = _scaled
    epi.FIXED_SCALES = scales
    _maxeigen = bt.optim.maxeigen                          # print every step-size estimate (determinism checks)
    def _logged(*a, **kw):
        v = _maxeigen(*a, **kw)
        print(f"maxeigen {float(v):.9e}", flush=True)
        return v
    bt.optim.maxeigen = _logged
    if os.environ.get("CGL2"):                             # l2 floor of the CG start and of the PF fill (pulserver pics CG_MIN_L2, REAL_SOLVE_MIN_L2)
        from pulserver.recon.handlers import pics as _pics
        epi.CG_MIN_L2 = _pics.CG_MIN_L2 = float(os.environ["CGL2"])
        _pics.REAL_SOLVE_MIN_L2 = max(_pics.REAL_SOLVE_MIN_L2, float(os.environ["CGL2"]))
    r = EpiRecon(**options)
    import logging                                         # cg_sense reports its steps at stop at DEBUG
    logging.basicConfig(format="%(name)s: %(message)s")
    logging.getLogger(epi.__name__).setLevel(logging.DEBUG)
    logging.getLogger("pulserver.recon").setLevel(logging.INFO)
    device = os.environ.get("DEVICE") or None
    ctx = types.SimpleNamespace(device=device)
    if device and device.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats()
    if sens_c is not None:
        motion_series(name, p, out, r, ctx, obj, sens_c, maps, mask, truth, noise)
        return
    t = time.time()
    filled = None
    if os.environ.get("RECON_PATH") == "grappa":           # the single-shot slab path: lattice GRAPPA from the slab calibration, then coil_combined
        r.grappa_calibration = calregion.numpy()
        filled = r._grappa_filled(vol, device)
    img = epi.coil_combined(filled, maps) if filled is not None else r._solved(vol, maps, ctx, **_reference(r, truth, p))
    if device and device.startswith("cuda"):
        torch.cuda.synchronize()
        print(f"peak VRAM {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
    print(f"solve {time.time()-t:.1f} s", flush=True)
    if os.environ.get("WARMSWEEP"):
        warm_sweep(name, p, out, options, ctx, pos, img, kclean, maps, mask, truth, noise, obj)
    frames = int(os.environ.get("FRAMES", 1))
    if frames > 1:
        series(name, p, out, r, ctx, obj, pos, img, k, sens_free=None, maps=maps, mask=mask, truth=truth, t_first=time.time() - t)
    textbook = None
    if os.environ.get("TEXTBOOK", "1") != "0" and p["pf"] == 1:   # textbook row: unregularised CG-SENSE (BART pics -i N) with the same maps
        t = time.time()
        textbook = bt.apps.pics(vol, maps, solver="cg", maxiter=int(os.environ.get("TBITER", 30)), pattern=mask.to(vol.real.dtype))
        print(f"textbook CG-SENSE {time.time()-t:.1f} s", flush=True)
    np.savez_compressed(out + ".npz", truth=truth.numpy(), recon=img.numpy(), obj=obj.numpy(), mask=mask[:, :, 0].numpy(),
                        voxel=np.array([p["fov"][i] / p["matrix"][i] for i in range(3)]))
    solve = "lattice GRAPPA (slab calibration) + coil_combined, PF lines zero" if filled is not None else f"linear Tikhonov SENSE l2 {r.l2:g} (closed-form unfold where the lattice allows, else {r.iterations} CG steps), PF lines zero" + ("" if not os.environ.get("ITER") else " (not the production stop)")
    if os.environ.get("PHASE"):
        solve += f"; data phase c,a_z,a_pe = {os.environ['PHASE']} rad vs reference"
    render(name, p, obj.abs().numpy(), truth.abs().numpy(), img.abs().numpy(), out + ".png", solve,
           None if textbook is None else textbook.abs().numpy())


def series(name, p, out, r, ctx, obj, pos, first, k, sens_free, maps, mask, truth, t_first):
    """FRAMES volumes, frame f > 0 with an ACT (default 0.02) signal change in a 6 mm sphere of occipital cortex at the
    centre partition (ACTX, ACTY in mm, physical; default 0, +75): each frame's data is the first frame's k-space plus the
    change through the same channel chain, solved with ``start_from`` the previous solve where the solver takes it
    (pulserver #447 warm start). The render is the solved change against the true change, centre axial."""
    import inspect
    act = float(os.environ.get("ACT", 0.02))
    cx, cy = float(os.environ.get("ACTX", 0)), float(os.environ.get("ACTY", 75))
    Z, X, Y = np.meshgrid(pos["z"] - pos["z"][len(pos["z"]) // 2], pos["x"] - cx, pos["y"] - cy, indexing="ij")
    patch = torch.from_numpy((Z ** 2 + X ** 2 + Y ** 2 <= 36.0).astype(np.float32))
    # the change through the same chain: sense-expanded with the maps (whose span holds the compressed data), then encoded
    delta_img = (truth * patch * act).to(torch.complex64)
    dk = bt.fft(maps * delta_img[None], (1, 2, 3), unitary=True)
    warm = "start_from" in inspect.signature(r._solved).parameters
    images, times, prev = [first], [t_first], first
    on = {int(v) - 1 for v in os.environ["ACTFRAMES"].split(",")} if os.environ.get("ACTFRAMES") else None   # 1-based volumes
    for f in range(1, int(os.environ.get("FRAMES", 1))):
        vol = ((k + dk) if on is None or f in on else k) * mask[None]
        sc = getattr(epi, "FIXED_SCALES", None)
        if sc is not None and os.environ.get("FIXSCALE") == "1":
            if sc["replay"] is None:
                sc["replay"] = list(sc["log"])
            sc["i"] = 0
        t = time.time()
        kw = {"start_from": prev} if warm else {}
        img = r._solved(vol, maps, ctx, **_reference(r, truth, p), **kw)
        if ctx.device and str(ctx.device).startswith("cuda"):
            torch.cuda.synchronize()
        times.append(time.time() - t); images.append(img); prev = img
        d = (img.abs() - images[f - 1].abs()).abs().max() / truth.abs().max()
        print(f"frame {f}: max ||v{f}| - |v{f - 1}|| = {float(d):.3e} of the truth peak", flush=True)
        far = torch.from_numpy((Z ** 2 + X ** 2 + Y ** 2 > 144.0))   # beyond 12 mm of the sphere centre
        leak = ((img.abs() - images[0].abs()) * far).abs().max() / max(float(delta_img.abs().max()), 1e-30)
        print(f"frame {f}: max ||v{f}| - |v0|| beyond 12 mm = {float(leak):.3e} of the true change peak", flush=True)
        print(f"frame {f}: solve {times[-1]:.1f} s ({'warm' if warm else 'cold'} start)", flush=True)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    if on is not None:
        chain_render(name, p, out, images, truth, delta_img, on, warm, times)
        return
    iz = truth.shape[0] // 2
    true_change = delta_img.abs()[iz].T.numpy()
    s = max(float(true_change.max()), 1e-12)
    cols = [("true change", true_change)] + [(f"solved change, frame {f} ({times[f]:.1f} s)", (images[f].abs() - images[0].abs())[iz].T.numpy()) for f in range(1, len(images))]
    fig, ax = plt.subplots(1, len(cols), figsize=(4 * len(cols), 5))
    for a, (label, im) in zip(np.atleast_1d(ax), cols):
        a.imshow(im / s, cmap="RdBu_r", vmin=-1, vmax=1); a.set_title(label, fontsize=9); a.set_xticks([]); a.set_yticks([])
    fig.suptitle(f"{name}: {act:.0%} change in a 6 mm occipital sphere, |frame| - |frame 0| on the centre axial (blue-red, true peak = 1); "
                 f"start: {'previous solve' if warm else 'zero'}", fontsize=10)
    fig.tight_layout(); fig.savefig(out + "_series.png", dpi=110); print("wrote", out + "_series.png")


def chain_render(name, p, out, images, truth, delta_img, on, warm, times):
    """Warm-chain settling and carry-over: |vol n - vol n-1| for every n at one window (centre axial and the sagittal),
    then for the first volume v_on with the change and the first after it v_off, (v_on - v_before) against the true
    change and (v_off - v_before), v_before the last volume without it."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    nz, ny, nx = truth.shape
    iz, ipe = nz // 2, ny // 2
    s = float(np.quantile(truth.abs().numpy(), 0.995))
    win = float(os.environ.get("CHAINWIN", 0.01))                # window as a share of the image peak
    a = [im.abs().numpy() / s for im in images]
    n = len(a)
    first_on = min(on); last_on = max(on); before = first_on - 1; after = last_on + 1
    cols = [(f"|v{i + 1} - v{i}|", a[i] - a[i - 1]) for i in range(1, n)]
    act = delta_img.abs().numpy() / s
    extra = [(f"true change", act)]
    if before >= 0:
        extra.append((f"v{first_on + 1} - v{before + 1} (change on)", a[first_on] - a[before]))
        if after < n:
            extra.append((f"v{after + 1} - v{before + 1} (change off)", a[after] - a[before]))
    allc = cols + extra
    fig, ax = plt.subplots(2, len(allc), figsize=(2.6 * len(allc), 6.4), gridspec_kw=dict(height_ratios=[3, 1]))
    vz, vy, vx = (p["fov"][i] / p["matrix"][i] for i in range(3))
    for c, (label, d) in enumerate(allc):
        signed = c >= len(cols)
        cm, lo = ("RdBu_r", -win * 2) if signed else ("gray", 0)
        hi = win * 2 if signed else win
        ax[0, c].imshow(d[iz].T, cmap=cm, vmin=lo, vmax=hi, aspect=vx / vy, interpolation="nearest")
        ax[1, c].imshow(d[:, ipe, :][::-1], cmap=cm, vmin=lo, vmax=hi, aspect=vz / vx, interpolation="nearest")
        ax[0, c].set_title(label + ("" if c == 0 or c >= len(cols) else f"\n{times[c]:.0f} s"), fontsize=8)
        for r_ in (0, 1):
            ax[r_, c].set_xticks([]); ax[r_, c].set_yticks([])
    ax[0, 0].set_ylabel("axial, centre partition", fontsize=8); ax[1, 0].set_ylabel("sagittal", fontsize=8)
    fig.suptitle(f"{name}: noise-free series, {'warm start from the previous volume' if warm else 'cold every volume'}, "
                 f"change on in volumes {sorted(v + 1 for v in on)}; grey tiles 0..{win:.0%} of peak, "
                 f"signed tiles +-{2 * win:.0%}; v1 cold", fontsize=9)
    fig.tight_layout(); fig.savefig(out + "_chain.png", dpi=120); print("wrote", out + "_chain.png")


def warm_sweep(name, p, out, options, ctx, pos, first, k, maps, mask, truth, noise, obj):
    """``k`` is the run's compressed k-space without noise. Volume 2: the object shifted SHIFTMM (default 0.3) mm along PE, an ACT change in a 6 mm occipital sphere, fresh noise;
    volume 3: same shift, change off, fresh noise. Each solved from the previous volume's image (``start_from``, pulserver
    #447) at every CG start x FISTA count of WARMCG x WARMFISTA, against the run's unchanged full-k reference; volume 2 also
    cold at the run's counts. Renders the occipital zoom of each against the volume's own fully sampled truth and the
    change left in volume 3 (leakage in time)."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    act = float(os.environ.get("ACT", 0.02))
    shift = float(os.environ.get("SHIFTMM", 0.3)) / p["fov"][1]
    cgs = [int(v) for v in os.environ.get("WARMCG", "10,20,40").split(",")]
    fistas = [int(v) for v in os.environ.get("WARMFISTA", "10,20").split(",")]
    cx, cy = float(os.environ.get("ACTX", 0)), float(os.environ.get("ACTY", 75))
    Z, X, Y = np.meshgrid(pos["z"] - pos["z"][len(pos["z"]) // 2], pos["x"] - cx, pos["y"] - cy, indexing="ij")
    patch = torch.from_numpy((Z ** 2 + X ** 2 + Y ** 2 <= 36.0).astype(np.float32))
    moved = bt.tools.fovshift(k, (0.0, shift, 0.0))                   # rigid PE shift of object (coils move with it)
    k2 = moved + bt.fft(maps * (epi.coil_combined(moved, maps) * patch * act).to(torch.complex64)[None], (1, 2, 3), unitary=True)
    level = noise * float(torch.quantile(obj.abs().flatten()[::97], 0.99))

    def noisy(kk, seed):
        if level <= 0:
            return kk
        g = torch.Generator().manual_seed(seed)
        return kk + level * (torch.randn(kk.shape, generator=g) + 1j * torch.randn(kk.shape, generator=g)).to(kk.dtype) / np.sqrt(2)

    truths = [epi.coil_combined(k2, maps), epi.coil_combined(moved, maps)]
    vols = [noisy(k2, 2) * mask[None], noisy(moved, 3) * mask[None]]
    ref = truth if p["pf"] < 1 else None

    def solve(vol, cg, fista, start):
        r = epi.EpiRecon(**{**options, "iterations": fista, "start_iterations": cg})
        t = time.time()
        img = r._solved(vol, maps, ctx, reference=ref, **({"start_from": start} if start is not None else {}))
        if ctx.device and str(ctx.device).startswith("cuda"):
            torch.cuda.synchronize()
        return img, time.time() - t

    steps0, start0 = epi.EpiRecon(**options)._steps(True)
    cold, tc = solve(vols[0], start0, steps0, None)
    print(f"vol2 cold CG {start0} + FISTA {steps0}: {tc:.1f} s", flush=True)
    cold3, tc3 = solve(vols[1], start0, steps0, None)
    print(f"vol3 cold: {tc3:.1f} s", flush=True)
    arms = [(f"cold CG{start0}+F{steps0}", cold, cold3, tc, tc3)]
    for cg in cgs:
        for fi in fistas:
            v2, t2 = solve(vols[0], cg, fi, first)
            v3, t3 = solve(vols[1], cg, fi, v2)
            print(f"warm CG {cg} + FISTA {fi}: vol2 {t2:.1f} s, vol3 {t3:.1f} s", flush=True)
            arms.append((f"warm CG{cg}+F{fi}", v2, v3, t2, t3))
    nz, ny, nx = truth.shape
    iz = nz // 2
    vx = p["fov"][2] / nx
    s = float(np.quantile(truth.abs().numpy(), 0.995))
    ax_t = truth.abs()[iz].T.numpy()
    brain = np.where(ax_t[:, ny // 2] > 0.2 * s)[0]
    h = min(64, ny // 2, nx // 2)
    rc = int(np.clip((brain.max() if brain.size else nx // 2) - int(round(40 / vx)), h, nx - h)); cc = ny // 2
    pz = patch[iz].T.numpy(); pr, pcl = np.argwhere(pz > 0).mean(0).astype(int) if pz.any() else (rc, cc)
    q = 24
    pr, pcl = int(np.clip(pr, q, nx - q)), int(np.clip(pcl, q, ny - q))
    zoom = lambda v: v[iz].T[rc - h:rc + h, cc - h:cc + h]
    pzoom = lambda v: v[iz].T[pr - q:pr + q, pcl - q:pcl + q]
    rows = ["vol2 solve (zoom)", "vol2 |solve - own truth| x5", "vol3 (change off) |solve - own truth| x5",
            "vol3 |warm| - |cold| at the patch (blue-red, change peak = 1)"]
    fig, ax = plt.subplots(len(rows), len(arms) + 1, figsize=(2.6 * (len(arms) + 1), 2.8 * len(rows)))
    t2a, t3a = truths[0].abs().numpy(), truths[1].abs().numpy()
    cols = [("vol2 truth", None, None, None, None)] + arms
    for c, (label, v2, v3, tt2, tt3) in enumerate(cols):
        if v2 is None:
            ims = [zoom(t2a) / s, np.zeros_like(zoom(t2a)), np.zeros_like(zoom(t2a)), np.zeros((2 * q, 2 * q))]
        else:
            a2 = v2.abs().numpy()
            ims = [zoom(a2) / s, np.abs(zoom(a2) - zoom(t2a)) / s * 5,
                   np.abs(zoom(v3.abs().numpy()) - zoom(t3a)) / s * 5 if v3 is not None else np.zeros_like(zoom(a2)),
                   pzoom(v3.abs().numpy() - cold3.abs().numpy()) / (act * s) if v3 is not None else np.zeros((2 * q, 2 * q))]
        for r_, im in enumerate(ims):
            a = ax[r_, c]
            if r_ == 3:
                a.imshow(im, cmap="RdBu_r", vmin=-1, vmax=1, interpolation="nearest")
            else:
                a.imshow(im, cmap="gray", vmin=0, vmax=1, interpolation="nearest")
            a.set_xticks([]); a.set_yticks([])
            if c == 0: a.set_ylabel(rows[r_], fontsize=7)
        t = "" if tt2 is None else f"\n{tt2:.0f} s" + ("" if tt3 is None else f" / {tt3:.0f} s")
        ax[0, c].set_title(label + t, fontsize=8)
    fig.suptitle(f"{name}: warm start from the previous volume; vol2 = shift {shift * p['fov'][1]:.2f} mm PE + {act:.0%} "
                 f"occipital change\n + fresh noise, vol3 = change off; full-k reference unchanged; PF fill "
                 f"{epi.PARTIAL_FOURIER_FILL}; times on this runner", fontsize=9)
    fig.tight_layout(); fig.savefig(out + "_warm.png", dpi=120); print("wrote", out + "_warm.png")
    np.savez_compressed(out + "_warm.npz", **{f"v2_{i}": a[1].numpy() for i, a in enumerate(arms)},
                        **{f"v3_{i}": a[2].numpy() for i, a in enumerate(arms) if a[2] is not None},
                        truth2=truths[0].numpy(), truth3=truths[1].numpy())


def _views(v, p, iz, ipe, iro):
    """Axial (rows A-P anterior up, columns patient right on the left), sagittal and coronal (superior up)."""
    return [v[iz].T, v[:, :, iro][::-1], v[:, ipe, :][::-1]]


def render(name, p, obj, truth, recon, path, solve="production stop", textbook=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    nz, ny, nx = truth.shape
    iz, ipe, iro = nz // 2, ny // 2, nx // 2 + int(round(10 / (p["fov"][2] / nx)))
    s = np.quantile(truth, 0.995)
    rows = [("ideal (fully sampled, same coil chain)", truth / s, 1), ("EpiRecon solve (see title)", recon / s, 1),
            ("|solve - ideal| x5", np.abs(recon - truth) / s * 5, 1)]
    if textbook is not None:
        rows += [(f"textbook CG-SENSE ({os.environ.get('TBITER', 30)} CG, same maps)", textbook / s, 1),
                 ("|textbook - ideal| x5", np.abs(textbook - truth) / s * 5, 1)]
    vz, vy, vx = (p["fov"][i] / p["matrix"][i] for i in range(3))
    asp = [vx / vy, vz / vx, vz / vy]
    fig, ax = plt.subplots(len(rows), 4, figsize=(17, 3.4 * len(rows)), gridspec_kw=dict(width_ratios=[1, 1, 1, 1]))
    ax_img = truth[iz].T                                   # axial, posterior at the bottom
    brain = np.where(ax_img[:, ny // 2] > 0.2 * np.quantile(truth, 0.995))[0]
    h = min(64, ny // 2, nx // 2)
    rc = int(np.clip((brain.max() if brain.size else nx // 2) - int(round(40 / vx)), h, nx - h))
    cc = ny // 2
    for r, (label, vol, _) in enumerate(rows):
        for c, (im, a) in enumerate(zip(_views(vol, p, iz, ipe, iro), asp)):
            ax[r, c].imshow(im, cmap="gray", vmin=0, vmax=1, aspect=a, interpolation="nearest")
            ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if c == 0: ax[r, c].set_ylabel(label, fontsize=9)
            if r == 0: ax[r, c].set_title(["axial (centre partition)", "coronal (10 mm posterior of centre)", "sagittal (centre)"][c], fontsize=9)
        ax[r, 3].imshow(vol[iz].T[rc - h:rc + h, cc - h:cc + h], cmap="gray", vmin=0, vmax=1, aspect=vx / vy, interpolation="nearest")
        ax[r, 3].set_xticks([]); ax[r, 3].set_yticks([])
        if r == 0: ax[r, 3].set_title(f"axial zoom, occipital midline ({2 * h}x{2 * h} voxels)", fontsize=9)
    ax[0, 0].text(2, 8, "R", color="w"); ax[0, 0].text(truth.shape[1] - 8, 8, "L", color="w")
    fig.suptitle(f"{name}: ideal object through its own encoding operator, Ry{p['ry']} x Rz{p['rz']} CAIPI, PF {p['pf']}, "
                 f"{p['shots']} shot(s), matrix {p['matrix']}, no B0/T2*/fat/motion\nsolve: {solve}", fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=130); print("wrote", path)


def shot_masks(p, mask):
    """(shots, z, pe) lines of each shot: the sampled phase-encode lines dealt to the shots in turn (interleaved segments)."""
    m = mask[:, :, 0]
    lines = torch.nonzero(m.any(0))[:, 0]
    out = torch.zeros((p["shots"],) + tuple(m.shape), dtype=torch.bool)
    for i, y in enumerate(lines.tolist()):
        out[i % p["shots"], :, y] = m[:, y]
    return out


def played_poses(p, frame, frames):
    """(shots, 3, 3) rotations on (x, y, z) = (ro A-P, pe L-R, z) and (shots, 3) shifts in metres of a frame: frame 0 at rest,
    then a nod about the L-R axis and an A-P plus S-I drift growing to POSES="deg,mm" at the last frame, moving on within each
    frame from shot to shot (a quarter of a frame's step across its shots)."""
    deg, mm = (float(v) for v in os.environ["POSES"].split(","))
    rot, shift = np.zeros((p["shots"], 3, 3)), np.zeros((p["shots"], 3))
    jerk = os.environ.get("POSEMODE") == "jerk"           # the whole frame-to-frame step played within each frame, shot by shot
    for s in range(p["shots"]):
        if jerk:
            f = 0.0 if frame == 0 else (frame - 1 + s / max(p["shots"] - 1, 1)) / (frames - 1)
        else:
            f = 0.0 if frame == 0 else (frame + 0.25 * s / max(p["shots"] - 1, 1)) / (frames - 1 + 0.25)
        a = np.radians(deg * f)
        rot[s] = [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]
        shift[s] = [mm * f * 1e-3, 0.0, 0.5 * mm * f * 1e-3]
    return torch.from_numpy(rot), torch.from_numpy(shift)


def motion_series(name, p, out, r, ctx, obj, sens_c, maps, mask, truth, noise):
    """FRAMES volumes of a head moving inside fixed coils (bartorch tools.shot_sense: the object posed per shot by Fourier
    shears, sensitivities at rest), solved by the production slab path: frame 0 with its poses fitted jointly with the image
    (no template), every later frame against frame 0's image as the template (pulserver EpiRecon._slab_template), each cold.
    The data are made by the encoding the solve poses with (same shear model; maps fitted, not the true ones). Renders the
    images against the ideal at rest and the fitted poses against the played ones."""
    from scipy.spatial.transform import Rotation
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    frames = int(os.environ.get("FRAMES", 4))
    voxel = tuple(p["fov"][i] / p["matrix"][i] * 1e-3 for i in range(3))     # (z, y, x) metres
    masks = shot_masks(p, mask)
    encoding = bt.tools.shot_sense(sens_c, masks, voxel)
    level = noise * float(torch.quantile(obj.abs().flatten()[::97], 0.99)) if noise > 0 else 0.0
    images, played, fitted, rest = [], [], [], None
    template = None
    module = sys.modules[type(r).__module__]
    joint_only = not hasattr(module, "SHOT_POSE_FIT")      # a plugin with the joint fit alone takes motion=(masks, voxel)
    joint = joint_only or module.SHOT_POSE_FIT == "joint"  # every frame fitted on its own, relative to its first shot
    still = bt.tools.shot_sense(torch.ones((1,) + tuple(obj.shape), dtype=torch.complex64), torch.ones((1,) + tuple(masks.shape[1:]), dtype=torch.bool), voxel)
    def posed_ideal(rot, shift):                           # the ideal posed as the frame's first shot: images of a joint fit sit there
        v = still.posed().H(still.posed(rot[:1], shift[:1])(truth.to(torch.complex64)))
        return v.reshape(truth.shape)
    for f in range(frames):
        rot, shift = played_poses(p, f, frames)
        if os.environ.get("POSEDATA") == "rigid":         # coils moving with the head (bartorch rigid_encoding), the pose fit's own model
            vol = bt.tools.rigid_encoding(sens_c, masks, voxel, rot, shift)(obj.to(torch.complex64)) * mask[None]
        else:                                              # head moving in fixed coils
            vol = encoding.posed(rot, shift)(obj.to(torch.complex64)) * mask[None]
        if level > 0:
            g = torch.Generator().manual_seed(100 + f)
            vol = vol + (level / np.sqrt(2)) * torch.complex(torch.randn(vol.shape, generator=g), torch.randn(vol.shape, generator=g)) * mask[None]
        t = time.time()
        img = r._solved(vol, maps, ctx, **_reference(r, truth, p), motion=(masks, voxel) if joint_only else (masks, voxel, template))
        dt = time.time() - t
        if template is None:
            template = img
        poses = r.shot_poses
        played.append((rot.numpy(), shift.numpy()))
        fitted.append(None if poses is None else (poses[0].numpy(), poses[1].numpy()))
        images.append(img)
        print(f"frame {f}: solve {dt:.1f} s, {'joint fit (no template)' if f == 0 or joint else 'template = frame 0 image'}, cold", flush=True)
        if f == frames - 1:
            last_ideal = posed_ideal(rot, shift) if joint else None
            rest = r._solved(vol, maps, ctx, **_reference(r, truth, p))   # same data, solved at rest
    np.savez(out + "_motion.npz", played=np.array([np.concatenate([a.reshape(len(a), -1), b], 1) for a, b in played]),
             fitted=np.array([np.concatenate([a.reshape(len(a), -1), b], 1) if x is not None else np.full((p["shots"], 12), np.nan) for x in fitted for a, b in [x or (np.zeros((p["shots"], 3, 3)), np.zeros((p["shots"], 3)))]]),
             images=np.stack([i.abs().numpy() for i in images]), truth=truth.abs().numpy())
    # images
    tr = truth.abs().numpy(); sc = np.quantile(tr, 0.995)
    nz, ny, nx = tr.shape
    iz, ipe, iro = nz // 2, ny // 2, nx // 2
    rows = [("ideal at rest", tr)] + [(f"frame {f}{' (joint fit)' if f == 0 or joint else ' (template fit)'}", images[f].abs().numpy()) for f in (0, frames - 1)]
    if joint and last_ideal is not None:
        li = last_ideal.abs().numpy()
        rows += [(f"ideal posed as frame {frames - 1}'s first shot", li), (f"|frame {frames - 1} - posed ideal| x5", 5 * np.abs(images[-1].abs().numpy() - li))]
    else:
        rows += [(f"|frame {frames - 1} - ideal| x5", 5 * np.abs(images[-1].abs().numpy() - tr))]
    rows += [
             (f"frame {frames - 1} solved at rest (poses ignored)", rest.abs().numpy())]
    vz, vy, vx = (p["fov"][i] / p["matrix"][i] for i in range(3))
    asp = [vx / vy, vz / vx, vz / vy]
    fig, ax = plt.subplots(len(rows), 3, figsize=(13, 3.4 * len(rows)))
    for i, (label, v) in enumerate(rows):
        for c, (im, a) in enumerate(zip(_views(v / sc, p, iz, ipe, iro), asp)):
            ax[i, c].imshow(im, cmap="gray", vmin=0, vmax=1, aspect=a, interpolation="nearest"); ax[i, c].set_xticks([]); ax[i, c].set_yticks([])
            if c == 0: ax[i, c].set_ylabel(label, fontsize=9)
            if i == 0: ax[i, c].set_title(["axial (centre partition)", "coronal (centre)", "sagittal (centre)"][c], fontsize=9)
    fig.suptitle(f"{name}: head moving in fixed coils, {p['shots']} shots, Ry{p['ry']} x Rz{p['rz']}, PF {p['pf']}, noise {noise}; "
                 f"played up to {os.environ['POSES']} (deg nod, mm A-P) at frame {frames - 1}, data: {'coils moving with the head' if os.environ.get('POSEDATA') == 'rigid' else 'fixed coils'}\n"
                 + ("pose fit: joint image + shot poses per frame (fixed coils, mcSENSE-type), relative to each frame's first shot, every frame cold" if joint
                    else "production slab path: template = frame 0's image (fixed), every frame cold"), fontsize=10)
    fig.tight_layout(); fig.savefig(out + "_motion.png", dpi=110); print("wrote", out + "_motion.png")
    # pose traces
    def params(rs):
        R, d = rs
        return np.concatenate([np.degrees(Rotation.from_matrix(R).as_rotvec()), d * 1e3], axis=1)   # (shots, 6)
    def relative(rs):                                      # each shot's pose relative to the frame's first shot
        R, d = rs
        Rr = R @ R[:1].transpose(0, 2, 1)
        return Rr, d - np.einsum("sij,j->si", Rr, d[0])
    Pabs = np.concatenate([params(x) for x in played])
    P = np.concatenate([params(relative(x)) for x in played]) if joint else Pabs
    F = np.concatenate([params(x) if x is not None else np.full((p["shots"], 6), np.nan) for x in fitted])
    fig, ax = plt.subplots(2, 3, figsize=(14, 6))
    labels = ["turn about x (A-P) deg", "turn about y (L-R) deg", "turn about z (S-I) deg", "shift x (A-P) mm", "shift y (L-R) mm", "shift z (S-I) mm"]
    for j in range(6):
        a = ax.flat[j]
        if joint:
            a.plot(Pabs[:, j], "-", color="0.75", lw=1, label="played (absolute)")
        a.plot(P[:, j], "k-o", ms=3, label="played relative to frame's first shot" if joint else "played"); a.plot(F[:, j], "r--x", ms=4, label="fitted")
        a.set_title(labels[j], fontsize=9); a.set_xlabel("shot (frames in turn)", fontsize=8)
        for f in range(1, frames):
            a.axvline(f * p["shots"] - 0.5, color="0.8", lw=0.5)
    ax.flat[0].legend(fontsize=8)
    fig.suptitle(f"{name}: shot poses, played vs fitted " + ("(joint fit per frame, relative to the frame's first shot; inter-frame motion is left to realignment)" if joint
                 else "(frame 0: joint fit relative to its first shot; later frames: against frame 0's image)"), fontsize=10)
    fig.tight_layout(); fig.savefig(out + "_poses.png", dpi=110); print("wrote", out + "_poses.png")
    for f in range(frames):
        if fitted[f] is not None:
            ref = params(relative(played[f])) if joint else params(played[f])
            print(f"frame {f}: max |fitted - played| turn {np.abs(params(fitted[f])[:, :3] - ref[:, :3]).max():.3f} deg, "
                  f"shift {np.abs(params(fitted[f])[:, 3:] - ref[:, 3:]).max():.3f} mm", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
