#!/bin/bash
cd ~/epi3d-7t/allfx; . venv/bin/activate; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=32
O=$HOME/M/epi3d-scratch/allfx
while pgrep -f "queue3.sh" > /dev/null; do sleep 30; done
./run2.sh lam3d gre "" && ./run2.sh lam3d epi "" && (cd exp && python render08.py ../renders/lam3d_allfx.png $O/lam3d_gre.npz $O/lam3d_epi.npz "Laminar 3D 0.8 mm Ry3 x Rz2, PF 6/8, shortest TE: all effects, 7 T (maps not cropped)" >> ../logs/render.log 2>&1)
echo "=== lam3d rendered rc=$? $(date +%T)" >> logs/queue.log
echo "=== QUEUE4 DONE $(date +%T)" >> logs/queue.log
