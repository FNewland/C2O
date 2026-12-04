# S2 number log — Chapter 11 (worst cases, uncertainty, margins)

Scripts: `analysis/ch11_cases.py` (→ `ch11_cases.json`), `analysis/ch11_margins.py` (→ `ch11_margins.json`,
includes Monte Carlo text checks), `analysis/ch11_monte_carlo.py 2000` (→ `ch11_monte_carlo.json`, seed 20261201,
runtime 379 s). Network: `ch09_harness.py`. Run 2026-12-01. Order: cases → monte_carlo → margins.

## Case definitions (Fig 11.1)

HOT-OP: hot env 1414/0.35/261, β −31.2°, nadir, imaging + cooler + TX (41.2 W), EOL Δα +0.05 on Z-93 fractions
[ASSUMPTION: X3 provisional], physical array convention. HOT-OP-B: same, BOL. COLD-OP: cold env, β −20.8°,
nadir, nominal cooler off, sim convention. SAFE-C: cold, β −20.8°, sun_x [ASSUMPTION roll], safe loads.
SURV-ON / SURV-OFF: cold, β −20.8°, tumble, OBC + RX, heater lines on / off. 18 orbits; duty last 3 orbits.

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Eclipse at β −20.8 / −31.2 (harness) | 34.9 / 33.3 | min | NUMBERS H1 34.7 / 33.4 (R_E 6371) |
| Body absorbed heat at β −31.2 / −20.8 | 62.65 / 61.94 | W | NUMBERS H3 |
| Table 11.1 (min/mean/max °C) | as in chapter, from `ch11_cases.json` | °C | SURV-OFF vs engine cold-season shed: structure −12.1 vs −11.4, OBC −7.4 vs −6.7, battery −12.6 vs −10.9 (≤ 1.7 K) |
| P_int per case | 41.2 / 24.5 / 17.9 / 12.0 / 7.7 | W | includes heater duty |
| Battery duty COLD-OP / SAFE-C / SURV-ON | 17 / 18 / 54 | % | — |
| EOL effect: imager / OBC max | +0.9 / +0.8 | K | HOT-OP − HOT-OP-B |
| −Z α BOL → EOL | 0.28 → 0.32 | — | 0.85×(0.17+0.05) + 0.15×0.90 |
| FPA floor HOT-OP / HOT-OP-B | +6.7 / +5.8 | °C | ch10 cooler model |
| Bus slope used in §11.1.3 | 0.86 | K/W | ch12_obc_modes |

## Margins (Table 11.4), U = 10 K

| Case / unit | Cold margin (K) | Hot margin (K) |
|---|---|---|
| HOT-OP battery / OBC / imager | +9.4 / +42.8 / +38.5 | +9.7 / +14.8 / −0.6 |
| HOT-OP-B imager | — | +0.4 |
| HOT-OP FPA vs −15 °C | — | −21.7 |
| COLD-OP battery (thermostat) / OBC / imager | +5.0 / +21.4 / +6.7 | +24.8 / +37.5 / +31.7 |
| SAFE-C battery / OBC / imager (non-op) | +5.0 / +19.7 / −15.7 | +24.9 / +38.3 / +83.8 |
| SURV-ON battery / OBC / imager (non-op) | +5.0 / +6.7 / −13.3 | +24.9 / +53.6 / +80.6 |
| SURV-OFF battery (non-op) / OBC / imager (non-op) | −5.4 / +2.6 / −15.5 | +59.5 / +57.7 / +82.8 |

Check: each margin recomputable from Table 11.1 by the two formulas (script performs only that arithmetic).
ECSS chain: OBC pred −12.4…+40.2, design −22.4…+50.2, acceptance −27.4…+55.2, qualification −32.4…+60.2 °C;
GEVS protoflight on AFT −35…+75 °C. Battery: design +5.0…+35.3, acceptance 0.0…+40.3, qualification −5.0…+45.3 °C.
Imager survival margin before uncertainty: −3.3 (SURV-ON) to −5.7 K (SAFE-C).

## Sensitivity and Monte Carlo (N = 2000 per case, 120 steps/orbit, 12 orbits)

| Output | Nominal | MC mean (σ) | Percentile [95 % CI] | Stack | Stack − pct | Pct − nominal | Stack − nominal |
|---|---|---|---|---|---|---|---|
| OBC max HOT-OP | 39.91 | 39.96 (1.79) | P95 42.84 [42.72, 42.98] | 48.66 | 5.82 | 2.93 | 8.75 |
| Imager max HOT-OP | 40.36 | 40.37 (2.35) | P95 44.09 [43.95, 44.22] | 49.49 | 5.40 | 3.74 | 9.13 |
| Imager min SURV-ON | −28.55 | −28.57 (1.08) | P5 −30.38 [−30.52, −30.31] | −34.48 | 4.10 | — | — |
| OBC min SURV-ON | −8.59 | −8.48 (1.09) | P5 −10.05 [−10.06, −10.03] | −10.04 | 0.01 | — | heater clamps |
| Battery duty SURV-ON | 52.2 % | 53.8 % (4.8) | P95 61.7 % [61.4, 62.2] | 77.5 % | 15.8 pp | — | — |

Resolution check (120 vs 360 steps at nominal inputs): −0.30 K (OBC max), −0.24 K (imager max), −0.33 (OBC min),
−0.22 (imager min). RSS-from-tornado σ: 2.08 / 2.47 / 1.30 / 1.34 K / 5.8 pp (vs MC 1.79 / 2.35 / 1.09 / 1.08 /
4.8): higher, as expected when group members move together. Stack lies beyond all 2000 samples for the hot outputs,
imager minimum and duty. Tornado values: `ch11_monte_carlo.json` key `tornado` (e.g. P_int ±10 %: OBC max
−2.75/+2.71 K, imager max −3.75/+3.66 K). Ranges [ASSUMPTION]: G ×0.8–1.2, α/ε ±0.02, albedo ±0.03,
OLR ±12 W/m², P_int ×0.9–1.1.
Problem 7: CI width 0.25 K at N 2000 → ~8000 runs to halve. Problem 3: Δα for zero imager margin ≈ 0.02.
