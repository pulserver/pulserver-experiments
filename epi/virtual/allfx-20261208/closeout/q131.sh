#!/bin/bash
# caipi2mm recon timeline against the GIL switch interval (recon only): 0.005 (CPython default), 0.001, 0.0002 s,
# free and paced at scan time, TIMELINE stamps as q128 (pulserver main, T4 emulation)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q131 start (switch interval)"
for sw in 0.005 0.001 0.0002; do for mode in free paced; do
  ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
    env $( [ $mode = paced ] && echo PACE=$O/pace_caipi2mm_epi_l4l.npy ) SWITCH=$sw TIMELINE=$O/tl_caipi2mm_sw${sw}_$mode.json T4EMU=1 DEVICE=cuda \
      python unfoldarm.py $(wd caipi2mm_epi_l4l) $O/caipi2mm_epi_l4l.npz caipi2mm $O/caipi2mm_sw_$mode default > $L/recon_caipi2mm_sw${sw}_$mode.log 2>&1 ); lg "recon caipi2mm switch $sw $mode exit $?"
done; done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 python timeline.py $D/recon_switch_interval $(for sw in 0.005 0.001 0.0002; do for mode in free paced; do echo "switch $sw s, $mode|$O/tl_caipi2mm_sw${sw}_$mode.json|1.635"; done; done)
 python paced_latency.py $D/recon_switch_interval_paced.json $(for sw in 0.005 0.001 0.0002; do echo "switch $sw s|$O/tl_caipi2mm_sw${sw}_paced.json|$O/pace_caipi2mm_epi_l4l.npy"; done)) >> $L/render.log 2>&1; lg "switch tables exit $?"
grep -h "switch interval\|recon [0-9.]* s," $L/recon_caipi2mm_sw*_*.log | cut -c1-90 > $D/recon_switch_interval_lines.txt
( flock 9; cd $R; cp $A/q131.sh $D/; cp $EXP/unfoldarm.py epi/virtual/; git add -A epi; git commit -q -m "epi: caipi2mm recon timeline against the GIL switch interval

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q131 DONE"
