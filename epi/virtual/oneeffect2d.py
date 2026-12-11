"""One-effect virtual scans of one HCP-style 2D SMS EPI band group, each reconstructed by the production EPI plugin.

python oneeffect2d.py OUT            EFFECT=none|girf|fat|field|physio|all (env), one per run; PROTOCOL=hcp|seg

The chain (pypulseqpp ``epi2D_sequence``: FLEET calibration, short-TE field pair, SBRef, one imaging volume) is played
on BrainWeb at 7 T by pulserver's virtual scanner (blochsim spin physics, bartorch transforms) with a 32-loop helmet
receive array, and reconstructed by ``pulserver.recon.handlers.epi.EpiRecon`` from the raw MRD. Every arm plays the
same chain and phantom; only its one effect differs:

- none: ramp-sampled readouts only (the train ramp-samples in every arm), no field, no fat (scalp fat removed), ideal
  gradients.
- girf: a per-axis gradient delay and first-order low pass (``GIRF`` "dx,dy,dz:tau" us, default 2,3,4:8): read-gradient
  delay, eddy-current lag and the odd/even echo phase they cause; corrected by the plugin from FLEET/the reference trains.
- fat: BrainWeb's multi-peak fat (Middleton 2009) with the sequence's fat saturation on (every other arm but all has
  no fat).
- field: BrainWeb's susceptibility field with synthetic air cavities (``shim.py``), shimmed; corrected by the plugin's
  field from the short-TE pair (PyHySCO where installed; logged as uncorrected otherwise).
- physio: a field offset common to the head, respiratory plus cardiac (``PHYSIO`` "a_resp,a_card" Hz, default 4,1,
  periods 4 s and 1 s; pulserver ``virtual.PhysiologicalField``), which changes the phase from shot to shot; corrected by
  each excitation's navigator (the sequence plays a 3-line navigator in every shot unless ``NAV=0``, which plays the
  blip-free reference train instead).
- all: every effect above together (physio included).

REF=gre plays a fully sampled Cartesian 2D GRE of the same slices at the scan TE (``GRE_TE`` s, default 24.5 ms) through
the same arm and reconstructs it with the Cartesian PICS plugin: with EFFECT=field it is the field arm's ideal, intravoxel
dephasing kept and no EPI distortion.

PROTOCOL=seg: a segmented band group, in-plane R2 x MB2 in 3 shots, PF 6/8, 2 frames at a 1 s shot cycle (the
2026-12 sign-off protocol class), same geometry otherwise.

Slices: one band group of MB5 at 27.2 mm pitch (85 slices / 17 groups at 1.6 mm), centred on ``SLAB_Z`` mm of the head;
phase encoding L-R (prescription turned 90 degrees about z). The in-plane FOV is centred on the head (A-P offset
applied to the phantom) and the run is refused when the head comes within ``FOV_MARGIN`` mm of an edge.

Writes OUT.npz (images per band, effect, protocol) and the plugin log.
"""
import dataclasses
import logging
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
os.environ.setdefault("FIELD", "7.0")
import harness as H  # noqa: E402
import ismrmrd  # noqa: E402
from pulserver import virtual  # noqa: E402
from pypulseqpp import sequences  # noqa: E402

FOV_MARGIN = 15.0
SLAB_Z = float(os.environ.get("SLAB_Z", 18.0))       # mm, physical z of the band group's centre in the BrainWeb frame
HEAD_AP = float(os.environ.get("HEAD_AP", 17.0))     # mm, physical A-P of the head's middle in the BrainWeb frame
PITCH = 33.6e-3                                      # MB4 x R2, 84 slices: 21 groups, bands 33.6 mm apart (10 Dec 2026)
HCP = dict(fov_x=249.6e-3, fov_y=217.6e-3, n_x=156, n_y=136, n_slices=4, slice_thickness=1.6e-3,
           slice_spacing=PITCH - 1.6e-3, multiband=4, ry=2, partial_fourier_y=7 / 8, flip_angle_deg=62.0,
           tr=1.37, n_frames=1, n_dummy=0, readout_bandwidth_hz=1.4e6)
