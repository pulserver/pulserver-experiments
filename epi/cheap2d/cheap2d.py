"""Ideal check of a 2D SMS EPI protocol: one band group through its own encoding operator, solved by the production
solve and by the textbook chain.

The object is BrainWeb's RF-spoiled gradient echo at the protocol's TE, TR and flip (blochsim ``spgr_sim``, T2* at TE,
water only), each band's slice the mean of three planes across its thickness, resampled in plane in k-space
(``bartorch.resize``). It is received by the 32-loop helmet (``coils/helmet.py``), Fourier encoded
(``bartorch.fft``), compressed first (``bartorch.tools.cc`` / ``ccapply``, geometric, to the virtual coils
``EpiRecon`` takes at the protocol's acceleration), and sampled on the lattice the sequence plays (``pattern.py``):
each line reads one partition of the band axis, which encodes the blipped-CAIPI phase.

Three inputs, as the simplified scheme plays them:
  calibration  FLEET: the central ``CAL`` lines of each band, single band, fully sampled;
  SBRef        each band alone on the scan's lattice (same lines, partial Fourier);
  scan         the collapsed multiband lines.

Rows:
  ideal       every line of every band, combined with the calibration maps (``coil_combined``);
  production  RECON_PATH=grappa (default; the single-shot production path): split-slice GRAPPA from the SBRef, then
              in-plane GRAPPA from the calibration (``EpiRecon._planes_grappa_filled``), combined by the maps
              (``epi.coil_combined``); RECON_PATH=sense: ``EpiRecon._solved``; partial-Fourier lines left zero;
  textbook    split-slice GRAPPA kernels from the SBRef (``bartorch.tools.slice_grappa_kernel`` / ``slice_grappa``),
              in-plane SPIRiT by POCS from the calibration (``bartorch.tools.spirit_kernel``,
              ``bartorch.linop.spirit_consistency``, ``bartorch.optim.pocs``), per-coil POCS partial Fourier
              (``bartorch.apps.partial_fourier_phase`` / ``partial_fourier_pocs``), root sum of squares (``bartorch.rss``).

No B0, no T2* along the train, no ramp, no odd/even phase, no motion, no fat.

python cheap2d.py PROTOCOL PATTERN.npz OUT_PREFIX
env: DEVICE (cuda: solve on the GPU, reports peak VRAM), MAPS (nlinv: bartorch.apps.nlinv_maps of the calibration; epi: pulserver epi_nlinv_estimate; ecalib; drawn:
     every line of each band over its RSS; sbref: epi_nlinv_estimate on the SBRef lines; sbref_prod: pulserver full_resolution_maps; sbref_nlinv / sbref_drawn: the SBRef's lattice gaps
     filled by SPIRiT from the calibration, then nlinv / coil images over their RSS), TRUEMAPS=1 (solve with the sensitivities that made the data, inside the object), PFFULL=1 (lattice continued over
     the partial-Fourier lines), ITER (SENSE CG steps), GROUP (band group, default the one through the deep grey nuclei), RECON_PATH (grappa: the single-shot production path, split-slice GRAPPA from the SBRef then in-plane GRAPPA from the calibration, EpiRecon._planes_grappa_filled + coil_combined; sense: EpiRecon._solved, the segmented path), L2 (EpiRecon l2, Tikhonov weight of the linear solve; unset = EPI_LINEAR_L2),
     CAL (calibration lines, 24), NOISE (complex std per sample and physical coil, relative to the 99th percentile object
     magnitude, 0; calibration, SBRef and every scan replica draw their own), REPS (scan replicas, unchanged and changed, 1;
     above 2 the change render adds tSNR and Welch-t maps), OVERSAMPLE (object and coils on a grid that many times finer, the
     k-space cropped to the protocol's, 1), MAPOPT (nlinv variant of the sbref arms: size=N|full, sobolev=W|none, crop=C, margin=V, newton=N;
     MAPS=sbref_ecal: bartorch.tools.ecalib on the filled SBRef, crop=C, soft=1, calib=N), MAPCROP (maps set to zero where the
     ESPIRiT eigenvalue of the band's SBRef, bartorch.tools.ecalib return_eigenvalues, is below it; sbref sources),
     TEXTBOOK=0 (skip the textbook row), HELMET (coils/helmet32.npz, written by coils/helmet.py), SPIRIT (POCS sweeps, 50), THREADS.
"""
import json, os, sys, time, types
import numpy as np, torch
from scipy import ndimage
import bartorch as bt, blochsim as bs
from pulserver import virtual
try:                                                       # the 2D handler of the split recon, else the released one
    from pulserver.recon.handlers import epi2d as epi
    EpiRecon = epi.Epi2dRecon
