# L2 *Space Sustainability* — number log

Every computed number in the volume is produced by a script in `analysis/`, run, and logged
here with its inputs and an independent check. Inputs are labelled **[C]** read from the
EOSAT-1 configuration, **[D]** derived, **[E]** estimated (basis given) or **[A]**
`[ASSUMPTION: …]`.

Baseline: `sim/configs/eosat1/` as on disk 2026-12-01 (orbit.yaml TLE epoch 2026-08-20,
prop.yaml re-derived 2026-10-30). Script: `analysis/00_baseline_check.py`
(output saved as `analysis/00_baseline_check.out.txt` and `.out.json`). Run 2026-12-01,
Python 3.13, numpy 2.5, scipy 1.18; runtime about 1.5 s.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Mean geodetic altitude | 513 km | [C] | orbit.yaml `altitude_km`; mission.yaml agrees (asserted) |
| Inclination | 97.39° | [C] | orbit.yaml `inclination_deg` |
| Dry mass | 12.0 kg | [C] | prop.yaml `sc_dry_mass_kg` |
| Propellant at BOL | 0.378 kg iodine (former module 0.400 kg LMP-103S) | [C] | prop.yaml `propellant_mass_kg` |
| Isp BOL / EOL | 220 / 196 s | [C] | prop.yaml `isp_bol_s`, `isp_eol_s` |
| Drag coefficient | 2.2 | [C] | aocs.yaml `disturbances.cd` |
| Ballistic coefficient B | 77.9 kg/m² | [C] | prop.yaml header comment; manual/07_orbit_ops.md |
| Drag area behind B | 0.07 m² | [C] | manual/07_orbit_ops.md (B = 12.0/(2.2 × 0.07) = 77.9) |
| Disposal perigee | 390 km | [C] | prop.yaml header comment; NOM-014 |
| Active phase | 2 years | [C] | prop.yaml Δv budget ("2-yr active phase") |
| Density model | CIRA-72 exponential (Vallado Table 8-4), mean; ×0.35 solar minimum; ×1.136 design case | [C] | prop.yaml header comment |
| Earth radius for altitude | 6 378.137 km | [A] | `[ASSUMPTION: altitudes above the WGS-84 equatorial radius, as prop.yaml's dV formula "R_E + 513 km"; orbit.yaml's 6 371 km is the simulator's spherical display radius]` |
| μ | 398 600.4418 km³/s² | [C] | prop.yaml |
| Re-entry altitude | 120 km | [C] | prop.yaml ("integrated down to 120 km") |
| Bus envelope | 0.100 × 0.226 × 0.366 m | [C] | geometry.yaml `bus.size_m` |
| Wing panels | 2 wings × 2 panels × 0.209 × 0.342 m | [C] | geometry.yaml `wings` |

## Headline numbers

| ID | Quantity | Value | Unit | Script output key | Independent check | Agrees with config? |
|---|---|---|---|---|---|---|
| H1a | Natural lifetime from 513 km, mean solar activity | **4.95** | yr | `H1.natural_lifetime_mean_yr` | Second method: trapezoid quadrature of t = ∫B/(ρ√(μa)) da gives 4.95 yr; the eccentric-orbit solver run with e = 0 also gives 4.95 yr | prop.yaml 5.0 yr; O1 §19.5.1 "4.95" reproduction |
| H1b | Natural lifetime from 513 km, solar minimum | **14.15** | yr | `H1.natural_lifetime_solmin_yr` | Quadrature 14.15 yr; limiting case: with density scaled by k the lifetime scales by exactly 1/k, and 14.15/4.95 = 2.857 = 1/0.35 | prop.yaml 14.2 yr |
| H2 | Disposal Δv, perigee 513 → 390 km | **34.32** | m/s | `H2.disposal_dv_m_s` | Linearised vis-viva Δv ≈ v·Δr_p/(4r) = 33.94 m/s (1.1 % low, as expected for a first-order expansion); six burns of 5.72 m/s match NOM-014 | prop.yaml 34.3 m/s |
| H2b | Perigee sensitivity | **3.58** | km per m/s | `H2.check_perigee_sensitivity_km_per_m_s` | Ratio of H2 inputs; O1 Table 19.3 gives 3.6 | yes |
| H3a | Residual lifetime of 513 × 390 km orbit, mean activity | **1.46** | yr | `H3.residual_lifetime_mean_yr` | Bracket: circular at 390 km gives 0.54 yr (lower bound), circular at the mean altitude 451.5 km gives 1.71 yr (upper bound); the eccentric result lies between, nearer the upper bound because drag at perigee first circularises the orbit | prop.yaml 1.5 yr |
| H3b | Residual lifetime, solar minimum | **4.17** | yr | `H3.residual_lifetime_solmin_yr` | 1/k scaling as H1b (4.17/1.46 = 2.86); margin to the 5-year rule 16.6 % | prop.yaml 4.2 yr; O1 "16 %" |
| H4a | Δv capability, Isp 1165 s, 12.378 / 12.0 kg | **354.3** | m/s | `H4.dv_capability_m_s` | 1165 × 9.80665 × ln(12.378/12.0) by hand | prop.yaml 354 (former 66.9 at 208 s) |
| H4b | Disposal as arcs: Δv; arcs; days; firing h | **35.60; 459.1; 30.1; 153** | m/s, —, d, h | `H4.disposal_as_arcs` | 34.32/0.964; 35.60/0.0776; /15.24 | prop.yaml 35.60, ~460 arcs, ~30 d |
| H4b2 | Disposal share of capability / of required budget | **10.0 / 54.1** | % | `H4.disposal_share_*` | 35.60/354.3 and 35.60/65.76 by hand | former 51.3 / 53.5 |
| H4c | Disposal iodine, rocket equation / simulator 213 mg per arc | **38.4 / 97.8** | g | `H4.disposal_as_arcs.iodine_g_*` | from 12.351 kg (after 24.64 m/s active phase) | S5 Ch 10; former 0.207–0.217 kg |
| H4c-former | Disposal propellant (former module) | 0.207–0.217 | kg | `H4.former.disposal_propellant_kg_isp205/196` | Rocket equation from 12.255 kg (after 0.145 kg active-phase use, prop.yaml) at Isp 205 and 196 s brackets prop.yaml's blowdown-integrated 0.211 kg | prop.yaml 0.211 kg |
| H4d | Reserve policy check | 1.1 × 35.60 = **39.16** | m/s | `H4.check_reserve_1p1_dv_arcs` | rounds up to the 40 m/s reserve | prop.yaml 40 m/s, 170 h, 500 starts (former 38 m/s) |
| H5 | Drag make-up at 513 km, design case (F10.7 ≈ 150) | **7.56** | m/s per yr | `H5.dragmakeup_m_s_per_yr` | Same physics written as dv/dt = (v/2a)·|da/dt| gives 7.56 (algebraic identity, so a consistency check only); the design density 6.456 × 10⁻¹³ kg/m³ matches prop.yaml's 6.45 × 10⁻¹³ | prop.yaml 7.6 m/s/yr |
| H6a | Area-time product, no disposal (2 yr + natural decay), A = 0.07 m² | **0.487** (mean) / **1.130** (sol. min.) | m²·yr | `H6.area_time_m2_yr` | Hand: 0.07 × (2 + 4.95) = 0.4865; 0.07 × 16.15 = 1.1305 | — (new) |
| H6b | Area-time product with disposal | **0.242** (mean) / **0.432** (sol. min.) | m²·yr | `H6.area_time_m2_yr` | Hand: 0.07 × 3.46 = 0.242; 0.07 × 6.17 = 0.432 | — (new) |
| H6c | Footprint reduction from disposal | **×2.0** (mean) / **×2.6** (sol. min.); post-mission phase alone ×3.4 | — | `H6.reduction_factor_*` | ratios of H6a/H6b and H1b/H3b | — (new) |

