#!/bin/bash
# like-for-like at Ernst flips: rerun the arms simulated at the old flips (HCP x2, col2d x3, lam3d deep grey, 3D 2 mm),
# one at a time on the A40; then every render with the EPI rigidly registered onto its GRE before differencing
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/timeseries
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
DGN=5.0
lg "q109 start (like-for-like at Ernst flips, registered)"
for spec in "hcp:l4ldgn:" "hcp:l4lfro:$(python3 -c "print($DGN+10-16.8)")" "col2d:l4ldgn:" "col2d:l4lfro:$(python3 -c "print($DGN+2.5)")" "col2d:l4linf:$(python3 -c "print($DGN-26.1)")" "lam3d:l4ldgn:" "caipi2mm:l4l:"; do
  IFS=: read P T C <<< "$spec"; envc=${C:+CENTRE_Z=$C}
  (cd $A; env $envc ./run6.sh $P epi $T NFRAMES=4 NORECON=1) > /dev/null 2>&1; lg "sim ${P}_epi_$T (Ernst) exit $?"
  (cd $A; env $envc ./run6.sh $P gre $T) > /dev/null 2>&1; lg "sim ${P}_gre_$T (Ernst) exit $?"
  for try in 1 2 3; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/mb1t/src
    DEVICE=cuda python unfoldarm.py $(wd ${P}_epi_$T) $O/${P}_epi_$T.npz $P $O/${P}_l4l_$T default > $L/recon_${P}_l4l_$T.log 2>&1 ); rc=$?; lg "recon ${P}_l4l_$T (Ernst) try $try exit $rc"; [ $rc = 0 ] && break; done
done
g() { echo "$O/${1}_gre_$2.npz"; }; e() { echo "$O/${1}_l4l_$2.npz"; }
rl() { local out=$1 title=$2; shift 2; (cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= VIEW=axial TITLE="$title" python render_loo.py $D/$out "$@" >> $L/render.log 2>&1); lg "render $out (Ernst, registered) exit $?"; }
T="Ernst flips, motion + physiology on, last volume, EPI rigidly registered onto its own GRE before differencing, every column on its own GRE's scale"
rl like4like_standard.png "Standard: HCP 2D 1.6 mm MB4 x R2 A-P (62) against 3D 2 mm (13.5); frontal (DGN +10 mm), deep grey nuclei, inferior (DGN -33.6 mm); $T" \
  "2D frontal|$(g hcp l4lfro)|$(e hcp l4lfro)|10" "3D frontal|$(g caipi2mm l4l)|$(e caipi2mm l4l)|10" \
  "2D deep grey|$(g hcp l4ldgn)|$(e hcp l4ldgn)|0" "3D deep grey|$(g caipi2mm l4l)|$(e caipi2mm l4l)|0" \
  "2D inferior|$(g hcp l4ldgn)|$(e hcp l4ldgn)|-33.6" "3D inferior|$(g caipi2mm l4l)|$(e caipi2mm l4l)|-33.6"
rl like4like_laminar.png "Laminar 0.8 mm: lam2d R4 x MB2 PF 6/8 (75) against lam3d (18); frontal (DGN +10 mm), deep grey nuclei, inferior (DGN -33.6 mm, both repositioned); $T" \
  "2D frontal|$(g lam2d l4lfro)|$(e lam2d l4lfro)|10" "3D frontal|$(g lam3d l4ldgn)|$(e lam3d l4ldgn)|10" \
  "2D deep grey|$(g lam2d l4ldgn)|$(e lam2d l4ldgn)|0" "3D deep grey|$(g lam3d l4ldgn)|$(e lam3d l4ldgn)|0" \
  "2D inferior (moved)|$(g lam2d l4linf)|$(e lam2d l4linf)|-33.6" "3D inferior (slab moved)|$(g lam3d l4linf)|$(e lam3d l4linf)|-33.6"
rl like4like_columnar.png "Columnar 0.5 mm: col2d R4 x MB2 PF 5/8 (79) against col32 (16); frontal (DGN +10 mm, 2.8 mm inside col32's slab edge), deep grey nuclei, inferior (DGN -33.6 mm, both repositioned); $T" \
  "2D frontal|$(g col2d l4lfro)|$(e col2d l4lfro)|10" "3D frontal|$(g col32 l4ldgn)|$(e col32 l4ldgn)|10" \
  "2D deep grey|$(g col2d l4ldgn)|$(e col2d l4ldgn)|0" "3D deep grey|$(g col32 l4ldgn)|$(e col32 l4ldgn)|0" \
  "2D inferior (moved)|$(g col2d l4linf)|$(e col2d l4linf)|-33.6" "3D inferior (slab moved)|$(g col32 l4linf)|$(e col32 l4linf)|-33.6"
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 for P in hcp lam2d col2d lam3d col32; do REGISTER=1 CUDA_VISIBLE_DEVICES= python zoomtiles.py $L/zt_$P.png $(g $P l4ldgn) $(e $P l4ldgn) >> $L/render.log 2>&1; done
 REGISTER=1 CUDA_VISIBLE_DEVICES= python zoomtiles.py $L/zt_caipi2mm.png $(g caipi2mm l4l) $(e caipi2mm l4l) >> $L/render.log 2>&1
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
names = [("hcp", "HCP 2D 1.6 mm (62)"), ("caipi2mm", "3D 2 mm (13.5)"), ("lam2d", "lam2d 0.8 mm (75)"), ("lam3d", "lam3d 0.8 mm (18)"), ("col2d", "col2d 0.5 mm (79)"), ("col32", "col32 0.5 mm (16)")]
ims = [(lab, Image.open(L + f"zt_{n}.png").convert("RGB")) for n, lab in names if os.path.exists(L + f"zt_{n}.png")]
w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
out = Image.new("RGB", (w, h), "white"); y = 0
for lab, i in ims:
    ImageDraw.Draw(out).text((6, y + 4), lab + ", EPI rigidly registered onto its GRE", fill="black"); out.paste(i, (0, y + 24)); y += i.height + 24
out.save(os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/zoom_tiles.png"))
PY
); lg "zoom tiles (Ernst, registered) done"
python3 - <<'PY'
import os
p = os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/timeseries/like4like.md")
s = open(p).read()
s += ("\n\n## 11 Dec rerun: Ernst flips, registered\n\nEvery arm now at the grey-matter Ernst flip of its TR (HCP 62, 3D 2 mm 13.5, lam2d 75, lam3d 18, col2d 79,"
      " col32 16); the arms first simulated at other flips (HCP, 3D 2 mm, col2d, lam3d at the deep grey nuclei) were simulated again."
      " Before differencing, every EPI is rigidly registered onto its own GRE (bartorch.tools.register_affine, mutual information;"
      " affine_transform, cubic; render08.registered): a slab in 3D, a 2D stack slice by slice in plane. The difference row is"
      " therefore the residual after a rigid alignment: distortion, blur, ghosting and contrast, not bulk position. The zoom tiles"
      " use the same registration.\n")
open(p, "w").write(s)
PY
( flock 9; cd $R; cp $A/q109.sh $D/; cp $EXP/{render08,render_loo,zoomtiles}.py epi/virtual/; git add -A epi; git commit -q -m "epi: like-for-like at Ernst flips, EPI rigidly registered onto its GRE before differencing

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)"; timeout 60 git push -q origin HEAD:claude/epi-allfx-20261208 ) 9>$A/.commit.lock
lg "q109 DONE"
