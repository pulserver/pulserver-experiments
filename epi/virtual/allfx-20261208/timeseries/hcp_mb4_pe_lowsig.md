# HCP MB4: A-P phase-encode arm checks and the low-signal phantom arm

## A-P vs L-R timing (sequence; 84-slice whole brain in 21 groups, TR the shortest the sequence allows)

| | PE lines (FOV) | TE | readouts per train (3 navigator lines incl.) | echo spacing | train span | TR | displacement |
|---|---|---|---|---|---|---|---|
| L-R | 136 (217.6 mm) | 24.88 ms | 62 | 0.722 ms | 44.0 ms | 21 x 29.23 = 614 ms | 0.079 mm/Hz |
| A-P | 156 (249.6 mm) | 27.76 ms | 71 | 0.722 ms | 50.5 ms | 21 x 32.47 = 682 ms | 0.090 mm/Hz |

Displacement per Hz = echo spacing x PE lines / R x voxel. FOV margin (allfx fov_guard): L-R 18.8 / 18.8 mm, A-P 17.8 / 15.8 mm against 15 mm.

## A-P setup (logs)
```
PEAP: phase encoding A-P
EPI TE 27.76 ms
FOV margin L-R: 18.8 / 18.8 mm
FOV margin A-P: 17.8 / 15.8 mm
pulserver.recon susceptibility displacement field of a stack of 4 planes (4, 124, 108) estimated in 0.45 s against its field pair
pulserver.recon susceptibility distortion of a (4, 156, 136) image corrected by the stack's displacement field
```

## low-signal phantom: share of water signal above 500 Hz
```
LOWSIG: 4575 water entries above 500 Hz carry 0.28 % of the water signal of the simulated region; zeroed
LOWSIG slice -50.4 mm: 0.92 % of its water signal above 500 Hz
LOWSIG slice -16.8 mm: 0.15 % of its water signal above 500 Hz
LOWSIG slice +16.8 mm: 0.00 % of its water signal above 500 Hz
LOWSIG slice +50.4 mm: 0.00 % of its water signal above 500 Hz
```
