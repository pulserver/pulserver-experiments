#!/bin/bash
# col2dfz (Feinberg 2018) diagnostics: PF 6/8; all 32 loops; motion and physiology off; then FOV tiles of each, stacked
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3 FOVGUARD=0
P8=15,1,26,28,31,5,12,7
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q119 start (col2dfz diagnostics)"
for spec in "occ_pf68:CHANNELS=$P8 PF=0.75" "occ_32ch:PF=0.625" "occ_still:CHANNELS=$P8 NOMOTION=1 NOPHYSIO=1"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh col2dfz epi $T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2dfz_epi_$T exit $?"
  (cd $A; env $E ./run6.sh col2dfz gre $T) > /dev/null 2>&1; lg "sim col2dfz_gre_$T exit $?"
  for try in 1 2; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
    DEVICE=cuda python unfoldarm.py $(wd col2dfz_epi_$T) $O/col2dfz_epi_$T.npz col2dfz $O/col2dfz_l4l_$T default > $L/recon_col2dfz_$T.log 2>&1 ); rc=$?; lg "recon col2dfz_$T try $try exit $rc"; [ $rc = 0 ] && break; done
done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 for T in occ occ_pf68 occ_32ch occ_still; do CUDA_VISIBLE_DEVICES= python colfz.py $L/col2dfz_fov_$T.png $L/col2dfz_occ_$T.png $O/col2dfz_gre_$T.npz $O/col2dfz_l4l_$T.npz $O/col2d_gre_l4ldgn.npz $O/col2d_l4l_l4ldgn.npz >> $L/render.log 2>&1; done
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
D = os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/")
for kind in ("fov", "occ"):
    ims = [(lab, Image.open(L + f"col2dfz_{kind}_{t}.png").convert("RGB")) for t, lab in (
        ("occ", "Feinberg 2018 as specified: R2 x MB2 PF 5/8, 8 posterior loops, all effects"),
        ("occ_pf68", "PF 6/8 instead of 5/8"), ("occ_32ch", "all 32 loops instead of the 8 posterior"),
        ("occ_still", "motion and physiology off")) if os.path.exists(L + f"col2dfz_{kind}_{t}.png")]
    w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
    out = Image.new("RGB", (w, h), "white"); y = 0
    for lab, i in ims:
        ImageDraw.Draw(out).text((6, y + 4), "col2d reduced FOV 90 x 80 mm, deep grey nuclei plane: " + lab + "; EPI rigidly registered onto its GRE, last of 4 volumes", fill="black")
        out.paste(i, (0, y + 24)); y += i.height + 24
    out.save(D + f"col2dfz_{kind}.png")
PY
); lg "render col2dfz exit $?"
{ for T in occ occ_pf68 occ_32ch occ_still; do echo "$T: $(grep -h 'EPI TE' $A/logs/col2dfz_epi_$T.log)"; done; } > $D/col2dfz.txt
( flock 9; cd $R; cp $A/q118.sh $A/q119.sh $D/; cp $EXP/allfx.py $EXP/colfz.py epi/virtual/; git add -A epi; git commit -q -m "epi: col2d as Feinberg 2018 (reduced FOV, 8 posterior loops) and its diagnostics

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q119 DONE"
