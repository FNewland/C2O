# Appendix F — Design-review findings register

The analysis in this volume exposed fourteen problems in the EOSAT-1 baseline. Each is presented in its chapter as a design-review finding, with the observation, the analysis behind it, the consequence and the options, and none is "fixed" in the text: the configuration stays as frozen for this edition, and the decisions belong to the author and the owners named. This appendix collects them under their final identifiers, in the form `S5-DR-nn` of the series baseline, so that other volumes can cite them.

## F.1 Numbering

The chapters were drafted in parallel and first carried provisional numbers; the editorial review of 3 December 2026 replaced them with the final numbers throughout. Table F.1 keeps the mapping so that the drafting logs in `analysis/CHANGES_ch*.md` can still be read. Two provisional findings (Chapter 5's S5-DR-51 and Chapter 10's S5-DR-31) describe the same problem from the lifetime and the budget sides and are merged as S5-DR-04.

**Table F.1** — Provisional and final finding numbers.

| Final | Provisional | Chapter(s) |
|---|---|---|
| S5-DR-01 | S5-DR-01 | 1 (§1.4.1) |
| S5-DR-02 | S5-DR-02 | 4 (§4.1.3) |
| S5-DR-03 | S5-DR-03 | 4 (§4.4) |
| S5-DR-04 | S5-DR-51 and S5-DR-31 (merged) | 5 (§5.3.2), 10 (§10.5.2) |
| S5-DR-05 | S5-DR-61 | 6 (§6.2.4) |
| S5-DR-06 | S5-DR-81 | 8 (§8.1.2) |
| S5-DR-07 | S5-DR-82 | 8 (§8.6) |
| S5-DR-08 | S5-DR-32 | 10 (§10.5.3) |
| S5-DR-09 | S5-DR-33 | 11 (§11.5, Worked example 11.4) |
| S5-DR-10 | – | 13 (§13.6.3) |
| S5-DR-11 | – | 13 (§13.6.3), 16 (§16.2) |
| S5-DR-12 | – | 15 (§15.3.2) |
| S5-DR-13 | – | 15 (§15.5) |
| S5-DR-14 | – | 16 (§16.4.1) |

## F.2 Register

Severity is the editor's assessment for the review: **High**, the baseline does not meet a requirement or a planned operation cannot be flown; **Medium**, a margin is removed or a requirement is met only under favourable assumptions; **Low**, a model or tool limitation that affects training or analysis but not the flight design.

**Table F.2** — S5 design-review findings.

