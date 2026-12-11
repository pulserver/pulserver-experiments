#!/bin/bash
# replaces q104: after q103, the two inferior slabs one at a time (lam3d 4 volumes; col32 3 volumes: 4 do not fit the
# A40 at that level), their recons, then the like-for-like renders (per-column scale), zoom tiles, md and commit
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until grep -q "q103 DONE" $L/queue.log; do sleep 15; done
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q106 start (inferior slabs, renders)"
CZ=$(python3 -c "print(5.0 - 33.6)")
for spec in "lam3d:4" "col32:3"; do IFS=: read P N <<< "$spec"
  (cd $A; CENTRE_Z=$CZ ./run6.sh $P epi l4linf NFRAMES=$N NORECON=1) > /dev/null 2>&1; lg "sim ${P}_epi_l4linf (redo, $N volumes) exit $?"
  (cd $A; CENTRE_Z=$CZ ./run6.sh $P gre l4linf) > /dev/null 2>&1; lg "sim ${P}_gre_l4linf (redo) exit $?"
  for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
    DEVICE=cuda python unfoldarm.py $(wd ${P}_epi_l4linf) $O/${P}_epi_l4linf.npz $P $O/${P}_l4l_l4linf default > $L/recon_${P}_l4l_l4linf.log 2>&1 ); rc=$?; lg "recon ${P}_l4l_l4linf (redo) try $try exit $rc"; [ $rc = 0 ] && break; done
done
sed -n '/^g() {/,$p' $A/q103.sh | sed '/^( flock 9/,$d' > $A/q106_tail.sh
export L O A EXP R D; export -f lg
bash -c 'source $A/q106_tail.sh'
cat >> $D/like4like.md <<'MD'

Flips (each arm's EPI and its GRE share it): HCP 45, 3D 2 mm 11, col2d 67, lam3d at the deep grey nuclei 15 (simulated before the
Ernst-angle presets of 11 Dec); lam2d 75, lam3d inferior 18, col32 16 (Ernst). col32's inferior slab: 3 volumes (4 do not fit the
A40's memory at that level). FOV guard margin 14 mm (the inferior head sits 14.8 mm from lam3d's read FOV edge). Every
column is scaled to its own GRE's brain 99th percentile (render_loo NORMCOL).
MD
( flock 9; cd $R; cp $A/q106.sh $D/; cp $EXP/{allfx,render_loo}.py epi/virtual/; git add -A epi; git commit -q -m "epi: like-for-like 2D against 3D at each resolution, zoom tiles

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q106 DONE"
