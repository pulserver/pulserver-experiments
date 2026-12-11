#!/bin/bash
# recon timeline (no simulation): caipi2mm and HCP close-out raws on pulserver main, T4 emulation; receive()/submit/
# wait/solve stamps (unfoldarm TIMELINE), unpaced and paced at each readout's scan time (PACE, readtimes.py)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until grep -q "q127 DONE" $L/queue.log && [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q128 start (recon timeline, unpaced and paced)"
for spec in "caipi2mm:l4l" "hcp:cl8"; do IFS=: read P T <<< "$spec"
  for mode in free paced; do
    ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
      env $( [ $mode = paced ] && echo PACE=$O/pace_${P}_epi_$T.npy ) TIMELINE=$O/tl_${P}_$mode.json T4EMU=1 DEVICE=cuda \
        python unfoldarm.py $(wd ${P}_epi_$T) $O/${P}_epi_$T.npz $P $O/${P}_tl_$mode default > $L/recon_${P}_tl_$mode.log 2>&1 ); lg "recon ${P} timeline $mode exit $?"
  done
done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; python timeline.py $D/recon_timeline \
  "3D 2 mm CAIPI, free|$O/tl_caipi2mm_free.json|1.635" "3D 2 mm CAIPI, paced at scan time|$O/tl_caipi2mm_paced.json|1.635" \
  "HCP 2D one band group, free|$O/tl_hcp_free.json|1.37" "HCP 2D one band group, paced at scan time|$O/tl_hcp_paced.json|1.37" >> $L/render.log 2>&1); lg "timeline table exit $?"
( flock 9; cd $R; cp $A/q128.sh $D/; cp $EXP/{unfoldarm,readtimes,timeline}.py epi/virtual/; git add -A epi; git commit -q -m "epi: recon timeline, receive against solve, unpaced and paced at scan time

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q128 DONE"
