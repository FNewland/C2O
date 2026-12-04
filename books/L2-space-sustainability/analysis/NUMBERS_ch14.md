# Numbers — Chapter 14 (Rating and reporting)

Script: `analysis/ch14_ssr_self_assessment.py` (output `ch14_ssr_self_assessment.json`), run 2026-12-03.
Framework constants from SSR2021 (weights 50/15/15/15/5; α = 10, β = 50, γ = 3; w_a = 4 w_r = 0.4; CA levels
2/3/4 cumulative; data-sharing points; verifiability factors 0.5/0.6/0.8/1.0). EOSAT-1 inputs: A = 0.07 m²,
2-yr active phase, H1/H3 lifetimes, P_d = 0.92 (X-6).

## Assumptions

- [A] Environmental index ∝ expected area-time product; reference scenario = natural decay (25-yr compliant).
- [A] Î = 10⁻⁴ (range 10⁻⁵–10⁻³).
- [A] DIT: D = 1, T = (0.5 + 0.5 + 1)/3, Q = 0.5; CA: Medium in all three elements (15/27 points).
- [A] Data-sharing points for several audiences add; the three autonomous-manoeuvre items are not applicable.
- [A] Standards: four applicable items equally weighted; two mandatory (score), two voluntary (bonus).
- The CA "Low" level is taken as 2 points (paper text; its table says 1).

## Results

| Quantity | Value | Key | Independent check |
|---|---|---|---|
| Expected ATP, P_d 0.92, mean / solar min | 0.262 / 0.488 m²·yr | atp_m2yr | 0.92 × 0.242 + 0.08 × 0.487 by hand |
| I_r mean / solar min | 0.538 / 0.432 | Ir | ratio of ATPs; Chapter 10 fragmentation-weighted index gives 0.551 (check_ch10_relative_index) |
| S_r mean / solar min | 0.844 / 0.920 | Sr | 1 − I_r³ |
| S_a at Î = 10⁻⁴; range | 0.920; 1.0 to 0.82 | Sa_* | 0.5 + 0.4 + 0.02 by hand |
| S_i mean / solar min; range (mean) | 0.452 / 0.460; 0.484 to 0.412 | MI_* | 0.4 × 0.920 + 0.1 × 0.844 |
| S_i no disposal | 0.368 | mission_index_options_solmin | I_r = 1 → S_r = 0 → 0.4 × 0.92 |
| S_i, P_d 0.99 at 390 km / P_d 0.92 at 300 km (solar min) | 0.462 / 0.466 | mission_index_options_solmin | residual 4.17 / 1.28 yr from the integrator |
| DIT score | 0.722 | DIT | (1 + 0.667 + 0.5)/3 |
| CA score | 0.556 | CA | 15/27 |
| Data sharing A / B | 82/222 = 0.369; 145/222 = 0.653 | DS | point sums |
| Standards | 0.5 (+2 bonus items) | STD | 2/4 |
| Total, factor 0.5 / 0.6 / 0.8 / 1.0 | 0.362 / 0.435 / 0.614 / 0.767 | totals | hand sum written out = 0.362 (check_hand_total_A_assertion); increments 0.073 + 0.179 + 0.153 = 0.405 |
| Raise from A (0.5) to B (0.8) | 0.252 | raise_A_to_B_public | difference of totals |
| Effect of disposal on total at factor 0.5 | 0.042 | (0.452 − 0.368) × 0.5 | ratio 0.252/0.042 = 6.0 |
| Second-route difference in S_r; total | 0.012; 0.0006 | check_ch10_relative_index | — |
| Problem 1 Δv to 300 km perigee | 59.93 m/s | problems | Chapter 10 gives 59.93 m/s |
| Problem 3 compliant-minimal total | 0.317 (DS 22/222, CA 0.222) | problems | hand sum |
| Problem 6 S_a at 10⁻³, 10⁻², 1, 10 | 0.82, 0.72, 0.50, 0.22 | problems | formula |
| Problem 7 I_r, S_r at P_d 0.90 | 0.548, 0.836 | problems | by hand |
| Problem 8 DIT with retroreflector; total B | 0.889; 0.634 | problems | 0.614 + 0.15 × 0.167 × 0.8 |
