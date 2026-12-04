# D4 — Number log, Chapter 9 (EEE parts)

Script: `analysis/ch09_parts.py` (run 2026-12-01, Python 3, numpy, PyYAML). Rerun with `python3 analysis/ch09_parts.py [--json]`.
Labels: [C] calculated, [E] estimated, [A] assumed.

## Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Design life | 3.0 y | `eps.yaml: array_losses.design_life_years` | config |
| Level durations | L1 ≥ 5 y; L2 1–5 y; L3 < 1–2 y | EEE-INST-002 §6 | published |
| Risk classes | A > 5 y; B 2–5 y; C < 2 y; D < 1 y | DUGAN-NEPP slide 2 | published |
| PEM burn-in minimum hours (L2/L3) | 160 h @ 125 °C, 300 @ 105, 590 @ 85, 1040 @ 70 | EEE-INST-002 §M4 Table 2 step 7 | published |
| PEM burn-in minimum hours (L1) | 240, 445, 885, 1560 h | same | published |
| PDA limit | 10 % (L2, L3), 5 % (L1) | same, step 11 | published |
| PDM DCL | `analysis/data/ch09_pdm_dcl.yaml` (ratings from TI product pages read 2026-12-01) | SOURCES_ch09.md | published / design |
| PDM unit band | −20 to +60 °C | `tcs.yaml: event_thresholds.temperature_alarm.obc` | [A] A9-1: PDM shares the OBC band |
| PDM path rate | 750 FIT | EXTENSION X2 | [A] |
| Line powers | 6.0, 1.5, 11.0, 5.5, 15.0, 8.0, 4.0, 12.0, 14.0 W | `eps.yaml`; `simulation.yaml: eps.line_power_w` | config |

## Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Level / risk class for 3.0 y | Level 2 / class B | — | [C] | Read from Fig 9.1 bands |
| Level / class for 0.75 y (P9.1) | Level 3 / class C, D | — | [C] | as above |
| DCL lines / parts | 9 / 90 | — | [C] | Hand sum 1+1+7+9+20+40+9+2+1 = 90 |
| Lines compliant / below policy / open | 4 / 4 / 1 | — | [C] | Table 9.2 row by row |
| Parts below policy | 18 (fraction 0.2) | — | [C] | 1+1+7+9 = 18; 18/90 = 0.2 |
| Plastic Level 3 parts per board | 9 | — | [C] | U1 + Q1 + 7 × TPS2663 |
| Burn-in Ea, pairs | 0.395–0.408 | eV | [C] | Second method: least-squares fit 0.40 eV |
| Burn-in Ea, fit L2/L3 and L1 | 0.40 / 0.401 | eV | [C] | Fit reproduces the table ratio 6.5 (125/70 °C) as 6.479 |
| L1/L2 hours ratio | 1.483–1.5 | — | [C] | Table direct |
| Ea, 105–70 °C pair (P9.6) | 0.397 | eV | [C] | Within the pair range |
| AF 125 °C vs 60 °C (Ea 0.40) | 9.72 | — | [C] | Dimensionless; exp(0.40/kB (1/333.15 − 1/398.15)) |
| 160 h @ 125 °C equivalent at 60 °C | 1556 | h | [C] | 160 × 9.72 |
| Static + dynamic burn-in @ 125 °C | 320 h = 13.3 d | h, d | [C] | 2 × 160 h |
| Static + dynamic @ 85 °C (P9.2) | 1180 h = 49.2 d | h, d | [C] | 2 × 590 h |
| Max rejects, L2 lots of 20 / 30 / 45 | 2 / 3 / 4 | parts | [C] | floor(0.10 N) |
| PDM path R(3 y) | 0.98047 | — | [C] | exp(−750e-9 × 26 298) |
| PDM pair R, independent (hot) | 0.999619 | — | [C] | 1 − (1 − 0.98047)² |
| PDM pair R, β = 0.05 / 0.10 | 0.99867 / 0.997721 | — | [C] | Limit β → 0 returns the independent value |
| Unreliability ratio, β = 0.05 / 0.10 | 3.49 / 5.98 | — | [C] | (1 − R_β)/(1 − R_ind) |
| PDM total line power | 77.0 | W | [C] | Sum of the nine configured powers |
| PDM input current all lines on | 2.67 @ 28.8 V; 3.21 @ 24.0 V | A | [C] | 77.0/28.8; 77.0/24.0 |
| Largest single line current | 0.625 | A | [C] | 15.0 W / 24.0 V |
| ECSS power function at PDM input | yes (> 15 V and > 2 A) | — | [C] | 28.8 V, 2.67 A |
