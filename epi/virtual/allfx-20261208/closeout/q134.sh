#!/bin/bash
# last EPI job: the close-out lam2d and HCP 2D again with pulserver PR #484 (e53642f9e: each phantom entry split into 4
# points across the thinnest excited slab) in the simulator (pulserver main b91db75 + the PR's two files, PYTHONPATH),
# BWSP 1 mm, 8 volumes, all effects (motion on); recon on main; closeout_lam2d.png / closeout_hcp.png as 03ecfe1
L=$HOME/M/epi3d-scratch/allfx-20261208/timeseries/logs; O=$HOME/M/epi3d-scratch/allfx; A=$HOME/epi3d-7t/allfx; EXP=$A/exp
R=$HOME/epi3d-7t/pe-repo; D=$R/epi/virtual/allfx-20261208/closeout; PS=PYTHONPATH=$HOME/epi3d-7t/p484src
export HDF5_USE_FILE_LOCKING=FALSE MPLBACKEND=Agg FIELD=7.0 PYTHONFAULTHANDLER=1 OPENBLAS_NUM_THREADS=1 CHESS_PPM=3
lg() { echo "=== $* $(date +%T)" | tee -a $L/queue.log >> $A/logs/queue.log; }
wd() { grep -oE "WORKDIR .*" $A/logs/$1.log | awk '{print $2}'; }
DGN=5.0
until [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; do sleep 10; done
lg "q134 start (PR 484 thin-slice split: lam2d, HCP close-out)"
sim() { local P=$1 T=$2; shift 2
  (cd $A; ./run6.sh $P epi $T NFRAMES=8 NORECON=1 $PS "$@") > /dev/null 2>&1; lg "sim ${P}_epi_$T exit $?"
  (cd $A; ./run6.sh $P gre $T $PS "$@") > /dev/null 2>&1; lg "sim ${P}_gre_$T exit $?"
  ( . $HOME/epi3d-7t/vgd/venv/bin/activate; cd $EXP; export PYTHONPATH=$HOME/epi3d-7t/pmain/src
    T4EMU=1 DEVICE=cuda python unfoldarm.py $(wd ${P}_epi_$T) $O/${P}_epi_$T.npz $P $O/${P}_cl_$T default > $L/recon_${P}_cl_$T.log 2>&1 ); lg "recon ${P}_cl_$T exit $?"; }
sim lam2d sp8dgn; sim lam2d sp8inf CENTRE_Z=$(python3 -c "print($DGN - 25.6)"); sim hcp sp8; sim hcp sp8c2 CHESS_PPM=2
g() { echo "$O/${1}_gre_$2.npz"; }; e() { echo "$O/${1}_cl_$2.npz"; }
rv() { local out=$1 title=$2; shift 2; (cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
  REGISTER=1 NORMCOL=1 BGROW=0.1 CUDA_VISIBLE_DEVICES= VIEW=axial TITLE="$title" python render_loo.py $D/$out "$@" >> $L/render.log 2>&1); lg "render $out exit $?"; }
T="all effects, Ernst flip, phantom entries split across the slice (PR 484), EPI rigidly registered onto its own GRE, every column on its own GRE's scale"
rv closeout_hcp.png "HCP 2D 1.6 mm MB4 x R2, CHESS 3 ppm; last of 8 volumes; $T" \
  "deep grey nuclei|$(g hcp sp8)|$(e hcp sp8)|0" "inferior (DGN -33.6 mm)|$(g hcp sp8)|$(e hcp sp8)|-33.6" "inferior, CHESS 2 ppm|$(g hcp sp8)|$(e hcp sp8c2)|-33.6"
rv closeout_lam2d.png "lam2d 0.8 mm R4 x MB2 PF 6/8, CHESS 3 ppm; last of 8 volumes; $T" \
  "deep grey nuclei|$(g lam2d sp8dgn)|$(e lam2d sp8dgn)|0" "inferior (DGN -33.6 mm)|$(g lam2d sp8inf)|$(e lam2d sp8inf)|-33.6"
(cd $EXP; . $HOME/epi3d-7t/v466/venv/bin/activate
 TITLE="lam2d deep grey nuclei, last of 8 volumes, all effects: close-out (1 mm entries, one per slice) against PR 484's split, and the 0.5 mm-entry motion/still arms" CUDA_VISIBLE_DEVICES= python mbcheck.py $D/lam2d_split \
  "close-out, 1 mm entries|$O/lam2d_gre_cl8dgn.npz|$O/lam2d_cl_cl8dgn.npz" "PR 484 split, 1 mm entries|$(g lam2d sp8dgn)|$(e lam2d sp8dgn)" \
  "motion, 0.5 mm entries (no physiology)|$O/lam2d_gre_cl8motion05.npz|$O/lam2d_cl_cl8motion05.npz" "still, 0.5 mm entries|$O/lam2d_gre_cl8still05.npz|$O/lam2d_cl_cl8still05.npz" >> $L/render.log 2>&1); lg "render lam2d split exit $?"
for n in lam2d_epi_sp8dgn lam2d_gre_sp8dgn lam2d_epi_sp8inf hcp_epi_sp8 hcp_gre_sp8 hcp_epi_sp8c2 lam2d_epi_cl8dgn hcp_epi_cl8; do
  echo "$n: $(grep -h 'atoms' $A/logs/$n.log) | $(grep -h 'split into' $A/logs/$n.log | head -1 | sed 's/^.*split/split/') | $(grep -h 'simulated' $A/logs/$n.log)"; done > $D/closeout_split_logs.txt
( flock 9; cd $R; cp $A/q134.sh $D/; git add -A epi; git commit -q -m "epi: lam2d and HCP close-out with PR 484's thin-slice phantom split

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; lg "committed $(git log --oneline -1 | cut -c1-60)" ) 9>$A/.commit.lock
lg "q134 DONE"
