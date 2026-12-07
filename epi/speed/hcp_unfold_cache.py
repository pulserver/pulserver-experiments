"""Every slice group of an HCP-style 2D scan unfolded in one process: per-volume time and device memory.

Synthetic maps and k-space of the HCP cheap2d geometry (MB5 x R2, CAIPI lines cycling over the bands,
PF 7/8, 136 x 156, 12 virtual channels) for NGROUPS slice groups, each with its own maps, solved through
EpiRecon._solved for REPS volumes in scan order. The first volume builds every group's unfolding
(bartorch.apps.SenseUnfolding through EpiRecon._unfolded); later volumes reuse them while they fit
EPI_UNFOLD_CACHE_BYTES. Environment: DEVICE (cuda), NGROUPS (17), REPS (3), COILS (12).
"""

import os
import time
import types

import torch

from pulserver.recon.handlers import epi

device = os.environ.get("DEVICE", "cuda")
groups, reps, coils = (int(os.environ.get(k, d)) for k, d in (("NGROUPS", 17), ("REPS", 3), ("COILS", 12)))
grid = (5, 136, 156)
sampled = torch.zeros(grid, dtype=torch.bool)
for y in range(0, grid[1], 2):
    sampled[((y // 2) % 3) * 2 % grid[0], y] = True
sampled[:, : grid[1] // 8] = False
generator = torch.Generator().manual_seed(0)
maps = [torch.randn(coils, *grid, dtype=torch.complex64, generator=generator) for _ in range(groups)]
kspace = [torch.randn(coils, *grid, dtype=torch.complex64, generator=generator) * sampled for _ in range(groups)]
plugin = epi.EpiRecon(0.0)
context = types.SimpleNamespace(device=device)
if device.startswith("cuda"):
    torch.cuda.reset_peak_memory_stats()
for rep in range(reps):
    if device.startswith("cuda"):
        torch.cuda.synchronize()
    start = time.perf_counter()
    for g in range(groups):
        plugin._solved(kspace[g], maps[g], context, bands=True)
    if device.startswith("cuda"):
        torch.cuda.synchronize()
    kept = sum(u is not None for u in plugin.__dict__.get("_unfoldings", {}).values())
    peak = torch.cuda.max_memory_allocated() / 2**30 if device.startswith("cuda") else float("nan")
    print(f"volume {rep}: {time.perf_counter() - start:.2f} s for {groups} groups, "
          f"{kept} unfoldings kept, peak device {peak:.2f} GiB", flush=True)
