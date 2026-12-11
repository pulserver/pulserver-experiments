#!/bin/bash
# col32 slab centred on the frontal plane (DGN +10 mm), Ernst 16, 4 volumes (fallbacks for the A40's memory), its GRE,
# recon; the columnar like-for-like with it as the 3D frontal column (registered, Ernst); commit
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q112 start (col32 slab on the frontal plane)"
CZ=15.0; USED=""
for spec in "4:" "3:" "3:SLAB_PAD=0.002"; do IFS=: read N PAD <<< "$spec"
  (cd $A; env CENTRE_Z=$CZ $PAD ./run6.sh col32 epi l4lfro NFRAMES=$N NORECON=1) > /dev/null 2>&1; rc=$?; lg "sim col32_epi_l4lfro ($N volumes ${PAD:-pad 4 mm}) exit $rc"
  [ $rc = 0 ] && { USED="$N volumes, ${PAD:-pad 4 mm}"; break; }
done
(cd $A; env CENTRE_Z=$CZ $PAD ./run6.sh col32 gre l4lfro) > /dev/null 2>&1; lg "sim col32_gre_l4lfro exit $?"
for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
  DEVICE=cuda python unfoldarm.py $(wd col32_epi_l4lfro) $O/col32_epi_l4lfro.npz col32 $O/col32_l4l_l4lfro default > $L/recon_col32_l4l_l4lfro.log 2>&1 ); rc=$?; lg "recon col32_l4l_l4lfro try $try exit $rc"; [ $rc = 0 ] && break; done
g() { echo "$O/${1}_gre_$2.npz"; }; e() { echo "$O/${1}_l4l_$2.npz"; }
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= VIEW=axial TITLE="Columnar 0.5 mm: col2d R4 x MB2 PF 5/8 (79) against col32 (16); frontal (DGN +10 mm; col32 slab centred there), deep grey nuclei, inferior (DGN -33.6 mm, both repositioned); Ernst flips, motion + physiology on, last volume, EPI rigidly registered onto its own GRE, every column on its own GRE's scale" python render_loo.py $D/like4like_columnar.png \
  "2D frontal|$(g col2d l4lfro)|$(e col2d l4lfro)|10" "3D frontal (slab centred)|$(g col32 l4lfro)|$(e col32 l4lfro)|10" \
  "2D deep grey|$(g col2d l4ldgn)|$(e col2d l4ldgn)|0" "3D deep grey|$(g col32 l4ldgn)|$(e col32 l4ldgn)|0" \
  "2D inferior (moved)|$(g col2d l4linf)|$(e col2d l4linf)|-33.6" "3D inferior (slab moved)|$(g col32 l4linf)|$(e col32 l4linf)|-33.6" >> $L/render.log 2>&1); lg "render like4like_columnar.png (frontal slab) exit $?"
echo "col32 frontal column: a slab centred on the frontal plane (CENTRE_Z 15 mm), $USED." >> $D/like4like.md
( flock 9; cd $R; cp $A/q112.sh $D/; git add -A epi; git commit -q -m "epi: like-for-like columnar with col32's slab centred on the frontal plane

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q112 DONE"
