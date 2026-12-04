# S3 — Changes, Chapter 5

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/05_solar_array_design.md` (≈7 000 words): sections 5.1–5.5 as PLAN.md, four worked examples
  (WE5.1 string design, WE5.2 inverse sizing, WE5.3 one string lost / stuck SADA, WE5.4 mass), summary, 8 problems with answers.
- Scripts: `ch05_cell_model.py` (single-diode fit, shared with ch08; Rsh aligned with ch03_cell.py at 1e5 Ω cm², fixed-ideality
  temperature translation), `ch05_orbit_power.py` (closed form and quadrature by component, stuck-wing laws),
  `ch05_string_design.py`, `ch05_inverse_sizing.py`, `ch05_string_loss_sada.py` (runs `sim/tools/power_budget.py`
  read-only with failure injections by monkey-patching `_make_models`), `ch05_mass.py`, `ch05_problems.py`.
  Also stored the simulator closure run `out/ch05_power_budget_all.json`. Numbers: `NUMBERS_ch05.md`.
- Figures: fig_s3_05_1_layout, fig_s3_05_2_shading, fig_s3_05_4_sada, fig_s3_05_3_nomograph (scripts in figures/scripts).
- Extensions: EXT-S3-09 (dVoc/dT, dJsc/dT), EXT-S3-10 (body-face strings and channel types). Findings: F8 (simulator
  frozen-wing law and manual's 36 %), F8b (stuck SADA below load for 51 % of seize angles; attitude response).
- Design-review findings presented in the text: stuck-drive case (WE5.3); thin buck headroom (0.91 V, wing < 76 °C).
- Plan deviations: answered open question 1 provisionally as buck MPPT (with Ch. 8); the simulator's "string A" loss
  was analysed as a section loss, the ECSS string case as one 18-cell wing string. No new references (SOURCES_ch05 not needed).
- Running the scripts re-executes 00_baseline_check.py (imported by ch05_orbit_power.py), which rewrites
  out/00_baseline.json with identical values and a new timestamp.
- Finding IDs F8–F11 are provisional; the editor should renumber when merging with other chapters' findings.
