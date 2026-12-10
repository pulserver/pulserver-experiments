# HCP on the GRAPPA-default branch (T4 emulation)
### gd_hcp_v1.log
```
EPI_UNFOLD grappa
T4 emulation: 16 GiB device memory fraction, 16 threads
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
hcp default: recon 42.7 s, {"fit_s": 0.6136926191393286, "fits": 11, "apply_s": 0.028745573945343494, "applies": 11, "peak_rss_GiB": 2.1624183654785156, "peak_vram_GiB": 0.5987696647644043} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_gd_v1.npz
TIMESPLIT total 42.7 s, calibration maps 4.6 s, field from pair 0.4 s, 16 units solved in 11.1 s
	Maximum resident set size (kbytes): 2396572
```
### gd_hcp_t16.log
```
EPI_UNFOLD grappa
T4 emulation: 16 GiB device memory fraction, 16 threads
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
pulserver.recon EPI unit solved by SENSE unfolding: aliasing sets of 1 voxels (periods (1, 1, 1))
hcp default: recon 44.5 s, {"fit_s": 0.6045570005662739, "fits": 11, "apply_s": 0.4696013196371496, "applies": 101, "peak_rss_GiB": 2.2881622314453125, "peak_vram_GiB": 0.5987696647644043} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_gd_t16.npz
TIMESPLIT total 44.5 s, calibration maps 3.9 s, field from pair 0.4 s, 31 units solved in 12.9 s
	Maximum resident set size (kbytes): 2444104
```
### per-unit timing, 16 volumes
```
TIMESPLIT units [{"set": 4, "slice": 0, "rep": 0, "shape": [12, 136, 156], "s": 0.562, "maps_s": 0.0}, {"set": 2, "slice": 0, "rep": 0, "shape": [12, 108, 124], "s": 0.71, "maps_s": 0.242}, {"set": 2, "slice": 2, "rep": 0, "shape": [12, 108, 124], "s": 0.536, "maps_s": 0.191}, {"set": 2, "slice": 4, "rep": 0, "shape": [12, 108, 124], "s": 0.535, "maps_s": 0.189}, {"set": 2, "slice": 1, "rep": 0, "shape": [12, 108, 124], "s": 0.562, "maps_s": 0.225}, {"set": 2, "slice": 3, "rep": 0, "shape": [12, 108, 124], "s": 0.551, "maps_s": 0.197}, {"set": 3, "slice": 0, "rep": 0, "shape": [12, 108, 124], "s": 0.871, "maps_s": 0.444}, {"set": 3, "slice": 2, "rep": 0, "shape": [12, 108, 124], "s": 0.853, "maps_s": 0.463}, {"set": 3, "slice": 4, "rep": 0, "shape": [12, 108, 124], "s": 1.017, "maps_s": 0.632}, {"set": 3, "slice": 1, "rep": 0, "shape": [12, 108, 124], "s": 0.89, "maps_s": 0.501}, {"set": 3, "slice": 3, "rep": 0, "shape": [12, 108, 124], "s": 0.846, "maps_s": 0.465}, {"set": 4, "slice": 2, "rep": 0, "shape": [12, 136, 156], "s": 0.372, "maps_s": 0.0}, {"set": 4, "slice": 4, "rep": 0, "shape": [12, 136, 156], "s": 0.364, "maps_s": 0.0}, {"set": 4, "slice": 1, "rep": 0, "shape": [12, 136, 156], "s": 0.369, "maps_s": 0.0}, {"set": 4, "slice": 3, "rep": 0, "shape": [12, 136, 156], "s": 0.354, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 0, "shape": [12, 5, 136, 156], "s": 0.824, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 1, "shape": [12, 5, 136, 156], "s": 0.254, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 2, "shape": [12, 5, 136, 156], "s": 0.087, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 3, "shape": [12, 5, 136, 156], "s": 0.084, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 4, "shape": [12, 5, 136, 156], "s": 0.246, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 5, "shape": [12, 5, 136, 156], "s": 0.236, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 6, "shape": [12, 5, 136, 156], "s": 0.247, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 7, "shape": [12, 5, 136, 156], "s": 0.243, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 8, "shape": [12, 5, 136, 156], "s": 0.239, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 9, "shape": [12, 5, 136, 156], "s": 0.086, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 10, "shape": [12, 5, 136, 156], "s": 0.083, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 11, "shape": [12, 5, 136, 156], "s": 0.287, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 12, "shape": [12, 5, 136, 156], "s": 0.237, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 13, "shape": [12, 5, 136, 156], "s": 0.243, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 14, "shape": [12, 5, 136, 156], "s": 0.065, "maps_s": 0.0}, {"set": 0, "slice": 0, "rep": 15, "shape": [12, 5, 136, 156], "s": 0.05, "maps_s": 0.0}]
TIMESPLIT total 44.5 s, calibration maps 3.9 s, field from pair 0.4 s, 31 units solved in 12.9 s
```
