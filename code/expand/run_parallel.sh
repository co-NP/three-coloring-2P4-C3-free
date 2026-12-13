#!/bin/bash
# Author: Shahid Hussain
# Usage: run_parallel.sh SEED_CYCLE SPLIT_LEVEL MOD JOBS BOUND
# Runs MOD parts of the expansion (res = 0..MOD-1), JOBS at a time.
# Each part writes parts_cC/p<res>.g6 and .log; a part is finished iff its
# log contains "Start of statistics".  The search tree is terminated (finitely
# many critical graphs containing the seed) iff every part reports
# maxReached < BOUND.
set -euo pipefail
C=$1; S=$2; M=$3; J=$4; B=$5
cd "$(dirname "$0")"
D=parts_c$C; mkdir -p $D
seq 0 $((M-1)) | xargs -P "$J" -I{} sh -c \
  "[ -f $D/p{}.log ] && grep -q 'Start of statistics' $D/p{}.log && exit 0; \
   ./expand -l9 -k3 -c$C -s$S -m$M -r{} $B < F_seedC$C.g6 > $D/p{}.g6 2> $D/p{}.log"
echo "all $M parts finished"
