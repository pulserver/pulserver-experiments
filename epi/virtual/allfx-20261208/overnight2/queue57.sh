#!/bin/bash
# HCP MB5 x R2 CAIPI shift arms (shift s band partitions per ry lines = s/5 FOV alias shift); production recon on main, 12 VC
N=$HOME/M/epi3d-scratch/allfx-20261208/overnight2; L=$N/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/overnight2
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
gpu_free() { until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk "{print \$2}"; }
lg "queue57 CAIPI arms start"
for s in 0 1 3; do
  gpu_free; (cd $A; ./run6.sh hcp epi caipi$s CAIPI=$s); lg "sim hcp_epi_caipi$s exit $?"; cp $A/logs/hcp_epi_caipi$s.log $L/
  WP=$(wd hcp_epi_caipi$s)
  for try in 1 2; do gpu_free; (. $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; DEVICE=cuda python unfoldarm.py $WP $O/hcp_epi_caipi$s.npz hcp $O/hcp_main_caipi$s default > $L/main_hcp_caipi$s.log 2>&1); rc=$?; lg "main hcp_caipi$s try $try exit $rc"; [ $rc = 0 ] && break; done
  for try in 1 2; do gpu_free; (. $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; DEVICE=cuda python mbcal.py $WP $O/hcp_epi_caipi$s.npz $O/hcp_mbcal_syn_caipi$s synthetic > $L/mbcal_syn_caipi$s.log 2>&1); rc=$?; lg "mbcal caipi$s try $try exit $rc"; [ $rc = 0 ] && break; cp $L/mbcal_syn_caipi$s.log $L/segv_mbcal_caipi${s}_try$try.log; done
done
G=$O/hcp_gre_v466.npz
for z in 0 -27.2; do n=$([ $z = 0 ] && echo dgn || echo inferior)
  (cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; Z0OFF=$z BGROW=0.1 CUDA_VISIBLE_DEVICES= TITLE="HCP 2D MB5 x R2, all effects, 12 VC, pulserver main: blipped-CAIPI shift ($n)" python render_loo.py $D/hcp_caipi_$n.png "MB1 (target)|$G|$O/hcp_main_sb.npz" "shift 2 = 2/5 FOV (production)|$G|$O/hcp_main_prod.npz" "shift 1 = FOV/5|$G|$O/hcp_main_caipi1.npz" "shift 3 = 3/5 FOV|$G|$O/hcp_main_caipi3.npz" "shift 0 (no CAIPI)|$G|$O/hcp_main_caipi0.npz" >> $L/render.log 2>&1)
done
lg "queue57 DONE"
