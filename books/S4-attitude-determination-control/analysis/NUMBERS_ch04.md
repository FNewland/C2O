# S4 Chapter 4 — number log

Script: `analysis/ch04_disturbances.py` with coefficients in `analysis/ch04_igrf14_coeffs.py`. Run 2026-12-01, Python 3.13, numpy 2.5.3, sgp4 2.27, pymsis 0.13.0 (NRLMSIS 2.0 via `version=2.0`). Orbit: SGP4 from the `orbit.yaml` TLE from t₀ = 2026-08-20T12:00Z.

## Orbit and geometry

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| β at epoch | −30.48° | low-precision Sun [EOSAT1-SIM series] | Inside O1 range. |
| Geodetic altitude over one day | 495.9 to 523.0 km, mean 505.8 km | SGP4 + WGS-84 | Series baseline: TLE mean geodetic altitude 505.8 km. |
| Eclipse fraction (cylindrical, one day) | 0.352 | | power_budget.py 0.351–0.372 (conical, year). |
| Co-rotation wind at equator | 503 m s⁻¹ = 6.6 % of v | ω_E r | — |

## WE4.1 Worst-case torques (same as NUMBERS.md H3)

| Torque | Value (N m) | Check |
|---|---|---|
| Gravity gradient | 2.198 × 10⁻⁷ | Vector search over 65 341 directions (H3). Config-comment formula 3μ/r³ΔI = 4.396 × 10⁻⁷ (2×; B2). |
| Aerodynamic | 2.291 × 10⁻⁷ | aocs.yaml comment 2.3 × 10⁻⁷. |
| SRP | 1.158 × 10⁻⁷ | aocs.yaml comment 1.1 × 10⁻⁷. |
| Residual dipole | 5.532 × 10⁻⁷ | Dimensional check A m² T = N m. |
| Sum / RSS | 1.118 × 10⁻⁶ / 6.482 × 10⁻⁷ | — |
| GG in perfect nominal attitude | (−3.68, −11.04, 0) nN m, 11.6 nN m | Products of inertia only; zero for a diagonal tensor (ch03 equilibrium residual 0). |
| GG in COARSE_SUN at orbit noon, β −20.8° / −31.2° | 0.154 / 0.200 µN m | Below the 0.220 worst case. |

## WE4.2 Field models

| Quantity | Value | Check |
|---|---|---|
| IGRF-14 dipole B₀ at 2026.634 | 29.707 µT | From g₁⁰, g₁¹, h₁¹ with SV. |
| North geomagnetic pole (IGRF) | colatitude 9.14°, longitude −72.83° | Simulator 9.41°, −72.70°. |
| Simulator/IGRF dipole ratio | 1.0503 (+5.0 %) | — |
| IGRF dipole at r = 6891.1 km, equator / pole | 23.48 / 46.95 µT | (6371.2/6891.1)³ × 29.707. |
| Surface N pole Bz: IGRF / simulator | −56.38 / +61.56 µT | Sign reversed. |
| Surface equator (lon 0) Bz: IGRF / simulator | +27.42 / −30.78 µT | Sign reversed. |
| |B| along one day: IGRF / simulator | 18.3–51.8 (mean 36.2) / 24.9–50.1 µT | — |
| Magnitude error sim vs IGRF | mean +8.0 %, RMS 22.6 %, range −25.8 to +81.5 % | — |
| Direction error sim vs IGRF (as coded) | mean 171.3°, min 144.9°, max 179.9° | — |
| Direction error, sim sign reversed | mean 8.73°, RMS 10.67°, 95th pct 20.98°, max 35.08° | IGRF centred dipole vs IGRF: mean 8.72°, max 34.75°. |
| IGRF centred dipole magnitude error vs IGRF | RMS 20.3 %, range −29.4 to +72.5 % | — |
| Synthesis checks | B + ∇V: 1.8 × 10⁻⁹ relative; n = 1 vs closed-form dipole 2.9 × 10⁻¹⁶; re-implemented sim dipole vs `igrf_dipole_eci` 0 | Independent second routes. |

## WE4.4 NRLMSIS 2.0 density (one-day track; F10.7 = F10.7a; [ASSUMPTION: Ap = 15 for all cases])

| Case | Orbit-mean ρ (kg m⁻³) | Range | Aero torque (N m) | Pitch momentum (mN m s/orbit) | Orbits / days to 70 % of Y envelope (51.4 mN m s) |
|---|---|---|---|---|---|
| F10.7 70 | 7.624 × 10⁻¹⁴ | 3.38e-14 – 1.23e-13 | 8.732 × 10⁻⁹ | 0.050 | 1037 / 68.1 |
| F10.7 140 | 4.689 × 10⁻¹³ | 2.55e-13 – 7.04e-13 | 5.370 × 10⁻⁸ | 0.304 | 169 / 11.1 |
| F10.7 200 | 1.114 × 10⁻¹² | 6.55e-13 – 1.65e-12 | 1.276 × 10⁻⁷ | 0.723 | 71 / 4.7 |
| Configured 2.0 × 10⁻¹² | — | constant | 2.291 × 10⁻⁷ | 1.299 | 40 / 2.6 |

