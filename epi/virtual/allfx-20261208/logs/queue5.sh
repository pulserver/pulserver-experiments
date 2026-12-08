#!/bin/bash
cd ~/epi3d-7t/allfx; . venv/bin/activate; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=32
O=$HOME/M/epi3d-scratch/allfx
while pgrep -f "queue3.sh|queue4.sh" > /dev/null; do sleep 30; done
./run2.sh col32 epi nomotion NOMOTION=1 && (cd exp && python render08.py ../renders/col32_allfx_nomotion.png $O/col32_gre.npz $O/col32_epi_nomotion.npz "Columnar col32 0.5 mm Ry4 x Rz2, 3 shots, PF 6/8, pose fit off: all effects but motion, 7 T (maps not cropped)" >> ../logs/render.log 2>&1)
echo "=== col32 nomotion rendered rc=$? $(date +%T)" >> logs/queue.log
