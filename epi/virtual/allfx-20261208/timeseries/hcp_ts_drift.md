# HCP top-band uniform shift: drift test

Mean block t and median estimated change per slice of the band group, brain voxels, with Legendre drift terms up to order 2 / 4 / 6 (tsact.py DRIFT_ORDER), for the all-effects series, the series with the subject's z-drift off (MOTION=0:0.3:4: nod kept) and the series with thermal noise off.
```
drift order 2, hcp_ts_main: z -50.4: mean t +0.14, median change +0.52 % | z -16.8: mean t +0.11, median change +0.27 % | z +16.8: mean t -0.02, median change -0.07 % | z +50.4: mean t +0.45, median change +0.86 %
drift order 2, hcp_nozdrift_ts_main: z -50.4: mean t +0.12, median change +0.53 % | z -16.8: mean t +0.15, median change +0.37 % | z +16.8: mean t +0.12, median change +0.13 % | z +50.4: mean t +0.15, median change +0.21 %
drift order 2, hcp_nonoise_ts_main: z -50.4: mean t +0.12, median change +0.42 % | z -16.8: mean t +0.11, median change +0.24 % | z +16.8: mean t +0.00, median change -0.03 % | z +50.4: mean t +0.45, median change +0.87 %
drift order 4, hcp_ts_main: z -50.4: mean t -0.00, median change +0.02 % | z -16.8: mean t -0.07, median change -0.16 % | z +16.8: mean t -0.08, median change -0.21 % | z +50.4: mean t +0.23, median change +0.44 %
drift order 4, hcp_nozdrift_ts_main: z -50.4: mean t +0.09, median change +0.44 % | z -16.8: mean t +0.12, median change +0.34 % | z +16.8: mean t +0.13, median change +0.18 % | z +50.4: mean t +0.12, median change +0.17 %
drift order 4, hcp_nonoise_ts_main: z -50.4: mean t -0.03, median change -0.09 % | z -16.8: mean t -0.08, median change -0.18 % | z +16.8: mean t -0.07, median change -0.17 % | z +50.4: mean t +0.25, median change +0.45 %
drift order 6, hcp_ts_main: z -50.4: mean t +0.00, median change +0.05 % | z -16.8: mean t -0.06, median change -0.15 % | z +16.8: mean t -0.06, median change -0.19 % | z +50.4: mean t +0.26, median change +0.50 %
drift order 6, hcp_nozdrift_ts_main: z -50.4: mean t +0.09, median change +0.43 % | z -16.8: mean t +0.11, median change +0.34 % | z +16.8: mean t +0.13, median change +0.18 % | z +50.4: mean t +0.12, median change +0.18 %
drift order 6, hcp_nonoise_ts_main: z -50.4: mean t -0.02, median change -0.06 % | z -16.8: mean t -0.07, median change -0.17 % | z +16.8: mean t -0.06, median change -0.16 % | z +50.4: mean t +0.28, median change +0.51 %
```
