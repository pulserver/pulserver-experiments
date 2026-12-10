# HCP MB4 A-P: shared SPAIR (the 2D default from 10 Dec) against CHESS

8 volumes, volume 8 against its own GRE ideal, all effects, 12 VC GRAPPA; SPAIR arm reconstructed on pulserver main + PR 474 (0.4.69 content). allfx.py 2D fat default: epi2D_sequence fat_saturation=False, fat_inversion=True, pypulseqpp's default excitations per inversion (2), its own null wait. CHESS arm: hcp_main_ap8 (pulserver 0.4.68). Whole-brain shortest TR (84 slices, 21 band groups): SPAIR 57.83 ms per group, 1214 ms; CHESS 32.47 ms, 682 ms; the protocol TR 1.24 s fits both.
```
PEAP: phase encoding A-P
EPI TE 27.76 ms
EPI volume TR 21080.0 ms, time between excitations 620.00 ms
```

hcp_ap_spair_fatdiff.png: each arm's EPI minus the fat-off EPI (volume 8, same scaling as render_loo, red/blue +-30 % of the fat-off 99th percentile), slices 33.6 mm below, at and 33.6 mm above the deep grey nuclei. Mean |EPI - GRE| over the eroded brain / its mean (posterior half in brackets):

| slice | CHESS 2 ppm | shared SPAIR | fat off |
|---|---|---|---|
| -33.6 mm | 39.9 % (32.9 %) | 39.0 % (30.5 %) | 37.8 % (27.4 %) |
| 0 | 14.6 % (12.7 %) | 15.0 % (12.9 %) | 15.4 % (13.4 %) |
| +33.6 mm | 10.6 % (11.7 %) | 11.2 % (11.4 %) | 11.2 % (13.0 %) |
