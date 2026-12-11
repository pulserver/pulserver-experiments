#!/bin/bash
# q124 follow-up: 3D sagittal/coronal panels with short titles (the long ones overflowed), stacks rebuilt; the
# before/after-main recon comparison of the same lam3d and col32 raws added; timing table with the 2D stacks scaled
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout
export MPLBACKEND=Agg CUDA_VISIBLE_DEVICES=
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
for P in caipi2mm lam3d col32; do t=$([ $P = caipi2mm ] && echo l4l || echo l4ldgn)
  for v in sagittal coronal; do REGISTER=1 NORMCOL=1 BGROW=0.1 VIEW=$v TITLE="$P, central $v" python render_loo.py $L/cl_${P}_$v.png "$v|$O/${P}_gre_$t.npz|$O/${P}_cl_$t.npz|0" >> $L/render.log 2>&1; done; done
python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
D = os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/closeout/")
for P in ("caipi2mm", "lam3d", "col32"):
    ims = [Image.open(L + f).convert("RGB") for f in (f"cl_{P}_ax.png", f"cl_{P}_sagittal.png", f"cl_{P}_coronal.png")]
    w = sum(i.width for i in ims); h = max(i.height for i in ims)
    o = Image.new("RGB", (w, h), "white"); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width
    o.save(D + f"closeout_{P}.png")
PY
lg "q125 restack exit $?"
cp $L/cl_oldnew.png $D/closeout_recon_before_after_main.png
( flock 9; cd $R; cp $A/q125.sh $D/; cp $EXP/closeout_timing.py epi/virtual/; git add -A epi; git commit -q -m "epi: close-out 3D panels retitled, timing scaled to whole 2D stacks, recon before/after main

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q125 DONE"
