# HCP 2D MB4 x R2 vs MB5 x R2 (12 VC, pulserver main 47d0b33)

MB4: 4 bands at 36.27 mm pitch spanning the same 108.8 mm as the MB5 group (-54.4 / -18.1 / +18.1 / +54.4 mm about the group centre), group centred 18.13 mm below the deep grey level so a band lies on it (allfx.py MB=4 NSLICES=4 PITCH_MM=36.2667 CENTRE_Z=-13.1333). Same 1.6 mm voxel, R2, PF 7/8, TE 24.88 ms (both). pypulseqpp caipi_shift gives shift 2 for ry 2, MB 4 (kz cycle 1, 3: a 2x4z2 lattice).

## Whole-brain volume TR from the sequence (allfx.py DESIGNONLY, 1.6 mm contiguous, TR=min)

| | slices | band groups | time between excitations | volume TR = groups x excitation |
|---|---|---|---|---|
| MB5 x R2 | 85 | 17 | 29.23 ms | 497 ms |
| MB4 x R2 | 84 | 21 | 29.23 ms | 614 ms |
| MB4 x R2 | 88 | 22 | 29.23 ms | 643 ms |

MB4 costs 21/17 to 22/17 of the MB5 volume TR (1.24 to 1.29x): at the HCP 7T 1 s MB5 TR, 1.24 to 1.29 s.

## Self-separation (SBRefs collapsed with the recon encoding, separated, against the same SBRefs)
### cc_prod_synthetic.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 4, 1, 3, 0, 2, 4, 1, 3, 0], 59 lines
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.1726, 0.1562, 0.0921, 0.078, 0.0526]
```
### mbcal_syn_mb4.log
```
MBCAL unit (12, 4, 136, 156), bands at [-54.40004962768555, -18.133349627685547, 18.133350372314453, 54.40005037231445] mm, kz cycle [1, 3, 1, 3, 1, 3, 1, 3], 59 lines
MBCAL subset MB4 bands [-54.40004962768555, -18.133349627685547, 18.133350372314453, 54.40005037231445]: separated vs own SBRef [0.2238, 0.1338, 0.0635, 0.0392]
```
### main_hcp_mb4.log
```
hcp default: recon 37.2 s, {"fit_s": 0.41569024370983243, "fits": 8, "apply_s": 0.028538658982142806, "applies": 9, "peak_rss_GiB": 2.115917205810547, "peak_vram_GiB": 0.4841651916503906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_main_mb4.npz
```
The first two mbcal runs failed on a harness bug (MB5-only subset indices), fixed in mbcal.py; no segfault.
