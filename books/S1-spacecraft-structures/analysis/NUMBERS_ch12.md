# S1 — Number log, Chapter 12 (Accommodation)

Run 2026-12-01. Scripts: `analysis/ch12_tank.py`, `ch12_mass_properties.py`, `ch12_thermoelastic.py`, `ch12_problems.py`
(the last runs the other three). Outputs in `analysis/out/ch12_*.json`. Labels as in `NUMBERS.md`: C calculated, E
estimated, A assumed, X extension.

## WE 12.1 — Tank (ch12_tank.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.1 | Liquid volume / ullage at loading | 322.6 / 237.4 | cm³ | C | `prop.yaml` 0.400 kg, 1240 kg/m³, 560 cm³ | `prop.yaml` comment states 323 cm³ load, 237 cm³ ullage |
| 12.2 | Hot-case pressure, gas term only (20 → 50 °C) | 24.25 | bar | C, A | [ASSUMPTION: loading 20 °C; maximum non-operating 50 °C, S2 to confirm] | Hand: 22.0 × 323.15/293.15 = 24.25 |
| 12.3 | Hot-case pressure with liquid expansion | 24.76 | bar | C, A | [ASSUMPTION: β = 0.5e-3 /K for the blend]; ullage 232.6 cm³ | Limiting case β = 0 returns 12.2 |
| 12.4 | MDP adopted | 26.0 | bar | X (E-C12-1) | `monitoring/s12_definitions.yaml` 0x0B01 alarm high 26.0 bar | Envelopes 12.3 by 5 % |
| 12.5 | Tank proof / design burst | 32.5 / 39.0 | bar | C | ECSS-E-ST-32-02C Rev.2 Table 4-1 PV 1.25/1.5 | Product by hand |
| 12.6 | Lines < 38 mm proof / burst | 39.0 / 104.0 | bar | C | Table 4-1, 1.5/4.0 | Product by hand |
| 12.7 | Other components proof / burst | 39.0 / 65.0 | bar | C | Table 4-1, 1.5/2.5 | Product by hand |
| 12.8 | Ullage gas energy, BOL / MDP | 764 / 914 | J | E | Isentropic expansion to 1 atm, [ASSUMPTION: N₂, γ = 1.4] | Below the 19 310 J threshold; vessel class set by pressure (2.6 MPa > 0.69 MPa), clause 3.2.36 |
| 12.9 | Sphere of 560 cm³: radius / diameter | 51.13 / 102.3 | mm | C | — | (4/3)π(0.05113)³ = 560 cm³ |
| 12.10 | Sphere burst-critical wall | 0.105 | mm | C | σ_u = 950 MPa typical Ti-6Al-4V (Ch. 3) | Dimensional check |
| 12.11 | Cylinder (r = 40 mm) cylindrical length / overall | 58.1 / 138.1 | mm | C | — | Volume recomputed: π r² L + (4/3) π r³ = 560 cm³ |
| 12.12 | Cylinder burst-critical wall | 0.164 | mm | C | hoop p r / t | Twice the sphere value × r_c/r_s: 2 × 0.105 × 40/51.13 = 0.164 |
| 12.13 | Adopted wall | 0.8 | mm | A | [ASSUMPTION: minimum machined/spun gauge] | — |
| 12.14 | Hoop stress at proof / burst | 162.5 / 195.0 | MPa | C | 0.8 mm wall | Hand: 3.25e6 × 0.04 / 0.8e-3 |
| 12.15 | MoS ultimate at burst / yield at proof | 3.87 / 4.42 | — | C | σ_u 950, σ_y 880 MPa | Hand |
| 12.16 | Cylinder shell mass | 0.123 | kg | C | ρ 4430 kg/m³ | Area × t × ρ by hand: 0.0347 m² × 0.8 mm × 4430 |
| 12.17 | Clear tank envelope in the 1U module | 90 × 90 × 80 (648 cm³) | mm | A | [ASSUMPTION] | — |
| 12.18 | Fill fraction needed | 86.4 | % | C | 560/648 | Hand |
| 12.19 | Largest sphere / cylinder that fit | 268 / 318 | cm³ | C | d = 80 mm limits | Sphere: π/6 × 80³ mm³ |
| 12.20 | Clamped square plate edge-moment coefficient β | 0.05078 / 0.05118 / 0.05129 → 0.05133 | — | C | FD, 21/41/81 interior nodes, Richardson | Monotone second-order convergence; bounded by clamped-strip limit 1/12 = 0.0833; centre deflection coefficient 0.00126 |
| 12.21 | Flat-wall thickness for 90 mm span at 39.0 bar | 3.20 | mm | C | σ_u 950 MPa | Ratio to 12.12 = 19.5 |
| 12.22 | Flat-walled box tank mass | 0.638 | kg | C | 90 × 90 × 80 mm, 3.20 mm | Hand |

