# NUMBERS — Chapter 14, Drag, orbital decay and lifetime

Run 2026-12-01: `python3 ch14_lifetime.py; python3 ch14_disposal.py; python3 ch14_storm_drag.py; python3 ch14_problems.py`
(pymsis 0.13, NRLMSIS 2.1 and NRLMSISE-00). Inputs: prop.yaml (B 77.9 kg/m², design ρ, disposal plan, budget);
TLE a = 6871.9 km; mean WGS-84 altitude 505.8 km (H1); SWPC predicted_solar_cycle.json and GFZ Kp/ap/F10.7 file
(cached in analysis/data/ by the Chapter 1 scripts); S5 B = 21 kg/m² (S5 NUMBERS.md finding 1).
`[ASSUMPTION: Ap = 15 except in the storm run]`, `[ASSUMPTION: Cycle 26 = Cycle 24 observed shifted +22.0 yr]`,
`[ASSUMPTION: non-rotating atmosphere in the decay integrals; C_D within B]`. Labels: C unless marked.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R14.1 | Global-mean ρ at 513 km, F70/F140/F200 | 8.69e-14 / 5.54e-13 / 1.39e-12 | kg/m³ | ch14_lifetime.py | NRLMSIS 2.1, 4 dates, 15°×5°, Ap 15 | H3 F200 1.4e-12 ✓ |
| R14.2 | Global-mean ρ at 505.8 km, F70/F140/F200 | 9.9e-14 / 6.17e-13 / 1.53e-12 | kg/m³ | ch14_lifetime.py | same | ratio 505.8/513 F140 = 1.115 |
| R14.3 | F200/F70 density ratio at 505.8 km | 15.5 | — | ch14_problems.py |  | H3 "16×" at 513 ✓ order |
| R14.4 | NRLMSIS 2.1 / NRLMSISE-00 at 505.8 km, F140 / F70 | 0.894 / 0.893 | — | ch14_lifetime.py | pymsis version 0 vs 2.1 | Second model ✓ |
| R14.5 | LTAN-orbit average / global mean, F140 (Mar/Jun/Sep/Dec; mean) | 1.134 / 0.732 / 0.976 / 0.953; 0.949 | — | ch14_problems.py | track geometry with LST fixed | Epoch-day ratio 0.759 |
| R14.6 | Scale height at 505.8 km F140; closed-form τ; error vs integration | 65.7 km; 5.02 yr; 6.7 % |  | ch14_lifetime.py | D1 §7.3.3 form | Closed form longer as expected ✓ |
| R14.7 | CIRA-72 method reproduction, natural decay 513 km | 4.955 | yr | ch14_lifetime.py | prop.yaml method | prop.yaml 5.0, H3 4.95 ✓ |
| R14.11 | Sustained F70: life from 513 / 505.8 (B 77.9); 505.8 (B 21) | 27.76 / 24.09; 6.50 | yr | ch14_lifetime.py | R_eff = a − 505.8 km | 513 column = H3 (27.7/5.28/2.35) ✓ |
| R14.12 | Sustained F140: life from 513 / 505.8 (B 77.9); 505.8 (B 21) | 5.28 / 4.70; 1.27 | yr | ch14_lifetime.py | R_eff = a − 505.8 km | 513 column = H3 (27.7/5.28/2.35) ✓ |
| R14.13 | Sustained F200: life from 513 / 505.8 (B 77.9); 505.8 (B 21) | 2.35 / 2.12; 0.57 | yr | ch14_lifetime.py | R_eff = a − 505.8 km | 513 column = H3 (27.7/5.28/2.35) ✓ |
| R14.F.pred | Forecast life: SWPC median + Cycle 24 analogue; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 10.52 / 9.91; 2.37 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.F.high75 | Forecast life: upper quartile + analogue; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 9.80 / 9.17; 1.51 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.F.low75 | Forecast life: lower quartile + analogue; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 11.15 / 10.38; 4.35 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.F.pred_weak26 | Forecast life: median, then F10.7 70; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 22.71 / 19.15; 2.37 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.17 | Forecast mean F10.7 over 2026-08..2028-08 | 109.0 | sfu | ch14_lifetime.py |  | Between 70 and 140 ✓ |
| R14.18 | Altitude for 5 yr F70 / 25 yr F70 / 5 yr F140 | 430.5 / 507.7 / 509.6 | km | ch14_lifetime.py | bisection | Consistent with Table 14.2 ✓ |
| R14.20 | F70: track ρ; decay rate; a_D; ΔV/yr B77.9; ΔV/yr B21 | 7.62e-14; 1.62 km/yr; 2.89e-08 m/s²; 0.91; 3.38 m/s |  | ch14_lifetime.py | v_rel 7685 m/s | Dimensional ✓ |
| R14.21 | F140: track ρ; decay rate; a_D; ΔV/yr B77.9; ΔV/yr B21 | 4.69e-13; 9.94 km/yr; 1.78e-07 m/s²; 5.61; 20.81 m/s |  | ch14_lifetime.py | v_rel 7685 m/s | Dimensional ✓ |
| R14.22 | F200: track ρ; decay rate; a_D; ΔV/yr B77.9; ΔV/yr B21 | 1.11e-12; 23.6 km/yr; 4.22e-07 m/s²; 13.33; 49.43 m/s |  | ch14_lifetime.py | v_rel 7685 m/s | Dimensional ✓ |
| R14.24 | prop.yaml design-case ΔV/yr recomputed | 7.56 | m/s | ch14_lifetime.py | ρ 6.45e-13, v 7605 | ×2 = 15.1 m/s budget ✓ |
| R14.25 | 2-yr ΔV: forecast median / upper quartile / B21 median (global mean 505.8) | 7.50 / 10.65 / 27.8 | m/s | ch14_problems.py | monthly forecast | B21 ×77.9/21 scaling ✓ |
| R14.30 | Perigee-lowering ΔV 513→390 / 405 / 360 | 34.32 / 30.09 / 42.81 | m/s | ch14_disposal.py | R 6378.137 spherical | prop.yaml 34.3/30.1/42.8 ✓ |
| R14.31 | CIRA disposal residual life mean / min | 1.46 / 4.17 | yr | ch14_disposal.py | prop.yaml method | prop.yaml 1.5 / 4.2 ✓ |
| R14.32 | Eccentric integrator at e=0 (CIRA, 513 km) | 4.951 | yr | ch14_disposal.py |  | Circular 4.955 ✓ |
| R14.33 | NRLMSIS disposal life sustained F70 / F140 | 6.30 / 1.63 | yr | ch14_disposal.py |  | prop.yaml quotes 7.2 (F70), averaging unrecorded |
| R14.D.2028-08.pred | Disposal from 2028-08, pred: with burn / no burn | 5.00 / 10.44 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2028-08.low75 | Disposal from 2028-08, low75: with burn / no burn | 5.19 / 10.79 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2028-08.weak26 | Disposal from 2028-08, weak26: with burn / no burn | 5.81 / 27.13 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2029-08.pred | Disposal from 2029-08, pred: with burn / no burn | 4.42 / 10.21 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2029-08.low75 | Disposal from 2029-08, low75: with burn / no burn | 4.47 / 10.37 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2029-08.weak26 | Disposal from 2029-08, weak26: with burn / no burn | 6.19 / 27.60 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.40 | Disposal 2028-08 median with apogee 505.8 km | 4.82 | yr | ch14_disposal.py |  | Lower apogee ⇒ shorter ✓ |
| R14.41 | Perigee and ΔV for 5 yr at sustained F70 | 374.5 km; 38.71 m/s |  | ch14_disposal.py | bisection | — |
| R14.42 | Perigee and ΔV for 4 yr, weak Cycle 26, from 2028-08 | 366.9 km; 40.84 m/s |  | ch14_disposal.py | bisection | — |
| R14.50 | May 2024: quiet ρ; peak ρ; ratio; peak time | 1.08e-12; 3.06e-12; 2.83; 2024-05-11T03:00:00+00:00 | kg/m³ | ch14_storm_drag.py | GFZ ap/F10.7; 81-day F10.7 176.2 | Kp max 9, ap max 400 |
| R14.51 | 24-h mean excess from onset (10 May 15 UT) | 1.57e-12 | kg/m³ | ch14_storm_drag.py |  | — |
| R14.52 | Δa and along-track error after 24 h, B77.9 / B21 | 91 m, 6.55 km / 338 m, 24.3 km |  | ch14_storm_drag.py | ds = ¾ n δȧ t² | Numeric 6.55 / 24.29 km ✓ |
| P14.1 | P14_1_dadt_F140_km_yr | 9.941 |  | ch14_problems.py |  | see chapter |
| P14.2 | P14_2_life_B50_F140 | 3.019 |  | ch14_problems.py |  | see chapter |
| P14.2 | P14_2_life_B120_F140 | 7.245 |  | ch14_problems.py |  | see chapter |
| P14.3 | P14_3_dv_F200 | 13.33 |  | ch14_problems.py |  | see chapter |
| P14.4 | P14_4_hp_5yr_F70 | 374.5 |  | ch14_problems.py |  | see chapter |
| P14.4 | P14_4_dv | 38.71 |  | ch14_problems.py |  | see chapter |
| P14.5 | P14_5_ds_B77p9_km | 6.548 |  | ch14_problems.py |  | see chapter |
| P14.5 | P14_5_ds_B21_km | 24.29 |  | ch14_problems.py |  | see chapter |
| P14.6 | P14_6_ratio | 0.8945 |  | ch14_problems.py |  | see chapter |
| P14.7 | P14_7_weak26_yr | 5.813 |  | ch14_problems.py |  | see chapter |
| P14.8 | P14_8_B21_forecast_yr | 2.37 |  | ch14_problems.py |  | see chapter |
| R14.60 | Sustained F10.7 = 250 (ECSS high case, D3-DR-01 sensitivity): global-mean ρ at 505.8 km; lifetime; make-up ΔV/yr (global mean) | 2.53e-12 kg/m³; 1.36 yr; 30.3 m/s | — | ch14_problems.py | B 77.9 | F200 global-mean ΔV 18.3 m/s/yr; monotonic ✓ |
