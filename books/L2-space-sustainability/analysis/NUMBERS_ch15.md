# Numbers — Chapter 15 (the sustainability case) and the appendices written with it

Scripts: `analysis/ch15_extend_or_dispose.py` (≈2 min; output `ch15_extend_or_dispose.json`),
`analysis/ch15_successor.py` (`ch15_successor.json`), `analysis/appA_datasheet.py` (`appA_datasheet.out.md/.json`),
`analysis/appC_validation.py` (`appC_validation.json`); run 2026-12-03. All import `00_baseline_check.py`.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Δv remaining at end of year 2 | 41 m/s | [A] scenario | PLAN WE 15.2 |
| Reserve | 38 m/s (former module, WE 15.2); iodine policy 40 m/s, 170 h, 500 starts | [C] | prop.yaml, NOM-014 |
| Drag make-up, design / mean / ×0.35 | 7.56 / 6.66 / 2.33 m/s per yr | [D] | H5 and prop.yaml scalings |
| Unit reliabilities (constant failure rates, calibrated at 2 yr) | 0.960 0.980 0.990 0.995 0.995 0.998 | [A] X-6 | Chapter 6 |
| Budget structure | 15.1 m/s drag per 2 yr; 6.1 other; 34.3 disposal; ×1.05 ×1.10 | [C] | prop.yaml |
| Sail backup reliabilities | 0.80, 0.875, 0.90 | [A] | Chapter 15 |

## Results

| Quantity | Value | Key | Independent check |
|---|---|---|---|
| Option D: perigee if all 41 m/s used; residual (mean/×0.35) | 366.4 km; 1.10 / 3.13 yr | option_D | sensitivity 3.58 km per m/s: 513 − 3.6 × 41 ≈ 366 km |
| Option E1 (design): Δv left; perigee; residual ×0.35 | 33.44 m/s; 393.1 km; 4.33 yr | option_E1_makeup | 0.88 m/s short × 3.62 km per m/s ≈ 3.2 km above 390 km |
| Option E1 (mean drag): Δv left; perigee | 34.34 m/s; 389.9 km | option_E1_makeup | — |
| Option E2 (design): altitude after 1 yr; Δv to 390 km; residual ×0.35; Δv left | 497.6 km (−15.4 km); 30.08 m/s; 3.76 yr; 10.92 m/s | option_E2_no_makeup | 107.6 km / 3.58 km per m/s ≈ 30.1 m/s |
| Option E2 (mean / ×0.35): altitude after 1 yr | 499.6 / 508.6 km | option_E2_no_makeup | decay scales with density |
| Option E3: altitude after 0.5 yr; Δv to 390; residual ×0.35; Δv left | 505.8 km; 32.33 m/s; 3.97 yr; 8.67 m/s | option_E3_half_year | — |
| P(disposal) at 2 / 2.5 / 3 yr; time at 0.90 | 0.920 / 0.901 / 0.883; 2.54 yr | p_disposal | P(2)^(t/2): 0.920^1.25, 0.920^1.5; matches Chapter 6 |
| Expected ATP ×0.35: D / E1 / E2 | 0.488 / 0.594 / 0.532 m²·yr | expected_atp_m2yr | A(t_act + P·L_res + (1 − P)·L_nat) by hand |
| Three-year budget; margin; third-year arcs; starts | 74.5 m/s; 279.8 m/s; 112.5; 961 | design_life_check | 2-yr case reproduces prop.yaml's 65.76 m/s; former 72.8 m/s, −5.9 m/s, 2.32 yr |
| Sail backup: P(disposal) at p_s 0.80 / 0.875 / 0.90 | 0.984 / 0.990 / 0.992 | ch15_successor sail_backup | 1 − 0.0797(1 − p_s) |
| Depletion credited: perigee; residual; ATP (A 0.07) | 368 km; 1.12 / 3.19 yr; 0.218 / 0.363 m²·yr | depletion_credited | Chapter 7 (perigee check 367.7 km) |
| Expected ATP ×0.35, P 0.99 with depletion | 0.371 m²·yr (from 0.488) | expected_atp | by hand |
| Margin with depletion | 1.81 yr = 36.2 % | — | 5 − 3.19 |
| Problem 2 (36 m/s): over disposal Δv; under reserve; E1 left / perigee / residual; E2 left | 1.68; 2.0; 28.44 m/s / 410.9 km / 5.29 yr; 5.92 m/s | ch15_successor p2_36ms | sensitivity check: 513 − 3.6 × 28.44 ≈ 411 km |
| Appendix C V1 closed form vs numeric | −0.19 %, −0.41 %, −0.27 % | appC_validation V1 | tolerance 0.5 % |
| Appendix C V2 regression | 4.95 / 14.15 / 1.46 / 4.17 yr | appC_validation V2 | H1, H3 |
| Appendix A tables | configuration values as read | appA_datasheet | each row traceable by file and key |

Lifetimes in this chapter use the configuration's CIRA-72 cases (×1, ×0.35). Chapter 3's dated ensemble (finding
L2-DR-02) would lengthen the solar-minimum values; the text says so where the margin matters.
