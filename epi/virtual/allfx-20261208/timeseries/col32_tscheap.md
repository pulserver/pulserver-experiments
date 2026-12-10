# col32 cheap activation series (thermal-only): columnar 3D aniso Rz2, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. A 3-volume scan of the same chain is simulated (allfx ACT_BASE=3, act.simulate_short): its prep and its last (steady-state) volume, and the patches' activation change over that volume. The 26-volume series is that volume repeated, the change added on the 'on' volumes, and a fresh thermal-noise draw for every readout. The tSNR here is THERMAL-ONLY; motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: drop 2, blocks of 6.
```
EPI TE 28.00 ms
EPI volume TR 141065.3 ms, time between excitations 67.56 ms
ACT: grey matter T1 1.781 s, 3459584 entries; brain 11572040
ACT: placed at constraint level 4: field < 100 Hz, offset 0.1 of the brain radius, spacing 8 mm, partners 4 / 6 mm apart, partners on brain required: False
ACT patch 1 % (posterior): centre [24.8, 80.2, 0.3] mm, 652 brain entries, partners [[78.8, 80.2, 0.2], [-83.2, 80.2, 0.2], [-29.2, 80.2, 0.2], [-2.2, 80.2, -12.6], [51.8, 80.2, -12.6], [105.8, 80.2, -12.6], [-56.2, 80.2, -12.6]]
ACT patch 2 % (posterior): centre [-37.2, 62.2, 0.3] mm, 675 brain entries, partners [[16.8, 62.2, 0.2], [70.8, 62.2, 0.2], [-91.2, 62.2, 0.2], [-64.2, 62.2, -12.6], [-10.2, 62.2, -12.6], [43.8, 62.2, -12.6], [97.8, 62.2, -12.6]]
ACT patch 4 % (posterior): centre [-47.2, 56.2, -0.7] mm, 529 brain entries, partners [[6.8, 56.2, -0.8], [60.8, 56.2, -0.8], [-101.2, 56.2, -0.8], [-74.2, 56.2, 12.0], [-20.2, 56.2, 12.0], [33.8, 56.2, 12.0], [87.8, 56.2, 12.0]]
ACT patch 8 % (posterior): centre [3.3, 82.8, -0.3] mm, 719 brain entries, partners [[57.2, 82.8, -0.2], [-104.8, 82.8, -0.2], [-50.8, 82.8, -0.2], [-23.8, 82.8, 12.6], [30.2, 82.8, 12.6], [84.2, 82.8, 12.6], [-77.8, 82.8, 12.6]]
ACT patch 4 % (frontal location check): centre [50.2, -51.8, -0.7] mm, 656 brain entries, partners [[104.2, -51.8, -0.8], [-57.8, -51.8, -0.8], [-3.8, -51.8, -0.8], [23.2, -51.8, 12.0], [77.2, -51.8, 12.0], [-84.8, -51.8, 12.0], [-30.8, -51.8, 12.0]]
ACT: 26 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25], TE 28.00 ms
ACT_BASE: prep + volume 2 of a 3-volume scan played; 26 volumes built from it, the patch change added to 12
ACT: simulator signal change per patch [0.323, 0.637, 1.312, 2.567, 1.282] %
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
   "simulated_pct": 0.3232598304748535,
   "region": "posterior",
   "estimated_pct": 0.6214895609089727,
   "t_mean": 1.5811561130469425,
   "t_max": 6.087835133732755,
   "voxels": 428
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 0.6372809410095215,
   "region": "posterior",
   "estimated_pct": 1.3560174272543049,
   "t_mean": 2.3593101800409553,
   "t_max": 9.127826377497515,
   "voxels": 428
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.3120174407958984,
   "region": "posterior",
   "estimated_pct": 2.1758496285558526,
   "t_mean": 4.8862721027642895,
   "t_max": 12.160093635263566,
   "voxels": 428
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 2.566671371459961,
   "region": "posterior",
   "estimated_pct": 5.670065685009364,
   "t_mean": 12.810988225465127,
   "t_max": 31.28633294227479,
   "voxels": 428
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.2824416160583496,
   "region": "frontal location check",
   "estimated_pct": 2.4579790454652657,
   "t_mean": 5.210813400548563,
   "t_max": 14.841623689196046,
   "voxels": 428
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    78.8,
    80.2,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.042681476582435325
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -83.2,
    80.2,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.08803365907867339
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -29.2,
    80.2,
    0.2
   ],
   "estimated_pct": -0.019321176102822454,
   "t_mean": -0.04416657236636295
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -2.2,
    80.2,
    -12.6
   ],
   "estimated_pct": -0.15768273514459483,
   "t_mean": -0.30709044367008953
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    51.8,
    80.2,
    -12.6
   ],
   "estimated_pct": 0.11822109835047685,
   "t_mean": 0.15256640824709244
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    105.8,
    80.2,
    -12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1290815859952709
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -56.2,
    80.2,
    -12.6
   ],
   "estimated_pct": 0.07610713934536603,
   "t_mean": 0.07309518668914722
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    16.8,
    62.2,
    0.2
   ],
   "estimated_pct": -0.03627974467788955,
   "t_mean": -0.040748753517301575
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    70.8,
    62.2,
    0.2
   ],
   "estimated_pct": -0.016578937636061077,
   "t_mean": -0.0020005119786503365
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -91.2,
    62.2,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.0697279677391526
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -64.2,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.002407101491558324,
   "t_mean": 0.02526145919662411
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -10.2,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.044793764727678376,
   "t_mean": 0.012070344167688854
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    43.8,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.0018526882743428509,
   "t_mean": 0.016220839691940818
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    97.8,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.05585278659261769
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    6.8,
    56.2,
    -0.8
   ],
   "estimated_pct": -0.010220626966504765,
   "t_mean": -0.04132363662187904
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    60.8,
    56.2,
    -0.8
   ],
   "estimated_pct": -0.04774521546632149,
   "t_mean": -0.02053165248995398
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -101.2,
    56.2,
    -0.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.12303966108931061
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -74.2,
    56.2,
    12.1
   ],
   "estimated_pct": 0.040737851021024424,
   "t_mean": 0.0848284376080644
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -20.2,
    56.2,
    12.1
   ],
   "estimated_pct": -0.031009681021527884,
   "t_mean": -0.06425823556262986
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    33.8,
    56.2,
    12.1
   ],
   "estimated_pct": -0.1921001722919784,
   "t_mean": -0.1459097702667203
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    87.8,
    56.2,
    12.1
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.16282651039145207
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    57.2,
    82.8,
    -0.2
   ],
   "estimated_pct": 0.01850279524225182,
   "t_mean": 0.013806758458212061
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -104.8,
    82.8,
    -0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.05445773866163537
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -50.8,
    82.8,
    -0.2
   ],
   "estimated_pct": 0.03423844377861747,
   "t_mean": 0.09592044606040347
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -23.8,
    82.8,
    12.6
   ],
   "estimated_pct": 0.08938212316613545,
   "t_mean": 0.16863397036675937
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    30.2,
    82.8,
    12.6
   ],
   "estimated_pct": -0.05043958027826423,
   "t_mean": 0.04671654645854921
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    84.2,
    82.8,
    12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.03697273707994493
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -77.8,
    82.8,
    12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.13522910923220938
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    104.2,
    -51.8,
    -0.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.09967744053721668
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -57.8,
    -51.8,
    -0.8
   ],
   "estimated_pct": 0.03628928764243737,
   "t_mean": 0.09014938207544985
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -3.8,
    -51.8,
    -0.8
   ],
   "estimated_pct": 0.09773557195978529,
   "t_mean": 0.1530448728490316
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    23.2,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.06944622408458603,
   "t_mean": 0.0861335045166672
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    77.2,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.047414214538361144
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -84.8,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.03200410311477191
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -30.8,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.006521912167374234,
   "t_mean": 0.008598804085418
  }
 ],
 "median_tsnr_head": 54.99597593875414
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
   "simulated_pct": 0.3232598304748535,
   "region": "posterior",
   "estimated_pct": 0.5521240108688916,
   "t_mean": 0.930927484102168,
   "t_max": 6.248705430216864,
   "voxels": 428
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 0.6372809410095215,
   "region": "posterior",
   "estimated_pct": 1.3825347666341357,
   "t_mean": 1.589822400567792,
   "t_max": 6.1979287593392804,
   "voxels": 428
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.3120174407958984,
   "region": "posterior",
   "estimated_pct": 2.1246056888443663,
   "t_mean": 3.1295140134412187,
   "t_max": 9.475822176369755,
   "voxels": 428
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 2.566671371459961,
   "region": "posterior",
   "estimated_pct": 5.7144690939855165,
   "t_mean": 8.39065443931173,
   "t_max": 22.829362513169794,
   "voxels": 428
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.2824416160583496,
   "region": "frontal location check",
   "estimated_pct": 2.4370263646292916,
   "t_mean": 3.3559452928605435,
   "t_max": 10.20461075302029,
   "voxels": 428
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    78.8,
    80.2,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.03291874685438945
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -83.2,
    80.2,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.18910950939355128
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -29.2,
    80.2,
    0.2
   ],
   "estimated_pct": -0.05701548586831143,
   "t_mean": -0.10337352163572329
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -2.2,
    80.2,
    -12.6
   ],
   "estimated_pct": -0.14758430211323745,
   "t_mean": -0.16430618455350682
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    51.8,
    80.2,
    -12.6
   ],
   "estimated_pct": 0.3912298264339352,
   "t_mean": 0.21866112784795486
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    105.8,
    80.2,
    -12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.05803976982286858
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -56.2,
    80.2,
    -12.6
   ],
   "estimated_pct": -0.12814567751947228,
   "t_mean": -0.25686567031406166
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    16.8,
    62.2,
    0.2
   ],
   "estimated_pct": 0.015145206369577743,
   "t_mean": 0.038748619177347454
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    70.8,
    62.2,
    0.2
   ],
   "estimated_pct": 0.0748180533533806,
   "t_mean": 0.02487385502511671
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -91.2,
    62.2,
    0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.09397334759955656
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -64.2,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.08506995334499204,
   "t_mean": 0.07898043937234328
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -10.2,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.19590254353668565,
   "t_mean": 0.08093999952998697
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    43.8,
    62.2,
    -12.6
   ],
   "estimated_pct": -0.03725847355344944,
   "t_mean": -0.04039709379402539
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    97.8,
    62.2,
    -12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.10927349372329424
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    6.8,
    56.2,
    -0.8
   ],
   "estimated_pct": -0.09160297399032725,
   "t_mean": -0.07219321633162952
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    60.8,
    56.2,
    -0.8
   ],
   "estimated_pct": -0.04078143220618664,
   "t_mean": 0.005232561100383524
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -101.2,
    56.2,
    -0.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.08340248407723531
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -74.2,
    56.2,
    12.1
   ],
   "estimated_pct": 0.07860755722412135,
   "t_mean": 0.07364967378593472
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -20.2,
    56.2,
    12.1
   ],
   "estimated_pct": -0.10430583591185524,
   "t_mean": -0.10522162082946314
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    33.8,
    56.2,
    12.1
   ],
   "estimated_pct": -0.23265224320178562,
   "t_mean": -0.12002723746233243
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    87.8,
    56.2,
    12.1
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.1035114448690257
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    57.2,
    82.8,
    -0.2
   ],
   "estimated_pct": -0.0032096573703867368,
   "t_mean": -0.04025868543969004
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -104.8,
    82.8,
    -0.2
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.08098746088544118
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -50.8,
    82.8,
    -0.2
   ],
   "estimated_pct": -0.11105196556339057,
   "t_mean": -0.1176627716181404
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -23.8,
    82.8,
    12.6
   ],
   "estimated_pct": 0.15623613478579912,
   "t_mean": 0.11504288443936135
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    30.2,
    82.8,
    12.6
   ],
   "estimated_pct": 0.019741317965750464,
   "t_mean": -0.07949438398745376
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    84.2,
    82.8,
    12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.24851894633892682
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -77.8,
    82.8,
    12.6
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.043946116655653046
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    104.2,
    -51.8,
    -0.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0826942789704312
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -57.8,
    -51.8,
    -0.8
   ],
   "estimated_pct": 0.029530842376009458,
   "t_mean": 0.042139246703602196
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -3.8,
    -51.8,
    -0.8
   ],
   "estimated_pct": 0.08826683299037896,
   "t_mean": 0.08454387485623077
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    23.2,
    -51.8,
    12.1
   ],
   "estimated_pct": -0.08290397427821262,
   "t_mean": -0.05904746985898417
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    77.2,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1262177742864691
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -84.8,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.12256740848755114
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -30.8,
    -51.8,
    12.1
   ],
   "estimated_pct": 0.22266823217752843,
   "t_mean": 0.11668345339268238
  }
 ],
 "median_tsnr_head": 55.54134686280448
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 26:41.01
	Maximum resident set size (kbytes): 29869640
simulated 61908 readouts in 1368 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 26:40.98
col32 default: recon 211.8 s, {"fit_s": 0.695360261015594, "fits": 1, "apply_s": 5.6509347322862595, "applies": 26, "peak_rss_GiB": 11.644874572753906, "peak_vram_GiB": 7.7739667892456055} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col32_tscheap_main.npz
TIMESPLIT total 211.8 s, calibration maps 9.1 s, field from pair 0.3 s, 50 units solved in 67.2 s
```
