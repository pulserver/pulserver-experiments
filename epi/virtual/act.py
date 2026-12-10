"""Block-design activation for allfx.py: a BOLD-like R2* drop in small cortical grey-matter patches (diagnostic harness).

``ACT=1`` in allfx.py. The patches are spheres of ``ACT_RADIUS_MM`` (default 2.5 mm) centred on cortical grey matter
(``Tissue`` entries whose T1 is BrainWeb's grey-matter T1 at the field); every brain entry of a sphere carries the
change, so a voxel the sphere covers changes by the amplitude. One patch per amplitude of ``ACT_AMPS``
(default 1,2,4,8 %), on the plane through the deep grey nuclei, in the cortex. Each patch is placed so that every
point it aliases onto (``partners``: the in-plane fold of R and, for a multiband group or a CAIPI slab, its lattice
partners in the other bands or partitions) lies on brain with no activation of its own.

During an "on" volume a patch's entries carry a longer ``t2_prime``, so that their signal at the echo time rises by
the amplitude: R2' drops by ln(1 + a) / TE. The relaxation reaches the signal through the
simulator (``pulserver.virtual`` Fourier engine on blochsim's EPG): the scan is played by two players over the same
sequence, motion, field drift, GIRF and coils (``simulate_linear``): the whole head at rest, plus, on the readouts of
the activated volumes, the patches' entries activated minus the same entries at rest (the signal is a sum over
entries). R2' acts on a readout's own echo only (it is the reversible
dephasing of that excitation), so the two players' longitudinal and spin-echo history is the same and the series is
the one a scan with a changing R2' would acquire.

Block design: ``ACT_DROP`` volumes (default 2) left out for the steady state, then ``ACT_BLOCK`` (default 6) off and
``ACT_BLOCK`` on, starting off. Writes OUT_truth.npz: patch centres, radius, amplitudes, the partners of each, every
volume's state.
"""
import os

import numpy as np

#: BrainWeb grey matter T1 at 7 T, Rooney et al. (pulserver.virtual._brainweb T1_FITS): a * B0**b
GM_T1_FIT = (0.857, 0.376)


def caipi(p):
    """(ry, rz, shift, n_z, fov_y mm, fov_z mm or None, band z positions mm or None) of a protocol's lattice."""
    if p["dim"] == 2:
        import pypulseqpp.sequences.sequence.epi2D_sequence as m
        mb = int(p["multiband"])
        pitch = 1e3 * (p["slice_spacing"] + p["slice_thickness"])
        zs = [(i - (p["n_slices"] - 1) / 2) * pitch for i in range(p["n_slices"])]
        return int(p["ry"]), mb, int(m.caipi_shift(int(p["ry"]), mb)) if mb > 1 else 0, mb, 1e3 * p["fov_y"], None, zs
    import pypulseqpp.sequences.sequence.epi3D_sequence as m
    ry, rz = int(p["ry"]), int(p["rz"])
    return ry, rz, int(m.caipi_shift(ry, rz)), int(p["matrix"][0]), float(p["fov"][1]), float(p["fov"][0]), None


def partners(p, point_mm):
    """Physical points (mm) a point aliases onto under the protocol's lattice, the point itself excluded.

    The sampled lattice (lines, partitions) is spanned by (ry, shift) and (0, rz); its aliases lie at partition offsets
    m * Nz / rz and phase-encode offsets (n - shift * m / rz) * FOV_y / ry. Phase encode is physical x (allfx ROTATION);
    a 2D multiband group's partitions are its bands, a slab's its partitions over FOV_z.
    """
    ry, rz, shift, nz, fov_y, fov_z, zs = caipi(p)
    x, y, z = point_mm
    if zs is not None and not os.environ.get("PELR"):    # a 2D protocol phase-encodes along physical y (A-P) unless PELR
        return [(q[1], q[0], q[2]) for q in partners_along(p, (y, x, z), ry, rz, shift, fov_y, fov_z, zs)]
    return partners_along(p, (x, y, z), ry, rz, shift, fov_y, fov_z, zs)


