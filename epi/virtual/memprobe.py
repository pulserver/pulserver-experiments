"""Where a multi-volume EPI recon's host memory goes: RSS and the plugin's held arrays after every unit (diagnostic).

python memprobe.py RUN_DIR

Reconstructs RUN_DIR by ``EpiRecon`` (the installed plugin's defaults). After every unit it solves (``EpiRecon.image``)
it prints the process RSS, the bytes of numpy arrays and torch CPU tensors reachable from the plugin's attributes
(each attribute's total, the largest first), the count and bytes of torch CPU tensors alive anywhere (``gc``), and
the bytes of the images the stream has emitted so far, so a per-volume growth can be pinned on its holder.
"""
import gc
import glob
import os
import sys

import numpy as np
import psutil
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
from pulserver.recon.handlers import epi as E  # noqa: E402


def held(obj, seen, depth=0):
    if id(obj) in seen or depth > 6:
        return 0
    seen.add(id(obj))
    if isinstance(obj, np.ndarray):
        return obj.nbytes if obj.base is None else 0
    if isinstance(obj, torch.Tensor):
        return obj.untyped_storage().nbytes() if obj.device.type == "cpu" else 0
    if isinstance(obj, dict):
        return sum(held(k, seen, depth + 1) + held(v, seen, depth + 1) for k, v in obj.items())
    if isinstance(obj, (list, tuple, set)):
        return sum(held(v, seen, depth + 1) for v in obj)
    if hasattr(obj, "__dict__") and not isinstance(obj, type) and depth < 4:
        return held(vars(obj), seen, depth + 1)
    return 0


def main(run):
    proc = psutil.Process()
    image_fn = E.EpiRecon.image

    def image(self, kspace, shape, context, data):
        out = image_fn(self, kspace, shape, context, data)
        gc.collect()
        c = data.counters
        attrs = sorted(((held(v, set()), k) for k, v in vars(self).items()), reverse=True)[:6]
        cpu = [o for o in gc.get_objects() if isinstance(o, torch.Tensor) and o.device.type == "cpu"]
        print(f"MEM set {c.get('set', 0)} slice {c.get('slice', 0)} rep {c.get('repetition', 0)} k {tuple(np.shape(kspace))}: "
              f"RSS {proc.memory_info().rss / 2**30:.2f} GiB; plugin attrs "
              + ", ".join(f"{k} {b / 2**20:.0f} MiB" for b, k in attrs)
              + f"; torch CPU tensors {len(cpu)} = {sum(t.untyped_storage().nbytes() for t in cpu) / 2**30:.2f} GiB", flush=True)
        return out

    E.EpiRecon.image = image
    seq = glob.glob(os.path.join(run, "store", "*", "*", "sequence.seq"))[0]
    images, seconds = H.recon(E.EpiRecon(), os.path.join(run, "raw.h5"), seq)
    print(f"recon {seconds:.1f} s, {len(images)} images, {sum(np.asarray(i.data).nbytes for i in images) / 2**20:.0f} MiB of images, "
          f"final RSS {proc.memory_info().rss / 2**30:.2f} GiB", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
