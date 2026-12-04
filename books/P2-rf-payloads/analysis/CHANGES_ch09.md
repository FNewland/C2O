# P2 Chapter 9 — changes log

## 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/09_microwave_radiometry.md` (about 7500 words incl. tables): sections 9.1–9.10 following
  PLAN outcomes, WE9.1 NEΔT (0.197 K; TROPICS benchmark implies T_sys 3650 K and 0.48 K for the what-if),
  WE9.2 footprint and swath (2.86°, 25.6 km nadir, 1072 km swath), WE9.3 calibration budget (0.61 K RSS at
  250 K, Table 9.1), RS.2017 thresholds reproduced from 0.2 k ΔTe B within 0.42 dB (Table 9.2), scanner
  momentum vs EOSAT-1 wheels (0.29 %); 8 problems with answers.
- Scripts `ch09_radiometer.py`, `ch09_calibration_rfi.py` (+ JSON); numbers and checks in `NUMBERS_ch09.md`
  (Monte Carlo check of the radiometer equation; limiting cases of the calibration weights; RS.2017 table
  reproduction; flat vs spherical swath; Planck first-order offset).
- Figures 9.1 passive bands, 9.2 NEΔT vs τ and B, 9.3 calibration line and error.
- Plan deviations: (1) script names follow the `chNN_<topic>.py` convention instead of PLAN's
  `09_radiometer_equation.py` / `09_absorption.py` / `09_calibration_budget.py`. (2) Fig 9.1 is a schematic
  band chart (RS.2017 bands against line centres) and draws no opacity spectrum: a Liebe/P.676 line-by-line
  model needs a spectroscopic table that is not among the verified open sources, and SpaceCDF's P.676
  approximation covers only 1–40 GHz. Recommend adding ITU-R P.676 Annex 1 (free) as a source and redrawing.
  (3) Added Section 9.9 (radiometer verification outline, Table 9.3).
- Tools: no `tools/rfpayload` exists (TOOL_MAP assigns the link/receiver core to T14 `sclink`, S8); all
  numbers computed with the chapter scripts.
- EOSAT-1 values used: `orbit.yaml` (altitude, radius, mean motion), `geometry.yaml` (faces, velocity +X),
  `subsystems/aocs.yaml` (wheel rotor inertia, 5500 rpm), `subsystems/ttc.yaml` (437.5 / 2200 MHz).
  No new extensions (what-if inputs are ASSUMPTIONS in NUMBERS_ch09.md).
- Design-review findings: none against the EOSAT-1 baseline.
- House-style pass done (reversal frames, summary closers, stock words, em dashes: none in body text).
