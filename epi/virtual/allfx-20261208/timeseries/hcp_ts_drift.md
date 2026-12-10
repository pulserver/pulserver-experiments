# HCP top-band uniform shift: drift test (A-P)

Mean block t and median estimated change per slice of the band group, brain voxels, with Legendre drift terms up to order 2 / 4 (tsact.py DRIFT_ORDER), for three A-P series of the same activation: all effects (hcp_ap_ts), thermal noise off (hcp_ap_ts_nonoise) and the subject's z-drift off (hcp_ts_nozdrift, MOTION=0:0.3:4: nod kept). The top-slice shift follows the z-drift; thermal noise does not change it.
```
order 2, hcp_ap_ts_main: z -50.4: t +0.12, +0.56 % | z -16.8: t +0.10, +0.27 % | z +16.8: t +0.00, -0.02 % | z +50.4: t +0.43, +0.77 %
order 2, hcp_nozdrift_ts_main: z -50.4: t +0.12, +0.53 % | z -16.8: t +0.15, +0.37 % | z +16.8: t +0.12, +0.13 % | z +50.4: t +0.15, +0.21 %
order 2, hcp_ap_nonoise_ts_main: z -50.4: t +0.16, +0.63 % | z -16.8: t +0.13, +0.34 % | z +16.8: t +0.00, -0.01 % | z +50.4: t +0.42, +0.76 %
order 4, hcp_ap_ts_main: z -50.4: t -0.00, +0.00 % | z -16.8: t -0.03, -0.10 % | z +16.8: t -0.05, -0.13 % | z +50.4: t +0.26, +0.50 %
order 4, hcp_nozdrift_ts_main: z -50.4: t +0.09, +0.44 % | z -16.8: t +0.12, +0.34 % | z +16.8: t +0.13, +0.18 % | z +50.4: t +0.12, +0.17 %
order 4, hcp_ap_nonoise_ts_main: z -50.4: t -0.01, -0.03 % | z -16.8: t -0.02, -0.08 % | z +16.8: t -0.06, -0.12 % | z +50.4: t +0.26, +0.49 %
```
