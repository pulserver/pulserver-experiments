# caipi2mm cheap activation series (thermal-only): 3D 2 mm, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. The whole head is simulated for volumes 0-2 only (allfx ACT_BASE=3); every later volume repeats volume 2's readouts (one steady-state volume), the patches' activation change is simulated over the first 'on' volume and added to every 'on' volume, and every readout gets a fresh thermal-noise draw. The tSNR here is THERMAL-ONLY. Motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: 38 volumes, drop 2, blocks of 6.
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
```
## plain
```
```
## realigned
```
```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:33.14
	Maximum resident set size (kbytes): 3781644
	Elapsed (wall clock) time (h:mm:ss or m:ss): 1:33.12
	Maximum resident set size (kbytes): 3781644
```
