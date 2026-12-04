# NUMBERS — Chapter 13 (thermal testing)

Run 2026-12-01. All scripts in `analysis/`; rerun in this order: `ch13_test_levels.py`, `ch13_stabilisation.py`,
`ch13_chamber.py`, `ch13_problems.py` (the last two read the others' JSON; `ch13_chamber.py` reads
`ch13_stabilisation.json`; `ch13_problems.py` reads all three). Shared model: `ch13_netlib.py` (independent
implementation of the `tcs.yaml network:` block; self-check `python3 ch13_netlib.py` reproduces the simulator's
nominal and hot cases within 0.6 K for structure, OBC, battery and imager means, OBC_THERMAL_ANALYSIS §8.1).

Labels: [Calc] script result; [Cfg] configuration; [Sim] simulator run (`docs/plan_2026-11/obc_thermal/network_summary.json`);
[ASSUMPTION] stated basis.

## Model inputs used throughout

| Item | Value | Basis |
|---|---|---|
| Hot-case dissipation | 41.55 W (OBC 6, RX 1.5, TX 5 billed/4.25 dissipated, imager 5.5, cooler 15 on structure, AOCS 8.6, battery 0.7) | [ASSUMPTION: AOCS 8.6 W and battery 0.7 W chosen so the total matches the simulator's measured 41.6 W] |
| Nominal (cooler off) dissipation | 22.6 W + thermostat heaters (AOCS 12, OBC 6, RX 1.5, imager idle 2.4, battery 0.7) | [Cfg] eps.yaml, simulation.yaml; battery heat [ASSUMPTION] |
| Shroud | black, 100 K | [ASSUMPTION] typical LN2 shroud |
| Shroud emission 100 K / black 290 K | 5.67 / 401.05 W/m² (ratio 0.0141) | [Calc] ch13_chamber.json |

## WE13.1 / Section 13.3 — equivalent sinks (`ch13_chamber.py`)

| Number | Value | Check |
|---|---|---|
| Hot op. body total Q̄ | 67.15 W | vs H3 62.65 W nominal env, same β: higher S, albedo, OLR, consistent |
| ±X Q̄ / T_sink (hot) | 19.80 W / −9.1 °C | T_sink⁴ = Q/(εAσ), dimensional check |
| +Y Q̄ / T_sink (hot, cold, survival) | 3.20 W −67.6 °C; 2.56 W −78.6 °C; 7.60 W −17.9 °C | +Y never sunlit in nadir: only albedo/IR, consistent |
| −Y Q̄ / T_sink (hot, cold, survival) | 13.61 W +22.1 °C; 9.09 W −6.2 °C; 7.60 W −17.9 °C | −Y direct-sun share ∝ |sin β|: hot β 31.2 > cold 20.8 |
| +Z (hot, cold, survival) | 5.15 W −12.0; 5.26 W −10.6; 4.64 W −18.7 °C | |
| −Z (hot, cold, survival) | 5.60 W −10.2; 4.60 W −22.8; 2.91 W −49.9 °C | |
| Cold op. / survival body totals | 58.19 / 55.25 W | cold op. vs H4 cold 58.3 W (same env, β): agrees |
| −Y hot Q range | 2.18 … 21.49 W | min = albedo/IR only (eclipse) |
| 2 % heater error on −Y hot | 0.27 W | 0.02 × 13.61 |

## Table 13.4 — flight vs chamber, hot case (`ch13_chamber.py`)

Flight: transient, 16 orbits, last orbit. Chamber: steady, stowed wings, 100 K shroud, orbit-average heaters.

| Node | Flight mean, min, max (°C) | Steady avg-input (°C) | Chamber (°C) | T⁴ effect / configuration (K) |
|---|---|---|---|---|
| structure | 27.73, 19.83, 33.93 | 28.47 | 29.25 | 0.73 / 0.78 |
| panel_my | 26.58, 9.83, 36.26 | 27.48 | 28.33 | 0.90 / 0.85 |
| panel_mz | 34.50, 33.07, 36.45 | 34.76 | 35.58 | 0.26 / 0.82 |
| obc | 32.26, 26.05, 37.73 | 32.99 | 33.76 | 0.73 / 0.78 |
| battery | 23.19, 20.23, 25.93 | 24.01 | 24.64 | 0.82 / 0.62 |
| payload | 38.03, 37.08, 38.97 | 38.29 | 39.11 | 0.27 / 0.82 |
| Max chamber − flight mean (units / panels) | 1.53 / 1.75 K | | | Check: sign of T⁴ effect positive (Jensen: convex emission), as theory requires |

## WE13.1 stabilisation (`ch13_stabilisation.py`)

| Number | Value | Method / check |
|---|---|---|
| C all nodes (stowed wings) / body only | 10 939.2 / 9013.2 J/K | sum of tcs.yaml; body matches H4 9013 J/K |
| Body εA | 0.2470 m² | matches H4 |
| Chamber structure T | 302.4 K (29.25 °C) | steady solve |
| G_rad = 4σεAT³ | 1.549 W/K | |
| τ single node (all) / (body) | 7060 s (1.96 h) / 5817 s | |
| t* single node, 5 K → 0.1 °C/h | 6.35 h | closed form τ ln(ΔT0/(τr)) |
| Eigen τ1…τ4 | 9014, 5477, 2660, 2036 s | linearised C⁻¹J at chamber steady state |
| t* from τ1 | 7.50 h (+4 h = 11.50 h) | closed form |
| t* numerical, full nonlinear network | 7.95 h (+4 h = 11.95 h) | second method; within 6 % of τ1 estimate |
| Local τ: structure, OBC, imager, battery, +X panel, −Z panel | 311, 473, 651, 1800, 180, 80 s | C_i/(−J_ii) |
| Battery alone t* | 2.30 h | 1800 ln(100) s, closed form exact |

## WE13.2 campaign duration (`ch13_stabilisation.py`)

Inputs [ASSUMPTION]: plate G 1.0 W/K, overdrive 10 K, 1 °C/min cap, tolerance 2 °C, functional test 2 h, pump-down 8 h,
bakeout 24 h, return 6 h, 3 TB cases × 11.95 h.

| Number | Value | Check |
|---|---|---|
| Plateaus (structure) | +45.41 / −12.78 °C | from ch13_test_levels |
| τ at hot / cold plateau | 1.08 / 1.53 h | C/(G_plate + 4σεAT³) |
| Transition up / down | 1.95 / 2.56 h | 58.2 K at 1 °C/min alone = 58 min (lower bound) |
| First ramp (ambient → hot) / last (cold → ambient) | 1.18 / 1.62 h | |
| Dwell hot / cold (tailored) | 5.15 / 5.93 h | t*(τ, 2 K) + 2 h |
| 4 cyc tailored: TVAC / total | 63.2 / 137.0 h (5.7 d); hot dwell 20.6 h, cold 23.7 h | |
| 12 cyc tailored | 187.9 / 261.7 h (10.9 d); hot dwell 61.8 h | |
| 4 cyc, 24 h dwells | 210.9 / 284.7 h (11.9 d) | |
| 12 cyc, 24 h dwells | 630.9 / 704.7 h (29.4 d) | |
| Figure 13.1 timeline total | 143.0 h | 137.0 h + 3 × 2 h transitions into TB cases |

## WE13.3 test levels (`ch13_test_levels.py`)

Predictions [Sim] from network_summary.json (operating = heater lines on; imager: powered cases only).

| Unit | Prediction (°C) | (a) AFT±10 | (b) ECSS qual from prediction; margin to datasheet | (c) GEVS PF from prediction; margin |
|---|---|---|---|---|
| Battery (charge 0/45; cold end thermostat 5 − 0.5) | +4.99 / +26.93 | −10 / +55 | −5.5 / +46.9; −5.5 / −1.9 K | −0.5 / +41.9; −0.5 / +3.1 K |
| OBC (−25/65) | −9.15 / +38.00 | −35 / +75 | −29.2 / +58.0; −4.2 / +7.0 K | −24.2 / +53.0; +0.9 / +12.0 K |
| Imager op (−10/50) | +10.13 / +38.86 | −20 / +60 | −9.9 / +58.9; +0.1 / −8.9 K | −4.9 / +53.9; +5.1 / −3.9 K |
| Imager non-op min | −30.77 (cold) | | margin to −25: −5.8 K | |

Check: OBC (a) equals Chapter 1 protoflight band (ch01_aft_bands.json, −35/+75).

System plateau limits: hot offsets battery −7.34, OBC +3.73, imager +4.59 K → structure max 52.3, 61.3, **45.4** °C;
cold offsets +3.57, +5.94, −12.22 K → structure min −23.6, −30.9, **−12.8** °C. Structure predictions +34.27 (hot max),
−18.54 (cold min). Hot plateau 11.14 K above prediction; ECSS wants +54.27. Cold plateau 5.77 K warmer than prediction.

## Problems (`ch13_problems.py`)

P13.1 −15/+55; −30/+70; −35/+75; −35/+75; −20/+60. P13.2 1.96 h, 6.35 h, 10.35 h. P13.3 −0.5 °C (hot 41.9). P13.4 see
above. P13.5 137.0, 261.7, 284.7, 704.7 h. P13.6 28. P13.7 0.16 g, 0.01 g. P13.8 +22.1, −6.2, −17.9 °C. P13.9 2.30 h.
