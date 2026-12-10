# HCP 2D at the MB4 x R2 preset (pulserver main 47d0b33, GRAPPA default, 12 VC)

Matteo (10 Dec 2026) chose MB4 x R2 for HCP 2D. Presets changed in this commit: epi/virtual/allfx.py and epi/virtual/oneeffect2d.py (hcp: multiband 4, one band group of 4 slices 33.6 mm apart = 84-slice whole brain in 21 groups, TR 1.24 s = 21/17 of the 1 s MB5 TR; allfx centres the group so its second band from the top lies on the deep grey nuclei), epi/cheap2d/cheap2d.py (84 slices, mb 4, TR 1.24 s), epi/cheap2d/pattern.py (8 slices = two MB4 groups). MB5 stays reachable in allfx.py: MB=5 NSLICES=5 PITCH_MM=27.2 CENTRE_Z=5 TR=1.0.

Run: all effects, 8 volumes at TR 1.24 s (sequence: 1-volume chain 12.40 s, 8-volume 21.08 s), GRE ideal on the same geometry; renders show volume 8: hcp_mb4p_dgn.png, hcp_mb4p_inferior.png (band 33.6 mm below), hcp_mb4p_superior.png (33.6 mm above).

## T4-emulated timing (production recon, 8 volumes)
```
hcp default: recon 35.2 s, {"fit_s": 0.398126884130761, "fits": 8, "apply_s": 0.2255972339771688, "applies": 44, "peak_rss_GiB": 2.17181396484375, "peak_vram_GiB": 0.4841651916503906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_main_mb4p.npz
TIMESPLIT total 35.2 s, calibration maps 2.2 s, field from pair 0.4 s, 20 units solved in 7.8 s
```
Per MB4 volume (image solve incl. GRAPPA fill): 0.59 s (volume 1), then 0.05-0.22 s; against a 1.24 s TR.

## pulserver-paper

No HCP 2D protocol file at multiband 5: the only multiband-5 mentions are the throughput benchmark comment (experiments/throughput/run.py:121, README.md:57; abstracts/ismrm2027/throughput/run.py:127 in the ismrm27 worktree), a literature reference for the epi2d_fmri trains count, not an acquisition protocol.
