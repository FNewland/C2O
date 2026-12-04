# NUMBERS — Chapter 5 (SDMP and compliance verification)

Script: `analysis/ch05_lifetime_compliance.py` (output `ch05_lifetime_compliance.out.json` / `.out.txt`),
helper `ch05to08_common.py` (imports the integrator and CIRA-72 table of `00_baseline_check.py` and the
NRLMSIS 2.1 global-mean table of `design/packages/spacecdf-common/.../physics/disposal.py`). Run 2026-12-03,
Python 3.13, numpy 2.5, scipy 1.18; about 25 s. Extension values from `ch06_disposal_trade.py` are logged in
NUMBERS_ch06.md and only quoted in Chapter 5.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Orbits | 513 km circular; 513 × 390 km | [C] | orbit.yaml; prop.yaml |
| B | 77.9 kg/m² (×0.8, ×1.0, ×1.2 in extended set) | [C]/[A] | prop.yaml; multipliers `[ASSUMPTION: ±20 % band to show sensitivity]` |
| Solar cycle | F10.7 = 135 − 65 cos(2π(t+φ)/11 yr), 70–200, φ = 0…10 yr | [A] | `[ASSUMPTION: sinusoidal fixed-amplitude cycle]`; D3 cases 70/140/200 |
| Model A scaling | k = 0.35 exp(s(F−70)), s = 0.01471 per sfu; k = 1 at F = 141.4 | [D] | log-linear through prop.yaml anchors ×0.35 (F=70) and ×1.136 (F≈150) `[ASSUMPTION: log-linear]` |
| Model B | NRLMSIS 2.1 global-mean table (SpaceCDF), CIRA shape joined below 150 km | [E] | SpaceCDF disposal.py (MIT) |
| Reference epoch | end of life (after passivation) | [C] | ESSB-ST-U-007 5.4.2.3 a.1, 3.2.16 |
| Stop altitude | perigee 120 km | [C] | prop.yaml |
| Percentile rule | p50 vs 5 yr when e < 0.3 | [C] | ESSB-ST-U-007 6.2 g |

## Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| Natural decay, p50 (22 core members) | 4.83 | yr | `summary.natural.core_p50_yr` | Hand interpolation of sorted members gives 4.83 (`core_p50_check_manual_yr`); Problem 8 by hand |
| Natural decay, p90 | 7.22 | yr | `core_p90_yr` | — |
| Natural decay, range | 2.26–8.01 | yr | `core_min_yr`, `core_max_yr` | Lies inside constant-activity brackets 2.09–14.15 (A) and 2.41–29.23 (B) (`checks.bracket_*`) |
| Natural decay, p50 model A / model B | 4.71 / 5.43 | yr | `modelA_p50_yr`, `modelB_p50_yr` | Problem 7 by hand |
| Natural decay, share > 5 yr | 0.45 | — | `frac_core_over_5yr` | count 10/22 |
| Natural decay, extended set (66) p50 / p90 | 4.82 / 7.67 | yr | `full_p50_yr`, `full_p90_yr` | — |
| Disposal orbit p50 / p90 | 1.63 / 3.49 | yr | `summary.disposal.core_*` | manual interpolation 1.63 |
| Disposal orbit range | 0.62–4.39 | yr | `core_min_yr`, `core_max_yr` | all < 5 yr |
| Disposal p50 model A / B | 1.54 / 1.73 | yr | | — |
| Disposal extended p50 / p90 | 1.70 / 3.75 | yr | `full_*` | — |
| Limiting case: model A at k = 1 | 4.95 / 1.46 | yr | `checks.natural_k1_yr`, `disposal_k1_yr` | equals NUMBERS.md H1a, H3a |
| Limiting case: model A at F = 70 | 14.15 / 4.17 | yr | `checks.*_F70_yr` | equals H1b, H3b |
| Model B constant F = 140 natural; F = 70 natural; F = 70 disposal | 5.45; 29.23; 6.58 | yr | `checks.modelB_*` | prop.yaml quotes 4.7, 33, 7.2 (pymsis): agreement 10–16 %; Chapter 3 script reproduces 5.45 and 29.23 independently (ch03_lifetime L5) |
| Constant-activity brackets, natural, F = 200 | 2.09 (A), 2.41 (B) | yr | `checks.bracket_*` | 4.95/k(200) = 4.95/2.37 = 2.09 (1/k scaling) |
| Disposal eccentricity | 0.009 | — | (513−390)/(2R_E+903 km) | hand: 123/13659 = 0.0090 |

Quoted from Chapter 3's script (not recomputed here): dated forecast p50 natural 8.26 yr, disposal 4.6 yr, disposal p90 5.41 yr (`ch03_lifetime.out.json` L7). Quoted from Chapter 6: extension margin −5.93 m/s, P_disposal 0.883, 2.54 yr.
