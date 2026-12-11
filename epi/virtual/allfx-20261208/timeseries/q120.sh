#!/bin/bash
# col2dfz (Feinberg, PF 5/8, 8 posterior loops): field, motion and physiology off at 1 mm and 0.5 mm tissue entries
# (BWSP 5e-4: each 1 mm voxel split into 8 cubes keeping its tissue fractions, field linearly interpolated), plus all
# effects at 0.5 mm; every arm (and the all-effects 1 mm arm again) reconstructed with pulserver main (b91db75, #481)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries; PM=$HOME/epi3d-7t/pmain/src
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3 FOVGUARD=0 CHANNELS=15,1,26,28,31,5,12,7
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
rc_() { for try in 1 2; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$PM
    DEVICE=cuda python unfoldarm.py $(wd col2dfz_epi_$1) $O/col2dfz_epi_$1.npz col2dfz $O/col2dfz_l4l_$2 default > $L/recon_col2dfz_$2.log 2>&1 ); rc=$?; lg "recon col2dfz_$2 (main) try $try exit $rc"; [ $rc = 0 ] && break; done; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q120 start (col2dfz no field / 0.5 mm, pulserver main)"
rc_ occ occm
cp $O/col2dfz_gre_occ.npz $O/col2dfz_gre_occm.npz
for spec in "occ_nofx:NOFIELD=1 NOMOTION=1 NOPHYSIO=1" "occ_nofx05:NOFIELD=1 NOMOTION=1 NOPHYSIO=1 BWSP=5e-4" "occ_05:BWSP=5e-4"; do IFS=: read T E <<< "$spec"
  (cd $A; env $E ./run6.sh col2dfz epi $T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2dfz_epi_$T exit $?"
  (cd $A; env $E ./run6.sh col2dfz gre $T) > /dev/null 2>&1; lg "sim col2dfz_gre_$T exit $?"
  rc_ $T $T
done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 for T in occm occ_nofx occ_nofx05 occ_05; do CUDA_VISIBLE_DEVICES= python colfz.py $L/col2dfz_fov_$T.png $L/col2dfz_occ_$T.png $O/col2dfz_gre_$T.npz $O/col2dfz_l4l_$T.npz $O/col2d_gre_l4ldgn.npz $O/col2d_l4l_l4ldgn.npz >> $L/render.log 2>&1; done
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
D = os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/")
rows = (("occm", "all effects, 1 mm tissue entries"), ("occ_nofx", "field, motion and physiology off, 1 mm entries"),
        ("occ_nofx05", "field, motion and physiology off, 0.5 mm entries"), ("occ_05", "all effects, 0.5 mm entries (field interpolated)"))
for kind, crop in (("occ", 784), ("fov", 0)):
    ims = [(lab, Image.open(L + f"col2dfz_{kind}_{t}.png").convert("RGB")) for t, lab in rows if os.path.exists(L + f"col2dfz_{kind}_{t}.png")]
    ims = [(lab, i.crop((crop, 0, i.width, i.height))) for lab, i in ims]
    w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
    out = Image.new("RGB", (w, h), "white"); y = 0
    for lab, i in ims:
        ImageDraw.Draw(out).text((6, y + 4), "Feinberg col2d R2 x MB2 PF 5/8, 8 posterior loops: " + lab, fill="black")
        out.paste(i, (0, y + 24)); y += i.height + 24
    out.save(D + f"col2dfz_nofield_{kind}.png")
PY
); lg "render col2dfz nofield exit $?"
( flock 9; cd $R; cp $A/q120.sh $D/; cp $EXP/allfx.py $EXP/colfz.py epi/virtual/; git add -A epi; git commit -q -m "epi: Feinberg col2d with field, motion and physiology off, at 1 mm and 0.5 mm tissue entries (pulserver main)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q120 DONE"
