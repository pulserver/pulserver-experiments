# caipi2mm cheap activation series (thermal-only): 3D 2 mm, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. A 3-volume scan of the same chain is simulated (allfx ACT_BASE=3, act.simulate_short): its prep and its last (steady-state) volume, and the patches' activation change over that volume. The 38-volume series is that volume repeated, the change added on the 'on' volumes, and a fresh thermal-noise draw for every readout. The tSNR here is THERMAL-ONLY; motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: drop 2, blocks of 6.
```
EPI TE 27.00 ms
EPI volume TR 75201.7 ms, time between excitations 49.54 ms
ACT: grey matter T1 1.781 s, 1279039 entries; brain 7660607
ACT: placed at constraint level 4: field < 100 Hz, offset 0.1 of the brain radius, spacing 8 mm, partners 4 / 6 mm apart, partners on brain required: False
ACT patch 1 % (posterior): centre [-69.0, 17.0, -13.0] mm, 93 brain entries, partners [[59.0, 17.0, -13.0], [123.0, 17.0, 32.0], [-5.0, 17.0, 32.0], [59.0, 17.0, 77.0], [-69.0, 17.0, 77.0], [-5.0, 17.0, -58.0], [123.0, 17.0, -58.0]]
ACT patch 2 % (posterior): centre [2.0, 66.0, -13.0] mm, 109 brain entries, partners [[-126.0, 66.0, -13.0], [-62.0, 66.0, 32.0], [66.0, 66.0, 32.0], [-126.0, 66.0, 77.0], [2.0, 66.0, 77.0], [66.0, 66.0, -58.0], [-62.0, 66.0, -58.0]]
ACT patch 4 % (posterior): centre [16.0, 56.0, -13.0] mm, 132 brain entries, partners [[-112.0, 56.0, -13.0], [-48.0, 56.0, 32.0], [80.0, 56.0, 32.0], [-112.0, 56.0, 77.0], [16.0, 56.0, 77.0], [80.0, 56.0, -58.0], [-48.0, 56.0, -58.0]]
ACT patch 8 % (posterior): centre [-10.0, 67.0, -13.0] mm, 73 brain entries, partners [[118.0, 67.0, -13.0], [-74.0, 67.0, 32.0], [54.0, 67.0, 32.0], [118.0, 67.0, 77.0], [-10.0, 67.0, 77.0], [54.0, 67.0, -58.0], [-74.0, 67.0, -58.0]]
ACT patch 4 % (frontal location check): centre [4.0, -87.0, -13.0] mm, 72 brain entries, partners [[-124.0, -87.0, -13.0], [-60.0, -87.0, 32.0], [68.0, -87.0, 32.0], [-124.0, -87.0, 77.0], [4.0, -87.0, 77.0], [68.0, -87.0, -58.0], [-60.0, -87.0, -58.0]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 27.00 ms
ACT_BASE: prep + volume 2 of a 3-volume scan played; 38 volumes built from it, the patch change added to 18
ACT: simulator signal change per patch [0.641, 1.189, 2.335, 4.863, 1.79] %
```
## plain
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.6406188011169434,
   "region": "posterior",
   "estimated_pct": 0.26941546162666496,
   "t_mean": 8.205597087261276,
   "t_max": 26.43252561728711,
   "voxels": 20
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.1891961097717285,
   "region": "posterior",
   "estimated_pct": 0.8776486386450701,
   "t_mean": 11.335324253672436,
   "t_max": 32.220319579270466,
   "voxels": 27
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.3353099822998047,
   "region": "posterior",
   "estimated_pct": 1.352617664588041,
   "t_mean": 16.156036220894077,
   "t_max": 45.554094193567444,
   "voxels": 27
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.863238334655762,
   "region": "posterior",
   "estimated_pct": 1.2582305514569654,
   "t_mean": 20.01961031153054,
   "t_max": 63.45305793169118,
   "voxels": 20
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.7897605895996094,
   "region": "frontal location check",
   "estimated_pct": -0.05859248961652277,
   "t_mean": 0.17618749961304264,
   "t_max": 12.33202142594318,
   "voxels": 20
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    59.0,
    17.0,
    -13.0
   ],
   "estimated_pct": 0.020999526962169238,
   "t_mean": 0.388881354854413
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    123.0,
    17.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0342755657554401
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -5.0,
    17.0,
    32.0
   ],
   "estimated_pct": -0.05358607749777654,
   "t_mean": -0.6396904476951905
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    59.0,
    17.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.059949259593123784
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -69.0,
    17.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.058303252634286394
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -5.0,
    17.0,
    -58.0
   ],
   "estimated_pct": -0.07791526698065547,
   "t_mean": -0.3432334460549691
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    123.0,
    17.0,
    -58.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.055060292472943057
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -126.0,
    66.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3967848309288467
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -62.0,
    66.0,
    32.0
   ],
   "estimated_pct": -0.0025356017377432018,
   "t_mean": 0.08681004852570401
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    66.0,
    66.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.44803933477495084
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -126.0,
    66.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0016960904511160188
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    2.0,
    66.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.12319259288962787
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    66.0,
    66.0,
    -58.0
   ],
   "estimated_pct": 0.022736491381386687,
   "t_mean": 0.30608989504516637
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -62.0,
    66.0,
    -58.0
   ],
   "estimated_pct": -0.017909923537494328,
   "t_mean": -0.05818467199284436
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -112.0,
    56.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.4826037557575334
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -48.0,
    56.0,
    32.0
   ],
   "estimated_pct": 0.02805679613356123,
   "t_mean": 0.3789787811861985
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    80.0,
    56.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.2569872820157213
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -112.0,
    56.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.23562405675094153
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    56.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.17364905594742985
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    80.0,
    56.0,
    -58.0
   ],
   "estimated_pct": -0.1576616056634095,
   "t_mean": -0.5120925657467785
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -48.0,
    56.0,
    -58.0
   ],
   "estimated_pct": -0.009878989702065457,
   "t_mean": -0.2362375094610698
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    118.0,
    67.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.38363786503499486
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -74.0,
    67.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.14854003290976783
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    54.0,
    67.0,
    32.0
   ],
   "estimated_pct": -0.014627405207297165,
   "t_mean": -0.23369919940019424
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    118.0,
    67.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.04642068075257053
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -10.0,
    67.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.28397364299591427
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    54.0,
    67.0,
    -58.0
   ],
   "estimated_pct": 0.047186202470622766,
   "t_mean": 0.6413717954440759
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -74.0,
    67.0,
    -58.0
   ],
   "estimated_pct": -0.0070228956614961785,
   "t_mean": -0.5672069297541846
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -124.0,
    -87.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.12649456946323173
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -60.0,
    -87.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.3370320815335986
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    68.0,
    -87.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.1659298938873075
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -124.0,
    -87.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.23350887171933618
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    4.0,
    -87.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.02403129003266786
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    68.0,
    -87.0,
    -58.0
   ],
   "estimated_pct": -0.007298685798196388,
   "t_mean": 0.03821115250874946
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -60.0,
    -87.0,
    -58.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1031621656520579
  }
 ],
 "median_tsnr_head": 344.2349813320852
}```
## realigned
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.6406188011169434,
   "region": "posterior",
   "estimated_pct": 0.2685596674644267,
   "t_mean": 7.475130254359312,
   "t_max": 22.889455123754853,
   "voxels": 20
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.1891961097717285,
   "region": "posterior",
   "estimated_pct": 0.8866784184068502,
   "t_mean": 10.748525079828628,
   "t_max": 30.03387113344053,
   "voxels": 27
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.3353099822998047,
   "region": "posterior",
   "estimated_pct": 1.3430650662880863,
   "t_mean": 15.004881217069466,
   "t_max": 43.982950609613425,
   "voxels": 27
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.863238334655762,
   "region": "posterior",
   "estimated_pct": 1.2460536305027512,
   "t_mean": 19.353676174849333,
   "t_max": 67.73394946317232,
   "voxels": 20
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.7897605895996094,
   "region": "frontal location check",
   "estimated_pct": -0.05760741771780199,
   "t_mean": 0.008672386665346555,
   "t_max": 10.813013256037685,
   "voxels": 20
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    59.0,
    17.0,
    -13.0
   ],
   "estimated_pct": 0.023921884411108818,
   "t_mean": 0.4072503097312099
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    123.0,
    17.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.028118688798954378
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -5.0,
    17.0,
    32.0
   ],
   "estimated_pct": -0.059853322747236384,
   "t_mean": -0.6852438020367927
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    59.0,
    17.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.03971113489472276
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -69.0,
    17.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1427242655157428
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -5.0,
    17.0,
    -58.0
   ],
   "estimated_pct": -0.07190800449037904,
   "t_mean": -0.28337294636179494
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    123.0,
    17.0,
    -58.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.13584644016904318
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -126.0,
    66.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5872863703621148
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -62.0,
    66.0,
    32.0
   ],
   "estimated_pct": -0.03282654386677551,
   "t_mean": -0.09310383539473863
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    66.0,
    66.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5021977593769438
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -126.0,
    66.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.030993188889193158
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    2.0,
    66.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.05690450830305894
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    66.0,
    66.0,
    -58.0
   ],
   "estimated_pct": 0.03203559796294016,
   "t_mean": 0.36906308876358473
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -62.0,
    66.0,
    -58.0
   ],
   "estimated_pct": -0.008884036870602142,
   "t_mean": -0.08883060047009253
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -112.0,
    56.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.2747772015967824
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -48.0,
    56.0,
    32.0
   ],
   "estimated_pct": 0.03369104337723354,
   "t_mean": 0.48911446865742186
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    80.0,
    56.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0475474968232441
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -112.0,
    56.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.23661762497684227
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    56.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0946507067484541
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    80.0,
    56.0,
    -58.0
   ],
   "estimated_pct": -0.09509017509610926,
   "t_mean": -0.16384183513862247
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -48.0,
    56.0,
    -58.0
   ],
   "estimated_pct": -0.006227892847913001,
   "t_mean": -0.1712524372618272
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    118.0,
    67.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5100357676047491
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -74.0,
    67.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.08680562724813448
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    54.0,
    67.0,
    32.0
   ],
   "estimated_pct": -0.0024111884732560124,
   "t_mean": -0.14447548541092506
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    118.0,
    67.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.08502867707868056
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -10.0,
    67.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.11318315958956075
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    54.0,
    67.0,
    -58.0
   ],
   "estimated_pct": 0.06468875651800593,
   "t_mean": 0.7643488435675775
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -74.0,
    67.0,
    -58.0
   ],
   "estimated_pct": -0.01910520333543151,
   "t_mean": -0.5605976074509598
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -124.0,
    -87.0,
    -13.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.003988239946269678
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -60.0,
    -87.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1050174609324555
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    68.0,
    -87.0,
    32.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.38763642503773243
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -124.0,
    -87.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3455384231310603
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    4.0,
    -87.0,
    77.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.30062398550218805
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    68.0,
    -87.0,
    -58.0
   ],
   "estimated_pct": 0.022621526079078653,
   "t_mean": 0.30867429103501404
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -60.0,
    -87.0,
    -58.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.04667969056719378
  }
 ],
 "median_tsnr_head": 345.41626967971
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 14:30.41
	Maximum resident set size (kbytes): 22814184
simulated 109264 readouts in 614 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 14:30.39
caipi2mm default: recon 322.9 s, {"fit_s": 0.36928219604305923, "fits": 1, "apply_s": 5.97648798674345, "applies": 38, "peak_rss_GiB": 5.455070495605469, "peak_vram_GiB": 2.502718925476074} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/caipi2mm_tscheap_main.npz
TIMESPLIT total 322.9 s, calibration maps 0.7 s, field from pair 1.2 s, 218 units solved in 211.8 s
```