## Supplementary numbers (sensitivities)

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| S1a | Tumbling-average cross-section after passivation (bus S/4 + wings A/2) | **0.214** | m² | `S1.tumbling_mean_cross_section_m2` | Monte Carlo over 200 000 random orientations of the box and wing plates: 0.214 m² |
| S1b | Ballistic coefficient if tumbling (dry mass, C_D 2.2) | **25.5** | kg/m² | `S1.B_tumbling_kg_m2` | 12.0/(2.2 × 0.214) by hand |
| S1c | Natural lifetime from 513 km at solar minimum if tumbling | **4.63** | yr | `S1.natural_lifetime_tumbling_solmin_yr` | 1/B scaling: 14.15 × 25.5/77.9 = 4.63 |
| S1d | Residual lifetime of the disposal orbit at solar minimum if tumbling | **1.36** | yr | `S1.residual_lifetime_disposal_orbit_tumbling_solmin_yr` | 4.17 × 25.5/77.9 = 1.37 |
| S1e | Ram-facing projected area, bus only (+X face, Y × Z) | **0.0827** | m² | `S1.ram_area_bus_only_plusX_m2` | 0.226 × 0.366 by hand |
| S1f | Ram-facing area with wings at drive angle 0° (cell normal +X) | **0.369** | m² | `S1.ram_area_bus_plus_wings_drive0_m2` | 0.0827 + 0.2859 |

## Notes for the editor

**N-1 — the drag area behind B = 77.9 kg/m² is smaller than the spacecraft's own ram face.**
geometry.yaml puts +X along the velocity in NOMINAL, and the ±X faces are 0.366 × 0.226 m,
so the bus alone presents 0.0827 m² to the flow (S1e), more than the 0.07 m² that gives
B = 77.9 kg/m². The deployed wings, whose cell normal is +X at drive angle 0°
(geometry.yaml `array_drive`), add up to 0.286 m² depending on the drive angle (S1f).
aocs.yaml `disturbances.drag_area_m2` says 0.06 m², a third value. A smaller area means a
longer computed lifetime, so the current B is conservative for disposal compliance but
optimistic for drag make-up (H5) and the propellant budget. L2 keeps B = 77.9 kg/m² for every
compliance number, because it is the configuration value and O1 uses it, and raises the
point as open question 1 in PLAN.md. If the editor changes B, H1, H3, H5 and H6 all move;
the script recomputes them.

**N-2 — tumbling after passivation.** After EOL-001 the spacecraft is uncontrolled. If it
tumbles, its mean cross-section is about three times the 0.07 m² behind B, and natural decay
from 513 km at solar minimum drops to 4.6 years (S1c), inside the five-year rule. This cannot
be credited in a compliance case (the attitude after loss of control is not known, and ESA's
verification guideline asks for a probabilistic lifetime), but it is a good teaching
sensitivity for Chapters 3 and 6.

**N-3 — solar-activity model.** The ×0.35 solar-minimum and ×1.136 design scalings are
prop.yaml's calibration; they do not model the solar cycle. Chapter 3 adds the NRLMSIS route and a
dated probabilistic lifetime, Chapter 5 ESA's full-cycle percentile method (logged below under
Chapters 3 and 5). The NRLMSIS figures quoted in prop.yaml (4.7 yr at F10.7 = 140; 33 yr
sustained F10.7 = 70; 7.2 yr from 390 km) are **not reproduced**: NRLMSIS 2.1 global mean, Ap 12,
gives 5.45, 29.24 and 6.59 yr (`ch03_lifetime.py` L5; `ch05_lifetime_compliance.py` gets 5.45,
29.23, 6.58 with its own integrator), i.e. +16.0 %, −11.4 % and −8.5 %. The chapters quote L2's
values and flag the configuration's. **Open item for the author:** record how prop.yaml's figures
were made (averaging, Ap, stop altitude, area) or correct them.

**N-4 — protected-region and rule values** (5 years, 25 years, 0.9, 10⁻⁴, 7.0 Vmag + 2.5
log₁₀(h/550 km) with a floor of 7 Vmag) are quoted from sources and are therefore not logged as
computed numbers; they are listed in SOURCES.md. **Corrected 2026-12-03:** the brightness limit at
513 km is **7.0 Vmag**. The formula alone gives 7.0 + 2.5 log₁₀(513/550) = 6.92 Vmag, but DQSCRP17
and ESSB-ST-U-007 5.6 a (Note) set 7 Vmag as the minimum, so the governing value is
max(7.0, 6.92) = 7.0 (`ch11_brightness.py` B1a, B1b). Every chapter uses 7.0 as the target and
quotes 6.92 only as the bare formula value.

---

# Per-chapter number logs (merged 2026-12-03 by the reviewer; the files `analysis/NUMBERS_chNN.md` remain as the working copies)

## Chapter 1 — Space as a Shared Environment

Script: `analysis/ch01_datasheet.py` (run 2026-12-03; output `ch01_datasheet.out.json/.txt`). Lifetime and
disposal values are the baseline H1–H4 of NUMBERS.md (`00_baseline_check.py`), not recomputed here.
Labels: [C] configuration, [D] derived, [A] assumption.

| Value | Unit | Key | Inputs | Independent check |
|---|---|---|---|---|
| 94.88 | min | orbit.period_min_kepler | 513 km [C] above 6 378.137 km [A, as prop.yaml]; μ [C] | TLE mean motion 15.24 rev/day gives 94.49 min; 0.40 min difference explained (SGP4 mean element vs geodetic mean altitude; series baseline, D3) |
| 7 605 | m/s | orbit.v_circ_m_s | as above | matches H5 `v_m_s` = 7605 |
| 12.378 | kg | mass.wet_kg | 12.0 + 0.378 [C] | prop.yaml states 12.378 kg wet |
| 3.05 | % | mass.prop_fraction_pct | 0.378/12.378 | hand |
| 1.062 | m | geometry.deployed_span_m | 0.226 + 2 × 2 × 0.209 [C] | EOSAT1_EXTENSIONS X-2 quotes 1.06 m |
| 0.366 | m | geometry.largest_dimension_m | geometry.yaml [C] | inspection |
| 77.9 | kg/m² | drag.B_check | 12.0/(2.2 × 0.07) | H1 check_B_from_mass_area |
| 0.0827 | m² | drag.ram_face_bus_m2 | 0.226 × 0.366 | NUMBERS.md S1e |
| 5.98 × 10⁻⁵ | per yr | problem_1_2.lambda_one_obj_per_yr | N = 713.5, V = 1.4917 × 10¹⁰ km³, v_rel 9.923 km/s (ch02), σ 4 m² [A] | 5.99 × 10⁻⁵ for the added total rate N σ v/V: equal to within 1/N, as the commons argument predicts |
| ×2.0 / ×2.6 | — | NUMBERS.md H6c | (quoted) | H6 hand check |

