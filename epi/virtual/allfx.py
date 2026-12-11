"""All-effects 7 T EPI virtual scan of one protocol, and its fully sampled GRE ideal, each reconstructed by the production plugin.

python allfx.py PROTOCOL OUT          PROTOCOL in hcp, caipi2mm, lam3d, col32; ARM=epi (default) | gre

The chain (pypulseqpp ``epi2D_sequence`` / ``epi3D_sequence`` with their FLEET calibration, field pair and reference) is
played on BrainWeb at 7 T by pulserver's virtual scanner (blochsim spin physics, bartorch transforms) and reconstructed
from the raw MRD by ``pulserver.recon.handlers.epi.EpiRecon`` at its defaults. Every effect is on at once:

- field: BrainWeb's susceptibility field with synthetic air cavities, second-order shimmed (``shim.py``);
- fat: BrainWeb's multi-peak fat, suppressed by the sequence (2D fat saturation, 3D spatial-spectral excitation);
- gradients: a per-axis delay and first-order low pass (``GIRF`` "dx,dy,dz:tau" us, default 2,3,4:8);
- transmit: the 7 T B1+ map ``TXMAP`` (a ``virtual.Coil`` transmit model file), when given;
- receive: the 32-loop helmet, with thermal noise correlated between channels by the array's own loading
  (``virtual.ReceiveNoise.of_tissue``); its standard deviation puts the peak of a fully sampled image at ``SNR``
  (default 30) times the noise, ``std = max|k| / (sqrt(N) SNR)`` with ``N`` the voxels of the protocol's grid;
- motion: a drift along z and a nod about x (``MOTION`` "mm/min:deg:s", default 1:0.3:4) from the first imaging
  excitation on (``harness.subject_motion``);
- physiology: respiratory and cardiac field offsets (``PHYSIO`` "a_resp,a_card" Hz, default 4,1; periods 4 s, 1 s).

Leave-one-out switches (each drops one effect; the GRE ideal follows the field switches): ``NOMOTION``, ``NOPHYSIO``,
``NOGIRF``, ``NOFAT`` (scalp fat removed, as in the ideal), ``PLAINFIELD`` (BrainWeb's own susceptibility field,
no cavities, no shim); ``ONLYNOISE`` turns every effect off but the noise (no field, fat, B1+ map, gradient
errors, motion or physiology); ``NONOISE`` leaves the noise out; ``NOTX`` the B1+ map. ``SEPAIR`` (0/1) picks the 3D
field pair's echo (gradient/spin); ``FLEET_TE`` plays the FLEET calibration at that echo time (s), ``RY`` and ``SHOTS`` override a 3D slab's in-plane
acceleration and shots; ``NACSY`` sets the 3D EPI's calibration lines along the phase encode (``n_acs_y``); ``NOFIELD`` drops the susceptibility field only; ``DESIGNONLY`` stops after printing the EPI's TE and TR; ``SPSP_TBW`` and ``SLABCOV`` override the spsp subpulses' spatial time-bandwidth product and the 3D slab
coverage (harness only); ``TISSUEZ`` (mm) keeps the tissue of a slab of that extent whatever the encoded one; ``ZOS`` the 3D EPI's ``z_oversampling`` (partitions encoded beyond the slab); ``FOVZ``, ``NZ`` and ``RZ`` override a 3D slab's extent (mm), partitions and
partition undersampling.

col32 is reconstructed with the shot-pose fit off (``EpiRecon(shot_motion=False)``); every other protocol at the
plugin's defaults.

ARM=gre plays a fully sampled Cartesian GRE (``gre2D_sequence`` / ``gre3D_sequence``) of the same grid at the EPI's
echo time on the same head and field, without fat, gradient errors, motion, physiology or noise, reconstructed by
``pics.PicsRecon``: the ideal the EPI is shown against (intravoxel dephasing kept, no EPI distortion).

The head is centred in A-P (``HEAD_AP`` mm, BrainWeb frame); the 2D band group's middle slice and the thin 3D slabs
sit on the deep grey nuclei (``DGN_Z`` mm), the whole-brain 3D slab on ``SLAB_Z``. Phase encoding is L-R. The run is
refused when the head comes within ``FOV_MARGIN`` mm of an in-plane FOV edge.

Writes OUT.npz: images as the plugin emitted them, with each image's position and directions, and the recon stats.
"""
import dataclasses
import json
import logging
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
os.environ.setdefault("FIELD", "7.0")
import harness as H  # noqa: E402
import ismrmrd  # noqa: E402
from pulserver import virtual  # noqa: E402

if os.environ.get("OVERLAY_FOURIER"):
    # a pulserver PR's own _physiological (read from its _fourier.py) run in the installed module, for testing the PR
    import pulserver.virtual._fourier as _fourier  # noqa: E402
    _src = open(os.environ["OVERLAY_FOURIER"]).read()
    _a = _src.index("\ndef _physiological(")
    _b = _src.index("\ndef ", _a + 1)
    exec(_src[_a:_b], vars(_fourier))
    print("overlay: _physiological from", os.environ["OVERLAY_FOURIER"], flush=True)
from pypulseqpp import sequences  # noqa: E402

