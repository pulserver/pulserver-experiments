# HCP MB4 phase-encode and single-band checks in steady state

Every arm 8 volumes, rendered at volume 8; each arm's GRE ideal from its own chain (allfx ARM=gre with the same switches: its own TE and TR). Mean brain signal of each volume relative to the last:
```
STEADY lr8 1.0078 0.9811 0.9941 1.0052 0.9953 1.0069 0.9875 1.0000 | last two differ by 1.26 %
STEADY ap8 1.0129 0.9761 0.9959 1.0108 0.9936 1.0081 0.9919 1.0000 | last two differ by 0.81 %
STEADY apnofat8 1.0167 0.9766 1.0021 1.0178 0.9941 1.0163 0.9982 1.0000 | last two differ by 0.18 %
STEADY apmb18 1.2753 1.2853 1.2356 1.2876 0.9188 1.1528 1.1666 1.0000 | last two differ by 14.28 %
STEADY lrmb18 1.9503 0.8450 0.8287 1.3682 1.4905 1.5002 0.8365 1.0000 | last two differ by 19.55 %
```

## Single-band columns on PR 474 (unfold cache keyed on the maps' values); per-slice mean across volumes, main vs fix
```
lrmb18: 8 volumes x 4 slices; per-slice brain mean / last volume, per volume
  main z  -50.4: 0.862 0.989 0.163 0.409 0.384 1.014 0.963 1.000
  main z  -16.8: 1.573 0.449 0.458 1.233 1.479 1.215 1.206 1.000
  main z  +16.8: 2.602 2.838 1.713 2.634 1.843 2.649 2.706 1.000
  main z  +50.4: 6.975 6.688 6.631 5.037 6.641 6.954 6.932 1.000
  fix z  -50.4: 0.862 0.989 0.942 1.005 0.959 1.014 0.963 1.000
  fix z  -16.8: 1.057 1.004 1.026 1.040 0.994 1.024 1.015 1.000
  fix z  +16.8: 0.906 0.988 0.920 0.917 0.996 0.922 0.942 1.000
  fix z  +50.4: 1.040 0.998 0.989 1.072 0.991 1.037 1.034 1.000
  worst |ratio-1| from volume 2 on: main 5.954, fix 0.083; max |main-fix| / max = 9.46e-01
mb4g3: 4 volumes x 12 slices; per-slice brain mean / last volume, per volume
  main z  -61.6: 1.627 1.590 1.045 1.000
  main z  -50.4: 1.009 0.976 0.965 1.000
  main z  -39.2: 0.436 0.997 0.639 1.000
  main z  -28.0: 1.102 1.044 1.010 1.000
  main z  -16.8: 1.047 1.019 1.030 1.000
  main z   -5.6: 0.742 0.961 0.893 1.000
  main z   +5.6: 1.027 1.030 0.987 1.000
  main z  +16.8: 1.053 1.029 1.061 1.000
  main z  +28.0: 0.864 1.004 0.967 1.000
  main z  +39.2: 1.109 1.029 1.017 1.000
  main z  +50.4: 1.065 1.033 1.043 1.000
  main z  +61.6: 0.857 0.984 0.938 1.000
  fix z  -61.6: 1.058 1.034 1.037 1.000
  fix z  -50.4: 1.001 0.968 0.957 1.000
  fix z  -39.2: 0.984 0.996 0.983 1.000
  fix z  -28.0: 1.009 0.956 1.010 1.000
  fix z  -16.8: 1.009 0.982 0.993 1.000
  fix z   -5.6: 0.989 0.962 0.961 1.000
  fix z   +5.6: 0.988 0.992 0.987 1.000
  fix z  +16.8: 0.996 0.973 1.003 1.000
  fix z  +28.0: 1.019 1.008 1.019 1.000
  fix z  +39.2: 1.040 0.965 1.018 1.000
  fix z  +50.4: 1.001 0.970 0.980 1.000
  fix z  +61.6: 0.998 0.985 0.976 1.000
  worst |ratio-1| from volume 2 on: main 0.590, fix 0.044; max |main-fix| / max = 3.75e-01
```
