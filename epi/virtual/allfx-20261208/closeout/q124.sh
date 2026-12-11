#!/bin/bash
# EPI close-out (Matteo 11 Dec: columnar = col32 3D only, col2d dropped): frozen presets (Ernst flips), all effects,
# reconstructed with pulserver main (b91db75) under T4 emulation (16 GiB of the A40, 16 threads).
# 2D (hcp, lam2d): new sims of 8 volumes, last rendered; hcp also at CHESS 2 ppm (PR #477 = CHESS_PPM 3, the harness default here).
# 3D (caipi2mm, lam3d, col32): today's all-effects raws at the same presets (4 volumes; inferior slabs 3 / 2, what fits
# the A40) reconstructed again; each volume holds 23-48 excitations after the chain's dummies, so the last is steady.
# Renders: every EPI rigidly registered onto its own GRE; deep grey nuclei and inferior (DGN -33.6 mm) axial, 3D also
# sagittal and coronal; native-pixel occipital tiles for lam2d, lam3d, col32; per-volume recon timing; caipi2mm profiled.
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout; PM=$HOME/epi3d-7t/pmain/src
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
mkdir -p $D
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
DGN=5.0
rec() {   # rec PROTO EPI_TAG OUT_TAG [ENV...]
  local P=$1 T=$2 OT=$3; shift 3
  for mode in T4 T4 A40; do ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$PM
    env "$@" $( [ $mode = T4 ] && echo T4EMU=1 ) DEVICE=cuda python unfoldarm.py $(wd ${P}_epi_$T) $O/${P}_epi_$T.npz $P $O/${P}_cl_$OT default > $L/recon_${P}_cl_$OT.log 2>&1 ); rc=$?
    lg "recon ${P}_cl_$OT ($mode) exit $rc"; [ $rc = 0 ] && return 0; done; return 1; }
sim() { local P=$1 T=$2; shift 2
  (cd $A; env "$@" ./run6.sh $P epi $T NFRAMES=8 NORECON=1) > /dev/null 2>&1; lg "sim ${P}_epi_$T exit $?"
  (cd $A; env "$@" ./run6.sh $P gre $T) > /dev/null 2>&1; lg "sim ${P}_gre_$T exit $?"; }
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q124 start (EPI close-out)"
sim hcp cl8; sim hcp cl8c2 CHESS_PPM=2; sim lam2d cl8dgn; sim lam2d cl8inf CENTRE_Z=$(python3 -c "print($DGN - 25.6)")
rec hcp cl8 cl8; rec hcp cl8c2 cl8c2; rec lam2d cl8dgn cl8dgn; rec lam2d cl8inf cl8inf
rec caipi2mm l4l l4l; rec lam3d l4ldgn l4ldgn; rec lam3d l4linf l4linf; rec col32 l4ldgn l4ldgn; rec col32 l4linf l4linf
rec caipi2mm l4l prof PROFILE=1
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate; python profsum.py $O/caipi2mm_cl_prof.prof $D/caipi2mm_recon_profile.txt 90 > /dev/null 2>&1); lg "profile summary exit $?"
g() { echo "$O/${1}_gre_$2.npz"; }; e() { echo "$O/${1}_cl_$2.npz"; }
rv() { local view=$1 out=$2 title=$3; shift 3; (cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
  REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= VIEW=$view TITLE="$title" python render_loo.py $L/$out "$@" >> $L/render.log 2>&1); lg "render $out exit $?"; }
T="all effects, Ernst flip, EPI rigidly registered onto its own GRE, every column on its own GRE's scale"
rv axial cl_hcp_ax.png "HCP 2D 1.6 mm MB4 x R2, CHESS 3 ppm; last of 8 volumes; $T" \
  "deep grey nuclei|$(g hcp cl8)|$(e hcp cl8)|0" "inferior (DGN -33.6 mm)|$(g hcp cl8)|$(e hcp cl8)|-33.6" "inferior, CHESS 2 ppm|$(g hcp cl8)|$(e hcp cl8c2)|-33.6"
rv axial cl_lam2d_ax.png "lam2d 0.8 mm R4 x MB2 PF 6/8, CHESS 3 ppm; last of 8 volumes; $T" \
  "deep grey nuclei|$(g lam2d cl8dgn)|$(e lam2d cl8dgn)|0" "inferior (DGN -33.6 mm)|$(g lam2d cl8inf)|$(e lam2d cl8inf)|-33.6"
rv axial cl_caipi2mm_ax.png "3D 2 mm CAIPI; last of 4 volumes; $T" \
  "deep grey nuclei|$(g caipi2mm l4l)|$(e caipi2mm l4l)|0" "inferior (DGN -33.6 mm)|$(g caipi2mm l4l)|$(e caipi2mm l4l)|-33.6"
