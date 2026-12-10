# hcp_ap time series: block activation, all effects, pulserver main 47d0b33 (GRAPPA default), 12 VC

allfx.py ACT=1 (act.py): each patch a 2.5 mm sphere centred on cortical grey matter whose brain entries all carry an R2' drop of ln(1 + a) / TE in the on volumes (a voxel the sphere covers changes by a at TE); the amplitude sweep in posterior cortex whose water is within the logged field limit of the reference, plus a 2 % frontal location check; alias partners from the protocol's lattice (ry, rz, CAIPI shift) kept off every patch, at the logged constraint level. Simulation: the whole head at rest by one simulator player plus, on the on volumes' readouts, (patches activated - patches at rest) from patch-only players (the signal is a sum over entries). Design: 2 volumes dropped, 6 off / 6 on starting off.

Recovery: estimated signal change (tsact.py: OLS of [1, linear and quadratic drift, block] per voxel, numpy.linalg.lstsq, a harness metric) in a disc / sphere of the patch radius plus half a voxel, against the simulator's own signal change of each patch over an echo train (act.sim_change: the patch entries alone, |active| / |rest| - 1 over the first on volume), which sits below the nominal amplitude because a train spans echo times around TE.

## placement and design
```
PEAP: phase encoding A-P
ACT: grey matter T1 1.781 s, 125180 entries; brain 746600
ACT: placed at constraint level 0: field < 60 Hz, offset 0.3 of the brain radius, spacing 12 mm, partners 6 / 8 mm apart, partners on brain required: True
ACT patch 1 % (posterior): centre [50.0, 37.0, 16.8] mm, 59 brain entries, partners [[50.0, -87.8, 16.8], [50.0, -25.4, 50.4], [50.0, 99.4, 50.4], [50.0, -87.8, -50.4], [50.0, 37.0, -50.4], [50.0, 99.4, -16.8], [50.0, -25.4, -16.8]]
ACT patch 2 % (posterior): centre [10.0, 82.0, 16.8] mm, 85 brain entries, partners [[10.0, -42.8, 16.8], [10.0, 19.6, 50.4], [10.0, -105.2, 50.4], [10.0, -42.8, -50.4], [10.0, 82.0, -50.4], [10.0, -105.2, -16.8], [10.0, 19.6, -16.8]]
ACT patch 4 % (posterior): centre [-51.0, 38.0, 16.8] mm, 78 brain entries, partners [[-51.0, -86.8, 16.8], [-51.0, -24.4, 50.4], [-51.0, 100.4, 50.4], [-51.0, -86.8, -50.4], [-51.0, 38.0, -50.4], [-51.0, 100.4, -16.8], [-51.0, -24.4, -16.8]]
ACT patch 8 % (posterior): centre [-19.0, 84.0, 16.8] mm, 88 brain entries, partners [[-19.0, -40.8, 16.8], [-19.0, 21.6, 50.4], [-19.0, -103.2, 50.4], [-19.0, -40.8, -50.4], [-19.0, 84.0, -50.4], [-19.0, -103.2, -16.8], [-19.0, 21.6, -16.8]]
ACT patch 4 % (frontal location check): centre [16.0, -82.0, 16.8] mm, 102 brain entries, partners [[16.0, 42.8, 16.8], [16.0, 105.2, 50.4], [16.0, -19.6, 50.4], [16.0, 42.8, -50.4], [16.0, -82.0, -50.4], [16.0, -19.6, -16.8], [16.0, 105.2, -16.8]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 27.76 ms
ACT: readouts 2008:2434 (volume 2008): patch change |d| 1.574e-07 of |s| 2.293e-04
ACT: readouts 2860:3286 (volume 2860): patch change |d| 1.478e-07 of |s| 2.246e-04
ACT: readouts 3712:4138 (volume 3712): patch change |d| 1.449e-07 of |s| 2.106e-04
ACT: simulator signal change per patch [0.713, 1.224, 2.723, 4.843, 1.696] %
```
## recovery and leakage
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.7128357887268066,
   "region": "posterior",
   "estimated_pct": 0.4414779861577027,
   "t_mean": 0.2254127711787287,
   "t_max": 0.3472174820235872,
   "voxels": 13
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.224362850189209,
   "region": "posterior",
   "estimated_pct": 1.0164066781297292,
   "t_mean": 0.7150773973296876,
   "t_max": 1.5883903087085112,
   "voxels": 13
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.722775936126709,
   "region": "posterior",
   "estimated_pct": 2.5658398707408216,
   "t_mean": 1.1657645567795956,
   "t_max": 2.583454595669559,
   "voxels": 13
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.84309196472168,
   "region": "posterior",
   "estimated_pct": 3.930810166887698,
   "t_mean": 2.369532328815029,
   "t_max": 5.313211963593736,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.6964197158813477,
   "region": "frontal location check",
   "estimated_pct": 1.176726786571016,
   "t_mean": 0.9092538653323793,
   "t_max": 1.9881817686386067,
   "voxels": 14
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -87.8,
    16.8
   ],
   "estimated_pct": 0.45711682573860407,
   "t_mean": 0.20780519497476868
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -25.4,
    50.4
   ],
   "estimated_pct": 1.8309335137306897,
   "t_mean": 0.835204853195852
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    99.4,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.4723112327709122
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -87.8,
    -50.4
   ],
   "estimated_pct": 1.6832480313173457,
   "t_mean": 0.4544861622967845
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    37.0,
    -50.4
   ],
   "estimated_pct": 0.09362016268931889,
   "t_mean": -0.2603729611636996
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    99.4,
    -16.8
   ],
   "estimated_pct": 0.17249834797092645,
   "t_mean": 0.13940923819509118
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -25.4,
    -16.8
   ],
   "estimated_pct": 0.17958233214883962,
   "t_mean": 0.05201890081899225
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -42.8,
    16.8
   ],
   "estimated_pct": 1.079897948481934,
   "t_mean": 0.38558895595838
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    19.6,
    50.4
   ],
   "estimated_pct": 0.20494750922066227,
   "t_mean": 0.17515563526827888
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -105.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.2073788959225474
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -42.8,
    -50.4
   ],
   "estimated_pct": 0.3932300858862756,
   "t_mean": 0.15841286293136528
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    82.0,
    -50.4
   ],
   "estimated_pct": 0.10333727854952139,
   "t_mean": 0.08202712024822086
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -105.2,
    -16.8
   ],
   "estimated_pct": 0.2544867102664941,
   "t_mean": -0.06913223031187832
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    19.6,
    -16.8
   ],
   "estimated_pct": -0.2967674978055289,
   "t_mean": -0.07340583415923436
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -86.8,
    16.8
   ],
   "estimated_pct": 0.09526406596701735,
   "t_mean": 0.10305901240772539
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -24.4,
    50.4
   ],
   "estimated_pct": 1.71032875606125,
   "t_mean": 1.2480290602259028
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    100.4,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3491962970188677
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -86.8,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.14681831437185558
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    38.0,
    -50.4
   ],
   "estimated_pct": 0.4952175804260414,
   "t_mean": 0.3147266291820906
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    100.4,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.2566758186007499
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -24.4,
    -16.8
   ],
   "estimated_pct": 0.9170058182431888,
   "t_mean": 0.2619869760162609
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -40.8,
    16.8
   ],
   "estimated_pct": 0.6834793512332095,
   "t_mean": 0.4174953450692252
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    21.6,
    50.4
   ],
   "estimated_pct": -0.28828650070154216,
   "t_mean": -0.25539123106324707
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -103.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.12368395136184951
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -40.8,
    -50.4
   ],
   "estimated_pct": 1.1806752749068596,
   "t_mean": 0.24246400406939148
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    84.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.06802363561233017
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -103.2,
    -16.8
   ],
   "estimated_pct": 0.31444438557541937,
   "t_mean": 0.1925684666370336
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    21.6,
    -16.8
   ],
   "estimated_pct": -0.42242388542793025,
   "t_mean": -0.07207648344627593
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    42.8,
    16.8
   ],
   "estimated_pct": 0.06677503050710523,
   "t_mean": 0.02969175042981729
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    105.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.004581341035008423
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -19.6,
    50.4
   ],
   "estimated_pct": -0.04453907177026789,
   "t_mean": -0.04572277362599512
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    42.8,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.14039866439016552
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -82.0,
    -50.4
   ],
   "estimated_pct": 0.8950588474183199,
   "t_mean": 0.28988056907155607
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -19.6,
    -16.8
   ],
   "estimated_pct": 0.07265047131711928,
   "t_mean": -0.0558724548078523
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    105.2,
    -16.8
   ],
   "estimated_pct": -0.020976318467394752,
   "t_mean": -0.17697843559542717
  }
 ],
 "median_tsnr_head": 16.86876198035346
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 7:42.02
	Maximum resident set size (kbytes): 3715864
simulated 4138 readouts in 442 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 7:42.00
hcp default: recon 37.3 s, {"fit_s": 0.39796555577777326, "fits": 8, "apply_s": 1.0473105900455266, "applies": 194, "peak_rss_GiB": 2.267871856689453, "peak_vram_GiB": 0.4899454116821289} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_ap_ts_main.npz
TIMESPLIT total 37.3 s, calibration maps 2.6 s, field from pair 0.4 s, 50 units solved in 10.1 s
```
