#!/bin/bash
# crop off (allfx default since 8 Dec): HCP all effects + leave-one-out, laminar, columnar, then 3D 2 mm
cd ~/epi3d-7t/allfx
. venv/bin/activate; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=32
O=$HOME/M/epi3d-scratch/allfx
./run2.sh hcp epi nocrop
./run2.sh hcp gre plainfield PLAINFIELD=1
./run2.sh hcp gre onlynoise ONLYNOISE=1
for a in nomotion:NOMOTION nophysio:NOPHYSIO nogirf:NOGIRF plainfield:PLAINFIELD nofat:NOFAT onlynoise:ONLYNOISE; do
  ./run2.sh hcp epi ${a%%:*} ${a##*:}=1
done
(cd exp && python render08.py ../renders/hcp_allfx_nocrop.png $O/hcp_gre.npz $O/hcp_epi_nocrop.npz "2D HCP 1.6 mm MB5 x R2, PF 7/8, PE L-R: all effects, 7 T (maps not cropped)" >> ../logs/render.log 2>&1
 python render_loo.py ../renders/hcp_loo.png "all effects|$O/hcp_gre.npz|$O/hcp_epi_nocrop.npz" "no motion|$O/hcp_gre.npz|$O/hcp_epi_nomotion.npz" "no physio|$O/hcp_gre.npz|$O/hcp_epi_nophysio.npz" "no GIRF|$O/hcp_gre.npz|$O/hcp_epi_nogirf.npz" "plain BrainWeb field|$O/hcp_gre_plainfield.npz|$O/hcp_epi_plainfield.npz" "no fat|$O/hcp_gre.npz|$O/hcp_epi_nofat.npz" "noise only|$O/hcp_gre_onlynoise.npz|$O/hcp_epi_onlynoise.npz" >> ../logs/render.log 2>&1)
echo "=== hcp loo rendered rc=$? $(date +%T)" >> logs/queue.log
for p in lam3d col32 caipi2mm; do
  [ -f $O/${p}_gre.npz ] || ./run2.sh $p gre ""
  ./run2.sh $p epi "" && (cd exp && python render08.py ../renders/${p}_allfx.png $O/${p}_gre.npz $O/${p}_epi.npz "$(case $p in lam3d) echo 'Laminar 3D 0.8 mm Ry3 x Rz2, PF 6/8';; col32) echo 'Columnar col32 0.5 mm Ry4 x Rz2, 3 shots, PF 6/8, pose fit off';; *) echo '3D 2 mm Ry2 x Rz4';; esac): all effects, 7 T (maps not cropped)" >> ../logs/render.log 2>&1)
  echo "=== $p rendered rc=$? $(date +%T)" >> logs/queue.log
done
echo "=== QUEUE3 DONE $(date +%T)" >> logs/queue.log