if os.environ.get("CAIPI"):
    # CAIPI: the 2D multiband blipped-CAIPI shift, in band partitions per ry lines (pypulseqpp caipi_shift), in place of
    # the rule's choice; the band of line l is (mb // 2 + shift * l / ry) % mb, an in-plane alias shift of shift / mb FOV
    import pypulseqpp.sequences.sequence.epi2D_sequence as _epi2d
    _epi2d.caipi_shift = lambda ry, rz: int(os.environ["CAIPI"])
    print("CAIPI shift", os.environ["CAIPI"], flush=True)

if os.environ.get("FLEET_TE"):
    # harness-only: the FLEET calibration train at a given echo time (s) instead of its shortest; the body is
    # pypulseqpp 0.0.94's fleet_train with only ``te`` changed
    import numpy as _np  # noqa: E402

    import pypulseqpp.sequences.sequence.epi3D_sequence as _e3  # noqa: E402

    def _fleet_train_at_te(system, rf, gz, epi, lines, shots, **arguments):
        n_y = arguments["matrix"][1]
        common = dict(arguments,
                      order=_np.column_stack((_np.arange(len(lines) // shots) * shots, _np.zeros(len(lines) // shots))),
                      te_line=(n_y // 2 - lines[0]) / shots, echo_shifts=shots, blip_span=epi.blip_span)
        train = sequences.EpiReadout3D(system, rf, gz, **dict(common, te=float(os.environ["FLEET_TE"])))
        if abs(train.esp - epi.esp) > 1e-9:
            raise ValueError("the FLEET calibration's echo spacing differs from the imaging's")
        return train
    _e3.fleet_train = _fleet_train_at_te
    print("FLEET calibration at TE", os.environ["FLEET_TE"], "s", flush=True)

if os.environ.get("SPSP_TBW") or os.environ.get("SLABCOV"):
    # harness-only excitation overrides (diagnostics): the spsp subpulses' spatial time-bandwidth product, and the
    # 3D EPI's slab coverage (excited thickness over fov_z)
    import functools  # noqa: E402

    import pypulseqpp.sequences.excitation._choose as _choose  # noqa: E402
    import pypulseqpp.sequences.sequence.epi3D_sequence as _epi3d  # noqa: E402
    if os.environ.get("SPSP_TBW"):
        _choose.SpspExcitation = functools.partial(_choose.SpspExcitation,
                                                   spatial_time_bw_product=float(os.environ["SPSP_TBW"]))
    if os.environ.get("SLABCOV"):
        _epi3d.SLAB_COVERAGE = float(os.environ["SLABCOV"])
    print("excitation overrides: SPSP_TBW", os.environ.get("SPSP_TBW"), "SLABCOV", os.environ.get("SLABCOV"), flush=True)

FOV_MARGIN = float(os.environ.get("FOV_MARGIN", 14.0))   # 14 mm: the inferior head (face, A-P) sits 14.8 mm from lam3d's 248 mm read FOV edge
HEAD_AP = float(os.environ.get("HEAD_AP", 17.0))     # mm, BrainWeb A-P of the head's middle
DGN_Z = float(os.environ.get("DGN_Z", 5.0))          # mm, BrainWeb z through the deep grey nuclei
#: HCP 2D band pitch: MB4 x R2 over 84 contiguous 1.6 mm slices is 21 band groups, bands 21 x 1.6 = 33.6 mm apart
#: (Matteo, 10 Dec 2026: MB4 in place of MB5, whose band separation at 12 virtual channels left a deep-grey residue).
#: The simulation plays one band group; MB5 as before: MB=5 NSLICES=5 PITCH_MM=27.2 CENTRE_Z=5 TR=1.0.
PITCH = 33.6e-3
#: logical read -> physical y (A-P), phase -> physical -x (R-L): phase encoding L-R (the 3D protocols; 2D with PELR=1)
ROTATION = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])

PROTOCOLS = {
    # flips: the Ernst angle for grey matter at 7 T (T1 1.781 s, act.GM_T1_FIT) at each protocol's time between
    # excitations of the same magnetisation (Matteo, 11 Dec 2026): HCP 62 (TR 1.37 s), lam2d 75 (2.4 s), col2d 79 (3.0 s),
    # 3D 2 mm 13.5 (49.5 ms), lam3d 18 (91.6 ms), col32 16 (67.6 ms)
    # 2D HCP-style: 1.6 mm, MB4 x R2, PF 7/8, one band group of 4 slices 33.6 mm apart (84-slice whole brain, 21 groups,
    # TR 1.37 s: the shortest the whole 84-slice A-P stack takes with CHESS, 11 Dec 2026), its second band
    # from the top on the deep grey nuclei
    "hcp": dict(dim=2, fov_x=249.6e-3, fov_y=217.6e-3, n_x=156, n_y=136, n_slices=4, slice_thickness=1.6e-3,
                slice_spacing=PITCH - 1.6e-3, multiband=4, ry=2, partial_fourier_y=7 / 8, flip_angle_deg=62.0,
                tr=1.37, readout_bandwidth_hz=1.4e6, centre_z=DGN_Z - 0.5e3 * PITCH),
    # 2D laminar (Moerel et al. 2018 NeuroImage; Gau et al. 2020 eLife): 0.8 mm isotropic GE-EPI, R4 x MB2, PF 6/8 at the
    # shortest TE (29.5 ms), flip 75 (Ernst at TR 2.4 s, Matteo 11 Dec 2026), volume TR 2.4 s (R3 x MB2 at PF 5/8 rippled under the field,
    # lam2d_pfdiag_dgn.png); 40 contiguous 0.8 mm slices over lam3d's 32 mm slab (20 band groups), one band group of
    # 2 slices 16 mm apart simulated, the second on the deep grey nuclei; phase encoding L-R as lam3d
    "lam2d": dict(dim=2, fov_x=248e-3, fov_y=216e-3, n_x=310, n_y=270, n_slices=2, slice_thickness=0.8e-3,
                  slice_spacing=16e-3 - 0.8e-3, multiband=2, ry=4, partial_fourier_y=6 / 8, flip_angle_deg=75.0,
                  tr=2.4, readout_bandwidth_hz=1.4e6, centre_z=DGN_Z - 8.0, pe="LR",
                  gre_ro=2.0),   # 310 read samples break the ADC sample divisor (as lam3d): GRE oversampled 2x
    # 2D columnar (col2d.md: Feinberg et al. 2018 NeuroImage, Zhang et al. 2010 Exp Brain Res): 0.5 mm in-plane, 1 mm
    # slices, MB2, PF 5/8 (Feinberg), flip 67, volume TR 3 s, shortest TE; 30 contiguous 1 mm slices over 30 mm (15
    # band groups), one band group of 2 slices 15 mm apart simulated; whole-head FOV (head coil) as col32, so R4
    # single shot (col32's in-plane R) in place of Feinberg's R2 over an 80 mm surface-coil FOV; phase encoding L-R
    "col2d": dict(dim=2, fov_x=248e-3, fov_y=216e-3, n_x=496, n_y=432, n_slices=2, slice_thickness=1.0e-3,
                  slice_spacing=15e-3 - 1.0e-3, multiband=2, ry=4, partial_fourier_y=5 / 8, flip_angle_deg=79.0,
                  tr=3.0, readout_bandwidth_hz=1.4e6, centre_z=DGN_Z - 7.5, pe="LR"),   # slice 2 on the deep grey nuclei
    # 2D columnar as Feinberg et al. 2018 (NeuroImage 164:155): 0.5 mm in plane over a reduced 90 x 80 mm FOV, phase
    # encode A-P over 80 mm, 180 x 160, R2 x MB2, PF 5/8, flip 67 (Ernst at TR 3 s), 1 mm slices; received on the 8 most
    # posterior HELMET loops (CHANNELS, a surface-coil stand-in); the FOV is centred at the isocentre, so the head folds
    # into it along A-P (an off-centre FOV is the same k-space with the image shifted circularly)
    "col2dfz": dict(dim=2, fov_x=80e-3, fov_y=90e-3, n_x=160, n_y=180, n_slices=2, slice_thickness=1.0e-3,
                    slice_spacing=15e-3 - 1.0e-3, multiband=2, ry=2, partial_fourier_y=5 / 8, flip_angle_deg=67.0,
                    tr=3.0, readout_bandwidth_hz=1.4e6, centre_z=DGN_Z - 7.5),
    # 3D (cheap3d geometry): fov (z, pe, ro) mm, matrix (z, pe, ro)
    "caipi2mm": dict(dim=3, fov=(180, 256, 256), matrix=(90, 128, 128), ry=2, rz=4, pf=1.0, shots=1, te=0.027,
                     flip=13.5, centre_z=float(os.environ.get("SLAB_Z", 18.0))),
    # lam3d: TE 28 ms (cheap3d) is shorter than its single-shot train allows at 500 kHz (35.4 ms): the shortest TE
    "lam3d": dict(dim=3, fov=(32, 216, 248), matrix=(40, 270, 310), ry=3, rz=2, pf=0.75, shots=1, te=None,
                  flip=18.0, centre_z=DGN_Z, gre_ro=2.0),   # 310 read samples break the ADC sample divisor: GRE oversampled 2x
    "col32": dict(dim=3, fov=(25.6, 216, 248), matrix=(32, 432, 496), ry=4, rz=2, pf=0.75, shots=3, te=0.028,
                  flip=16.0, centre_z=DGN_Z, shot_motion=False),
}


def pe_ap():
    """Whether a 2D protocol phase-encodes A-P: the default (Matteo, 10 Dec 2026, as the 7T HCP protocol); PELR=1 for L-R."""
    return not os.environ.get("PELR")


def epi_chain(p):
    if p["dim"] == 2:
        keys = ("fov_x", "fov_y", "n_x", "n_y", "n_slices", "slice_thickness", "slice_spacing", "multiband", "ry",
                "partial_fourier_y", "flip_angle_deg", "tr", "readout_bandwidth_hz")
        # 2D fat suppression: CHESS (fat saturation, CHESS_PPM its passband in ppm), the 2D default (Matteo, 10 Dec 2026:
        # shared SPAIR leaves up to half the fat at the ends of a sharing packet, fatnull.py); FATSHARE=k (or
        # SPAIR_SHOTS=k) for shared SPAIR with k shots per inversion
        if os.environ.get("FATSHARE") or os.environ.get("SPAIR_SHOTS"):
            fat = dict(fat_saturation=False, fat_inversion=True,
                       fat_inversion_shots=int(os.environ.get("FATSHARE") or os.environ["SPAIR_SHOTS"]))
        else:
            fat = dict(fat_saturation=True)
            if os.environ.get("CHESS_PPM"):
                fat["fat_saturation_bandwidth_ppm"] = float(os.environ["CHESS_PPM"])
        return sequences.epi2D_sequence(H.SYSTEM, n_frames=int(os.environ.get("NFRAMES", 1)), **fat, **{k: p[k] for k in keys},
                                        **({"te": p["te"]} if p.get("te") else {}),
                                        **({"n_shots": int(os.environ["SHOTS2D"])} if os.environ.get("SHOTS2D") else {}))   # SHOTS2D: segmented 2D train
    fz, fy, fx = (1e-3 * v for v in p["fov"])
    nz, ny, nx = p["matrix"]
    return sequences.epi3D_sequence(H.SYSTEM, fov_x=fx, fov_y=fy, fov_z=fz, n_x=nx, n_y=ny, n_z=nz, ry=p["ry"],
                                    rz=p["rz"], partial_fourier_y=float(os.environ.get("PF", p["pf"])), n_shots=p["shots"], te=None if os.environ.get("TEMIN") else p["te"],
                                    flip_angle_deg=p["flip"], excitation="spsp", n_frames=int(os.environ.get("NFRAMES", 1)),
                                    **({"z_oversampling": float(os.environ["ZOS"])} if os.environ.get("ZOS") else {}),
                                    **({"n_acs_y": int(os.environ["NACSY"])} if os.environ.get("NACSY") else {}),
                                    **({"field_pair_spin_echo": os.environ["SEPAIR"] == "1"} if os.environ.get("SEPAIR") else {}))


def epi_te(chain):
    """Echo time of the imaging file of a chain (its ``TE`` definition, s)."""
    return float(np.atleast_1d(chain[-1].get_definition("TE"))[0])


def excitation_tr(chain):
    """Mean time between the excitations of a chain's imaging file (s): what sets its T1 weighting."""
    seq = chain[-1]
    rf = sum(1 for b in range(1, len(seq.block_events) + 1) if seq.get_block(b).rf is not None)
    return float(seq.duration()[0]) / max(rf, 1)


def gre_chain(p, te, epi):
    """The fully sampled GRE ideal at the EPI's echo time, flip and T1 weighting (2D: its volume TR, every slice
    excited once per TR; 3D: its time between excitations), dummies to the steady state."""
    if p["dim"] == 2:
        return [sequences.gre2D_sequence(
            H.SYSTEM, fov_x=p["fov_x"], fov_y=p["fov_y"], n_x=p["n_x"], n_y=p["n_y"], n_slices=p["n_slices"],
            slice_thickness=p["slice_thickness"], slice_spacing=p["slice_spacing"], flip_angle_deg=p["flip_angle_deg"],
            te=te, tr=p["tr"], readout_oversampling=p.get("gre_ro", 1.0), readout_bandwidth_hz=float(os.environ.get("GRE_BW", 5.0e5)))]
    fz, fy, fx = (1e-3 * v for v in p["fov"])
    nz, ny, nx = p["matrix"]
    tr = excitation_tr(epi)
    print(f"GRE TR {tr * 1e3:.2f} ms (the EPI's time between excitations)", flush=True)
    return [sequences.gre3D_sequence(H.SYSTEM, fov_x=fx, fov_y=fy, fov_z=fz, n_x=nx, n_y=ny, n_z=nz,
                                     flip_angle_deg=p["flip"], te=te, tr=tr, readout_oversampling=p.get("gre_ro", 1.0),
                                     elliptical_sampling=False, excitation="slab",
                                     readout_bandwidth_hz=float(os.environ.get("GRE_BW", 5.0e5)))]


def slice_positions(p):
    """Physical z (m) of each 2D slice, or the 3D slab's extent, relative to the isocentre."""
    if p["dim"] == 2:
        pitch = p["slice_spacing"] + p["slice_thickness"]
        return [(i - (p["n_slices"] - 1) / 2) * pitch for i in range(p["n_slices"])]
    half = 0.5e-3 * p["fov"][0]
    return [-half, half]


def on(effect):
    """Whether an effect is played: not when its leave-one-out switch, or ONLYNOISE, is set."""
    return not (os.environ.get(f"NO{effect}") or os.environ.get("ONLYNOISE"))


def tissue(p, gre):
    from shim import shimmed, with_cavities
    tx = Path(os.environ["TXMAP"]) if os.environ.get("TXMAP") and not (os.environ.get("ONLYNOISE") or os.environ.get("NOTX")) else None
    head = virtual.Coil("head", transmit_model=tx, receive_model=("HELMET", int(os.environ.get("HEADCOIL", 32))))
    fat = not gre and on("FAT")
    field = not (os.environ.get("ONLYNOISE") or os.environ.get("NOFIELD"))   # NOFIELD: no susceptibility field, every other effect on
    cls = virtual.BrainWeb if os.environ.get("PLAINFIELD") or not field else shimmed(with_cavities(virtual.BrainWeb))
    bw = cls(susceptibility=field, **({"fat_peaks": virtual.BrainWeb.FAT_PEAKS} if fat else {}))
    shift = np.array([0.0, -HEAD_AP * 1e-3, -p["centre_z"] * 1e-3])
    zs = slice_positions(p)
    if p["dim"] == 2 and os.environ.get("KEEPZ"):
        # KEEPZ: offsets (mm) from the deep grey nuclei of the only slices whose tissue is kept (one band group of a
        # whole-coverage 2D stack: every other slice is played on no tissue)
        want = [allfx_dgn - p["centre_z"] + float(v) for v in os.environ["KEEPZ"].split(",")] if (allfx_dgn := DGN_Z) else []
        zs = [z for z in zs if min(abs(1e3 * z - w) for w in want) < 0.2]
        print(f"KEEPZ: tissue kept on {len(zs)} slices", flush=True)
    if p["dim"] == 2:
        half = 0.5 * p["slice_thickness"] + float(os.environ.get("SLAB_PAD", 1.0e-3))
        near = lambda q, f: np.min(np.abs((q[:, 2:3] + shift[2]) - np.asarray(zs)[None, :]), axis=1) <= half  # noqa: E731
        spacing = float(os.environ.get("BWSP", 1e-3))
    else:
        pad = float(os.environ.get("SLAB_PAD", 4.0e-3))   # beyond the slab: what its excitation profile still reaches
        half = 0.5e-3 * float(os.environ["TISSUEZ"]) if os.environ.get("TISSUEZ") else zs[1]   # TISSUEZ: slab (mm) whose tissue is kept
        near = lambda q, f: np.abs(q[:, 2] + shift[2]) <= half + pad  # noqa: E731
        pitch = min(p["fov"][1] / p["matrix"][1], p["fov"][2] / p["matrix"][2]) * 1e-3
        spacing = float(os.environ.get("BWSP", 1e-3 if pitch >= 1e-3 else 5e-4))
    t = bw.tissue(spacing, field_t=H.FIELD, coil=head, region=near)
    t = dataclasses.replace(t, positions=t.positions + shift)
    if os.environ.get("CUT_AP_MIN_MM"):                 # CUT_AP_MIN_MM: tissue at scanner A-P below this (mm; +y posterior) removed, field kept as computed on the whole head
        keep = np.asarray(t.positions)[:, 1] * 1e3 >= float(os.environ["CUT_AP_MIN_MM"])
        t = dataclasses.replace(t, **{f.name: np.asarray(getattr(t, f.name))[keep] for f in dataclasses.fields(t)
                                      if np.ndim(getattr(t, f.name)) and len(getattr(t, f.name)) == len(keep)})
        print(f"CUT_AP_MIN_MM {os.environ['CUT_AP_MIN_MM']}: {int(keep.sum())} of {len(keep)} entries kept", flush=True)
    if not fat:                                          # the scalp fat removed (its entries precess near -3.4 ppm)
        keep = np.asarray(t.frequency) > -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
        t = dataclasses.replace(t, **{f.name: np.asarray(getattr(t, f.name))[keep] for f in dataclasses.fields(t)
                                      if np.ndim(getattr(t, f.name)) and len(getattr(t, f.name)) == len(keep)})
    if os.environ.get("NOWATER") and fat:               # NOWATER: the fat entries alone (water removed), with every effect
        keep = np.asarray(t.frequency) < -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
        t = dataclasses.replace(t, **{f.name: np.asarray(getattr(t, f.name))[keep] for f in dataclasses.fields(t)
                                      if np.ndim(getattr(t, f.name)) and len(getattr(t, f.name)) == len(keep)})
        print(f"NOWATER: {int(keep.sum())} fat entries kept", flush=True)
    if os.environ.get("LOWSIG_HZ"):
        # LOWSIG_HZ: a phantom fix, not a recon mask: water entries precessing above this many Hz (the ethmoid / frontal
        # midline next to the sinus air, air cells and thin mucosa in a real head) carry no proton density
        f = np.asarray(t.frequency, float)
        water = f > -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
        hot = water & (f > float(os.environ["LOWSIG_HZ"]))
        rho = np.abs(np.asarray(t.density, float))
        print(f"LOWSIG: {int(hot.sum())} water entries above {os.environ['LOWSIG_HZ']} Hz carry "
              f"{100 * rho[hot].sum() / rho[water].sum():.2f} % of the water signal of the simulated region; zeroed", flush=True)
        if p["dim"] == 2:
            pos = np.asarray(t.positions) * 1e3
            for z_ in slice_positions(p):
                in_slice = water & (np.abs(pos[:, 2] - 1e3 * z_) <= 0.5e3 * p["slice_thickness"])
                print(f"LOWSIG slice {1e3 * z_:+.1f} mm: {100 * rho[in_slice & hot].sum() / max(rho[in_slice].sum(), 1e-30):.2f} % of its "
                      f"water signal above {os.environ['LOWSIG_HZ']} Hz", flush=True)
        dens = np.array(t.density, copy=True)
        dens[hot] = 0
        t = dataclasses.replace(t, density=dens)
    return t


def fov_guard(p, t):
    if os.environ.get("FOVGUARD") == "0":               # FOVGUARD=0: a reduced FOV the head folds into, on purpose
        print("FOV guard off", flush=True)
        return
    q = np.asarray(t.positions) * 1e3
    rho = np.abs(np.asarray(t.density)).reshape(len(q), -1)[:, 0]
    held = q[rho > 0.02 * rho.max()]
    if p["dim"] == 2:
        pe, ro = p["fov_y"] * 1e3, p["fov_x"] * 1e3
        if pe_ap():                                     # phase encoding A-P: the L-R extent is the readout's
            pe, ro = ro, pe
    else:
        pe, ro = p["fov"][1], p["fov"][2]
    for axis, name, fov in ((0, "L-R", pe), (1, "A-P", ro)):
        low, high = held[:, axis].min() + fov / 2, fov / 2 - held[:, axis].max()
        print(f"FOV margin {name}: {low:.1f} / {high:.1f} mm", flush=True)
        if min(low, high) < FOV_MARGIN:
            raise SystemExit(f"FOV guard: the head comes within {min(low, high):.1f} mm of the {name} FOV edge")


def grid_voxels(p):
    return p["n_x"] * p["n_y"] if p["dim"] == 2 else int(np.prod(p["matrix"]))


def main(name, out):
    p = dict(PROTOCOLS[name])
    if p.get("pe") == "LR":                              # a 2D protocol defined with L-R phase encoding (lam2d, col2d)
        os.environ["PELR"] = "1"
    # 3D geometry overrides (diagnostics): FOVZ (mm) and NZ (partitions) of the slab, RZ the partition undersampling
    if p["dim"] == 3 and os.environ.get("FOVZ"):
        p["fov"] = (float(os.environ["FOVZ"]), *p["fov"][1:])
    if p["dim"] == 3 and os.environ.get("MATRIX"):      # MATRIX: "nz,ny,nx" of the 3D protocol (small profiling cases)
        p["matrix"] = tuple(int(v) for v in os.environ["MATRIX"].split(","))
    if p["dim"] == 3 and os.environ.get("NZ"):
        p["matrix"] = (int(os.environ["NZ"]), *p["matrix"][1:])
    if p["dim"] == 3 and os.environ.get("RZ"):
        p["rz"] = int(os.environ["RZ"])
    if p["dim"] == 3 and os.environ.get("RY"):          # RY, SHOTS: in-plane acceleration and shots (oracle calibration)
        p["ry"] = int(os.environ["RY"])
    if p["dim"] == 3 and os.environ.get("SHOTS"):
        p["shots"] = int(os.environ["SHOTS"])
    if p["dim"] == 2 and pe_ap():
        # phase encoding A-P (HCP 7T: AP/PA; the default, PELR=1 for L-R) on the same physical grid: readout L-R over the L-R extent, phase
        # encode A-P over the A-P extent; logical read -> physical x, phase -> physical y
        global ROTATION
        p["fov_x"], p["fov_y"], p["n_x"], p["n_y"] = p["fov_y"], p["fov_x"], p["n_y"], p["n_x"]
        ROTATION = np.diag([-1.0, -1.0, 1.0]) if os.environ.get("PEPA") else np.eye(3)   # PEPA: 180 degrees about z, a proper rotation
        print("PEAP: phase encoding " + ("P-A (phase encode and readout along -y, -x: blips reversed)" if os.environ.get("PEPA") else "A-P"), flush=True)
    if p["dim"] == 2 and os.environ.get("MB"):          # MB: the 2D protocol's multiband factor (1: the same slices single-band)
        p["multiband"] = int(os.environ["MB"])
    if p["dim"] == 3 and os.environ.get("CENTRE_Z"):    # CENTRE_Z: the 3D slab's centre (BrainWeb z, mm), repositioned
        p["centre_z"] = float(os.environ["CENTRE_Z"])
    if p["dim"] == 2 and os.environ.get("CENTRE_Z"):    # CENTRE_Z: the 2D band group's centre (BrainWeb z, mm)
        p["centre_z"] = float(os.environ["CENTRE_Z"])
    if p["dim"] == 2 and os.environ.get("NSLICES"):     # NSLICES, PITCH_MM: the 2D slices and their centre-to-centre pitch
        p["n_slices"] = int(os.environ["NSLICES"])
    if p["dim"] == 2 and os.environ.get("PITCH_MM"):
        p["slice_spacing"] = 1e-3 * float(os.environ["PITCH_MM"]) - p["slice_thickness"]
    if p["dim"] == 2 and os.environ.get("TR"):          # TR: the 2D volume TR (s); "min" for the shortest the train allows
        p["tr"] = None if os.environ["TR"] == "min" else float(os.environ["TR"])
    if p["dim"] == 2 and os.environ.get("NX2D"):        # NX2D: the 2D read matrix (fov_x kept; before the A-P swap)
        p["n_x"] = int(os.environ["NX2D"])
    if p["dim"] == 2 and os.environ.get("FLIP2D"):      # FLIP2D: the 2D flip angle (degrees), EPI and its GRE ideal
        p["flip_angle_deg"] = float(os.environ["FLIP2D"])
    if p["dim"] == 2 and os.environ.get("GRESPOIL"):    # GRESPOIL: the 2D GRE ideal's readout spoiling (cycles per voxel)
        import pypulseqpp.sequences.sequence.gre2D_sequence as _gre2d
        _gre2d.SPOILING_CYCLES = float(os.environ["GRESPOIL"])
    if p["dim"] == 2 and os.environ.get("TE2D"):        # TE2D: the 2D echo time (s), "min" for the shortest the train allows
        p["te"] = None if os.environ["TE2D"] == "min" else float(os.environ["TE2D"])
    if p["dim"] == 2 and os.environ.get("RY2D"):        # RY2D: the 2D protocol's in-plane acceleration
        p["ry"] = int(os.environ["RY2D"])
    if p["dim"] == 2 and os.environ.get("PF"):          # PF: the 2D protocol's partial Fourier along PE (1: full k-space)
        p["partial_fourier_y"] = float(os.environ["PF"])
    gre = os.environ.get("ARM", "epi") == "gre"
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    epi = epi_chain(p)
    te = float(os.environ.get("GRE_TE", epi_te(epi)))
    print(f"EPI TE {epi_te(epi) * 1e3:.2f} ms", flush=True)
    if not gre:
        print(f"EPI volume TR {float(epi[-1].duration()[0]) * 1e3:.1f} ms, time between excitations "
              f"{excitation_tr(epi) * 1e3:.2f} ms", flush=True)
    if os.environ.get("DESIGNONLY"):
        sys.exit(0)                                      # timing only: no phantom, no simulation
    seqs = gre_chain(p, te, epi) if gre else epi
    t = tissue(p, gre)
    if os.environ.get("FIELDCAP"):                      # FIELDCAP (Hz): the susceptibility field clipped to +-FIELDCAP (fat keeps its shift)
        import dataclasses
        cap = float(os.environ["FIELDCAP"])
        f = np.asarray(t.frequency, float)
        cs = -3.45e-6 * H.SYSTEM.gamma * H.FIELD
        fat_e = f < 0.5 * cs
        t = dataclasses.replace(t, frequency=np.where(fat_e, cs + np.clip(f - cs, -cap, cap), np.clip(f, -cap, cap)).astype(np.asarray(t.frequency).dtype))
        print(f"FIELDCAP {cap} Hz: susceptibility field clipped", flush=True)
    if os.environ.get("FIELDSCALE"):                    # FIELDSCALE: the susceptibility field scaled (fat keeps its chemical shift)
        import dataclasses
        k = float(os.environ["FIELDSCALE"])
        f = np.asarray(t.frequency, float)
        cs = -3.45e-6 * H.SYSTEM.gamma * H.FIELD
        fat_e = f < 0.5 * cs
        t = dataclasses.replace(t, frequency=np.where(fat_e, cs + k * (f - cs), k * f).astype(np.asarray(t.frequency).dtype))
        print(f"FIELDSCALE {k}: susceptibility field scaled", flush=True)
    print("atoms", len(t.positions), "effects off:", [k for k in ("NOMOTION", "NOPHYSIO", "NOGIRF", "NOFAT", "PLAINFIELD", "NOFIELD",
                                                             "ONLYNOISE", "NONOISE") if os.environ.get(k)] or "none", flush=True)
    fov_guard(p, t)
    work = Path(H.tempfile.mkdtemp(dir=H.ROOT))
    print("WORKDIR", work, flush=True)
    seq, scan, did = H.design(seqs, work)
    girf = None if gre or not on("GIRF") else H.axis_girf(os.environ.get("GIRF", "2,3,4:8"))
    motion = None if gre or not on("MOTION") else H.subject_motion(os.environ.get("MOTION", "1:0.3:4"), seq)
    physiology = None
    if not gre and on("PHYSIO"):
        a_resp, a_card = (float(v) for v in os.environ.get("PHYSIO", "4,1").split(","))
        physiology = virtual.PhysiologicalField([a_resp, a_card], [4.0, 1.0], seed=3)
    t0 = time.perf_counter()
    if os.environ.get("ACT") and not gre:
        # ACT: block-design activation in cortical grey-matter patches through the tissue's R2' (act.py)
        import act
        te_act = epi_te(epi)
        chosen, members, radius = act.place(t, p, te_act, DGN_Z - p["centre_z"], H.FIELD)
        frames = int(os.environ.get("NFRAMES", 1))
        tl, volume, on_ro, on_vol = act.states(seq, frames)
        print(f"ACT: {frames} volumes, on: {np.flatnonzero(on_vol).tolist()}, TE {1e3 * te_act:.2f} ms", flush=True)
        active = act.activated(t, members, chosen, te_act)
        if os.environ.get("ACT_BASE"):
            # ACT_BASE: a short scan of the same chain (ACT_BASE volumes) is played; its last volume stands for every
            # volume of the long one (act.simulate_short): no motion/physiology variation between volumes
            nb = int(os.environ["ACT_BASE"])
            os.environ["NFRAMES"] = str(nb)
            short, _, _ = H.design(epi_chain(p), Path(H.tempfile.mkdtemp(dir=H.ROOT)))
            os.environ["NFRAMES"] = str(frames)
            tl_s, volume_s, _, _ = act.states(short, nb)
            readouts = act.simulate_short(short, t, active, members, tl_s, volume_s, volume, on_vol,
                                          device=os.environ.get("DEVICE", "cpu"), girf=girf, rotation=ROTATION,
                                          motion=motion, physiology=physiology)
        else:
            readouts = act.simulate_linear(seq, t, active, members, on_ro, tl,
                                           device=os.environ.get("DEVICE", "cpu"), girf=girf, rotation=ROTATION,
                                           motion=motion, physiology=physiology)
        change = act.sim_change(seq, t, active, members, tl, volume, on_vol, device=os.environ.get("DEVICE", "cpu"),
                                girf=girf, rotation=ROTATION, motion=motion, physiology=physiology)
        print("ACT: simulator signal change per patch", [round(100 * c, 3) for c in change], "%", flush=True)
        np.savez(out + "_truth.npz", centres=np.array([c for c, _ in chosen]), amplitudes=np.array([a for _, a in chosen]),
                 radius=radius, partners=np.array([act.partners(p, c) for c, _ in chosen]), on=on_vol,
                 sim_change=np.array(change), labels=np.array(act.place.labels),
                 drop=int(os.environ.get("ACT_DROP", 2)), te=te_act, plane_z=DGN_Z - p["centre_z"],
                 centre_z=p["centre_z"], dgn_z=DGN_Z, head_ap=HEAD_AP)
    else:
        readouts = virtual.simulate(seq, t, device=os.environ.get("DEVICE", "cpu"), girf=girf, rotation=ROTATION,
                                    motion=motion, physiology=physiology)
    sim_s = time.perf_counter() - t0
    print(f"simulated {len(readouts)} readouts in {sim_s:.0f} s", flush=True)
    std = 0.0
    if not gre and not os.environ.get("NONOISE"):
        kmax = max(float(np.abs(r).max()) for r in readouts)
        std = kmax / (np.sqrt(grid_voxels(p)) * float(os.environ.get("SNR", 30.0)))
        noise = virtual.ReceiveNoise.of_tissue(t, std, seed=int(os.environ.get("SEED", 0)))
        readouts = [r + noise(i, r.shape[-1]) for i, r in enumerate(readouts)]
        print(f"noise std {std:.3e} (max|k| {kmax:.3e}, SNR {os.environ.get('SNR', '30')})", flush=True)
    if os.environ.get("CHANNELS"):                      # CHANNELS: the receive channels kept (indices of the coil's), after the noise of all channels (its correlation kept)
        keep = [int(c) for c in os.environ["CHANNELS"].split(",")]
        readouts = [r[keep] for r in readouts]
        print(f"CHANNELS: {len(keep)} kept {keep}", flush=True)
    raw = work / "raw.h5"
    virtual.record(raw, scan, did, readouts, frequency_hz=H.SYSTEM.gamma * H.FIELD, rotation=ROTATION)
    if os.environ.get("NORECON"):                       # NORECON: the raw only (reconstructed elsewhere, e.g. unfoldarm.py)
        np.savez_compressed(out + ".npz", images=np.array([], dtype=object), heads="[]", protocol=name,
                            arm="gre" if gre else "epi", centre_z=p["centre_z"], head_ap=HEAD_AP, dgn_z=DGN_Z)
        print("RAW", raw, "-> no recon (NORECON)", flush=True)
        return
    from pulserver.recon.handlers import epi as E, pics
    # MAPCROP: the ESPIRiT-eigenvalue crop of the coil maps (pulserver EPI_MAP_CROP); off unless set (8 Dec: bartorch
    # 0.0.49's ecalib eigenvalue map did not finish in 20 CPU-minutes even on (12, 16, 64, 64); the 3D 2 mm recon hung there)
    E.EPI_MAP_CROP = float(os.environ["MAPCROP"]) if os.environ.get("MAPCROP") else None
    print(f"EPI_MAP_CROP {E.EPI_MAP_CROP} (no longer read by pulserver 0.4.66: its maps are bartorch.apps.nlinv_maps, uncropped)", flush=True)
    # NOPOLE: the plugin's nlinv maps fitted without the phase-pole correction (pics.nlinv_estimate phase_pole=False)
    if os.environ.get("NOPOLE") and hasattr(E, "nlinv_estimate"):
        import functools
        E.nlinv_estimate = functools.partial(E.nlinv_estimate, phase_pole=False)
        print("NOPOLE: maps fitted without phase-pole correction", flush=True)
    # NLINVGPU (default on): the 3D calibration maps (epi_nlinv_estimate) fitted on the GPU (BART nlinv -g); on
    # aleatico2's CPU the 3D BART fit took most of an 80-minute recon (8 Dec)
    if os.environ.get("NLINVGPU", "1") == "1" and os.environ.get("DEVICE", "cpu").startswith("cuda"):
        import torch
        _estimate = E.epi_nlinv_estimate

        def on_gpu(kspace, *a, **k):
            back = kspace.device if isinstance(kspace, torch.Tensor) else None
            maps = _estimate(torch.as_tensor(kspace).to("cuda"), *a, **k)
            return maps.to(back) if back is not None and isinstance(maps, torch.Tensor) else (
                maps.cpu().numpy() if isinstance(maps, torch.Tensor) else maps)
        E.epi_nlinv_estimate = on_gpu
    plugin = pics.PicsRecon() if gre else E.EpiRecon(shot_motion=p.get("shot_motion", True))
    print(f"recon plugin {type(plugin).__name__}" + ("" if gre else f", shot_motion={plugin.shot_motion}"), flush=True)
    images, seconds = H.recon(plugin, raw, seq)
    heads = []
    for im in images:
        h = im.getHead()
        heads.append(dict(series=int(h.image_series_index), slice=int(h.slice), rep=int(h.repetition),
                          position=list(h.position), read=list(h.read_dir), phase=list(h.phase_dir),
                          slice_dir=list(h.slice_dir), fov=list(h.field_of_view), matrix=list(h.matrix_size)))
    np.savez_compressed(out + ".npz", images=np.array([np.asarray(im.data) for im in images], dtype=object),
                        heads=json.dumps(heads), protocol=name, arm="gre" if gre else "epi",
                        stats=json.dumps(dict(H.RECON_STATS, sim_seconds=sim_s, noise_std=std, atoms=len(t.positions),
                                              readouts=len(readouts))),
                        centre_z=p["centre_z"], head_ap=HEAD_AP, dgn_z=DGN_Z)
    print("RESULT", out + ".npz", json.dumps(H.RECON_STATS), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
