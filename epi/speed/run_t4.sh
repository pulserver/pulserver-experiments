#!/bin/bash
# T4-class timing queue of the pruned EPI recon (prune_t4.py); one GPU job at a time under ~/a40.lock, each started only
# when no other process holds the A40; host tree RSS capped at 150 GB (memcap.sh).
W=$HOME/M/epi3d-scratch/prune; X=$W/pulserver-experiments; O=$W/out; L=$W/logs; mkdir -p $O $L
. $HOME/venvs/epi-prune/bin/activate
export OPENBLAS_NUM_THREADS=32 OMP_NUM_THREADS=32 THREADS=32 DEVICE=cuda TEXTBOOK=0 NOISE=0.002 HELMET=$X/coils/helmet32.npz
cd $X
[ -f coils/helmet32.npz ] || (cd coils && python helmet.py 32 > $L/helmet.log 2>&1)
gpu_free() { [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
go() { local name=$1; shift
  until gpu_free; do sleep 30; done
  echo "=== $name start $(date +%T)" >> $L/queue.log
  flock $HOME/a40.lock env MEMCAP_LOG=$L/memcap.log $HOME/epi3d-7t/memcap.sh 150000000 env "$@" > $L/$name.log 2>&1
  echo "=== $name exit $? $(date +%T)" >> $L/queue.log; }
P=epi/speed/prune_t4.py
go hcp_grappa MAPS=sbref_prod REPS=5 RECON_PATH=grappa python $P epi/cheap2d/cheap2d.py hcp epi/cheap2d/patterns/hcp.npz $O/hcp_grappa
go hcp_sense  MAPS=sbref_prod REPS=5 RECON_PATH=sense  python $P epi/cheap2d/cheap2d.py hcp epi/cheap2d/patterns/hcp.npz $O/hcp_sense
for prot in caipi2mm lam3d col32; do
  extra=; [ $prot = caipi2mm ] && extra=RZ=4
  go ${prot}_grappa $extra T4_REPEAT=3 RECON_PATH=grappa python $P epi/cheap3d/cheap3d.py $prot $O/${prot}_grappa
  go ${prot}_sense  $extra T4_REPEAT=3 RECON_PATH=sense  python $P epi/cheap3d/cheap3d.py $prot $O/${prot}_sense
done
echo "=== ALL DONE $(date +%T)" >> $L/queue.log