#: logical read -> physical y (A-P), phase -> physical -x (R-L): phase encoding L-R
if os.environ.get("PROTOCOL") == "seg":
    HCP.update(n_slices=2, multiband=2, n_shots=3, partial_fourier_y=6 / 8, n_frames=2)
if os.environ.get("RY"):                             # in-plane line step (RY=1: a fully encoded SBRef, maps fitted to it whole)
    HCP.update(ry=int(os.environ["RY"]))
if os.environ.get("PF"):                             # partial Fourier fraction (PF=1 with RY=1: every line of the SBRef read)
    HCP.update(partial_fourier_y=float(os.environ["PF"]))
NAV = os.environ.get("NAV", "1") != "0"
ROTATION = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
if os.environ.get("PE", "AP") == "AP":               # the default (10 Dec 2026, as the 7T HCP protocol); PE=LR for L-R. Unrotated: read along physical x (L-R), phase along y (A-P)
    ROTATION = None
    HCP.update(fov_x=217.6e-3, fov_y=249.6e-3, n_x=136, n_y=156)


def chain(effect):
    if os.environ.get("REF") == "gre":                   # fully sampled Cartesian GRE of the same slices at the scan TE: the field
        return sequences.gre2D_sequence(               # arm's ideal (dephasing kept, no EPI distortion), read at high bandwidth
            H.SYSTEM, fov_x=HCP["fov_x"], fov_y=HCP["fov_y"], n_x=HCP["n_x"], n_y=HCP["n_y"], n_slices=HCP["n_slices"],
            slice_thickness=HCP["slice_thickness"], slice_spacing=HCP["slice_spacing"], flip_angle_deg=30.0,   # Ernst for grey matter at GRE_TR 0.25 s
            te=float(os.environ.get("GRE_TE", 0.0245)), tr=float(os.environ.get("GRE_TR", 0.25)),
            readout_bandwidth_hz=float(os.environ.get("GRE_BW", 5.0e5)), n_dummy=0)
    protocol = dict(HCP, fat_saturation=effect in ("fat", "all"), phase_reference=not NAV, navigator_lines=None if NAV else 0)
    if os.environ.get("SEPAIR"):                         # spin-echo (1) or gradient-echo (0) field pair, where the sequence offers the choice
        protocol["field_pair_spin_echo"] = os.environ["SEPAIR"] == "1"
    return sequences.epi2D_sequence(H.SYSTEM, **protocol)


def tissue(effect, zs):
    head = virtual.Coil("head", receive_model=("HELMET", int(os.environ.get("HEADCOIL", 32))))
    fat = effect in ("fat", "all")
    field = effect in ("field", "all")
    bw_class = virtual.BrainWeb
    if field:
        from shim import shimmed, with_cavities
        bw_class = shimmed(with_cavities(virtual.BrainWeb))
    bw = bw_class(susceptibility=field, **({"fat_peaks": virtual.BrainWeb.FAT_PEAKS} if fat else {}))
    shift = np.array([0.0, -HEAD_AP * 1e-3, -SLAB_Z * 1e-3])            # head middle and slab centre to the isocentre
    half = 0.5 * HCP["slice_thickness"] + float(os.environ.get("SLAB_PAD", 1.0e-3))
    if os.environ.get("CONTINUOUS"):                     # the whole slab between the outer bands
        near = lambda p, f: np.abs(p[:, 2] + shift[2]) <= max(np.abs(zs)) + half  # noqa: E731
    else:                                                # only the tissue about each slice
        near = lambda p, f: np.min(np.abs((p[:, 2:3] + shift[2]) - np.asarray(zs)[None, :]), axis=1) <= half  # noqa: E731
    t = bw.tissue(float(os.environ.get("BWSP", 1e-3)), field_t=H.FIELD, coil=head, region=near)
    t = dataclasses.replace(t, positions=t.positions + shift)
    if not fat:                                          # the scalp fat removed (its entries precess near -3.4 ppm)
        keep = np.asarray(t.frequency) > -0.5 * 3.4 * H.SYSTEM.gamma * H.FIELD * 1e-6
        t = dataclasses.replace(t, **{f.name: np.asarray(getattr(t, f.name))[keep] for f in dataclasses.fields(t)
                                      if np.ndim(getattr(t, f.name)) and len(getattr(t, f.name)) == len(keep)})
    return t