## Chapter 2 — The Debris Environment and its Growth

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

## Chapter 3 — Orbital Lifetime and Natural Cleansing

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

## Chapter 4 — Mitigation Guidelines, Standards and National Rules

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

## Chapter 5 — The Debris Mitigation Plan and Compliance Verification

Script: `analysis/ch05_lifetime_compliance.py` (output `ch05_lifetime_compliance.out.json` / `.out.txt`),
helper `ch05to08_common.py` (imports the integrator and CIRA-72 table of `00_baseline_check.py` and the
NRLMSIS 2.1 global-mean table of `design/packages/spacecdf-common/.../physics/disposal.py`). Run 2026-12-03,
Python 3.13, numpy 2.5, scipy 1.18; about 25 s. Extension values from `ch06_disposal_trade.py` are logged in
NUMBERS_ch06.md and only quoted in Chapter 5.

### Inputs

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

### Results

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

Quoted from Chapter 3's script (not recomputed here): dated forecast p50 natural 8.26 yr, disposal 4.6 yr, disposal p90 5.41 yr (`ch03_lifetime.out.json` L7). Quoted from Chapter 6: extension cost 8.73 m/s and about 113 starts (former module: margin −5.93 m/s), P_disposal 0.883, 2.54 yr.

## Chapter 6 — Design for Disposal

Script: `analysis/ch06_disposal_trade.py` (output `ch06_disposal_trade.out.json` / `.out.txt`). Run 2026-12-03; about 25 s.
Integrator and density: `00_baseline_check.py` (CIRA-72 table, mean and ×0.35).

### Inputs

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

### Results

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

## Chapter 7 — Passivation and Break-up Prevention

Script: `analysis/ch07_passivation.py` (output `ch07_passivation.out.json` / `.out.txt`). Run 2026-12-03; < 2 s.

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Iodine vapour 25 °C / 50 °C / 110 °C / 113.7 °C | 0.041 / 0.28 / 10.0 / 12.1 kPa | [C] | prop.yaml fit; `iodine.*` |
| Iodine left after disposal (rocket / simulator basis); arcs to deplete | 296.8 / 178.4 g; 748 | [C] | `iodine.*`; S5 Ch 10 totals |
| Former module: tank volume; BOL pressure; EOL pressure | 560 cm³; 22.0 bar; 9.33 bar | [C] | held constants (former prop.yaml) |
| Former module: propellant load; density | 0.400 kg; 1 240 kg/m³ (ullage 237.4 cm³) | [C] | held constants |
| Residue limit | 5 g | [C] | prop.yaml `interlocks.prop_min_g` |
| Propellant after disposal | 0.044 kg | [C] | prop.yaml propellant check |
| Pressurant gas | N₂ (γ = 1.4); He (γ = 5/3) alternative | [A] | `[ASSUMPTION: gas not named in the configuration]` |
| Isp | 196 / 220 s | [C] | prop.yaml |
| Battery | 100 Wh; 8S-1P 18650 | [C] | eps.yaml |
| SoC at EOL-001 / EOL-002 | ≥ 70 % / > 40 % | [C] | cards EOL-001, EOL-002 |
| Loads | OBC line 6 W; RX 1.5 W; TX 5 W; heaters 8 W + 4 W | [C] | eps.yaml; tcs.yaml |
| Wheels | I = 5.2e-5 kg·m²; 1 200 / 5 500 rpm; c = 2.0e-6 N·m; b = 1.0e-8 N·m·s; 4 wheels | [C] | aocs.yaml |
| Beta range | 20.8–31.2° | [C] | tools/TOOL_MAP.md (sim/tools/power_budget.py) |
| Regulator-off behaviour | loads fed by arrays in sunlight; battery discharges in eclipse only | [C] | sim eps_basic.py, S2 gate on 0x010F |
| Passivation chain unit reliabilities | 0.995, 0.995, 0.990 at 2 yr | [A] | `[ASSUMPTION: as Chapter 6, pending D4]` |
| Self-discharge | 2 %/month | [A] | `[ASSUMPTION: Problem 5 only]` |
| TNT equivalent | 4.184 MJ/kg | [C] | convention |

### Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| pV at BOL / EOL | 522.3 / 522.5 | J | `pressurant.*.pV_J` | invariance of isothermal blowdown; dimensional: bar·cm³ = 0.1 J |
| Isothermal work to 1 bar, BOL / EOL | 1 615 / 1 167 | J | `E_isothermal_to_1bar_J` | pV ln(p/p₀) by hand |
| Isentropic vacuum bound N₂ / He | 1 306 / 784 (EOL); 1 306 / 783 (BOL) | J | `E_isentropic_vacuum_*` | pV/(γ−1) by hand |
| EOL pressure check (former module) | 9.33 | bar | `check_isothermal_blowdown_p_eol_bar` | = former prop.yaml |
| Pressurant TNT equivalent (N₂ bound) | 0.31 | g | `EOL_TNT_equiv_g_N2_bound` | 1306/4.184e6 |
| Jet energy per kg at 196 / 220 s | 1.847 / 2.327 | MJ/kg | `propellant.jet_energy_*` | ½(Isp g₀)² by hand |
| Propellant energy lower bounds: 5 g; 44 g; full load | 9.24 kJ; 81.3 kJ; 931 kJ | — | `propellant.*_lower_bound_kJ` | hand |
| Depletion burn Δv | 6.23 | m/s | `depletion_dv_m_s` | rocket equation by hand |
| Perigee after depletion | 368.0 | km | `perigee_after_depletion_km` | sensitivity route 367.7 km |
| Residual life after depletion mean / solmin | 1.12 / 3.19 | yr | `residual_life_after_depletion_*` | 1/k: 3.19/1.12 = 2.85 |
| Solar-minimum margin before / after depletion | 0.83 / 1.81 | yr | `text_checks.solmin_margin_*` | 5 − 4.17; 5 − 3.19 |
| Battery energy full / 70 % / 40 % | 360 / 252 / 144 | kJ | `battery.*` | hand |
| Battery TNT eq. (full); per cell | 86.0 g; 45.0 kJ | — | `TNT_equiv_full_g`, `energy_per_cell_full_kJ` | hand |
| Wheel energy per wheel / total at 1 200 rpm | 0.411 / 1.64 | J | `wheels.*` | ½Iω² by hand |
| Wheel energy per wheel / total at 5 500 rpm | 8.62 / 34.5 | J | `wheels.*` | hand |
| Coast-down from 1 200 rpm (Coulomb + viscous; Coulomb only) | 2 535; 3 267 | s | `coast_down_s_from_1200rpm`, `check_coulomb_only_s` | viscous term must shorten it |
| Coast-down from 5 500 rpm (P8) | 7 050 | s | `text_checks.P7_8_coast_from_5500rpm_s` | hand |
| Energy ratios: battery 70 % to former propellant 44 g / former pressurant / wheels 5 500 rpm | 3.1 / 193 / 7 304 | — | `text_checks.ratio_*` | hand |
| Eclipse fraction β = 0 / 20.8 / 31.2° | 0.376 / 0.367 / 0.354 (mid 0.361) | — | `eclipse.*` | sim power_budget 0.351–0.372 (conical) |
| Orbit period | 94.9 | min | `discharge.orbit_period_min` | 2π√(r³/μ) |
| Discharge from 70 %: 7.5 W continuous / eclipse-only | 9.3 / 25.9 h (stepped 25.5 h) | h | `discharge.loads`, `discharge_series` | hand vs time-stepped within 1.5 % |
| Discharge from 70 %: 19.5 W | 3.6 / 10.0 h (stepped 9.7 h) | h | as above | within 3 % |
| Discharge from 70 %: 12.5 W | 5.6 / 15.5 h | h | as above | hand |
| 70 % → 40 % at 12.5 W continuous / eclipse-only | 2.4 / 6.65 | h | `text_checks.hours_70_to_40pct_*` | hand |
| P_passivation at 2 / 3 yr | 0.980 / 0.970 | — | `P_passivation` | 0.98^1.5 = 0.970 |
| Self-discharge 20 % → 0 (P5) | 10 | months | `self_discharge` | hand |
| Problem 6: 0.21 kg propellant lower bound | 0.388 | MJ | `text_checks.P7_6_*` | hand |

## Chapter 8 — Re-entry, Demise and Casualty Risk

Script: `analysis/ch08_demise_screen.py` (output `ch08_demise_screen.out.json` / `.out.txt`). Run 2026-12-03; about 12 s.

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Atmosphere 0–120 km | CIRA-72 exponential table, mean | [C] | 00_baseline_check.py |
| Parent B for the final decay | 25.5 kg/m² (tumbling) | [D] | NUMBERS.md S1b |
| Start | 120 km, local circular speed, γ from circular decay rate | [D] | method |
| Break-up altitude | 78 km | [C] | ESSBHBU003 (Phase 0 assumption; observed 75–85 km) |
| Stagnation heating | q = k√(ρ/R_n) v³, k = 1.7415e-4 kg^0.5/m | [E] | form: SuttonGraves1971; constant: commonly used value for air `[ESTIMATE]` |
| Heat averaging | q_s × S/4 | [A] | `[ASSUMPTION: tested ×0.6 and ×1.4]` |
| Hot-wall factor | 1 − c_p,air T/h₀, h₀ = v²/2 + c_p,air × 250 K | [E] | method |
| Fragment C_D | 1.0 on S/4 | [A] | tumbling bluff body |
| Materials (ρ, c_p, T_m, h_f, ε) | Al 2700, 960, 855 K, 390 kJ/kg, 0.30; stainless 7900, 500, 1700 K, 270 kJ/kg, 0.35; Ti-6Al-4V 4430, 560, 1900 K, 390 kJ/kg, 0.30; glass 2500, 840, 1500 K, 0, 0.85; soft iron 7870, 450, 1810 K, 250 kJ/kg, 0.35 | [E] | rounded handbook values; glass treated with a single softening temperature |
| Former tank (WE 8.3 only; not in the baseline screen) | Al, 0.18 kg, 560 cm³ sphere | [A]/[C] | X-3; former prop.yaml |
| Flywheels | 4 × 0.10 kg steel discs; r from I = mr²/2 | [A]/[C] | X-5; aocs.yaml |
| Optics | 3 × 0.10 kg glass discs, 50 mm dia. | [A] | X-4 split `[ASSUMPTION]` |
| MTQ cores | 3 × 0.03 kg soft iron, 8 mm dia. | [A] | `[ASSUMPTION]` (EXTENSIONS_ch08 X-11) |
| Cells | 8 × 0.045 kg, steel can 0.008 kg, c_p 1000 | [A] | `[ASSUMPTION]` (X-12) |
| Ti tank variant | 1.0 mm (0.146 kg) and 2.0 mm (0.291 kg) walls | [A] | `[ASSUMPTION]` WE 8.3 |
| Population density | 8.2e9 / 5.10e8 km² = 16.08 /km² | [A] | `[ASSUMPTION: world mean; tools use gridded projections]` |
| Al mass for alumina bound | 4 kg | [A] | `[ASSUMPTION]` |

### Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| Speed at 120 km; γ₀; sink rate; ρ(120 km) | 7 832.0 m/s; −0.356°; 48.7 m/s; 2.44e-8 kg/m³ | — | `breakup_state`, `text_checks` | arcsin(48.7/7832) = −0.356° |
| State at 78 km; time 120 → 78 km | 6 725.8 m/s; −1.675°; 611.3 s | — | `breakup_state` | plausibility (shallow entry steepens) |
| Tank radius; Al wall | 51.1 mm; 2.03 mm | — | `geometry` | (3V/4π)^(1/3) by hand |
| Flywheel r; t; I check | 32.2 mm; 3.87 mm; 5.2e-5 kg·m² | — | `geometry` | reproduces aocs.yaml rotor inertia |
| Lens thickness; MTQ length | 20.4 mm; 75.8 mm | — | `geometry` | hand |
| Demise altitudes: tank, flywheel, glass, MTQ, cell, rail | 74.2, 68.7, 70.0, 75.0, 73.1, 75.0 | km | `screen` | — |
| β of parts (Table 8.1) | 21.9, 54.7, 56.1, 59.8, 42.0, 67.2 | kg/m² | `screen.*.beta_kg_m2` | m/(S/4) by hand |
| Heat to demise (Table 8.1) | 166.1, 97.0, 100.8, 27.9, 65.2, 184.6 | kJ | `screen.*.Q_demise_kJ` | m[c_p(T_m−300)+h_f] by hand (flywheel: 0.1 × (500 × 1400 + 270e3) = 97.0 kJ) |
| Nominal casualty area / E_c | 0 / 0 | — | `casualty` | — |
| Heating ×0.6: flywheel ratio; KE; A_c (4); E_c | 0.90; 43.7 J; 1.65 m²; 2.66e-5 | — | `heat_factor_sensitivity_*` | 26.6 % of limit |
| Heating ×1.4 | all demise | — | as above | monotonic |
| Benchmark steel flywheel threshold | demise ≤ 0.5 kg; survive ≥ 1.0 kg | — | `benchmark_steel_flywheel` | ESSBHBU003 "above 1 kg may survive" |
| Spheres Al: largest demising / smallest surviving | 15 cm, 4.77 kg (34.3 km) / 20 cm, 11.31 kg | — | `spheres` | ESSBHBU003 Al balance masses > 20 kg survive (screen more conservative) |
| Spheres steel / Ti: largest demising; smallest surviving | 6 cm (0.893 / 0.501 kg, 46.3 km); 8 cm (2.118 / 1.188 kg) | — | `spheres` | ordering Al > Ti ≈ steel as expected from T_m and ρ |
| WE 8.1 A_c; naive; 0.2 m² term | 2.265; 0.62; 1.097 | m² | `WE8_1` | A→0 limit 0.36 m² |
| Ti tank 1.0 mm: mass; ratio; v_t; KE; A_proj; A_c; E_c | 0.146 kg; 0.72; 16.8 m/s; 20.6 J; 0.00821 m²; 0.477 m²; 7.67e-6 | — | `WE8_3` | (0.6+√0.00821)² = 0.477; E = m²g/(ρ₀C_D A) = 20.6 J |
| Ti tank 2.0 mm: mass; ratio; KE; E_c | 0.291 kg; 0.82; 82.6 J; 7.67e-6 | — | `WE8_3.Ti_2mm` | KE ∝ m²: 20.6 × (0.291/0.146)² = 82 J |
| Ti E_c / 1e-4; / 1e-6 | 0.077; 7.67 | — | `text_checks` | hand |
| A_c limit for 1e-4; 1e-6; point fragments at 1e-4 | 6.22 m²; 0.0622 m²; 17.3 | — | `text_checks` | hand |
| P1: 1 kg flywheel r; t; S; A_proj; A_c | 69.4 mm; 8.4 mm; 0.0339 m²; 0.0085 m²; 0.479 m² | — | `P8_1`, `text_checks.P8_1_surface_m2` | hand |
| P6: A_c; E_c | 27.13 m²; 4.36e-4 | — | `P8_6` | 40 × 0.678 |
| Latitude: max; time / area poleward 60°; within 30°; 30–60° | 82.61°; 0.33 / 0.134; 0.333 / 0.500; 0.337 / 0.366 | — | `latitude`, `text_checks` | pdf normalisation 1.009 (numerical, singular end points) |
| Alumina upper bound per 4 kg Al | 7.56 | kg | `alumina_upper_bound_kg_per_4kg_Al` | 4 × 101.96/53.96 |

## Chapter 9 — Collision Avoidance as a Shared Responsibility

Script: `analysis/ch09_collision.py` (output `ch09_collision.out.json`), run 2026-12-03, Python 3.13,
numpy/scipy, decay physics imported from `00_baseline_check.py`. Figures: `fig_l2_9_1_pc.py`,
`fig_l2_9_2_cam.py`, `fig_l2_9_3_swimlane.py` (diagram), `fig_l2_9_4_shells.py` (imports the script).
Labels: [C] configuration, [E] estimated (basis given), [A] assumption, [D] derived.

### Inputs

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

### Results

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

## Chapter 10 — Orbital Capacity and the Space Environmental Footprint

Script: `analysis/ch10_footprint.py` (output `ch10_footprint.out.json`), run 2026-12-03 (runtime about
3.5 min), imports `00_baseline_check.py` and `ch09_collision.py`. Figures: `fig_l2_10_2_footprint.py`,
`fig_l2_10_1_index.py` (both read the output JSON).

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| B (compliance lifetimes) | 77.9 kg/m² | [C] | prop.yaml |
| Drag area / collision area | 0.07 m² / 0.214 m² | [C] / [X-1] | NUMBERS N-1, S1a |
| Active phase | 2 yr | [C] | prop.yaml |
| Disposal perigee options | 390 km (NOM-014), 300 km | [C] / [A] | prop.yaml; option |
| Drag sail | 2.2 m², 0.285 kg | source | SSTSOA2026 (ARTICA class) |
| Sail mean projected area | half its area (tumbling) | [A] | random-orientation plate |
| Fragment B | 10 kg/m² | [A] | representative fragment |
| Horizon | 200 yr | source | ESAHealthIndex2025 |
| Effective >1 cm flux | 4.15 × 10⁻⁴ m⁻² yr⁻¹ | [E] | Chapter 9, C4a |
| P_disposal | 0.92 (0.90, 0.95, 0.99) | [X-6] / sensitivity | EOSAT1_EXTENSIONS |
| Constellation sizes | 100; 1 000 | [A] | examples |

### Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| F1a | ATP, A 0.07: natural mean/solmin; disposal mean/solmin | 0.487 / 1.130; 0.242 / 0.432 | m²·yr | F1_F2.ATP_A0p07_m2yr | reproduces NUMBERS H6a/H6b |
| F1b | ATP, A 0.214: natural; p390 | 1.487 / 3.455; 0.740 / 1.320 | m²·yr | F1_F2.ATP_A0p214_m2yr | hand 0.214 × (2 + L) |
| F1c | Reduction factors | 2.0 (mean); 2.6 (solmin) | — | ratios | independent of area |
| F1d | Post-mission ATP (0.214): natural; p390 | 1.059 / 3.027; 0.312 / 0.892 | m²·yr | F1_F2.post_mission_ATP | factor 3.4 = H6c |
| F1e | Active-phase ATP; share of p390 mean | 0.428; 57.8 % | — | derived.active_* | hand |
| F1f | Lifetimes p300; sail | 0.45 / 1.28; 0.27 / 0.77 | yr | F1_F2.lifetimes_yr | p300 matches ch06 perigee table (0.448/1.28) |
| F1g | Δv p390 / p300; difference | 34.32 / 59.93; 25.61 | m/s | F1_F2.dv_*, derived | p390 = H2; p300 = ch06 table 59.93 |
| F1h | B with sail | 4.25 | kg/m² | F1_F2.B_sail | 12.285/(2.2 × 1.314) |
| F1i | Sail mean area; ratio to bare | 1.31 m²; 6.1 | — | derived.sail_* | hand |
| F1j | ATP p300 mean/solmin; sail counted; not counted | 0.524 / 0.702; 0.783 / 1.442; 0.486 / 0.593 | m²·yr | F1_F2.ATP_A0p214_m2yr | hand |
| F1k | 1 cm impacts over life (Table 10.3) | 6.17 × 10⁻⁴; 3.07 × 10⁻⁴; 2.17 × 10⁻⁴; 3.25 × 10⁻⁴; 2.02 × 10⁻⁴ | — | F1_F2.expected_1cm_impacts | F × ATP |
| F1l | Tumbling disposal (B 25.5) solmin life; ATP | 1.36 yr; 0.72 m²·yr | — | F1_F2.tumbling_* | = NUMBERS S1d |
| F2 | Expected ATP with P_d 0.90/0.92/0.95/0.99, mean | 0.815 / 0.800 / 0.777 / 0.747 | m²·yr | F1_F2.expected_ATP_A0p214 | linear mix by hand; solmin 0.92: 1.491 |
| F3a | Fragment lifetime 513 / 390 / 800 km | 0.64 / 0.07 / 42.0 | yr | F3.tau_frag_* | 1/B scaling of circular lifetime |
| F3b | Index natural; disposal; ratio | 0.958; 0.491; 0.512 | m²·yr | F3.I_* | C ≡ 1 limit: 1.487 = F1b (check_C1_index_natural_mean) |
| F3c | Relative index P_d 0.90/0.92/0.95/0.99 | 0.561 / 0.551 / 0.537 / 0.517 | — | F3.relative_index_* | linear in P_d |
| F3d | Gain 0.90 → 0.99 | 7.8 % | — | derived | hand |
| F3e | flux × index natural | 3.98 × 10⁻⁴ | — | F3.flux_x_I_natural | — |
| F3f | Map (450–850 km): index natural, disposal, Δv to 390 km | see JSON (e.g. 800 km: 1 979, 34.2, 110.4 m/s) | — | F3.map_* | Δv at 513 interpolates 34.3 |
| F3g | 800 km vs 513 km: natural; P_d 0.92 vs baseline | 2 065; 359 | — | F3.map_ratio_* | — |
| F3h | 800 km, index P_d 0.90 / 0.99 | 4.26 | — | derived.index800_* | — |
| F3i | P_d for relative index 0.53 | 0.963 | — | derived | (1 − 0.53)/(1 − 0.512) |
| F4 | Constellation (Table 10.2) | derelicts 10/8/5/1 per 100; ATP 81.5/80.0/77.7/74.7; index sums 56.1/55.1/53.7/51.7; 1 000: 815/747, 561/517 | — | F4 | N × single values |
| F4b | 100-satellite 1 cm impacts, P_d 0.92 | 0.0332 | — | F4.N100_expected_1cm_impacts | 100 × F × 0.800 |
| D1 | Area ratio 0.214/0.07; solmin/mean natural ATP | 3.06; 2.32 | — | derived | hand |

## Chapter 11 — Dark and Quiet Skies

Script: `analysis/ch11_brightness.py` (output `ch11_brightness.out.json` and
`ch11_brightness_samples.npz`), run 2026-12-03 (runtime about 4 min), uses `sgp4` and the orbit.yaml TLE.
Figures: `fig_l2_11_1_mag_alt.py` (same closed form as B5), `fig_l2_11_2_passes.py` (reads the samples).

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Sun V magnitude | −26.76 | source | Willmer2018 Table 3 (Johnson V) |
| Facets, areas, coatings, α | bus ±X 0.0827, ±Y 0.0366, ±Z 0.0226 m²; wings 0.143 m² front/back | [C] | geometry.yaml, tcs.yaml surfaces |
| Reflectance per coating | 1 − α; 20 % specular on cell areas | [X-8] | EOSAT1_EXTENSIONS |
| Phong exponent | 100 | [A] | — |
| Attitude | NOMINAL (+X ram, +Z zenith, wings Sun-tracking about +Y); tumbling, wings at 0° | [C]/[A] | geometry.yaml |
| Orbit | TLE, SGP4, 365 days, 30 s steps from 2026-08-20T12:00Z | [C] | orbit.yaml |
| Observatories | six ESA reference sites | source | ESADQS2026 slides 4–5 |
| Sample conditions | sunlit (cylindrical shadow), el ≥ 10°, Sun ≤ −12° | [A] | — |
| S-band EIRP | 6 dBW (3 + 3 dBi) | [C] | ttc.yaml |
| UHF beacon | 1.0 W, 0 dBi, 437.5 MHz, 0.224 s every 30 s | [C] | ttc.yaml beacon |
| RA.769-2 thresholds | −189 dB(W/m²) at 408.05 MHz (3.9 MHz); −177 at 2 695 MHz (10 MHz) | source | RA769 Table 1 |
| Average LEO payload area | 6 m² | source | ESASER2026 §3.5 |

### Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| B1a | 7 + 2.5 log(513/550) | 6.92 | Vmag | B1.formula_513 | hand: −0.0755 |
| B1b | Limit with floor at 513 km | 7.0 | Vmag | B1.limit_with_floor_513 | floor quoted in DQSCRP17 and ESSBSTU007 5.6a |
| B1c | Formula at 390 / 1 200 km | 6.63 / 7.85 | Vmag | B1.formula_* | hand |
| B2a | Total external area; area-weighted reflectance | 0.8558 m²; 0.223 | — | B2 | sum of tcs.yaml areas |
| B2b | Flat plate check (ρ 0.25, 1 m²) | 0.07958 | m²/sr | B2.check_flat_plate_* | closed form ρA/π |
| B2c | Lambert sphere at 60° | 0.0387 (MC) vs 0.03877 | m²/sr | B2.check_lambert_* | closed form |
| B2d | Zenith, nominal, phase 30 / 67.5 / 75° | 6.56 / 7.44 / 7.87 | Vmag | B2.zenith_mag_* | sphere at 67.5°: 7.46 |
| B3a | Minutes per year (el ≥ 10°): VLT, MKO, ORM, Yunnan, VBO, SALT | 9.5, 0, 2.0, 0, 0, 181.5 | min | B3.sites | dark-sky time (any illumination) 2 577–3 070 min/yr per site |
| B3b | Minutes per year (el ≥ 20°), SALT | 40.5 | min | B3.sites | — |
| B3c | Site medians/brightest (Table 11.1) | see table | Vmag | B3.sites | — |
| B3d | All sites nominal: median, p05, brightest | 11.51, 10.31, 9.62 | Vmag | B3.nominal_all_* | n = 386 |
| B3e | All sites tumbling: median, p05, brightest | 11.74, 9.30, 7.67 | Vmag | B3.tumble_all_* | n = 307 (non-zero samples) |
| B3f | Fraction brighter than 7.0 / 6.92 | 0 / 0 | — | B3.*_frac_* | — |
| B4a | pfd zenith / 30° / 5°, S-band | −119.2 / −124.4 / −131.5 | dB(W/m²) | B4 | spreading loss 125.2 dB at 513 km |
| B4b | pfd zenith / 30° / 5°, UHF | −125.2 / −130.4 / −137.5 | dB(W/m²) | B4 | — |
| B4c | Slant range 30° / 5° | 931.3 / 2 111.7 | km | B4 | spherical-Earth geometry |
| B4d | Attenuation needed, S into 2 690–2 700 MHz; UHF into 406.1–410 MHz | 57.8; 63.8 | dB | B4.required_* | pfd − threshold |
| B4e | Separation S to 2 690 MHz; UHF to 410 MHz | 490; 27.5 | MHz | B4.separation_* | hand (band edge 435 MHz is 25 MHz from 410) |
| B4f | Beacon duty in dB | −21.3 | dB | B4.check_duty_dB | 10 log(0.224/30) |
| B5a | Sphere 0.214 m², phase 75°, 513 km | 7.62 | Vmag | B5 | — |
| B5b | Sphere 6 m² at 513 km; difference | 4.0; 3.62 | Vmag | B5 | 2.5 log(6/0.214) = 3.62 |
| B5c | ESA screening bound (phase 0, d = h) | 6.78 | Vmag | B5.EOSAT1_sphere_phase0_h513_ESA_bound | — |
| B5d | Altitude where 0.214 m² sphere reaches 7.0 | 385 | km | B5.EOSAT1_equiv_crosses_7_at_km | brentq root |
| B5e | Max Sun depression overhead sunlit; min phase | 22.2°; 67.8° | — | B5, P.P6_* | arccos(R/(R+h)) |
| P3 | −Z face black: zenith phase 75° | 7.87 → 8.27 (0.40) | Vmag | P.P3_* | — |
| P7 | Glint f_s; magnitude at 600 km | 0.0244 m²/sr; 6.16 | — | P.P7_* | hand |
| P8 | UHF attenuation at 5° | 51.5 | dB | B4 | −137.5 + 189 |
| M1 | 5 log(1100/550) | 1.51 | mag | P.mag_gain_1100_vs_550 | hand |

