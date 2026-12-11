#!/bin/bash
# col2d occipital smear: motion and physiology off; field off (motion on); beside all effects and physiology off
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q114 start (col2d occipital smear)"
for spec in "still:NOMOTION=1 NOPHYSIO=1" "nofield:NOFIELD=1"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh col2d epi l4ldgn_$T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2d_epi_l4ldgn_$T exit $?"
  (cd $A; env $E ./run6.sh col2d gre l4ldgn_$T) > /dev/null 2>&1; lg "sim col2d_gre_l4ldgn_$T exit $?"
  for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
    DEVICE=cuda python unfoldarm.py $(wd col2d_epi_l4ldgn_$T) $O/col2d_epi_l4ldgn_$T.npz col2d $O/col2d_l4l_l4ldgn_$T default > $L/recon_col2d_l4l_l4ldgn_$T.log 2>&1 ); rc=$?; lg "recon col2d_l4l_l4ldgn_$T try $try exit $rc"; [ $rc = 0 ] && break; done
done
c() { echo "$1|$O/col2d_gre_l4ldgn$2.npz|$O/col2d_l4l_l4ldgn$2.npz"; }
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= Z0OFF=0 VIEW=axial TITLE="col2d 0.5 mm R4 x MB2 PF 5/8 (79), deep grey nuclei: all effects, physiology off, motion and physiology off, field off; last of 4 volumes, EPI rigidly registered onto its own GRE, every column on its own GRE's scale" python render_loo.py $D/col2d_physio_dgn.png \
  "$(c 'all effects' '')" "$(c 'physiology off' _nophys)" "$(c 'motion + physiology off' _still)" "$(c 'field off' _nofield)" >> $L/render.log 2>&1
 for t in _still _nofield; do REGISTER=1 CUDA_VISIBLE_DEVICES= python zoomtiles.py $L/zt_col2d$t.png $O/col2d_gre_l4ldgn$t.npz $O/col2d_l4l_l4ldgn$t.npz >> $L/render.log 2>&1; done
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
ims = [(lab, Image.open(L + f).convert("RGB")) for f, lab in (("zt_col2d_all.png", "col2d, all effects"), ("zt_col2d_nophys.png", "col2d, physiology off"),
       ("zt_col2d_still.png", "col2d, motion and physiology off"), ("zt_col2d_nofield.png", "col2d, field off")) if os.path.exists(L + f)]
w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
out = Image.new("RGB", (w, h), "white"); y = 0
for lab, i in ims:
    ImageDraw.Draw(out).text((6, y + 4), lab + ", EPI rigidly registered onto its GRE", fill="black"); out.paste(i, (0, y + 24)); y += i.height + 24
out.save(os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/col2d_physio_zoom.png"))
PY
); lg "render col2d smear arms exit $?"
( flock 9; cd $R; cp $A/q114.sh $D/; git add -A epi; git commit -q -m "epi: col2d occipital smear, motion and field arms

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q114 DONE"
