# c2o_testlevels validation cases

Run on 2026-12-01 with Python 3.13, numpy 2.5, scipy 1.18: `pytest tools/testlevels/tests`
gives 96 passed. `c2o-testlevels validate --report md` reproduces the table in section 1.

Status column: **V** = source read and confirmed on 2026-12-01 by a C2O volume (the sources
below are the ones already verified in `books/S1-spacecraft-structures/SOURCES.md` and
`books/V1-assembly-integration-test/SOURCES.md`; no new citation was added for this tool);
**closed form** = no external source needed; **consistency** = agreement with a number
another C2O volume already publishes in its `NUMBERS.md`.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| Flat ASD 0.04 g2/Hz, 20-2000 Hz, sqrt(W df) = sqrt(79.2) | 8.89944 | 8.89944 | ±1e-09 | pass | closed form: g_rms = sqrt(W (f2 - f1)) (closed form, 2026-12-01) |
| Sloped ASD W = 0.04 (f/500)^-1, 500-2000 Hz, int = W1 f1 ln(f2/f1) = 20 ln 4 g2 | 5.26554 | 5.26554 | ±1e-09 | pass | closed form: int p1 (f/f1)^-1 df = p1 f1 ln(f2/f1) (the n = -1 branch) (closed form, 2026-12-01) |
| Sloped ASD W = 0.04 (f/100)^-2, 100-1000 Hz, int = W1 f1 (1 - f1/f2) = 3.6 g2 | 1.89737 | 1.89737 | ±1e-09 | pass | closed form: int p1 (f/f1)^-2 df = p1 f1 (1 - f1/f2) (closed form, 2026-12-01) |
| Sine crossover frequency, 1.25 g at 12.5 mm 0-pk | 4.98 Hz | 4.98403 Hz | ±0.01 Hz | pass | consistency with books/D1 §14.3.2 (4.98 Hz) as recorded in books/V1 NUMBERS H2.5 (consistency, 2026-12-01) |
| EOSAT-1 protoflight random, max(MPE + 3 dB, GEVS workmanship) | 8.19 | 8.1889 | ±0.005 | pass | consistency with books/V1 NUMBERS H1.5 (8.19 grms, numerical envelope 8.189) and books/S1 E-03 (consistency, 2026-12-01) |
| GEVS generalized random, acceptance, <= 22.7 kg (Table 2.4-3) | 10 | 9.98763 | ±0.05 | pass | NASA GSFC, GSFC-STD-7000B (GEVS), 28 April 2021, Table 2.4-3 (overall 10.0 grms) (V, 2026-12-01) <https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf> |
| GEVS generalized random, qualification/protoflight, <= 22.7 kg (Table 2.4-3) | 14.1 | 14.1246 | ±0.05 | pass | NASA GSFC, GSFC-STD-7000B (GEVS), 28 April 2021, Table 2.4-3 (overall 14.1 grms) (V, 2026-12-01) <https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf> |
| GEVS Table 2.4-3 qualification from its printed end values (0.026 g2/Hz at 20 and 2000 Hz) | 14.1 | 14.1356 | ±0.05 | pass | NASA GSFC, GSFC-STD-7000B (GEVS), 28 April 2021, Table 2.4-3 (overall 14.1 grms) (V, 2026-12-01) <https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf> |
| GEVS component minimum workmanship random level (Table 2.4-4) | 6.8 | 6.78924 | ±0.05 | pass | NASA GSFC, GSFC-STD-7000B (GEVS), 28 April 2021, Table 2.4-4 (overall 6.8 grms); as read for books/S1 and V1 SOURCES (V, 2026-12-01) <https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf> |
| SpaceX rideshare random vibration MPE (RPUG v11 Table 4-6) | 5.57 | 5.56782 | ±0.005 | pass | Space Exploration Technologies Corp., Rideshare Payload User's Guide, Version 11, August 2026, Table 4-6 (5.57 grms, P95/50); values cited, table not reproduced (V, 2026-12-01) <https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf> |
| EOSAT-1 OBC protoflight TVAC cold plateau, predicted -12.6 C, GEVS +-10 C | -22.6 degC | -22.6 degC | ±1e-09 degC | pass | consistency with books/V1 NUMBERS H3.2 (-22.6 .. +43.0 C); GEVS §2.6.1 protoflight margin 10 C (consistency, 2026-12-01) |
| EOSAT-1 OBC protoflight TVAC hot plateau, predicted +33 C, GEVS +-10 C | 43 degC | 43 degC | ±1e-09 degC | pass | consistency with books/V1 NUMBERS H3.2 (consistency, 2026-12-01) |
| EOSAT-1 TVAC cycle, 65.6 K span, 1 C/min, 2 h dwell + 3 h test per plateau | 12.19 h | 12.1867 h | ±0.005 h | pass | consistency with books/V1 NUMBERS H4.7 (12.2 h; Ch. 3 text 12.19 h) (consistency, 2026-12-01) |

