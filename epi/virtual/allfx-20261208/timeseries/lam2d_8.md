# lam2d: 2D laminar 0.8 mm, R3 x MB2, PF 5/8, TE 25 ms

8 volumes, all effects, shared SPAIR (2D default), volume 8 against its own GRE ideal; one band group (2 slices) simulated. Protocol, references and the TR check: allfx.py PROTOCOLS["lam2d"] and the table below.
```
EPI TE 25.00 ms
EPI volume TR 31200.3 ms, time between excitations 1200.01 ms
FOV margin L-R: 19.0 / 20.0 mm
FOV margin A-P: 17.0 / 20.0 mm
```
## T4-emulated recon
```
T4 emulation: 16 GiB device memory fraction, 16 threads
lam2d default: recon 26.1 s, {"fit_s": 0.2126070570666343, "fits": 3, "apply_s": 0.3090983908623457, "applies": 26, "peak_rss_GiB": 2.398601531982422, "peak_vram_GiB": 0.49193668365478516} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/lam2d_main_8.npz
TIMESPLIT total 26.1 s, calibration maps 2.1 s, field from pair 0.3 s, 14 units solved in 7.0 s
```
