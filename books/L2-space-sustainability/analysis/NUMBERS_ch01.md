# NUMBERS — Chapter 1 (Space as a shared environment)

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