| ID | Finding | Key analysis | Options (recommended in bold where the chapter recommends one) | Owner | Severity |
|---|---|---|---|---|---|
| S5-DR-01 | The design density 6.45 × 10⁻¹³ kg/m³ is quoted at 513 km, the simulator-convention altitude; the WGS 84 mean altitude is 505.8 km | Density 1.118 × higher at 505.8 km (NRLMSIS 2.1 scale height 64.7 km); drag make-up 8.45 instead of 7.56 m/s per year; +2.1 m/s on the two-year requirement with margins, removing the +1.6 m/s blowdown margin | (a) restate density at the mean geodetic altitude and re-derive the drag line; (b) keep and record as a known optimism; (c) recover margin by a wing-feathering policy | Author, with D3 | Medium |
| S5-DR-02 | Solar and lunar gravity lower the inclination by 0.047–0.051° per year, so the LTAN drifts by −18 to −20 min over the two-year active phase; configuration and manual claim < 0.5 min, and the SGP4-based simulator cannot show it | Cowell 60 days −0.0505 °/yr; analytic Sun + Moon −0.0465 °/yr | **(a) accept and document, with (d) a third-body option in the simulator**; (b) +0.046° inclination bias at injection; (c) in-orbit correction, 12.4 m/s, not affordable | Author, P1, simulator | Medium |
| S5-DR-03 | EOSAT-1 cannot correct a rideshare inclination dispersion; ±0.1° drifts the LTAN ±19.4 min per year and the 3.0 m/s SMA/LTAN line offsets only 0.021° | `ch04_injection.py` | (a) injection requirement 0.008° to 0.085° above 97.39° for ±15 min LTAN over two years; (b) choose the slot on its dispersion; (c) relax the payload's LTAN tolerance; (d) larger SMA/LTAN line, not affordable | V2, P1 | Medium |
| S5-DR-04 | The configured drag area 0.070 m² (B 77.9 kg/m²) is below the bus ram face (0.0827 m²); with Sun-tracking wings the orbit-mean area is 0.265 m² (B 21.3 kg/m²) | Drag make-up 27.65 instead of 7.56 m/s per year; two-year requirement 110.6 m/s against 65.8 m/s; natural lifetime 1.35–3.87 years (exponential), 3.30 years (cycle forecast); break-even B 67.3–74.3 kg/m²; prediction accuracy X3 cannot be met (Chapter 7) | Chapter 5: (a) keep B with an attitude policy (not achievable: body face alone exceeds it); **(b) re-baseline B and re-plan the budget, with (c) feathering in eclipse**; (d) more propellant (no room). Chapter 10, Table 10.3: shorter maintenance then passive decay closes; wings edge-on closes on mean Isp only | Author (system), with S3, S4, D3, L2 | High |
| S5-DR-05 | The simulator's GPS errors are white and its PDOP is drawn at random, independent of geometry; noise is 2.26 × the open UERE budget | Ch 6, Ch 7 Gauss–Markov comparison | **(a) keep and teach**; (b) add Gauss–Markov signal-in-space error; (c) almanac-driven PDOP | Editor, S4, simulator | Low |
| S5-DR-06 | The TLE's B* = 1.0 × 10⁻⁵ ER⁻¹ is equivalent to B = 7848 kg/m²; SGP4 decays 1.45 m/day against the configuration's 37.49 m/day (×25.8) | `ch08_bstar.py` | (a) set B* to 2.58 × 10⁻⁴; (b) drag-decay term outside SGP4 with re-fit; (c) document | Author, simulator, O1 | Medium (training realism) |
| S5-DR-07 | The orbit uplink (`sim/tools/orbit_tools.py`) sends six float32 values with no epoch: 0.5 m / 0.49 mm/s quantisation (≤ 63 m/day drift) and 7.6 km per second of execution-time error | `ch08_problems.py` | (a) epoch and double precision; (b) uplink mean elements and run SGP4 on board; (c) time-tagged execution | S7, simulator | Medium |
| S5-DR-08 | The capability counts the 5 g below the arm-interlock floor | Capability 65.0 instead of 65.8 m/s; blowdown margin +0.84 instead of +1.64 m/s | Add an unusable-propellant line; or justify a lower floor | S5, with S7 | Medium |
| S5-DR-09 | O1's NOM-004 states that a collision-avoidance lead time of less than one orbit is ineffective; a half-orbit retrograde burn acting through its radial displacement needs 17.0 mm/s against 41.0 mm/s at one orbit for the synthetic CDM | `ch11_cam_sizing.py`; the 500 m rule gives only a ×11 Pc reduction for that geometry | State the minimum burn-to-TCA lead as half an orbit for radially designed burns, with the 180° yaw counted in the preparation time | O1, with S5 | Medium |
| S5-DR-10 | The 5 mm thrust offset puts more momentum into the wheels than they can store in any burn above about 0.6 m/s | $H = d\,m\,\Delta v$: 52.7 mN m s for the planner's 0.85 m/s burn and 349 mN m s per 5.72 m/s disposal burn, against 36.7 mN m s about X/Y; magnetorquer torque 1/34 of the offset torque; whole disposal 2.08 N m s | (a) offset ≤ 0.53 mm, measured and shimmed; (b) segment burns to ≤ 1.2 m/s with pre-biased wheels and dumps (about 29 segments for the disposal); (c) larger wheels, gimbal or torque-balanced thrusters | S5 with S4; O1 for NOM-013/014 | High |
| S5-DR-11 | MEOP is not defined; with 22.0 bar set at 20 °C, the tank reaches the 24 bar arm interlock at 41.9 °C and 24.76 bar at 50 °C | Gas law with liquid expansion (assumed 5 × 10⁻⁴ K⁻¹); proof and burst at MDP 22 bar would be 11 % below the hot-case levels | (a) MEOP at the maximum predicted tank temperature and arm interlock above it; (b) load at 21.3 bar; (c) hold the tank below 40 °C | S5 with S2 | Medium |
| S5-DR-12 | The 390 km disposal perigee has no margin against the solar-cycle forecast | NRLMSIS 2.1 with NOAA cycle 25 + cycle 26 from 2028.63: 4.94 years (nominal), 5.20 years (weak); 385.2 km and 35.68 m/s needed for the weak case (+1.36 m/s, +1.57 m/s with margins) | (a) lower to 385 km and raise the reserve policy to 39.3 m/s; (b) declare model and scenario and re-run at end of the active phase; (c) time the disposal for solar maximum | S5, with L1 and O1 | Medium |
| S5-DR-13 | The blowdown tank cannot be passivated as designed: no gas-side vent, and the (assumed) diaphragm traps the pressurant at 9.33 bar and 1306 J after depletion, above the 0.69 MPa pressure-vessel threshold | Isothermal blowdown keeps $PV$ constant; [IADC-2025, §5.2.1] requires passivation | (a) gas-side vent valve with its own inhibit; (b) surface-tension PMD so the gas vents through the thruster; (c) justify the residual (6.8 % of the energy threshold, LBB tank) | S5, with L2 and L1 | Medium |
| S5-DR-14 | The two latch valves are parallel branches, so they count as one inhibit; branch A is open at power-on in the simulator, leaving two hardware inhibits (EPS line switch, FCV) against the three [CDS-14.1, §2.1.4] requires | Schematic and `prop_basic` | **(a) launch with both latches closed and open branch A in LEOP; show independence of the EPS switch, latch drivers and FCV driver**; (b) dedicated inhibit switch tied to the deployment switches; (c) both | S5, with V2 and O1 | High |