## Chapter 12 — Launch and Life-Cycle Environmental Impacts

Script: `analysis/ch12_lca_screen.py` (output `ch12_lca_screen.out.json`), run 2026-12-03, uses `sgp4`.
Figures: `fig_l2_12_1_boundary.py` (diagram), `fig_l2_12_2_screening.py` (reads the output JSON).
Data provenance is stated in the script header (Barker2024 Zenodo dataset 10.5281/zenodo.13136857;
GCAT satcat file dated 2026 Nov 27). The script embeds the extracted values so it runs offline.

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Falcon 9 propellant, stage 1 / 2 | 414 850 / 109 500 kg | source | Barker2024 dataset rocket_attributes |
| Falcon 9 stage 2 dry mass | 4 250 kg | source | same |
| Electron propellant (S1, S2, Curie) | 9 250, 2 100, 245 kg | source | same |
| Kerosene primary EIs | H₂O 340, CO 318, CO₂ 637, BC 22 g/kg | source | Barker2024 Table 1 |
| Transporter-4…-8 payload mass / count | 1 629/38; 1 698/51; 2 762/104; 2 167/48; 3 269/72 | source | GCAT2026 (sum of Mass, type P, per launch tag) |
| EOSAT-1 wet / dry | 12.378 / 12.0 kg | [C] | prop.yaml |
| Dispenser share | 5 kg (0, 10) | [A] | — |
| Ablation, Al fraction, NO fraction | payload 80 %, 40 %; upper stage 65 %, 70 %; NO 40 % of mass | source | Barker2024 Methods |
| Station power / control-centre share | 1, 2, 4 kW / 0.2, 0.5, 1.0 kW | [A] | — |
| Grid intensity | 0.03, 0.15, 0.5 kg CO₂e/kWh | [A] | bracket |

### Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| L1a | Falcon 9 propellant total | 524 350 | kg | L1.F9_propellant_kg | sum |
| L1b | EOSAT-1 mass share (5 kg dispenser) | 0.532–1.067 | % | L1.per_launch | T-6 by hand 17.40/2 762 = 0.630 % |
| L1c | Share with dispenser 0–10 kg | 0.379–1.38 | % | L1.mass_share_all_* | — |
| L1d | Allocated propellant | 2 787–5 594 (1 985–7 203) | kg | L1.prop_share_kg_* | share × 524 350 |
| L1e | CO₂ / CO / H₂O / BC (primary) | 1 776–3 563 / 886–1 779 / 948–1 902 / 61.3–123.1 | kg | L1.*_kg_nominal_range | EI × propellant by hand |
| L1f | Table 12.2 rows | see table | — | L1.per_launch | — |
| L1g | Per-payload propellant; ratio to mass allocation | 5 042–13 799 kg; 1.53–2.61 | — | L1.equal_* | ratio = EOSAT-1 mass / mean payload mass |
| L1h | Electron propellant; kerosene; CO₂ | 11 595; 11 350; 7 230 | kg | L1.electron_* | — |
| L1i | Electron / rideshare share | 2.1–4.2 | — | L1.electron_vs_rideshare_prop_ratio_range | — |
| L2a | EOSAT-1 ablated / Al / Al₂O₃ / NO / unablated | 9.6 / 3.84 / 7.26 / 4.8 / 2.4 | kg | L2 | stoichiometry 1.889 |
| L2b | Upper-stage share mass; Al₂O₃; NO | 22.6–45.4; 19.4–39.0; 9.0–18.1 | kg | L2.upper_stage_* | share × 4 250 |
| L2c | Upper-stage / EOSAT-1 alumina; total alumina | 2.7–5.4; 26.7–46.3 kg | — | P.upper_stage_over_*, P.alumina_total_* | — |
| L3a | Passes in 48 h | 103 | — | L3.passes_48h | orbit.yaml records 103 from sim/tools/pass_gap_analysis.py (independent code) |
| L3b | Passes per day; mean duration | 51.5; 7.4 min | — | L3 | — |
| L3c | Station-hours per year; any-station contact fraction | 2 312; 0.229 | — | L3 | — |
| L3d | Two-year energy low / mid / high | 8 131 / 18 015 / 36 030 | kWh | L3.ops_energy_kWh_2yr | hand: 2 × (2 312 × 2 + 8 766 × 0.5) |
| L3e | CO₂e range; mid | 244–18 015; 2 702 | kg | L3.ops_CO2e_* | — |
| L4 | Ops range factor; launch range factor | 73.8; 2.01 | — | P.ops_range_factor, P.launch_range_factor | — |
| P2 | Volume-allocated propellant (0.25 %); ratio to T-6 mass allocation | 1 311 kg; 0.40 | — | P.P2_* | — |
| P3 | Alumina from 100 kg demisable satellite | 75.6 | kg | P.P3_* | 100 × 0.4 × 1.889 |
| P8 | Tracking / control-centre kWh; CO₂e at 0.03 / 0.5; halving passes saves; grid factor | 9 248 / 8 766; 540 / 9 008; 4 624 kWh; 16.7 | — | P.P8_* | — |

## Chapter 13 — Responsible Space and Governance

