#!/bin/bash
# Author: Shahid Hussain
# Usage: gen/run.sh N [JOBS]
# Generates all 4-vertex-critical (2P4,C3)-free graphs on N vertices into
# data/crit_nN.g6 by splitting geng's search tree into JOBS parts (res/mod).
set -euo pipefail
N=$1; J=${2:-12}
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/data"; TMP="$OUT/tmp_n$N"; mkdir -p "$TMP"
start=$(date +%s)
for ((r=0; r<J; r++)); do
  "$ROOT/gen/geng_crit" -tcd3 "$N" "$r/$J" > "$TMP/part$r.g6" 2> "$TMP/part$r.log" &
done
wait
cat "$TMP"/part*.g6 > "$OUT/crit_n$N.g6"
cnt=$(wc -l < "$OUT/crit_n$N.g6" | tr -d ' ')
echo "n=$N: $cnt graphs, $(( $(date +%s) - start )) s wall, $J jobs" | tee -a "$OUT/runs.log"
rm -rf "$TMP"