def partners_along(p, point_mm, ry, rz, shift, fov_y, fov_z, zs):
    """``partners`` with the phase encode along the first coordinate of ``point_mm``."""
    x, y, z = point_mm
    out = []
    if zs is not None:
        b0 = int(np.argmin(np.abs(np.asarray(zs) - z)))
    for m in range(rz):
        for n in range(ry):
            if m == 0 and n == 0:
                continue
            dx = (n - shift * m / rz) * fov_y / ry
            px = ((x + dx + fov_y / 2) % fov_y) - fov_y / 2
            if zs is not None:
                pz = zs[(b0 + m) % len(zs)] if len(zs) == rz else z
            else:
                pz = ((z + m * fov_z / rz + fov_z / 2) % fov_z) - fov_z / 2
            out.append((px, y, pz))
    return out


def place(t, p, te_s, plane_z_mm, field_t):
    """Patches on the plane: [(centre mm, amplitude)], their entries' indices, and the GM / brain masks used."""
    from scipy.spatial import cKDTree

    amps = [float(a) / 100 for a in os.environ.get("ACT_AMPS", "1,2,4,8").split(",")]
    radius = float(os.environ.get("ACT_RADIUS_MM", 2.5))
    pos = np.asarray(t.positions) * 1e3
    t1 = np.asarray(t.t1)
    gm_t1 = GM_T1_FIT[0] * field_t ** GM_T1_FIT[1]
    gm = np.abs(t1 - gm_t1) < 0.01 * gm_t1
    wm_like = (t1 > 0.5) & (t1 < 2.5) & (np.asarray(t.density) > 0)                       # grey and white matter
    print(f"ACT: grey matter T1 {gm_t1:.3f} s, {int(gm.sum())} entries; brain {int(wm_like.sum())}", flush=True)
    brain = cKDTree(pos[wm_like])
    on_plane = gm & (np.abs(pos[:, 2] - plane_z_mm) < 0.8)
    centre = pos[wm_like & (np.abs(pos[:, 2] - plane_z_mm) < 0.8)].mean(0)
    rmax = np.percentile(np.hypot(*(pos[on_plane][:, :2] - centre[:2]).T), 99)
    cortical = on_plane & (np.hypot(*(pos[:, :2] - centre[:2]).T) > 0.6 * rmax)
    # the amplitude sweep in one low-field region: posterior (occipital / parietal, +y posterior) cortex whose water
    # precesses within ACT_MAX_HZ (default 60 Hz) of the reference; and one patch at ACT_CHECK (default 4 %) in frontal
    # cortex as a location check (ACT_CHECK=0: none)
    freq = np.asarray(t.frequency, float)
    gm_idx = np.flatnonzero(gm)
    gm_tree = cKDTree(pos[gm_idx])
    check = float(os.environ.get("ACT_CHECK", 4)) / 100
    wanted = [(a, "posterior") for a in amps] + ([(check, "frontal location check")] if check > 0 else [])
    # constraints relaxed step by step until every patch is placed: (field limit Hz, posterior / frontal offset as a
    # fraction of the brain radius, patch spacing mm, partner to partner mm, partner to patch mm)
    # the last two levels let a partner fall outside the brain (a slab's lattice partners reach its edges and the head's
    # outside; leakage is then measured on background): partners must only avoid every patch and each other
    levels = [(60, 0.3, 12, 6, 8, True), (80, 0.2, 10, 5, 7, True), (100, 0.1, 8, 4, 6, True), (150, 0.0, 8, 3, 5, True),
              (100, 0.1, 8, 4, 6, False), (150, 0.0, 8, 3, 5, False)]
    for level, (max_hz, off, spacing, pp, pc, on_brain) in enumerate(levels):
        calm = np.abs(freq) < max_hz
        back = np.flatnonzero(cortical & calm & (pos[:, 1] - centre[1] > off * rmax))
        front = np.flatnonzero(cortical & (pos[:, 1] - centre[1] < -max(off, 0.2) * rmax))
        rng = np.random.default_rng(int(os.environ.get("ACT_SEED", 0)))
        rng.shuffle(back); rng.shuffle(front)
        chosen, taken, labels = [], [], []
        for amp, region in wanted:
            for i in (back if region == "posterior" else front)[:20000]:
                c = pos[i]
                if any(np.linalg.norm(c - q) < spacing for q, _ in chosen):
                    continue
                if region == "posterior" and np.abs(freq[gm_idx[gm_tree.query_ball_point(c, radius)]]).max(initial=0) > max_hz:
                    continue
                parts = partners(p, c)
                ok = (not on_brain) or all(brain.query(np.asarray(q), distance_upper_bound=3.0)[0] < np.inf for q in parts)
                ok = ok and all(np.linalg.norm(np.asarray(q) - s_) > pp for q in parts for s_ in taken)
                ok = ok and all(np.linalg.norm(np.asarray(q) - c2) > pc for q in parts for c2, _ in chosen)
                ok = ok and all(np.linalg.norm(np.asarray(q2) - c) > pc for c2, _ in chosen for q2 in partners(p, c2))
                if not ok:
                    continue
                chosen.append((c, amp)); labels.append(region)
                taken.extend(np.asarray(q) for q in parts)
                break
        if len(chosen) == len(wanted):
            print(f"ACT: placed at constraint level {level}: field < {max_hz} Hz, offset {off} of the brain radius, "
                  f"spacing {spacing} mm, partners {pp} / {pc} mm apart, partners on brain required: {on_brain}", flush=True)
            break
    if len(chosen) < len(wanted):
        raise SystemExit(f"ACT: only {len(chosen)} of {len(wanted)} patches placed")
    place.labels = labels
    # every brain entry of the sphere carries the R2' change (grey and white matter alike), so a voxel the sphere
    # covers changes by the amplitude: a voxel-level BOLD-equivalent change, not one diluted by partial volume
    brain_idx = np.flatnonzero(wm_like)
    members = [np.sort(brain_idx[brain.query_ball_point(c, radius)]) for c, _ in chosen]
    for (c, a), m, label in zip(chosen, members, labels):
        print(f"ACT patch {100 * a:g} % ({label}): centre {np.round(c, 1).tolist()} mm, {m.size} brain entries, partners "
              f"{[np.round(q, 1).tolist() for q in partners(p, c)]}", flush=True)
    return chosen, members, radius


