"""Run cheap3d.py with the shot-pose fit of ``pulserver EpiRecon`` diagnosed: every call of
``bartorch.tools.estimate_rigid_motion`` is logged (poses, residual, wall time) to OUT_fits.json, and ARM changes it.

python posefit_arms.py PROTOCOL OUT_PREFIX       (cheap3d.py's arguments and env; POSES set: the motion series)
env ARM:
    plain        the production fit, logged only
    lambda       the fit with its Tikhonov weight ``lambda_`` forced to LAMBDA (default 1e-1)
    fixedimage   pose-only: the joint fit replaced by ``bartorch.tools.estimate_shot_poses`` (fixed coils, the same
                 steps, centre, tolerance and moving phase) against the noise-free image at rest, held fixed: the
                 object at rest read through the run's compressed coils on every line, combined with the run's maps
                 (``pulserver epi.sense_combined``). The image the joint fit would return is the start image unchanged;
                 pulserver then solves the image in the fitted poses as usual.

The wrapper replaces the function on ``bartorch.tools`` and on every loaded module that holds it by name.
"""
import functools, json, os, runpy, sys, time

import numpy as np
import torch
import bartorch as bt
import bartorch.tools

HERE = os.path.dirname(os.path.abspath(__file__))
ARM = os.environ.get("ARM", "plain")
LAMBDA = float(os.environ.get("LAMBDA", 1e-1))
_original = bartorch.tools.estimate_rigid_motion
_shot_poses = bartorch.tools.estimate_shot_poses
state = {"template": None, "fits": [], "out": None}


def _turns(rot):
    rot = torch.as_tensor(rot).double()
    return np.degrees(np.arccos(np.clip((np.einsum("sii->s", rot.numpy()) - 1) / 2, -1, 1))).tolist()


@functools.wraps(_original)
def estimate_rigid_motion(kspace, maps, masks, image, voxel_size, rotations=None, shifts=None, **kw):
    t = time.time()
    if ARM == "lambda":
        kw["lambda_"] = LAMBDA
    if ARM == "fixedimage":
        if state["template"] is None:
            raise RuntimeError("fixedimage: no template captured")
        rot, move, residual = _shot_poses(
            kspace, maps, masks, state["template"], voxel_size, rotations, shifts,
            steps=kw.get("steps", 5), centre=kw.get("centre", 1.0), tolerance=kw.get("tolerance", 0.0),
            fixed_coils=True, moving_phase=kw.get("moving_phase"), device=kw.get("device"))
        result = (rot, move, image, residual)
    else:
        result = _original(kspace, maps, masks, image, voxel_size, rotations, shifts, **kw)
    rot, move, _, residual = result
    entry = dict(call=len(state["fits"]), arm=ARM, wall_s=time.time() - t, residual=float(residual),
                 turn_deg=_turns(rot), shift_mm=(np.linalg.norm(torch.as_tensor(move).numpy(), axis=1) * 1e3).tolist(),
                 rotations=torch.as_tensor(rot).numpy().tolist(), shifts_m=torch.as_tensor(move).numpy().tolist(),
                 kwargs={k: (v if isinstance(v, (int, float, str, bool, type(None))) else str(type(v))) for k, v in kw.items()})
    if ARM == "lambda":
        entry["lambda_"] = LAMBDA
    state["fits"].append(entry)
    print(f"[posefit_arms] fit {entry['call']} ({ARM}): residual {residual:.5f}, turn {np.round(entry['turn_deg'], 3).tolist()} deg, "
          f"shift {np.round(entry['shift_mm'], 3).tolist()} mm, {entry['wall_s']:.1f} s", flush=True)
    with open(state["out"] + "_fits.json", "w") as f:
        json.dump(state["fits"], f, indent=1)
    return result


def _patch():
    bartorch.tools.estimate_rigid_motion = estimate_rigid_motion
    for name, module in list(sys.modules.items()):
        if module is not None and getattr(module, "estimate_rigid_motion", None) is _original:
            setattr(module, "estimate_rigid_motion", estimate_rigid_motion)
            print(f"[posefit_arms] patched {name}.estimate_rigid_motion", flush=True)


def main(protocol, out):
    state["out"] = out
    _patch()
    script = runpy.run_path(os.path.join(HERE, "cheap3d.py"), run_name="cheap3d")   # definitions only, main not run
    live = script["main"].__globals__
    _patch()                                               # modules cheap3d's imports loaded
    motion_series = live["motion_series"]

    def with_template(name, p, out_, r, ctx, obj, sens_c, maps, mask, truth, noise):
        voxel = tuple(p["fov"][i] / p["matrix"][i] * 1e-3 for i in range(3))
        every = torch.ones((1,) + tuple(mask.shape[:2]), dtype=torch.bool)
        k_rest = bt.tools.shot_sense(sens_c, every, voxel).posed()(obj.to(torch.complex64))
        state["template"] = live["epi"].sense_combined(k_rest, maps).to(torch.complex64)
        check = live["epi"].sense_combined(bt.fft(sens_c * obj[None], (1, 2, 3), unitary=True), maps)
        print(f"[posefit_arms] template: noise-free image at rest; |shot_sense - fft| / |fft| = "
              f"{float((state['template'] - check).norm() / check.norm()):.2e}", flush=True)
        return motion_series(name, p, out_, r, ctx, obj, sens_c, maps, mask, truth, noise)

    live["motion_series"] = with_template
    t = time.time()
    live["main"](protocol, out)
    print(f"[posefit_arms] wall {time.time() - t:.1f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
