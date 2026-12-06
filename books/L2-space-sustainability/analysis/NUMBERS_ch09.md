# Number log — Chapter 9 (collision avoidance)

Script: `analysis/ch09_collision.py` (output `ch09_collision.out.json`), run 2026-12-03, Python 3.13,
numpy/scipy, decay physics imported from `00_baseline_check.py`. Figures: `fig_l2_9_1_pc.py`,
`fig_l2_9_2_cam.py`, `fig_l2_9_3_swimlane.py` (diagram), `fig_l2_9_4_shells.py` (imports the script).
Labels: [C] configuration, [E] estimated (basis given), [A] assumption, [D] derived.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Altitude | 513 km | [C] | orbit.yaml |
| Wet / dry mass | 12.378 / 12.0 kg | [C] | prop.yaml |
| Thrust (N1); former BOL / EOL | 0.80 mN; 0.33 / 0.14 N | [C]/[D] | prop.yaml; former F0 × 9.33/22.0 |
| CAM allocation | 0.6 m/s for 6 events | [C] | prop.yaml Δv budget |
| Contact gaps, median / max | 33 / 79 min | [C] | orbit.yaml comment (pass_gap_analysis) |
| Reservoir warm-up (former catbed preheat) | 13 min (20 min) | [C] | design note §11.7 (former prop.yaml) |
| Hard-body radius | 0.5 m (1.0 m intact) | [EXTENSION X-2] | EOSAT1_EXTENSIONS.md |
| Tumbling area | 0.214 m² | [EXTENSION X-1] | NUMBERS S1a |
| Sample CDM | miss (40, 150) m; σ (50, 300) m | [A] | example values |
| Catalogued density 513 km | 5 × 10⁻⁸ km⁻³ | [E] | O3 Ch 5 (upper of 3–5 × 10⁻⁸, 500–900 km) |
| 450–475 / 475–500 km density | 4.2 / 2.7 × 10⁻⁷ km⁻³ | [E] | O3 Ch 5, snapshot 13 Nov 2026 |
| Density below 450 km | 5 × 10⁻⁸ km⁻³ | [A] | not given by O3 |
| Relative speed | 7.6 km/s | [E] | O3 Ch 5 (crossing orbits meet at about v) |
| Mean catalogued area / Starlink area | 1 m² / 30 m² | [A] / [E] | O3 Ch 5 bus table for Starlink |
| ESA 6U cumulative Pc at 513 km | 1.2 × 10⁻⁴ | [E] read from figure | ESACubeSatSDM2025 slide 16 |
| ESA 6U A/m; assumed mass | 0.0112 m²/kg; 10 kg (8, 12) | [C of source]; [A] | ESACubeSatSDM2025 |
| DISCOS counts | 47 450 catalogued; 68 450 > 10 cm; 1.5 M 1–10 cm | source | DISCOS2026 |
| Pc threshold | 10⁻⁴ | source | ESSBSTU007 5.3.3.3a; NASACAHB2026 |
| Unstaffed period; arming margin | 12 h; 30 min | [A] | text §9.6.3, WE 9.2 |
| Missed-event fraction | 0.10 | source example | ESACubeSatSDM2025 slide 37 |

## Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| C1a | Pc, WE 9.1, HBR 0.5 m | 5.34 × 10⁻⁶ | — | C1.Pc_HBR0p5_numeric | small-R closed form 5.34 × 10⁻⁶ |
| C1b | Pc, WE 9.1, HBR 1.0 m | 2.14 × 10⁻⁵ | — | C1.Pc_HBR1p0_numeric | ratio 4.0 = (1.0/0.5)² |
| C1c | Miss distance | 155.2 | m | C1.miss_distance_m | hand |
| C1d | Dilution peak k; Pc max | 0.667; 6.89 × 10⁻⁶ | —; — | C1.dilution_* | numerical scan 0.668 vs analytic √(q/2) |
| C1e | Zero-miss σ = 100 m check | 1.25 × 10⁻⁵ | — | C1.check_zero_miss_* | exact 1 − e^(−R²/2σ²) |
| C2a | Catalogued encounter flux | 11.99 | km⁻² yr⁻¹ | C2.flux_catalogued | S·v·yr by hand |
| C2b | Collision rate HBR 0.5 / 1.0 m | 9.42 × 10⁻⁶ / 3.77 × 10⁻⁵ | yr⁻¹ | C2.collision_rate_* | ×4 scaling |
| C2c | Max alert rate at 10⁻⁴, HBR 0.5 / 1.0 | 0.0346 / 0.139 | yr⁻¹ | C2.alert_rate_max_* | λ/(e·Pth) closed form |
| C2d | Alerts over 2 yr | 0.0693 / 0.277 | — | C2.alerts_2yr_* | ×2 |
| C2e | σ at max alert rate | 21.4 / 42.9 | m | C2.sigma_at_max_* | R/√(2e·Pth) |
| C2f | σ above which no alert (HBR 0.5) | 35.4 | m | C2.sigma_limit_no_alert | R/√(2·Pth) |
| C2g | Table 9.1 rows (σ 10, 20, 35, 50, 100 m) | see Table 9.1 | — | C2.examples_HBR0p5 | σ = 10 m: risk removed 0.92 closed form vs 0.92 Monte Carlo (2 × 10⁶ draws) |
| C2h | Effective cross-section (√0.214 + √1)² | 2.14 | m² | C2.sigma_eff | hand |
| C2i | Tracked collision rate, 2-yr total | 2.57 × 10⁻⁵ yr⁻¹; 5.13 × 10⁻⁵ | — | C2.tracked_* | hand |
| C3a | Period; mean motion | 5 693.1 s; 1.1037 × 10⁻³ rad/s | — | C3 | 2π/n |
| C3b | Δv for 500 m at 1, 2, 3 orbits | 29.3, 14.6, 9.8 | mm/s | C3.dv_for_500m_* | linear 3Δv·t identical at whole orbits; O1 §9.6.5 gives 29, 15, 10 |
| C3c | Along-track for 0.1 m/s at 24 h / 48 h | 25.6 / 51.55 | km | C3.alongtrack_* | linear 25.92 km at 24 h |
| C3d | Burn time 0.1 m/s (iodine); former BOL / EOL | 1547 s (25.8 min, 97.8°); 3.76 / 8.76 s | — | C3.burn_time_*, C3.former_* | m·Δv/F by hand |
| C3e | 12 h case: lead left; displacement; Δv for 1 km | 5.75 h; 6.49 km; 15.4 mm/s (former 5.85 h) | — | C3.timeline_* | 12 − 4 − 1.32 − 0.22 − 0.21 − 0.5 |
| C3f | Missed-CAM t_C; expected missed | 17.75 h; 0.0277 | — | C3.missed_* | 0.277 × 0.10 |
| C3g | Along-track zero crossing | 0.32 | h | CW root of 4 sin nt = 3nt: nt = 1.275 rad → 1 155 s | analytic root; Figure 9.2 |
| C4a | Effective >1 cm flux (6U 10 kg) | 4.15 × 10⁻⁴ | m⁻² yr⁻¹ | C4.flux_eff_nominal | DISCOS-ratio route 3.96 × 10⁻⁴ (5 % lower) |
| C4b | Flux for 6U 8 / 12 kg | 5.19 × 10⁻⁴ / 3.46 × 10⁻⁴ | m⁻² yr⁻¹ | C4.flux_eff_per_m2_yr_by_6U_mass | ∝ 1/m |
| C4c | Reference 6U B; lifetime | 40.6 kg/m²; 2.58 yr | — | C4 | 1/(2.2·0.0112); 4.95 × 40.6/77.9 = 2.58 (1/B scaling) |
| C4d | DISCOS ratio >1 cm / catalogued | 33.1 | — | C4.check_DISCOS_ratio | hand |
| C4e | Equivalent >1 cm density | 1.73 × 10⁻⁶ | km⁻³ | C4.S_1cm_equiv | F/v; vs ESSB threshold 10⁻⁷ |
| C4f | 1 cm impact rate on 0.214 m² | 8.89 × 10⁻⁵ | yr⁻¹ | C4.impact_rate | F·A |
| C4g | Pc 2-yr ops; post-EOL natural mean / solmin; disposal mean / solmin | 1.78 × 10⁻⁴; 4.40 × 10⁻⁴ / 1.26 × 10⁻³; 1.30 × 10⁻⁴ / 3.71 × 10⁻⁴ | — | C4.Pc_* | dimensionless check; 1 − e^(−λ) |
| C4h | Natural solmin Pc for 6U 8/10/12 kg | 1.57 / 1.26 / 1.05 × 10⁻³ | — | P.WE93_* | all > 10⁻³ |
| C4i | Untracked / tracked rate ratio | 3.5 | — | C4.ratio_untracked_to_tracked | ESSBHBU002 "about an order of magnitude" (typical spacecraft) |
| C5a | Years in 450–500 km: natural mean / solmin; disposal mean / solmin | 2.31 / 6.6; 0.25 / 0.73 | yr | C5.*.years_in_450_500km | lifetimes reproduce H1/H3 (4.95, 14.15, 1.46, 4.17) |
| C5b | Expected collisions without avoidance (descent) | 6.52 × 10⁻³ / 1.86 × 10⁻²; 8.0 × 10⁻⁴ / 2.29 × 10⁻³ | — | C5.*.expected_collisions_no_CA | dense-band share 0.99 |
| C5c | Upper bound of CAMs imposed on others | 23.7 / 67.8; 2.83 / 8.08 | — | C5.*.upper_bound_CAMs | λ/(e·Pth) |
| C5d | Burden reduction by disposal (mean) | 8.4 | — | 23.7/2.83 | text says "about eight" |
| P1 | 0.1 m/s 1 day ahead | 25.92 (linear) / 25.6 (CW) | km | P.P1_* | — |
| P4 | Along-track error, δv 0.05 m/s: 1 day / 1 rev | 13.0 / 0.85 | km | P.P4_* | 3δv·t |
| P6 | σ 30 m, HBR 1 m: Pc max; alerts; η | 5.56 × 10⁻⁴; 0.116 yr⁻¹; 0.82 | — | P.P6_* | closed forms |
| P9 | σ 15 m, HBR 0.5 m: Pc max; Pth; alerts | 5.56 × 10⁻⁴; 5.56 × 10⁻⁵; 0.039 yr⁻¹ | — | P.P9_* | closed forms |
| P10 | σ_eff with Starlink; rate ratio | 35.28 m²; 89.1 | — | P.P10_* | hand |
| Q1 | 1 cm Al sphere mass; KE at 10 km/s | 1.41 g; 70.7 kJ | — | P.al_sphere_* | hand |
