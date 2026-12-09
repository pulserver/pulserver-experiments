# Step 1 (rerun): columnar warped-map SENSE (T4 emulation)

The first step-1 run did not warp: the plugin estimates the field after the first post-pair solve. This rerun estimates it first (WARPMAPS lines below).
### warpb_warpprod.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
WARPMAPS: slab (12, 24, 432, 496) NOT warped: field False, buffer True
pair/prod: recon 29.8 s, peak host RSS 4.1 GiB, peak VRAM 2.2 GiB -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_warpprodb.npz
	Maximum resident set size (kbytes): 4334972
```
### warpb_warpprodneg.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
WARPMAPS: slab (12, 24, 432, 496) NOT warped: field False, buffer True
pair/prod: recon 30.1 s, peak host RSS 4.1 GiB, peak VRAM 2.2 GiB -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_warpprodnegb.npz
	Maximum resident set size (kbytes): 4331328
```
### warpb_warptrue.log
```
T4 emulation: 16 GiB device memory fraction, 16 threads
WARPMAPS: slab (12, 24, 432, 496) NOT warped: field False, buffer True
pair/true: recon 92.9 s, peak host RSS 5.3 GiB, peak VRAM 2.2 GiB -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_warptrueb.npz
	Maximum resident set size (kbytes): 5523628
```