Notes.
* GEVS prints its overall levels to one decimal (6.8, 14.1, 10.0 grms); the tool gives 6.789,
  14.125 and 9.988 grms from the slope definitions, and 14.136 grms from the rounded end values
  printed in Table 2.4-3. The tolerance ±0.05 grms is the rounding of the published value.
* SpaceX RPUG v11 prints 5.57 grms for Table 4-6; the tool gives 5.5678 grms (±0.005 is the
  rounding). The RPUG values are entered as user data in `examples/eosat1/` (copyright SpaceX;
  values cited, table not reproduced, as in the S1 and V1 sources).

## 2. Independent-route checks (tests)

| # | Quantity | Check | Result | Test |
|---|---|---|---|---|
| 1 | Segment integral of p (f/f1)^n f^k, k = 0, -2, -4, n = -3 ... 2 | closed form vs trapezoid on 400 001 log points | rel. 1e-8 | `test_curve.py::test_segment_integral_matches_quadrature` |
| 2 | Envelope max(2 MPE, workmanship) | exact envelope vs dense pointwise max on 300 001 points | rel. 1e-9 (value), 1e-7 (g_rms) | `test_curve.py::test_envelope_exact_against_dense_max` |
| 3 | Crossing of a flat and a slope-1 ASD | closed form 60 Hz | exact | `test_curve.py::test_lower_envelope_and_crossings` |
| 4 | Notched (stepped) spectrum | integral of a band-scaled flat ASD vs hand sum | exact | `test_curve.py::test_band_scaling_makes_steps_and_integrates_exactly` |
| 5 | GEVS qualification / acceptance | ratio = sqrt 2 (+3 dB as x2 on the ASD) | exact | `test_psd_benchmarks.py::test_gevs_tables_from_standard_file` |
| 6 | SpaceX MPE 925-2000 Hz segment | n = -2 hand form p1 f1 (1 - f1/f2) (books/S1 WE 2.2) | within 0.5 % | `test_psd_benchmarks.py::test_spacex_mpe` |
| 7 | Input displacement and velocity rms, flat ASD | closed forms (books/V1 ch04_shaker_sizing.py) | rel. 1e-12 | `test_psd_benchmarks.py::test_displacement_and_velocity_closed_form_flat` |
| 8 | Miles' equation | equals the exact SDOF integral for wide-band white noise | within 1 % | `test_response.py::test_miles_is_exact_limit_for_white_noise` |
| 9 | SRS routine | half-sine undamped residual spectrum (closed form) and the 4 A T fn asymptote | within 1 % | `test_shock.py::test_srs_routine_against_halfsine_closed_form` |
| 10 | Displacement-limited sine profile | crossover from f_c = sqrt(a g0/d)/(2 pi); d(5 Hz) = stroke | rel. 1e-9 | `test_sine.py::test_displacement_limited_profile_is_exact` |
| 11 | Notched sine profile | SDOF response of the notched input stays at the limit | within 0.2 % | `test_sine.py::test_notch_depth_and_notched_profile` |
| 12 | ECSS tolerance band | exact stepped integral vs trapezoid | rel. 1e-5 | `test_vibration.py::test_tolerance_bands` |
| 13 | P95/50 tolerance factor | k tends to z_p for large n | 0.01 | `test_vibration.py::test_p95_50_small_sample` |
| 14 | Book prototypes | `books/V1 .../ch03_test_levels.py` and `books/S1 .../ch09_psd.py` functions give the same g_rms as the tool (imported read-only, no bytecode written) | rel. 1e-12 (exact), 1e-6 (V1 numerical envelope) | `test_testlevels_cases_cli.py::test_matches_book_prototypes` |
| 15 | SpaceCDF Phase A limiting case | SpaceCDF `services/ait.py` defaults (GEVS 14.1 grms, ±10 C protoflight, 4 cycles) equal the tool's GEVS values (TOOL_MAP §0 rule) | exact | `test_testlevels_cases_cli.py::test_spacecdf_phase_a_limiting_case` |

