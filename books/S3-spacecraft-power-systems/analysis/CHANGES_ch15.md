# S3 — Changes, chapter 15 (pass 1, 2026-12-01)

- Wrote `chapters/15_design_to_operations.md` (about 5 900 words): what operations need from design; EPS limits and
  their origin (Table 15.1); COM-001 checked against the design; WE15.1 commissioning baseline by least-squares fit of
  K to simulated telemetry, including a 4 %-weak string group (Table 15.2); array trending with and without the
  Sun-distance factor (Table 15.3); WE15.2 in-orbit capacity estimation, routine and planned deep discharge
  (Table 15.4); seasonal effects; planner constraints and imaging duty as a function of measured K; WE15.3
  end-of-eclipse state-of-charge floor; passivation (EOL-001) and disposal. 6 problems with answers.
- Scripts: `ch15_baseline_fit.py`, `ch15_capacity_estimation.py`, `ch15_trending.py`, `ch15_planning.py`; telemetry
  from `ch13_sim_runs.py` (runs `comm`, `comm_weak`). Numbers in `NUMBERS_ch15.md`.
- Figures: fig_s3_15_1_commissioning, fig_s3_15_2_yield, fig_s3_15_3_capacity.
- No new references; no new EOSAT-1 values.

## Plan deviations
- WE15.2 uses an own ECM (chapter 13 model E) as the faded "truth" instead of tools/battery_cycling (not built).
- WE15.3 is the end-of-eclipse SoC floor plus the imaging duty as a function of measured K; the derivation of the
  planner's 77 % itself is chapter 12's WE12.5 and is not repeated.

## Findings
- **DR-26 (new):** COM-001 step 6's end-of-eclipse SoC > 50 % is 4.2 points above the open-circuit UV flag, inside the
  6-point OCV-curve uncertainty; derived planning floor 62 % (63.4 % with 20 % fade). Operations and card correction.
- **DR-22 (extended):** EOL-001 opens the charge path through the charge regulator; if that state is volatile the
  battery recharges after brown-out. Passivation needs a non-volatile (latching or fused) charge inhibit in addition
  to chapter 12's isolation and receiver-supply points.
- DR-24 (with ch02, ch13): trending without the Sun-distance factor gives meaningless rates for windows shorter than
  several years (−19 %/yr apparent in the first 90 days).
- Teaching results: commissioning measured generation −1.24 % from the closed form with K exactly as designed (the
  drive term, DR-23); telemetry calibration (1 % per channel) limits a 4 % string deficit to 2.8σ; capacity estimate
  biased −24 % by an uncorrected cold battery.
