# NUMBERS — Chapter 6 (design for disposal)

Script: `analysis/ch06_disposal_trade.py` (output `ch06_disposal_trade.out.json` / `.out.txt`). Run 2026-12-03; about 25 s.
Integrator and density: `00_baseline_check.py` (CIRA-72 table, mean and ×0.35).

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| r₁, r_p | R_E + 513 km, R_E + 390 km; R_E = 6 378.137 km | [C] | orbit.yaml, prop.yaml, NUMBERS.md inputs |
| μ | 398 600.4418 km³/s² | [C] | prop.yaml |
| Masses | 12.0 kg dry, 0.378 kg iodine, 24.64 m/s active phase (12.351 kg at disposal); former 0.400 kg, 0.145 kg | [C] | prop.yaml; S5 Ch 10 |
| Isp | 220 / 196 s; 205 s bracket | [C] | prop.yaml |
| Thrust | 0.80 mN (N1), 20-min arcs of 0.0776 m/s; former 0.33 N at 22 bar to 0.14 N at 9.33 bar | [C] | prop.yaml; NOM-014 |
| Drag make-up | 7.56 m/s/yr design case | [D] | NUMBERS.md H5 |
| Sail classes | 1.0 m² / 0.25 kg; 2.2 m² / 0.285 kg | [E] | SSTSOA2026 (classes; datasheets not checked) |
| Sail effective-area factor f | 1.0 face-on; 0.5 tumbling plate; 0.38 calibration | [D]/[E] | Cauchy plate average; SpaceCDF disposal.py `SAIL_EFFECTIVE_FRACTION` (primary source not re-checked) |
| Unit reliabilities at 2 yr | 0.960, 0.980, 0.990, 0.995, 0.995, 0.998 | [A] | `[ASSUMPTION: placeholders pending D4, reproducing X-6]` |
| Decision-matrix weights and scores | see script | [A] | engineering judgement, documented |

## Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| 6-1 | Disposal Δv 513 → 390 km | 34.32 | m/s | `WE6_1.dv_m_s` | linearised 33.94 (1.1 % low); = NUMBERS.md H2 |
| 6-2 | Circular speed at 513 km | 7 605.4 | m/s | `v_circ_513_m_s` | √(μ/r) by hand |
| 6-3 | Sensitivity (average / local at 513 km) | 3.58 / 3.62 | km per m/s | `sensitivity_*` | 4r/v by hand = 3.62 |
| 6-4 | Perigee after each burn | 513.0, 492.3, 471.7, 451.2, 430.7, 410.3, 390.0 | km | `burns.perigee_after_each_km` | single-impulse 390.0; NOM-014 list agrees to rounding |
| 6-5 | Burn time per 5.72 m/s burn at 0.22 / 0.15 / 0.14 N | 319 / 467 / 501 | s | `burns.burn_time_*` | NOM-014 quotes 320–480 s |
| 6-6 | Arc and loss, 319 s / 480 s burns | 20.2° / 0.52 %; 30.4° / 1.17 % | — | `burns.arc_*`, `cosine_loss_*` | NOM-014 "about 1 %" |
| 6-7 | Single 34.32 m/s burn at 0.14 N: duration, arc, efficiency (P9) | 3 005 s, 190°, 0.601 | — | `burns.P9_*` | sin x/x by hand |
| 6-8 | Residual lifetime 513 × 390 km | 1.46 / 4.17 | yr | `WE6_2.residual_*` | = H3; bracket 0.54–1.71 |
| 6-9 | Perigee and Δv for 5.0 yr at solar minimum | 405.8 km; 29.87 m/s | — | `perigee_for_5yr_solmin_km`, `dv_for_5yr_solmin_m_s` | prop.yaml 405 km / 30.1 m/s (formula at 405 km gives 30.1) |
| 6-10 | Margin at 390 km, solar minimum | 16.6 | % | `margin_solmin_pct_at_390` | = H3b note |
| 6-11 | Perigee 200 km: Δv, lifetime mean / solmin (P1) | 88.89 m/s; 0.067 / 0.191 yr | — | `perigee_200_*` | 1/k: 0.191/0.067 = 2.85 |
| 6-12 | Δv for 50 km perigee (direct re-entry) | 133.4 | m/s | `direct_reentry_perigee_50km_dv_m_s` | linearised ≈ 7605×463/(4×6891) = 128 |
| 6-13 | Capability | 354.3 | m/s | `WE6_3.capability_m_s` | = H4a |
| 6-14 | Disposal share of capability / of required | 10.0 / 54.1 | % | `share_*` | = H4b2 |
| 6-15 | Disposal iodine | 38.4 / 97.8 | g | `disposal_iodine_g_*` | = H4c |
| 6-16 | Reserve 1.1 × Δv as arcs | 39.16 | m/s | `reserve_1p1_m_s` | = H4d |
| 6-17 | Drag make-up 2 yr; 20 % overrun; margin left | 15.1; 3.02; −0.22 | m/s | `dragmakeup_2yr_design_m_s`, `overrun_20pct_2yr_m_s`, `overrun_20pct_left_mean_isp_m_s` | 0.2 × 15.12 by hand |
| 6-18 | One-year extension cost incl. 5 % + 10 % margins; arcs; starts after | 8.73 m/s; 112.6 arcs; 961 starts | — | `extension_*`, `mission_starts_3yr` | agrees with ch04_rules_matrix R5; former margin after −5.93 / −7.03 m/s |
| 6-19 | Sail lifetimes (Table 6.1) | see table | yr | `WE6_4.sails` | lifetime ∝ B: 14.15 × 9.77/77.9 = 1.77 |
| 6-20 | Sail area for 5 yr solmin (0.25 kg sail) f = 1.0 / 0.5 / 0.38 | 0.132 / 0.264 / 0.348 | m² | `sail_area_needed_for_5yr_solmin_m2` | closed form from B ∝ lifetime |
| 6-21 | Massless-sail sizing (P3): B, A_eff, added, deployed | 27.5 kg/m²; 0.198; 0.128; 0.26 / 0.34 m² | — | `P3_massless_sail` | hand |
| 6-22 | Post-mission area-time product, solar minimum: natural; sails; propulsive | 0.99; 1.011 / 1.014; 0.292 | m²·yr | `WE6_4.*area_time*` | invariance A·t = (m/C_D)·I(r₀): sail values equal natural × (12.25/12.0) |
| 6-23 | Decision-matrix weighted scores | 4.00 / 3.15 / 3.90 / 3.40 (gate fail) | — | `decision_matrix.weighted` | weights sum 1.00 |
| 6-24 | P_disposal at 2 yr | 0.920 | — | `WE6_5.P_disposal_2yr` | log-sum route 0.920 |
| 6-25 | P_disposal at 1 / 2.5 / 3 yr | 0.959 / 0.901 / 0.883 | — | `P_disposal_*` | 0.920^1.5 = 0.883 |
| 6-26 | Time at P = 0.90 | 2.54 | yr | `t_at_P0p90_yr` | 2 × ln 0.9/ln 0.92 |
| 6-27 | Propulsion reliability for P ≥ 0.90 at 3 yr (3-yr; 2-yr equivalent) | 0.9589; 0.9724 | — | `propulsion_needed_*`, `propulsion_R2_equiv_for_3yr` | hand |
| 6-28 | Parallel sail + propulsion, each 0.92 | 0.994 | — | text (1 − 0.08²) | hand, before common cause |

Quoted from Chapter 3's script: five-year solar-minimum altitude 452.8 km, 25-year 547.6 km (ch03_lifetime L3).
