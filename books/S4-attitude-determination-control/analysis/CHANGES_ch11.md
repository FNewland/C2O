# S4 Chapter 11 — Changes

## 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/11_pointing_budgets.md` (about 5 200 words): ECSS-E-ST-60-10C indices and windows, statistical interpretations, ESSB-HB-E-003 steps, AKE and APE budgets for FINE_POINT (WE11.1, WE11.2), wheel jitter as an imbalance allocation, RPE over the 8.4 s scene (WE11.3), worst-case versus RSS, summary table, flight update; 8 problems with answers.
- Script: `ch11_budget_eosat1.py` (MEKF steady-state model, budget, simulator FINE statistics and RPE windows, deadband drift, imbalance allocation). Numbers in `NUMBERS_ch11.md`; assumptions X11-1 to X11-5 in `EXTENSIONS_ch11.md`.
- Figures: `fig_S4_11_1_indices`, `_2_budget`, `_3_interpretations` (synthetic illustration, fixed seed), `_4_jitter`.
- Plan deviations: `tools/pointing_budget` (T2/T8) not built, so the budget is a script; WE11.4 (PEET cross-check) replaced by the simulator's FINE run as the independent route; E6 (wheel imbalance) is still unsourced, so jitter is an allocation; chapter length about 5 200 words against 7 500.
- Design-review findings (provisional):
  - **S4-DR-36** The proposed RPE (6.7″ over 8.4 s, 3σ, extension E2) is not met: simulator 99.73 % RPE 21–22″; the FINE deadband (0.005° = 18″) is wider than the requirement; the capture rate gate (0.005 °/s) admits 151″ in a scene (23×). Options: smaller deadband, tighter rate gate, or move to a relative-knowledge requirement with ground registration (P1).
  - **S4-DR-37** AKE dominated by two uncalibrated alignment biases (88 % of variance); in-flight alignment calibration needed. The simulator applies the 40″ about-boresight noise on body Z for both trackers; for ST2 the weak axis should project onto Y and Z (body-Y raw noise 28.6″).
