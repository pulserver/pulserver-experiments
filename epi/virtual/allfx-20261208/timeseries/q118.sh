#!/bin/bash
# col2d as Feinberg et al. 2018 (col2dfz): 90 x 80 mm FOV (PE A-P 80 mm), 180 x 160, R2 x MB2 PF 5/8, flip 67, TR 3 s,
# received on the 8 most posterior HELMET loops; all effects (motion and physiology on); EPI and its GRE; recon only
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3 FOVGUARD=0 CHANNELS=15,1,26,28,31,5,12,7
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q118 start (col2d Feinberg 2018, posterior 8 loops)"
(cd $A; ./run6.sh col2dfz epi occ NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2dfz_epi_occ exit $?"
(cd $A; ./run6.sh col2dfz gre occ) > /dev/null 2>&1; lg "sim col2dfz_gre_occ exit $?"
for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
  DEVICE=cuda python unfoldarm.py $(wd col2dfz_epi_occ) $O/col2dfz_epi_occ.npz col2dfz $O/col2dfz_l4l_occ default > $L/recon_col2dfz_occ.log 2>&1 ); rc=$?; lg "recon col2dfz_occ try $try exit $rc"; [ $rc = 0 ] && break; done
lg "q118 DONE"
