# lam2d cheap activation series (thermal-only): laminar 2D 0.8 mm, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. A 3-volume scan of the same chain is simulated (allfx ACT_BASE=3, act.simulate_short): its prep and its last (steady-state) volume, and the patches' activation change over that volume. The 26-volume series is that volume repeated, the change added on the 'on' volumes, and a fresh thermal-noise draw for every readout. The tSNR here is THERMAL-ONLY; motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: drop 2, blocks of 6.
```
EPI TE 25.00 ms
EPI volume TR 74400.6 ms, time between excitations 1200.01 ms
ACT: grey matter T1 1.781 s, 83942 entries; brain 264089
ACT: placed at constraint level 4: field < 100 Hz, offset 0.1 of the brain radius, spacing 8 mm, partners 4 / 6 mm apart, partners on brain required: False
ACT patch 1 % (posterior): centre [-69.0, 17.0, 8.0] mm, 72 brain entries, partners [[3.0, 17.0, 8.0], [75.0, 17.0, 8.0], [-105.0, 17.0, -8.0], [-33.0, 17.0, -8.0], [39.0, 17.0, -8.0]]
ACT patch 2 % (posterior): centre [2.0, 66.0, 8.0] mm, 82 brain entries, partners [[74.0, 66.0, 8.0], [-70.0, 66.0, 8.0], [-34.0, 66.0, -8.0], [38.0, 66.0, -8.0], [-106.0, 66.0, -8.0]]
ACT patch 4 % (posterior): centre [16.0, 56.0, 8.0] mm, 106 brain entries, partners [[88.0, 56.0, 8.0], [-56.0, 56.0, 8.0], [-20.0, 56.0, -8.0], [52.0, 56.0, -8.0], [-92.0, 56.0, -8.0]]
ACT patch 8 % (posterior): centre [-10.0, 67.0, 8.0] mm, 52 brain entries, partners [[62.0, 67.0, 8.0], [-82.0, 67.0, 8.0], [-46.0, 67.0, -8.0], [26.0, 67.0, -8.0], [98.0, 67.0, -8.0]]
ACT patch 4 % (frontal location check): centre [4.0, -87.0, 8.0] mm, 55 brain entries, partners [[76.0, -87.0, 8.0], [-68.0, -87.0, 8.0], [-32.0, -87.0, -8.0], [40.0, -87.0, -8.0], [-104.0, -87.0, -8.0]]
ACT: 26 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25], TE 25.00 ms
ACT_BASE: 3 simulated volumes, 23 recycled from volumes 2-2
ACT_BASE: patch change from volume 8 added to 12 on volumes
ACT: simulator signal change per patch [0.79, 1.436, 2.826, 6.097, 3.743] %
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
   "simulated_pct": 0.7901787757873535,
   "region": "posterior",
   "estimated_pct": 0.6175503053826734,
   "t_mean": 2.758667622731124,
   "t_max": 8.593759149080482,
   "voxels": 41
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.4358878135681152,
   "region": "posterior",
   "estimated_pct": 1.1594094853915866,
   "t_mean": 4.033228662284534,
   "t_max": 8.650113573614874,
   "voxels": 44
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.8257369995117188,
   "region": "posterior",
   "estimated_pct": 2.4284315271033425,
   "t_mean": 4.534304051003544,
   "t_max": 9.396344471715231,
   "voxels": 45
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 6.0965895652771,
   "region": "posterior",
   "estimated_pct": 1.8089809431109638,
   "t_mean": 7.407379640355853,
   "t_max": 25.70413410713298,
   "voxels": 42
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 3.7433266639709473,
   "region": "frontal location check",
   "estimated_pct": -0.2381432481283261,
   "t_mean": -0.5831132683478966,
   "t_max": 9.406139430134454,
   "voxels": 41
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    3.0,
    17.0,
    8.0
   ],
   "estimated_pct": 0.030300072293033765,
   "t_mean": 0.021050623484474736
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    75.0,
    17.0,
    8.0
   ],
   "estimated_pct": 0.09973128409514016,
   "t_mean": 0.031371401359806796
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -105.0,
    17.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.027955475698499696
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -33.0,
    17.0,
    -8.0
   ],
   "estimated_pct": 0.03849045789264875,
   "t_mean": 0.05795351787112942
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    39.0,
    17.0,
    -8.0
   ],
   "estimated_pct": -0.3326796211916985,
   "t_mean": -0.6954710616055527
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    74.0,
    66.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.2164614106678885
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -70.0,
    66.0,
    8.0
   ],
   "estimated_pct": -0.1146003254633417,
   "t_mean": -0.34427507920010897
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -34.0,
    66.0,
    -8.0
   ],
   "estimated_pct": 0.009854313607395642,
   "t_mean": 0.08744051166761155
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    38.0,
    66.0,
    -8.0
   ],
   "estimated_pct": -0.15422298348190927,
   "t_mean": -0.5940020328597485
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -106.0,
    66.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.21906193765142556
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    88.0,
    56.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.1562564708055158
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -56.0,
    56.0,
    8.0
   ],
   "estimated_pct": 0.10227058675271875,
   "t_mean": -0.10417629483528579
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -20.0,
    56.0,
    -8.0
   ],
   "estimated_pct": -0.09046627329274741,
   "t_mean": -0.21846164524859565
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    52.0,
    56.0,
    -8.0
   ],
   "estimated_pct": 0.03319316483547958,
   "t_mean": 0.1284070298672815
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -92.0,
    56.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.19146150718131527
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    62.0,
    67.0,
    8.0
   ],
   "estimated_pct": 0.0883495157959002,
   "t_mean": 0.21188732533918775
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -82.0,
    67.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.11834886137045803
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -46.0,
    67.0,
    -8.0
   ],
   "estimated_pct": -0.036693678646585494,
   "t_mean": -0.22570431065867144
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    26.0,
    67.0,
    -8.0
   ],
   "estimated_pct": -0.0077636794990013315,
   "t_mean": -0.10634701191390317
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    98.0,
    67.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.11991719390917734
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    76.0,
    -87.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.13474759700886793
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -68.0,
    -87.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.16090168282747
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -32.0,
    -87.0,
    -8.0
   ],
   "estimated_pct": -0.22497499296816367,
   "t_mean": -0.37902616900515346
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    40.0,
    -87.0,
    -8.0
   ],
   "estimated_pct": 0.10826168577364115,
   "t_mean": 0.2129864536023899
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -104.0,
    -87.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.010431083882572103
  }
 ],
 "median_tsnr_head": 100.82611201836832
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
   "simulated_pct": 0.7901787757873535,
   "region": "posterior",
   "estimated_pct": 0.6496240267445261,
   "t_mean": 2.139150476084822,
   "t_max": 6.684704608319534,
   "voxels": 41
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.4358878135681152,
   "region": "posterior",
   "estimated_pct": 1.192100688359503,
   "t_mean": 2.967830030461976,
   "t_max": 7.046485140595512,
   "voxels": 44
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.8257369995117188,
   "region": "posterior",
   "estimated_pct": 2.4024574107915315,
   "t_mean": 3.3017986326938606,
   "t_max": 7.23373794993781,
   "voxels": 45
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 6.0965895652771,
   "region": "posterior",
   "estimated_pct": 1.8296784805193471,
   "t_mean": 5.48358217079472,
   "t_max": 22.455468535988885,
   "voxels": 42
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 3.7433266639709473,
   "region": "frontal location check",
   "estimated_pct": -0.6016582425958995,
   "t_mean": -0.6407203989248943,
   "t_max": 6.319172287679072,
   "voxels": 41
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    3.0,
    17.0,
    8.0
   ],
   "estimated_pct": 0.15273086007190492,
   "t_mean": 0.20135892469186661
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    75.0,
    17.0,
    8.0
   ],
   "estimated_pct": 0.31181969519778513,
   "t_mean": 0.18316242227013138
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -105.0,
    17.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3338641405504437
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -33.0,
    17.0,
    -8.0
   ],
   "estimated_pct": -0.05376261889283898,
   "t_mean": -0.09354194914995416
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    39.0,
    17.0,
    -8.0
   ],
   "estimated_pct": -0.4684212963626062,
   "t_mean": -0.6774835578079198
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    74.0,
    66.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.10833132477198487
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -70.0,
    66.0,
    8.0
   ],
   "estimated_pct": -0.05859619558754266,
   "t_mean": -0.23754678537088936
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -34.0,
    66.0,
    -8.0
   ],
   "estimated_pct": -0.0020203006313029544,
   "t_mean": 0.10857938841651683
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    38.0,
    66.0,
    -8.0
   ],
   "estimated_pct": -0.2475609871376123,
   "t_mean": -0.67602824087442
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -106.0,
    66.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.022252824222604207
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    88.0,
    56.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.07324250611738063
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -56.0,
    56.0,
    8.0
   ],
   "estimated_pct": 0.1978588332195483,
   "t_mean": 0.040721430293541035
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -20.0,
    56.0,
    -8.0
   ],
   "estimated_pct": -0.19520143131249393,
   "t_mean": -0.3754617517367206
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    52.0,
    56.0,
    -8.0
   ],
   "estimated_pct": -0.0008511218501703851,
   "t_mean": -0.023365929494231847
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -92.0,
    56.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.1449152790593597
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    62.0,
    67.0,
    8.0
   ],
   "estimated_pct": 0.12535097730006772,
   "t_mean": 0.27517011953537523
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -82.0,
    67.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.10352882114789551
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -46.0,
    67.0,
    -8.0
   ],
   "estimated_pct": -0.09292821275624136,
   "t_mean": -0.3872694368244671
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    26.0,
    67.0,
    -8.0
   ],
   "estimated_pct": 0.00996271941437716,
   "t_mean": 0.04157951572812016
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    98.0,
    67.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.14541856476824302
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    76.0,
    -87.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.11109055887397543
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -68.0,
    -87.0,
    8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.07360586897526618
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -32.0,
    -87.0,
    -8.0
   ],
   "estimated_pct": -0.6068544714467031,
   "t_mean": -0.5753792381073447
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    40.0,
    -87.0,
    -8.0
   ],
   "estimated_pct": -0.2896076341059653,
   "t_mean": -0.4059441949932954
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -104.0,
    -87.0,
    -8.0
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1441735232033897
  }
 ],
 "median_tsnr_head": 101.65694489143345
}```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:07.14
	Maximum resident set size (kbytes): 2549884
simulated 2184 readouts in 51 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:07.11
lam2d default: recon 45.5 s, {"fit_s": 0.2905957659240812, "fits": 3, "apply_s": 2.093580241780728, "applies": 80, "peak_rss_GiB": 2.3961524963378906, "peak_vram_GiB": 0.49193668365478516} -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/lam2d_tscheap_main.npz
TIMESPLIT total 45.5 s, calibration maps 2.7 s, field from pair 1.2 s, 32 units solved in 16.9 s
```
