# hcp time series: block activation, all effects, pulserver main 47d0b33 (GRAPPA default), 12 VC

allfx.py ACT=1 (act.py): each patch a 2.5 mm sphere centred on cortical grey matter whose brain entries all carry an R2' drop of ln(1 + a) / TE in the on volumes (a voxel the sphere covers changes by a at TE); the amplitude sweep in posterior cortex whose water is within the logged field limit of the reference, plus a 2 % frontal location check; alias partners from the protocol's lattice (ry, rz, CAIPI shift) kept off every patch, at the logged constraint level. Simulation: the whole head at rest by one simulator player plus, on the on volumes' readouts, (patches activated - patches at rest) from patch-only players (the signal is a sum over entries). Design: 2 volumes dropped, 6 off / 6 on starting off.

Recovery: estimated signal change (tsact.py: OLS of [1, linear and quadratic drift, block] per voxel, numpy.linalg.lstsq, a harness metric) in a disc / sphere of the patch radius plus half a voxel, against the simulator's own signal change of each patch over an echo train (act.sim_change: the patch entries alone, |active| / |rest| - 1 over the first on volume), which sits below the nominal amplitude because a train spans echo times around TE.

## placement and design
```
ACT: grey matter T1 1.781 s, 125180 entries; brain 746600
ACT: placed at constraint level 0: field < 60 Hz, offset 0.3 of the brain radius, spacing 12 mm, partners 6 / 8 mm apart, partners on brain required: True
ACT patch 1 % (posterior): centre [27.0, 53.0, 16.8] mm, 89 brain entries, partners [[-81.8, 53.0, 16.8], [-27.4, 53.0, 50.4], [81.4, 53.0, 50.4], [-81.8, 53.0, -50.4], [27.0, 53.0, -50.4], [81.4, 53.0, -16.8], [-27.4, 53.0, -16.8]]
ACT patch 2 % (posterior): centre [-23.0, 50.0, 16.8] mm, 82 brain entries, partners [[85.8, 50.0, 16.8], [-77.4, 50.0, 50.4], [31.4, 50.0, 50.4], [85.8, 50.0, -50.4], [-23.0, 50.0, -50.4], [31.4, 50.0, -16.8], [-77.4, 50.0, -16.8]]
ACT patch 4 % (posterior): centre [35.0, 65.0, 16.8] mm, 88 brain entries, partners [[-73.8, 65.0, 16.8], [-19.4, 65.0, 50.4], [89.4, 65.0, 50.4], [-73.8, 65.0, -50.4], [35.0, 65.0, -50.4], [89.4, 65.0, -16.8], [-19.4, 65.0, -16.8]]
ACT patch 8 % (posterior): centre [28.0, 75.0, 16.8] mm, 83 brain entries, partners [[-80.8, 75.0, 16.8], [-26.4, 75.0, 50.4], [82.4, 75.0, 50.4], [-80.8, 75.0, -50.4], [28.0, 75.0, -50.4], [82.4, 75.0, -16.8], [-26.4, 75.0, -16.8]]
ACT patch 4 % (frontal location check): centre [36.0, -46.0, 16.8] mm, 82 brain entries, partners [[-72.8, -46.0, 16.8], [-18.4, -46.0, 50.4], [90.4, -46.0, 50.4], [-72.8, -46.0, -50.4], [36.0, -46.0, -50.4], [90.4, -46.0, -16.8], [-18.4, -46.0, -16.8]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 24.88 ms
ACT: readouts 1772:2144 (volume 1772): patch change |d| 1.304e-07 of |s| 2.119e-04
ACT: readouts 2516:2888 (volume 2516): patch change |d| 1.287e-07 of |s| 2.075e-04
ACT: readouts 3260:3632 (volume 3260): patch change |d| 1.228e-07 of |s| 1.952e-04
ACT: simulator signal change per patch [0.666, 1.41, 2.647, 5.326, 2.616] %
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
   "simulated_pct": 0.6655335426330566,
   "region": "posterior",
   "estimated_pct": 0.6474129584269733,
   "t_mean": 0.3140721129174095,
   "t_max": 0.780691876204447,
   "voxels": 11
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.4103293418884277,
   "region": "posterior",
   "estimated_pct": 0.8305962910798457,
   "t_mean": 0.5527719629997286,
   "t_max": 1.2645899936048783,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.64737606048584,
   "region": "posterior",
   "estimated_pct": 1.7807367182184926,
   "t_mean": 1.4634334209908137,
   "t_max": 3.056070707579284,
   "voxels": 14
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 5.325865745544434,
   "region": "posterior",
   "estimated_pct": 4.020188707590001,
   "t_mean": 1.5885452451051985,
   "t_max": 3.304703031898125,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.615785598754883,
   "region": "frontal location check",
   "estimated_pct": 1.8788504657223952,
   "t_mean": 2.055315114904757,
   "t_max": 3.7649763755358596,
   "voxels": 14
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    -81.8,
    53.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.21741350337998125
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -27.4,
    53.0,
    50.4
   ],
   "estimated_pct": 0.15459661309229444,
   "t_mean": 0.1880657419967842
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    81.4,
    53.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.471202699249773
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -81.8,
    53.0,
    -50.4
   ],
   "estimated_pct": -1.5035588065903303,
   "t_mean": -0.19666299027933262
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    27.0,
    53.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5048649131761975
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    81.4,
    53.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.4516799846248343
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -27.4,
    53.0,
    -16.8
   ],
   "estimated_pct": -0.008429507842501778,
   "t_mean": 0.014143078799082448
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    85.8,
    50.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.44380248613688866
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -77.4,
    50.0,
    50.4
   ],
   "estimated_pct": 1.1221000934384782,
   "t_mean": 0.49274229115609225
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    31.4,
    50.0,
    50.4
   ],
   "estimated_pct": 0.7352195245102946,
   "t_mean": 0.42788110635473503
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    85.8,
    50.0,
    -50.4
   ],
   "estimated_pct": -0.013805256652977256,
   "t_mean": 0.23336992800629308
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -23.0,
    50.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.4950144623022159
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    31.4,
    50.0,
    -16.8
   ],
   "estimated_pct": -0.7481864162820991,
   "t_mean": -0.5119526461497734
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -77.4,
    50.0,
    -16.8
   ],
   "estimated_pct": 1.0507398085079065,
   "t_mean": 0.15369419343702032
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -73.8,
    65.0,
    16.8
   ],
   "estimated_pct": -0.35648520068728745,
   "t_mean": -0.06712090914963817
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -19.4,
    65.0,
    50.4
   ],
   "estimated_pct": 0.06505647866498007,
   "t_mean": 0.06788594302735018
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.4,
    65.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.076818631245386
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -73.8,
    65.0,
    -50.4
   ],
   "estimated_pct": -0.4282820783800843,
   "t_mean": -0.17061512249270744
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    35.0,
    65.0,
    -50.4
   ],
   "estimated_pct": 0.4519490143923742,
   "t_mean": 0.35231734839261936
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.4,
    65.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.16509593773740797
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -19.4,
    65.0,
    -16.8
   ],
   "estimated_pct": -0.9013131583330168,
   "t_mean": -0.5940328734224253
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -80.8,
    75.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5004904079926753
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -26.4,
    75.0,
    50.4
   ],
   "estimated_pct": 0.1559057460405955,
   "t_mean": 0.08729705823781075
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    82.4,
    75.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.056173771028026724
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -80.8,
    75.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.22216288648440422
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    28.0,
    75.0,
    -50.4
   ],
   "estimated_pct": 0.9404319537643142,
   "t_mean": 0.4091212849255493
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    82.4,
    75.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.2539760431422402
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -26.4,
    75.0,
    -16.8
   ],
   "estimated_pct": 0.37323510721690817,
   "t_mean": 0.5488160366796038
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -72.8,
    -46.0,
    16.8
   ],
   "estimated_pct": 0.0581526692720864,
   "t_mean": 0.17411691896211015
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.4,
    -46.0,
    50.4
   ],
   "estimated_pct": 0.16785376706162175,
   "t_mean": 0.16391088633708878
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    90.4,
    -46.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.27579130611567076
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -72.8,
    -46.0,
    -50.4
   ],
   "estimated_pct": 0.23954938809068785,
   "t_mean": 0.2729887884666461
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    36.0,
    -46.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.23986075499355683
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    90.4,
    -46.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.11489286816592936
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.4,
    -46.0,
    -16.8
   ],
   "estimated_pct": 1.19365825596607,
   "t_mean": 0.40536210002664286
  }
 ],
 "median_tsnr_head": 17.68638399325704
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 6:17.62
	Maximum resident set size (kbytes): 3686576
simulated 3632 readouts in 358 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 6:17.59
hcp default: recon 41.2 s, {"fit_s": 0.38809955096803606, "fits": 8, "apply_s": 1.0127133885398507, "applies": 194, "peak_rss_GiB": 2.213897705078125, "peak_vram_GiB": 0.4841651916503906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_ts_main.npz
TIMESPLIT total 41.2 s, calibration maps 4.1 s, field from pair 0.4 s, 50 units solved in 12.2 s
```