Script: `analysis/ch13_obligations.py` (output `ch13_obligations.json`), run 2026-12-03, Python 3, numpy/scipy;
imports the integrator and constants of `00_baseline_check.py` through `_l2base.py`. Reads
`ch03_lifetime.out.json` for the dated ensemble. Labels: [C] configuration, [D] derived, [A] assumption.

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Launch date | 2026-08-20 | [A] X-13 | orbit.yaml `t0_epoch` taken as launch |
| Active phase | 2.0 yr | [C] | prop.yaml Δv budget |
| Design life | 3.0 yr | [C] | eps.yaml `design_life_years` |
| Disposal campaign | 10 days | [A] | six NOM-014 burns, depletion, GPS check |
| Passivation and shutdown | 2 days | [A] | EOL-001, EOL-002 |
| ISED notice / report | 6 months before / 60 days after decommissioning | quoted | O1 Table 19.2 |
| ISED D19 applicability | launches from 2028-04-01 (about April 2028) | quoted | O1 §19.4.1; ISEDSMSE00926 |
| FCC applicability | launches after 2024-09-29 | quoted | FCC2274 |
| Unit reliabilities | 0.960, 0.980, 0.990, 0.995, 0.995, 0.998 | [A] X-6 | Chapter 6 WE 6.5 |

### Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| ISED notice due | 2028-02-18 | date | timeline | EOOL − 182.6 days |
| End of operational life | 2028-08-19 | date | timeline | t0 + 2 × 365.25 days |
| Decommissioning | 2028-09-21 | date | timeline | EOOL + 33 days (31-day campaign + 2 days) |
| Final report due | 2028-11-20 | date | timeline | decommissioning + 60 days |
| Re-entry, mean / solar minimum (×0.35) | 2030-02-03 / 2032-10-20 | date | timeline | EOOL + 1.46 / 4.17 yr (H3) |
| Five-year deadline | 2033-08-19 | date | timeline | EOOL + 5 yr |
| Re-entry without disposal, mean / solar minimum | 2033-08-01 / 2042-10-12 | date | timeline | EOOL + 4.95 / 14.15 yr (H1) |
| Margin to deadline at solar minimum | 303 days = 0.83 yr | — | margin_to_5yr_deadline_* | 5 − 4.17 = 0.83 yr (same quantity from lifetimes) |
| Months between launch and D19 | 20 (1 April 2028) or 22 (23 June 2028) | months | eosat1_launch_months_before_d19, eosat1_launch_months_before_d19_late | calendar count; two candidate dates, L1 §12.2.4 |
| Dated ensemble re-entry p50 / p90 | 2033-03-26 / 2034-01-16; p90 150 days past deadline | date | ch03_ensemble_dates | EOOL + 4.60 / 5.41 yr (Ch 3 L7) |
| P(disposal), six-unit model | 0.92 (0.9203) | — | zero_debris | product by hand |
| Common unreliability reduction for 0.99 | 8.2 | × | zero_debris | product of new unit reliabilities = 0.9900 (check_product_needed) |
| Propulsion / AOCS reliability needed for 0.99 | 0.9951 / 0.9976 | — | units_needed_for_0p99 | 1 − 0.040/8.17; 1 − 0.020/8.17 |
| Passive backup reliability for 0.99 | 0.875 | — | backup_reliability_needed_for_0p99 | 1 − (1 − 0.92)(1 − 0.875) = 0.990 (check_backup) |
| Targeting burn, 390 → 50 km perigee from 513 km apogee | 99.0 | m/s | controlled_reentry | linearised 93.8 m/s (first-order, low as expected); 133.4 m/s from circular 513 km in Ch 6 |
| Ratio of targeting burn to capability; arcs | 0.28; about 1 320 (former 1.48 of 66.9 m/s) | — | controlled_reentry | 99.0/354.3; 99.0/(0.964 × 0.0776) |
| Altitude meeting 5 yr by natural decay at ×0.35 / mean (B 77.9) | 452.8 / 513.6 | km | natural_5yr_altitude_km | bisection on the H1 integrator; consistent with H1a 4.95 yr at 513 km |
| Propulsion module dry share | 9.6 | % | prop_dry_share | 1.15/12.0 |
| Problem 1: 3-yr EOOL / notice / deadline / re-entry | 2029-08-20 / 2029-02-18 / 2034-08-20 / 2033-10-21 | date | problems | t0 + 3 yr etc. |
| Problem 3: period from TLE / disposal orbit / circular 513 km | 94.49 / 93.62 / 94.88 | min | problems | 1440/15.24; Kepler |
| Problem 5: overrun of deadline, solar min / mean | 9.15 / −0.05 | yr | problems | 14.15 − 5; 4.95 − 5 |
| Problem 10: decommissioning to solar-min re-entry | 4.14 | yr | problems | dates |

## Chapter 14 — Rating and Reporting Sustainability

Script: `analysis/ch14_ssr_self_assessment.py` (output `ch14_ssr_self_assessment.json`), run 2026-12-03.
Framework constants from SSR2021 (weights 50/15/15/15/5; α = 10, β = 50, γ = 3; w_a = 4 w_r = 0.4; CA levels
2/3/4 cumulative; data-sharing points; verifiability factors 0.5/0.6/0.8/1.0). EOSAT-1 inputs: A = 0.07 m²,
2-yr active phase, H1/H3 lifetimes, P_d = 0.92 (X-6).

### Assumptions

- [A] Environmental index ∝ expected area-time product; reference scenario = natural decay (25-yr compliant).
- [A] Î = 10⁻⁴ (range 10⁻⁵–10⁻³).
- [A] DIT: D = 1, T = (0.5 + 0.5 + 1)/3, Q = 0.5; CA: Medium in all three elements (15/27 points).
- [A] Data-sharing points for several audiences add; the three autonomous-manoeuvre items are not applicable.
- [A] Standards: four applicable items equally weighted; two mandatory (score), two voluntary (bonus).
- The CA "Low" level is taken as 2 points (paper text; its table says 1).

### Results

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

## Chapter 15 — EOSAT-1's Sustainability Case, End to End

Scripts: `analysis/ch15_extend_or_dispose.py` (≈2 min; output `ch15_extend_or_dispose.json`),
`analysis/ch15_successor.py` (`ch15_successor.json`), `analysis/appA_datasheet.py` (`appA_datasheet.out.md/.json`),
`analysis/appC_validation.py` (`appC_validation.json`); run 2026-12-03. All import `00_baseline_check.py`.

### Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Δv remaining at end of year 2 | 41 m/s | [A] scenario | PLAN WE 15.2 |
| Reserve | 38 m/s (former module, WE 15.2); iodine policy 40 m/s, 170 h, 500 starts | [C] | prop.yaml, NOM-014 |
| Drag make-up, design / mean / ×0.35 | 7.56 / 6.66 / 2.33 m/s per yr | [D] | H5 and prop.yaml scalings |
| Unit reliabilities (constant failure rates, calibrated at 2 yr) | 0.960 0.980 0.990 0.995 0.995 0.998 | [A] X-6 | Chapter 6 |
| Budget structure | 15.1 m/s drag per 2 yr; 6.1 other; 34.3 disposal; ×1.05 ×1.10 | [C] | prop.yaml |
| Sail backup reliabilities | 0.80, 0.875, 0.90 | [A] | Chapter 15 |

### Results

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
