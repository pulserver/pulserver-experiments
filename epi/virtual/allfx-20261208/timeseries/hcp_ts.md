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
```
## recovery and leakage (values for the notes; titles carry none)
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "true_pct": 0.25,
   "estimated_pct": 2.2542253516047674,
   "t_mean": 0.8146669538490711,
   "t_max": 3.7055678362054305,
   "voxels": 457
  },
  {
   "true_pct": 0.5,
   "estimated_pct": 2.384001927255253,
   "t_mean": 0.765857264906733,
   "t_max": 4.147300392610129,
   "voxels": 456
  },
  {
   "true_pct": 1.0,
   "estimated_pct": -3.0310209649359456,
   "t_mean": -2.05765419411764,
   "t_max": 5.47904103891023,
   "voxels": 457
  },
  {
   "true_pct": 2.0,
   "estimated_pct": -0.32897547972564056,
   "t_mean": -0.3204970453637792,
   "t_max": 17.738721138604216,
   "voxels": 457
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
   "estimated_pct": -1.487400424426538,
   "t_mean": -7.161551478636558
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -77.4,
    49.0,
    50.4
   ],
   "estimated_pct": -6.079475017894204,
   "t_mean": -2.8314778315262177
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    31.4,
    49.0,
    50.4
   ],
   "estimated_pct": 5.927050938881456,
   "t_mean": 2.722763403740685
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    85.8,
    49.0,
    -50.4
   ],
   "estimated_pct": -5.417329638886235,
   "t_mean": -4.676465255256151
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -23.0,
    49.0,
    -50.4
   ],
   "estimated_pct": 1.7009294928547722,
   "t_mean": 1.136657557848736
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    31.4,
    49.0,
    -16.8
   ],
   "estimated_pct": -7.640782502444158,
   "t_mean": -4.31050303930218
  },
  {
   "source_pct": 0.25,
   "partner_mm": [
    -77.4,
    49.0,
    -16.8
   ],
   "estimated_pct": -6.6868551340188835,
   "t_mean": -1.1762396007948128
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -81.8,
    48.0,
    16.8
   ],
   "estimated_pct": 0.05524383262034865,
   "t_mean": -2.0100052597082434
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -27.4,
    48.0,
    50.4
   ],
   "estimated_pct": -5.062030683919774,
   "t_mean": -2.5014124908311173
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    81.4,
    48.0,
    50.4
   ],
   "estimated_pct": 0.2024950813662871,
   "t_mean": -1.3895200357536794
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -81.8,
    48.0,
    -50.4
   ],
   "estimated_pct": -0.34915522083730266,
   "t_mean": -0.41579443037817254
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    27.0,
    48.0,
    -50.4
   ],
   "estimated_pct": 0.5199855059315454,
   "t_mean": -0.37263097408566576
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    81.4,
    48.0,
    -16.8
   ],
   "estimated_pct": -6.726042691078291,
   "t_mean": -4.292453428065577
  },
  {
   "source_pct": 0.5,
   "partner_mm": [
    -27.4,
    48.0,
    -16.8
   ],
   "estimated_pct": 6.5748497312298095,
   "t_mean": 3.7007695054541685
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -71.8,
    -61.0,
    16.8
   ],
   "estimated_pct": -7.3380456014281235,
   "t_mean": -3.9776241334521756
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -17.4,
    -61.0,
    50.4
   ],
   "estimated_pct": 0.1684588549751613,
   "t_mean": 0.03644229880613005
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    91.4,
    -61.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.37655431476777584
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -71.8,
    -61.0,
    -50.4
   ],
   "estimated_pct": 0.1248196732306245,
   "t_mean": -0.16763682227580726
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    37.0,
    -61.0,
    -50.4
   ],
   "estimated_pct": 2.050023102712819,
   "t_mean": 0.6148614255084971
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    91.4,
    -61.0,
    -16.8
   ],
   "estimated_pct": -1.707222835328348,
   "t_mean": -1.5913751175143864
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -17.4,
    -61.0,
    -16.8
   ],
   "estimated_pct": -7.211108832249116,
   "t_mean": -2.5656292795131725
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    86.8,
    -78.0,
    16.8
   ],
   "estimated_pct": -0.04872848263065877,
   "t_mean": -1.6860555184557044
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -76.4,
    -78.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.04112706294529621
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    32.4,
    -78.0,
    50.4
   ],
   "estimated_pct": 5.708953616093224,
   "t_mean": 1.2068433364722622
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    86.8,
    -78.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.014747986403219445
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -22.0,
    -78.0,
    -50.4
   ],
   "estimated_pct": -0.45519907101339774,
   "t_mean": 0.4159247228777527
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    32.4,
    -78.0,
    -16.8
   ],
   "estimated_pct": -0.9156001055650491,
   "t_mean": -1.3528307213423962
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -76.4,
    -78.0,
    -16.8
   ],
   "estimated_pct": -2.6609549602597724,
   "t_mean": -2.6840454548792727
  }
 ],
 "median_tsnr_head": 12.778028057321693
}```
## sim and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 11:25.49
	Maximum resident set size (kbytes): 3637448
simulated 3632 readouts in 667 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 11:25.47
	Maximum resident set size (kbytes): 3637448
hcp default: recon 36.9 s, {"fit_s": 0.4073657188564539, "fits": 8, "apply_s": 1.062315870076418, "applies": 194, "peak_rss_GiB": 2.2340087890625, "peak_vram_GiB": 0.4841651916503906} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_ts_main.npz
TIMESPLIT total 36.9 s, calibration maps 2.3 s, field from pair 0.4 s, 50 units solved in 10.6 s
```
