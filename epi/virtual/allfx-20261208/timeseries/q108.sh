#!/bin/bash
# replaces q107: the inferior slabs of lam3d and col32 with fallbacks for the A40's memory (3 volumes; then the tissue
# pad beyond the slab 2 mm in place of 4; then 2 volumes), recons, laminar and columnar renders, md, commit
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until grep -q "q106 DONE" $L/queue.log; do sleep 15; done
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
CZ=$(python3 -c "print(5.0 - 33.6)")
declare -A USED
for P in lam3d col32; do
  for spec in "3:" "3:SLAB_PAD=0.002" "2:SLAB_PAD=0.002"; do IFS=: read N PAD <<< "$spec"
    (cd $A; env CENTRE_Z=$CZ $PAD ./run6.sh $P epi l4linf NFRAMES=$N NORECON=1) > /dev/null 2>&1; rc=$?; lg "sim ${P}_epi_l4linf ($N volumes ${PAD:-pad 4 mm}) exit $rc"
    if [ $rc = 0 ]; then USED[$P]="$N volumes, ${PAD:-pad 4 mm}"; break; fi
  done
  (cd $A; env CENTRE_Z=$CZ $PAD ./run6.sh $P gre l4linf) > /dev/null 2>&1; lg "sim ${P}_gre_l4linf ($PAD) exit $?"
  for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
    DEVICE=cuda python unfoldarm.py $(wd ${P}_epi_l4linf) $O/${P}_epi_l4linf.npz $P $O/${P}_l4l_l4linf default > $L/recon_${P}_l4l_l4linf.log 2>&1 ); rc=$?; lg "recon ${P}_l4l_l4linf try $try exit $rc"; [ $rc = 0 ] && break; done
done
g() { echo "$O/${1}_gre_$2.npz"; }; e() { echo "$O/${1}_l4l_$2.npz"; }
T="motion + physiology on, last volume, own GRE each, every column on its own GRE's scale"
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= VIEW=axial TITLE="Laminar 0.8 mm: lam2d R4 x MB2 PF 6/8 (flip 75) against lam3d (15 at the deep grey nuclei, 18 inferior); frontal (DGN +10 mm), deep grey nuclei, inferior (DGN -33.6 mm, both repositioned); $T" python render_loo.py $D/like4like_laminar.png \
  "2D frontal|$(g lam2d l4lfro)|$(e lam2d l4lfro)|10" "3D frontal|$(g lam3d l4ldgn)|$(e lam3d l4ldgn)|10" \
  "2D deep grey|$(g lam2d l4ldgn)|$(e lam2d l4ldgn)|0" "3D deep grey|$(g lam3d l4ldgn)|$(e lam3d l4ldgn)|0" \
  "2D inferior (moved)|$(g lam2d l4linf)|$(e lam2d l4linf)|-33.6" "3D inferior (slab moved)|$(g lam3d l4linf)|$(e lam3d l4linf)|-33.6" >> $L/render.log 2>&1; lg "render like4like_laminar.png (q108) exit $?"
 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= VIEW=axial TITLE="Columnar 0.5 mm: col2d R4 x MB2 PF 5/8 (flip 67) against col32 (16); frontal (DGN +10 mm), deep grey nuclei, inferior (DGN -33.6 mm, both repositioned); $T" python render_loo.py $D/like4like_columnar.png \
  "2D frontal|$(g col2d l4lfro)|$(e col2d l4lfro)|10" "3D frontal|$(g col32 l4ldgn)|$(e col32 l4ldgn)|10" \
  "2D deep grey|$(g col2d l4ldgn)|$(e col2d l4ldgn)|0" "3D deep grey|$(g col32 l4ldgn)|$(e col32 l4ldgn)|0" \
  "2D inferior (moved)|$(g col2d l4linf)|$(e col2d l4linf)|-33.6" "3D inferior (slab moved)|$(g col32 l4linf)|$(e col32 l4linf)|-33.6" >> $L/render.log 2>&1; lg "render like4like_columnar.png (q108) exit $?")
echo "Inferior slabs (A40 memory): lam3d ${USED[lam3d]}; col32 ${USED[col32]}." >> $D/like4like.md
( flock 9; cd $R; cp $A/q108.sh $D/; cp $EXP/{allfx,render_loo}.py epi/virtual/; git add -A epi; git commit -q -m "epi: like-for-like laminar and columnar with the inferior slabs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q108 DONE"
