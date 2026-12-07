#!/bin/bash
# usage: run_arm.sh TAG ARM NOISE   (col32lo, POSES=1,1 FRAMES=2 POSEMODE=jerk TEXTBOOK=0, CPU only)
cd /home/local/IMAGO7/mcencini/epi3d-7t/col32lo; . ./env454.sh
export CUDA_VISIBLE_DEVICES= POSES=1,1 FRAMES=2 POSEMODE=jerk TEXTBOOK=0 NOISE=$3 ARM=$2 THREADS=16 OMP_NUM_THREADS=16
export HELMET=/home/local/IMAGO7/mcencini/pp/epi7t/helmet32.npz MEMCAP_LOG=runs/$1_memcap.log
t0=$(date +%s)
nice /home/local/IMAGO7/mcencini/epi3d-7t/memcap.sh 41943040 python pulserver-experiments/epi/cheap3d/posefit_arms.py col32lo runs/$1 > runs/$1.log 2>&1
echo "rc=$? wall $(( $(date +%s) - t0 )) s" >> runs/$1.log
