# lam2d cheap activation series (thermal-only): laminar 2D 0.8 mm, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. The whole head is simulated for volumes 0-2 only (allfx ACT_BASE=3); every later volume repeats volume 2's readouts (one steady-state volume), the patches' activation change is simulated over the first 'on' volume and added to every 'on' volume, and every readout gets a fresh thermal-noise draw. The tSNR here is THERMAL-ONLY. Motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: 26 volumes, drop 2, blocks of 6.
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
```
## realigned
```
```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:07.14
	Maximum resident set size (kbytes): 2549884
simulated 2184 readouts in 51 s
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:07.11
```
