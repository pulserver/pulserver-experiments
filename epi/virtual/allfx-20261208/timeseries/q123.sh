#!/bin/bash
# col2dfz (Feinberg, PF 5/8, all effects, whole head) received on the 4 HELMET loops whose centres are closest to the occipital pole (15, 26, 28, 1: 14, 51, 60, 62 mm from it)
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries; PM=$HOME/epi3d-7t/pmain/src
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3 FOVGUARD=0 CHANNELS=15,26,28,1
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q123 start (col2dfz 4 loops nearest the occipital pole)"
T=occ_4ch
(cd $A; ./run6.sh col2dfz epi $T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim col2dfz_epi_$T exit $?"
(cd $A; ./run6.sh col2dfz gre $T) > /dev/null 2>&1; lg "sim col2dfz_gre_$T exit $?"
for try in 1 2; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$PM
  DEVICE=cuda python unfoldarm.py $(wd col2dfz_epi_$T) $O/col2dfz_epi_$T.npz col2dfz $O/col2dfz_l4l_$T default > $L/recon_col2dfz_$T.log 2>&1 ); rc=$?; lg "recon col2dfz_$T (main) try $try exit $rc"; [ $rc = 0 ] && break; done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 CUDA_VISIBLE_DEVICES= python colfz.py $L/col2dfz_fov_$T.png $L/col2dfz_occ_$T.png $O/col2dfz_gre_$T.npz $O/col2dfz_l4l_$T.npz $O/col2d_gre_l4ldgn.npz $O/col2d_l4l_l4ldgn.npz >> $L/render.log 2>&1
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
D = os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/")
rows = (("occm", "8 posterior loops, all effects, whole head"), ("occ_cut", "8 posterior loops, all effects, tissue anterior of the folded 80 mm FOV removed"), ("occ_4ch", "4 loops nearest the occipital pole, all effects, whole head"))
for kind, crop in (("occ", 784), ("fov", 0)):
    ims = [(lab, Image.open(L + f"col2dfz_{kind}_{t}.png").convert("RGB")) for t, lab in rows]
    ims = [(lab, i.crop((crop, 0, i.width, i.height))) for lab, i in ims]
    w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
    out = Image.new("RGB", (w, h), "white"); y = 0
    for lab, i in ims:
        ImageDraw.Draw(out).text((6, y + 4), "Feinberg col2d R2 x MB2 PF 5/8, " + lab, fill="black")
        out.paste(i, (0, y + 24)); y += i.height + 24
    out.save(D + f"col2dfz_4ch_{kind}.png")
PY
); lg "render col2dfz 4ch exit $?"
( flock 9; cd $R; cp $A/q123.sh $D/; cp $EXP/allfx.py epi/virtual/; git add -A epi; git commit -q -m "epi: Feinberg col2d received on the 4 loops nearest the occipital pole

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q123 DONE"
