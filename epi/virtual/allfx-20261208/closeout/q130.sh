#!/bin/bash
# lam2d posterior darkening, motion against physiology: the close-out lam2d with motion only and with physiology only
# (8 volumes, recon on main); figure with the close-out, still, motion-only and physiology-only arms; the PF-check
# figure re-titled (its title was the MB check's)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q130 start (lam2d motion only / physiology only)"
for spec in "motion:NOPHYSIO=1" "physio:NOMOTION=1"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh lam2d epi cl8$T NFRAMES=8 NORECON=1) > /dev/null 2>&1; lg "sim lam2d_epi_cl8$T exit $?"
  (cd $A; env $E ./run6.sh lam2d gre cl8$T) > /dev/null 2>&1; lg "sim lam2d_gre_cl8$T exit $?"
  ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
    T4EMU=1 DEVICE=cuda python unfoldarm.py $(wd lam2d_epi_cl8$T) $O/lam2d_epi_cl8$T.npz lam2d $O/lam2d_cl_cl8$T default > $L/recon_lam2d_cl_cl8$T.log 2>&1 ); lg "recon lam2d_cl_cl8$T exit $?"
done
g=$O/lam2d_gre_cl8dgn.npz
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 TITLE="lam2d deep grey nuclei, last of 8 volumes: close-out MB2, the same raw with POCS and Margosian partial-Fourier fills, and motion and physiology off" CUDA_VISIBLE_DEVICES= python mbcheck.py $D/lam2d_pfcheck \
  "MB2 close-out (PF zero-filled)|$g|$O/lam2d_cl_cl8dgn.npz" "same raw, PF POCS|$g|$O/lam2d_cl_cl8pfpocs.npz" "same raw, PF Margosian|$g|$O/lam2d_cl_cl8pfmargosian.npz" \
  "motion and physiology off|$O/lam2d_gre_cl8still.npz|$O/lam2d_cl_cl8still.npz"
 TITLE="lam2d deep grey nuclei, last of 8 volumes: all effects, still, motion only, physiology only" CUDA_VISIBLE_DEVICES= python mbcheck.py $D/lam2d_motioncheck \
  "all effects (close-out)|$g|$O/lam2d_cl_cl8dgn.npz" "motion and physiology off|$O/lam2d_gre_cl8still.npz|$O/lam2d_cl_cl8still.npz" \
  "motion only|$O/lam2d_gre_cl8motion.npz|$O/lam2d_cl_cl8motion.npz" "physiology only|$O/lam2d_gre_cl8physio.npz|$O/lam2d_cl_cl8physio.npz") >> $L/render.log 2>&1; lg "render lam2d motioncheck exit $?"
grep -h "MOTION\|motion" $A/logs/lam2d_epi_cl8motion.log | head -5 > $D/lam2d_motioncheck_logs.txt
( flock 9; cd $R; cp $A/q130.sh $D/; cp $EXP/mbcheck.py epi/virtual/; git add -A epi; git commit -q -m "epi: lam2d posterior darkening, motion only and physiology only

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q130 DONE"
