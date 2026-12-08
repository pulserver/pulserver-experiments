#!/bin/bash
# 3D protocols one at a time on the A40: GRE ideal then EPI, then the 08 render
cd ~/epi3d-7t/allfx
. venv/bin/activate; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=32
declare -A T=([caipi2mm]="3D 2 mm Ry2 x Rz4" [lam3d]="Laminar 3D 0.8 mm Ry3 x Rz2, PF 6/8" [col32]="Columnar col32 0.5 mm Ry4 x Rz2, 3 shots, PF 6/8, pose fit off")
for p in caipi2mm lam3d col32; do
  ./run1.sh $p gre && ./run1.sh $p epi && (cd exp && python render08.py ../renders/${p}_allfx.png ~/M/epi3d-scratch/allfx/${p}_gre.npz ~/M/epi3d-scratch/allfx/${p}_epi.npz "${T[$p]}: all effects, 7 T" >> ../logs/render.log 2>&1)
  echo "=== $p rendered rc=$? $(date +%T)" >> logs/queue.log
done
echo "=== ALL 3D DONE $(date +%T)" >> logs/queue.log
