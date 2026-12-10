# HCP band-separation variants at 12 VC (pulserver main 47d0b33)

split k9 l1e-3 is the production setting (hcp_main_prod, main_hcp_prod.log).
### sg_k11_l1e-2.log
```
split-slice kernel (11, 11), lambda 0.01
split: recon 44.2 s, {"fit_s": 1.0002448239829391, "apply_s": 0.03509786305949092, "units": 1, "peak_rss_GiB": 2.1716232299804688, "peak_vram_GiB": 0.8294882774353027} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k11_l1e-2.npz
```
### sg_k11_l1e-3.log
```
split-slice kernel (11, 11), lambda 0.001
split: recon 45.0 s, {"fit_s": 0.8404792619403452, "apply_s": 0.029498955933377147, "units": 1, "peak_rss_GiB": 2.244098663330078, "peak_vram_GiB": 0.8304905891418457} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k11_l1e-3.npz
```
### sg_k7_l1e-2.log
```
split-slice kernel (7, 7), lambda 0.01
split: recon 43.4 s, {"fit_s": 0.3715029740706086, "apply_s": 0.0146654830314219, "units": 1, "peak_rss_GiB": 2.139171600341797, "peak_vram_GiB": 0.40181875228881836} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k7_l1e-2.npz
```
### sg_k7_l1e-3.log
```
split-slice kernel (7, 7), lambda 0.001
split: recon 44.6 s, {"fit_s": 0.4052061850670725, "apply_s": 0.014231364009901881, "units": 1, "peak_rss_GiB": 2.112842559814453, "peak_vram_GiB": 0.40282106399536133} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k7_l1e-3.npz
```
### sg_k9_l1e-2.log
```
split-slice kernel (9, 9), lambda 0.01
split: recon 41.8 s, {"fit_s": 0.5960121338721365, "apply_s": 0.02257790300063789, "units": 1, "peak_rss_GiB": 2.141368865966797, "peak_vram_GiB": 0.5987696647644043} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k9_l1e-2.npz
```
### sg_k9_l1e-3.log
```
split-slice kernel (9, 9), lambda 0.001
split: recon 44.2 s, {"fit_s": 0.5831900481134653, "apply_s": 0.022293600952252746, "units": 1, "peak_rss_GiB": 2.1273460388183594, "peak_vram_GiB": 0.5987424850463867} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_k9_l1e-3.npz
```
### sg_joint.log
```
JOINT: calibration (12, 5, 24, 156) (wrapped 5 each side), lattice cell (5, 10, 1), kernel (5, 9, 9), fitted in 0.31 s
joint: recon 43.7 s, {"fit_s": 0.3072216738946736, "apply_s": 0.021699274191632867, "units": 1, "peak_rss_GiB": 2.1451072692871094, "peak_vram_GiB": 0.25869083404541016} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_sg_joint.npz
```
