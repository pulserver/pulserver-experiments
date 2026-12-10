# lam3d cheap activation series (thermal-only): laminar 3D, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. A 3-volume scan of the same chain is simulated (allfx ACT_BASE=3, act.simulate_short): its prep and its last (steady-state) volume, and the patches' activation change over that volume. The 26-volume series is that volume repeated, the change added on the 'on' volumes, and a fresh thermal-noise draw for every readout. The tSNR here is THERMAL-ONLY; motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: drop 2, blocks of 6.
```
EPI TE 34.34 ms
EPI volume TR 85169.4 ms, time between excitations 91.58 ms
ACT: grey matter T1 1.781 s, 4041452 entries; brain 13603860
ACT: placed at constraint level 2: field < 100 Hz, offset 0.1 of the brain radius, spacing 8 mm, partners 4 / 6 mm apart, partners on brain required: True
ACT patch 1 % (posterior): centre [-53.2, 17.8, -0.7] mm, 506 brain entries, partners [[18.8, 17.8, -0.8], [90.8, 17.8, -0.8], [-89.2, 17.8, 15.2], [-17.2, 17.8, 15.2], [54.8, 17.8, 15.2]]
ACT patch 2 % (posterior): centre [53.2, 16.8, -0.7] mm, 565 brain entries, partners [[-90.8, 16.8, -0.8], [-18.8, 16.8, -0.8], [17.2, 16.8, 15.2], [89.2, 16.8, 15.2], [-54.8, 16.8, 15.2]]
ACT patch 4 % (posterior): centre [-54.2, 31.8, 0.3] mm, 612 brain entries, partners [[17.8, 31.8, 0.2], [89.8, 31.8, 0.2], [-90.2, 31.8, -15.8], [-18.2, 31.8, -15.8], [53.8, 31.8, -15.8]]
ACT patch 8 % (posterior): centre [54.8, 26.7, 0.7] mm, 668 brain entries, partners [[-89.2, 26.7, 0.8], [-17.2, 26.7, 0.8], [18.8, 26.7, -15.2], [90.8, 26.7, -15.2], [-53.2, 26.7, -15.2]]
ACT patch 4 % (frontal location check): centre [-54.8, -23.2, 0.7] mm, 664 brain entries, partners [[17.2, -23.2, 0.8], [89.2, -23.2, 0.8], [-90.8, -23.2, -15.2], [-18.8, -23.2, -15.2], [53.2, -23.2, -15.2]]
ACT: 26 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25], TE 34.34 ms
ACT_BASE: prep + volume 2 of a 3-volume scan played; 26 volumes built from it, the patch change added to 12
ACT: simulator signal change per patch [0.305, 0.59, 1.158, 2.208, 1.146] %
```
## plain
```
{
 "volumes": 24,
 "dropped": 2,
 "on": 12,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.3054499626159668,
   "region": "posterior",
   "estimated_pct": 0.40101579824932737,
   "t_mean": 0.5335809823066671,
   "t_max": 3.552268326753218,
   "voxels": 198
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 0.5901455879211426,
   "region": "posterior",
   "estimated_pct": 0.9548306812847009,
   "t_mean": 0.954436734283431,
   "t_max": 4.001595097787849,
   "voxels": 205
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.1576056480407715,
   "region": "posterior",
   "estimated_pct": 2.5876668639940608,
   "t_mean": 4.065723123917338,
   "t_max": 10.198813251200894,
   "voxels": 199
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 2.207791805267334,
   "region": "posterior",
   "estimated_pct": 4.486340863209373,
   "t_mean": 5.293952614784274,
   "t_max": 17.502150710254654,
   "voxels": 193
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.1455178260803223,
   "region": "frontal location check",
   "estimated_pct": 2.1866714949999015,
   "t_mean": 2.8851479874426125,
   "t_max": 10.078772931022012,
   "voxels": 205
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    18.8,
    17.8,
    -0.8
   ],
   "estimated_pct": 0.20540175446007547,
   "t_mean": 0.1541462766952042
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    90.8,
    17.8,
    -0.8
   ],
   "estimated_pct": -0.03166559936529013,
   "t_mean": 0.04046479591873405
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -89.2,
    17.8,
    15.2
   ],
   "estimated_pct": 0.10732913559185266,
   "t_mean": 0.11588862669816462
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -17.2,
    17.8,
    15.2
   ],
   "estimated_pct": 0.10234656377632022,
   "t_mean": 0.14518423874499228
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    54.8,
    17.8,
    15.2
   ],
   "estimated_pct": 0.11067552922551054,
   "t_mean": 0.25856102430760414
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -90.8,
    16.8,
    -0.8
   ],
   "estimated_pct": 0.0009326274306462319,
   "t_mean": 0.007986550255454604
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -18.8,
    16.8,
    -0.8
   ],
   "estimated_pct": -0.026578574598502366,
   "t_mean": -0.00845986762636483
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    17.2,
    16.8,
    15.2
   ],
   "estimated_pct": -0.11832483810631882,
   "t_mean": -0.23388647417041863
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    89.2,
    16.8,
    15.2
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.14668681292569993
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -54.8,
    16.8,
    15.2
   ],
   "estimated_pct": 0.02220670259241493,
   "t_mean": -0.050161915341202463
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    17.8,
    31.8,
    0.2
   ],
   "estimated_pct": -0.07362803061173664,
   "t_mean": -0.06666600102569274
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.8,
    31.8,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.10950782607385753
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -90.2,
    31.8,
    -15.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.013838597361866819
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.2,
    31.8,
    -15.8
   ],
   "estimated_pct": 0.36006436169577394,
   "t_mean": 0.24342192247933928
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    53.8,
    31.8,
    -15.8
   ],
   "estimated_pct": 0.0780132120152119,
   "t_mean": 0.10196237238944095
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -89.2,
    26.7,
    0.8
   ],
   "estimated_pct": -0.05996668136727081,
   "t_mean": -0.1552949897940916
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -17.2,
    26.7,
    0.8
   ],
   "estimated_pct": -0.14681303059460796,
   "t_mean": -0.12687830488854823
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    18.8,
    26.7,
    -15.2
   ],
   "estimated_pct": -0.0307083513841677,
   "t_mean": -0.019344197669118223
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    90.8,
    26.7,
    -15.2
   ],
   "estimated_pct": -0.09300568919684996,
   "t_mean": -0.1387489295385579
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -53.2,
    26.7,
    -15.2
   ],
   "estimated_pct": 0.0007824767061486477,
   "t_mean": 0.012663451662720033
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    17.2,
    -23.2,
    0.8
   ],
   "estimated_pct": 0.3113685920559809,
   "t_mean": 0.2040031188239494
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.2,
    -23.2,
    0.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0480596327721786
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -90.8,
    -23.2,
    -15.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.016812599691418306
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.8,
    -23.2,
    -15.2
   ],
   "estimated_pct": 0.08403309435131684,
   "t_mean": 0.00018268970977972643
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    53.2,
    -23.2,
    -15.2
   ],
   "estimated_pct": -0.1038769927585723,
   "t_mean": -0.11476030536172084
  }
 ],
 "median_tsnr_head": 52.522723961666244
}```
## realigned
```
{
 "volumes": 24,
 "dropped": 2,
 "on": 12,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.3054499626159668,
   "region": "posterior",
   "estimated_pct": 0.5918468086706752,
   "t_mean": 0.6609622863927975,
   "t_max": 5.583182783196954,
   "voxels": 198
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 0.5901455879211426,
   "region": "posterior",
   "estimated_pct": 0.9498524917865507,
   "t_mean": 0.7777948688245939,
   "t_max": 4.5744534607967235,
   "voxels": 205
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.1576056480407715,
   "region": "posterior",
   "estimated_pct": 2.5809415586134827,
   "t_mean": 3.3721041486801004,
   "t_max": 10.14018490767839,
   "voxels": 199
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 2.207791805267334,
   "region": "posterior",
   "estimated_pct": 4.443133555060604,
   "t_mean": 4.289894577535101,
   "t_max": 14.38007137809239,
   "voxels": 193
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.1455178260803223,
   "region": "frontal location check",
   "estimated_pct": 2.136988864941822,
   "t_mean": 2.3022255112377485,
   "t_max": 8.691321657609473,
   "voxels": 205
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    18.8,
    17.8,
    -0.8
   ],
   "estimated_pct": 0.31406742630201856,
   "t_mean": 0.1944952903020929
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    90.8,
    17.8,
    -0.8
   ],
   "estimated_pct": -0.01532499685483213,
   "t_mean": 0.006402963528714746
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -89.2,
    17.8,
    15.2
   ],
   "estimated_pct": 0.10849242213365218,
   "t_mean": -0.05740936481089873
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -17.2,
    17.8,
    15.2
   ],
   "estimated_pct": 0.08589885650961329,
   "t_mean": 0.13829386122282178
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    54.8,
    17.8,
    15.2
   ],
   "estimated_pct": 0.17347391945975016,
   "t_mean": 0.28324307897826617
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -90.8,
    16.8,
    -0.8
   ],
   "estimated_pct": -0.0015001651295804945,
   "t_mean": 0.015564944824910335
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -18.8,
    16.8,
    -0.8
   ],
   "estimated_pct": 0.04048461412900796,
   "t_mean": 0.026953087650056867
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    17.2,
    16.8,
    15.2
   ],
   "estimated_pct": -0.13154875788051384,
   "t_mean": -0.20551361365630813
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    89.2,
    16.8,
    15.2
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.039198319490850904
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -54.8,
    16.8,
    15.2
   ],
   "estimated_pct": 0.03237006134132636,
   "t_mean": -0.034628662370183354
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    17.8,
    31.8,
    0.2
   ],
   "estimated_pct": -0.07432049161329443,
   "t_mean": -0.06763636801903673
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.8,
    31.8,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.0782988482894213
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -90.2,
    31.8,
    -15.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.051234657206207575
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.2,
    31.8,
    -15.8
   ],
   "estimated_pct": 0.5229470447750089,
   "t_mean": 0.302665203981997
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    53.8,
    31.8,
    -15.8
   ],
   "estimated_pct": 0.1317037980501565,
   "t_mean": 0.1305006530252639
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -89.2,
    26.7,
    0.8
   ],
   "estimated_pct": -0.06092377256778104,
   "t_mean": -0.11104597775959699
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -17.2,
    26.7,
    0.8
   ],
   "estimated_pct": 0.053154171724770126,
   "t_mean": 0.025797429032787613
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    18.8,
    26.7,
    -15.2
   ],
   "estimated_pct": 0.0300855168587538,
   "t_mean": 0.04730191290739736
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    90.8,
    26.7,
    -15.2
   ],
   "estimated_pct": -0.1439570478004792,
   "t_mean": -0.14802597089298264
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -53.2,
    26.7,
    -15.2
   ],
   "estimated_pct": 0.010607696113476117,
   "t_mean": -0.01632289092560919
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    17.2,
    -23.2,
    0.8
   ],
   "estimated_pct": 0.2479076679609386,
   "t_mean": 0.09512939002725061
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.2,
    -23.2,
    0.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.020473375115578053
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -90.8,
    -23.2,
    -15.2
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.008012587726673362
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.8,
    -23.2,
    -15.2
   ],
   "estimated_pct": -0.01588433652195464,
   "t_mean": -0.07441221407560533
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    53.2,
    -23.2,
    -15.2
   ],
   "estimated_pct": -0.0692478386260937,
   "t_mean": -0.07317773894387035
  }
 ],
 "median_tsnr_head": 53.06466263952693
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 18:18.87
	Maximum resident set size (kbytes): 30889832
simulated 59672 readouts in 893 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 18:18.84
lam3d default: recon 151.0 s, {"fit_s": 0.45227601495571434, "fits": 1, "apply_s": 3.586520287906751, "applies": 26, "peak_rss_GiB": 7.818092346191406, "peak_vram_GiB": 5.476105213165283} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/lam3d_tscheap_main.npz
TIMESPLIT total 151.0 s, calibration maps 7.7 s, field from pair 0.4 s, 58 units solved in 52.9 s
```
