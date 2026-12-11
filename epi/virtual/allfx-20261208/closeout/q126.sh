#!/bin/bash
# lam2d posterior darkening, recon only (no simulation): the lam2d close-out raw reconstructed again on pulserver main
# with every unit's image and the fitted odd/even phase dumped, odd/even phase correction on and off (NOPHASECORR)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
W=$(grep -oE "WORKDIR .*" $A/logs/lam2d_epi_cl8dgn.log | awk '{print $2}')
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q126 start (lam2d odd/even phase on/off, recon only)"
for spec in "pc:" "nopc:NOPHASECORR=1"; do IFS=: read T E <<< "$spec"
  rm -rf $O/dump2_lam2d_$T
  ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src HDF5_USE_FILE_LOCKING=FALSE OPENBLAS_NUM_THREADS=1
    env $E T4EMU=1 DEVICE=cuda DUMP=$O/dump2_lam2d_$T python unfoldarm.py $W $O/lam2d_epi_cl8dgn.npz lam2d $O/lam2d_diag_$T default > $L/recon_lam2d_diag_$T.log 2>&1 ); lg "recon lam2d_diag_$T exit $?"
done
lg "q126 DONE"