def activated(t, members, chosen, te_s):
    """The tissue with each patch's R2' lowered so its signal at ``te_s`` rises by the patch's amplitude."""
    import dataclasses

    t2p = np.array(t.t2_prime, dtype=np.float64, copy=True)
    for (_, a), m in zip(chosen, members):
        r2p = 1.0 / t2p[m] - np.log1p(a) / te_s
        if np.any(r2p <= 0):
            raise SystemExit("ACT: amplitude too large for the patch's R2'")
        t2p[m] = 1.0 / r2p
    return dataclasses.replace(t, t2_prime=t2p)


def states(seq, frames):
    """Per readout of the sequence: the volume it belongs to (-1 before the scan) and whether that volume is on."""
    from pulserver.virtual._timeline import Timeline

    tl = Timeline(str(seq))
    sub = tl.played["subsequence"][tl.readouts.block]
    img = np.flatnonzero(sub == sub.max())
    per = img.size // frames
    if per * frames != img.size:
        raise SystemExit(f"ACT: {img.size} imaging readouts are not {frames} equal volumes")
    volume = np.full(sub.size, -1)
    volume[img] = np.arange(img.size) // per
    drop, block = int(os.environ.get("ACT_DROP", 2)), int(os.environ.get("ACT_BLOCK", 6))
    on_vol = np.array([v >= drop and ((v - drop) // block) % 2 == 1 for v in range(frames)])
    on = np.where(volume >= 0, on_vol[np.clip(volume, 0, None)], False)
    return tl, volume, on, on_vol


def simulate(seq, rest, active, on, tl, **kw):
    """Every readout in play order, each from the resting or the activated player by ``on``.

    The players run one after the other (resting first), each over the runs of readouts of its state, so only one
    holds the phantom on the device at a time.
    """
    import gc

    from pulserver.virtual._fourier import FourierPlayer

    out = [None] * on.size
    edges = np.flatnonzero(np.diff(on.astype(np.int8))) + 1
    runs = list(zip(np.r_[0, edges], np.r_[edges, on.size]))
    for state, tissue in ((False, rest), (True, active)):
        player = FourierPlayer(seq, tissue, ".pseg", **kw)
        for a, b in runs:
            if bool(on[a]) != state:
                continue
            first, last = int(tl.readouts.block[a]), int(tl.readouts.block[b - 1]) + 1
            got = list(player.readouts(first, last))
            if len(got) != b - a:
                raise SystemExit(f"ACT: readouts {a}:{b} gave {len(got)}")
            out[a:b] = got
        del player
        gc.collect()
        try:
            import torch
            torch.cuda.empty_cache()
        except Exception:
            pass
    return out


def subset(t, index):
    """The tissue of the entries ``index`` only (every per-entry field taken at them)."""
    import dataclasses

    n = len(t.positions)
    return dataclasses.replace(t, **{f.name: np.asarray(getattr(t, f.name))[index] for f in dataclasses.fields(t)
                                     if getattr(t, f.name) is not None and np.ndim(getattr(t, f.name))
                                     and len(getattr(t, f.name)) == n})


def simulate_linear(seq, rest, active, members, on, tl, volume=None, base=None, **kw):
    """Every readout in play order: the resting scan, plus in each "on" volume the change of the patches' signal.

    The simulator's signal is a sum over the phantom's entries, so a scan of the resting tissue plus, on the readouts
    of the activated volumes, (patches activated - patches at rest), both simulated with the patches' entries alone,
    is the scan with the patches activated in those volumes. The whole head is played by one player; the patch
    players hold a few hundred entries.
    """
    from pulserver.virtual._fourier import FourierPlayer

    whole = FourierPlayer(seq, rest, ".pseg", **kw)
    if base is None:
        out = list(whole.readouts(0, whole.blocks))
    else:
        # base volumes (ACT_BASE): the whole head is played up to the end of volume base - 1; every later imaging
        # volume v is a copy of the steady-state base volume drop + (v - drop) % (base - drop), readout for readout,
        # so its motion, physiology and drift states recycle those of the base volumes
        drop = int(os.environ.get("ACT_DROP", 2))
        last = int(np.flatnonzero(volume == base - 1).max())
        if np.any(volume[last + 1:] < 0):
            raise SystemExit("ACT_BASE: readouts outside the imaging volumes after the base volumes")
        out = list(whole.readouts(0, int(tl.readouts.block[last]) + 1))
        if len(out) != last + 1:
            raise SystemExit(f"ACT_BASE: {len(out)} readouts for {last + 1}")
        per = int(np.count_nonzero(volume == 0))
        start = int(np.flatnonzero(volume == 0).min())
        for i in range(last + 1, on.size):
            v, j = int(volume[i]), (i - start) % per
            b = drop + (v - drop) % (base - drop)
            out.append(out[start + b * per + j])
        print(f"ACT_BASE: {base} simulated volumes, {int(volume.max()) + 1 - base} recycled from volumes "
              f"{drop}-{base - 1}", flush=True)
    del whole
    if len(out) != on.size:
        raise SystemExit(f"ACT: {len(out)} readouts for {on.size} in the timeline")
    idx = np.concatenate(members)
    still = FourierPlayer(seq, subset(rest, idx), ".pseg", **kw)
    moved = FourierPlayer(seq, subset(active, idx), ".pseg", **kw)
    edges = np.flatnonzero(np.diff(on.astype(np.int8))) + 1
    if base is not None:
        # with recycled volumes, the patches' change is simulated over the first "on" volume only and added, readout
        # for readout, to every "on" volume (its motion/physiology state is that volume's)
        ro = np.flatnonzero((volume == volume[np.flatnonzero(on)[0]]))
        first, last = int(tl.readouts.block[ro[0]]), int(tl.readouts.block[ro[-1]]) + 1
        delta = [r1 - r0 for r1, r0 in zip(moved.readouts(first, last), still.readouts(first, last))]
        start, per = int(np.flatnonzero(volume == 0).min()), ro.size
        for i in np.flatnonzero(on):
            out[i] = out[i] + delta[(i - start) % per]
        print(f"ACT_BASE: patch change from volume {int(volume[ro[0]])} added to {int(np.count_nonzero(on)) // per} on volumes", flush=True)
        return out
    for a, b in zip(np.r_[0, edges], np.r_[edges, on.size]):
        if not on[a]:
            continue
        first, last = int(tl.readouts.block[a]), int(tl.readouts.block[b - 1]) + 1
        added = 0.0
        for i, (r1, r0) in enumerate(zip(moved.readouts(first, last), still.readouts(first, last))):
            out[a + i] = out[a + i] + (r1 - r0)
            added += float(np.linalg.norm(r1 - r0) ** 2)
        whole_norm = float(np.sqrt(sum(np.linalg.norm(out[j]) ** 2 for j in range(a, b))))
        print(f"ACT: readouts {a}:{b} (volume {a}): patch change |d| {np.sqrt(added):.3e} of |s| {whole_norm:.3e}", flush=True)
    return out


def sim_change(seq, rest, active, members, tl, volume, on_vol, **kw):
    """Each patch's own signal change over its first "on" volume as the simulator plays it: |active| / |rest| - 1 of
    the patch entries alone (an echo train spans echo times around TE, so this is below the nominal amplitude)."""
    from pulserver.virtual._fourier import FourierPlayer

    v = int(np.flatnonzero(on_vol)[0])
    ro = np.flatnonzero(volume == v)
    first, last = int(tl.readouts.block[ro[0]]), int(tl.readouts.block[ro[-1]]) + 1
    out = []
    for m in members:
        r0 = np.concatenate([x.ravel() for x in FourierPlayer(seq, subset(rest, m), ".pseg", **kw).readouts(first, last)])
        r1 = np.concatenate([x.ravel() for x in FourierPlayer(seq, subset(active, m), ".pseg", **kw).readouts(first, last)])
        out.append(float(np.linalg.norm(r1) / np.linalg.norm(r0) - 1))
    return out


def simulate_short(short, rest, active, members, tl_s, volume_s, volume, on_vol, **kw):
    """Every readout of the long scan from a short one of the same chain (``ACT_BASE`` volumes): the prep and the
    short scan's last volume, at rest, played once by the whole-head player; the patches' change (activated - at rest,
    patch entries alone) over that same volume; the long scan's volume v is the last volume, plus the change where v
    is on. Readouts in the long scan's play order (``volume``: its readouts' volumes, -1 for the prep)."""
    from pulserver.virtual._fourier import FourierPlayer

    last_v = int(volume_s.max())
    ro = np.flatnonzero(volume_s == last_v)
    first, last = int(tl_s.readouts.block[ro[0]]), int(tl_s.readouts.block[ro[-1]]) + 1
    whole = FourierPlayer(short, rest, ".pseg", **kw)
    played = list(whole.readouts(0, last))
    del whole
    prep = int(np.flatnonzero(volume_s == 0).min())
    if np.flatnonzero(volume == 0).min() != prep:
        raise SystemExit("ACT_BASE: the short and long scans' preps differ")
    base = played[ro[0]:ro[-1] + 1]
    idx = np.concatenate(members)
    still = FourierPlayer(short, subset(rest, idx), ".pseg", **kw)
    moved = FourierPlayer(short, subset(active, idx), ".pseg", **kw)
    delta = [r1 - r0 for r1, r0 in zip(moved.readouts(first, last), still.readouts(first, last))]
    out = played[:prep]
    for v in range(int(volume.max()) + 1):
        out += [b + d for b, d in zip(base, delta)] if on_vol[v] else list(base)
    if len(out) != volume.size:
        raise SystemExit(f"ACT_BASE: {len(out)} readouts for {volume.size}")
    print(f"ACT_BASE: prep + volume {last_v} of a {last_v + 1}-volume scan played; {int(volume.max()) + 1} volumes "
          f"built from it, the patch change added to {int(on_vol.sum())}", flush=True)
    return out
