#!/bin/bash
cd ~/epi3d-7t/allfx; . venv/bin/activate; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=32
O=$HOME/M/epi3d-scratch/allfx
./run2.sh caipi2mm epi clean ONLYNOISE=1 NONOISE=1
echo "=== caipi2mm clean done $(date +%T)" >> logs/queue.log
./run2.sh lam3d epi "" && (cd exp && python render08.py ../renders/lam3d_allfx.png $O/lam3d_gre.npz $O/lam3d_epi.npz "Laminar 3D 0.8 mm Ry3 x Rz2, PF 6/8, shortest TE: all effects, 7 T (maps not cropped)" >> ../logs/render.log 2>&1)
echo "=== lam3d rendered rc=$? $(date +%T)" >> logs/queue.log
./run2.sh col32 gre onlynoise ONLYNOISE=1
./run2.sh col32 epi onlynoise ONLYNOISE=1
./run2.sh col32 epi clean ONLYNOISE=1 NONOISE=1
cd exp
for v in axial coronal; do
  VIEW=$v TITLE="Columnar col32 0.5 mm Ry4 x Rz2, 3 shots, PF 6/8, pose fit off, 7 T ($v): all effects vs noise only vs noise-free" python render_loo.py ../renders/col32_loo_$v.png "all effects|$O/col32_gre.npz|$O/col32_epi.npz" "all but motion|$O/col32_gre.npz|$O/col32_epi_nomotion.npz" "noise only|$O/col32_gre_onlynoise.npz|$O/col32_epi_onlynoise.npz" "noise-free, all off|$O/col32_gre_onlynoise.npz|$O/col32_epi_clean.npz" >> ../logs/render.log 2>&1
done
cd ..; echo "=== col32 loo rendered rc=$? $(date +%T)" >> logs/queue.log
