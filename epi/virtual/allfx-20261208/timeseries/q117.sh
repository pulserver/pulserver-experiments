#!/bin/bash
# after q116: the 2-shot col2d recon without the field-pair template, then the q116 render and commit again
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until grep -q "q116 DONE" $L/queue.log; do sleep 10; done
for try in 1 2; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
  NOPAIRTEMPLATE=1 DEVICE=cuda python unfoldarm.py $(wd col2d_epi_l4ldgn_still_2shot) $O/col2d_epi_l4ldgn_still_2shot.npz col2d $O/col2d_l4l_l4ldgn_still_2shot default > $L/recon_col2d_l4l_l4ldgn_still_2shot.log 2>&1 ); rc=$?; lg "recon col2d_l4l_l4ldgn_still_2shot (no pair template) try $try exit $rc"; [ $rc = 0 ] && break; done
sed -n '/^c() {/,/^{ for t in/p' $A/q116.sh | sed '$d' > $A/q117_tail.sh
export L O A EXP R D; export -f lg
bash -c 'source $A/q117_tail.sh'
( flock 9; cd $R; cp $A/q117.sh $D/; cp $EXP/unfoldarm.py epi/virtual/; git add -A epi; git commit -q -m "epi: col2d PF 6/8 two-shot arm (field-pair template off)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q117 DONE"
