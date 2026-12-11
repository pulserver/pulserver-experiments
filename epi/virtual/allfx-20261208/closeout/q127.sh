#!/bin/bash
# lam2d posterior darkening, MB check: the close-out lam2d (8 volumes, all effects) at MB1, and at MB2 with the field
# off (motion and physiology on as in the close-out); recon on pulserver main (T4 emulation); render beside close-out MB2
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q127 start (lam2d MB1 / MB2 field off)"
for spec in "mb1:MB=1" "nofield:NOFIELD=1"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh lam2d epi cl8$T NFRAMES=8 NORECON=1) > /dev/null 2>&1; lg "sim lam2d_epi_cl8$T exit $?"
  (cd $A; env $E ./run6.sh lam2d gre cl8$T) > /dev/null 2>&1; lg "sim lam2d_gre_cl8$T exit $?"
  ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
    T4EMU=1 DEVICE=cuda python unfoldarm.py $(wd lam2d_epi_cl8$T) $O/lam2d_epi_cl8$T.npz lam2d $O/lam2d_cl_cl8$T default > $L/recon_lam2d_cl_cl8$T.log 2>&1 ); lg "recon lam2d_cl_cl8$T exit $?"
done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; CUDA_VISIBLE_DEVICES= python mbcheck.py $D/lam2d_mbcheck \
  "MB2 (close-out)|$O/lam2d_gre_cl8dgn.npz|$O/lam2d_cl_cl8dgn.npz" "MB1|$O/lam2d_gre_cl8mb1.npz|$O/lam2d_cl_cl8mb1.npz" \
  "MB2, field off|$O/lam2d_gre_cl8nofield.npz|$O/lam2d_cl_cl8nofield.npz" >> $L/render.log 2>&1); lg "render lam2d mbcheck exit $?"
grep -h "MB\b\|multiband\|effects off\|EPI TE" $A/logs/lam2d_epi_cl8mb1.log $A/logs/lam2d_epi_cl8nofield.log > $D/lam2d_mbcheck_logs.txt
( flock 9; cd $R; cp $A/q127.sh $D/; cp $EXP/mbcheck.py epi/virtual/; git add -A epi; git commit -q -m "epi: lam2d posterior darkening, MB1 and MB2 field-off arms

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q127 DONE"