## 3. EOSAT-1 numbers the tool reproduces

| Volume number | Value in the volume | Tool | Where |
|---|---|---|---|
| V1 H1.1 / S1 H3 GEVS workmanship | 6.79 (6.8) grms | 6.789 | `workmanship().grms()` |
| V1 H1.2, H1.3 GEVS generalized | 14.12 / 9.99 grms | 14.125 / 9.988 | `generalized(...)` |
| V1 H1.4 SpaceX MPE | 5.57 grms | 5.568 | `PSD.grms()` |
| V1 H1.5, S1 E-03, V1-X03 EOSAT-1 protoflight random | 8.19 grms | 8.1889 | `random_level(mpe, "protoflight", "gevs")` |
| V1 H1.6 workmanship governs | 59.9-667 Hz | 59.94-667.3 Hz | `RandomLevel.workmanship_bands_hz` |
| V1 H1.8, R.shaker_force_random_kN, R.input_disp_rms_mm | 24.6 g, 6.02 kN, 0.245 mm | same | `examples/eosat1/eosat1_random_protoflight.yaml` |
| V1 Ch. 9 R.miles_* (100/200/300 Hz, Q 10/25) | 7.9/12.5/11.2/13.7/21.7 grms (exact 7.84/12.47/11.20/13.74/21.69) | same | `miles`, `sdof_grms` |
| V1 Ch. 9 K.srs_eq_* | 24/53/85/60 g | same | `random_equivalent_srs` |
| V1 H2.1-H2.5 sine | 1.08 min, 18.6 mm, 6.06 Hz, 150 Hz, 4.98 Hz | same | `sine_level`, `crossover_frequency`, `sine_test_needed` |
| V1 S.notch_q25_db | -6.9 dB | -6.88 dB | `notch_depth_db` |
| V1 H3.1, H3.2 (Ch. 3 Table 3.5) protoflight TVAC | battery -5..+32 C, OBC -22.6..+43 C | same (GEVS and ECSS routes agree) | `gevs_ranges`, `ecss_ranges` |
| V1 Ch. 10 M.* margin chains | OBC -22.6..+43 / -27.6..+48 / -32.6..+53; target -25..+48 C | same | `aft_from=`, `basis="calculated"`, `capped` |
| V1 H4.6-H4.8 | 65.6 K, 12.19 h, 104.7 h | same | `cycle_duration_s`, `campaign_duration_s` |
| S2 Ch. 13 heater-held battery cold end | ECSS design +4.5 C; GEVS protoflight -0.5 C | same | `heater_setpoint=`, `sensor_accuracy=` |

## 4. Rows not yet confirmed (status C in the standard files)

The output marks every value that rests on these rows with `[TO CONFIRM]`. Confirm them against
the standard before a volume cites them:

* GEVS Table 2.2-2 qualification and acceptance rows (random 2 min / 1 min per axis, sine
  rates 2 / 4 oct/min, quasi-static and shock factors); the protoflight rows are V.
* GEVS workmanship floor for qualification and acceptance (§2.4.2.5); the protoflight floor
  (App. B §2.4.2.3) is V. The GEVS mass attenuation above 22.7 kg is refused, not implemented.
* ECSS-E-ST-10-03C element qualification and acceptance random/sine rows, shock qualification
  and acceptance margins, and the equipment thermal cycle counts (8 / 4 / 4).
* NASA-STD-7003A acceptance (MEFE) row.
