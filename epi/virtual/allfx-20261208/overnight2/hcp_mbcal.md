# HCP MB5: the multiband unit against its own SBRefs (pulserver main 47d0b33, GRAPPA default, 12 VC)

mbcal.py fit: the collapsed lines fitted as sum_b a_b w_b(l) S_b(l) under each encoding; synthetic: the unit replaced by its SBRefs collapsed with the recon encoding, then the plugin separates it. sgarms.py split at lambda 1e-4 / 1e-5.
### mbcal_fit_v466.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 4, 1, 3, 0, 2, 4, 1, 3, 0], 59 lines
MBCAL encoding 'plugin': residual with a per-band constant 0.216 (with none 0.577); |a| [2.071, 2.136, 2.176, 2.204, 2.215], angle(a) deg [-3.8, -6.5, -7.7, -10.6, -7.1]
MBCAL encoding 'conjugate': residual with a per-band constant 0.863 (with none 0.978); |a| [0.01, 0.142, 2.155, 0.114, 0.068], angle(a) deg [23.4, -1.1, -7.2, -0.6, 142.9]
MBCAL encoding 'reversed bands': residual with a per-band constant 0.863 (with none 0.978); |a| [0.01, 0.142, 2.155, 0.114, 0.068], angle(a) deg [23.4, -1.1, -7.2, -0.6, 142.9]
MBCAL encoding 'kz +1': residual with a per-band constant 0.216 (with none 1.031); |a| [2.071, 2.136, 2.176, 2.204, 2.215], angle(a) deg [-147.8, -78.5, -7.7, 61.4, 136.9]
MBCAL encoding 'kz -1': residual with a per-band constant 0.216 (with none 1.059); |a| [2.071, 2.136, 2.176, 2.204, 2.215], angle(a) deg [140.2, 65.5, -7.7, -82.6, -151.1]
fit: recon 43.7 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_mbcal_fit_v466.npz
```
### mbcal_fit_nonoise.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 4, 1, 3, 0, 2, 4, 1, 3, 0], 59 lines
MBCAL encoding 'plugin': residual with a per-band constant 0.218 (with none 0.578); |a| [2.071, 2.132, 2.178, 2.206, 2.219], angle(a) deg [-3.7, -6.6, -7.7, -10.6, -7.2]
MBCAL encoding 'conjugate': residual with a per-band constant 0.864 (with none 0.978); |a| [0.011, 0.142, 2.156, 0.114, 0.068], angle(a) deg [-3.6, 0.8, -7.2, 1.2, 143.5]
MBCAL encoding 'reversed bands': residual with a per-band constant 0.864 (with none 0.978); |a| [0.011, 0.142, 2.156, 0.114, 0.068], angle(a) deg [-3.6, 0.8, -7.2, 1.2, 143.5]
MBCAL encoding 'kz +1': residual with a per-band constant 0.218 (with none 1.030); |a| [2.071, 2.132, 2.178, 2.206, 2.219], angle(a) deg [-147.7, -78.6, -7.7, 61.4, 136.8]
MBCAL encoding 'kz -1': residual with a per-band constant 0.218 (with none 1.059); |a| [2.071, 2.132, 2.178, 2.206, 2.219], angle(a) deg [140.3, 65.4, -7.7, -82.6, -151.2]
fit: recon 44.3 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_mbcal_fit_nonoise.npz
```
### mbcal_syn_v466.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 4, 1, 3, 0, 2, 4, 1, 3, 0], 59 lines
MBCAL synthetic: the unit replaced by its SBRefs collapsed with the plugin's encoding (relative difference to the acquired 0.577)
MBCAL synthetic band 0 (-54.4 mm): separated vs its SBRef at the acquired lines 0.1725
MBCAL synthetic band 1 (-27.2 mm): separated vs its SBRef at the acquired lines 0.1561
MBCAL synthetic band 2 (+0.0 mm): separated vs its SBRef at the acquired lines 0.0921
MBCAL synthetic band 3 (+27.2 mm): separated vs its SBRef at the acquired lines 0.0780
MBCAL synthetic band 4 (+54.4 mm): separated vs its SBRef at the acquired lines 0.0526
synthetic: recon 46.5 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_mbcal_syn_v466.npz
```
### mbcal_syn_nonoise.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 4, 1, 3, 0, 2, 4, 1, 3, 0], 59 lines
MBCAL synthetic: the unit replaced by its SBRefs collapsed with the plugin's encoding (relative difference to the acquired 0.578)
synthetic: recon 45.9 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_mbcal_syn_nonoise.npz
```
### sg_k9_l1e-4.log
```
split-slice kernel (9, 9), lambda 0.0001
split: recon 43.9 s, {"fit_s": 0.5792170050553977, "apply_s": 0.0207867210265249, "units": 1, "peak_rss_GiB": 2.1508865356445312, "peak_vram_GiB": 0.5987424850463867} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k9_l1e-4.npz
```
### sg_k9_l1e-5.log
```
split-slice kernel (9, 9), lambda 1e-05
split: recon 44.8 s, {"fit_s": 0.6126963149290532, "apply_s": 0.022550690919160843, "units": 1, "peak_rss_GiB": 2.158153533935547, "peak_vram_GiB": 0.5987696647644043} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k9_l1e-5.npz
```
