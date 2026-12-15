# NUMBERS — Chapter 4 (Mitigation guidelines, standards and national rules)

Script: `ch04_rules_matrix.py` (run 2026-12-03; output `ch04_rules_matrix.out.json/.txt`); reads
`ch02_population.out.json`, `ch03_lifetime.out.json` and the baseline. Rule values (5, 25 yr, 0.9, 10⁻⁴, 10⁻³,
235 km) are quoted from sources and not logged as computed. [A] = assumption.

| Value | Unit | Key | Inputs | Independent check |
|---|---|---|---|---|
| 0.01333 | m²/kg | R1.A_over_m_m2_kg | 40 m², 3 000 kg [A] | hand |
| 251.0 / 255.0 | km | R1.dH_CR1.2/1.5 | IADC 5.3.1.1 formula | A/m → 0 gives 235 km |
| 9.26 | m/s | R1.dv_hohmann_dH_CR1.5_m_s | GEO radius R_E + 35 786 km | linearised v Δr/(2r) = 9.30 m/s |
| 3.64 | m/s per 100 km | R1.dv_per_100km_m_s | — | — |
| 9.8 | kg | R1.prop_kg_Isp290 | Isp 290 s [A] | rocket equation |
| 261.0; 9.47 | km; m/s | R1.P2_* | A/m 0.02, C_R 1.3 | — |
| 3.71 | — | R1.eosat1_disposal_over_geo_reorbit | 34.32/9.26 | hand |
| 16.6 / 8.0 | % | R3.margin_* | 4.17 and 4.60 yr vs 5 | hand |
| 2.83; 43.4 % | —; % | R3.natural_solmin_* | 14.15 yr | hand |
| 1379; 275.5; 450 | — | R6.D6_* | ISED D6 limits 10⁻³ and 10⁻² over L1's screening 7.25 × 10⁻⁷, 3.63 × 10⁻⁵ and 2.22 × 10⁻⁶ (L1 §12.5.1) | hand: 10⁻² / 3.63 × 10⁻⁵ = 275.5 |
| 0.100; 0.0 | m; mm | R6.D9_* | smallest bus dimension (geometry.yaml) against D9's 10 cm | inspection |
| 70 | km | R6.D15_apogee_below_trigger_km | 600 − 530 (filed apogee, L1 Table 12.2) | hand |
| 6.92; 6.65; 7.26 | Vmag | R4.* | 7.0 + 2.5 log₁₀(h/550) at 513/400/700 km | 7.00 at 550 km |
| 65.75 / 288.5 | m/s | R5.total_2yr / margin_2yr | prop.yaml budget structure | reproduces prop.yaml 65.76 to rounding |
| 64.49 / 74.5 / 279.8 | m/s | R5.*_3yr | + 7.56 m/s (H5); 5 % then 10 % | hand: 64.49 × 1.05 × 1.10 = 74.5 (former 63.06 / 72.8 / −5.9) |
| 112.5 arcs; 37.5 h; 961 starts | — | R5.third_year_*, starts_3yr | (74.5 − 65.76)/0.0776 | against 109 qualified (S5-DR-16) |
| 57.9; 2.4 (former module only) | m/s | R5.former | 66.9/(1.05 × 1.10) | hand |
