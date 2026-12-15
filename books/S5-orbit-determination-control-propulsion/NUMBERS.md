# S5 — Numbers

Every computed or assumed number in the volume, with the script that produces it. Baseline run:
`python3 -I analysis/00_baseline_check.py --json analysis/baseline_out.json`, 2026-12-01, rerun 2026-12-04 on the iodine baseline (`prop.yaml` after commit 5cc6af0; the former module's values are held in `analysis/ch09_common.py` FORMER_MONOPROP), against
`sim/configs/eosat1/` as found in the working tree on that date (O1 NUMBER_LOG baseline commit 2373ae0;
`orbit.yaml`, `subsystems/prop.yaml`, `subsystems/aocs.yaml`, `geometry.yaml`). Constants:
μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s², Sun rate
360°/365.2422 d = 0.98565 °/day.

Labels: **[C]** calculated, **[E]** estimated (basis given), **[A]** `[ASSUMPTION: …]`, **[CFG]** read
directly from the configuration.

## Headline numbers

| # | Quantity | Value | Unit | Label | Inputs | Independent check | Result of check |
|---|---|---|---|---|---|---|---|
| H1a | Semi-major axis from TLE mean motion (Kepler) | 6871.93 | km | C | `orbit.yaml` tle_line2 n = 15.24 rev/day | NUMBER_LOG gives 6871.9 km; orbit.yaml comment gives the SGP4/Brouwer value 6868.9 km | agrees with NUMBER_LOG; 3 km Kepler–Brouwer difference is the mean-element definition, a Ch 2/8 teaching point |
| H1b | Period | 94.49 | min | C | n | 1440/15.24 | identical |
| H1c | J₂-only SSO inclination for the Kepler a | 97.378 | deg | C | a, e = 0.00012, J₂ | config ruling 97.39° (SGP4 J₂+J₄ with Brouwer a) | differs by 0.012°: J₂-only/Kepler-a is a first approximation; the Ch 4 example shows both |
| H1d | Node drift rate, SGP4, 60 days | 0.98554 | °/day | C | TLE propagated with sgp4 2.27, orbit-averaged node | Sun rate 0.98565 °/day; config states residual −0.00013 °/day | residual −0.00011 °/day (−0.15 min of LTAN per year); agrees with the config comment to 2 × 10⁻⁵ °/day |
| H2a | Δv capability, iodine full load, rocket equation at 1165 s | 354.3 | m/s | C | `prop.yaml` (since 2026-12-04): m_dry 12.0, m_p 0.378 kg, Isp 1165 s | midpoint quadrature of F/m over the firing, 600 s steps: 354.33 m/s | agrees to 10⁻⁸; design note 354 m/s |
| H2b | Δv capability above the 19 g residual / after 848 × 12 mg start-up losses | 336.3 / 326.9 | m/s | C | residual_propellant_kg 0.019; 12 mg per start [Rafalskyi 2021] | simulator 0x0B0C reads 336.6 m/s at load; design note 328 m/s (residual taken from the load) | 0.1 % from the simulator (Isp rounding); 1.1 m/s below the note, which treats the residual as removed from the initial mass |
| H2c | Total impulse of the load / firing time of the load | 4319 / 1499 | N s / h | C | 0.378 kg × 1165 s × g₀; at 0.80 mN | rated 5500 N s ≈ 1500 h [paper]; 5500 N s implies 1484 s average | firing time matches the rating; impulse 21 % below the rating because the design Isp is conservative |
| H2a′ | Former module: Δv capability, rocket equation at mean Isp 208 s | 66.9 | m/s | C | FORMER_MONOPROP (`analysis/ch09_common.py`): m_dry 12.0, m_p 0.400, Isp 220/196 s | former prop.yaml quoted 66.9 m/s | identical |
| H2b′ | Former module: Δv capability, blowdown integrated | 65.8 | m/s | C | tank 560 cm³, 22.0 → 9.33 bar isothermal, F ∝ P, Isp linear in P | former prop.yaml 65.8 m/s; bounds 63.0 (EOL Isp) and 70.7 (BOL Isp) | identical; end pressure 9.33 bar reproduced |
| H2c′ | Former module: total impulse (mean Isp) / total firing time | 816 / 4055 | N s / s | C | as H2b′ | 0.400 kg × 208 s × g₀ = 816 N s; mean thrust ≈ 0.20 N, between 0.33 and 0.14 N | consistent |
| H3a | Drag make-up Δv at 513 km, design density | 7.56 | m/s per year | C | ρ = 6.45 × 10⁻¹³ kg/m³ (prop.yaml, F10.7 ≈ 150), B = 77.9 kg/m², r = R_E + 513 km | numerical two-body + drag integration over 10 orbits (Δa = −24.7 m), Δv = (v/2a)|Δa| | 7.556 vs 7.557 m/s per year; prop.yaml 7.6 |
| H4a | Disposal burn 513 → 390 km perigee | 34.32 | m/s | C | vis-viva, r₁ = R_E + 513, r_p = R_E + 390 | small-burn limit Δv ≈ vΔr/(4a) = 33.9 m/s; numerical integration of the post-burn orbit gives perigee 390.000 km | agrees (1.1 % linearisation error, as expected); prop.yaml 34.3; six burns of 5.72 m/s reproduce it |
| H5a | Δv required, 2-year mission + disposal, flown as 20-min arcs | 65.76 | m/s | C | lines of prop.yaml: drag 2 × H3a, SMA/LTAN 3.0, CAM 0.6, commissioning 1.0, e-control 1.5/0.928, disposal H4a/0.964; +5 % margin, then +10 % reserve on the sum | prop.yaml 65.76 m/s; design note §4 | identical; impulsive total 64.14 m/s as before; margin on Δv +261.1 m/s against H2b |
| H5a′ | Former module: Δv required (impulsive) and margins | 64.14 | m/s | C | as H5a without arc efficiencies | former prop.yaml 64.1 m/s | margin +2.7 m/s (mean Isp), +1.6 m/s (blowdown) |
| H6a | Along-track Δv for 500 m separation one orbit after the burn | 29.4 | mm/s | C | T = 5669 s from the TLE; |Δy| = 3 Δv t | numerical two-body integration of burned and unburned orbits for one period: separation 500.008 m | agrees to 0.002 %; O1 Ch 9 quotes 29 mm/s; firing time at 0.80 mN 455 s (former 0.33 N: 1.1 s) |

## Supporting values

| Quantity | Value | Unit | Label | Source / note |
|---|---|---|---|---|
| Wet mass BOL | 12.378 | kg | CFG | prop.yaml since 2026-12-04 (12.40 kg with the former module; Chapter 5's geometry-based cases and the former-module examples keep 12.40 kg) |
| Ballistic coefficient used by the sim | 77.9 | kg/m² | CFG | prop.yaml comments, manual 07_orbit_ops.md |
| Drag area implied by B with dry mass and C_D 2.2 | 0.070 | m² | C | 12.0/(2.2 × 77.9); manual quotes ~0.07 m² |
| AOCS disturbance-model drag area / C_D | 0.06 / 2.2 | m², – | CFG | aocs.yaml disturbances (differs from 0.07, see check below) |
| SRP area / C_R (attitude model) | 0.34 / 1.5 | m², – | CFG | aocs.yaml disturbances |
| GPS position noise, 1σ per component | 9.0 | m | C | aocs_basic `_publish_gps_pvt`: 5 m × PDOP, PDOP 1.8 default |
| GPS velocity noise, 1σ per component | 0.09 | m/s | C | 0.05 m/s × PDOP |
| GPS time to first fix cold / warm / hot | 60 / 30 / 5 | s | CFG (code) | aocs_basic constants |
| Mean geodetic altitude vs a − R_E | 513 vs 493.8 | km | CFG / C | NUMBER_LOG note; prop.yaml uses r = R_E + 513 km for drag and disposal |

## Consistency findings for the editor (not yet book numbers)

*Review note, 3 December 2026.* These items became design-review findings in the chapters: item 1 and item 2 are S5-DR-04 (Chapters 5 and 10), item 3 is S5-DR-01 (Chapter 1), item 4 is handled by extension X4 and Chapter 12. See Appendix F.

1. **Drag area against geometry.** `analysis/00_baseline_check.py` H3b computes the ram-facing area from
   `geometry.yaml`: body +X face 0.0827 m², wings 0.286 m². With the single-axis drive tracking the Sun
   continuously (`eps.yaml` `sada_tracking: true`, axis = orbit normal) the wing normal sweeps the
   velocity direction once per orbit, so the orbit-mean projected area is about 0.083 + 0.286 × 2/π =
   **0.265 m²**, B ≈ **21 kg/m²** (wet), and the design-case drag make-up becomes **≈ 27.6 m/s per year**
   instead of 7.6. Even with the wings feathered edge-on, the body face alone (0.083 m²) exceeds the 0.07 m²
   used by prop.yaml (B ≈ 68 kg/m², 8.6 m/s per year). At 27.6 m/s per year the 2-year budget does not close.
   Shorter natural lifetime would help the disposal case. This is open question Q1 in PLAN.md; the volume
   uses the configured B = 77.9 kg/m² until the editor rules. **[C]** (geometry projection; C_D 2.2;
   wing self-shadowing and attitude manoeuvres ignored).
2. **Two drag areas.** aocs.yaml uses 0.06 m² for the aerodynamic torque, the orbit model 0.07 m². Both are
   below the 0.083 m² body face. Same ruling as item 1.
3. **Altitude convention.** Drag and disposal figures in prop.yaml use a spherical R_E + h with h = 513 km
   (r = 6891.1 km), while the TLE gives a = 6871.9 km. The 19 km difference changes v by 0.14 % and the
   disposal Δv by about 0.1 m/s; the book will state the convention once (Ch 1) and keep prop.yaml's.
4. **Thruster against real hardware.** EOSAT-1's 0.33 N at 22 bar falling to 0.14 N at 9.33 bar matches no
   catalogue LMP-103S thruster: the ECAPS 1N HPGP gives 0.25–1 N over 4.5–22 bar inlet, the 100 mN unit
   30–100 mN over 2.3–4.5 bar ([ECAPS-1N], [ECAPS-100mN]). See EOSAT1_EXTENSIONS X4 and PLAN Q3.

## Assumptions used so far

- `[ASSUMPTION: C_D = 2.2 for the geometry check, as the configs]`
- `[ASSUMPTION: atmosphere non-rotating in H3 numerical check; in a near-polar orbit co-rotation mostly adds a cross-track component of up to ≈ 0.5 km/s; its effect on the in-track drag is to be quantified with tools/orbitdyn]` — closed in Chapter 3: co-rotation raises the relative speed by 0.85 % and the drag force by 1.7 % for EOSAT-1's retrograde orbit (`NUMBERS_ch03.md`).
- `[ASSUMPTION: H6 two-body only; the J₂ correction to the along-track separation is to be computed in Ch 11 with tools/orbitdyn]` — closed in Chapter 11: with J₂ the separation after one orbit is 498.17 m against 500.0 m (−0.37 %) (`NUMBERS_ch11.md`).

---

<!-- merged-per-chapter -->
## Iodine baseline numbers (4 December 2026)

EOSAT-1 changed on 4 December 2026 from the LMP-103S blowdown module to an NPT30-I2-class iodine gridded-ion thruster (design note `docs/compliance/EOSAT1_IODINE_BASELINE.md`). The per-chapter tables below (merged 3 December) hold the former baseline's values for Chapters 9–16; where a chapter now quotes an iodine value, it is listed here. All scripts were rerun on 2026-12-04 with `python3 -I`. Labels as above; [SIM] is a value measured in the simulator and quoted from the design note §11.1.

| # | Quantity | Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| I1 | Acceleration at 0.80 mN on 12.378 kg | 6.463 × 10⁻⁵ | m/s² | C | ch09_impulsive | `prop.yaml` thrust_n, masses | design note 6.46 × 10⁻⁵ |
| I2 | Δv of one 20-min arc; arc angle (TLE period) | 0.0776; 76.2 | m/s; deg | C | ch09_impulsive | ARC_S 1200 s, T 5669.3 s | design note 0.0776, 76.2° |
| I3 | Arc efficiency, eccentricity / apsis, φ = 38.1° | 0.928 / 0.964 | – | C | ch09_impulsive, ch09_finite_burn | sin φ/φ; (1 + sin φ/φ)/2 | Cowell integration at the prop.yaml radius: 0.928502 / 0.964252 against 0.928503 / 0.964251 |
| I4 | Retrograde 20-min arc held inertially fixed: apsis efficiency | 0.931 | – | C | ch09_finite_burn | INERTIAL thrust law | finding S5-DR-17; disposal 36.87 m/s |
| I5 | Raise a by 1 km: firing time, arcs, iodine | 8537 s; 7.1; 0.60 g | – | C | ch09_impulsive | dv 0.5517 m/s | 7.1 × 141 m = 1.0 km |
| I6 | Planner arc 0.078 m/s: firing time, Δa | 1207 s; 141 m | – | C | ch09_impulsive | activity_types.yaml PROP_SET_BURN | 2a/v × 0.078 |
| I7 | Disposal: Δv as arcs, arcs, days, firing hours | 35.60; 459; 30.1; 153 | m/s; –; d; h | C | ch09_impulsive, ch15_disposal | H4a / I3 | design note 35.60, 459, 30.1, 153.0 |
| I8 | Apsidal rate at start / end of disposal; rotation over the campaign; Δv with fixed centre | −3.49 / −3.60; 105; 38.06 | °/day; deg; m/s | C | ch09_impulsive | J₂ at 513 km circular and 513 × 390 km | design note −3.49 °/day, 105°, 38.06 |
| I9 | Execution errors per arc (1° 3σ misalignment, 2° abort, 1 s cut-off) | 1.35 mm/s (3σ) normal; ≤ 2.7 mm/s; 0.065 mm/s | – | C/A | ch09_execution_error | X4 1° [A] | Monte Carlo 99.73 % for 459 arcs 0.0290 m/s = RSS 0.0290 m/s |
| I10 | Thrust-scale calibration, 5 m σ on a per OD: one arc / 13 arcs | 5.0 / 0.39 | % | C/A | ch09_execution_error | 5 m [A] | √2 × 5 m over Δa 141 m / 1827 m |
| I11 | Offset torque; momentum per arc | 4.0; 4.8 | µN m; mN m s | C | ch09_execution_error, ch13_interfaces | 5 mm offset | 16 % of one 30 mN m s wheel |
| I12 | Daylight start window for one arc (ARM at 1080 s, 60 s ignition, 1200 s arc) | 38.3 | min | C | ch09_problems | sunlit 59.3 min | 59.3 − 21.0 |
| I13 | Low-thrust budget: subtotal, margin, reserve, total | 56.93; 2.85; 5.98; 65.76 | m/s | C | ch10_budget | H5a lines, I3 | design note §4 identical |
| I14 | Iodine for 65.76 m/s; start-up losses (848 × 12 mg); residual; required | 71.0; 10.2; 19; 100.2 | g | C | ch10_budget | rocket equation, [paper] | load 3.8 × need |
| I15 | Iodine at the simulator's 213 mg per arc, with residual | 199.6 | g | C/SIM | ch10_budget | design note §11.1 [SIM] | load 1.9 × need; design note 200 g |
| I16 | Total impulse used; firing time; neutraliser fraction; cycles | 814 N s (14.8 %); 283 h (18.8 %); 7.9 %; 848 | – | C | ch10_budget | ratings 5500 N s, 1500 h, 3600 h | design note identical |
| I17 | Cycles over the published qualification; life test 1.5 × | 7.8; 1272 | –; cycles | C | ch10_budget | 109 cycles, 120 h [paper] | finding S5-DR-16 |
| I18 | Disposal reserve basis: 1.1 × disposal Δv / hours / arcs | 39.16; 168.3; 505 | m/s; h; arcs | C | ch10_budget | I7 | configured 40 m/s, 170 h, 500 cycles; finding S5-DR-15 |
| I19 | Break-even drag factor k: iodine at 213 mg/arc / capability / rated hours / rated impulse | 4.72 / 15.96 / 17.23 / 22.69 | – | C | ch10_sensitivity | I13–I16 | former k 1.157 / 1.094 / 1.048 |
| I20 | S5-DR-04 option B (B = 21.3): total, arcs, hours, iodine (SIM) | 112.17 m/s; 1446; 482 h; 327 g | – | C | ch10_sensitivity | drag 27.65 m/s/yr | former margin −44.8 m/s |
| I21 | Collision avoidance: firing for 29.4 / 41.0 / 17.0 / 100 mm/s | 455 / 634 / 263 / 1547 | s | C | ch11_cam_sizing | 0.80 mN, 12.378 kg | arc angles 28.9°, 40.3°, 16.7°, 98.3° |
| I22 | Commitment point, worst case: 41 mm/s one orbit / 17 mm/s half orbit / 100 mm/s | 5.91 / 5.08 / 6.04 | h before TCA | C | ch11_commitment_point | lead 1080 s, 600 s reservoir wait, 60 s ignition, half arc | former 5.85 / 5.06 h; finding S5-DR-19 |
| I23 | Aeolus case: radial efficiency of a 97 mm/s arc; arc Δv for 350 m | 0.889; 114.5 | –; mm/s | C | ch11_problems | iteration on sinc(φ) | arc 95.3°, 1772 s |
| I24 | Iodine load: Δv, impulse, firing time, volume | 354.3 m/s; 4319 N s; 1499 h; 77 cm³ | – | C | ch12_rocket_eq | ρ 4.933 g/cm³ [RSC] | 5500 N s implies 1484 s |
| I25 | Iodine per manoeuvre at 1165 s: CAM 29.4 mm/s, 1 km raise, 0.05°, disposal, whole budget | 0.03; 0.60; 7.19; 38.5; 71.0 | g | C | ch12_rocket_eq | rocket equation | linear forms |
| I26 | Thrust to power; jet power; total efficiency | 13.3 mN/kW; 4.57 W; 7.6 % | – | C | ch14_ep_sizing | ½ F v_e | Fig 14.1 point |
| I27 | Ion speed at 1100 V; beam current for 0.8 mN; beam power; mass utilisation | 40.9 km/s; 14.9 mA; 16.4 W; 28 % | – | C | ch14_ep_sizing | grid_voltage_v [A] | paper 40 km/s; 60 % utilisation ↔ 2447 s |
| I28 | Iodine vapour pressure at 20/50/80/90/100/110/113.7 °C | 0.027/0.28/1.95/3.47/5.99/10.0/12.07 | kPa | C | ch14_ep_sizing | prop.yaml fit | paper 2–6 kPa at 80–100 °C |
| I29 | Reservoir warm-up 15 → 80 °C (lumped, 200 J/K, 0.057 W/K, 20 W); from −5 °C; hold at 90 °C | 719 s; 973 s; 4.0 W | – | C/A | ch14_ep_sizing, ch14_problems | design note §7 [A] | simulator 800 s [SIM] |
| I30 | Power per arc; orbit average; load; ratio; longest arc at 1.10 | 27.1 W h; 17.2 W; 40.0 W; 1.13; 21.5 min | – | C/A | ch14_ep_sizing | design note §6 inputs | simulator 39.2 W, 1.15, min SoC 84.3 % [SIM] |
| I31 | Battery during a sunlit arc; DoD per orbit; eclipse arc | 17.8 W (5.9 W h); 19 %; 29.3 W h | – | C | ch14_ep_sizing | 70.0 W daylight generation | design note identical |
| I32 | Module heat while firing | 41 | W | C | ch14_ep_sizing | 60 − 16 − 3 W | simulator peak 50.6 °C [SIM]; finding S5-DR-18 |
| I33 | Starts at 21.5 / 24 / 18 min arcs | 789 / 707 / 942 | – | C | ch14_ep_sizing | I13 | – |
| I34 | Partial disposal: arcs and days per sixth | 76.5; 5.0 | –; d | C | ch15_disposal | I7 | perigees identical to the former six burns |
| I35 | Weak-cycle disposal as arcs; arcs; reserve | 37.02 m/s; 477; 40.72 m/s, 525 arcs | – | C | ch15_disposal, ch15_problems | Table 15.3 | 18 arcs more than 390 km |
| I36 | Required propulsion reliability over the 723 h campaign for P ≥ 0.90, R_p 0.95 / 0.92; λ max | 0.947 / 0.978; 7.5 × 10⁻⁵ / 3.0 × 10⁻⁵ per h | – | C/A | ch15_disposal | R_p [A] | former per-burn 0.9910 / 0.9963 |
| I37 | Residual iodine vapour pressure at 50 °C after passivation | 0.28 | kPa | C | ch15_disposal | prop.yaml fit | 0.69 MPa threshold |
| I38 | Reservoir vapour at 110 °C / at melting point; fraction of 0.69 MPa | 10.0 / 12.07 kPa; 1.7 % | – | C | ch16_pressure_levels | prop.yaml fit | not a pressure vessel |
| I39 | Verification matrix: requirements; methods T / A / R / I | 19; 16 / 8 / 4 / 2 | – | C | ch16_verification_matrix | prop.yaml, simulation.yaml | – |
| I40 | Life test at flight cadence: cycles, days, firing hours | 1272; 83.5; 424 | –; d; h | C | ch16_problems | 94.5 min per cycle | 3.5 × 120 h, 11.7 × 109 cycles |
| I41 | Heater left on 10 min per arc at 0.07 mg/s, 848 arcs | 35.6 | g | C | ch16_problems | – | – |
| I42 | Iodine-unit trade row: Δv from rated 5500 N s at 1165 s on 12.40 kg; time for 5.72 m/s | 452; 87 230 | m/s; s | C | ch13_interfaces | datasheet | NANO R3 431 m/s, 199 383 s |

## Review of 15 December 2026 (GenCube research and owner rulings)

| # | Quantity | Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| R1 | State of charge at which the bus open-circuit voltage is 28.0 V (S5-DR-20) | 41.7 | % | C | hand: (28.0 − 24.0)/(33.6 − 24.0) | `eps.yaml` soc_0_v 24.0, soc_100_v 33.6, linear OCV | 24.0 + 0.417 × 9.6 = 28.0 V |
| R2 | Bus open-circuit voltage at the 45 % arm interlock; margin over the unit's 28 V | 28.32; +0.32 | V | C | hand: 24.0 + 0.45 × 9.6 | `eps.yaml`; `prop.yaml` arm interlock SoC ≥ 45 % | above the `prop` shed level 26.1 V (`simulation.yaml`), so the interlock, not the shed level, sets the lowest armed voltage |
| R3 | Excess of the full-charge bus over the unit's published maximum | 5.6 | V | C | 33.6 − 28.0 | `eps.yaml`; [THRUSTME-NPT30] 12–28 V | – |
| R4 | Change of the geometry-based ballistic coefficients of Table 5.1 if 12.378 kg replaced 12.40 kg | −0.18 | % | C | hand: 12.378/12.40 − 1 | `prop.yaml` | tracking case 21.29 → 21.25 kg/m² |
| R5 | Drag area equivalent to the TLE's B* at 12.378 kg (was quoted at 12.40 kg) | 7.2 | cm² | C | ch08_bstar S2, rerun 2026-12-15 | M_WET 12.378 | 1.274 × 10⁻⁴ × 12.378/2.2 = 7.17 × 10⁻⁴ m² |
| R6 | Thresholds quoted from texts, not computed: ISED D6/D7 0.001 and 0.01; D9 10 cm; D11 90 % (99 % encouraged); D15 600 km apogee; launch provider's pressure-vessel definition 20 000 J or 100 psid | – | – | CFG-external | – | [ISED-SMSE-009-26] through L1 Table 12.2; [SPX-RPUG] §5.5 | D15 and the pressure-vessel clause are marked in the text as to be confirmed |

Table 14.5 carries makers' published values only (supply, power, interface, storage pressure); each is listed with its sheet in SOURCES.md and none is computed. Tables 15.1 to 15.5 of earlier logs are Tables 15.2 to 15.6 since this pass, because the ISED decisions table became Table 15.1.

## Per-chapter numbers (merged 3 December 2026)

Appended by the editorial review of 3 December 2026 from `analysis/NUMBERS_ch01.md` to `NUMBERS_ch16.md`, in chapter order. The per-chapter files stay in `analysis/` as the working copies; if a script changes, update the per-chapter file and re-merge. Every script was rerun from a clean shell on 3 December 2026 and reproduced these values (REVIEW.md §1); the one value changed in review is marked in the Chapter 8 table. Design-review finding numbers in these tables are the drafting (provisional) numbers where the drafts used them; Appendix F, Table F.1, maps them to the final S5-DR-01 to S5-DR-14.

<!-- from analysis/NUMBERS_ch01.md -->
### S5 Chapter 1 — numbers

Run 2026-12-01: `python3 -I ch01_baseline.py` then `python3 -I ch01_problems.py` (both write JSON beside them).
Inputs: `sim/configs/eosat1/orbit.yaml`, `subsystems/prop.yaml`; constants from `tools/c2o_core` (WGS-84 μ, R_E, f;
EGM96 J₂). sgp4 2.27 (WGS-72, as the simulator). Optional: pymsis 0.13 (NRLMSIS 2.1) for S5-DR-01.
Labels: C calculated, CFG configuration, A assumption.

| Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|
| Keplerian a from n = 15.24 rev/day | 6871.93 | km | C | ch01_baseline | NUMBERS H1a 6871.93; period from 2π√(a³/μ) = 94.49 min |
| SGP4 Brouwer mean a | 6868.88 | km | C | ch01_baseline (Satrec.a) | orbit.yaml comment 6868.9 km |
| a − R_E | 493.79 | km | C | ch01_baseline | arithmetic |
| Period | 94.49 | min | C | 1440/15.24 | 2π√(a³/μ): identical |
| Circular speed at a | 7.616 | km/s | C | √(μ/a) | vis-viva at T-0 osculating state 7.616 (ch02) |
| Mean / min / max geocentric distance, 24 h | 6873.39 / 6863.63 / 6880.12 | km | C | SGP4 10 s steps | mean − Keplerian a = 1.46 km; mean − Brouwer a = 4.50 km |
| Altitude, simulator convention (WGS-84 f on 6371 km a), mean / min / max | 512.9 / 503.0 / 530.1 | km | C | ch01_baseline `ecef_to_sim_lla` | orbit.yaml comment 513 (503–530): reproduced |
| Altitude, WGS-84 geodetic, mean / min / max | 505.8 / 495.9 / 523.0 | km | C | ch01_baseline | series baseline 505.8 km (D3); astropy height at T-0 agrees to 1 mm (ch02) |
| Altitude above 6371 km sphere, mean / min / max | 502.4 / 492.6 / 509.1 | km | C | ch01_baseline | — |
| Decomposition of 513 − (a − R_E) = 19.21 km | 7.14 + 10.51 + 1.46 (+0.11 rounding) | km | C | ch01_problems p2 | mean WGS-84 radius under the track 6367.6 km (c2o_core `mean_ground_track_radius`) gives 10.53 km |
| Surface radius change equator → 82.6° | 21.03 | km | C | ch01_baseline | WGS-84 a − r(82.6°) |
| Geodetic height range over 24 h | 27.13 | km | C | ch01_baseline | — |
| Δv capability at Isp 196 / 208 / 220 s | 63.03 / 66.88 / 70.74 | m/s | C | rocket equation, prop.yaml masses | prop.yaml 66.9; NUMBER_LOG 63.0–70.7 |
| Δv capability, blowdown integrated | 65.79 | m/s | C | 00_baseline_check h2 | prop.yaml 65.8; lies inside the bounds |
| Total impulse at 208 s | 815.9 | N s | C | m_p Isp g₀ | — |
| Total firing time | 4055 | s | C | 00_baseline_check | 816 N s / 4055 s = 0.20 N mean thrust, between 0.33 and 0.14 N |
| End pressure | 9.33 | bar | C | isothermal blowdown | prop.yaml 9.33 |
| Ullage at BOL | 237.4 | cm³ | C | 560 − 400/1.240 | prop.yaml 237 |
| Thrust at EOL | 0.140 | N | C | 0.33 × 9.33/22 | prop.yaml 0.14 |
| Δv linearised, I g₀ m_p / m̄ | 66.88 | m/s | C | ch01_baseline | equals rocket equation to 0.01 % (mass ratio near 1) |
| Speed change r = 6891.1 vs a = 6871.9 km | 0.14 | % | C | ch01_baseline | NUMBERS consistency item 3 |
| S5-DR-01: NRLMSIS 2.1 global-mean scale height 480–540 km, F10.7 = 140 | 64.69 | km | C | ch03_density | — |
| S5-DR-01: density ratio ρ(505.8 km)/ρ(513 km) | 1.118 | – | C | exp(7.24/64.69) | NRLMSIS evaluated at both heights: 1.118 |
| S5-DR-01: drag make-up at WGS-84 mean altitude | 8.45 | m/s per yr | C | 7.556 × 1.118 | — |
| S5-DR-01: extra 2-yr requirement with 5 % and 10 % | 2.07 | m/s | C | 2 × 7.556 × 0.118 × 1.05 × 1.10 | compare margins +1.6 / +2.7 m/s (NUMBERS H5a) |
| P1.1: a, T, a − R_E for n = 15.06 | 6926.57 / 95.62 / 548.44 | km / min / km | C | ch01_problems | — |
| P1.7: Δv with 0.500 kg at 196 / 208 / 220 s | 78.46 / 83.27 / 88.07 | m/s | C | ch01_problems | — |
| P1.8: 1 m/s burn time BOL / EOL | 37.6 / 85.7 | s | C | m Δv / F | — |
| O1 positions and budget lines (Table 1.2) | as prop.yaml | m/s | CFG | NUMBERS H3a–H5a | reproduced by 00_baseline_check |

<!-- from analysis/NUMBERS_ch02.md -->
### S5 Chapter 2 — numbers

Run 2026-12-01: `python3 -I ch02_frames_time.py`, `ch02_osculating_vs_mean.py`, `ch02_problems.py`.
Library: `ch02_astro.py` (self-test: elements round trip 2.1 × 10⁻¹² km). Optional cross-check: astropy (installed
7.x, IERS auto-download off). Time-scale constants: TAI − UTC = 37 s (IERS Bulletin C 72, Leap_Second.dat, fetched
2026-12-01), TT − TAI = 32.184 s, GPS = TAI − 19 s.

| Quantity | Value | Unit | Script | Independent check |
|---|---|---|---|---|
| JD (UTC) / MJD at T-0 | 2461273.0 / 61272.5 | d | ch02_frames_time | — |
| GMST82 at T-0 (UT1 = UTC) | 148.838 | deg | ch02_astro.gmst82 | right ascension of r (120.018°) minus longitude (−28.821°) = 148.839° |
| r_TEME at T-0 | (−3439.350, 5952.881, −16.363) | km | SGP4 | |r| 6875.041 km |
| v_TEME at T-0 | (0.84320, 0.49740, 7.55297) | km/s | SGP4 | |v| 7.61615 = vis-viva with osculating a (P2.8) |
| r_ECEF at T-0 | (6023.440, −3314.225, −16.363) | km | GMST82 rotation | astropy TEME→ITRS: 12.5 m difference (polar motion, UT1−UTC) |
| Earth-relative speed | 7.6967 | km/s | ch02_frames_time | — |
| Geodetic lat / lon / h WGS-84 | −0.1372 / −28.821 / 496.904 | deg / deg / km | ecef_to_geodetic | astropy: −0.1373°, 496.904 km |
| h, simulator convention / 6371 km sphere | 504.041 / 504.041 | km | ch02_frames_time | differ from WGS-84 by 7.137 km at the equator (R_E − 6371) |
| Osculating a, e, i, Ω, ω, u at T-0 | 6878.351, 0.0012908, 97.3849, 120.0000, 68.04, 359.862 | km, –, deg… | rv2coe | coe2rv round trip 2 × 10⁻¹² km |
| Equinoctial h, k, p, q, λ | −0.000181, −0.001278, 0.98551, −0.56899, 120.00° | – | rv2equinoctial | λ = M + ω + Ω = 291.96 + 68.04 + 120.00 = 480.00 ≡ 120.00° |
| TEME x axis vs GCRS x axis at T-0 | 0.372 | deg | astropy | general precession 2000→2026 ≈ 0.37° |
| TAI / TT / GPS at T-0 | 12:00:37 / 12:01:09.184 / 12:00:18 | UTC date | ch02_frames_time | definitions |
| GPS week / mod 1024 / seconds of week | 2432 / 384 / 388 818 | – | ch02_frames_time | 388 818 s = 4.5 d + 18 s: Thursday 12:00:18 GPS; 2026-08-20 is a Thursday |
| Along-track error for 18 s / 64.184 s | 137.1 / 488.8 | km | 18 × 7.616, 64.184 × 7.616 | — |
| Earth rotation in 1 s at equator / 0.9 s | 465.1 / 418.6 | m | ω_E R_E | — |
| Time error for 20 m (X3) | 2.63 | ms | 20 / 7616 | — |
| 12 ppm clock drift per day / along-track equivalent | 1.037 s / 7.90 km | – | ch02_frames_time | series baseline 1.04 s/day |
| Osculating a, one orbit: min / max / mean / half-range | 6859.44 / 6878.35 / 6868.890 / 9.458 | km | ch02_osculating_vs_mean | closed-form half-amplitude 3/2 J₂ R²/a sin²i = 9.459 km; mean − Brouwer a = 6 m |
| Osculating e, one orbit: min / max / mean | 0.00061 / 0.00301 / 0.00148 | – | ch02_osculating_vs_mean | — |
| RK4 relative energy error, 1 day, h = 10/30/60/120 s | 4.4e-10 / 1.07e-7 / 3.43e-6 / 1.10e-4 | – | ch02_osculating_vs_mean | ratio per doubling 32.0, 32.1 |
| Error in a after 1 day at 60 s | 24 | m | 3.43e-6 × 6878 km | along-track growth 3π δa ≈ 226 m per orbit |
| DOP853 two-body energy drift, 10 orbits | 2.8e-13 | – | ch03_forces self-test | — |
| P2.1 elements | a 7037.95 km, e 0.005393, i 82.405°, Ω 0, ω 0, ν 0 | | ch02_problems | — |
| P2.2 circular polar | v 7.6127 km/s, i 90°, q = 1 | | ch02_problems | — |
| P2.5 sphere − WGS-84 at equator / pole; sim − WGS-84 at pole | +7.14 / −14.25; +7.11 | km | ch02_problems | — |
| P2.6 RK4 step for 1e-9 | 11.8 | s | ch02_problems | — |
| P2.7 TLE elements as Keplerian vs SGP4 at epoch | 15.17 (R 3.13, S −14.84, W 0.003) | km | ch02_problems | — |
| P2.8 vis-viva / circular speed at T-0 radius | 7.61615 / 7.61432 | km/s | ch02_problems | equals SGP4 speed |

<!-- from analysis/NUMBERS_ch03.md -->
### S5 Chapter 3 — numbers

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

<!-- from analysis/NUMBERS_ch04.md -->
### S5 Chapter 4 — numbers

Run 2026-12-01, in this order: `ch04_sso.py` (≈3 min), `ch04_third_body_inclination.py` (reads ch04_sso.json),
`ch04_frozen.py` (≈4 min), `ch04_beta_eclipse.py`, `ch04_rgt_search.py`, `ch04_injection.py` (reads ch04_sso,
ch03_j2_rates, ch04_third_body_inclination), `ch04_coverage.py`, `ch04_problems.py`.
`[ASSUMPTION: rideshare injection dispersion ±0.1° inclination, ±10 km altitude (3σ); V2 to replace with the
reference launcher's user-guide values]`. Sentinel-2 values from [S2-MISSION].

| Quantity | Value | Unit | Script | Independent check |
|---|---|---|---|---|
| i_SSO first order, a = R_E + 513 / Keplerian a / Brouwer a | 97.451 / 97.378 / 97.367 | deg | ch04_sso | c2o_core VALIDATION.md §3: 97.451 for a = R_eq + 513 km and 97.367 with the Brouwer a (identical); its 97.411 uses a = 6367.6 + 513 km, treating 513 km as WGS-84 geodetic, which ch01_baseline shows it is not (see CHANGES_ch01) |
| i_SSO SGP4 secular / Cowell J₂–J₄ | 97.3910 / 97.3905 | deg | ch04_sso | orbit.yaml 97.391 (WGS-72) / 97.390 (WGS-84) |
| Cowell node rates at 97.30 / 97.50° | 0.97364 / 1.00017 | °/day | ch04_sso | slope 0.1327 °/day/deg ≈ SGP4 0.1326 |
| Sentinel-2 i_SSO first order at 786 km | 98.544 | deg | ch04_sso | published 98.62 |
| i_SSO at 200 / 1200 km; max SSO altitude | 96.33 / 100.42; 5974 | deg; km | ch04_injection | — |
| Node rate (SGP4) at 98.0 / 97.45 / 97.39° | 1.06638 / 0.99348 / 0.98552 | °/day | ch04_sso | — |
| LTAN drift at 98.0 / 97.45 / 97.39° | +117.9 / +11.44 / −0.186 | min/yr | (Ω̇ − Ω̇☉) × 1461 | orbit.yaml: ~2 h/yr, +0.38 h in 2 yr, −22 s in 2 yr |
| LTAN drift per 0.01° / 0.1° of i | 1.94 / 19.38 | min/yr | ch04_sso | — |
| LTAN at T-0 (mean Sun) | 10.078 | h | c2o_core ltan_from_raan | O1 NUMBER_LOG 10:01 with apparent Sun (equation of time ≈ 3.5 min) |
| di/dt, zonal only / + Sun / + Sun + Moon (Cowell 60 d) | −2.8e-9 / −1.0565e-4 / −1.3835e-4 | °/day | ch04_sso | analytic Sun 60 d −1.0491e-4 (0.7 %); Moon −2.52e-5 vs −3.27e-5 |
| di/dt annual estimate (Sun 1 yr + Moon 60 d) | −0.0465 | °/yr | ch04_third_body_inclination | Cowell 60 d −0.0505 °/yr |
| LTAN error from third-body drift, 1 / 2 yr (annual estimate) | −4.50 / −18.02 | min | ½ ∂Ω̇/∂i di/dt t² | Cowell rate: −4.90 / −19.58 |
| Inclination bias centring the drift / remaining max LTAN error | +0.0465 / 4.50 | deg / min | ch04_third_body_inclination | — |
| Plane change for 2-yr drift (0.093°) | 12.36 | m/s | 2v sin(Δi/2) | — |
| β range over first year (days from T-0) | −31.18 (344) to −20.76 (94) | deg | ch04_beta_eclipse (c2o_core) | O1 NUMBER_LOG −31.2 to −20.8 |
| Eclipse, cylindrical / conical umbra | 33.71–34.93 / 33.54–34.78 | min | c2o_core eclipse_duration, r = a | NUMBER_LOG 33.2–35.2 (SGP4 orbit, varying height); c2o_core numerical fraction 0.35672, 0.36968 = analytic |
| β* (no-eclipse limit) | 68.15 | deg | c2o_core beta_star | — |
| LTAN 09:40: β / eclipse | −35.93 to −25.21 / 32.70–34.33 | deg / min | ch04_beta_eclipse | — |
| LTAN 10:30: β / eclipse | −24.09 to −13.94 / 34.46–35.26 | deg / min | ch04_beta_eclipse | — |
| LTAN 06:00: β / max eclipse / days with eclipse | −89.83 to −59.17 / 22.42 / 27.7 % (30 Oct–10 Feb) | deg / min / – | ch04_beta_eclipse | — |
| Nodal revs per day (SGP4) | 15.2302 | rev/day | ch04_rgt_search | coverage sim: 15.233 ascending crossings/day over 30 d |
| Nodal / anomalistic / Keplerian period | 94.549 / 94.488 / 94.488 | min | ch04_rgt_search | — |
| Adjacent track spacing at equator | 2631.3 | km | 2πR_E/ν | — |
| J₂ model bias vs SGP4 at EOSAT-1 | 0.0101 | rev/day | ch04_rgt_search | applied to trial orbits |
| Nearest RGT 198/13: Δa / Δv / grid | −0.19 / 0.10 / 202.4 | km / m/s / km | ch04_rgt_search | Hohmann vs v Δa/2a agree to < 0.1 % |
| Other RGTs (Table 4.3) | see ch04_rgt_search.json | | | — |
| Track offset after 13 d | −18.7 | km | ch04_rgt_search | coverage gaps 4 + 9 = 13 d |
| Manual's 5-day claim: revolutions / offset | 76.151 / 397.6 | – / km | ch04_rgt_search | — |
| Drag da/dt (design) / dν/da | −37.44 m/day / −0.003315 rev/day per km | | ch04_rgt_search | 2.47 m per orbit × 15.24 = 37.6 m/day (r convention differs) |
| Grid drift 10 d / 30 d; days to 2 km | 16.3 / 147.0; 3.5 | km; day | ch04_rgt_search | — |
| Sentinel-2 altitude from 143/10 (J₂ model) / grid | 786.12 / 280.2 | km | ch04_rgt_search | published 786 km |
| Frozen e (Keplerian / Brouwer a) | 0.0010766 / 0.0010771 | – | ch04_frozen | Cowell centre 0.0010802, SGP4 0.0010815 |
| e-vector circle radius, Cowell / SGP4 | 0.000120 / 0.000122 | – | ch04_frozen | TLE e 0.00012 |
| Circulation period, Cowell / SGP4 | 102.36 / 102.40 | day | ch04_frozen | J₂ perigee period 102.3 d |
| Orbit-mean e range | 0.00096–0.00120 | – | ch04_frozen | — |
| a e_f / a e_TLE | 7.40 / 0.82 | km | ch04_frozen, ch04_injection | — |
| Δv to remove the off-frozen e / per 1e-4 | 0.457 / 0.381 | m/s | v Δe / 2 | — |
| Plane change 0.01 / 0.05 / 0.1° | 1.33 / 6.65 / 13.29 | m/s | 2v sin(Δi/2) | — |
| Altitude bias cancelling 0.01 / 0.05 / 0.1° | 2.64 / 13.19 / 26.38 km; 1.46 / 7.31 / 14.62 m/s | | ch04_injection | — |
| LTAN drift per 10 km altitude / Δv 10 km | −7.35 min/yr / 5.54 m/s | | ch04_injection | Hohmann 5.535 m/s |
| SMA/LTAN line 3.0 m/s: Δa / equivalent Δi | 5.41 km / 0.0205° | | ch04_injection | — |
| Plane change bought by 66.9 m/s | 0.503 | deg | ch04_injection | — |
| Inclination window for ±15 min over 2 yr (third body included) | +0.008 to +0.085 | deg above 97.39 | ch04_injection (grid 0.0005°) | centred on the +0.046 bias |
| Coverage, 273 km swath: Gulf Stream 3-d window mean (min) | 0.39 (0.32) | – | ch04_coverage | long-run estimate 0.38 |
| Coverage tables (Table 4.4) | see ch04_coverage.json | | | — |
| Daily fraction at 35° | 0.127 | – | w ν /(2πR cos φ) | — |
| Mean revisit at 45°, 20 km / 273 km swath | 92.9 / 6.8 | day | ch04_coverage | — |
| P4.3 one-day repeats 15 / 16 rev | 561.0 / 268.1 | km | ch04_problems | — |
| P4.5 Sentinel-2 frozen e | 0.00103 | – | ch04_problems | — |

<!-- from analysis/NUMBERS_ch05.md -->
### S5 Chapter 5 — numbers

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

<!-- from analysis/NUMBERS_ch06.md -->
### S5 Chapter 6 — numbers

Run 2026-12-01, `python3 -I`. Sources of published values: [GPS-SPS-PS] Tables 3.4-1/3.4-2 (read 2026-12-01).

| Quantity | Value | Unit | Label | Script (item) | Inputs | Independent check |
|---|---|---|---|---|---|---|
| SIS URE 1σ (all AOD global 7.0 m 95 %) | 3.57 | m | C | ch06_gps_error_budget.py G1 | Gaussian, ÷1.96 | zero AOD 1.94 m, any AOD 4.95 m (ch06_problems.py T) |
| Ionosphere / multipath / receiver noise | 1.0 / 0.5 / 0.8 | m | A | G1 | stated assumptions | – |
| UERE (RSS) | 3.83 | m | C | G1 | – | – |
| Iono delay per TECU at L1 / 2025 / 2200 MHz | 0.1624 / 0.0983 / 0.0833 | m | C | G2 | 40.3 TEC/f² | dimensional check |
| PDOP over one orbit, 0° mask: min / median / max; in view | 1.12 / 1.52 / 2.41; 7–11 (median 9) | – | C | G3 | Walker 24/6/1 i 55°, a 26 559.7 km [A]; SGP4 EOSAT-1 | – |
| PDOP 10° mask: median / max; in view | 2.06 / 10.53; 4–10 | – | C | G3 | – | worst-case ratio 4.37 |
| Per-axis σ budget vs simulator at PDOP 1.8 / 1.2 / 1.52 | 3.98 vs 9.0 / 2.65 vs 6.0 / 3.37 vs 7.62 | m | C | G4 | UERE×PDOP/√3; sim 5 m×PDOP | ratio 2.26 |
| Tone ambiguity 100 / 500 kHz / 20 kHz | 1499 / 300 / 7490 | m | C | G5, P6.3 | c/(2f) | – |
| Passes in 48 h; per day; per station | 103; 51.5; 13.0/11.0/10.5/9.0/8.0 | – | C | ch06_tracking_geometry.py T1 | sim OrbitPropagator.contact_windows, 10 s | O1 NUMBER_LOG identical |
| Mean pass duration | 7.49 | min | C | T1 | – | O1 7.5 min |
| Range samples per day at 10 s | 2313 | – | C | T2 | X2 | Ch 7 numerical/WGS-84 model 2297 |
| Time in contact; longest / median gap | 0.231; 78.5 / 33.8 min | – | C | T3 | – | O1 79 min / 33 min (window edges) |
| Min |sub-satellite lat| in contact; fraction > 50° | 45.3°; 0.982 | – | C | T4 | – | – |
| Slant range in contact; max range rate | 514–2153 km; 7.08 km/s | – | C | T5 | – | O1 Ch 9 7.1 km/s, 2100 km |
| Round trip at 2153 km; motion | 14.4 ms; 109 m | – | C | ch06_problems.py T | – | – |
| Doppler one-way 2200 MHz / two-way 2025 MHz at 7.08 km/s | 52.0 / 95.6 | kHz | C | P6.4 | – | O1 Ch 9 ±52 kHz |
| 1 ppm oscillator → range-rate error | 299.8 | m/s | C | P6.4 | – | – |
| Ionosphere 20 TECU, 10° el.: mapping; one-way 2025/2200; two-way range | 2.79; 5.48 / 4.64 m; 5.06 m | – | C | P6.5 | thin shell 350 km | – |
| PDOP zenith + 3 at 30° / 0° | 2.67 / 1.63 (TDOP 1.53 / 0.58, GDOP 3.07 / 1.73) | – | C | P6.2 | – | – |
| Clock 12 ppm over 60 s / 1 orbit / 1 day | 0.72 / 68.03 / 1036.80 ms (5 / 517 / 7885 m) | – | C | P6.7 | baseline 12 ppm | – |

<!-- from analysis/NUMBERS_ch07.md -->
### S5 Chapter 7 — numbers

Run 2026-12-01, `python3 -I`. Force model `ch07_odlib.py`: two-body + J2–J4 (WGS-84), drag with co-rotating
exponential atmosphere, ρ 6.45e-13 at 505.8 km mean WGS-84 geodetic altitude, H 63.8 km, B 77.9 × 1/k.
Truth for GPS cases: SGP4 of orbit.yaml TLE (simulator orbit). Noise: simulator GPS model (5 m × PDOP, PDOP 1.2+N(0,0.3)).

| Quantity | Value | Unit | Label | Script (item) | Independent check |
|---|---|---|---|---|---|
| Acceleration vs gradient of J2–J4 potential | ≤ 5.0e-9 | m/s² | C | ch07_problems.py T | – |
| STM variational vs finite-difference, 1 h | 4.38e-9 (relative) | – | C | ch07_batch_gps.py B6 | – |
| 6 h batch: fixes, iterations, post-fit RMS xyz, normalised RMS | 2701, 3, 6.71/7.57/7.28 m, 1.202 | – | C | B1 | – |
| Formal 1σ RIC epoch (3D) | 0.08/0.34/0.15 (0.38) | m | C | B2 | – |
| Actual error RIC epoch (3D) | −6.82/1.71/−0.51 (7.04) | m | C | B2 | ratio 18.5; B7 WGS-72 constants 5.26 m, nRMS 1.106 |
| Formal / actual 3D at arc end | 0.39 / 5.80 | m | C | B2 | – |
| Formal velocity 1σ RIC epoch | 0.36/0.08/0.17 | mm/s | C | B2 | – |
| Drag scale k (6 h) | 0.032 ± 0.008 (B 2465) | – | C | B3 | ch08_bstar.py ratio 25.8 |
| Prediction +24 h actual RIC vs formal | −8.0/−28.7/−9.9 vs 0.4/28.6/0.1 | m | C | B8 | overlap-type test |
| Prediction +72 h actual in-track vs formal | −195.0 vs 220.6 | m | C | B8 | – |
| Actual velocity error RIC at arc end | −3.32/13.31/−0.89 | mm/s | C | B8 | – |
| With 3 m Gauss–Markov [A]: nRMS, actual 3D, k | 1.282, 8.38 m, 0.106 ± 0.008 | – | C | B4 | – |
| 2 h / 12 h arcs: formal 3D epoch, actual 3D, k | 0.75 / 0.27 m; 8.22 / 7.16 m; 0.454±0.163 / 0.038±0.001 | – | C | B5 | – |
| EKF NEES bounds, M = 25 | 4.72–7.43 | – | C | ch07_ekf_gps.py K2 | scipy chi2 |
| EKF σ_a 5e-7/5e-6/8e-6/1.5e-5/5e-5: mean NEES | 1472.37/9.09/5.04/3.50/3.16 | – | C | K2 | truth A: numerical with drag |
| fraction inside bounds | 0/0/0.73/0/0 | – | C | K2 | – |
| mean NIS | 4.60/3.00/2.99/2.98/2.97 | – | C | K3 | expected 3 |
| position RMS per axis | 4.11/0.61/0.53/0.54/0.71 | m | C | K2 | – |
| along-track RMS | 6.60/0.68/0.62/0.64/0.69 | m | C | K2 | lag rule 8.13 / 0.81 / – / – / 0.08 m (K5) |
| Unmodelled drag a_u | 2.39e-7 | m/s² | C | K5 | baseline H3 2.39e-7 |
| K1 single run σ_a 5e-7: formal / actual RMS RIC | 0.16/0.43/0.22 vs 2.69/6.88/0.21 | m | C | K1 | – |
| SGP4 truth σ_a 5e-7 / 5e-5: NEES | 182270 / 304 | – | C | K4 | – |
| SGP4 truth σ_a 5e-5: actual vs formal RIC | 2.99/3.89/0.72 vs 0.88/0.77/0.72 | m | C | K4 | – |
| Covariance analysis, stations 1–5: passes/day; ranges; consider 3D end; along +24 h; with density (B 77.9 / 21.3) | see Table 7.3 (13.0…51.5; 606…2297; 10.9…3.9 m; 76.8…42.5 m; 542…538 m / 1964…1963 m) | – | C | ch07_covariance.py V1–V2 | density terms from ch05 E2 |
| Range-only 1 day: ranges; formal 3D; consider RIC (3D); k | 2297; 1.2 m; 3.3/1.8/1.1 (3.9) m; 1.304 ± 0.007 | – | C | ch07_range_only.py R1–R2 | truth k 1.3 |
| MC RMS RIC (3D), 5 runs | 4.1/1.1/1.3 (4.5) | m | C | R3 | consider 3.9 m |
| +24 h consider along-track; actual (run 1) | 42.5 / 27.3 | m | C | R4 | – |
| Range-only 3 days: ranges; formal; consider (3D); MC RMS (3D), 3 runs | 6742; 0.7 m; 2.1/1.8/1.0 (2.9) m; 2.6/2.4/1.0 (3.6) m | – | C | R1–R3 | – |
| Burn true Δv RIC; estimated; 1σ | 7.20/824.47/0 ; 6.93/824.47/0.39 ; 0.52/0.12/0.24 | mm/s | C | ch07_burn_calibration.py C1 | – |
| Scale factor; misalignment | 0.9700 ± 0.0001; 0.48 ± 0.04° | – | C | C2 | truth 0.97, 0.5° [A] |
| Δa vis-viva / Gauss / OD | 1481.0 / 1480.6 / 1481.0 | m | C | C3 | – |
| Along-track σ as fraction of burn | 0.015 | % | C | ch07_problems.py T | – |
| 13.3 mm/s / 850 mm/s | 1.6 | % | C | ch07_problems.py T | – |
| Problems P7.2–P7.9 | see chapter | – | C | ch07_problems.py | – |

<!-- from analysis/NUMBERS_ch08.md -->
### S5 Chapter 8 — numbers

Run 2026-12-01, `python3 -I`; sgp4 2.27; simulator propagator imported from `sim/packages/smo-common`.

| Quantity | Value | Unit | Label | Script (item) | Independent check |
|---|---|---|---|---|---|
| TLE ndot/2; B* | 1.00e-6 rev/day²; 1.000e-5 ER⁻¹ | – | CFG | ch08_bstar.py S1 | – |
| B from B*; C_D A/m; drag area at 12.378 kg | 7848 kg/m²; 1.274e-4 m²/kg; 7.2 cm² | – | C | S2 | ρ0 0.15696615 kg/m²/ER |
| SGP4 mean-a decay; implied by ndot/2 | −1.453; −0.601 | m/day | C | S3 | same order |
| Configuration decay; ratio | −37.49; 25.8 | m/day; – | C | S4 | GPS batch k 0.032 → 31 |
| Equivalent B*; its decay; implied B | 2.5803e-4 ER⁻¹; −37.69 m/day; 304.2 kg/m² | – | C | S5 | run with scaled B* |
| SGP4 (TLE) − SGP4 (equiv. B*) along-track day 1/3/7 | −2.592 / −23.293 / −126.968 | km | C | S6 | ¾ n Δȧ t² 2.6 / 23.3 / 126.8 (n from the TLE; review 2026-12-03, was 126.3 with n at R_E + 513 km) |
| Two-year decay SGP4 / configuration | 1.06 / 27.4 | km | C | ch08_problems.py T | – |
| Day-1 fit numerical→SGP4 RMS xyz; max | 4.2/6.39/6.79; 18.9 | m | C | ch08_sgp4_vs_numerical.py N1 | – |
| No drag: along-track day 1/3/7; max radial / cross | 18 / 644 / 4404 m; 10 / 49 m | – | C | N2 | – |
| Configured drag: along-track day 1/3/7; max radial | 2.745 / 24.137 / 130.648 km; 1660 m | – | C | N2 | analytic 126.8 km (ratio 1.030) |
| Osculating a over one orbit min/max/mean; Brouwer a; Kepler a | 6859.45/6878.35/6868.94; 6868.88; 6871.93 | km | C | ch08_problems.py P8.3 | orbit.yaml 6868.9 |
| apply_delta_v 0.85 m/s: residual; a before/after; Δa | 0.050 mm, 0.0001 mm/s; 6871.9289/6873.4553 km; 1526.4 m | – | C | ch08_tle_fit.py F1 | 2aΔv/v 1533.9 m (−0.49 %) |
| New elset vs numerical post-burn, +1 orbit/+6 h/+24 h along | −81.8 / −336 / −1137.3 | m | C | F2 | old elset vs unburned −126.9/−509.2/−1795.7 |
| Old − new elset at +24 h along; time | 216.0 km; 28.4 s | – | C | F3 | 3πΔa rule 219.2 km; O1 34 s/(m/s) → 28.9 s |
| Post-burn TLE a, T | 6873.45 km, 94.520 min | – | C | P8.1 | – |
| B* for B 77.9 | 1.0075e-3 | ER⁻¹ | C | P8.2 | – |
| OPM: duration at 0.33 N; Δm at 220 s | 31.9 s; 4.88 g | – | C | P8.6 | – |
| Alpha-5 E1234/J0042; 270000/339999 | 141234/180042; T0000/Z9999 | – | C | P8.7 | TraCSS-Spec-004 range to 339 999 |
| OEM along-track 1σ +24/+72 h, B 77.9 | 553 / 4959 | m | C | ch08_write_oem.py O1 | ch05 E2 536 m (density term) |
| radial / cross 1σ +24/+72 h | 10/25; 1/3 | m | C | O1 | – |
| OEM with B 21.3: along +24/+72 h | 2025 / 18204 | m | C | O2 | – |
| Radial floor mistake: along +24 h | 2072 | m | C | O4 | – |
| OEM size | 4321 lines, 73 covariance blocks | – | C | O3 | – |
| X3 72 h margin | 0.8 | % | C | ch08_problems.py T | – |
| float32 spacing at 6900 km / 7.6 km/s; epoch rounding | 0.500 m / 0.488 mm/s; 0.160 m / 0.114 mm/s | – | C | ch08_problems.py T | IEEE-754 |
| Drift bound per day; 2 s timing | 63 m; 15.2 km | – | C | ch08_problems.py T | – |

<!-- from analysis/NUMBERS_ch09.md -->
### NUMBERS — Chapter 9

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/09_manoeuvre_design.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 9-1 | Circular speed at r = R_E + 513 km | 7605.4 | m/s | C | `ch09_impulsive.py` → `v_circ_m_s` | prop.yaml radius convention | vis-viva; NUMBERS H4a uses the same v |
| 9-2 | Mean motion at r | 1.1037e-03 | rad/s | C | `ch09_impulsive.py` → `n_rad_s` | as 9-1 | 2π/n vs TLE period: differs 0.14 % (text_checks/v_ratio) |
| 9-3 | Δv to raise a by 1 km, linear | 0.5518 | m/s | C | `ch09_impulsive.py` → `raise_1km/dv_linear_m_s` | r, μ | exact Hohmann 0.5518 (9-4) and single burn 0.5517 |
| 9-4 | Δv, exact Hohmann total, 1 km | 0.55177 | m/s | C | `ch09_impulsive.py` → `raise_1km/dv_hohmann_total_m_s` | vis-viva | agrees with 9-3 to 1e-4 relative |
| 9-5 | Burn time 1 km, BOL, constant thrust | 20.7 | s | C | `ch09_impulsive.py` → `burn_time_1km/t_bol_const_s` | 12.40 kg, 0.33 N | blowdown integration 20.8 s |
| 9-6 | Burn time 1 km, EOL, constant thrust | 47.3 | s | C | `ch09_impulsive.py` → `burn_time_1km/t_eol_const_s` | 12.0 kg, 0.140 N | ratio 2.28 = 2.358 × 12.0/12.4 |
| 9-7 | Planner 0.85 m/s burn duration, BOL blowdown | 32.2 | s | C | `ch09_impulsive.py` → `planner_085/t_bol_blowdown_s` | activity_types.yaml 0.85 m/s | constant-thrust 31.9 s |
| 9-8 | Δa from 0.85 m/s burn | 1540 | m | C | `ch09_impulsive.py` → `planner_085/da_m` | 2rΔv/v | — |
| 9-9 | Δv for 0.05° inclination change | 6.637 | m/s | C | `ch09_impulsive.py` → `inc_005/dv_m_s` | 2v sin(Δi/2) | small angle vΔi identical to 6 figures |
| 9-10 | Fraction of 66.9 m/s capability | 0.099 | – | C | `ch09_impulsive.py` → `inc_005/fraction_of_66p9` | H2a | — |
| 9-11 | LTAN drift from 0.05° inclination error | 9.69 | min/yr | C | `ch09_impulsive.py` → `inc_005/ltan_drift_min_per_year` | ∂Ω̇/∂i = −Ω̇ tan i | scaled to 0.61° gives 118 min/yr, matching orbit.yaml's ~2 h/yr for 98.0° |
| 9-12 | Combined 1 km + 0.05° burn | 6.66 | m/s | C | `ch09_impulsive.py` → `combined/dv_combined_m_s` | law of cosines | < separate 7.19 m/s |
| 9-13 | Disposal burn 513→390 km perigee | 34.32 | m/s | C | `ch09_impulsive.py` → `disposal/dv_m_s` | vis-viva | H4a; linear 33.94 m/s (1.1 % low) |
| 9-14 | Apsidal rate, 513 × 390 km orbit | -3.60 | °/day | C | `ch09_impulsive.py` → `disposal_orbit/omega_dot_deg_day` | J₂ secular formula | sign check: 5cos²i−1 < 0 for i = 97.39° |
| 9-15 | Edelbaum coplanar 513→390 km circular | 68.8 | m/s | C | `ch09_impulsive.py` → `edelbaum/dv_coplanar_m_s` | |v1−v2| | energy derivation; equals Hohmann total for 1 km (0.55177 m/s) |
| 9-16 | FEEP spiral duration | 28.2 | days | C | `ch09_impulsive.py` → `edelbaum/t_continuous_days` | 350 µN, 12.4 kg [ENPULSION-NANO] | dimensional |
| 9-17 | FEEP propellant | 0.0347 | kg | C | `ch09_impulsive.py` → `edelbaum/propellant_kg` | Isp 2500 s | — |
| 9-18 | Loss in a, 32.2 s burn, inertial, integrated | 0.0053 | % | C | `ch09_finite_burn.py` → `arc_table/0/loss_a_inertial_num_pct` | 0.33 N, 220 s, 12.4 kg | closed form 0.0053 %; prop.yaml 0.005 % |
| 9-19 | Loss in a, 32.2 s burn, tracking | 1.2e-06 | % | C | `ch09_finite_burn.py` → `arc_table/0/loss_a_tracking_num_pct` | as 9-18 | analytic zero |
| 9-20 | Disposal burn 1 duration | 329.1 | s | C | `ch09_finite_burn.py` → `disposal_burns/0/t_s` | m_p 0.255 kg start | prop.yaml 320–480 s |
| 9-21 | Disposal burn 6 duration | 449.5 | s | C | `ch09_finite_burn.py` → `disposal_burns/5/t_s` | blowdown | prop.yaml 320–480 s |
| 9-22 | Propellant left after disposal | 0.0436 | kg | C | `ch09_finite_burn.py` → `disposal_burns/5/m_p_after_kg` | blowdown | prop.yaml 0.044 kg; ch10_budget 0.0434 |
| 9-23 | Perigee-lowering loss, longest disposal burn, integrated | 0.51 | % | C | `ch09_finite_burn.py` → `disposal_arc/loss_num_pct` | 449.5 s tracking | closed form 0.51 % |
| 9-24 | Out-of-plane Δv per disposal part (3σ) | 0.0499 | m/s | C | `ch09_execution_error.py` → `misalignment/dvN_3sigma_per_part_m_s` | 0.5° 3σ [X4] | — |
| 9-25 | Out-of-plane Δv, six parts, RSS (3σ) | 0.122 | m/s | C | `ch09_execution_error.py` → `misalignment/dvN_total_rss_m_s` | independent burns | Monte Carlo 200 000 sets: 0.122 m/s |
| 9-26 | Impulse bit BOL | 2.66 | mm/s | C | `ch09_execution_error.py` → `impulse_bit/dv_bol_mm_s` | 0.10 s [X4] | ECAPS-1N ≤ 70 mN s |
| 9-27 | Thrust-scale calibration, 1σ | 0.46 | % | C | `ch09_execution_error.py` → `calibration/sigma_scale_pct` | σ_a 5 m [ASSUMPTION] | dimensional |
| 9-28 | Offset torque BOL | 1.65 | mN m | C | `ch09_execution_error.py` → `offset_torque_mNm` | 5 mm, 0.33 N | prop.yaml 1.65 |

Assumptions: `[ASSUMPTION: 5 % uncalibrated thrust error]`; `[ASSUMPTION: σ_a = 5 m per OD solution, to be replaced by Ch 7]`;
`[ASSUMPTION: misalignment modelled as 2-D Gaussian, per-axis σ = 0.5°/3]`. Problem answers: `ch09_problems_out.json`.
Text values (Table 9.1 sensitivities, 132.7 m/s per degree, 118 min/yr, 4.0 W h preheat, 0.18 m/s disposal arc loss): `ch09_impulsive_out.json` → `text_checks`.

<!-- from analysis/NUMBERS_ch10.md -->
### NUMBERS — Chapter 10

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/10_dv_budgets_station_keeping.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 10-1 | Drag make-up per year, design case | 7.557 | m/s/yr | C | `ch10_budget.py` → `drag_rate_m_s_per_yr` | ρ 6.45e-13, B 77.9, v | H3a numerical integration 7.557 |
| 10-2 | Drag acceleration | 2.395e-07 | m/s² | C | `ch10_budget.py` → `aD_m_s2` | as 10-1 | prop.yaml 2.40e-7 |
| 10-3 | Deterministic subtotal | 55.53 | m/s | C | `ch10_budget.py` → `subtotal` | prop.yaml lines | prop.yaml 55.5 |
| 10-4 | Total required | 64.14 | m/s | C | `ch10_budget.py` → `total` | ×1.05×1.10 | H5a / prop.yaml 64.1 |
| 10-5 | Capability, mean Isp | 66.88 | m/s | C | `ch10_budget.py` → `cap_mean_isp` | 208 s | H2a |
| 10-6 | Capability, blowdown | 65.79 | m/s | C | `ch10_budget.py` → `cap_blowdown` | integrated | H2b 65.8 |
| 10-7 | Capability, blowdown to 5 g floor | 64.99 | m/s | C | `ch10_budget.py` → `cap_blowdown_5g_floor` | prop_min_g 5 | hand check 196 g0 ln(12.005/12) = 0.80 |
| 10-8 | Margin, mean / blowdown / floor | 2.74 | m/s | C | `ch10_budget.py` → `margin_mean` | — | see also margin_bd 1.64, margin_floor 0.84 |
| 10-9 | Active-phase propellant (with margins) | 0.145 | kg | C | `ch10_budget.py` → `propellant_check/active_used_kg` | 24.50 m/s | prop.yaml 0.145 kg |
| 10-10 | Disposal propellant | 0.211 | kg | C | `ch10_budget.py` → `propellant_check/disposal_used_kg` | 34.32 m/s | prop.yaml 0.211 kg |
| 10-11 | Left after disposal margins | 0.0103 | kg | C | `ch10_budget.py` → `propellant_check/left_after_disposal_margins_kg` | — | prop.yaml 0.011 kg |
| 10-12 | Decay rate, design case | -37.5 | m/day | C | `ch10_deadband.py` → `adot_m_per_day` | −ρva/B | 13.7 km/yr |
| 10-13 | ±1 km deadband cycle | 53.3 | days | C | `ch10_deadband.py` → `alt_pm1000m/cycle_days` | constant decay in band | Σ corrections = drag line 15.11 |
| 10-14 | ±1 km correction | 1.104 | m/s | C | `ch10_deadband.py` → `alt_pm1000m/dv_per_correction_m_s` | vΔa/2a | — |
| 10-15 | Ground-track ±2 km, Δa0 | 185 | m | C | `ch10_deadband.py` → `gt_pm2000m/da0_m` | k = 1.5 R_E ω_E / a | parabola evaluated: peak 2000.0 m |
| 10-16 | Ground-track ±2 km cycle | 9.88 | days | C | `ch10_deadband.py` → `gt_pm2000m/cycle_days` | — | 74 cycles × 0.204 = 15.11 m/s |
| 10-17 | LTAN drift, 2 yr free decay | 20.0 | min | C | `ch10_deadband.py` → `ltan_free_decay_2yr_min` | (7/2)Ω̇/a | dimensional |
| 10-18 | SMA change per 1 min/yr LTAN | 1367 | m | C | `ch10_deadband.py` → `sma_for_1min_per_yr_m` | — | — |
| 10-19 | Break-even drag, blowdown | 8.27 | m/s/yr | C | `ch10_sensitivity.py` → `breakeven_blowdown/drag_per_yr_max` | other lines held | k_max 1.094 |
| 10-20 | Orbit-mean area, Sun-tracking wings | 0.2647 | m² | C | `ch10_sensitivity.py` → `A_track_mean_m2` | geometry.yaml; 2/π | Ch 5 quadrature (ch05_projected_area.py) |
| 10-21 | B with tracking wings (wet) | 21.3 | kg/m² | C | `ch10_sensitivity.py` → `B/tracking_wet` | C_D 2.2 [A] | ch05_lifetime B_geo 21.29 |
| 10-22 | Drag make-up, tracking wings | 27.65 | m/s/yr | C | `ch10_sensitivity.py` → `drag_per_yr/tracking_wet` | — | NUMBERS consistency item 1: 27.6 |
| 10-23 | Lifetime scaled, tracking, solar min | 3.88 | yr | C | `ch10_sensitivity.py` → `lifetime_scaled_yr/tracking_wet/solar_min` | 14.2 × B/77.9 | Ch 5 integration 3.87 yr |
| 10-24 | Tumbling area (no shadowing) | 0.214 | m² | C | `ch10_sensitivity.py` → `A_tumble_m2` | S/4 + A_w/2 | limiting case: upper bound |
| 10-25 | Option B total | 110.56 | m/s | C | `ch10_sensitivity.py` → `options_total/B_tracking_maintain_with_disposal` | — | — |
| 10-26 | Option D margin, blowdown | -0.86 | m/s | C | `ch10_sensitivity.py` → `options_margin_bd/D_body_only_feathered_with_disposal` | B 68.1 | — |
| 10-27 | Feathered/tracking power ratio | 0.507 | – | E | `ch10_sensitivity.py` → `power_ratio_feathered_vs_tracking` | (1/π)/(1−0.372) | indicative; S3 owns |
| 10-28 | Drag make-up, F10.7 = 200, B 77.9 | 15.86 | m/s/yr | C | `ch10_sensitivity.py` → `f107_cases/200/drag_per_yr_B77p9` | ρ from ch05 NRLMSIS 2.1 | scales linearly with ρ |

Assumptions: `[ASSUMPTION: C_D = 2.2]`; `[ASSUMPTION: constant density inside a 2 km band (3.2 % change ignored)]`;
`[ASSUMPTION: lifetime ∝ B for a fixed density profile — exact for circular orbit-averaged decay]`;
`[ASSUMPTION: tumbling area ignores self-shadowing]`. Problem answers and text values: `ch10_problems_out.json`.

<!-- from analysis/NUMBERS_ch11.md -->
### NUMBERS — Chapter 11

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/11_conjunction_assessment.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 11-1 | Δv for 500 m one orbit ahead | 29.4 | mm/s | C | `ch11_cam_sizing.py` → `dv_500m_1orbit_mm_s` | T 5669.3 s | two-body integration 500.008 m (H6a) |
| 11-2 | Separation after 1 orbit, two-body + J₂ | 498.17 | m | C | `ch11_cam_sizing.py` → `check_1orbit_J2/total_m` | 29.4 mm/s | −0.37 % vs CW |
| 11-3 | Burn time 29.4 mm/s BOL | 1.10 | s | C | `ch11_cam_sizing.py` → `burn_time_bol_s` | 12.4 kg, 0.33 N | — |
| 11-4 | Radial offset half orbit, integrated | 106.10 | m | C | `ch11_cam_sizing.py` → `check_halforbit_2body/radial_m` | 29.4 mm/s | CW 4Δv/n = 106.10 m |
| 11-5 | Δv for 350 m radial at half orbit | 97.0 | mm/s | C | `ch11_cam_sizing.py` → `dv_350m_radial_halforbit_mm_s` | n | — |
| 11-6 | Relative speed, synthetic CDM | 14313 | m/s | C | `ch11_pc.py` → `v_rel_m_s` | φ 140° | 2v sin(φ/2) |
| 11-7 | Encounter-plane σ, major | 86.8 | m | C | `ch11_pc.py` → `sigma_major_m` | Table 11.1 | — |
| 11-8 | Encounter-plane σ, minor | 22.4 | m | C | `ch11_pc.py` → `sigma_minor_m` | Table 11.1 | — |
| 11-9 | Pc, synthetic CDM (quadrature) | 2.446e-04 | – | C | `ch11_pc.py` → `pc_quad` | HBR 1.0 m [A] | small-HBR 2.447e-4; Monte Carlo 2.46e-4 ± 0.08e-4 |
| 11-10 | Isotropic benchmark, quadrature | 9.13582e-06 | – | C | `ch11_pc.py` → `circ_check/quad` | d 200, σ 150 | series 9.13582e-6 |
| 11-11 | Max Pc over covariance scale | 1.839e-03 | – | C | `ch11_pc.py` → `dilution/pc_max` | scale 0.23 | — |
| 11-12 | CAM Δv to 3e-6, 0.5 orbit (retrograde) | 17.0 | mm/s | C | `ch11_pc.py` → `cam_to_3e-6/0.5/dv_mm_s` | CW + Pc | bisection; Pc after = 3.0e-6 |
| 11-13 | CAM Δv to 3e-6, 1 orbit | 41.0 | mm/s | C | `ch11_pc.py` → `cam_to_3e-6/1.0/dv_mm_s` | — | ∝ 1/t beyond 1 orbit |
| 11-14 | Pc after 29.4 mm/s at 1 orbit | 2.23e-05 | – | C | `ch11_pc.py` → `cam_to_3e-6/1.0/pc_after_29mm` | — | reduction ×11 |
| 11-15 | Commit before TCA, worst, 1-orbit lead | 5.85 | h | C | `ch11_commitment_point.py` → `worst/commit_before_TCA_1orbit_h` | gaps, activity, eclipse, 1 h screening [A] | inspection of chain |
| 11-16 | Commit before TCA, typical, 1-orbit lead | 3.59 | h | C | `ch11_commitment_point.py` → `typical/commit_before_TCA_1orbit_h` | median gap | — |
| 11-17 | EOSAT-1 half-diagonal (HBR basis) | 0.564 | m | C | `ch11_problems.py` → `text_hbr_halfdiag_m` | geometry.yaml | X5 0.56 → 0.6 m |

Assumptions: the CDM of Table 11.1 is synthetic; `[ASSUMPTION: secondary HBR 0.4 m]`; `[ASSUMPTION: screening turnaround 1 h]`;
covariance held fixed through the manoeuvre (execution error shown to add ≤ 35 m along-track, `text_uncal_alongtrack_1orbit_m`).
CARA SDK test cases not run in this pass (planned for Appendix C). Problem answers and text values: `ch11_problems_out.json`.

<!-- from analysis/NUMBERS_ch12.md -->
### NUMBERS — Chapter 12

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/12_propulsion_fundamentals.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 12-1 | Capability, BOL Isp | 70.7 | m/s | C | `ch12_rocket_eq.py` → `dv_bol` | 220 s | H2a bounds |
| 12-2 | Capability, mean Isp | 66.88 | m/s | C | `ch12_rocket_eq.py` → `dv_mean` | 208 s | H2a |
| 12-3 | Capability, EOL Isp | 63.0 | m/s | C | `ch12_rocket_eq.py` → `dv_eol` | 196 s | H2a bounds |
| 12-4 | Total impulse, mean Isp | 816 | N s | C | `ch12_rocket_eq.py` → `I_total_mean_Ns` | 0.400 kg | H2c |
| 12-5 | Total impulse, blowdown integrated | 803 | N s | C | `ch12_rocket_eq.py` → `I_total_blowdown_Ns` | blowdown | mass-averaged Isp 204.6 s explains 65.8 vs 66.9 |
| 12-6 | Firing time, blowdown | 4055 | s | C | `ch12_rocket_eq.py` → `t_fire_blowdown_s` | — | H2c 4055 |
| 12-7 | Small-Δv form error, dry mass | 1.66 | % | C | `ch12_rocket_eq.py` → `approx_err_pct/md` | — | second-order expansion |
| 12-8 | Small-Δv form error, mean mass | -0.009 | % | C | `ch12_rocket_eq.py` → `approx_err_pct/mmid` | — | — |
| 12-9 | Mass flow BOL | 0.153 | g/s | C | `ch12_rocket_eq.py` → `mdot_bol_g_s` | F/(Isp g0) | — |
| 12-10 | ρIsp LMP-103S (N s/L, low end) | 2480 | N s/L | C | `ch12_rocket_eq.py` → `rho_isp_lmp_Ns_per_L/low` | 1240 kg/m³ | ECAPS-1N 2480–2815 N s/L |
| 12-11 | Δv from BGT-X5 total impulse on 12.4 kg | 46.0 | m/s | C | `ch12_rocket_eq.py` → `units_dv/Busek BGT-X5/dv_m_s` | 565 N s, 222.5 s | I/m = 45.6 m/s |
| 12-12 | C_F ideal, ε 100, γ 1.20 | 1.952 | – | C | `ch12_nozzle.py` → `cases/1.2/CF_vac_ideal` | [ECAPS-1N] ε; γ [A] | momentum+pressure route identical |
| 12-13 | C_F, ε→∞, γ 1.20 | 2.247 | – | C | `ch12_nozzle.py` → `cases/1.2/CF_eps_inf` | — | limit of closed form |
| 12-14 | Effective c* from 231 s, γ 1.20 | 1180 | m/s | C | `ch12_nozzle.py` → `cases/1.2/cstar_from_isp231` | — | — |
| 12-15 | Illustrative ideal Isp | 258 | s | A | `ch12_nozzle.py` → `illustrative_ideal/isp_ideal_s` | Tc 1900 K, M 21.5, γ 1.22 [A] | dimensional |
| 12-16 | Divergence factor 15° | 0.983 | – | C | `ch12_nozzle.py` → `lambda_15deg` | (1+cos α)/2 | — |
| 12-17 | Throat diameter estimate | 0.38 | mm | E | `ch12_nozzle.py` → `eosat1_throat/dt_mm` | p_c 15 bar [A] | — |
| 12-18 | Throat Reynolds number | 8511 | – | E | `ch12_nozzle.py` → `eosat1_throat/Re_throat` | μ 6e-5 Pa s [A] | order of magnitude |
| 12-19 | Thrust-pressure exponent from ECAPS endpoints | 0.87 | – | E | `ch12_nozzle.py` → `thrust_scaling/exponent_ecaps_endpoints` | endpoint pairing [A] | — |

Assumptions: `[ASSUMPTION: γ 1.20–1.25]`, `[ASSUMPTION: Tc 1900 K, M 21.5 g/mol — illustrative, no source]`,
`[ASSUMPTION: p_c 15 bar at BOL]`, `[ASSUMPTION: μ 6e-5 Pa s]`, `[ASSUMPTION: R134a 1210 kg/m³, butane 580 kg/m³, water resistojet 150 s, butane 70 s — to verify against an open property database]`.
Problem answers and text values: `ch12_problems_out.json`.

<!-- from analysis/NUMBERS_ch13.md -->
### NUMBERS — Chapter 13

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/13_chemical_propulsion_systems.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`. Labels: **C** calculated, **E** estimated, **A** assumption, **CFG** configuration.
Constants as NUMBERS.md; R_u = 8.314462618 J/(mol K), M_N2 = 28.0134 g/mol, γ_N2 = 1.40.

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 13-1 | Propellant volume / initial ullage | 322.6 / 237.4 | cm³ | C | `ch13_blowdown.py` → B1 | prop.yaml | 560 − 322.6 |
| 13-2 | Blowdown ratio; end pressure (isothermal) | 2.36; 9.33 | –; bar | C | B1 | prop.yaml | prop.yaml 9.33; NUMBERS H2b |
| 13-3 | Tank volume from V_p B/(B−1) | 560.0 | cm³ | C | B1 | — | equals configured tank (formula check) |
| 13-4 | N₂ pressurant mass | 6.00 | g | C | B2 | 20 °C loading [A] | ideal gas |
| 13-5 | Gas stored energy PV/(γ−1), BOL and EOL | 1306 | J | C | B2 | — | PV constant in isothermal blowdown (identical by construction; App. B.5) |
| 13-6 | Capability, total impulse, firing time (blowdown) | 65.79; 803; 4055 | m/s; N s; s | C | B3 | 0.05 s steps | H2b/H2c; ch12 803 N s |
| 13-7 | Mean thrust; mass-averaged Isp | 0.198; 204.6 | N; s | C | B3 | — | 803/4055; ch12 204.6 |
| 13-8 | Adiabatic end pressure; gas temperature; thrust | 6.62; −65.2; 0.099 | bar; °C; N | C | B4 | γ 1.40 | hand: 22.0 × 0.424^1.4 = 6.62 |
| 13-9 | First disposal burn: propellant, time | 34.8; 329 | g; s | C | B4 | from 0.255 kg (ch10 propellant check) | ch09 first burn 329 s |
| 13-10 | First disposal burn end pressure iso / adiabatic; gas T; thrust dip | 13.65 / 13.24; 11.2; 3.0 | bar; °C; % | C | B4 | — | bounds |
| 13-11 | Gas thermal time constant (order of magnitude) | 113 | s | E | B6 | conduction-limited film [A] | order of magnitude only |
| 13-12 | Tank pressure −10…60 °C (Table 13.3) | 19.35…25.70 | bar | C/A | B5 | 20 °C loading [A], β_liq 5e-4 /K [A] | gas-only row = Charles's law |
| 13-13 | Temperature at 24 bar; pressure at 50 °C | 41.9; 24.76 | °C; bar | C/A | B5 | as 13-12 | bisection |
| 13-14 | Loading for 24 bar at 50 °C; thrust loss | 21.3; 3.1 | bar; % | C | B5 | as 13-12 | ratio |
| 13-15 | Preheat time / energy, module −10 / 10 / 25 °C | 21.6 / 17.9 / 15.5 min; 4.31 / 3.57 / 3.09 Wh | — | C | `ch13_interfaces.py` → I1 | tcs.yaml C 50 J/K, G 0.0417 W/K; 12 W; 180 °C; module T [A] | explicit time-stepping agrees to 0.1 s |
| 13-16 | Bed time constant; steady state (10 °C module) | 1199 s; 298 °C | — | C | I1 | — | C/G; T_m + P/G |
| 13-17 | Thermostat hold at 210 °C | 8.34 W (70 % duty) | — | C | I1 | G(210−10) | — |
| 13-18 | 20 min preheat energy; share of battery; valve energy 450 s | 4.0 Wh; 4 %; 0.25 Wh | — | C | I2 | eps.yaml 100 Wh | — |
| 13-19 | Offset torque BOL / EOL | 1.65 / 0.70 | mN m | C | I3 | 5 mm | prop.yaml 1.65 |
| 13-20 | Wheel authority X/Y, Z | 36.7, 60 | mN m s | C | I3 | aocs.yaml 30 mN m s, 30° el. | aocs.yaml comment 0.037, 0.060 |
| 13-21 | Saturation time X/Y BOL / EOL | 22.3 / 52.5 | s | C | I3 | — | h/τ |
| 13-22 | Offset torque / magnetorquer torque | 34 | – | C | I3 | MTQ 4.8e-5 N m | — |
| 13-23 | Momentum: CAM, 1 km, 0.85 m/s, 5.72 m/s, 34.32 m/s | 1.8, 34.1, 52.7, 349, 2082 | mN m s | C | I3 | masses 12.40/12.21/12.13 kg | dimensional; App. B.8 |
| 13-24 | Max burn unbiased X/Y, Z; pre-biased X/Y | 0.59, 0.97; 1.19 | m/s | C | I4 | — | — |
| 13-25 | Offset for a 5.72 m/s burn; segments; dump per segment | 0.53 mm; 29; ≈ 2.9 h | — | C/E | I4 | dump scaled from aocs.yaml 0.020→0.001 N m s in 2857 s [E] | — |
| 13-26 | Trade Δv from rated impulse: baseline, MiPS, BGT-X5, NANO R3 | 65.8, 20.7, 46.0, 431 | m/s | C | I5 | datasheets | ch12 Problem 6 (independent script) identical |
| 13-27 | Units needed for 64.14 m/s; time for 5.72 m/s at rated thrust | 0.98, 2.9, 1.39, 0.15; 211, 6978, 140, 199 383 s | — | C | I5 | — | — |

Assumptions: `[ASSUMPTION: 22.0 bar set at 20 °C]`, `[ASSUMPTION: LMP-103S volumetric expansion 5e-4 /K]`, `[ASSUMPTION: module
temperatures −10/10/25 °C]`, `[ASSUMPTION: conduction-limited ullage film coefficient]`, `[ASSUMPTION: slosh pendulum length 0.5 × equivalent
sphere radius]`. Problem answers: `ch13_problems_out.json`.

<!-- from analysis/NUMBERS_ch14.md -->
### NUMBERS — Chapter 14

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/14_electric_propulsion.md`, from `ch14_ep_sizing.py` and `ch14_problems.py`, run 2026-12-01.
Constants: q, u, ε₀ CODATA 2018; g₀ exact. Labels as NUMBERS_ch13.

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 14-1 | NANO R3 jet power; total efficiency; thrust/power | 4.29 W; 9.5 %; 7.8 mN/kW | — | C | E1 | 350 µN, 2500 s, 45 W [A within 30–50 W] | dimensional |
| 14-2 | F/P at 1500 s, η 0.6; Isp at 75 mN/kW, η 0.6 | 81.6 mN/kW; 1632 s | — | C | E1 | — | [SST-SOA-4] < 75 mN/kW consistent |
| 14-3 | Jet power of EOSAT-1 chemical thruster at BOL | 356 | W | C | E1 | 0.33 N, 220 s | — |
| 14-4 | v and Isp at 1 kV: Xe⁺, I⁺, In⁺ | 38.3, 39.0, 41.0 km/s; 3909, 3976, 4180 s | — | C | E2 | ion masses | dimensional |
| 14-5 | Child–Langmuir thrust density at 10⁶ V/m | 7.87 | N/m² | C | E2 | (8/9)ε₀E² | independent of ion mass (identity) |
| 14-6 | Equivalent voltage for 2500 s, In⁺ | 358 | V | C | E2 | — | lower bound (see text) |
| 14-7 | Electrothermal v_max: N₂ 300/1000 K, H₂O 600/1000 K | 789/1513, 1494/2000 m/s (80.5/154, 152/204 s) | — | C | E3 | γ [A] | ch12 water resistojet 150 s [A] reproduced |
| 14-8 | What-if dry mass; indium for 5300 N s | 12.13 kg; 0.216 kg | — | C | E4 | prop.yaml 1.15 kg module; datasheet 1.28 kg | — |
| 14-9 | Budget 64.14 m/s: indium, impulse, firing, energy, calendar | 32.3 g, 791 N s, 26.2 d, 28.2 kWh, 72.2 d | — | C | E4 | duty 36.2 % = 16.3/45 [A] | I/F = 2.26e6 s |
| 14-10 | Disposal 34.32 m/s: same | 17.3 g, 423 N s, 14.0 d, 15.1 kWh, 38.7 d | — | C | E4 | — | — |
| 14-11 | Drag 1 yr 7.56 m/s: same | 3.8 g, 93 N s, 3.1 d, 3.3 kWh, 8.5 d | — | C | E4 | — | — |
| 14-12 | CAM 29.4 mm/s: thrust time, energy, arc | 17.3 min, 13.0 Wh, 66° | — | C | E4 | — | — |
| 14-13 | Acceleration with NANO R3 | 2.83e-5 | m/s² | C | E4 | — | — |
| 14-14 | Equivalent circular altitude; spiral Δv; firing; calendar (min scaling) | 442.7 km; 39.1 m/s; 16.0 d; 44.1 d | — | C | E5 | ch05 exponential model, B 77.9 | mean scaling 442.8 km, 39.06 m/s (same) |
| 14-15 | Spiral Δv to circular 390 km | 68.8 | m/s | C | E5 | — | ch09 9-15 68.8 |
| 14-16 | Numerical spiral check: applied vs Δv_c; rel. error; Δa | 86.400 vs 86.39999663 m/s; −3.9e-8; −153.9 km | — | C | E6 | 1e-4 m/s² [A], 10 d, DOP853 rtol 1e-11 | analytic identity (App. B.6) |
| 14-17 | Optimum v_e, 30 d (α 0.05 kg/W, η 0.5) | 7200 m/s (734 s) | — | C/A | E7 | α, η [A] | equal masses at optimum |

Assumptions: `[ASSUMPTION: 45 W NANO R3 input]`, `[ASSUMPTION: propulsion uses only the 16.3 W orbit-average surplus; charge efficiency ignored]`,
`[ASSUMPTION: α 0.05 kg/W, η 0.5]`, `[ASSUMPTION: γ values in Table 14.1]`, `[ASSUMPTION: iodine 4.93 g/cm³, xenon storage 1.6 g/cm³,
indium melting point ≈ 157 °C — handbook values]`. Problem answers: `ch14_problems_out.json`.

<!-- from analysis/NUMBERS_ch15.md -->
### NUMBERS — Chapter 15

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/15_end_of_life_disposal.md`, from `ch15_disposal.py`, `ch15_disposal_scan.py`,
`ch15_sail_sizing.py` and `ch15_problems.py`, run 2026-12-01. Density: `ch05_lifetime.py` exponential table (configuration
method) and the NRLMSIS 2.1 global-mean table and solar-cycle model of `design/packages/spacecdf-common` (MIT). End of active
phase 2028.63 (orbit.yaml epoch + 2 yr). Stop altitude 120 km (eccentric integrator) or 150 km (circular, sail cases).

| # | Quantity | Value | Unit | Label | Script → key | Independent check |
|---|---|---|---|---|---|---|
| 15-1 | Disposal Δv 513 → 390 km; per burn; linearised | 34.32; 5.720; 33.94 | m/s | C | `ch15_disposal.py` → D1 | H4a; 1.1 % linearisation error |
| 15-2 | Direct re-entry Δv (perigee 50 km) | 133.4 | m/s | C | D1 | vis-viva |
| 15-3 | Residual life 513×390 / natural 513: exp mean | 1.46 / 4.96 | yr | C | D2 | prop.yaml 1.5 / 5.0; ch05 1.46 / 4.95 |
| 15-4 | same, exp 0.35× | 4.18 / 14.16 | yr | C | D2 | prop.yaml 4.2 / 14.2; ch05 4.17 / 14.15 |
| 15-5 | same, NRLMSIS F10.7 140 | 1.68 / 5.45 | yr | C | D2 | ch05 5.45 (natural) |
| 15-6 | same, NRLMSIS cycle nominal / weak from 2028.63 | 4.94 / 8.62; 5.20 / 15.04 | yr | C | D2 | — |
| 15-7 | same, NRLMSIS F10.7 70 sustained | 6.59 / 29.25 | yr | C | D2 | ch05 29.23 natural; prop.yaml 7.2 (not reproduced) |
| 15-8 | Perigee / Δv for 5 yr: exp min; F140; F70; cycle nominal; weak | 405.7/29.90; 502.4/2.93; 371.6/39.51; 392.1/33.74; 385.2/35.68 | km / m/s | C | D3 | prop.yaml 405 km/30.1 m/s (exp min); 360 km/42.8 m/s (F70, not reproduced) |
| 15-9 | Extra Δv for weak cycle; with margins | 1.36; 1.57 | m/s | C | D3 − D1; × 1.155 | — |
| 15-10 | Partial disposal (Table 15.4) | see table | km, yr | C | D4 | k = 6 gives 390.0 km |
| 15-11 | Per-burn success for P ≥ 0.9, R_p 1/0.98/0.95/0.92 | 0.98259/0.98591/0.99103/0.99634 | – | C | D5 | (0.9/R_p)^(1/6) |
| 15-12 | P with p_b 0.995, R_p 0.95 | 0.922 | – | A/C | D5 | — |
| 15-13 | Pressurant after depletion | 1306 J; 0.933 MPa | — | C | D6 | ch13 13-5 |
| 15-14 | Natural lifetime with geometric B (from ch05) | 1.35 / 3.87 / 3.30 / 7.99 | yr | C | D7 | ch05 L5 |
| 15-15 | Disposal scan (Figure 15.1) | see JSON | — | C | `ch15_disposal_scan.py` | 390 km column equals D2 |
| 15-16 | Sail what-if: lifetimes (Table 15.5) | see table | yr | C | `ch15_sail_sizing.py` → S1 | lifetime ∝ B: 79.5/5.20 = 15.3 = 5.055/0.331 |
| 15-17 | Sail area for 5 yr (factor 0.5): weak cycle, F70, exp min | 0.50, 0.70, 0.26 | m² | C | S2 | Figure 15.2 crosses 5 yr there |
| 15-18 | CanX-7: observed; f0.38 690/700/710; f0.5 690/700/710 | 4.92; 4.76/4.91/5.04; 4.39/4.57/4.73 | yr | C | S4 | f0.38 calibrated on CanX-7 (reproduction); f0.5 independent, 4–11 % short |
| 15-19 | F10.7 at CanX-7 deployment; at 2019.9 | 82.1; 66 | sfu | C | S4 | spacecdf-common model |

Assumptions: `[ASSUMPTION: platform reliability 1.0/0.98/0.95/0.92 and per-burn success 0.995, illustrative; D4 owns]`,
`[ASSUMPTION: sail effective-area factors 0.38 (calibrated), 0.5 (random tumbling plate), 1.0]`, `[ASSUMPTION: C_D 2.2]`.
Problem answers: `ch15_problems_out.json`.

<!-- from analysis/NUMBERS_ch16.md -->
### NUMBERS — Chapter 16

*Former baseline (LMP-103S module) unless re-listed in the iodine section above; the scripts now carry these values from FORMER_MONOPROP.*

Every computed number in `chapters/16_propulsion_verification_safety.md`, from `ch16_pressure_levels.py`,
`ch16_verification_matrix.py` and `ch16_problems.py`, run 2026-12-01. Factors from ECSS-E-ST-32-02C Rev.2 Table 4-1 (unmanned),
read 2026-12-01 (see `SOURCES_ch16.md`).

| # | Quantity | Value | Unit | Label | Script → key | Independent check |
|---|---|---|---|---|---|---|
| 16-1 | Tank stored energy; pressure; PV classification | 1306 J; 2.2 MPa; yes (pressure criterion) | — | C | P1 | thresholds 19 310 J, 0.69 MPa |
| 16-2 | Proof / burst, tank, MDP 22.0 / 24.0 / 24.76 bar | 27.5/33.0; 30.0/36.0; 30.9/37.1 | bar | C | P2 | j_proof = (1 + 1.5)/2 = 1.25 |
| 16-3 | Proof / burst, lines < 38 mm | 33.0/88.0; 36.0/96.0; 37.1/99.0 | bar | C | P2 | — |
| 16-4 | Proof / burst, other components | 33.0/55.0; 36.0/60.0; 37.1/61.9 | bar | C | P2 | — |
| 16-5 | Proof at 22 bar vs hot-case pressure | 11 % above 24.76 bar | — | C | 27.5/24.76 | — |
| 16-6 | N₂ allowance 1 %/3 yr: mass, volume, rate; He equivalent | 0.060 g, 48 scc, 5.1e-7 scc/s; 1.3e-6 scc/s (1.4e-6 mbar L/s) | — | C/A | P3 | √(28.01/4.003) = 2.65 |
| 16-7 | Liquid allowance 1 %/3 yr | 4.0 g; 4.2e-5 mg/s | — | C/A | P5 | — |
| 16-8 | Capability cost of 1 % propellant | ≈ 0.67 | m/s | C | P5 | — |
| 16-9 | Leak 2 mg/s: dP/dt, detect time, lost mass, time to empty (BOL) | 0.54 bar/h, 16.7 min, 2.0 g, 2.3 d | — | C/A | P4 | hand check in text |
| 16-10 | same after active phase | 0.24 bar/h, 37.3 min, 4.5 g, 1.5 d | — | C/A | P4 | — |
| 16-11 | 2 mg/s vs allowable liquid leak | ≈ 47 000 × | — | C | P4/P5 | — |
| 16-12 | Verification matrix: rows; method counts | 16; T 13, A 7, I 3, R 3 | — | C | `ch16_verification_matrix.py` | generated from prop.yaml |
| 16-13 | Inhibit probability, 3 vs 2 vs 1 (p 1e-3) | 1e-9, 1e-6, 1e-3 | – | A/C | `ch16_problems.py` → P4 | — |
| 16-14 | Water simulant mass; difference | 0.322 kg; 78 g | — | C | P5 | 322.58 cm³ × 0.998 |
| 16-15 | Stuck-open latch 20 mg/s, time to empty from 0.255 kg | 3.5 | h | C | P6 | — |
| 16-16 | Seat leak 1e-4 mg/s over 2 yr; Δv cost | 6.3 g; 1.04 m/s | — | C | P3 | — |

Assumptions: `[ASSUMPTION: MDP = MEOP at the hot-case tank temperature (no regulator); to confirm against ECSS-E-ST-32 definitions]`,
`[ASSUMPTION: 1 % pressurant and propellant leak allocations over 3 years]`, `[ASSUMPTION: molecular-flow leak scaling]`,
`[ASSUMPTION: transducer noise 0.05 bar 1σ]`, `[ASSUMPTION: inhibit failure probability 1e-3, illustrative]`.