## WE 12.2–12.3 — Mass properties and thrust line (ch12_mass_properties.py)

Unit envelopes assumed for own inertias (m): imager 0.098 × 0.098 × 0.176 (datasheet envelope); prop module
0.09 × 0.09 × 0.10; battery 0.09 × 0.06 × 0.09; OBC 0.09 × 0.06 × 0.06; TT&C 0.09 × 0.06 × 0.05; AOCS 0.09 × 0.07 × 0.09;
stowed wing 0.010 × 0.209 × 0.342 on ±X (Ch. 1 S1-DR-01); structure + unallocated as a thin closed shell over the envelope. [ASSUMPTION]

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.23 | CG wet / dry | (0.00, −5.14, +0.41) / (0.00, −5.31, −1.31) | mm | C, X (E-10) | E-10 layout | Equals NUMBERS H1b.1–H1b.2 |
| 12.24 | Largest CDS box use | 11.4 (Y) | % | C | H1b.3 box | Equals H1b.3 |
| 12.25 | Stowed dry inertia, diagonal | 0.1968, 0.1590, 0.0765 | kg·m² | C, A | Envelopes above | Sensitivity: structure as solid box gives 0.1739, 0.1411, 0.0640; uniform box 0.185, 0.144, 0.061 (H2.1) |
| 12.26 | I_yz stowed | 0.0029 | kg·m² | C | — | Sign and order from unbalanced units on ±Y at ±Z |
| 12.27 | Deviation from `aocs.yaml` diagonal (shell / solid structure) | +9.3, +6.0, +27.6 / −3.4, −5.9, +6.7 | % | C | `aocs.yaml` 0.180, 0.150, 0.060 | Wing contribution to I_zz on ±X: 2 × 1.07 × 0.055² = 0.0065 kg·m² (0.032 if on ±Y) |
| 12.28 | Deployed dry inertia, diagonal | 0.442, 0.153, 0.315 | kg·m² | C | Wings 113–531 mm in Y–Z plane | Baseline simpler model 0.426, 0.139, 0.303 (H2.2); ratios to config 2.46, 1.02, 5.26 |
| 12.29 | z_G zero crossing | 75 | % propellant remaining | C | Linear interpolation of the 11-point sweep | — |
| 12.30 | Thrust-line offset wet / half / dry | 5.16 / 5.24 / 5.47 | mm | C | thruster (−50, 0, 0) mm | H1b.4 5.2 mm; `prop.yaml` 5.0 mm |
| 12.31 | Liquid-slosh CG shift bound | ±0.37 (at 50 % fill) | mm | E | 90 mm tank, liquid centroid travel (1 − φ) × 45 mm | Zero at φ = 0 and φ = 1 |
| 12.32 | EOL thrust | 0.140 | N | C | F₀ p/p₀ = 0.33 × 9.33/22.0 | `prop.yaml` header 0.14 N |
| 12.33 | Torque BOL / EOL | (0, −0.136, −1.697) / (0, +0.183, −0.743) | mN·m | C | r × F | `prop.yaml` 1.65 mN·m at 5.0 mm, 0.33 N: 0.33 × 5.14 = 1.70 |
| 12.34 | Wheel Z momentum / torque authority | 0.060 / 4.0 | N·m·s / mN·m | C | `aocs.yaml` 4 × 30 mN·m·s, 2 mN·m, el 30° | `aocs.yaml` comment "Z ≈ 0.060 N·m·s" |
| 12.35 | Time to saturate Z, BOL / EOL | 35 / 81 | s | C | 0.060 / τ_z | — |
| 12.36 | Disposal burn duration at EOL | 490 | s | C | 12.0 kg × 5.72 m/s / 0.140 N | `prop.yaml` comment "320–480 s at end-of-life thrust" |
| 12.37 | Momentum per disposal burn / per 300 s BOL burn | 0.365 / 0.509 | N·m·s | C | τ × t | Ratio 6.1 to authority |
| 12.38 | Allowable offset (half authority) EOL 490 s / BOL 300 s | 0.44 / 0.30 | mm | C, A | [ASSUMPTION: half the Z authority available to the burn] | Scales as 1/(F t) |
| 12.39 | Torque and 300 s momentum per mm offset at 0.33 N | 0.33 / 0.099 | mN·m / N·m·s | C | — | — |
| 12.40 | Balance mass at y = +90 mm to null y_G | 0.67 | kg | C | — | 0.15 kg (E-08) gives 1.14 mm |
| 12.41 | Nozzle misalignment 0.5° / 0.3° at 50 mm | 0.44 / 0.26 | mm | C | — | Hand: 50 tan θ |

