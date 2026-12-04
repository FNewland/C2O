#!/bin/bash
# Editorial review 2026-12-03: rerun every S5 analysis and figure script from a clean shell (env -i, python3 -I);
# log pass/fail and run time to logs/runlog.tsv and each script's output to logs/<script>.log. About 25 minutes.
HERE="$(cd "$(dirname "$0")" && pwd)"
VOL="$(cd "$HERE/../.." && pwd)"
OUT="$HERE/logs"; mkdir -p "$OUT"
LOG="$OUT/runlog.tsv"; : > "$LOG"
cd $VOL
run() { # name, args...
  s=$(date +%s.%N)
  env -i PATH=/usr/bin:/bin:/usr/local/bin HOME=$HOME MPLBACKEND=Agg python3 -I "$@" > "$OUT/$(basename $1).log" 2>&1
  rc=$?; e=$(date +%s.%N)
  printf "%s\t%s\t%.1f\n" "$1" "$rc" "$(echo "$e - $s" | bc)" >> $LOG
}
run analysis/00_baseline_check.py --json analysis/baseline_out.json
for f in analysis/ch0[1-4]_*.py; do case $f in *astro.py|*forces.py|*density.py) ;; *) run $f;; esac; done
run analysis/ch03_density.py
run analysis/ch05_lifetime.py --json analysis/ch05_lifetime_out.json
for f in analysis/ch05_{density,density_error_alongtrack,lifetime_band,projected_area,problems}.py analysis/ch06_*.py analysis/ch07_*.py analysis/ch08_*.py; do case $f in *odlib.py) ;; *) run $f;; esac; done
for f in analysis/ch09_{impulsive,finite_burn,execution_error,problems}.py analysis/ch1[0-6]_*.py; do run $f; done
for f in figures/scripts/fig_*.py; do run $f; done
run analysis/review_independent_checks.py
