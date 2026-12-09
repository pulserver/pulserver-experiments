# Step 1: columnar warped-map SENSE (T4 emulation)
### warp_warpprod.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
pair/prod: recon 32.3 s, peak host RSS 4.2 GiB, peak VRAM 2.2 GiB -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_warpprod.npz
	Maximum resident set size (kbytes): 4413732
```
### warp_warpprodneg.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
pair/prod: recon 32.4 s, peak host RSS 4.1 GiB, peak VRAM 2.2 GiB -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_warpprodneg.npz
	Maximum resident set size (kbytes): 4335832
```
### warp_warptrue.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
pair/true: recon 92.1 s, peak host RSS 5.3 GiB, peak VRAM 2.2 GiB -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_warptrue.npz
	Maximum resident set size (kbytes): 5530420
```
### v466_col32_sense.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
col32 sense: recon 45.7 s, {"fit_s": 0.0, "fits": 0, "apply_s": 0.0, "applies": 0, "peak_rss_GiB": 4.1046905517578125, "peak_vram_GiB": 2.240145206451416} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_v466_sense.npz
	Maximum resident set size (kbytes): 4304080
```
### v466_col32_grappa.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
col32 grappa: recon 57.1 s, {"fit_s": 10.645150364842266, "fits": 1, "apply_s": 3.068605641834438, "applies": 1, "peak_rss_GiB": 6.281208038330078, "peak_vram_GiB": 2.1031837463378906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_v466_grappa.npz
	Maximum resident set size (kbytes): 6586324
```
