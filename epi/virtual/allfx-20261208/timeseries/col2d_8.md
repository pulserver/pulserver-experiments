# col2d: 2D columnar 0.5 mm in-plane, 1 mm slices, R4 x MB2, PF 5/8

8 volumes, all effects, shared SPAIR (2D default), volume 8 against its own GRE ideal; one band group (2 slices) simulated. Protocol, references and the TR check: allfx.py PROTOCOLS["col2d"] and the table below.
```
EPI TE 35.08 ms
EPI volume TR 36000.2 ms, time between excitations 1500.01 ms
FOV margin L-R: 19.0 / 20.0 mm
FOV margin A-P: 17.0 / 20.0 mm
```
## T4-emulated recon
```
T4 emulation: 16 GiB device memory fraction, 16 threads
col2d default: recon 24.5 s, {"fit_s": 0.39075866993516684, "fits": 3, "apply_s": 0.5033637483138591, "applies": 26, "peak_rss_GiB": 3.0886001586914062, "peak_vram_GiB": 0.9776520729064941} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col2d_main_8.npz
TIMESPLIT total 24.5 s, calibration maps 1.8 s, field from pair 0.3 s, 14 units solved in 7.4 s
```
