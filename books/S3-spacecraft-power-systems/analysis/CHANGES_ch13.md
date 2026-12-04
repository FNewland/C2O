# S3 — Changes, chapter 13 (pass 1, 2026-12-01)

- Wrote `chapters/13_modelling_simulation.md` (about 7 200 words): purposes and fidelity levels of EPS models; array
  K constant with an uncertainty budget (Table 13.1) and a best-estimate K; converter and battery model levels; the
  structure, illumination authority, failure injections and known limits of the simulator's `eps_basic` (Tables 13.2,
  13.3); WE13.1 closed form vs simulator over a year with the difference attributed term by term; WE13.2 three battery
  models (simulator replica, ECM with 0.32 Ω + RC, ECM with 0.05 Ω) on the same simulator power profile; comparisons
  with open data; configuration-control tests; WE13.3 cost of the constant 65 °C array temperature. 6 problems with
  answers.
- Scripts: `ch13_sim_runs.py` (drives the production EPS/TCS models read-only through power_budget.py's harness:
  25-date year sweep with per-tick logging, nominal and unshed worst profiles, commissioning runs for ch15),
  `ch13_validation.py`, `ch13_battery_models.py`, `ch13_k_budget.py`. Numbers in `NUMBERS_ch13.md`.
- Figures: fig_s3_13_1_fidelity (schematic), fig_s3_13_2_dataflow (schematic from eps_basic.py),
  fig_s3_13_3_validation, fig_s3_13_4_battery_models.
- No new references; no new EOSAT-1 values (EXTENSIONS_ch13.md).

## Plan deviations
- Script names follow `chNN_<topic>.py` (plan: `13_validation.py`, `13_battery_models.py`).
- WE13.2 uses a replica of the simulator battery plus two ECM variants driven by the simulator's logged power, rather
  than tools/battery_cycling, which does not exist; the series tool map has merged the two proposed S3 tools into
  T7 `powerbal` (plan only). Section 13.5 and Appendix C say so.
- WE13.3 (temperature coupling) added as the "design question where they disagree".
- The plan's "against open data" is a short section collecting earlier chapters' comparisons (no new data).

## Findings
- **DR-23 (new):** the simulator's SADA parks through eclipse (the harness zeroes the sun vector, the generation then
  takes the non-slewing branch) and reacquires at 1°/s: 0.62–0.78 W per orbit, 1.4–1.7 % of generation, which is
  the whole closed-form–simulator offset of chapter 12 (101 % at day 345, 105 % at day 90). Chapter 12's attribution
  to the cylindrical shadow and noise is corrected here: the shadow term is small and of opposite sign, noise is zero.
  Flight-software requirement for S7: keep the drive turning at orbital rate in eclipse.
- DR-24 (with ch02 and ch15): the simulator has no Sun-distance factor.
- K uncertainty (4.7 % EOL, 1σ) is 3.4 times the model-to-model agreement; not a finding, a teaching point.
- The simulator's energy-bucket battery reaches the 28.4 V flag 1.5 h earlier than the ECM on the unshed worst
  profile (conservative); depends on DR-2 and DR-3.

## Notes for the editor
- Chapter 12 (§12.5) states that the offset comes from the cylindrical shadow, the SADA reacquisition and noise, and
  that "Chapter 13 quantifies each"; chapter 13 finds the SADA term alone explains it. Consider a one-line edit to
  §12.5 when merging.
