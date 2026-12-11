#!/bin/bash
# lam2d motion darkening against the phantom's through-slice sampling: motion only and still at BWSP 0.5 mm (each 1 mm
# BrainWeb voxel split into 2 x 2 x 2 cubes) beside the 1 mm arms; recon on main; same ratio render
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q132 start (lam2d motion vs still at BWSP 0.5 mm)"
for spec in "motion05:NOPHYSIO=1 BWSP=5e-4" "still05:NOPHYSIO=1 NOMOTION=1 BWSP=5e-4"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh lam2d epi cl8$T NFRAMES=8 NORECON=1) > /dev/null 2>&1; lg "sim lam2d_epi_cl8$T exit $?"
  (cd $A; env $E ./run6.sh lam2d gre cl8$T) > /dev/null 2>&1; lg "sim lam2d_gre_cl8$T exit $?"
  ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
    T4EMU=1 DEVICE=cuda python unfoldarm.py $(wd lam2d_epi_cl8$T) $O/lam2d_epi_cl8$T.npz lam2d $O/lam2d_cl_cl8$T default > $L/recon_lam2d_cl_cl8$T.log 2>&1 ); lg "recon lam2d_cl_cl8$T exit $?"
done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 TITLE="lam2d deep grey nuclei, last of 8 volumes, physiology off: motion against still with the phantom sampled at 1 mm and at 0.5 mm" CUDA_VISIBLE_DEVICES= python mbcheck.py $D/lam2d_bwsp \
  "motion, 1 mm entries|$O/lam2d_gre_cl8motion.npz|$O/lam2d_cl_cl8motion.npz" "still, 1 mm entries|$O/lam2d_gre_cl8still.npz|$O/lam2d_cl_cl8still.npz" \
  "motion, 0.5 mm entries|$O/lam2d_gre_cl8motion05.npz|$O/lam2d_cl_cl8motion05.npz" "still, 0.5 mm entries|$O/lam2d_gre_cl8still05.npz|$O/lam2d_cl_cl8still05.npz") >> $L/render.log 2>&1; lg "render lam2d bwsp exit $?"
grep -h "atoms\|simulated" $A/logs/lam2d_epi_cl8motion05.log $A/logs/lam2d_epi_cl8still05.log > $D/lam2d_bwsp_logs.txt
( flock 9; cd $R; cp $A/q132.sh $D/; git add -A epi; git commit -q -m "epi: lam2d motion darkening against the phantom's 1 mm through-slice sampling

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q132 DONE"
