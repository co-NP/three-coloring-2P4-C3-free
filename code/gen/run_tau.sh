#!/bin/bash
# Author: Shahid Hussain
# Usage: bash run_tau.sh BINARY N OUTDIR [JOBS]
# Runs BINARY -tCd3 N in JOBS parts (res/mod), writes the kept graphs and stderr per part,
# and prints the summed counts of clean graphs and of kept graphs.
BIN=$1; N=$2; OUT=$3; J=${4:-12}
mkdir -p "$OUT"
for ((r=0; r<J; r++)); do
  ./$BIN -tCd3 -q $N $r/$J > "$OUT/part$r.g6" 2> "$OUT/part$r.err" &
done
wait
cat "$OUT"/part*.g6 > "$OUT/kept.g6"
awk '/clean graphs/ {c += $4; h += $NF} END {print "clean graphs:", c, " kept:", h}' "$OUT"/part*.err
