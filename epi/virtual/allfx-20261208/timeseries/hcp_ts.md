# hcp time series: block activation, all effects, pulserver main 47d0b33 (GRAPPA default), 12 VC

allfx.py ACT=1 (act.py): R2-prime drop in grey-matter patches, two simulator players by volume state; tsact.py: OLS fit of [1, block] per voxel (numpy.linalg.lstsq; a harness metric), tSNR = mean / residual std.

## placement and design
```
ACT: grey matter T1 1.781 s, 125180 entries; brain 746600
ACT patch 0.25 %: centre [-23.0, 49.0, 16.8] mm, 60 grey-matter entries, partners [[85.8, 49.0, 16.8], [-77.4, 49.0, 50.4], [31.4, 49.0, 50.4], [85.8, 49.0, -50.4], [-23.0, 49.0, -50.4], [31.4, 49.0, -16.8], [-77.4, 49.0, -16.8]]
ACT patch 0.5 %: centre [27.0, 48.0, 16.8] mm, 57 grey-matter entries, partners [[-81.8, 48.0, 16.8], [-27.4, 48.0, 50.4], [81.4, 48.0, 50.4], [-81.8, 48.0, -50.4], [27.0, 48.0, -50.4], [81.4, 48.0, -16.8], [-27.4, 48.0, -16.8]]
ACT patch 1 %: centre [37.0, -61.0, 16.8] mm, 43 grey-matter entries, partners [[-71.8, -61.0, 16.8], [-17.4, -61.0, 50.4], [91.4, -61.0, 50.4], [-71.8, -61.0, -50.4], [37.0, -61.0, -50.4], [91.4, -61.0, -16.8], [-17.4, -61.0, -16.8]]
ACT patch 2 %: centre [-22.0, -78.0, 16.8] mm, 53 grey-matter entries, partners [[86.8, -78.0, 16.8], [-76.4, -78.0, 50.4], [32.4, -78.0, 50.4], [86.8, -78.0, -50.4], [-22.0, -78.0, -50.4], [32.4, -78.0, -16.8], [-76.4, -78.0, -16.8]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 24.88 ms
ACT: readouts 1772:2144 (volume 1772): patch change |d| 3.173e-08 of |s| 2.122e-04
ACT: readouts 2516:2888 (volume 2516): patch change |d| 3.036e-08 of |s| 2.080e-04
ACT: readouts 3260:3632 (volume 3260): patch change |d| 3.037e-08 of |s| 1.957e-04
```
## recovery and leakage (values for the notes; titles carry none)
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 0.25,
   "simulated_pct": 0.25,
   "region": "patch",
   "estimated_pct": 0.04834123680258618,
   "t_mean": 0.048251938753463716,
   "t_max": 0.673769060002983,
   "voxels": 13
  },
  {
   "nominal_pct": 0.5,
   "simulated_pct": 0.5,
   "region": "patch",
   "estimated_pct": 0.19626234529639097,
   "t_mean": 0.07488183474857739,
   "t_max": 0.3379995219509402,
   "voxels": 12
  },
  {
   "nominal_pct": 1.0,
   "simulated_pct": 1.0,
   "region": "patch",
   "estimated_pct": -0.32705568183360456,
   "t_mean": -0.29101827104516764,
   "t_max": 0.1900306754978401,
   "voxels": 11
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 2.0,
   "region": "patch",
   "estimated_pct": 0.04393432199728846,
   "t_mean": 0.04830011630323184,
   "t_max": 0.719163610485331,
   "voxels": 13
  }
 ],
 "leakage": [
  {
   "source_pct": 0.25,
   "partner_mm": [
    85.8,
    49.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.4494594910577196
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -77.4,
    49.0,
    50.4
   ],
   "estimated_pct": 1.549490686348804,
   "t_mean": 0.4522481012479328
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    31.4,
    49.0,
    50.4
   ],
   "estimated_pct": 0.7110427731201814,
   "t_mean": 0.40187282637482036
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    85.8,
    49.0,
    -50.4
   ],
   "estimated_pct": 0.00545081891124898,
   "t_mean": 0.048202134730880135
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -23.0,
    49.0,
    -50.4
   ],
   "estimated_pct": 0.3347176801642245,
   "t_mean": 0.5664075481065083
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    31.4,
    49.0,
    -16.8
   ],
   "estimated_pct": -0.6566045609632211,
   "t_mean": -0.45033350122000126
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -77.4,
    49.0,
    -16.8
   ],
   "estimated_pct": 1.2414233528207803,
   "t_mean": 0.28425321213506693
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -81.8,
    48.0,
    16.8
   ],
   "estimated_pct": 0.011362437683363388,
   "t_mean": 0.06770500581778661
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -27.4,
    48.0,
    50.4
   ],
   "estimated_pct": 0.15729068836281607,
   "t_mean": 0.18692871481518114
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    81.4,
    48.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5826444134048957
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -81.8,
    48.0,
    -50.4
   ],
   "estimated_pct": 0.5607585709810834,
   "t_mean": 0.10388664434042
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    27.0,
    48.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.009251387416140419
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    81.4,
    48.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.11242710966559799
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -27.4,
    48.0,
    -16.8
   ],
   "estimated_pct": -0.11625853053501888,
   "t_mean": -0.07307631826308107
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -71.8,
    -61.0,
    16.8
   ],
   "estimated_pct": 1.4998904041865933,
   "t_mean": 0.9758040303666401
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -17.4,
    -61.0,
    50.4
   ],
   "estimated_pct": 0.8164550756975675,
   "t_mean": 0.5397161019979401
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    91.4,
    -61.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.2568809954689599
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -71.8,
    -61.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.05574497331159572
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    37.0,
    -61.0,
    -50.4
   ],
   "estimated_pct": 0.09815853853499967,
   "t_mean": 0.09556593233643937
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    91.4,
    -61.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3562927309069344
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -17.4,
    -61.0,
    -16.8
   ],
   "estimated_pct": 0.17749721278828615,
   "t_mean": 0.13842847961733515
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    86.8,
    -78.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.005136417496168954
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -76.4,
    -78.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.7683857160497323
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    32.4,
    -78.0,
    50.4
   ],
   "estimated_pct": 1.7612017508251618,
   "t_mean": 0.3614141227330633
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    86.8,
    -78.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.09503077459946271
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -22.0,
    -78.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.46476347395770934
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    32.4,
    -78.0,
    -16.8
   ],
   "estimated_pct": 1.3275997019945176,
   "t_mean": 0.11074697362095484
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -76.4,
    -78.0,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.03444507543145043
  }
 ],
 "median_tsnr_head": 17.425239471880005
}```
## sim and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 5:57.69
	Maximum resident set size (kbytes): 3678528
simulated 3632 readouts in 337 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 5:57.67
	Maximum resident set size (kbytes): 3678528
hcp default: recon 39.0 s, {"fit_s": 0.405718756839633, "fits": 8, "apply_s": 1.0408756420947611, "applies": 194, "peak_rss_GiB": 2.235107421875, "peak_vram_GiB": 0.4841651916503906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_ts_main.npz
TIMESPLIT total 39.0 s, calibration maps 2.0 s, field from pair 0.4 s, 50 units solved in 10.2 s
```
