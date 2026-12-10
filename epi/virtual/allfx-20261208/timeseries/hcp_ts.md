# hcp time series: block activation, all effects, pulserver main 47d0b33 (GRAPPA default), 12 VC

allfx.py ACT=1 (act.py): each patch a 2.5 mm sphere centred on cortical grey matter whose brain entries all carry an R2' drop of ln(1 + a) / TE in the on volumes (a voxel the sphere covers changes by a at TE); the amplitude sweep in posterior cortex whose water is within the logged field limit of the reference, plus a 2 % frontal location check; alias partners from the protocol's lattice (ry, rz, CAIPI shift) kept off every patch, at the logged constraint level. Simulation: the whole head at rest by one simulator player plus, on the on volumes' readouts, (patches activated - patches at rest) from patch-only players (the signal is a sum over entries). Design: 2 volumes dropped, 6 off / 6 on starting off.

Recovery: estimated signal change (tsact.py: OLS of [1, linear and quadratic drift, block] per voxel, numpy.linalg.lstsq, a harness metric) in a disc / sphere of the patch radius plus half a voxel, against the simulator's own signal change of each patch over an echo train (act.sim_change: the patch entries alone, |active| / |rest| - 1 over the first on volume), which sits below the nominal amplitude because a train spans echo times around TE.

