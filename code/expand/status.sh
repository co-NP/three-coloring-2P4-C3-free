#!/bin/bash
# Author: Shahid Hussain
# Usage: status.sh [SEED_CYCLE]: progress of a run_parallel.sh run.
C=${1:-5}
cd "$(dirname "$0")/parts_c$C" || exit 1
total=$(ls p*.log 2>/dev/null | wc -l | tr -d ' ')
done_=$(grep -l "Start of statistics" p*.log 2>/dev/null | wc -l | tr -d ' ')
echo "parts started: $total   finished: $done_"
echo -n "deepest level reached by any part: "
grep -h "new depth" p*.log | awk '{print $4}' | sort -n | tail -1
echo -n "finished parts with maxReached >= 40 (did not terminate): "
grep -h "^maxReached" p*.log | awk '$2>=40' | wc -l | tr -d ' '
echo -n "distinct critical graphs found so far: "
cat p*.g6 | labelg -q 2>/dev/null | sort -u | wc -l | tr -d ' '
echo "by order:"
cat p*.g6 | labelg -q 2>/dev/null | sort -u | awk '{print length($0)}' | sort -n | uniq -c |
  while read cnt len; do echo "  g6-length $len: $cnt"; done
