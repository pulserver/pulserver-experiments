#!/bin/bash
# lam2d posterior darkening, continued: the close-out raw reconstructed with the partial-Fourier fill POCS and Margosian
# in place of zero filling (recon only), and a still arm (motion and physiology off, simulated); render beside MB2/MB1
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until grep -q "q128 DONE" $L/queue.log && [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q129 start (lam2d PF fill, still arm)"
for f in pocs margosian; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
  PFFILL=$f T4EMU=1 DEVICE=cuda python unfoldarm.py $(wd lam2d_epi_cl8dgn) $O/lam2d_epi_cl8dgn.npz lam2d $O/lam2d_cl_cl8pf$f default > $L/recon_lam2d_cl_cl8pf$f.log 2>&1 ); lg "recon lam2d pf $f exit $?"; done
(cd $A; NOMOTION=1 NOPHYSIO=1 ./run6.sh lam2d epi cl8still NFRAMES=8 NORECON=1) > /dev/null 2>&1; lg "sim lam2d_epi_cl8still exit $?"
(cd $A; NOMOTION=1 NOPHYSIO=1 ./run6.sh lam2d gre cl8still) > /dev/null 2>&1; lg "sim lam2d_gre_cl8still exit $?"
( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
  T4EMU=1 DEVICE=cuda python unfoldarm.py $(wd lam2d_epi_cl8still) $O/lam2d_epi_cl8still.npz lam2d $O/lam2d_cl_cl8still default > $L/recon_lam2d_cl_cl8still.log 2>&1 ); lg "recon lam2d still exit $?"
g=$O/lam2d_gre_cl8dgn.npz
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; CUDA_VISIBLE_DEVICES= python mbcheck.py $D/lam2d_pfcheck \
  "MB2 close-out (PF zero-filled)|$g|$O/lam2d_cl_cl8dgn.npz" "same raw, PF POCS|$g|$O/lam2d_cl_cl8pfpocs.npz" "same raw, PF Margosian|$g|$O/lam2d_cl_cl8pfmargosian.npz" \
  "motion and physiology off|$O/lam2d_gre_cl8still.npz|$O/lam2d_cl_cl8still.npz" >> $L/render.log 2>&1); lg "render lam2d pfcheck exit $?"
( flock 9; cd $R; cp $A/q129.sh $D/; git add -A epi; git commit -q -m "epi: lam2d posterior darkening, PF fill and still arm

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q129 DONE"