Checks: configured/F140 = 4.27, configured/F200 = 1.80; fixed 513 km on the same track (F140) 4.137 × 10⁻¹³, so the track's lower mean altitude raises the mean by 13.3 %; scale height 500–530 km 64.0 km; prop.yaml design density 6.45 × 10⁻¹³ (F10.7 ≈ 150) lies between the F140 and F200 cases. Linearity: 0.304 × 4.27 = 1.30.

## WE4.3 Wheel momentum to hold the nominal attitude (from zero, 10 s steps, trapezoid with ω × h)

| Source | S, 1 orbit | S, 3 orbits | W, 1 orbit | W, 3 orbits | Peak |τ| S / W (N m) |
|---|---|---|---|---|---|
| Gravity gradient | 0.0626 | 0.1878 | 0.0626 | 0.1878 | 1.17e-8 / 1.17e-8 |
| Gyroscopic −ω×Iω | 0.0001 | 0.0002 | 0.0001 | 0.0002 | 2.72e-9 |
| Aerodynamic | 0.0000 | 0.0000 | 1.3012 | 3.9014 | 3.31e-10 / 2.30e-7 |
| SRP | 0.3600 | 1.0787 | 0.0945 | 0.2828 | 9.89e-8 / 1.16e-7 |
| Residual dipole | 0.3471 | 1.0385 (peak 1.2107) | 0.2332 | 0.7122 (peak 1.1078) | 4.95e-7 / 5.19e-7 |
| Total |h| (mN m s) | 0.5827 | 1.7529 (peak 1.7907) | 1.3899 | 3.8860 | — |

Model S: simulator `_disturbance_torques` as coded (aero arm +X 0.03 m, SRP arm +Y 0.05 m, P 4.5e-6, simulator dipole). Model W: aero arm +Z 0.03 m, SRP arm +Z 0.05 m, P 1361/c, IGRF-14 field.

Derived: mean growth S 0.584 mN m s/orbit → 70 % of the Z envelope (41.9 mN m s) in 72 orbits (4.7 days) by linear extrapolation; W 1.295 mN m s/orbit.

Checks: W aero pitch after 3 orbits 3.9014 vs T × 3P 3.8958 (0.14 %); test torque 1e-7 N m over 3 orbits: body pitch 1.7000 (T × 3P 1.7008), body roll peak 0.1812 = 2T/n and 0.0079 at the end, inertial ECI-x 1.6999 (inertial accumulation 1.701). All totals within the H4 bound 3.67 mN m s/orbit.

## Altitude sweep (Fig 4.5, P4.1)

| Quantity | Value | Check |
|---|---|---|
| Aero = dipole torque crossing, F10.7 70 | about 316 km | Linear interpolation on a 25 km grid. |
| Aero = dipole torque crossing, F10.7 200 | about 405 km | Same. |

## Thrust misalignment (S4-DR-05)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Torque BOL / EOL | 1.650 / 0.700 mN m | 0.33 / 0.14 N × 5 mm [config prop.yaml] | prop.yaml comment 1.65 mN m. |
| Mass at start of disposal | 12.255 kg | 12.0 + 0.044 + 0.211 [config prop.yaml comment] | — |
| Impulse per 5.72 m s⁻¹ burn | 70.1 N s | m Δv | — |
| Angular impulse per burn | 350 mN m s | d m Δv | Independent of thrust profile (ΔH = d ∫F dt). |
| Y envelope / ratio | 73.4 mN m s / 4.78 | H4 | — |
| Time to saturate from zero, BOL / EOL | 44.5 / 104.8 s | | |
| Burn duration BOL / EOL | 212 / 501 s | | prop.yaml: 320–480 s at EOL thrust. |
| Rod torque as share of BOL misalignment torque | 4.8 % (79 µN m) | H5 | — |
| Max offset for one burn within 70 % of Y envelope | 0.73 mm | | |
| Max impulse per burn at 5 mm | 10.3 N s = 0.84 m s⁻¹; 41 burns for 34.3 m s⁻¹ | | |
| Dump of 51.4 mN m s | 65 to 122 min | scaled from aocs.yaml measured 1521–2857 s for 20 mN m s [ASSUMPTION: linear scaling] | — |
| Pre-biased wheels (−70 % to +70 %) | 20.5 N s = 1.68 m s⁻¹ per burn; 21 burns | | |
| P4.6 1 mm offset | 70.1 mN m s = 96 % of Y envelope | | |
| One wing failed: torque about Z at BOL | 9.47 mN m | 0.33 N × 28.7 mm | — |

## Problems

| Problem | Value |
|---|---|
| P4.2 drag at drive 0° / 90°; one-wing yaw torque | 4.69e-5 / 1.05e-5 N; 5.03e-6 / −3.02e-7 N m |
| P4.3 residual dipole for 0.1 µN m | 2.02 mA m² |
| P4.7 cyclic amplitude of 0.553 µN m at 2n | 0.251 mN m s peak (0.501 peak to peak) |
| P4.8 IGRF-14 B₀ vs simulator | 29.71 µT; simulator +5.0 % |
