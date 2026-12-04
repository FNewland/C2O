# NUMBERS — Chapter 2 (The debris environment and its growth)

Scripts: `ch02_gcat_extract.py` (extract of GCAT currentcat.tsv, header "Updated 2026 Dec 1 0052:48",
34 624 objects "In Earth orbit"; file `data/gcat_inorbit_20261201.csv`, CC BY 4.0) and `ch02_population.py`
(output `ch02_population.out.json/.txt`, profile `ch02_profile.out.json`). Run 2026-12-03, ~4 s.
DISCOS values are quoted (dated 17 Nov 2026), not computed. [A] = assumption.

| Value | Unit | Key | Inputs | Independent check |
|---|---|---|---|---|
| 34 505 | objects | inputs.n_in_orbit_all_regimes | GCAT, with orbital elements | 34 624 listed, 119 without elements |
| 20 248 / 10 681 / 2 122 / 1 454 | objects | population.by_type_all (P/D/R/C) | GCAT | sums to 34 505 |
| 29 028 | objects | inputs.n_leo_apogee_lt_2000 | apogee < 2 000 km, perigee ≥ 150 km | — |
| 72.7 | % | text.gcat_fraction_of_discos_catalogued | 34 505/47 450 | hand |
| 31.6; 4 847 | — | text.ratio_* | DISCOS 1.5 M and 230 M over 47 450 | hand |
| 713.5 (56.0 debris) | objects | P1.band_500_525 | residence-weighted | each object's fractions sum to 1.000000 (checks) |
| 1.4917 × 10¹⁰ | km³ | P1.band_500_525.volume_km3 | 500–525 km shell | exact and thin-shell formulas agree to 5 s.f. |
| 4.783 × 10⁻⁸; 3.754 × 10⁻⁹ | km⁻³ | P1.band_500_525.density_* | — | dimensional |
| 204.2; 1.420 × 10⁻⁸; 6.737 × 10⁻¹⁰ | —; km⁻³ | P1.band_375_400 | — | — |
| 5 707; 3.882 × 10⁻⁷ | objects; km⁻³ | P1.band_450_475 | — | **external benchmark**: O3 Ch. 5 gives 6 226 and 4.2 × 10⁻⁷ km⁻³ on 13 Nov 2026 (−8 %); registration-orbit file gave 609 (rejected) |
| 8.1 | — | P1.ratio_peak_to_513 | peak band 450–475 | hand |
| 775–800 km; 4.018 × 10⁻⁸ | km⁻³ | P1.peak_*_debris | — | — |
| 9 923; 10 439; 10 465 | m/s | P2.vrel_* | i = 97.39°, uniform ΔΩ, band inclinations | closed form 4v/π for polar–polar: MC 9 663 vs 9 677 m/s |
| 11.74; 167.8 | m²; — | text.sigma_eff_0.07_vs_10_m2; P3_size_factor | (√0.07 + √10)² | hand |
| 1.562 × 10⁻⁷ | per yr | checks.hand_debris_rate_513 | n_D, σ = (√0.07+√0.01)², v_rel | hand computation in text gives 1.56 × 10⁻⁷ |
| 1.622 × 10⁻⁴ | per yr | P3.A0.07_Aint10.rate_513_per_yr | A 0.07 m²; A_D 0.01 m² [A]; A_I 10 m² [A] | — |
| Table 2.1 values | — | P3.A0.07_Aint10.* | decay histories from 00_baseline integrator | history lifetimes reproduce H1/H3 exactly (4.95, 14.15, 1.46, 4.17) |
| 4.5 / 5.8 | — | text.reduction_disposal_* | Table 2.1 totals | hand ratio |
| 1.048 × 10⁻⁶; 1.693 × 10⁻⁵ | per yr; — | P3_point_target_* | σ = 0.07 m² | hand |
| 1.498 × 10⁻⁵; 4.678 × 10⁻⁶ | m⁻² yr⁻¹ | text.flux_* | — | hand |
| 140.4 | — | P4_scale_1to10cm_per_catalogued_fragment | 1.5 M / 10 681 [A: same altitude distribution] | — |
| Table 2.2 values | — | P4, P4_sensitivity_intact_area | A 0.214 m² [X-1]; small debris scaled | 1–10 cm part separated (e.g. 3.98 × 10⁻⁵ of 1.51 × 10⁻³) |
| 2.056 / 5.874 / 0.528 | yr | P5.tau_* | 25 km band, B 77.9 (mean/×0.35), B 20 [A] | dh/dt 12.16 km/yr matches ch03 decay rate 12.1 km/yr |
| 347; 4.198 × 10⁻⁶; 1.409 × 10⁴; 5.793 × 10⁴; 40.6 | /yr; /obj/yr; /yr; objects; — | P5.*, text.S_crit_over_S_eq_unrounded | σ 4 m² [A]; F 100 [A] | k = 0 limit: N = Sτ = 713 (checks) |
| 0.0214 | per yr | P5.collisions_per_yr_now | ½N²σv/V | — |
| 4 060 | fragments | text.F_for_critical_now | — | S_c ∝ 1/F |
| 0.746 / 5.289 / 491.6 | yr | P6.*.t_H_yr_B77.9 | CIRA-72 layer H and ρ | — |
| 4.29 × 10⁻⁶ | — | text.P5_wing_hits_2yr | flux 1.5 × 10⁻⁵ [A, problem] | hand |