rv axial cl_lam3d_ax.png "lam3d 0.8 mm; last of 4 volumes (inferior slab: 3); $T" \
  "deep grey nuclei|$(g lam3d l4ldgn)|$(e lam3d l4ldgn)|0" "inferior (DGN -33.6 mm, slab repositioned)|$(g lam3d l4linf)|$(e lam3d l4linf)|-33.6"
rv axial cl_col32_ax.png "col32 0.5 mm 3D; last of 4 volumes (inferior slab: 2); $T" \
  "deep grey nuclei|$(g col32 l4ldgn)|$(e col32 l4ldgn)|0" "inferior (DGN -33.6 mm, slab repositioned)|$(g col32 l4linf)|$(e col32 l4linf)|-33.6"
for P in caipi2mm lam3d col32; do t=$([ $P = caipi2mm ] && echo l4l || echo l4ldgn)
  for v in sagittal coronal; do rv $v cl_${P}_$v.png "$P $v, central; $T" "$v|$(g $P $t)|$(e $P $t)|0"; done; done
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 for s in lam2d:cl8dgn lam3d:l4ldgn col32:l4ldgn; do P=${s%%:*} t=${s##*:}; gt=$([ $P = lam2d ] && echo cl8dgn || echo $t)
   REGISTER=1 CUDA_VISIBLE_DEVICES= python zoomtiles.py $L/cl_zt_$P.png $O/${P}_gre_$gt.npz $O/${P}_cl_$t.npz >> $L/render.log 2>&1; done
 python - <<'PY' >> $L/render.log 2>&1
import os
from PIL import Image, ImageDraw
L = os.path.expanduser("~/M/epi3d-scratch/allfx-20261208/timeseries/logs/")
D = os.path.expanduser("~/epi3d-7t/pe-repo/epi/virtual/allfx-20261208/closeout/")
def row(files, out):
    ims = [Image.open(L + f).convert("RGB") for f in files if os.path.exists(L + f)]
    w = sum(i.width for i in ims); h = max(i.height for i in ims)
    o = Image.new("RGB", (w, h), "white"); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width
    o.save(D + out)
for P in ("hcp", "lam2d"):
    row([f"cl_{P}_ax.png"], f"closeout_{P}.png")
for P in ("caipi2mm", "lam3d", "col32"):
    row([f"cl_{P}_ax.png", f"cl_{P}_sagittal.png", f"cl_{P}_coronal.png"], f"closeout_{P}.png")
ims = [(lab, Image.open(L + f"cl_zt_{P}.png").convert("RGB")) for P, lab in (("lam2d", "lam2d 0.8 mm"), ("lam3d", "lam3d 0.8 mm"), ("col32", "col32 0.5 mm"))]
w = max(i.width for _, i in ims); h = sum(i.height + 24 for _, i in ims)
o = Image.new("RGB", (w, h), "white"); y = 0
for lab, i in ims:
    ImageDraw.Draw(o).text((6, y + 4), lab + ", deep grey nuclei plane, all effects, EPI rigidly registered onto its GRE, native pixels x4", fill="black")
    o.paste(i, (0, y + 24)); y += i.height + 24
o.save(D + "closeout_occipital_tiles.png")
PY
); lg "closeout figures exit $?"
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 python closeout_timing.py $D/closeout_timing \
  "HCP 2D 1.6 mm|$L/recon_hcp_cl_cl8.log|$(wd hcp_epi_cl8)" "lam2d 0.8 mm|$L/recon_lam2d_cl_cl8dgn.log|$(wd lam2d_epi_cl8dgn)" \
  "3D 2 mm CAIPI|$L/recon_caipi2mm_cl_l4l.log|$(wd caipi2mm_epi_l4l)" "lam3d 0.8 mm|$L/recon_lam3d_cl_l4ldgn.log|$(wd lam3d_epi_l4ldgn)" \
  "col32 0.5 mm|$L/recon_col32_cl_l4ldgn.log|$(wd col32_epi_l4ldgn)" >> $L/render.log 2>&1); lg "timing exit $?"
grep -h "T4 emulation\|recon [0-9.]* s,\|TIMESPLIT total" $L/recon_*_cl_*.log > $D/closeout_recon_lines.txt
( flock 9; cd $R; cp $A/q124.sh $D/; cp $EXP/{allfx,unfoldarm,closeout_timing,profsum,render_loo,zoomtiles}.py epi/virtual/; git add -A epi; git commit -q -m "epi: close-out renders, occipital tiles and recon timing on pulserver main

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q124 DONE"
