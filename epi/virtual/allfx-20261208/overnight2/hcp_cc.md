# HCP MB5: virtual-channel basis of the band group (12 VC, pulserver main 47d0b33)

ccbasis.py capture: what the production basis is fitted on. mbcal.py synthetic with CCBASIS: separation of the SBRefs collapsed with the recon encoding, scored against the same SBRefs, for the full group and MB4 / MB3 subsets; fit: the real unit, for the images.
### cc_capture.log
```
PRODUCTION BASIS: geometric_basis_of on (32, 120, 156) (coils, readouts, columns)
captured calibration: 120 readouts over slices [0, 1, 2, 3, 4]
captured SBRef: 295 readouts over slices [0, 1, 2, 3, 4]
```
### cc_prod_synthetic.log
```
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.1726, 0.1562, 0.0921, 0.078, 0.0526]
MBCAL subset MB4 bands [-27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.0754, 0.0721, 0.0663, 0.0479]
MBCAL subset MB3 bands [-54.4, 1.3877787807814457e-15, 54.4]: separated vs own SBRef [0.0659, 0.0406, 0.0357]
MBCAL synthetic band 0 (-54.4 mm): separated vs its SBRef at the acquired lines 0.1725
MBCAL synthetic band 1 (-27.2 mm): separated vs its SBRef at the acquired lines 0.1561
MBCAL synthetic band 2 (+0.0 mm): separated vs its SBRef at the acquired lines 0.0921
MBCAL synthetic band 3 (+27.2 mm): separated vs its SBRef at the acquired lines 0.0780
MBCAL synthetic band 4 (+54.4 mm): separated vs its SBRef at the acquired lines 0.0526
synthetic: recon 47.6 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_cc_prod_synthetic.npz
```
### cc_sbref5_synthetic.log
```
CCBASIS sbref5: fitted on 295 readouts (production would use 120), 12 virtual channels
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.1724, 0.1565, 0.0919, 0.078, 0.0533]
MBCAL subset MB4 bands [-27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.0758, 0.0723, 0.0667, 0.0484]
MBCAL subset MB3 bands [-54.4, 1.3877787807814457e-15, 54.4]: separated vs own SBRef [0.0668, 0.0411, 0.0364]
MBCAL synthetic band 0 (-54.4 mm): separated vs its SBRef at the acquired lines 0.1723
MBCAL synthetic band 1 (-27.2 mm): separated vs its SBRef at the acquired lines 0.1565
MBCAL synthetic band 2 (+0.0 mm): separated vs its SBRef at the acquired lines 0.0918
MBCAL synthetic band 3 (+27.2 mm): separated vs its SBRef at the acquired lines 0.0779
MBCAL synthetic band 4 (+54.4 mm): separated vs its SBRef at the acquired lines 0.0532
synthetic: recon 50.0 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_cc_sbref5_synthetic.npz
```
### cc_svd_synthetic.log
```
CCBASIS svd: fitted on 415 readouts (production would use 120), 12 virtual channels
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.2272, 0.2044, 0.1386, 0.1207, 0.1063]
MBCAL subset MB4 bands [-27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.1114, 0.1041, 0.0953, 0.0832]
MBCAL subset MB3 bands [-54.4, 1.3877787807814457e-15, 54.4]: separated vs own SBRef [0.1017, 0.0645, 0.0589]
MBCAL synthetic band 0 (-54.4 mm): separated vs its SBRef at the acquired lines 0.2271
MBCAL synthetic band 1 (-27.2 mm): separated vs its SBRef at the acquired lines 0.2044
MBCAL synthetic band 2 (+0.0 mm): separated vs its SBRef at the acquired lines 0.1385
MBCAL synthetic band 3 (+27.2 mm): separated vs its SBRef at the acquired lines 0.1206
MBCAL synthetic band 4 (+54.4 mm): separated vs its SBRef at the acquired lines 0.1063
synthetic: recon 46.5 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_cc_svd_synthetic.npz
```
### cc_prod_fit.log
```
fit: recon 44.4 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_cc_prod_fit.npz
```
### cc_sbref5_fit.log
```
CCBASIS sbref5: fitted on 295 readouts (production would use 120), 12 virtual channels
fit: recon 43.3 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_cc_sbref5_fit.npz
```
### cc_svd_fit.log
```
CCBASIS svd: fitted on 415 readouts (production would use 120), 12 virtual channels
fit: recon 42.7 s, 1 multiband units -> /home/local/IMAGO7/mcencini/M/epi3d-scratch/allfx/hcp_cc_svd_fit.npz
```