## WE 12.4 — Thermo-elastic tilt (ch12_thermoelastic.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.42 | Pixel IFOV | 65.09 | µrad | C | `payload.yaml` 5.5 µm, 84.5 mm | — |
| 12.43 | GSD at 513 km | 33.4 | m | C | `orbit.yaml` 513 km | `payload.yaml` comment 33.4 m |
| 12.44 | FINE_POINT 1σ | 122.2 | µrad | C | `aocs.yaml` 0.007° | — |
| 12.45 | Case A tilt (10 K, H 20 mm, w 70 mm) | 67.4 µrad; 1.04 px; 34.6 m; 0.55 σ | — | C, A | [ASSUMPTION: H and ΔT; S2 to confirm]; w = 70 mm bolt square (Ch. 7 S1-X7-01); CTE 23.6e-6 (Ch. 3) | Dimensionless check; ΔT → 0 gives 0 |
| 12.46 | Case B tilt (1 K through the 12 mm ribbed deck, 70 mm span) | 68.8 µrad; 1.06 px; 35.3 m; 0.56 σ | — | C, A | [ASSUMPTION: ΔT]; deck depth Ch. 6 | κ = αΔT/t limiting case of bimetal bending; 3 mm plain deck gives 275.3 µrad, 4.23 px (ratio 4 = 12/3) |
| 12.47 | Case C tilt (30 K soak, 1 % standoff asymmetry) | 2.02 µrad; 0.03 px | — | C, A | [ASSUMPTION] | Symmetric bracket gives 0 |
| 12.48 | ΔT for one pixel, case A, H = 20 mm | 9.65 | K | C | — | Inverse of 12.45 |

## §12.5 — Board stack and unit tray (ch12_stack_mount.py, added 2026-12-15)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.60 | PC/104 hole pairs: far end / connector end | 80.01 / 73.66 | mm | C | Hole coordinates of N6.50 [PC104-SPEC; LIBRECUBE-BOARD] | Hand: 85.09 − 5.08; 82.55 − 8.89 |
| 12.61 | Largest hole shift of the LibreCube metric rounding | 0.22 | mm | C | (9, 91) against (8.89, 90.805) | Hand: √(0.11² + 0.195²) = 0.224 |
| 12.62 | Free height between board faces at 15 / 15.24 / 16 mm pitch | 13.4 / 13.64 / 14.4 | mm | C | 1.6 mm board | Pitch − 1.6 |
| 12.63 | WE 12.5 OBC stack limit loads, axial / lateral / lateral per rod | 34.3 / 58.3 / 14.6 | N | C | 0.35 kg (`tcs.yaml`); 10 g, 17 g (E-02); four rods | 58.3/2 063.6 = 2.8 % = 0.35/12.378 |
| 12.64 | Ultimate lateral load; clamp force at μ = 0.10; per rod minimum / nominal | 109.4; 1094; 273.5 / 442.9 | N | C, A | × 1.875 (H6.2); [ASSUMPTION: μ 0.10, one slip plane]; scatter 35 %, relaxation 5 % (WE 7.1) | 273.5/(0.65 × 0.95) = 442.9 |
| 12.65 | Nut torque against slip; ratio of the vendor M3 torque (1.22 N·m) to it | 0.27; 4.6 | N·m; — | C, A | P = T/(K d), K 0.20 [ASSUMPTION], d 3 mm; [GOMSPACE-6U-MK2] | 442.9 × 0.2 × 0.003 = 0.266 |
| 12.66 | Unit tray, 6061-T6, PC/104 outline pinned at the four holes, 0.150 kg unit at the centre: f1 at 1.5 / 2.0 / 3.0 mm; plate mass | 124.7 / 189.5 / 339.5; 0.035 / 0.047 / 0.070 | Hz; kg | C, A | [ASSUMPTION: unit mass, illustrative]; Ritz solver of ch06_plates.py | Bare plate 426.1 / 568.1 / 852.2 Hz scales with thickness (ratio 1.333, 1.500) |

## Problems (ch12_problems.py)

P1 37.5/45.0 bar, lines 45.0/120.0 bar. P2 23.50 bar gas, 234.2 cm³, 23.82 bar. P3 Δz 11.6 mm, z 12.0 mm, 17 % of Z
allowance. P4 5.24 mm, 1.73 mN·m. P5 0.060 N·m·s. P6 0.26 mm. P7 (80 mm bolt lines, as stated in the problem) 15.1 K Ti vs 5.5 K Al, ratio 2.7. P8 0.53 mm.
