# Step 1: HCP diagnostics on 0.4.66

The coil-map crop is not in this path: pulserver 0.4.66 has no EPI_MAP_CROP (maps are bartorch.apps.nlinv_maps, uncropped); the maps arm is the phase-pole correction off instead.
### hcp_epi_nofat.log
```
EPI volume TR 13000.0 ms, time between excitations 500.00 ms
atoms 1128599 effects off: ['NOFAT']
simulated 1657 readouts in 19 s
RESULT /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_epi_nofat.npz {"seconds": 36.56173256691545, "peak_ram_mb": 691.0703125, "peak_vram_mb": 1135.85400390625}
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:10.30
	Maximum resident set size (kbytes): 3193180
```
### hcp_epi_nofield.log
```
EPI volume TR 13000.0 ms, time between excitations 500.00 ms
atoms 1354709 effects off: ['NOFIELD']
simulated 1657 readouts in 16 s
RESULT /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_epi_nofield.npz {"seconds": 36.63240964198485, "peak_ram_mb": 718.0859375, "peak_vram_mb": 1134.87158203125}
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:04.41
	Maximum resident set size (kbytes): 3441008
```
### hcp_epi_nonoise.log
```
EPI volume TR 13000.0 ms, time between excitations 500.00 ms
atoms 1321214 effects off: ['NONOISE']
simulated 1657 readouts in 22 s
RESULT /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_epi_nonoise.npz {"seconds": 36.21268477616832, "peak_ram_mb": 775.3515625, "peak_vram_mb": 1134.87158203125}
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:11.23
	Maximum resident set size (kbytes): 2850300
```
### hcp_epi_nopole.log
```
EPI volume TR 13000.0 ms, time between excitations 500.00 ms
atoms 1321214 effects off: none
simulated 1657 readouts in 22 s
NOPOLE: maps fitted without phase-pole correction
RESULT /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_epi_nopole.npz {"seconds": 35.23768100584857, "peak_ram_mb": 675.0859375, "peak_vram_mb": 1134.87158203125}
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:12.35
	Maximum resident set size (kbytes): 3410700
```
### hcp_epi_sb.log
```
EPI volume TR 13000.0 ms, time between excitations 100.00 ms
atoms 1321214 effects off: none
simulated 1595 readouts in 19 s
RESULT /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_epi_sb.npz {"seconds": 25.298548985971138, "peak_ram_mb": 500.89453125, "peak_vram_mb": 104.02099609375}
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:58.64
	Maximum resident set size (kbytes): 3412528
```
### hcp_epi_t16.log
```
EPI volume TR 28000.0 ms, time between excitations 500.00 ms
atoms 1321214 effects off: none
simulated 2587 readouts in 94 s
RESULT /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_epi_t16.npz {"seconds": 38.1602186569944, "peak_ram_mb": 626.140625, "peak_vram_mb": 1695.73486328125}
	Elapsed (wall clock) time (h:mm:ss or m:ss): 2:31.36
	Maximum resident set size (kbytes): 3499848
```
### t4_hcp_t16.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
hcp sense: recon 44.2 s, {"fit_s": 0.0, "fits": 0, "apply_s": 0.0, "applies": 0, "peak_rss_GiB": 2.1983299255371094, "peak_vram_GiB": 4.39847993850708} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_t16_t4.npz
TIMESPLIT total 44.2 s, calibration maps 4.4 s, field from pair 0.4 s, 31 units solved in 12.1 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:48.80
	Maximum resident set size (kbytes): 2363368
```
### tsnr.log
```
slice z -54.4 mm: 14 volumes, median tSNR in the head 8.3
slice z -27.2 mm: 14 volumes, median tSNR in the head 11.7
slice z +0.0 mm: 14 volumes, median tSNR in the head 16.6
slice z +27.2 mm: 14 volumes, median tSNR in the head 18.1
slice z +54.4 mm: 14 volumes, median tSNR in the head 14.4
```
### timing split (T4 emulation)
```
TIMESPLIT units [{"set": 4, "slice": 0, "rep": 0, "shape": [12, 136, 156], "s": 0.558, "maps_s": 0.0}, {"set": 2, "slice": 0, "rep": 0, "shape": [12, 108, 124], "s": 0.845, "maps_s": 0.393}, {"set": 2, "slice": 2, "rep": 0, "shape": [12, 108, 124], "s": 0.606, "maps_s": 0.267}, {"set": 2, "slice": 4, "rep": 0, "shape": [12, 108, 124], "s": 0.537, "maps_s": 0.185}, {"set": 2, "slice": 1, "rep": 0, "shape": [12, 108, 124], "s": 0.879, "maps_s": 0.519}, {"set": 2, "slice": 3, "rep": 0, "shape": [12, 108, 124], "s": 0.746, "maps_s": 0.394}, {"set": 3, "slice": 0, "rep": 0, "shape": [12, 108, 124], "s": 0.852, "maps_s": 0.436}, {"set": 3, "slice": 2, "rep": 0, "shape": [12, 108, 124], "s": 0.843, "maps_s": 0.456}, {"set": 3, "slice": 4, "rep": 0, "shape": [12, 108, 124], "s": 0.929, "maps_s": 0.545}, {"set": 3, "slice": 1, "rep": 0, "shape": [12, 108, 124], "s": 0.862, "maps_s": 0.468}, {"set": 3, "slice": 3, "rep": 0, "shape": [12, 108, 124], "s": 0.814, "maps_s": 0.43}, {"set": 4, "slice": 2, "rep": 0, "shape": [12, 136, 156], "s": 0.403, "maps_s": 0.0}, {"set": 4, "slice": 4, "rep": 0, "shape": [12, 136, 156], "s": 0.357, "maps_s": 0.0}, {"set": 4, "slice": 1, "rep": 0, "shape": [12, 136, 156], "s": 0.363, "maps_s": 0.0}, {"set": 4, "slice": 3, "rep": 0, "shape": [12, 136, 156], "s": 0.369, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 0, "shape": [12, 5, 136, 156], "s": 0.265, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 1, "shape": [12, 5, 136, 156], "s": 0.277, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 2, "shape": [12, 5, 136, 156], "s": 0.269, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 3, "shape": [12, 5, 136, 156], "s": 0.031, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 4, "shape": [12, 5, 136, 156], "s": 0.022, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 5, "shape": [12, 5, 136, 156], "s": 0.286, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 6, "shape": [12, 5, 136, 156], "s": 0.267, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 7, "shape": [12, 5, 136, 156], "s": 0.033, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 8, "shape": [12, 5, 136, 156], "s": 0.265, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 9, "shape": [12, 5, 136, 156], "s": 0.035, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 10, "shape": [12, 5, 136, 156], "s": 0.031, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 11, "shape": [12, 5, 136, 156], "s": 0.266, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 12, "shape": [12, 5, 136, 156], "s": 0.037, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 13, "shape": [12, 5, 136, 156], "s": 0.036, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 14, "shape": [12, 5, 136, 156], "s": 0.031, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 15, "shape": [12, 5, 136, 156], "s": 0.03, "maps_s": 0.0}]
TIMESPLIT total 44.2 s, calibration maps 4.4 s, field from pair 0.4 s, 31 units solved in 12.1 s
```
