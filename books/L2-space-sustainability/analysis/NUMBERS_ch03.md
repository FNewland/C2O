# NUMBERS — Chapter 3 (Orbital lifetime and natural cleansing)

Scripts: `ch03_lifetime.py` (run 2026-12-01, ~5 min; output `ch03_lifetime.out.json/.txt`, series
`ch03_series.out.json`) and `ch03_text_values.py` (ratios from that output). Python 3.13, numpy 2.5, scipy 1.18,
pymsis 0.13 (NRLMSIS 2.1). SpaceCDF `physics/disposal.py` (MIT) supplies the NRLMSIS 2.1 global-mean table, the
NOAA F10.7 prediction and the cycle-26 scenarios. [A] = assumption.

| Value | Unit | Key | Inputs | Independent check |
|---|---|---|---|---|
| 4.95 / 14.15 | yr | L1.natural_* | as H1 | quadrature 4.95; ratio 2.857 = 1/0.35 |
| 5.28 (×1.066) | yr | L1.closed_form_H63.8_yr | H 63.822 km, ρ(513) 5.68 × 10⁻¹³ | sign of error explained (H shrinks lower down) |
| 12.1 km/yr; 33.0 m/day | — | L1.decay_rate_* | — | energy method 2.177 m/rev → 33.0 m/day (checks) |
| 1.45 / 4.14 yr; 223 km | — | L2.disposal_*_circularised_* | e < 0.001 | — |
| 513.6 / 452.8 / 613.4 / 547.6 | km | L3.alt_* | B 77.9; 5 and 25 yr; mean, ×0.35 | bisection; consistent with Fig. 3.2 |
| 0.66 / 9.1 | yr | L3.L_400km / L_550km | B 77.9 mean | — |
| 60.6; 0.51/1.47; 7.08/20.23 | kg/m²; yr | L3.P3_3U_* | 4.0 kg, 0.03 m² [A] | ratio 2.86 = 1/0.35 |
| Table 3.1 | — | L4.* | areas 0.07, 0.0827, 0.214 [X-1], 0.369 | B scaling: 14.15 × 25.5/77.9 = 4.63 |
| 15.4 | % | ch03_text_values.ram_face_lifetime_reduction_pct | — | 1 − 66.0/77.9 = 15.3 % (B ratio) |
| 8.2 × 10⁻¹⁴ / 5.34 × 10⁻¹³ | kg/m³ | L5.rho_513_F70/F140 | NRLMSIS 2.1 global mean, Ap 12 | pymsis/SpaceCDF table ratio 1.000 at 400/513/600 km |
| 5.45 / 29.24 / 6.59 / 1.67 | yr | L5.* | constant F10.7 | vectorised integrator gives 5.45 and 1.67 at F 140 (checks) |
| +16.0 / −11.4 / −8.5 | % | ch03_text_values.msis_vs_config_pct | vs prop.yaml 4.7/33/7.2 | **not reproduced** (see CHANGES_ch03) |
| 146.1 / 94.7 | sfu | L6.F_equiv_* | lifetime match to CIRA mean / ×0.35 | bisection |
| 87.4 / 66.0 | sfu | L7.F107_at_eom2028 / min | NOAA prediction (SpaceCDF) | — |
| p10 6.14, p50 8.26, p90 16.6 (5.32–18.1) | yr | L7.natural | 195 members: 13 EOM dates × 3 cycle-26 × 5 B multipliers [A: ±30 %] | bounded by constant-F 140/70 lifetimes |
| p10 3.91, p50 4.60, p90 5.41 (3.50–5.95); 0.744 ≤ 5 yr | yr | L7.disposal | as above | as above |
| 5.19 / 4.93 / 4.71; 15.03 / 8.62 / 6.95 | yr | L7.eom2028_* | B 77.9, EOM 2028-08-20 | scenario ordering |
| 1.4 / 8.0 | % | ch03_text_values.margin_* | vs 5 yr | hand |
| 9.90 (×2.000) | yr | L8.B_double | — | exact B scaling |
| 5.50; 17.68; 4.63; 5.21 | yr | L8.density_minus* | density −10/−20 % [A, illustrative] | 1/k scaling: 4.95/0.9 = 5.50 |
| 0.513 | — | L8.P5_frac_meeting_5yr_mean_sigma30 | log-normal σ 0.30 [A] | Φ(ln(5/4.95)/0.3) by hand |
| 16.6 | % | ch03_text_values.density_drop_for_5yr_pct | 1 − 4.17/5 | hand |