except ImportError:
    from pulserver.recon.handlers import epi
    EpiRecon = epi.EpiRecon
    if not hasattr(epi, "coil_combined"):                 # pulserver 0.4.72 names it sense_combined
        epi.coil_combined = epi.sense_combined

HERE = os.path.dirname(os.path.abspath(__file__))

# fov (A-P, L-R) mm, matrix (A-P, L-R), centre (A-P, L-R) mm of the FOV; pe the phase-encode direction ("LR": L-R
# lines, A-P readout, as the laminar and columnar protocols; "AP"); z0 the slab centre (mm, physical,
# BrainWeb frame); slices, thickness mm. The rectangular FOV holds the BrainWeb head over the whole slab (A-P -90..124 mm,
# L-R -90..90 mm) with FOV_MARGIN to spare on every side, whatever a published protocol prescribes; the resolution is the
# protocol's.
PROTOCOLS = {
    "hcp": dict(fov=(249.6, 217.6), matrix=(156, 136), centre=(17.0, 0.0), pe="LR", slices=85, thickness=1.6, mb=5, ry=2,
                te=0.0245, tr=1.0, flip=45.0, z0=10.0),
}
#: Least distance (mm) from any signal of the object to the FOV edge; a run with less is refused.
FOV_MARGIN = 15.0


def fov_guard(obj, pos, p):
    """Refuse a run whose object comes within ``FOV_MARGIN`` of an edge of the FOV along either in-plane axis."""
    a = obj.abs().numpy()
    signal = a > 0.02 * a.max()
    for axis, name, coords in ((1, "A-P", pos["y"]), (2, "L-R", pos["x"])):
        held = np.where(signal.any(axis=tuple(i for i in (0, 1, 2) if i != axis)))[0]
        pitch = abs(coords[1] - coords[0])
        low = (held.min() + 0.5) * pitch
        high = (len(coords) - held.max() - 0.5) * pitch
        if min(low, high) < FOV_MARGIN:
            raise SystemExit(f"FOV guard: the object comes within {min(low, high):.1f} mm of the {name} FOV edge "
                             f"(margin {FOV_MARGIN} mm); widen or recentre the FOV")


def slab_guard(p):
    """Refuse a protocol whose FOV leaves less than ``FOV_MARGIN`` to the object on any slice of its slab."""
    img, first = tissue_image(p)
    z = np.arange(img.shape[0]) + first[0]
    half = p["slices"] * p["thickness"] / 2
    signal = img[(z >= p["z0"] - half) & (z <= p["z0"] + half)] > 0.02 * img.max()
    for axis, name in ((1, "A-P"), (2, "L-R")):
        held = np.where(signal.any(axis=tuple(i for i in (0, 1, 2) if i != axis)))[0] + first[axis]
        low = held.min() - (p["centre"][axis - 1] - p["fov"][axis - 1] / 2)
        high = p["centre"][axis - 1] + p["fov"][axis - 1] / 2 - held.max()
        if min(low, high) < FOV_MARGIN:
            raise SystemExit(f"FOV guard: over the slab the object comes within {min(low, high):.1f} mm of the {name} "
                             f"FOV edge (margin {FOV_MARGIN} mm); widen or recentre the FOV")


def tissue_image(p):
    """(z, y, x) 1 mm signal volume, physical ascending axes (z up, y posterior, x left), and the mm of its index 0."""
    bw = virtual.BrainWeb()
    frac = bw.fractions
    relax = bw.relaxation(7.0)
    from pulserver.virtual._brainweb import TISSUES
    names = list(TISSUES)
    get = lambda i: torch.tensor([relax.get(n, (1.0, 0.05, 0.05))[i] for n in names])
    t1, t2, t2p = get(0), get(1), get(2)
    t2s = 1.0 / (1.0 / t2.clamp_min(1e-4) + 1.0 / t2p.clamp_min(1e-4))
    pd = torch.tensor([TISSUES[n][3] for n in names])
    sig = bs.spgr_sim(np.deg2rad(p["flip"]), p["te"], p["tr"], t1.clamp_min(1e-3), t2s).abs().reshape(-1) * pd
    for n in ("background", "skull", "fat"):
        sig[names.index(n)] = 0.0
    img = np.tensordot(frac, sig.numpy().astype(np.float32), axes=([3], [0]))[:, ::-1, ::-1]
    first = np.array([-72.0, -(217 - 1 - 126.0), -(181 - 1 - 90.0)])
    return np.ascontiguousarray(img), first