## placement and design
```
ACT: grey matter T1 1.781 s, 125180 entries; brain 746600
ACT: placed at constraint level 0: field < 60 Hz, offset 0.3 of the brain radius, spacing 12 mm, partners 6 / 8 mm apart, partners on brain required: True
ACT patch 0.25 % (posterior): centre [27.0, 53.0, 16.8] mm, 89 brain entries, partners [[-81.8, 53.0, 16.8], [-27.4, 53.0, 50.4], [81.4, 53.0, 50.4], [-81.8, 53.0, -50.4], [27.0, 53.0, -50.4], [81.4, 53.0, -16.8], [-27.4, 53.0, -16.8]]
ACT patch 0.5 % (posterior): centre [-23.0, 50.0, 16.8] mm, 82 brain entries, partners [[85.8, 50.0, 16.8], [-77.4, 50.0, 50.4], [31.4, 50.0, 50.4], [85.8, 50.0, -50.4], [-23.0, 50.0, -50.4], [31.4, 50.0, -16.8], [-77.4, 50.0, -16.8]]
ACT patch 1 % (posterior): centre [35.0, 65.0, 16.8] mm, 88 brain entries, partners [[-73.8, 65.0, 16.8], [-19.4, 65.0, 50.4], [89.4, 65.0, 50.4], [-73.8, 65.0, -50.4], [35.0, 65.0, -50.4], [89.4, 65.0, -16.8], [-19.4, 65.0, -16.8]]
ACT patch 2 % (posterior): centre [28.0, 75.0, 16.8] mm, 83 brain entries, partners [[-80.8, 75.0, 16.8], [-26.4, 75.0, 50.4], [82.4, 75.0, 50.4], [-80.8, 75.0, -50.4], [28.0, 75.0, -50.4], [82.4, 75.0, -16.8], [-26.4, 75.0, -16.8]]
ACT patch 2 % (frontal location check): centre [36.0, -46.0, 16.8] mm, 82 brain entries, partners [[-72.8, -46.0, 16.8], [-18.4, -46.0, 50.4], [90.4, -46.0, 50.4], [-72.8, -46.0, -50.4], [36.0, -46.0, -50.4], [90.4, -46.0, -16.8], [-18.4, -46.0, -16.8]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 24.88 ms
ACT: readouts 1772:2144 (volume 1772): patch change |d| 4.238e-08 of |s| 2.124e-04
ACT: readouts 2516:2888 (volume 2516): patch change |d| 4.116e-08 of |s| 2.080e-04
ACT: readouts 3260:3632 (volume 3260): patch change |d| 3.996e-08 of |s| 1.954e-04
ACT: simulator signal change per patch [0.166, 0.352, 0.661, 1.328, 1.205] %
```
## recovery and leakage
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 0.25,
   "simulated_pct": 0.1662611961364746,
   "region": "posterior",
   "estimated_pct": 0.25668064116307115,
   "t_mean": 0.12163417351287342,
   "t_max": 0.38324588184338076,
   "voxels": 11
  },
  {
   "nominal_pct": 0.5,
   "simulated_pct": 0.3521919250488281,
   "region": "posterior",
   "estimated_pct": 0.1011316014935195,
   "t_mean": 0.08937926497196895,
   "t_max": 0.6256339130077776,
   "voxels": 14
  },
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.6609916687011719,
   "region": "posterior",
   "estimated_pct": 0.28694126726104674,
   "t_mean": 0.2558371092281328,
   "t_max": 0.7767566978357976,
   "voxels": 14
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.3275623321533203,
   "region": "posterior",
   "estimated_pct": 1.0374891828097,
   "t_mean": 0.4595577058066733,
   "t_max": 0.9503841779919587,
   "voxels": 14
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.2050867080688477,
   "region": "frontal location check",
   "estimated_pct": 0.9075218996440021,
   "t_mean": 1.1308595846272322,
   "t_max": 2.236044362450415,
   "voxels": 14
  }
 ],
 "leakage": [
  {
   "source_pct": 0.25,
   "partner_mm": [
    -81.8,
    53.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.19779143688159379
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -27.4,
    53.0,
    50.4
   ],
   "estimated_pct": 0.11550074157114984,
   "t_mean": 0.14065388631765918
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    81.4,
    53.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.45184084810242237
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -81.8,
    53.0,
    -50.4
   ],
   "estimated_pct": -1.5335527082182514,
   "t_mean": -0.19675774616871716
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    27.0,
    53.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3939506729141069
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    81.4,
    53.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5573894647615087
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -27.4,
    53.0,
    -16.8
   ],
   "estimated_pct": 0.014928151391205248,
   "t_mean": 0.03173899508741846
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    85.8,
    50.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.420502089805685
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -77.4,
    50.0,
    50.4
   ],
   "estimated_pct": 1.1090725138113653,
   "t_mean": 0.46997071660943623
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    31.4,
    50.0,
    50.4
   ],
   "estimated_pct": 0.7396847962195638,
   "t_mean": 0.4235974243545061
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    85.8,
    50.0,
    -50.4
   ],
   "estimated_pct": -0.0236931674105067,
   "t_mean": 0.2736947971521709
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -23.0,
    50.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.32604346937340717
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    31.4,
    50.0,
    -16.8
   ],
   "estimated_pct": -0.7069985438891947,
   "t_mean": -0.4915122819451918
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -77.4,
    50.0,
    -16.8
   ],
   "estimated_pct": 0.9310612311991495,
   "t_mean": 0.19050055808194027
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -73.8,
    65.0,
    16.8
   ],
   "estimated_pct": -0.4041391733718189,
   "t_mean": -0.03979525026197341
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -19.4,
    65.0,
    50.4
   ],
   "estimated_pct": 0.020440220064879278,
   "t_mean": 0.015632470356617748
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    89.4,
    65.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.040625751165531146
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -73.8,
    65.0,
    -50.4
   ],
   "estimated_pct": -0.3334188829513263,
   "t_mean": -0.1549286868380857
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    35.0,
    65.0,
    -50.4
   ],
   "estimated_pct": 0.5106381823329976,
   "t_mean": 0.2765173356890999
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    89.4,
    65.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.14603543944248484
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -19.4,
    65.0,
    -16.8
   ],
   "estimated_pct": -0.8452437599767009,
   "t_mean": -0.5953919057658996
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -80.8,
    75.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5471472516405488
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -26.4,
    75.0,
    50.4
   ],
   "estimated_pct": -0.13237111811086213,
   "t_mean": -0.11766238516332599
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    82.4,
    75.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.13541558276061708
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -80.8,
    75.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.3949541144783287
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    28.0,
    75.0,
    -50.4
   ],
   "estimated_pct": 0.7674515371873492,
   "t_mean": 0.3400664942688965
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    82.4,
    75.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5527990637862527
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -26.4,
    75.0,
    -16.8
   ],
   "estimated_pct": 0.35522244610789333,
   "t_mean": 0.5250726233791035
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -72.8,
    -46.0,
    16.8
   ],
   "estimated_pct": 0.04429056445310077,
   "t_mean": 0.12331647132060405
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -18.4,
    -46.0,
    50.4
   ],
   "estimated_pct": 0.15145984560594877,
   "t_mean": 0.15957991587701395
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    90.4,
    -46.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.5320675019582478
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -72.8,
    -46.0,
    -50.4
   ],
   "estimated_pct": 1.0091741661614415,
   "t_mean": 0.5255655207074005
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    36.0,
    -46.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.247045298913148
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    90.4,
    -46.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.2509764525412707
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -18.4,
    -46.0,
    -16.8
   ],
   "estimated_pct": 1.284388264597591,
   "t_mean": 0.42482146170129925
  }
 ],
 "median_tsnr_head": 17.55080214627675
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 6:18.65
	Maximum resident set size (kbytes): 3672160
simulated 3632 readouts in 359 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 6:18.62
hcp default: recon 38.0 s, {"fit_s": 0.41024062782526016, "fits": 8, "apply_s": 1.0554740119259804, "applies": 194, "peak_rss_GiB": 2.2036590576171875, "peak_vram_GiB": 0.4848289489746094} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_ts_main.npz
TIMESPLIT total 38.0 s, calibration maps 4.1 s, field from pair 0.4 s, 50 units solved in 12.4 s
```
