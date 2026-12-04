# S5 Chapter 3 — numbers

Run 2026-12-01: `python3 -I ch03_j2_rates.py`, `ch03_magnitude_ladder.py`, `ch03_force_model_errors.py`
(reads ch01_baseline.json), `ch03_problems.py` (reads ch04_frozen.json, ch03_force_model_errors.json).
Library: `ch03_forces.py` (Cowell, DOP853, rtol 1e-11 unless stated; zonal J₂–J₄ EGM96 from c2o_core; drag
exponential about a reference density; cannonball SRP, cylindrical shadow; Sun from c2o_core USNO formula; Moon
low-precision series). `ch03_density.py`: NRLMSIS 2.1 global mean via pymsis (2026-08-20T12:00Z, Ap 15).
Constants added here: μ_Sun = 1.32712440018 × 10²⁰ m³/s² (IAU 2015 nominal value), μ_Moon = 4902.800066 km³/s²
(JPL DE430 value) `[ASSUMPTION: standard values, not separately cited; their effect enters only third-body terms
of order 10⁻⁷ m/s²]`; solar constant 1361 W/m² and c from c2o_core.

| Quantity | Value | Unit | Script | Independent check |
|---|---|---|---|---|
| Ω̇ J₂, Keplerian a / Brouwer a | 0.98720 / 0.98873 | °/day | ch03_j2_rates | Cowell J₂-only 10 d: 0.98788 (between, osculating start) |
| ω̇ J₂, Keplerian / Brouwer | −3.5201 / −3.5256 | °/day | ch03_j2_rates | SGP4 argpdot −3.5167 |
| Ṁ − n, J₂, Keplerian | −3.6471 | °/day | ch03_j2_rates | — |
| Perigee circulation period | 102.3 | day | 360/|ω̇| | eccentricity-vector circulation 102.4 d (ch04_frozen) |
| SGP4 secular node rate | 0.98552 | °/day | Satrec.nodedot | 60-day SGP4 fit 0.98554 (H1d); Cowell J₂–J₄ 0.98558 |
| SGP4 − J₂(Brouwer) | −0.00321 | °/day | ch03_j2_rates | J₄ part −0.00230 + J₂² remainder −0.00091 |
| J₄ node term, closed form (Lagrange, circular) | −0.0022990 | °/day | ch03_j2_rates | Cowell (J₂–J₄) − (J₂): −0.0022999 (0.04 %) |
| SGP4 residual vs Sun at 97.39° | −0.000127 | °/day | ch03_j2_rates | orbit.yaml comment −0.00013 |
| SSO inclination, SGP4 secular | 97.391 | deg | ch03_j2_rates | Cowell 97.3905 (ch04_sso) |
| ∂Ω̇/∂a | −0.000503 | °/day per km | −7/2 Ω̇/a | — |
| ∂Ω̇/∂i (J₂) / SGP4 | 0.1328 / 0.1326 | °/day per deg | ch03_j2_rates / ch04_sso | agree to 0.15 % |
| Critical inclinations | 63.43, 116.57 | deg | arccos(±1/√5) | — |
| Acceleration maxima over one orbit (central, J₂, J₃, J₄, Moon, Sun, SRP) | 8.46, 2.33e-2, 6.67e-5, 4.86e-5, 8.15e-7, 4.73e-7, 1.82e-7 | m/s² | ch03_magnitude_ladder | closed forms: J₂ pole 2.36e-2 (orbit reaches 82.6°), Moon 2μr/d³ 1.03e-6, Sun 5.26e-7, SRP 1.87e-7 at 1 AU (Earth at 1.012 AU) |
| RMS (central, J₂, J₃, J₄, Moon, Sun, SRP) | 8.44, 1.60e-2, 4.12e-5, 2.78e-5, 6.75e-7, 3.83e-7, 1.46e-7 | m/s² | ch03_magnitude_ladder | — |
| Drag, design case, B 77.9 / 21 kg/m² | 2.40e-7 / 8.88e-7 | m/s² | ρv²/2B, r = R_E + 513 | H3a 2.40e-7 |
| Solar radiation pressure at 1 AU | 4.540e-6 | N/m² | 1361/c | — |
| J₂/central | 2.76e-3 | – | ratio of maxima | ≈ 3/2 J₂ (R/a)² × 2 = 2.79e-3 at pole |
| Moon distance at T-0 | 402 706 | km | lunar series | astropy built-in: series within 0.51° and 670 km over 30 days |
| Scale height 480–540 km, F10.7 70 / 140 / 200 | 53.6 / 64.7 / 73.1 | km | ch03_density | — |
| Global-mean density at 513 km, F10.7 70 / 140 / 200 | 6.94e-14 / 4.45e-13 / 1.07e-12 | kg/m³ | ch03_density | design density 6.45e-13 lies between 140 and 200 (prop.yaml F10.7 ≈ 150) |
| Reference drag height h₀ (mean |r| − R_E) | 495.2 | km | ch01_baseline | — |
| Position error after 1 d / 3 d omitting J₂ | 477 204 / 1 453 912 | m | ch03_force_model_errors | — |
| … omitting J₃ | 882 / 2 718 | m | " | — |
| … omitting J₄ | 1 518 / 4 657 | m | " | — |
| … omitting drag (along-track −2659 at 1 d) | 2 659 / 23 852 | m | " | closed form 3/2 a_D t²: 2 681 / 24 132 (0.8 %, 1.2 %) |
| … omitting SRP | 33 / 52 | m | " | — |
| … omitting Sun | 30 / 87 | m | " | — |
| … omitting Moon | 19 / 41 | m | " | — |
| Co-rotation along-track component / relative-speed increase / drag increase / max cross-track | −64.5 m/s / 0.85 % / 1.70 % / 0.497 km/s | – | ch03_problems | ω_E a cos i |
| Drag = SRP altitude, F10.7 70 / 140 / 200 (B 77.9) | 415 / 505 / 569 | km | ch03_problems | — |
| Drag at 800 km, F10.7 140 | 3.98e-9 | m/s² | ch03_problems | — |
| P3.1 node rate, 600 km, 97.0° | 0.8865 | °/day | ch03_problems | — |
| P3.3 Δa per orbit | −2.470 | m | Gauss and −2πρa²/B | identical |
| P3.4 crossover with 2 m² sail | 600 | km | ch03_problems | — |
| P3.5 frozen e | 0.001077 | – | ch04_frozen | — |
| P3.7 20 % density error, 1 d / 3 d | 532 / 4 770 | m | 0.2 × drag-omission error | linear in ρ for small errors |
| P3.8 LTAN per km of a | −0.73 | min/yr | −0.000503 × 1461 | — |
