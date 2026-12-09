#!/bin/bash
# Phase 3e, rung 4: walt build for one or more parts in one command, the budget shared (165 s, the chat's limit is 180 s).
cd "$HOME/mnt/walt"; D=paycheck/phase3/3de; T0=$(date +%s)
for p in "$@"; do
  left=$(( 165 - ($(date +%s) - T0) )); [ $left -lt 20 ] && { echo "$p: not started (budget left $left s)"; continue; }
  s=$(date +%s); WALT_BUDGET=$left ./walt build paycheck/$p >> $D/rung4/$p.log 2>&1; e=$?
  echo "$p: exit $e, $(( $(date +%s)-s )) s; $(grep -E '^\[(events|render|concat|mux)\] [0-9.]+ s|STOP|unchanged, skipped' $D/rung4/$p.log | tr '\n' ' ' | cut -c1-230)"
done
