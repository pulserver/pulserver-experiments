# HCP MB4 phase-encode and single-band checks in steady state

Every arm 8 volumes, rendered at volume 8; each arm's GRE ideal from its own chain (allfx ARM=gre with the same switches: its own TE and TR). Mean brain signal of each volume relative to the last:
```
STEADY lr8 1.0078 0.9811 0.9941 1.0052 0.9953 1.0069 0.9875 1.0000 | last two differ by 1.26 %
STEADY ap8 1.0129 0.9761 0.9959 1.0108 0.9936 1.0081 0.9919 1.0000 | last two differ by 0.81 %
STEADY apnofat8 1.0167 0.9766 1.0021 1.0178 0.9941 1.0163 0.9982 1.0000 | last two differ by 0.18 %
STEADY apmb18 1.2753 1.2853 1.2356 1.2876 0.9188 1.1528 1.1666 1.0000 | last two differ by 14.28 %
STEADY lrmb18 1.9503 0.8450 0.8287 1.3682 1.4905 1.5002 0.8365 1.0000 | last two differ by 19.55 %
```
