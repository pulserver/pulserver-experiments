#!/bin/bash
# HCP MB4 x R2 over the same 108.8 mm band-group span (4 bands, 36.27 mm pitch), a band on the deep grey level; main, 12 VC
N=$HOME/M/epi3d-scratch/allfx-20261208/overnight2; L=$N/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/overnight2
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
gpu_free() { until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk "{print \$2}"; }
G4="MB=4 NSLICES=4 PITCH_MM=36.2667 CENTRE_Z=-13.1333"
lg "queue58 MB4 start"
gpu_free; (cd $A; ./run6.sh hcp epi mb4 $G4); lg "sim hcp_epi_mb4 exit $?"
gpu_free; (cd $A; ./run6.sh hcp gre mb4 $G4); lg "sim hcp_gre_mb4 exit $?"
cp $A/logs/hcp_epi_mb4.log $A/logs/hcp_gre_mb4.log $L/
WP=$(wd hcp_epi_mb4)
for try in 1 2; do gpu_free; (. $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; DEVICE=cuda python unfoldarm.py $WP $O/hcp_epi_mb4.npz hcp $O/hcp_main_mb4 default > $L/main_hcp_mb4.log 2>&1); rc=$?; lg "main hcp_mb4 try $try exit $rc"; [ $rc = 0 ] && break; cp $L/main_hcp_mb4.log $L/segv_main_mb4_try$try.log; done
for try in 1 2; do gpu_free; (. $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; DEVICE=cuda python mbcal.py $WP $O/hcp_epi_mb4.npz $O/hcp_mbcal_syn_mb4 synthetic > $L/mbcal_syn_mb4.log 2>&1); rc=$?; lg "mbcal mb4 try $try exit $rc"; [ $rc = 0 ] && break; cp $L/mbcal_syn_mb4.log $L/segv_mbcal_mb4_try$try.log; done
G=$O/hcp_gre_v466.npz; G4N=$O/hcp_gre_mb4.npz
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; export BGROW=0.1 CUDA_VISIBLE_DEVICES=
 TITLE="HCP 2D, all effects, 12 VC, pulserver main: MB4 x R2 vs MB5 x R2 and MB1 (axial, deep grey nuclei; every column a band on this level)" python render_loo.py $D/hcp_mb4_dgn.png "MB1 (target)|$G|$O/hcp_main_sb.npz" "MB5 x R2 (production)|$G|$O/hcp_main_prod.npz" "MB4 x R2, same span|$G4N|$O/hcp_main_mb4.npz" >> $L/render.log 2>&1
 Z0OFF=-27.2 TITLE="HCP 2D MB5 / MB1: the band 27.2 mm below the deep grey level" python render_loo.py $D/hcp_mb4_inferior_mb5.png "MB1 (target)|$G|$O/hcp_main_sb.npz" "MB5 x R2 (production)|$G|$O/hcp_main_prod.npz" >> $L/render.log 2>&1
 Z0OFF=-36.2667 TITLE="HCP 2D MB4 x R2: the band 36.3 mm below the deep grey level (MB4 pitch)" python render_loo.py $D/hcp_mb4_inferior.png "MB4 x R2, same span|$G4N|$O/hcp_main_mb4.npz" >> $L/render.log 2>&1)
lg "queue58 DONE"