*[Sources: the chapters named in Table F.1 and their scripts in `analysis/`; provisional numbers in `analysis/CHANGES_ch01.md` to `CHANGES_ch12.md`]*

## F.3 Interactions between findings

The findings are not independent, and a review should take them together.

- **Drag (S5-DR-01, S5-DR-04, S5-DR-06).** Three findings concern the same physical quantity, the drag acceleration, from three sides: the altitude at which the design density is quoted, the area, and the simulator's B*. A single ruling on EOSAT-1's drag model (density altitude, area, attitude policy) should settle all three, and with them the X3 prediction requirement (Chapter 7) and the drag line of the budget.
- **Budget margin (S5-DR-01, S5-DR-08, S5-DR-12).** Each of these alone consumes most or all of the +1.6 m/s blowdown margin; together they leave the budget negative even with the configured drag area.
- **Disposal (S5-DR-04, S5-DR-10, S5-DR-12, S5-DR-13).** The disposal as designed is threatened from four directions: it may be unnecessary or very different if the drag area is geometric, it cannot be flown in six burns because of the thrust-offset momentum, its lifetime margin depends on the solar model, and it ends with an unpassivated tank. The disposal plan and its licence analysis should be revisited once S5-DR-04 is ruled.
- **Verification (S5-DR-10, S5-DR-11, S5-DR-13, S5-DR-14).** Four rows of the verification matrix (Table 16.3: PR-05, PR-11, PR-12, PR-16) cannot close until these findings are dispositioned.
- **LTAN (S5-DR-02, S5-DR-03).** Third-body drift and injection dispersion add; the injection window of S5-DR-03 already includes the drift of S5-DR-02.

## F.4 Observations for other owners

The chapters also recorded observations that concern other documents (the simulator, its manual, other volumes) more than the EOSAT-1 design, and that should reach their owners. They are listed here so that they are not lost; none changes a number in this volume.

**Table F.3** — Observations for other owners.

| Observation | Chapter | For |
|---|---|---|
| `tools/c2o_core` treats 513 km as a WGS 84 mean geodetic altitude (a = 6880.6 km); the simulator's 513 km is 7.1 km above the WGS 84 mean | 1 | c2o_core maintainer |
| `manual/07_orbit_ops.md` quotes a = 6873.7 km, a third value beside 6871.9 (Kepler) and 6868.9 km (Brouwer) | 1 | simulator manual |
| `mission.yaml` labels the CUC epoch "J2000.0 = 2000-01-01T12:00:00 UTC"; J2000.0 is 12:00:00 TT, 64.184 s earlier in UTC | 2 | S6, S7 |
| Manual §2.2 says the ground track repeats about every 5 days; after 5 days it is 398 km from its start, and the orbit is close to a 13-day repeat | 4 | simulator manual |
| The planner's `revisit_days` (3–10 days) are minimum spacings, never the binding limit with a 273 km swath | 4 | P1, planner |
| The eccentricity vector is near-frozen (e_f = 0.00108); worth recording in `orbit.yaml` | 4 | simulator |
| `prop.yaml`'s NRLMSIS cross-checks (4.7 years at F10.7 140, 33 years sustained F10.7 70, 7.2 years for the disposal orbit) are not reproduced (5.45, 29.2, 6.59 years); the configuration should state its averaging, Ap and stop altitude | 5, 15 | simulator configuration |
| The simulator's post-fix PDOP is 1.2 ± 0.3 (σ ≈ 6 m), against the initial 1.8 (9 m) | 6 | simulator |
| The six disposal burns (329–450 s) exceed the 300 s default burn watchdog; `PROP_SET_LIMITS` is needed before each, and the adiabatic thrust sag can lengthen them by a few per cent | 9, 13 | O1 NOM-014 |
| The disposal orbit's apsidal drift (−3.60°/day) means each burn must be retimed to the current apogee | 9 | O1 NOM-014 |
| The configured 20-minute preheat is shorter than the 21.6 minutes needed from a −10 °C module; procedures should arm when the bed reads 180 °C | 13 | O1 NOM-013, planner |
| TraCSS-Spec-004's wording on OMM is "not recommended for assessing mutual physical or electromagnetic interference"; SOURCES.md's paraphrase could be tightened | 6 | editor |
