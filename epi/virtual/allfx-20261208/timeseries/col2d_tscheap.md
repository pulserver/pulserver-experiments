# col2d cheap activation series (thermal-only): columnar 2D 0.5 mm, 12 VC GRAPPA (pulserver main + PR 474)

A leakage and detection test, not a stability test: motion and physiology OFF (allfx NOMOTION, NOPHYSIO), every other effect on. The whole head is simulated for volumes 0-2 only (allfx ACT_BASE=3); every later volume repeats volume 2's readouts (one steady-state volume), the patches' activation change is simulated over the first 'on' volume and added to every 'on' volume, and every readout gets a fresh thermal-noise draw. The tSNR here is THERMAL-ONLY. Motion and physiological variance go to the final full Bloch series. Design and analysis as hcp_ts.md: 26 volumes, drop 2, blocks of 6.
```
EPI TE 35.08 ms
EPI volume TR 90000.6 ms, time between excitations 1500.01 ms
ACT: grey matter T1 1.781 s, 64856 entries; brain 213896
```
## plain
```
```
## realigned
```
```
## simulation and T4-emulated recon
```
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:11.41
	Maximum resident set size (kbytes): 1980552
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:11.38
	Maximum resident set size (kbytes): 1980552
```
