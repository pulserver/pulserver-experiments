#!/bin/bash
# HCP 2D at the new MB4 x R2 preset (allfx.py hcp: 4 bands 33.6 mm apart, TR 1.24 s), 8 volumes; main, 12 VC; T4 timing
N=$HOME/M/epi3d-scratch/allfx-20261208/overnight2; L=$N/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/overnight2
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
gpu_free() { until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk "{print \$2}"; }
lg "queue59 HCP MB4 preset start"
gpu_free; (cd $A; ./run6.sh hcp epi mb4p NFRAMES=8); lg "sim hcp_epi_mb4p exit $?"
gpu_free; (cd $A; ./run6.sh hcp gre mb4p); lg "sim hcp_gre_mb4p exit $?"
cp $A/logs/hcp_epi_mb4p.log $A/logs/hcp_gre_mb4p.log $L/
WP=$(wd hcp_epi_mb4p)
for try in 1 2; do gpu_free; (. $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; T4EMU=1 DEVICE=cuda python unfoldarm.py $WP $O/hcp_epi_mb4p.npz hcp $O/hcp_main_mb4p default > $L/t4_hcp_mb4p.log 2>&1); rc=$?; lg "t4 hcp_mb4p try $try exit $rc"; [ $rc = 0 ] && break; cp $L/t4_hcp_mb4p.log $L/segv_t4_mb4p_try$try.log; done
G=$O/hcp_gre_mb4p.npz
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; export BGROW=0.1 CUDA_VISIBLE_DEVICES=
 for spec in "dgn:0:deep grey nuclei" "inferior:-33.6:band 33.6 mm below" "superior:33.6:band 33.6 mm above"; do IFS=: read n z t <<< "$spec"
   Z0OFF=$z TITLE="HCP 2D MB4 x R2 (new preset: 84 slices, 21 groups, TR 1.24 s), all effects, 12 VC, pulserver main, volume 8 of 8 ($t)" python render_loo.py $D/hcp_mb4p_$n.png "MB4 x R2 production|$G|$O/hcp_main_mb4p.npz" >> $L/render.log 2>&1; done)
lg "queue59 DONE"