def fov_guard(t):
    p = np.asarray(t.positions) * 1e3
    rho = np.abs(np.asarray(t.density)).reshape(len(p), -1)[:, 0]
    held = p[rho > 0.02 * rho.max()]
    # physical x is the phase-encode (L-R, fov_y), physical y the readout (A-P, fov_x)
    pe, ro = (HCP["fov_y"], HCP["fov_x"]) if ROTATION is not None else (HCP["fov_x"], HCP["fov_y"])
    for axis, name, fov in ((0, "L-R", pe * 1e3), (1, "A-P", ro * 1e3)):
        low, high = held[:, axis].min() + fov / 2, fov / 2 - held[:, axis].max()
        print(f"FOV margin {name}: {low:.1f} / {high:.1f} mm", flush=True)
        if min(low, high) < FOV_MARGIN:
            raise SystemExit(f"FOV guard: the head comes within {min(low, high):.1f} mm of the {name} FOV edge")


def main(out):
    effect = os.environ.get("EFFECT", "none")
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    seqs = chain(effect)
    zs = [(i - (HCP["n_slices"] - 1) / 2) * PITCH for i in range(HCP["n_slices"])]
    t = tissue(effect, zs)
    print("atoms", len(t.positions), flush=True)
    fov_guard(t)
    work = Path(H.tempfile.mkdtemp(dir=H.ROOT))
    seq, scan, did = H.design(seqs, work)
    girf = H.axis_girf(os.environ.get("GIRF", "2,3,4:8")) if effect in ("girf", "all") else None
    t0 = H.time.perf_counter()
    physiology = None
    if effect in ("physio", "all"):
        a_resp, a_card = (float(v) for v in os.environ.get("PHYSIO", "4,1").split(","))
        physiology = virtual.PhysiologicalField([a_resp, a_card], [4.0, 1.0], seed=3)
    readouts = virtual.simulate(seq, t, device=os.environ.get("DEVICE", "cpu"), girf=girf, rotation=ROTATION, physiology=physiology)
    print(f"simulated {len(readouts)} readouts in {H.time.perf_counter() - t0:.0f} s", flush=True)
    raw = work / "raw.h5"
    virtual.record(raw, scan, did, readouts, frequency_hz=H.SYSTEM.gamma * H.FIELD, rotation=ROTATION)
    from pulserver.recon.handlers import epi, pics
    images, seconds = H.recon(pics.PicsRecon() if os.environ.get("REF") == "gre" else epi.EpiRecon(), raw, seq)
    stack = {}
    for im in images:
        h = im.getHead()
        key = (int(h.image_series_index), int(h.slice))
        stack[key] = np.asarray(im.data).squeeze()
    print("images", sorted(stack), f"recon {seconds:.0f} s", flush=True)
    keys = sorted(stack)
    np.savez_compressed(out + ".npz", keys=np.array(keys), images=np.stack([stack[k] for k in keys]),
                        effect=effect, ref=os.environ.get("REF", "epi"), protocol=os.environ.get("PROTOCOL", "hcp"), nav=NAV, zs=np.array(zs), head_ap=HEAD_AP, slab_z=SLAB_Z)


if __name__ == "__main__":
    main(sys.argv[1])
