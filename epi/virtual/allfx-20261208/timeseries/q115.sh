#!/bin/bash
# col2d occipital smear survives motion, physiology and field off: what is left is the encoding. Motion and physiology
# off, deep grey nuclei: POCS PF fill (recon of the still raw), PF 6/8 (shortest TE), single band (MB1)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3 NOMOTION=1 NOPHYSIO=1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
rec() { local raw=$1 out=$2; shift 2; for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
  env "$@" DEVICE=cuda python unfoldarm.py $(wd $raw) $O/$raw.npz col2d $O/$out default > $L/recon_$out.log 2>&1 ); rc=$?; lg "recon $out try $try exit $rc"; [ $rc = 0 ] && return 0; done; return 1; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q115 start (col2d smear: encoding)"
rec col2d_epi_l4ldgn_still col2d_l4l_l4ldgn_still_pocs PFFILL=pocs
for spec in "still_pf68:PF=0.75 TE2D=min" "still_mb1:MB=1"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh col2d epi l4ldgn_$T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2d_epi_l4ldgn_$T exit $?"
  (cd $A; env $E ./run6.sh col2d gre l4ldgn_$T) > /dev/null 2>&1; lg "sim col2d_gre_l4ldgn_$T exit $?"
  rec col2d_epi_l4ldgn_$T col2d_l4l_l4ldgn_$T
done
c() { echo "$1|$O/col2d_gre_l4ldgn$2.npz|$O/col2d_l4l_l4ldgn$3.npz"; }
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= Z0OFF=0 VIEW=axial TITLE="col2d 0.5 mm R4 x MB2, deep grey nuclei, motion and physiology off: PF 5/8 zero fill (production), PF 5/8 POCS, PF 6/8 (shortest TE), single band; last of 4 volumes, EPI rigidly registered onto its own GRE" python render_loo.py $D/col2d_smear_encoding.png \
  "$(c 'PF 5/8, zero fill' _still _still)" "$(c 'PF 5/8, POCS' _still _still_pocs)" "$(c 'PF 6/8' _still_pf68 _still_pf68)" "$(c 'single band' _still_mb1 _still_mb1)" >> $L/render.log 2>&1
 for t in _still_pocs:_still _still_pf68:_still_pf68 _still_mb1:_still_mb1; do e=${t%%:*}; g=${t##*:}; REGISTER=1 CUDA_VISIBLE_DEVICES= python zoomtiles.py $L/zt_col2d$e.png $O/col2d_gre_l4ldgn$g.npz $O/col2d_l4l_l4ldgn$e.npz >> $L/render.log 2>&1; done
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
ims = [(lab, Image.open(L + f).convert("RGB")) for f, lab in (("zt_col2d_still.png", "PF 5/8, zero fill"), ("zt_col2d_still_pocs.png", "PF 5/8, POCS"),
       ("zt_col2d_still_pf68.png", "PF 6/8"), ("zt_col2d_still_mb1.png", "single band")) if os.path.exists(L + f)]
w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
out = Image.new("RGB", (w, h), "white"); y = 0
for lab, i in ims:
    ImageDraw.Draw(out).text((6, y + 4), "col2d, motion and physiology off, " + lab + ", EPI rigidly registered onto its GRE", fill="black"); out.paste(i, (0, y + 24)); y += i.height + 24
out.save(os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/col2d_smear_zoom.png"))
PY
); lg "render col2d smear encoding exit $?"
{ for t in still_pf68 still_mb1; do echo "$t: $(grep -h 'EPI TE' $A/logs/col2d_epi_l4ldgn_$t.log)"; done; } > $D/col2d_smear_encoding.txt
( flock 9; cd $R; cp $A/q115.sh $D/; git add -A epi; git commit -q -m "epi: col2d occipital smear against the encoding (PF fill, PF 6/8, single band)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q115 DONE"
