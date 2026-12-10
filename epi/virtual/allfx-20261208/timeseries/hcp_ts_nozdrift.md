# HCP 2D MB4 x R2, subject z-drift off: block activation

As hcp_ts.md, with: MOTION=0:0.3:4.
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
ACT: readouts 2008:2434 (volume 2008): patch change |d| 1.510e-07 of |s| 2.263e-04
ACT: readouts 2860:3286 (volume 2860): patch change |d| 1.574e-07 of |s| 2.248e-04
ACT: readouts 3712:4138 (volume 3712): patch change |d| 1.513e-07 of |s| 2.261e-04
ACT: simulator signal change per patch [0.704, 1.218, 2.696, 4.822, 1.7] %
```
```
{
 "volumes": 36,
 "dropped": 2,
 "on": 18,
 "recovery": [
  {
   "nominal_pct": 1.0,
   "simulated_pct": 0.7042169570922852,
   "region": "posterior",
   "estimated_pct": 0.6027474196373628,
   "t_mean": 0.6882676017414385,
   "t_max": 1.580290961250811,
   "voxels": 13
  },
  {
   "nominal_pct": 2.0,
   "simulated_pct": 1.2184500694274902,
   "region": "posterior",
   "estimated_pct": 1.1230325902655314,
   "t_mean": 1.2942800974292108,
   "t_max": 3.448128697659246,
   "voxels": 13
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 2.6956677436828613,
   "region": "posterior",
   "estimated_pct": 2.4242291788011974,
   "t_mean": 2.4863970496731462,
   "t_max": 5.051575172272658,
   "voxels": 13
  },
  {
   "nominal_pct": 8.0,
   "simulated_pct": 4.822278022766113,
   "region": "posterior",
   "estimated_pct": 3.6731041830477515,
   "t_mean": 3.153230339061626,
   "t_max": 10.09667320659662,
   "voxels": 14
  },
  {
   "nominal_pct": 4.0,
   "simulated_pct": 1.6996979713439941,
   "region": "frontal location check",
   "estimated_pct": 1.5533706084959298,
   "t_mean": 0.9126214676202846,
   "t_max": 2.9081181672064047,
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
   "estimated_pct": 0.7142043823817968,
   "t_mean": 0.21302307740020437
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -25.4,
    50.4
   ],
   "estimated_pct": 0.29058558380826444,
   "t_mean": 0.12753430124492757
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    99.4,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.030968428608343694
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -87.8,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.013892663942255488
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    37.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.2895498823144741
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    99.4,
    -16.8
   ],
   "estimated_pct": -0.01813641817001044,
   "t_mean": 0.1423230874964321
  },
  {
   "source_pct": 1.0,
   "partner_mm": [
    50.0,
    -25.4,
    -16.8
   ],
   "estimated_pct": 0.7898196136456163,
   "t_mean": 0.6810056934990134
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -42.8,
    16.8
   ],
   "estimated_pct": 0.2827765139606705,
   "t_mean": 0.1324124373082155
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    19.6,
    50.4
   ],
   "estimated_pct": 0.33866713497185547,
   "t_mean": 0.31188317396924686
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -105.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.06468320569950857
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -42.8,
    -50.4
   ],
   "estimated_pct": 1.0548962374033755,
   "t_mean": 0.37369210718049783
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    82.0,
    -50.4
   ],
   "estimated_pct": 0.9101701215751723,
   "t_mean": 0.21301488808071817
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    -105.2,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.06979823341136157
  },
  {
   "source_pct": 2.0,
   "partner_mm": [
    10.0,
    19.6,
    -16.8
   ],
   "estimated_pct": -0.37201962946384304,
   "t_mean": -0.11718539681876386
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -86.8,
    16.8
   ],
   "estimated_pct": 0.48465960834501437,
   "t_mean": 0.20922477514087076
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -24.4,
    50.4
   ],
   "estimated_pct": 0.2135332368352213,
   "t_mean": 0.1354543158661912
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    100.4,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.15281668880200694
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -86.8,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.45414237509141897
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    38.0,
    -50.4
   ],
   "estimated_pct": 0.2583215710199423,
   "t_mean": -0.13609791557141498
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    100.4,
    -16.8
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.024338460877787953
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    -51.0,
    -24.4,
    -16.8
   ],
   "estimated_pct": 1.6941089665025066,
   "t_mean": 0.6153587840644386
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -40.8,
    16.8
   ],
   "estimated_pct": 0.14818598443084827,
   "t_mean": 0.21109461389313852
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    21.6,
    50.4
   ],
   "estimated_pct": 0.08042800012841175,
   "t_mean": 0.19051174007020522
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -103.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": 0.03727376552480527
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -40.8,
    -50.4
   ],
   "estimated_pct": -0.02376815125664936,
   "t_mean": -0.058792372122155566
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    84.0,
    -50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.1533090763824638
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    -103.2,
    -16.8
   ],
   "estimated_pct": 0.29180045173491076,
   "t_mean": 0.173217750535512
  },
  {
   "source_pct": 8.0,
   "partner_mm": [
    -19.0,
    21.6,
    -16.8
   ],
   "estimated_pct": -0.5485332342232543,
   "t_mean": -0.16252313395379517
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    42.8,
    16.8
   ],
   "estimated_pct": 0.24038947268789296,
   "t_mean": 0.20832434503576253
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    105.2,
    50.4
   ],
   "estimated_pct": 0.0,
   "t_mean": -0.11055150722842644
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -19.6,
    50.4
   ],
   "estimated_pct": -0.04261807505360667,
   "t_mean": -0.04761414002708887
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    42.8,
    -50.4
   ],
   "estimated_pct": 0.6679854222403261,
   "t_mean": 0.28417596241537335
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -82.0,
    -50.4
   ],
   "estimated_pct": -0.05485823211186814,
   "t_mean": 0.11322924868869529
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    -19.6,
    -16.8
   ],
   "estimated_pct": 0.3232193226064382,
   "t_mean": 0.14610699416803982
  },
  {
   "source_pct": 4.0,
   "partner_mm": [
    16.0,
    105.2,
    -16.8
   ],
   "estimated_pct": 0.08283405740651661,
   "t_mean": 0.1860415867840762
  }
 ],
 "median_tsnr_head": 20.20226231758778
}```
