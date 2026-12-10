# HCP MB5 x R2: blipped-CAIPI shift (12 VC, pulserver main 47d0b33)

Shift s = band partitions per ry lines (pypulseqpp sequences/sequence/epi2D_sequence.py caipi_shift; production rule gives 2 for ry 2, MB 5), alias shift s/5 FOV. allfx.py CAIPI=s patches caipi_shift. Self-separation: mbcal.py synthetic (SBRefs collapsed with the recon encoding, separated, scored against the same SBRefs), per band inferior to superior.
### cc_prod_synthetic.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 4, 1, 3, 0, 2, 4, 1, 3, 0], 59 lines
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.1726, 0.1562, 0.0921, 0.078, 0.0526]
```
### mbcal_syn_caipi1.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 3, 4, 0, 1, 2, 3, 4, 0, 1], 59 lines
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.2234, 0.2408, 0.1714, 0.1408, 0.0774]
```
### mbcal_syn_caipi3.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 0, 3, 1, 4, 2, 0, 3, 1, 4], 59 lines
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.1755, 0.1592, 0.1034, 0.0858, 0.054]
```
### mbcal_syn_caipi0.log
```
MBCAL unit (12, 5, 136, 156), bands at [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4] mm, kz cycle [2, 2, 2, 2, 2, 2, 2, 2, 2, 2], 59 lines
MBCAL subset MB5 bands [-54.4, -27.2, 1.3877787807814457e-15, 27.2, 54.4]: separated vs own SBRef [0.3118, 0.3736, 0.2903, 0.2431, 0.1276]
```
### segfaults

None in this round (PYTHONFAULTHANDLER=1 on every run, no segv_* logs). The three earlier ones (mbcal fit on hcp_epi_nomp twice, mbcal synthetic sbref5 once, all before faulthandler) left no stack; each passed on an identical retry.
