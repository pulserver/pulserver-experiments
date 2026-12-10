# HCP 2D MB4 x R2, thermal noise off: block activation

As hcp_ts.md, with: NONOISE=1.
```
ACT: grey matter T1 1.781 s, 125180 entries; brain 746600
ACT: placed at constraint level 0: field < 60 Hz, offset 0.3 of the brain radius, spacing 12 mm, partners 6 / 8 mm apart, partners on brain required: True
ACT patch 1 % (posterior): centre [27.0, 53.0, 16.8] mm, 89 brain entries, partners [[-81.8, 53.0, 16.8], [-27.4, 53.0, 50.4], [81.4, 53.0, 50.4], [-81.8, 53.0, -50.4], [27.0, 53.0, -50.4], [81.4, 53.0, -16.8], [-27.4, 53.0, -16.8]]
ACT patch 2 % (posterior): centre [-23.0, 50.0, 16.8] mm, 82 brain entries, partners [[85.8, 50.0, 16.8], [-77.4, 50.0, 50.4], [31.4, 50.0, 50.4], [85.8, 50.0, -50.4], [-23.0, 50.0, -50.4], [31.4, 50.0, -16.8], [-77.4, 50.0, -16.8]]
ACT patch 4 % (posterior): centre [35.0, 65.0, 16.8] mm, 88 brain entries, partners [[-73.8, 65.0, 16.8], [-19.4, 65.0, 50.4], [89.4, 65.0, 50.4], [-73.8, 65.0, -50.4], [35.0, 65.0, -50.4], [89.4, 65.0, -16.8], [-19.4, 65.0, -16.8]]
ACT patch 8 % (posterior): centre [28.0, 75.0, 16.8] mm, 83 brain entries, partners [[-80.8, 75.0, 16.8], [-26.4, 75.0, 50.4], [82.4, 75.0, 50.4], [-80.8, 75.0, -50.4], [28.0, 75.0, -50.4], [82.4, 75.0, -16.8], [-26.4, 75.0, -16.8]]
ACT patch 4 % (frontal location check): centre [36.0, -46.0, 16.8] mm, 82 brain entries, partners [[-72.8, -46.0, 16.8], [-18.4, -46.0, 50.4], [90.4, -46.0, 50.4], [-72.8, -46.0, -50.4], [36.0, -46.0, -50.4], [90.4, -46.0, -16.8], [-18.4, -46.0, -16.8]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 24.88 ms
ACT: readouts 1772:2144 (volume 1772): patch change |d| 1.307e-07 of |s| 2.122e-04
ACT: readouts 2516:2888 (volume 2516): patch change |d| 1.290e-07 of |s| 2.078e-04
ACT: readouts 3260:3632 (volume 3260): patch change |d| 1.237e-07 of |s| 1.955e-04
ACT: simulator signal change per patch [0.666, 1.41, 2.647, 5.326, 2.616] %
```
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.6655335426330566,
   "region": "posterior",
   "estimated_pct": 0.4277526975406458,
   "t_mean": 0.22986295615528365,
   "t_max": 0.5419888827713099,
   "voxels": 11
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.4103293418884277,
   "region": "posterior",
   "estimated_pct": 0.7651142550725468,
   "t_mean": 0.4919747710447311,
   "t_max": 1.219059607301885,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.6473641395568848,
   "region": "posterior",
   "estimated_pct": 1.5614082152955728,
   "t_mean": 1.2478260973513076,
   "t_max": 3.5535800751034508,
   "voxels": 14
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 5.325865745544434,
   "region": "posterior",
   "estimated_pct": 3.4617637435607205,
   "t_mean": 1.454660130188849,
   "t_max": 3.1293533624088155,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.616119384765625,
   "region": "frontal location check",
   "estimated_pct": 1.2884183439961752,
   "t_mean": 1.6311425983668568,
   "t_max": 5.506920385249674,
   "voxels": 14
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    -81.8,
    53.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.050572737069046705
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -27.4,
    53.0,
    50.4
   ],
   "estimated_pct": 0.17830322234419915,
   "t_mean": 0.23024232079481696
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    81.4,
    53.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.35930937306069627
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -81.8,
    53.0,
    -50.4
   ],
   "estimated_pct": -1.1053307226400664,
   "t_mean": -0.0950492545565092
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    27.0,
    53.0,
    -50.4
   ],
   "estimated_pct": 0.26992136562612945,
   "t_mean": 0.1148792011209586
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    81.4,
    53.0,
    -16.8
   ],
   "estimated_pct": 1.1039781610425614,
   "t_mean": 0.35983181714677276
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    -27.4,
    53.0,
    -16.8
   ],
   "estimated_pct": -0.6222645217357464,
   "t_mean": -0.4736801791574724
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    85.8,
    50.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.38384599256363405
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -77.4,
    50.0,
    50.4
   ],
   "estimated_pct": 1.2385674657050978,
   "t_mean": 0.37936595092115594
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    31.4,
    50.0,
    50.4
   ],
   "estimated_pct": 0.743003890268399,
   "t_mean": 0.42766943200305707
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    85.8,
    50.0,
    -50.4
   ],
   "estimated_pct": 0.03539774251094238,
   "t_mean": -0.016929729099990642
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -23.0,
    50.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.2537580307251324
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    31.4,
    50.0,
    -16.8
   ],
   "estimated_pct": -0.4921857079246263,
   "t_mean": -0.3924586861502477
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    -77.4,
    50.0,
    -16.8
   ],
   "estimated_pct": 0.3078441858857867,
   "t_mean": 0.11764013520377513
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -73.8,
    65.0,
    16.8
   ],
   "estimated_pct": -0.25952639496143537,
   "t_mean": -0.06739729380217198
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -19.4,
    65.0,
    50.4
   ],
   "estimated_pct": 0.003940578509007013,
   "t_mean": 0.01570052643560966
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.4,
    65.0,
    50.4
   ],
   "estimated_pct": 0.09252790247895912,
   "t_mean": 0.3568758812337238
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -73.8,
    65.0,
    -50.4
   ],
   "estimated_pct": -0.19663522464886024,
   "t_mean": -0.0329576203140604
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    35.0,
    65.0,
    -50.4
   ],
   "estimated_pct": 0.4146367561501983,
   "t_mean": 0.12168127236076776
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    89.4,
    65.0,
    -16.8
   ],
   "estimated_pct": 0.5170523047858404,
   "t_mean": 0.2100997602176522
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -19.4,
    65.0,
    -16.8
   ],
   "estimated_pct": -0.14714344168346546,
   "t_mean": -0.10658475190858392
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -80.8,
    75.0,
    16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.28539783559178955
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -26.4,
    75.0,
    50.4
   ],
   "estimated_pct": -0.1901534675805428,
   "t_mean": -0.011947332046963762
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    82.4,
    75.0,
    50.4
   ],
   "estimated_pct": 0.33960451827039195,
   "t_mean": 0.19513269283117163
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -80.8,
    75.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.5172105747992414
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    28.0,
    75.0,
    -50.4
   ],
   "estimated_pct": 0.42006687079904276,
   "t_mean": 0.1652450153670133
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    82.4,
    75.0,
    -16.8
   ],
   "estimated_pct": 0.6324337527551217,
   "t_mean": 0.17621272025574108
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -26.4,
    75.0,
    -16.8
   ],
   "estimated_pct": -0.04950793109032673,
   "t_mean": 0.11524078417360903
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -72.8,
    -46.0,
    16.8
   ],
   "estimated_pct": -0.04575134080457815,
   "t_mean": 0.08200163223676042
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.4,
    -46.0,
    50.4
   ],
   "estimated_pct": 0.0649400918909487,
   "t_mean": 0.05700775842729253
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    90.4,
    -46.0,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.11674254475725221
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -72.8,
    -46.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.3143903589956351
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    36.0,
    -46.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.0815056670955621
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    90.4,
    -46.0,
    -16.8
   ],
   "estimated_pct": -0.0029135850144818014,
   "t_mean": 0.1870710554070893
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -18.4,
    -46.0,
    -16.8
   ],
   "estimated_pct": 0.46324038645604293,
   "t_mean": 0.5641047165386035
  }
 ],
 "median_tsnr_head": 17.948137369347325
}```
