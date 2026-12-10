# HCP 2D MB4 x R2, A-P phase encoding, thermal noise off: block activation

As hcp_ts.md, with: PEAP=1 NONOISE=1.
```
PEAP: phase encoding A-P
ACT: grey matter T1 1.781 s, 125180 entries; brain 746600
ACT: placed at constraint level 0: field < 60 Hz, offset 0.3 of the brain radius, spacing 12 mm, partners 6 / 8 mm apart, partners on brain required: True
ACT patch 1 % (posterior): centre [50.0, 37.0, 16.8] mm, 59 brain entries, partners [[50.0, -87.8, 16.8], [50.0, -25.4, 50.4], [50.0, 99.4, 50.4], [50.0, -87.8, -50.4], [50.0, 37.0, -50.4], [50.0, 99.4, -16.8], [50.0, -25.4, -16.8]]
ACT patch 2 % (posterior): centre [10.0, 82.0, 16.8] mm, 85 brain entries, partners [[10.0, -42.8, 16.8], [10.0, 19.6, 50.4], [10.0, -105.2, 50.4], [10.0, -42.8, -50.4], [10.0, 82.0, -50.4], [10.0, -105.2, -16.8], [10.0, 19.6, -16.8]]
ACT patch 4 % (posterior): centre [-51.0, 38.0, 16.8] mm, 78 brain entries, partners [[-51.0, -86.8, 16.8], [-51.0, -24.4, 50.4], [-51.0, 100.4, 50.4], [-51.0, -86.8, -50.4], [-51.0, 38.0, -50.4], [-51.0, 100.4, -16.8], [-51.0, -24.4, -16.8]]
ACT patch 8 % (posterior): centre [-19.0, 84.0, 16.8] mm, 88 brain entries, partners [[-19.0, -40.8, 16.8], [-19.0, 21.6, 50.4], [-19.0, -103.2, 50.4], [-19.0, -40.8, -50.4], [-19.0, 84.0, -50.4], [-19.0, -103.2, -16.8], [-19.0, 21.6, -16.8]]
ACT patch 4 % (frontal location check): centre [16.0, -82.0, 16.8] mm, 102 brain entries, partners [[16.0, 42.8, 16.8], [16.0, 105.2, 50.4], [16.0, -19.6, 50.4], [16.0, 42.8, -50.4], [16.0, -82.0, -50.4], [16.0, -19.6, -16.8], [16.0, 105.2, -16.8]]
ACT: 38 volumes, on: [8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37], TE 27.76 ms
ACT: readouts 2008:2434 (volume 2008): patch change |d| 1.574e-07 of |s| 2.292e-04
ACT: readouts 2860:3286 (volume 2860): patch change |d| 1.478e-07 of |s| 2.250e-04
ACT: readouts 3712:4138 (volume 3712): patch change |d| 1.449e-07 of |s| 2.115e-04
ACT: simulator signal change per patch [0.713, 1.224, 2.723, 4.843, 1.696] %
```
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.7128357887268066,
   "region": "posterior",
   "estimated_pct": 0.3847144140838629,
   "t_mean": 0.20065607433541624,
   "t_max": 0.4013018617072973,
   "voxels": 13
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.224362850189209,
   "region": "posterior",
   "estimated_pct": 1.1577273721375123,
   "t_mean": 0.9112343123412752,
   "t_max": 1.8918546844391115,
   "voxels": 13
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.722775936126709,
   "region": "posterior",
   "estimated_pct": 2.669760243408431,
   "t_mean": 1.4146470394647073,
   "t_max": 2.8979807579907995,
   "voxels": 13
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.8432230949401855,
   "region": "posterior",
   "estimated_pct": 4.202044127705719,
   "t_mean": 2.697214305727658,
   "t_max": 6.04630414732522,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.6964197158813477,
   "region": "frontal location check",
   "estimated_pct": 1.1524883632603762,
   "t_mean": 0.6776067546109228,
   "t_max": 1.5275171500836415,
   "voxels": 14
  }
 ],
 "leakage": [
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -87.8,
    16.8
   ],
   "estimated_pct": 0.3786854604969597,
   "t_mean": 0.1939304773145928
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -25.4,
    50.4
   ],
   "estimated_pct": 1.8415182331371271,
   "t_mean": 0.83279030304034
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    99.4,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.16154745125986342
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -87.8,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.05588075658228681
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    37.0,
    -50.4
   ],
   "estimated_pct": 0.1921516794001776,
   "t_mean": 0.30756509264436654
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    99.4,
    -16.8
   ],
   "estimated_pct": 0.3999693068335241,
   "t_mean": 0.23494684754558912
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -25.4,
    -16.8
   ],
   "estimated_pct": 0.09948655206338733,
   "t_mean": -0.0825665444852541
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -42.8,
    16.8
   ],
   "estimated_pct": 1.083918282450986,
   "t_mean": 0.390813371048117
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    19.6,
    50.4
   ],
   "estimated_pct": 0.014508178458879946,
   "t_mean": 0.00933348609146593
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -105.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.21272063627812385
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -42.8,
    -50.4
   ],
   "estimated_pct": 0.23543092905321067,
   "t_mean": 0.1623044974410567
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    82.0,
    -50.4
   ],
   "estimated_pct": 1.5653338430291224,
   "t_mean": 0.41487106335537544
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -105.2,
    -16.8
   ],
   "estimated_pct": 0.19587479246532982,
   "t_mean": 0.2742611158778345
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    19.6,
    -16.8
   ],
   "estimated_pct": 0.20539643820924985,
   "t_mean": 0.17101530462788747
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -86.8,
    16.8
   ],
   "estimated_pct": 0.1815972986503371,
   "t_mean": 0.15335200079246927
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -24.4,
    50.4
   ],
   "estimated_pct": 1.767587577229643,
   "t_mean": 1.1524692975325783
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    100.4,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.22674715547119786
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -86.8,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.13747541390058993
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    38.0,
    -50.4
   ],
   "estimated_pct": 0.6475863492974356,
   "t_mean": 0.545881828986224
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    100.4,
    -16.8
   ],
   "estimated_pct": 0.10614104951661024,
   "t_mean": 0.00023518823738453667
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -24.4,
    -16.8
   ],
   "estimated_pct": 0.639171109395095,
   "t_mean": 0.15348645904415903
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -40.8,
    16.8
   ],
   "estimated_pct": 0.4957376190078179,
   "t_mean": 0.2854866547955855
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    21.6,
    50.4
   ],
   "estimated_pct": -0.1875535949944193,
   "t_mean": -0.16383061914005648
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -103.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.42629960449192966
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -40.8,
    -50.4
   ],
   "estimated_pct": 0.7798643603551108,
   "t_mean": 0.30182295820403765
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    84.0,
    -50.4
   ],
   "estimated_pct": 3.1286649733464387,
   "t_mean": 0.5569589438622496
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -103.2,
    -16.8
   ],
   "estimated_pct": -0.026589544721058154,
   "t_mean": 0.13215665759658174
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    21.6,
    -16.8
   ],
   "estimated_pct": 0.47882739504720667,
   "t_mean": 0.15440018498529998
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    42.8,
    16.8
   ],
   "estimated_pct": 0.020393438287268275,
   "t_mean": 0.0089593549071515
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    105.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.05136558924143448
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -19.6,
    50.4
   ],
   "estimated_pct": 0.058287118061382134,
   "t_mean": 0.07643778493022566
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    42.8,
    -50.4
   ],
   "estimated_pct": 0.08867718012864878,
   "t_mean": 0.21455476199538942
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -82.0,
    -50.4
   ],
   "estimated_pct": 0.05939664586244535,
   "t_mean": 0.012189865896809078
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -19.6,
    -16.8
   ],
   "estimated_pct": 0.2379158920092257,
   "t_mean": 0.09785511499010367
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    105.2,
    -16.8
   ],
   "estimated_pct": 0.11181860791468638,
   "t_mean": 0.21240779917223965
  }
 ],
 "median_tsnr_head": 17.083863208820578
}```