def band_slices(p, zs):
    """(bands, pe, ro) complex images on the protocol grid, pe = A-P (anterior first), ro = L-R; and the 1 mm sample points."""
    img, first = tissue_image(p)
    npe, nro = int(round(p["fov"][0])), int(round(p["fov"][1]))
    y = np.arange(npe) - npe // 2 + p["centre"][0]   # mm; negative y is anterior (BrainWeb frame)
    x = np.arange(nro) - nro // 2 + p["centre"][1]
    out = []
    for z in zs:
        planes = []
        for dz in (-p["thickness"] / 3, 0.0, p["thickness"] / 3):
            Z, Y, X = np.meshgrid([z + dz], y, x, indexing="ij")
            coords = np.stack([Z - first[0], Y - first[1], X - first[2]])
            planes.append(ndimage.map_coordinates(img, coords, order=1)[0])
        out.append(np.mean(planes, 0))
    grid = torch.from_numpy(np.stack(out).astype(np.float32)).to(torch.complex64)
    k = bt.fft(grid, (1, 2), unitary=True)
    k = bt.resize(k, (len(zs),) + tuple(p["matrix"]))
    scale = np.sqrt(np.prod(p["matrix"]) / (npe * nro))
    images = bt.fft(k, (1, 2), inverse=True, unitary=True) * scale
    pos = dict(z=np.asarray(zs, float),
               y=(np.arange(p["matrix"][0]) - p["matrix"][0] // 2) * p["fov"][0] / p["matrix"][0] + p["centre"][0],
               x=(np.arange(p["matrix"][1]) - p["matrix"][1] // 2) * p["fov"][1] / p["matrix"][1] + p["centre"][1])
    return images, pos


def coil_sensitivities(pos, path):
    """(coils, bands, pe, ro) helmet sensitivities at the grid's physical points (linear interpolation)."""
    f = np.load(path)
    meta = json.loads(str(f["metadata"]))
    step, origin = meta["resolution"], np.array(meta["origin"])
    minus = f["minus"]                                    # (coils, x, y, z), metres
    Z, Y, X = np.meshgrid(pos["z"] * 1e-3, pos["y"] * 1e-3, pos["x"] * 1e-3, indexing="ij")
    coords = np.stack([(X - origin[0]) / step, (Y - origin[1]) / step, (Z - origin[2]) / step])
    out = np.empty((minus.shape[0],) + Z.shape, np.complex64)
    for c in range(minus.shape[0]):
        out[c] = ndimage.map_coordinates(minus[c].real, coords, order=1) + 1j * ndimage.map_coordinates(minus[c].imag, coords, order=1)
    return torch.from_numpy(out / np.abs(out).max())


def spirit_filled(y, acquired, calibration, sweeps):
    """``(coils, pe, ro)`` k-space with the lattice gaps between its ``acquired`` lines filled by SPIRiT (POCS sweeps of
    ``bartorch.linop.spirit_consistency`` with a ``bartorch.tools.spirit_kernel`` of ``calibration``), the lines before the
    first acquired one left empty."""
    kernel = bt.tools.spirit_kernel(calibration, 5)
    consistency = bt.linop.spirit_consistency(kernel, tuple(y.shape[1:]))
    mask = acquired[None, :, None].expand_as(y)
    k = bt.optim.pocs(y, [lambda k: k + consistency(k), lambda k: torch.where(mask, y, k)], x0=y, maxiter=sweeps)
    k[:, : int(torch.nonzero(acquired)[0])] = 0
    return k


def textbook(collapsed_lines, lines, parts, sbref, calibration, ny, mb):
    """Split-slice GRAPPA, in-plane SPIRiT by POCS, per-coil POCS partial Fourier, root sum of squares: (bands, pe, ro)."""
    eye = torch.eye(mb, dtype=torch.complex64)
    F = bt.fft(eye, (0,), unitary=True)                   # F[partition, band]: the weight band b takes in that partition
    weights = F[torch.as_tensor(parts)].T.contiguous()    # (bands, lines)
    kernels = bt.tools.slice_grappa_kernel(sbref, weights)
    separated = bt.tools.slice_grappa(collapsed_lines, kernels) / weights[:, None, :, None]
    nc, nx = collapsed_lines.shape[0], collapsed_lines.shape[-1]
    acquired = torch.zeros(ny, dtype=torch.bool)
    acquired[torch.as_tensor(lines)] = True
    first = int(min(lines))
    sweeps = int(os.environ.get("SPIRIT", 50))
    out = []
    for b in range(mb):
        y = torch.zeros(nc, ny, nx, dtype=torch.complex64)
        y[:, torch.as_tensor(lines)] = separated[b]
        k = spirit_filled(y, acquired, calibration[b], sweeps)
        coils = bt.fft(k, (1, 2), inverse=True, unitary=True)
        sampled = torch.zeros(ny, nx, dtype=torch.bool)
        sampled[first:] = True
        filled = torch.stack([bt.apps.partial_fourier_pocs(c, torch.exp(1j * torch.angle(bt.apps.partial_fourier_phase(c, sampled))).to(torch.complex64), sampled) for c in coils])
        out.append(bt.rss(filled, (0,)))
    return torch.stack(out)


def nlinv_variant(k):
    """nlinv maps of SBRef k-space ``(coils, pe, ro)`` as ``MAPOPT`` sets them, unit root sum of squares.

    MAPOPT: comma-separated ``size=N`` (central lines fitted, ``bartorch.apps.nlinv_maps``; ``full`` for every line),
    ``sobolev=W`` (``none`` for BART's), ``crop=C``, ``margin=V`` (support crop of ``nlinv_maps``), ``newton=N`` (Gauss-Newton steps, ``bartorch.tools.nlinv`` on every line);
    unset: the production fit, pulserver ``epi_nlinv_estimate``.
    """
    spec = os.environ.get("MAPOPT", "")
    if not spec:
        return torch.as_tensor(epi.epi_nlinv_estimate(k)).reshape(k.shape)
    opt = dict(item.split("=") for item in spec.split(","))
    sobolev = None if opt.get("sobolev", "1.0") == "none" else float(opt.get("sobolev", 1.0))
    if "newton" in opt:
        extra = {} if sobolev is None else {"alpha": sobolev}
        _, m = bt.tools.nlinv(k[:, None], maps=1, maxiter=int(opt["newton"]), return_sensitivities=True, **extra)
        m = m.reshape(k.shape)
        return m / bt.rss(m, (0,)).abs().clamp_min(1e-6)
    size = max(k.shape[1:]) if opt.get("size") == "full" else int(opt.get("size", 48))
    crop = {"crop": float(opt["crop"]), "margin": int(opt.get("margin", 0))} if "crop" in opt else {}
    return bt.apps.nlinv_maps(k, size=size, sobolev=sobolev, **crop)


def disc_coarse(disc, over):
    """The disc mask of the fine grid on the protocol grid."""
    if over == 1:
        return disc
    return torch.nn.functional.avg_pool2d(disc[None, None].float(), over)[0, 0] > 0.5


def maps_render(name, p, slices, drawn, fitted, kspace, path, label):
    """Per band: |RSS over coils of (drawn - fitted e^{i phi})|, phi the common phase between them, beside the band image."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    phase = torch.exp(1j * torch.angle((drawn * fitted.conj()).sum(0)))
    diff = bt.rss(drawn - fitted * phase[None], (0,)).abs().numpy()
    image = bt.rss(bt.fft(kspace, (2, 3), inverse=True, unitary=True), (0,)).abs().numpy()
    diff = np.where(image > 0.05 * image.max(), diff, np.nan)           # maps are only defined where there is signal
    if p.get("pe", "AP") == "LR":
        diff, image = np.swapaxes(diff, -1, -2), np.swapaxes(image, -1, -2)
    mb = diff.shape[0]
    fig, ax = plt.subplots(2, mb, figsize=(2.9 * mb, 6.2), squeeze=False)
    for b in range(mb):
        ax[0, b].imshow(image[b] / np.quantile(image, 0.995), cmap="gray", vmin=0, vmax=1)
        im = ax[1, b].imshow(diff[b], cmap="magma", vmin=0, vmax=0.5)
        ax[0, b].set_title(f"band {b}: slice {slices[b]}", fontsize=9)
        for a_ in ax[:, b]:
            a_.set_xticks([]); a_.set_yticks([])
    ax[0, 0].set_ylabel("band image", fontsize=9); ax[1, 0].set_ylabel("|drawn - nlinv| (RSS)", fontsize=9)
    fig.colorbar(im, ax=ax[1, :].tolist(), shrink=0.8)
    fig.suptitle(f"{name}: SBRef maps drawn (coil images over RSS) against nlinv ({label}), common phase removed; "
                 f"0 = identical, 1 = unit map", fontsize=9)
    fig.savefig(path, dpi=110); print("wrote", path)


def main(name, pattern, out):
    p = dict(PROTOCOLS[name])
    torch.set_num_threads(int(os.environ.get("THREADS", os.cpu_count())))
    lattice = np.load(pattern)
    parts, lines = lattice["scan"][:, 0], lattice["scan"][:, 1]
    lr = p.get("pe", "AP") == "LR"
    mb, ny, nx = p["mb"], p["matrix"][1 if lr else 0], p["matrix"][0 if lr else 1]
    if os.environ.get("PFFULL") == "1":                 # the lattice continued over the lines partial Fourier leaves out
        step = int(lines[1] - lines[0])
        shift = int((parts[1] - parts[0]) % mb)
        lines = np.arange(lines[0] % step, ny, step)
        parts = (parts[0] + shift * (lines - lattice["scan"][0, 1]) // step) % mb
    groups = p["slices"] // mb
    group = int(os.environ.get("GROUP", int(round((0.0 - p["z0"]) / p["thickness"] + (p["slices"] - 1) / 2)) % groups))
    slices = [group + b * groups for b in range(mb)]
    zs = [p["z0"] + (s - (p["slices"] - 1) / 2) * p["thickness"] for s in slices]
    t = time.time()
    over = int(os.environ.get("OVERSAMPLE", 1))           # object and coils on a grid OVERSAMPLE times finer, k-space cropped
    fine = dict(p, matrix=tuple(m * over for m in p["matrix"]))
    obj, pos = band_slices(fine, zs)
    slab_guard(p)
    fov_guard(obj, pos, fine)
    sens = coil_sensitivities(pos, os.environ.get("HELMET", os.path.join(HERE, "..", "..", "coils", "helmet32.npz")))
    change = float(os.environ.get("CHANGE", 0))         # signal change of the scan alone in a disc (SBRef, calibration unchanged)
    disc = torch.zeros(obj.shape[1:], dtype=torch.bool)
    if change:
        cy, cx, radius = (float(v) for v in os.environ.get("DISC", "60,30,4").split(","))   # mm: A-P (posterior +), L-R, radius
        disc = torch.from_numpy((pos["y"][:, None] - cy) ** 2 + (pos["x"][None, :] - cx) ** 2 <= radius ** 2)
    if lr:                                                            # (A-P, L-R) grid to (pe, ro) = (L-R, A-P)
        obj, sens = obj.transpose(-1, -2).contiguous(), sens.transpose(-1, -2).contiguous()
        disc = disc.T.contiguous()

    def received(image):
        """Coil k-space of ``image`` on the protocol grid: (coils, bands, pe, ro)."""
        k = bt.fft(sens * image[None], (2, 3), unitary=True)
        return k if over == 1 else bt.resize(k, (k.shape[0], k.shape[1], ny, nx)) / over

    single = received(obj)                                            # (coils, bands, pe, ro): each band alone, noise-free
    changed = received(obj * (1 + change * disc)) if change else None
    noise = float(os.environ.get("NOISE", 0))
    level = noise * float(torch.quantile(obj.abs().flatten(), 0.99))

    def noisy(k, seed, std):
        """``k`` plus white complex noise of ``std`` per sample in each physical coil, its own draw per ``seed``."""
        if std <= 0:
            return k
        g = torch.Generator().manual_seed(seed)
        return k + (std / np.sqrt(2)) * torch.complex(torch.randn(k.shape, generator=g), torch.randn(k.shape, generator=g))

    reference = noisy(single, 2, level)                               # SBRef: each band alone, its own noise
    calibration_k = noisy(single, 1, level)                           # FLEET calibration, its own noise
    nvc = epi.virtual_coils_for(epi.VIRTUAL_COILS, p["ry"] * mb)
    matrix = bt.tools.cc(reference, p=nvc, M=True, G=True)
    compress = lambda k: bt.tools.ccapply(k, matrix, p=nvc, G=True)
    true_sens = None
    if os.environ.get("TRUEMAPS") == "1":
        k_sens = bt.fft(sens, (2, 3), unitary=True)
        if over > 1:
            k_sens = bt.resize(k_sens, (k_sens.shape[0], k_sens.shape[1], ny, nx)) / over
        true_sens = bt.fft(compress(k_sens), (2, 3), inverse=True, unitary=True)
    del sens, obj
    reps = int(os.environ.get("REPS", 1))

    def scans(source, offset):
        """The collapsed scan of ``source`` per replica: noise of the SBRef's per sample, as a sum over the bands reads it."""
        partitions = bt.fft(source, (1,), unitary=True)
        for r in range(reps):
            yield compress(noisy(partitions, 100 + offset + r, level / np.sqrt(mb)))

    single_clean = single                                             # physical coils, for the scan replicas
    reference, calibration_k, single = compress(reference), compress(calibration_k), compress(single)
    print(f"{name}: group {group} slices {slices} (z {', '.join(f'{z:.1f}' for z in zs)} mm), {nvc} virtual coils, {time.time()-t:.0f} s", flush=True)
    cal_lines = int(os.environ.get("CAL", 24))
    cal = slice(ny // 2 - cal_lines // 2, ny // 2 - cal_lines // 2 + cal_lines)
    calibration = calibration_k[:, :, cal].permute(1, 0, 2, 3).contiguous()   # (bands, coils, cal, ro)
    t = time.time()
    source = os.environ.get("MAPS", "nlinv")
    maps, drawn, filled = [], [], []
    for b in range(mb):
        k = torch.zeros(nvc, ny, nx, dtype=torch.complex64)
        k[:, cal] = calibration[b]
        if source == "nlinv":                            # bartorch.apps.nlinv_maps at its defaults
            maps.append(bt.apps.nlinv_maps(k, size=cal_lines))
        elif source == "epi":                            # the production fit: pulserver epi_nlinv_estimate (EPI_SOBOLEV)
            maps.append(torch.as_tensor(epi.epi_nlinv_estimate(k)).reshape(k.shape))
        elif source == "ecalib":                         # ESPIRiT, one set (diagnostic)
            maps.append(torch.as_tensor(bt.tools.ecalib(k, maps=1, calib_size=cal_lines)).reshape(k.shape))
        elif source == "drawn":                          # every line of the band: coil images over their root sum of squares
            coils = bt.fft(single[:, b], (1, 2), inverse=True, unitary=True)
            maps.append(coils / bt.rss(coils, (0,)).abs().clamp_min(1e-6))
        elif source.startswith("sbref"):                 # the band's SBRef lines (scan lattice, partial Fourier) ...
            kb = torch.zeros(nvc, ny, nx, dtype=torch.complex64)
            kb[:, torch.as_tensor(lines)] = reference[:, b][:, torch.as_tensor(lines)]
            if source != "sbref":                        # ... gaps filled by SPIRiT from the calibration
                acquired = torch.zeros(ny, dtype=torch.bool)
                acquired[torch.as_tensor(lines)] = True
                kb = spirit_filled(kb, acquired, calibration[b], int(os.environ.get("SPIRIT", 50)))
            filled.append(kb)
            coils = bt.fft(kb, (1, 2), inverse=True, unitary=True)
            drawn.append(coils / bt.rss(coils, (0,)).abs().clamp_min(1e-6))
            if source == "sbref_prod":                   # the production path: pulserver full_resolution_maps on the lattice lines
                kl = torch.zeros(nvc, ny, nx, dtype=torch.complex64)
                kl[:, torch.as_tensor(lines)] = reference[:, b][:, torch.as_tensor(lines)]
                kc = torch.zeros(nvc, ny, nx, dtype=torch.complex64)
                kc[:, cal] = calibration[b]
                maps.append(torch.as_tensor(epi.full_resolution_maps(kl, kc, "cpu")).reshape(kl.shape))
            elif source in ("sbref", "sbref_nlinv"):     # nlinv on them (pulserver epi_nlinv_estimate)
                maps.append(nlinv_variant(kb))
            elif source == "sbref_ecal":                 # ESPIRiT on them, MAPOPT crop=C (eigenvalue crop), soft=1 (Soft-SENSE)
                opt = dict(item.split("=") for item in os.environ.get("MAPOPT", "crop=0.8").split(","))
                m = bt.tools.ecalib(kb, maps=1, calib_size=int(opt.get("calib", cal_lines)), crop=float(opt.get("crop", 0.8)),
                                    softsense=opt.get("soft") == "1")
                maps.append(torch.as_tensor(m).reshape(kb.shape))
            else:                                        # sbref_drawn: their coil images over their RSS
                maps.append(drawn[-1])
    maps = torch.stack(maps, 1).to(torch.complex64)                     # (coils, bands, pe, ro)
    crop = os.environ.get("MAPCROP")                    # maps set to zero where the ESPIRiT eigenvalue of the band's filled SBRef is below it
    if crop:
        for b, kb in enumerate(filled):
            _, eig = bt.tools.ecalib(kb, maps=1, calib_size=cal_lines, return_eigenvalues=True)
            eig = torch.as_tensor(eig).reshape(kb.shape[1:]).abs()
            maps[:, b] *= (eig > float(crop)).to(maps.dtype)
        extra_crop = f", maps cropped at eigenvalue {crop}"
    else:
        extra_crop = ""
    if source in ("sbref", "sbref_nlinv", "sbref_prod", "sbref_ecal"):
        maps_render(name, p, slices, torch.stack(drawn, 1), maps, single, out + "_maps.png", os.environ.get("MAPOPT", "production"))
    if true_sens is not None:                           # the compressed sensitivities that made the data, unit RSS
        maps = (true_sens / true_sens.abs().square().sum(0).sqrt().clamp_min(1e-6)).to(torch.complex64)
    print(f"maps {time.time()-t:.0f} s", flush=True)
    full = bt.fft(single, (1,), unitary=True)                           # band axis encoded: partitions, noise-free
    truth = epi.coil_combined(full, maps)
    extra = f", noise {noise:g}, {reps} replica(s), object x{over}{extra_crop}"
    mask = torch.zeros(mb, ny, nx, dtype=torch.bool)
    mask[torch.as_tensor(parts), torch.as_tensor(lines)] = True
    volume = full * mask[None]
    path = os.environ.get("RECON_PATH", "grappa")
    r = EpiRecon(l2=float(os.environ["L2"]) if os.environ.get("L2") else None, iterations=int(os.environ["ITER"]) if os.environ.get("ITER") else None)
    if path == "grappa":                                 # the plugin's own state: slice calibrations and SBRefs per band position
        positions = [float(z) for z in zs]
        epi.plane_positions = lambda *args: positions
        ycal = torch.zeros(ny, dtype=torch.bool); ycal[cal] = True
        ylat = torch.zeros(ny, dtype=torch.bool); ylat[torch.as_tensor(lines)] = True
        r.slice_calibrations = [(0, z, (calibration_k[:, b] * ycal[None, :, None]).numpy()) for b, z in enumerate(positions)]
        r.single_band_kspace = [(epi.SBREF_SET, z, (reference[:, b] * ylat[None, :, None]).numpy()) for b, z in enumerate(positions)]
        unit = types.SimpleNamespace(data=types.SimpleNamespace(reference=None, space=None), counters={"set": 0})
    device = os.environ.get("DEVICE") or None
    gpu = bool(device and device.startswith("cuda"))
    ctx = types.SimpleNamespace(device=device)

    def solve(k):
        if path == "grappa":
            image = epi.coil_combined(r._planes_grappa_filled(k * mask[None], unit, True, device), maps)
        else:
            image = r._solved(k * mask[None], maps, ctx, reference=None)
        if gpu:
            torch.cuda.synchronize()
        return image.cpu()

    if gpu:
        torch.cuda.reset_peak_memory_stats()
    t = time.time()
    still = torch.stack([solve(k) for k in scans(single_clean, 0)])
    production = still[0]
    print(f"production solve {(time.time() - t) / reps:.1f} s x {reps} on {device or 'cpu'}", flush=True)
    if gpu:
        print(f"peak VRAM {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
    if changed is not None:
        moved = torch.stack([solve(k) for k in scans(changed, 1000)])
        expected = epi.coil_combined(bt.fft(compress(changed), (1,), unitary=True), maps) - truth
        response = (moved.abs().mean(0) - still.abs().mean(0)).abs()
        tsnr = still.abs().mean(0) / still.abs().std(0) if reps > 2 else None
        if tsnr is not None:
            inside = truth.abs() > 0.2 * truth.abs().max()
            print(f"median tSNR inside the object {float(tsnr[inside].median()):.1f}", flush=True)
        tmap = None
        if reps > 2:                                     # Welch t of the change, changed against unchanged replicas
            spread = ((moved.abs().var(0) + still.abs().var(0)) / reps).sqrt().clamp_min(1e-12)
            tmap = ((moved.abs().mean(0) - still.abs().mean(0)) / spread).numpy()
        response_render(name, p, slices, expected.abs().numpy(), response.numpy(), disc_coarse(disc, over).numpy(), change,
                        out + "_change.png", source + (" (true maps)" if true_sens is not None else "") + extra,
                        None if tsnr is None else tsnr.numpy(), truth.abs().numpy(), tmap)
    collapsed = full[:, torch.as_tensor(parts), torch.as_tensor(lines)]          # (coils, lines, ro)
    sbref = reference[:, :, torch.as_tensor(lines)].permute(1, 0, 2, 3).contiguous()  # (bands, coils, lines, ro)
    t = time.time()
    if os.environ.get("TEXTBOOK") == "0":
        book = torch.zeros_like(truth.abs())
    else:
        book = textbook(collapsed, lines, parts, sbref, calibration, ny, mb)
    t_book = time.time() - t
    print(f"textbook {t_book:.1f} s", flush=True)
    np.savez_compressed(out + ".npz", truth=truth.numpy(), production=production.numpy(), textbook=book.numpy(), slices=slices, zs=zs)
    render(name, p, group, slices, truth.abs().numpy(), production.abs().numpy(), book.abs().numpy(), out + ".png",
           f"production: {'split-slice + in-plane GRAPPA, coil_combined' if path == 'grappa' else 'linear Tikhonov SENSE l2 %g' % r.l2}, PF lines zero; "
           f"textbook: split-slice GRAPPA (SBRef) + SPIRiT (calibration) + POCS PF + RSS")


def response_render(name, p, slices, expected, response, disc, change, path, source, tsnr=None, truth=None, tmap=None):
    """Expected and recovered change per band on the expected change's peak, and their difference; a ring marks the disc.

    With ``tsnr``, a fourth column holds the tSNR map over the unchanged replicas (whole FOV strip, 0 to its 99th
    percentile inside the object)."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    if p.get("pe", "AP") == "LR":
        expected, response, disc = np.swapaxes(expected, -1, -2), np.swapaxes(response, -1, -2), disc.T
        if tsnr is not None:
            tsnr, truth, tmap = (np.swapaxes(v, -1, -2) for v in (tsnr, truth, tmap))
    row = int(np.round(np.nonzero(disc)[0].mean()))          # strips of the rows around the disc: leakage runs along the PE
    band = slice(max(row - 24, 0), row + 24)
    expected, response, disc = expected[:, band], response[:, band], disc[band]
    s = expected.max()
    rows = [("expected change", expected / s), ("production response", response / s),
            ("|response - expected|", np.abs(response - expected) / s)]
    if tsnr is not None:
        inside = truth > 0.1 * truth.max()
        top = np.quantile(tsnr[inside], 0.99)
        rows.append((f"tSNR (0 to {top:.0f})", np.where(inside, tsnr, 0)[:, band] / top))
        rows.append(("|t| of the change (0 to 6)", np.abs(tmap)[:, band] / 6))
    mb = expected.shape[0]
    fig, ax = plt.subplots(mb, len(rows), figsize=(5.0 * len(rows), 1.9 * mb), squeeze=False)
    for r, (label, vol) in enumerate(rows):
        for b in range(mb):
            ax[b, r].imshow(vol[b], cmap="gray", vmin=0, vmax=1, interpolation="nearest")
            ax[b, r].contour(disc, [0.5], colors="r", linewidths=0.4)
            ax[b, r].set_xticks([]); ax[b, r].set_yticks([])
            if b == 0: ax[b, r].set_title(label, fontsize=9)
            if r == 0: ax[b, r].set_ylabel(f"band {b}\nslice {slices[b]}", fontsize=9)
    fig.suptitle(f"{name}: {100 * change:g} % change in the scan alone (SBRef and calibration unchanged), maps {source}; "
                 f"all panels on the expected change's peak (0 to 1);\n48-row strips across the whole FOV through the disc (anterior up, R left)", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=120); print("wrote", path)


def render(name, p, group, slices, truth, production, book, path, solve):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    if p.get("pe", "AP") == "LR":                         # back to (A-P, L-R): anterior up, patient right on the left
        truth, production, book = (np.swapaxes(v, -1, -2) for v in (truth, production, book))
    s = np.quantile(truth, 0.995)
    rows = [("ideal (every line, every band apart)", truth / s), ("production", production / s),
            ("|production - ideal| x5", np.abs(production - truth) / s * 5), ("textbook", book / s),
            ("|textbook - ideal| x5", np.abs(book - truth) / s * 5)]
    mb = truth.shape[0]
    fig, ax = plt.subplots(len(rows), mb, figsize=(2.9 * mb, 3.0 * len(rows)))
    for r, (label, vol) in enumerate(rows):
        for b in range(mb):
            ax[r, b].imshow(vol[b], cmap="gray", vmin=0, vmax=1, interpolation="nearest")
            ax[r, b].set_xticks([]); ax[r, b].set_yticks([])
            if r == 0: ax[r, b].set_title(f"band {b}: slice {slices[b]}", fontsize=9)
            if b == 0: ax[r, b].set_ylabel(label, fontsize=9)
    ax[0, 0].text(2, 8, "R", color="w"); ax[0, 0].text(truth.shape[2] - 8, 8, "L", color="w")
    fig.suptitle(f"{name}: band group {group}, MB{p['mb']} x R{p['ry']}, PE {p.get('pe', 'AP')}, PF from the sequence lattice, "
                 f"{p['matrix'][0]}x{p['matrix'][1]} at {p['fov'][0] / p['matrix'][0]:.1f} mm, no B0/T2*/fat/motion, noise "
                 f"{os.environ.get('NOISE', '0')}\n{solve}", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=120); print("wrote", path)


if __name__ == "__main__":
    import logging
    logging.basicConfig(format="%(name)s: %(message)s")
    logging.getLogger("pulserver.recon").setLevel(logging.INFO)
    main(*sys.argv[1:4])
