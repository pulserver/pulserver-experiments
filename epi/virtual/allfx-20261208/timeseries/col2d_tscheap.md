# col2d cheap activation series (thermal-only): columnar 2D 0.5 mm, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. A 3-volume scan of the same chain is simulated (allfx ACT_BASE=3, act.simulate_short): its prep and its last (steady-state) volume, and the patches' activation change over that volume. The 26-volume series is that volume repeated, the change added on the 'on' volumes, and a fresh thermal-noise draw for every readout. The tSNR here is THERMAL-ONLY; motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: drop 2, blocks of 6.
```
EPI TE 35.08 ms
EPI volume TR 90000.6 ms, time between excitations 1500.01 ms
ACT: grey matter T1 1.781 s, 83836 entries; brain 263912
ACT: placed at constraint level 4: field < 100 Hz, offset 0.1 of the brain radius, spacing 8 mm, partners 4 / 6 mm apart, partners on brain required: False
ACT patch 1 % (posterior): centre [-69.0, 17.0, 7.5] mm, 72 brain entries, partners [[-15.0, 17.0, 7.5], [39.0, 17.0, 7.5], [93.0, 17.0, 7.5], [-96.0, 17.0, -7.5], [-42.0, 17.0, -7.5], [12.0, 17.0, -7.5], [66.0, 17.0, -7.5]]
ACT patch 2 % (posterior): centre [2.0, 66.0, 7.5] mm, 82 brain entries, partners [[56.0, 66.0, 7.5], [-106.0, 66.0, 7.5], [-52.0, 66.0, 7.5], [-25.0, 66.0, -7.5], [29.0, 66.0, -7.5], [83.0, 66.0, -7.5], [-79.0, 66.0, -7.5]]
ACT patch 4 % (posterior): centre [16.0, 56.0, 7.5] mm, 106 brain entries, partners [[70.0, 56.0, 7.5], [-92.0, 56.0, 7.5], [-38.0, 56.0, 7.5], [-11.0, 56.0, -7.5], [43.0, 56.0, -7.5], [97.0, 56.0, -7.5], [-65.0, 56.0, -7.5]]
ACT patch 8 % (posterior): centre [-10.0, 67.0, 7.5] mm, 52 brain entries, partners [[44.0, 67.0, 7.5], [98.0, 67.0, 7.5], [-64.0, 67.0, 7.5], [-37.0, 67.0, -7.5], [17.0, 67.0, -7.5], [71.0, 67.0, -7.5], [-91.0, 67.0, -7.5]]
ACT patch 4 % (frontal location check): centre [4.0, -87.0, 7.5] mm, 55 brain entries, partners [[58.0, -87.0, 7.5], [-104.0, -87.0, 7.5], [-50.0, -87.0, 7.5], [-23.0, -87.0, -7.5], [31.0, -87.0, -7.5], [85.0, -87.0, -7.5], [-77.0, -87.0, -7.5]]
ACT: 26 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25], TE 35.08 ms
ACT_BASE: prep + volume 2 of a 3-volume scan played; 26 volumes built from it, the patch change added to 12
ACT: simulator signal change per patch [0.568, 1.064, 2.068, 4.722, 1.93] %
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
   "simulated_pct": 0.5684375762939453,
   "region": "posterior",
   "estimated_pct": 0.8567432166485661,
   "t_mean": 1.3532120024552317,
   "t_max": 4.520736692936897,
   "voxels": 97
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.0637521743774414,
   "region": "posterior",
   "estimated_pct": 1.4583184611891349,
   "t_mean": 2.3333329407292194,
   "t_max": 6.1367943133383545,
   "voxels": 97
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.067875862121582,
   "region": "posterior",
   "estimated_pct": 2.771273572986762,
   "t_mean": 3.018153338641039,
   "t_max": 8.351237186831169,
   "voxels": 97
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.7217607498168945,
   "region": "posterior",
   "estimated_pct": 1.9277503271199656,
   "t_mean": 3.761019078152416,
   "t_max": 14.015228034095477,
   "voxels": 97
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.9297480583190918,
   "region": "frontal location check",
   "estimated_pct": 1.1545259041435865,
   "t_mean": 1.1712599904859806,
   "t_max": 10.253002188798014,
   "voxels": 97
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    -15.0,
    17.0,
    7.5
   ],
   "estimated_pct": 0.10589845502030876,
   "t_mean": 0.12944134202284285
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    39.0,
    17.0,
    7.5
   ],
   "estimated_pct": 0.15873018815566695,
   "t_mean": 0.1492843915951202
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    93.0,
    17.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.01855059575854318
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -96.0,
    17.0,
    -7.5
   ],
   "estimated_pct": -0.08190913996491096,
   "t_mean": 0.07403663625828769
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -42.0,
    17.0,
    -7.5
   ],
   "estimated_pct": -0.057815256615418385,
   "t_mean": -0.11623679489792549
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    12.0,
    17.0,
    -7.5
   ],
   "estimated_pct": 0.7957020962785373,
   "t_mean": 0.24062315124906053
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    66.0,
    17.0,
    -7.5
   ],
   "estimated_pct": -0.26731331411416637,
   "t_mean": -0.38181875733361265
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    56.0,
    66.0,
    7.5
   ],
   "estimated_pct": -0.12283463796522574,
   "t_mean": -0.2185310359522739
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -106.0,
    66.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.370413913795586
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -52.0,
    66.0,
    7.5
   ],
   "estimated_pct": 0.24619772619442556,
   "t_mean": 0.07591616090975223
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -25.0,
    66.0,
    -7.5
   ],
   "estimated_pct": -0.14608843778312125,
   "t_mean": -0.12478772066615235
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    29.0,
    66.0,
    -7.5
   ],
   "estimated_pct": -0.1430492384588698,
   "t_mean": -0.123991431003563
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    83.0,
    66.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.08661311606624743
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -79.0,
    66.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.09953887681936267
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    70.0,
    56.0,
    7.5
   ],
   "estimated_pct": 0.008403937811402607,
   "t_mean": 0.003060894711836718
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -92.0,
    56.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.009505519290466268
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -38.0,
    56.0,
    7.5
   ],
   "estimated_pct": 0.18270846910990504,
   "t_mean": 0.20734251316367927
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -11.0,
    56.0,
    -7.5
   ],
   "estimated_pct": 0.05493843307080188,
   "t_mean": 0.10009799779324068
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    43.0,
    56.0,
    -7.5
   ],
   "estimated_pct": -0.17306819658939968,
   "t_mean": -0.22258139487960335
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    97.0,
    56.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.10313473807433418
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -65.0,
    56.0,
    -7.5
   ],
   "estimated_pct": 0.2055864753869802,
   "t_mean": 0.15005255997144437
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    44.0,
    67.0,
    7.5
   ],
   "estimated_pct": 0.0699933755158348,
   "t_mean": 0.040710357080380774
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    98.0,
    67.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.16327156292444356
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -64.0,
    67.0,
    7.5
   ],
   "estimated_pct": 0.14953231447953347,
   "t_mean": 0.21703083415210417
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -37.0,
    67.0,
    -7.5
   ],
   "estimated_pct": 0.20748980115846857,
   "t_mean": 0.22147258618741067
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    17.0,
    67.0,
    -7.5
   ],
   "estimated_pct": 0.00036784561373165924,
   "t_mean": 0.006338411468970905
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    71.0,
    67.0,
    -7.5
   ],
   "estimated_pct": -0.0815528046422107,
   "t_mean": 0.11944130668845129
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -91.0,
    67.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0461143654555805
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    58.0,
    -87.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.05949860781115006
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -104.0,
    -87.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.20878679166148464
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -50.0,
    -87.0,
    7.5
   ],
   "estimated_pct": 0.0924216781096586,
   "t_mean": 0.23732518484798795
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -23.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": 0.0796003397330145,
   "t_mean": -0.16781071372304565
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    31.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": 0.06627512082358301,
   "t_mean": 0.11411435231467053
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    85.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": 0.031667771443047284,
   "t_mean": -0.20440942091674968
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -77.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": -0.02787187304807896,
   "t_mean": -0.029381369059887488
  }
 ],
 "median_tsnr_head": 42.95987813410376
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
   "simulated_pct": 0.5684375762939453,
   "region": "posterior",
   "estimated_pct": 0.8806139592351022,
   "t_mean": 1.2751715047323182,
   "t_max": 4.179415702781428,
   "voxels": 97
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.0637521743774414,
   "region": "posterior",
   "estimated_pct": 1.52690753956173,
   "t_mean": 2.1804968840331065,
   "t_max": 5.66934658889152,
   "voxels": 97
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.067875862121582,
   "region": "posterior",
   "estimated_pct": 2.771061771517182,
   "t_mean": 2.7799423662123126,
   "t_max": 8.300630126311345,
   "voxels": 97
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.7217607498168945,
   "region": "posterior",
   "estimated_pct": 1.9598671610505045,
   "t_mean": 3.4524031202720984,
   "t_max": 11.704628926204004,
   "voxels": 97
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.9297480583190918,
   "region": "frontal location check",
   "estimated_pct": 1.253712302056318,
   "t_mean": 1.2060133622067524,
   "t_max": 9.792589609085693,
   "voxels": 97
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    -15.0,
    17.0,
    7.5
   ],
   "estimated_pct": 0.10120960231459059,
   "t_mean": 0.08570161261305634
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    39.0,
    17.0,
    7.5
   ],
   "estimated_pct": 0.3030799667795315,
   "t_mean": 0.2652377569313821
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    93.0,
    17.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.01832150255346569
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -96.0,
    17.0,
    -7.5
   ],
   "estimated_pct": -0.10756196317761485,
   "t_mean": 0.08179460701791526
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -42.0,
    17.0,
    -7.5
   ],
   "estimated_pct": -0.16962672563712217,
   "t_mean": -0.20338895995372455
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    12.0,
    17.0,
    -7.5
   ],
   "estimated_pct": 0.9918396579759391,
   "t_mean": 0.2679037789377847
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    66.0,
    17.0,
    -7.5
   ],
   "estimated_pct": -0.3261036196262665,
   "t_mean": -0.40719995947400656
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    56.0,
    66.0,
    7.5
   ],
   "estimated_pct": -0.07755782565529938,
   "t_mean": -0.06903638291695137
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -106.0,
    66.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1935239502287016
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -52.0,
    66.0,
    7.5
   ],
   "estimated_pct": 0.31119752527467576,
   "t_mean": 0.08381920671248125
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -25.0,
    66.0,
    -7.5
   ],
   "estimated_pct": -0.25112399856497847,
   "t_mean": -0.20628355291039474
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    29.0,
    66.0,
    -7.5
   ],
   "estimated_pct": -0.19960107404092997,
   "t_mean": -0.19107417281121122
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    83.0,
    66.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.0579007650525278
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -79.0,
    66.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.026556588681718528
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    70.0,
    56.0,
    7.5
   ],
   "estimated_pct": -0.030051333991404642,
   "t_mean": -0.039431026061485644
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -92.0,
    56.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.004720883929398242
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -38.0,
    56.0,
    7.5
   ],
   "estimated_pct": 0.1397844038719292,
   "t_mean": 0.15579034059367808
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -11.0,
    56.0,
    -7.5
   ],
   "estimated_pct": 0.01815647446529466,
   "t_mean": -0.0030199191598302686
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    43.0,
    56.0,
    -7.5
   ],
   "estimated_pct": -0.11639254706596971,
   "t_mean": -0.14244400056589504
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    97.0,
    56.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.11142194568536973
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -65.0,
    56.0,
    -7.5
   ],
   "estimated_pct": 0.14467976363105967,
   "t_mean": 0.1112952078862942
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    44.0,
    67.0,
    7.5
   ],
   "estimated_pct": 0.026715431539001397,
   "t_mean": -0.016433383233696478
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    98.0,
    67.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.07874928537422753
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -64.0,
    67.0,
    7.5
   ],
   "estimated_pct": 0.22513318913750294,
   "t_mean": 0.2944375501869977
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -37.0,
    67.0,
    -7.5
   ],
   "estimated_pct": 0.2714378413100903,
   "t_mean": 0.2936436936558652
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    17.0,
    67.0,
    -7.5
   ],
   "estimated_pct": -0.07012883669332153,
   "t_mean": -0.042977491648733775
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    71.0,
    67.0,
    -7.5
   ],
   "estimated_pct": -0.0848429181474532,
   "t_mean": 0.1934796477914735
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -91.0,
    67.0,
    -7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.07100384363170661
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    58.0,
    -87.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.06505313787708841
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -104.0,
    -87.0,
    7.5
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.33999685557479054
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -50.0,
    -87.0,
    7.5
   ],
   "estimated_pct": 0.06029927740998144,
   "t_mean": 0.134837976545132
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -23.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": 0.08224396807109698,
   "t_mean": -0.12832891525063794
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    31.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": 0.03369409700735128,
   "t_mean": 0.1341610224234655
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    85.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": -0.037126328474116704,
   "t_mean": -0.2202425908450067
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -77.0,
    -87.0,
    -7.5
   ],
   "estimated_pct": -0.019421465907605268,
   "t_mean": 0.007170590217699822
  }
 ],
 "median_tsnr_head": 43.45537201962978
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:34.67
	Maximum resident set size (kbytes): 2675316
simulated 2510 readouts in 75 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:34.65
col2d default: recon 39.6 s, {"fit_s": 0.4177593640051782, "fits": 3, "apply_s": 1.7583964748773724, "applies": 80, "peak_rss_GiB": 3.0831298828125, "peak_vram_GiB": 0.9776520729064941} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/col2d_tscheap_main.npz
TIMESPLIT total 39.6 s, calibration maps 1.7 s, field from pair 0.4 s, 32 units solved in 12.2 s
```
