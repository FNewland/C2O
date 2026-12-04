# S4 Chapter 5 — Changes log

## 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/05_sensors.md` (about 7 700 words): sections 5.1–5.7 as planned, four worked examples (magnetometer scalar calibration, six-head CSS accuracy, star-tracker availability over the year, gyro Allan deviation), 4 figures, 3 tables plus the sensor-suite table, 8 problems with answers.
- Scripts: `analysis/ch05_env.py` (shared orbit/Sun/field helpers; independent β check reproduces O1's −31.2 to −20.8° range), `analysis/ch05_sensors.py`; figures `figures/scripts/fig_S4_05_{1..4}_*.py`. Numbers in `analysis/NUMBERS_ch05.md`.
- Plan deviations: script names follow the task's `chNN_<topic>.py` form instead of PLAN.md's `05_allan.py` etc. Worked-example numbering in the text follows the chapter's section order (WE5.1 magnetometer, WE5.2 CSS, WE5.3 star tracker, WE5.4 Allan) rather than the plan's order. NASA-SOA-2026 is not cited for content because its tables were not read on this pass.
- No new references; all citations are keys in `SOURCES.md`.

### Design-review findings (provisional numbers; the last agent renumbers)

- **S4-DR-51** Magnetometer calibration arc: one nadir orbit leaves the orbit-normal bias at 65 nT 1σ (3–4 nT on X, Z); a day or an attitude change is needed. Options in §5.7. Interface: O1 commissioning, Chapter 15.
- **S4-DR-52** Star-tracker Sun exclusion 15° (config) vs 45° (MDA-NST): ST1 blinded 0 % vs 19.0–22.7 % of each orbit; ST2 never. Same issue as E4 / PLAN open question 2, written as a finding with options.
- **S4-DR-53** Simulator truth gyro noise: `noise_dps` added linearly to ARW/√dt gives an effective 0.0015 °/√s at 1 Hz against the filter's 0.001 (1.5×). Chapter 8 measures the NEES effect.
- Also confirmed (existing items): E5 gyro bias mismatch (datasheet floor 8.5× the configured equivalent), B5 (manual says fibre-optic), B6 (manual's 15° FOV and 0.05° per camera).
- Figures renumbered to order of appearance (5.1 CSS, 5.2 ST Sun angle, 5.3 ST error terms, 5.4 Allan).
