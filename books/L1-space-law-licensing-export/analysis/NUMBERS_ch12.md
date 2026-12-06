# NUMBERS — Chapter 12 (Debris mitigation as a licence condition)

Script: `analysis/ch12_debris.py` (rerun 2026-12-04 on the iodine baseline; output `analysis/ch12_debris.json`). It reproduces NUMBERS.md H4 (asserts agreement to 0.011) before computing anything new. Inputs: orbit.yaml (513 km, i 97.39°, T-0 2026-08-20), prop.yaml (B = 77.9 kg/m², 0.378 kg iodine, Isp 1165 s, 0.80 mN, 20-min arcs, 12.0 kg dry; former 0.400 kg, Isp 220–196 s, 0.145 kg active-phase use held as constants for the former-example rows), geometry.yaml (bus 0.100 × 0.226 × 0.366 m), SpaceCDF `physics/disposal.py` and `physics/debris.py` (MIT). Labels: C calculated, E estimated, A assumed, R read.

| Quantity | Value | Unit | Label | Inputs / method | Independent check |
|---|---|---|---|---|---|
| Natural decay from 513 km, mean / solar minimum | 4.95 / 14.15 | yr | C | Orbit-averaged Gauss, CIRA-72, ×0.35, to 120 km, RK45 (rtol 1e-8) | Equals H4; prop.yaml 5.0 / 14.2; adaptive ODE solve and trapezoid quadrature of ∫B/(ρ√(μa))da both 4.951 / 14.145 (review 2026-12-03) |
| Disposal Δv 513 → 513 × 390 km | 34.32 | m/s | C | vis-viva | Angular-momentum route 34.32; linearised 33.94 (1.1 % low) |
| Residual lifetime, mean / solar minimum | 1.46 / 4.17 | yr | C | as above | Bracket: circular 390 km 0.54 yr, circular 451.5 km 1.71 yr; L2 H3 1.46 / 4.17 |
| Margin to 5 yr at solar minimum | 0.83 (17 %) | yr | C | 5 − 4.169 | L2 H3b 16.6 % |
| Ratio solar-min / mean (natural) | 2.857 | — | C | — | Exact time-rescaling limit 1/0.35 = 2.857. The drafting version (explicit Euler, 0.2 % of a per step) gave 2.836 and lifetimes 1.3 % long (5.01 / 14.22 / 1.51 / 4.23); replaced by RK45 in review |
| Closed-form lifetime at 513 km (single scale height) | 5.29 | yr | C | t = BH/(ρ₀√(μa)), ρ₀ 5.683e-13, H 63.822 km | Must exceed integrated 4.95 (H shrinks below 500 km): +6.8 % |
| Closed-form vs integrated at 450 km (Problem 6) | 1.82 / 1.67 | yr | C | same | same sign |
| Initial decay rate at 513 km | 0.033 | km/day | C | ρ₀√(μa)/B | equals H4 check |
| Altitude meeting 5 yr: mean / solar min | 513.6 / 452.8 | km | C | bisection | Fig 12.1 crossing |
| Altitude meeting 25 yr: mean / solar min | 613.4 / 547.6 | km | C | bisection | Fig 12.1 crossing |
| Perigee, Δv for 5.0 yr solar min | 405.8 km, 29.87 m/s | — | C | bisection | prop.yaml 405 km / 30.1 m/s (0.8 % apart) |
| Perigee, Δv for 4.0 yr solar min (Problem 1) | 386.5 km, 35.31 m/s | — | C | bisection | Δv monotonic in perigee |
| Disposal as arcs: Δv/η_apsis; arcs of 0.0776 m/s; days at one arc per orbit | 35.60 m/s; 459.1; 30.1 | — | C | η_apsis 0.964 (20-min arc, 76.2°) | S5 I-rows: 35.60 m/s, 459 arcs, 30.1 d |
| Disposal iodine 390 km, rocket eq. at 1165 s / simulator 213 mg per arc | 38.4 / 97.8 | g | C | from 12.351 kg (12.378 less 24.64 m/s active phase) | S5 Ch 10: 38 g / about 98 g |
| 4.0-yr design (Problem 1): arcs, iodine rocket / simulator | 36.63 m/s; 472.3 arcs; 39.5 / 100.6 g | — | C | same | 13 more arcs, 1.1 g more |
| Iodine capability; disposal fraction | 354.3 m/s; 0.10 | — | C | 1165 s, 12.378 / 12.0 kg | S5 Ch 10 354.3 |
| Former propellant 390 km at Isp 205 / 196 s (kept as former example) | 0.207 / 0.217 | kg | C | rocket eq. from 12.255 kg (former 12.40 − 0.145) | former prop.yaml 0.211 kg blowdown-integrated lies between |
| Perigee sensitivity | 3.58 | km/(m/s) | C | 123 km / 34.32 | 4r/v = 3.62 km/(m/s) linear |
| Reserve 1.1 × Δv flown as arcs | 39.16 | m/s | C | 1.1 × 35.60 | prop.yaml policy ≥ 40 m/s (former 1.1 × 34.32 = 37.75, ≥ 38) |
| Perigee and residual after 30 m/s, about 401 arcs (Problem 8) | 405.3 km; 4.97 yr | — | C | inverse vis-viva; integrator | consistent with 5.0-yr point at 29.87 m/s |
| SpaceCDF natural decay from T-0 + 2 yr, strong / nominal / weak cycle 26 | 6.95 / 8.62 / 15.03 | yr | C | NRLMSIS 2.1 global-mean table, SWPC prediction, A = 0.070 m², C_D 2.2, 12.0 kg | Second model (independent density) |
| F10.7 at T-0 + 2 yr (nominal) | 87.4 | sfu | R | SpaceCDF `f107_at` | — |
| SpaceCDF circular 390 km / 451.5 km from T-0 + 2 yr (nominal; weak) | 1.70 / 5.38; 1.70 / 5.78 | yr | C | as above | brackets the eccentric orbit |
| Eccentric / circular-at-mean-altitude ratio (CIRA-72) | 0.853 | — | C | 1.459 / 1.71 | — |
| SpaceCDF estimate, disposal orbit, nominal / weak | 4.59 / 4.93 | yr | E | ratio × circular result | basis: ratio from CIRA-72 applied to NRLMSIS (estimate) |
| NRLMSIS sustained F10.7 = 70: natural / disposal orbit | 33 / 7.2 | yr | R | quoted from prop.yaml | not recomputed (upper bounds) |
| Screening flux ≥ 10 cm at 513 km | 5.18 × 10⁻⁶ | m⁻² yr⁻¹ | E | SpaceCDF screening spatial density × 10 km/s | — |
| P_c (> 10 cm), 2 yr, 0.070 m² | 7.25 × 10⁻⁷ | — | E | 1 − exp(−FAt) | linear FAt identical to 3 figures |
| P_c (< 10 cm), 2 yr | 3.63 × 10⁻⁵ | — | E | 50:1 ratio | — |
| P_c (> 10 cm), tumbling 0.214 m² (L2 S1a) | 2.22 × 10⁻⁶ | — | E | same | scales with area |
| P_disposal (block model) | 0.8552 | — | C + A | [ASSUMPTION: unit R 0.95/0.97/0.97/0.95/0.97/0.96, Table 12.5] | log-sum 0.8552; limiting cases |
| Product of the five non-thruster blocks | 0.8908 | — | C | — | < 0.90 so thruster alone cannot reach 0.90 |
| P_disposal with two thrusters | 0.8894 | — | C | parallel 0.96 | — |
| AOCS block R needed for 0.90 | 0.9998 | — | C | 0.90 × 0.95 / 0.8552 | — |
| Casualty expectation (screening) | 2.69 × 10⁻⁵ (1 in 37 224) | — | E + A | SpaceCDF `reentry_casualty`, 14 /km², [ASSUMPTION: component list of Ch 12 §12.6] | DCA 1.9189 m² × 14e-6 = 2.686e-5; same as analysis/ch10_insurance_mpl.json |
| Debris casualty area | 2.31 | m² | E | 3 counted fragment groups | — |
| Smallest dimension | 10.0 | cm | R | geometry.yaml | D9 limit 10 cm |
| Ground-track latitude limit | 82.61 | deg | C | 180 − 97.39 | — |

Assumptions: planned end of operations at T-0 + 2 years (prop.yaml active phase; D2 X-07/X-08); operational life for P_c = 2 years.
