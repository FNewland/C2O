#!/bin/bash
# Rerun every analysis and figure script from a clean shell; log pass/fail.
V=/home/claude/fnewland/c2o/books/S7-flight-software
cd "$V"
: > _review/runlog.txt
for f in analysis/*.py figures/scripts/fig_*.py; do
  start=$(date +%s)
  out=$(env -i HOME="$HOME" PATH=/usr/local/bin:/usr/bin:/bin MPLBACKEND=Agg timeout 900 python3 "$f" 2>&1); rc=$?
  echo "$rc $(( $(date +%s)-start ))s $f" >> _review/runlog.txt
  [ $rc -ne 0 ] && { echo "== $f"; echo "$out" | tail -8; } >> _review/failures.txt
done
