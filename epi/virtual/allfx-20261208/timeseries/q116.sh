#!/bin/bash
# col2d at PF 6/8 with a shorter train: 2 shots at R4 (TE 36.8 ms), R6 single shot (TE 43.7 ms); motion and physiology off,
# deep grey nuclei, against PF 5/8 production and PF 6/8 single shot (TE 59.2 ms)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3 NOMOTION=1 NOPHYSIO=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q116 start (col2d PF 6/8, shorter train)"
for spec in "still_2shot:SHOTS2D=2 PF=0.75 TE2D=min" "still_r6:RY2D=6 PF=0.75 TE2D=min"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh col2d epi l4ldgn_$T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2d_epi_l4ldgn_$T exit $?"
  (cd $A; env $E ./run6.sh col2d gre l4ldgn_$T) > /dev/null 2>&1; lg "sim col2d_gre_l4ldgn_$T exit $?"
  for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
    DEVICE=cuda python unfoldarm.py $(wd col2d_epi_l4ldgn_$T) $O/col2d_epi_l4ldgn_$T.npz col2d $O/col2d_l4l_l4ldgn_$T default > $L/recon_col2d_l4l_l4ldgn_$T.log 2>&1 ); rc=$?; lg "recon col2d_l4l_l4ldgn_$T try $try exit $rc"; [ $rc = 0 ] && break; done
done
c() { echo "$1|$O/col2d_gre_l4ldgn$2.npz|$O/col2d_l4l_l4ldgn$2.npz"; }
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= Z0OFF=0 VIEW=axial TITLE="col2d 0.5 mm MB2, deep grey nuclei, motion and physiology off: R4 PF 5/8 (production), R4 PF 6/8 single shot, R4 PF 6/8 two shots, R6 PF 6/8; last of 4 volumes, EPI rigidly registered onto its own GRE" python render_loo.py $D/col2d_pf68_train.png \
  "$(c 'R4 PF 5/8, TE 35 ms' _still)" "$(c 'R4 PF 6/8, TE 59 ms' _still_pf68)" "$(c 'R4 PF 6/8, 2 shots' _still_2shot)" "$(c 'R6 PF 6/8' _still_r6)" >> $L/render.log 2>&1
 for t in _still_2shot _still_r6; do REGISTER=1 CUDA_VISIBLE_DEVICES= python zoomtiles.py $L/zt_col2d$t.png $O/col2d_gre_l4ldgn$t.npz $O/col2d_l4l_l4ldgn$t.npz >> $L/render.log 2>&1; done
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
ims = [(lab, Image.open(L + f).convert("RGB")) for f, lab in (("zt_col2d_still.png", "R4 PF 5/8 (production)"), ("zt_col2d_still_pf68.png", "R4 PF 6/8, single shot"),
       ("zt_col2d_still_2shot.png", "R4 PF 6/8, 2 shots"), ("zt_col2d_still_r6.png", "R6 PF 6/8")) if os.path.exists(L + f)]
w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
out = Image.new("RGB", (w, h), "white"); y = 0
for lab, i in ims:
    ImageDraw.Draw(out).text((6, y + 4), "col2d, motion and physiology off, " + lab + ", EPI rigidly registered onto its GRE", fill="black"); out.paste(i, (0, y + 24)); y += i.height + 24
out.save(os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/col2d_pf68_train_zoom.png"))
PY
); lg "render col2d pf68 train exit $?"
{ for t in still_2shot still_r6; do echo "$t: $(grep -h 'EPI TE' $A/logs/col2d_epi_l4ldgn_$t.log)"; done; } > $D/col2d_pf68_train.txt
( flock 9; cd $R; cp $A/q116.sh $D/; cp $EXP/allfx.py epi/virtual/; git add -A epi; git commit -q -m "epi: col2d PF 6/8 with a shorter train (2 shots, R6)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q116 DONE"
