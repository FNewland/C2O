# S5 Chapter 5 — numbers

Run 2026-12-01 with `python3 -I <script>` against `sim/configs/eosat1/` and
`design/packages/spacecdf-common` (NRLMSIS 2.1 global-mean table) and pymsis 0.13.0.
Labels: C calculated, E estimated, A assumption, CFG configuration value.

| Quantity | Value | Unit | Label | Script (item) | Inputs | Independent check |
|---|---|---|---|---|---|---|
| Global-mean density at 513 km, F10.7 70 / 140 / 200 (pymsis) | 7.97e-14 / 5.30e-13 / 1.35e-12 | kg/m³ | C | ch05_density.py D1 | Ap 12, 19 lat × 12 LT × 4 seasons | spacecdf-common table of the same model: ratios 0.972 / 0.991 / 0.997 |
| Density ratio F200/F70 at 513 km | 16.9 | – | C | ch05_density.py D3 | as above | ratios 4.4 at 300 km, 22.3 at 600 km (ch05_problems.py T) |
| Equinox grid range at 513 km, F10.7 140 | 3.15e-13 – 1.25e-12 (×3.97) | kg/m³ | C | ch05_density.py D2 | 35 lat × 24 UT | – |
| Design density 6.45e-13 as equivalent F10.7 | 150.5 | sfu | C | ch05_density.py D3 | spacecdf table, bisection | prop.yaml label "F10.7 ≈ 150" |
| Storm factor Ap 100 vs 12, F10.7 140, 513 km | 1.51 | – | C | ch05_density.py D4 | pymsis global mean | – |
| Exponential (config) density at 513 km, mean / ×1.136 | 5.68e-13 / 6.456e-13 | kg/m³ | C | ch05_lifetime.py | CIRA-72 table as used by prop.yaml | prop.yaml design 6.45e-13 |
| Local scale height at 513 km | 63.8 | km | CFG-model | ch05_lifetime.py | exp table band 500 km | – |
| Bus ram face / wing area | 0.0827 / 0.286 | m² | C | ch05_projected_area.py A1 | geometry.yaml | NUMBERS H3b (baseline) |
| Orbit-mean projected area, Sun tracking | 0.2647 | m² | C | ch05_projected_area.py A2 | A_body + A_w 2/π | quadrature 0.264733 = closed form |
| B: configured / feathered / tracking / feathered in eclipse | 77.9 / 68.14 / 21.29 / 26.36 | kg/m² | CFG / C | ch05_projected_area.py A3 | m 12.40, C_D 2.2 [A] | limiting case A_w = 0 → 68.14 |
| Drag make-up, design density, per year | 7.56 / 8.64 / 27.65 / 22.33 | m/s | C | ch05_projected_area.py A3 | ρ 6.45e-13, v 7605.4 | configured value = NUMBERS H3a 7.557 |
| Feathering in eclipse saving of wing drag | 28.0 | % | C | ch05_projected_area.py A3 | eclipse fraction 0.355 (O1) | – |
| Hold 513 km 2 yr, NOAA nominal (mean F10.7 108.1), B_geo / B_cfg | 23.18 / 6.33 | m/s | C | ch05_projected_area.py A4 | spacecdf f107_at | – |
| No make-up, B_geo, nominal cycle: altitude at 2 / 3 yr, re-entry | 438.9 / 368.5 km, 3.30 yr | – | C | ch05_projected_area.py A4 | start 2026-08-20 | – |
| No make-up, B_geo, design density constant: re-entry | 1.19 | yr | C | ch05_projected_area.py A4 | design-scaled exponential | – |
| Residual life from 513 km starting 2028.63, B_geo, strong/nominal/weak | 4.82 / 5.12 / 5.49 | yr | C | ch05_projected_area.py A4 | – | B_cfg 6.94 / 8.61 / 15.02 |
| Disposal Δv to 390 km perigee from 513 / 480 / 450 km | 34.32 / 25.22 / 16.88 | m/s | C | ch05_projected_area.py A4 | vis-viva | 34.32 = NUMBERS H4a |
| Natural lifetime 513 km, B 77.9, exp mean / min | 4.95 / 14.15 | yr | C | ch05_lifetime.py L1 | 0.35 × mean for minimum | prop.yaml 5.0 / 14.2; 450 km check 1.67 / 4.76 vs 1.67 / 4.8 |
| Scale-height closed form, mean / min | 5.29 / 15.11 | yr | C | ch05_lifetime.py L2 | H 63.8 km | ratio to integration 1.068 (H falls with altitude) |
| NRLMSIS constant F10.7 200 / 140 / 70 | 2.41 / 5.45 / 29.23 | yr | C | ch05_lifetime.py L3 | spacecdf table | prop.yaml 4.7 (F140), 33 (F70): NOT reproduced, see CHANGES_ch05 |
| NRLMSIS + NOAA cycle 25 + cycle 26 strong/nominal/weak | 8.50 / 9.60 / 12.17 | yr | C | ch05_lifetime.py L4 | start 2026.63, F10.7 124.8 at start | MC nominal sample 9.60 |
| Same with B_geo | 3.30 (all) ; exp 1.35 / 3.87 ; F70 7.99 | yr | C | ch05_lifetime.py L5 | – | Ch 10 scaling 1.37 / 3.88 |
| Disposal orbit 513 × 390 km residual life, exp mean / min | 1.46 / 4.17 | yr | C | ch05_lifetime.py L6 | orbit-averaged Gauss | prop.yaml 1.5 / 4.2; circular limit 4.955 vs 4.951 (0.09 %) |
| Monte Carlo, configured: median / 5th / 95th; P(>5 yr); P(>25 yr) | 9.40 / 7.66 / 19.58; 1.000; 0.011 | yr | C | ch05_lifetime_band.py | [A] C_D N(2.2, 10 %), area N(1, 10 %), density LN(15 %), scenario U{3}, F10.7 ×N(1, 10 %); N 2000, seed 5 | nominal sample 9.60 = L4 |
| Monte Carlo, geometric | 3.27 / 1.42 / 6.88; 0.254; 0.000 | yr | C | ch05_lifetime_band.py | same | – |
| Decay rate at 513 km, design density, B 77.9 / 21.29 | 37.49 / 137.19 | m/day | C | ch05_density_error_alongtrack.py E1 | – | 2.47 m/orbit; baseline H3 10-orbit Δa 24.7 m |
| Along-track error, 20 % density error, 24 h / 72 h, B 77.9 | 536.3 / 4826.5 | m | C | E2 | s = ¾ n δȧ t² | numerical 536.2 m (0.02 %) |
| Same, B 21.29 | 1962.2 / 17660 | m | C | E2 | – | numerical 1961.9 m |
| Storm ×1.51 for 2 days: extra Δa / shift, B 77.9 | −38.2 m / 5470 m | – | C | E4 | – | 0.72 s at 7605 m/s |
| Same, B 21.29 | −139.9 m / 20015 m | – | C | E4 | – | 2.63 s |
| Problem answers P5.1–P5.8 | see chapter | – | C | ch05_problems.py | – | – |
