# S3 — Changes, chapter 12 (pass 1, 2026-12-01)

- Wrote `chapters/12_energy_budgets.md` (about 5 400 words): peak vs energy budgets, mode tables, margin definitions
  (GSFC, load-referenced, ratio, ECSS failure case), maturity margins, budgets by phase (LEOP, commissioning, routine,
  manoeuvre, safe, passivation), sustainable imaging duty, seasons and ageing, ECSS failure case, three-way
  reconciliation. Worked examples WE12.1–WE12.6. 9 problems with answers.
- Scripts: ch12_sim_export.py (runs sim/tools/power_budget.py EOL and BOL, stores JSON in out/), ch12_budget.py,
  ch12_phases.py, ch12_duty_cycle.py, ch12_problems.py. Numbers in NUMBERS_ch12.md. The 2026-12-01 simulator run
  reproduced NUMBERS.md H3/H6 exactly.
- Figures: fig_s3_12_1_load_stack (constructed timeline from power_budget conventions), fig_s3_12_2_phases,
  fig_s3_12_3_duty, fig_s3_12_4_margins (plan's 12.3/12.4 swapped to follow the text order).

## Plan deviations
- Chapter length 5 400 words against the plan's 8 000; the plan's content is covered, with WE12.2 (LEOP) and
  WE12.5 (duty) carrying the depth. Worked examples renumbered to follow section order.
- Figure 12.1 is built from the simulator's timeline conventions instead of a simulator time-series export
  (power_budget.py exports only averages).

## Findings for the editor
- C12-1. Energy budget closes with one wing string lost and one cell shorted at a 39.3 % GSFC margin (ECSS asks
  ≥ 5 %); the failure that matters is the protection logic (chapter 11, C11-1).
- C12-2. The imaging power limit (77 % at 1.10 ratio, EOL worst β) is recovered bottom-up to within 0.6 points of
  the simulator and planner; thermal (32 %) and illumination (64 %) bind first.
- C12-3. Passivation needs a battery-isolation switch and a way to hold the bus in the receiver's range on array power
  alone; the battery-clamped bus as configured has neither (links to chapter 10's main-bus limiter, L2, chapter 15).
- C12-4. Manual 01_eps.md §3 mode table (~29 W) remains stale (F4); chapter uses 22.9 W.
