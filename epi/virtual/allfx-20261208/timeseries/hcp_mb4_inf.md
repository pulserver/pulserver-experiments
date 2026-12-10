# HCP MB4 inferior slice: unwarp, phantom field, A-P phase encoding

## phantom field on the slice 33.6 mm below the deep grey nuclei (fieldmap.py), Hz
```
{
 "plane_mm_from_deep_grey": -33.6,
 "field_t": 7.0,
 "ear canals (|x| > 45, |y| < 30 mm)": {
  "min_hz": -285.1231674348601,
  "at_min_mm": [
   -81.0,
   -29.0
  ],
  "max_hz": 339.7899048342385,
  "at_max_mm": [
   -55.0,
   19.0
  ],
  "p1_hz": -271.47778371063583,
  "p99_hz": 309.70720655563156
 },
 "frontal / sphenoid sinuses (|x| < 25 mm, y < -35 mm)": {
  "min_hz": -290.9183393818106,
  "at_min_mm": [
   -1.0,
   -107.0
  ],
  "max_hz": 1008.6572286379677,
  "at_max_mm": [
   1.0,
   -81.0
  ],
  "p1_hz": -271.6531923503796,
  "p99_hz": 790.5708020501004
 },
 "whole slice": {
  "p1_hz": -266.7838239619968,
  "p99_hz": 285.2970443569707
 }
}```
## logs
```
NOUNWARP: susceptibility unwarp skipped
hcp default: recon 41.8 s, {"fit_s": 0.45555210718885064, "fits": 8, "apply_s": 0.23812809633091092, "applies": 44, "peak_rss_GiB": 2.200298309326172, "peak_vram_GiB": 0.4841651916503906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_main_mb4p_nounwarp.npz
hcp default: recon 40.5 s, {"fit_s": 0.43776027020066977, "fits": 8, "apply_s": 0.0294992181006819, "applies": 9, "peak_rss_GiB": 2.163524627685547, "peak_vram_GiB": 0.4899454116821289} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_main_ap.npz
PEAP: phase encoding A-P
```
