#!/bin/bash
# run1.sh PROTOCOL ARM : one allfx run on the A40, logged with peak VRAM sampling
cd ~/epi3d-7t/allfx/exp
. ~/epi3d-7t/allfx/venv/bin/activate
export OPENBLAS_NUM_THREADS=32 OMP_NUM_THREADS=32 THREADS=32 DEVICE=cuda FIELD=7.0 TXMAP=$HOME/pp/epi7t/h/b1tx7t.npz MPLBACKEND=Agg
O=$HOME/M/epi3d-scratch/allfx; L=$HOME/epi3d-7t/allfx/logs; mkdir -p $O $L
n=$1_$2
echo "=== $n start $(date +%T)" >> $L/queue.log
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -lms 500 > $L/$n.smi & smi=$!
ARM=$2 /usr/bin/time -v python allfx.py $1 $O/$n > $L/$n.log 2>&1; rc=$?
kill $smi
echo "=== $n exit $rc $(date +%T) smi_peak_MiB $(sort -n $L/$n.smi | tail -1)" >> $L/queue.log
exit $rc
