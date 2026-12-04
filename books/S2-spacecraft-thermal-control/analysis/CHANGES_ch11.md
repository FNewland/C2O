# S2 Chapter 11 — change log

## 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/11_worst_cases_margins.md` (about 5 900 words): case construction (environment, season/β,
  attitude, dissipation, array convention, BOL/EOL), uncertainty sources, tornado / deterministic stack / Monte Carlo
  with binomial percentile CIs, ECSS chain and GEVS margins, EOSAT-1 margin table and findings; WE11.1–WE11.3; 8 problems.
- New scripts: `analysis/ch11_cases.py`, `analysis/ch11_margins.py`, `analysis/ch11_monte_carlo.py` (2000 runs per case,
  seed 20261201, 379 s). Numbers in `analysis/NUMBERS_ch11.md`. Figures `fig_S2_11_1_cases` … `fig_S2_11_4_mc`.
- X3 EOL Δα is still the provisional +0.05; the chapter applies it and reports its effect separately (+0.9 K imager,
  +0.8 K OBC) so the final value can be substituted. X1 has no verified ratings for TT&C, AOCS units or wings, so
  they are predicted (Table 11.1) but not margined.
- Plan deviations: Monte Carlo uses 120 orbit steps (resolution error 0.2–0.3 K, recorded); dissipation per case
  from line loads with the measured residual on the structure, not yet the bottom-up EPS budget.

### Design-review findings (provisional numbers)

- **S2-DR-94 — imager survival in cold safe mode and load shed** (series-baseline item "imager survival in the cold
  load-shed case (S2)"; PLAN.md Q4). Unpowered TriScape100 minimum −28.3 to −30.7 °C vs −25 °C survivable; margin
  −13.3 to −15.7 K with U = 10 K, −3.3 to −5.7 K without. Options: 1.5 W payload survival heater on a line kept
  powered in load shed (min −18.8 °C); operational time limit with payload line off in the cold season; both.
- **S2-DR-95 — imager hot margin and FPA in continuous hot-case imaging.** Imager +40.6 °C max (margin −0.6 K EOL,
  +0.4 K BOL); FPA achievable +6.7 °C vs −15 °C setpoint. Options: hot-season imaging constraint and setpoint
  (Ch 12 §12.7: setpoint −8 °C, continuous imaging ≤ ~66 min); larger radiator (not available on the −Z face);
  accept warm detector in long hot-season acquisitions.
- S2-DR-91 (Ch 9) carried into the margin table (battery −15.4 °C with heater lines shed).
- Model issue for CDR (not numbered): the 10 K pre-correlation allowance does not cover the 8 K safe-mode
  attitude-law difference between the harness and the engine; resolve the COARSE_SUN roll and rerun SAFE-C.
