# CHANGES — Chapter 10 (Calibration: pre-flight, on-board and vicarious)

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/10_calibration.md` (about 6 800 words): §10.1–10.6 per PLAN.md, six worked examples (dark
  statistics and COM-011 limits; lunar geometry; simulator calibration sequence; desert well fill; vicarious
  match-ups; pre-flight budget), two tables, five figures, summary, nine problems with answers.
- Script `analysis/ch10_calibration.py`; numbers in `analysis/NUMBERS_ch10.md`; proposed extensions in
  `analysis/EXTENSIONS_ch10.md` (X-09a–d).
- Figures: `fig_P1_10_1_cal_equation`, `fig_P1_10_2_preflight_setup`, `fig_P1_10_3_cal_state_machine`,
  `fig_P1_10_4_desert_fill` (additional to the plan), `fig_P1_10_5_uncertainty`.
- Plan deviations: WE numbering expanded from four to six; the trend-detection problem is worked in §10.5.1.
  Lunar irradiance models (ROLO) are not cited because the reference is unverified; IOCCG-14 carries the method.
- Consistent with Chapter 5: dark doubling temperature 7 K, dark shot noise 0.9 e⁻ (ch05 D4). Uses Chapter 8's
  band-line spacing (30 px, 34.7 lines, 1.94 px cross-track offset per band step).

### Design-review findings (provisional numbers)

- **P1-DR-34** COM-011 Step 8 linearity set (1/2/4 ms) saturates over a 0.40-reflectance desert: 560 and 665 nm at
  2 ms, three bands at 4 ms. Options: 0.35/0.7/1.4 ms; ND filter (0.36); lamp steps; darker site. Recommended:
  0.35/0.7/1.4 ms plus lamp-step linearity in flight. Supports Q3.
- **P1-DR-35** COM-011 Step 4 dark limits (std < 10 DN = 97.7 e⁻, 3.9 × read noise; mean < 100 DN tests an undefined
  pedestal) do not test the detector. Recommended: relative limits from pre-flight PTC values, fixed limits kept as
  gross screens. Card change belongs to O1.
- **P1-DR-36** One ocean vicarious site at 5 % per match-up gives 0.85 % after 3 years; 0.5 % needs 8.6 years.
  Recommended: cross-calibration with a large mission plus a stated ~1 % absolute specification; more sites where
  possible.
- **P1-DR-37** Lunar scan needs a constant-rate manoeuvre that `aocs.yaml` does not list (INERTIAL holds attitude,
  SLEW is not rate-regulated across a target). Recommended: interface requirement to S4.
