# Appendix D — EOSAT-1 flight dynamics and propulsion data sheet

Every EOSAT-1 value the volume uses, with its source: a configuration file under `sim/configs/eosat1/` (CFG), the series baseline (`books/kit/EOSAT1_SERIES_BASELINE.md`, SB), an extension of this volume (`EOSAT1_EXTENSIONS.md`, X), or a computed number with its NUMBERS identifier (H-numbers in `NUMBERS.md`, others in the per-chapter tables merged into `NUMBERS.md` from `analysis/NUMBERS_chNN.md`). Values marked with a finding are subject to that design-review finding (Appendix F).

## D.1 Orbit

**Table D.1** — Orbit.

| Quantity | Value | Source |
|---|---|---|
| TLE line 1 | `1 99001U 26001A   26232.50000000  .00000100  00000-0  10000-4 0  9994` | CFG `orbit.yaml` |
| TLE line 2 | `2 99001  97.3900 120.0000 0001200  90.0000 270.0000 15.24000000 00016` | CFG `orbit.yaml` |
| Epoch (T-0) | 2026-08-20T12:00:00Z | CFG `orbit.yaml` t0_epoch |
| Mean motion | 15.24 rev/day | CFG TLE |
| Period | 94.49 min (5669 s) | H1b |
| Semi-major axis, Kepler / Brouwer | 6871.93 / 6868.9 km | H1a; `orbit.yaml` comment |
| Altitude, configuration convention | 513 km ($r = R_E$ + 513 km = 6891.1 km for drag and disposal) | CFG `orbit.yaml`, `prop.yaml`; Ch 1 |
| Altitude, WGS 84 mean geodetic (min–max) | 505.8 km (495.9–523.0) | SB; NUMBERS_ch01 |
| Inclination | 97.39° | CFG |
| Eccentricity (TLE) | 0.00012 | CFG |
| Frozen eccentricity | 0.00108 | NUMBERS_ch04 |
| LTAN | about 10:00 (RAAN 120° at epoch) | CFG `orbit.yaml` comment, `manual/07_orbit_ops.md`; Ch 4 |
| Node rate, SGP4 secular / 60-day | 0.98552 / 0.98554 °/day | NUMBERS_ch03; H1d |
| SSO inclination, J₂ only with Kepler $a$ | 97.378° | H1c |
| Solar and lunar inclination drift | −0.047 to −0.051 °/yr; LTAN −18 to −20 min over two years | NUMBERS_ch04; finding S5-DR-02 |
| β-angle range, eclipse duration | |β| 20.8–31.2°; 33.5–34.8 min (conical, circular) | NUMBER_LOG (O1); NUMBERS_ch04 |
| Nearest repeat ground track | 198 revolutions in 13 days (Δa −0.19 km, 0.10 m/s) | NUMBERS_ch04 |
| Ground stations | Iqaluit, Troll, Svalbard, Inuvik, O'Higgins; 5° minimum elevation | CFG `orbit.yaml` |
| Passes | 103 in 48 h (51.5 per day) | NUMBERS_ch06; O1 NUMBER_LOG |

## D.2 Mass, drag and radiation pressure

**Table D.2** — Mass properties and environmental coefficients.

| Quantity | Value | Source |
|---|---|---|
| Dry mass | 12.0 kg allocation (includes the 0.82 kg dry thruster unit and 0.33 kg of unallocated margin; as built 11.67 kg) | CFG `prop.yaml`; [EOSAT1-IODINE] §3.3 |
| Wet mass at BOL | 12.378 kg (12.40 kg with the former module) | CFG; SB mass status |
| Inertia (body) | diag 0.180, 0.150, 0.060 kg m² with small products | CFG `aocs.yaml` |
| Ballistic coefficient | 77.9 kg/m² | CFG `prop.yaml`; finding S5-DR-04 |
| Implied drag area, $C_D$ 2.2 | 0.070 m² | NUMBERS supporting values; finding S5-DR-04 |
| AOCS disturbance drag area / $C_D$ | 0.06 m² / 2.2 | CFG `aocs.yaml`; finding S5-DR-04 |
| Body ram face (+X) | 0.0827 m² | CFG `geometry.yaml`; NUMBERS_ch05 |
| Orbit-mean projected area, Sun-tracking wings | 0.2647 m² (B 21.3 kg/m²) | NUMBERS_ch05; finding S5-DR-04 |
| SRP area / $C_R$ | 0.34 m² / 1.5 | CFG `aocs.yaml` |
| Design density at 513 km | 6.45 × 10⁻¹³ kg/m³ | CFG `prop.yaml`; finding S5-DR-01 |
| TLE B* and its equivalent B | 1.0 × 10⁻⁵ ER⁻¹; 7848 kg/m² | CFG TLE; NUMBERS_ch08; finding S5-DR-06 |
| Hard-body radius | 0.6 m | X5 |

## D.3 Orbit determination

**Table D.3** — Measurements and accuracy.

| Quantity | Value | Source |
|---|---|---|
| GNSS receiver | piNAV-NG class, single-frequency L1 C/A, 1 Hz PVT, zenith antenna | X1 |
| GPS noise, per axis 1σ | 5 m × PDOP (9 m at PDOP 1.8; about 6 m at the post-fix PDOP 1.2) and 0.05 m/s × PDOP | CFG code `aocs_basic`; NUMBERS supporting values; NUMBERS_ch06; finding S5-DR-05 |
| GPS time to first fix, cold / warm / hot | 60 / 30 / 5 s | CFG code |
| GPS telemetry | HK SID GPS_NAV, 0x0231–0x0236 | CFG telemetry |
| Ground ranging | two-way S-band range, σ 10 m white + 5 m station bias, one sample per 10 s, no coherent Doppler | X2 |
| OD requirement, definitive | 20 m 3D (1σ) | X3 |
| OD requirement, prediction | along-track 1 km at 24 h, 5 km at 72 h (1σ) | X3 (`EOSAT1_EXTENSIONS.md`, Chapter 7 note) |
| Achieved, 6 h GPS batch | 7.0 m 3D actual error | NUMBERS_ch07 |
| Achieved, prediction with 20 % density error | 553 m at 24 h, 4959 m at 72 h | NUMBERS_ch08 |
| Orbit uplink | six float32 SET_PARAM values (0x0231–0x0236), no epoch | `sim/tools/orbit_tools.py`; finding S5-DR-07 |

## D.4 Propulsion

**Table D.4** — Propulsion: the iodine gridded-ion thruster (baseline since 4 December 2026).

| Quantity | Value | Source |
|---|---|---|
| Thruster class | NPT30-I2-class iodine gridded-ion thruster (RF inductively coupled discharge, two filament neutralisers); reference unit ThrustMe NPT30-I2-1U | CFG `prop.yaml`; [THRUSTME-NPT30]; [RAFALSKYI-2021] |
| Envelope, wet mass | 96 × 96 × 113 mm (brochure), 1.2 kg | [THRUSTME-NPT30]; V2 owns the 113 mm protrusion |
| Supply input, published | 12–28 V, 35–65 W total; the `prop` line is fed from the 24.0–33.6 V bus, which is at 28.3 V or more whenever the thruster may be armed | [THRUSTME-NPT30]; CFG `eps.yaml`; finding S5-DR-20 |
| Data interface | I2C and CAN; the command set and CAN framing are in the maker's interface control document, not public | [SATSEARCH-NPT30]; Chapter 14, §14.8.1 |
| Controlled-goods and export status | not confirmed; to be confirmed against the Guide entries 1-9.A.4 to 1-9.A.11 and the schedule guidance for item 5504 | Chapter 13, §13.7 |
| Unit dry mass | 0.82 kg (1.2 − 0.378; maker publishes neither) | [EOSAT1-IODINE] §3.3 |
| Propellant | iodine, 0.378 kg, solid in a porous matrix (77 cm³ at 4.933 g/cm³) | CFG; [RSC-IODINE]; NUMBERS_ch12 |
| Unusable residual | 19 g (5 % of the load); arm interlock `prop_min_g` 19 | CFG |
| Thrust, N1 / LOW | 0.80 mN at ≤ 60 W / 0.35 mN at ≤ 50 W | CFG; [RAFALSKYI-2021] |
| Specific impulse | 1165 s design (0.8 mN at 0.07 mg/s); "up to 2400 s" in the brochure | CFG; NUMBERS_ch14 |
| Total efficiency, thrust to power | 7.6 %; 13.3 mN/kW | NUMBERS_ch14 |
| Ion speed, beam current, implied mass utilisation | 40.9 km/s at 1100 V; 14.9 mA; 28 % | NUMBERS_ch14 [ASSUMPTION: grid voltage] |
| Reservoir | 80 °C arm, 85/95 °C thermostat, 110 °C abort; vapour 1.95 / 3.47 / 5.99 kPa at 80 / 90 / 100 °C | CFG; NUMBERS_ch14 |
| Reservoir heater, warm-up | 20 W; 12.0 min (lumped), 13.3 min (simulator) from 15 °C | CFG; NUMBERS_ch14 |
| Ignition | 60 s at 35 W | CFG [ASSUMPTION in `prop.yaml`] |
| Iodine per 20-min arc | 84 mg for thrust; 213 mg from all causes in the simulator | [EOSAT1-IODINE] §11.1 |
| Thrust offset, torque, momentum per arc | 5.0 mm; 4.0 µN m; 4.8 mN m s | CFG; NUMBERS_ch09, ch13 |
| Thrust-vector misalignment | 1° (3σ) | X4 |
| Thrust axis | +X body; retrograde arcs need a 180° yaw | CFG |
| Capability, full load / above residual / after start-up losses | 354.3 / 336.3 / 326.9 m/s | H2a; NUMBERS_ch10 |
| Total impulse of the load; rated | 4319 N s at 1165 s; up to 5500 N s | NUMBERS_ch12; [THRUSTME-NPT30] |
| Ratings used by the mission | 814 N s (14.8 %), 283 h of about 1500 h (18.8 %), 283 h of 3600 h per neutraliser filament | NUMBERS_ch10 |
| Starts | 848 for the mission, 109 in the published qualification; 1272-cycle life test required | NUMBERS_ch10, ch16; finding S5-DR-16 |
| Power per 20-min arc, orbit average | 27.1 W h; 17.2 W; generation/load 1.13 (hand), 1.15 (simulator) | NUMBERS_ch14 |
| EPS `prop` line | 82 W, trip 4.0 A, last in load-shed order | CFG `simulation.yaml` |
| Arming | `PROP_SET_BURN` then `PROP_ARM` with code 0xA5C3 within 300 s | CFG |
| Arm interlocks | reservoir 80–110 °C; iodine ≥ 19 g; neutraliser selected; AOCS mode 4, 5 or 9; attitude error < 2°; SoC ≥ 45 %; phase ≥ 6; no eclipse arc | CFG `prop.yaml`; `prop_basic` |
| Arc aborts | attitude error > 2°; reservoir < 75 °C or > 110 °C; arc > 1800 s; beam faults | CFG |
| On-board actions | S19 rules 8001–8006 | CFG `monitoring/s19_rules.yaml` |
| Module temperature in an arc | 50.6 °C peak with a 1.0 W/K doubler, against +50 °C | [EOSAT1-IODINE] §11.1; finding S5-DR-18 |
| Wheels | four RW-0.03 class, 30 mN m s and 2 mN m each; 36.7 mN m s about X/Y, 60 mN m s about Z | CFG `aocs.yaml` |
| Battery | 100 Wh, eight cells in series, 24.0–33.6 V, 28.8 V nominal; `eps.yaml` names a GomSpace NanoPower BPX pack as its basis, and the capacity of that product is to be confirmed against the maker's current datasheet (S3 owns the battery) | CFG `eps.yaml` |

**Table D.4a** — Former baseline: the LMP-103S blowdown module (until 4 December 2026), kept for the worked examples of Chapters 9–16.

| Quantity | Value | Source |
|---|---|---|
| Propellant | LMP-103S (ADN-class), 0.400 kg, 1240 kg/m³ (322.6 cm³) | `analysis/ch09_common.py` FORMER_MONOPROP |
| Tank | 560 cm³, 237.4 cm³ initial ullage, nitrogen; elastomeric diaphragm assumed | FORMER_MONOPROP; X8 |
| Pressure, BOL / EOL; hot case 50 °C | 22.0 / 9.33 bar; 24.76 bar | NUMBERS_ch13; finding S5-DR-11 (closed) |
| Thrust, BOL / EOL | 0.33 / 0.140 N | NUMBERS_ch12 |
| Specific impulse, BOL / EOL / mean / mass-averaged | 220 / 196 / 208 / 204.6 s | NUMBERS_ch12, ch13 |
| Capability, mean Isp / blowdown / 5 g floor | 66.9 / 65.8 / 65.0 m/s | H2_former; NUMBERS_ch10 |
| Total impulse, firing time | 816 N s (mean Isp), 803 N s (blowdown); 4055 s | NUMBERS_ch12, ch13 |
| Catalyst bed | 12 W; preheat to 180 °C in 15.5–21.6 min; 50 J/K, 0.0417 W/K | NUMBERS_ch13 |
| Offset torque | 1.65 mN m at BOL | NUMBERS_ch13; finding S5-DR-10 (closed) |
| Controlled-goods status | on the screening's reading the module, ADN and tank would be controlled goods in Canada | Chapter 13, §13.7 |

## D.5 Δv budget and disposal

**Table D.5** — Δv budget (two-year active phase and disposal), iodine baseline.

| Line | Impulsive Δv (m/s) | As 20-min arcs (m/s) | Source |
|---|---|---|---|
| Drag make-up, 2 × 7.56 m/s per year | 15.11 | 15.11 | H3a; finding S5-DR-04 |
| SMA/LTAN biasing | 3.0 | 3.0 | CFG |
| Collision avoidance, 6 events | 0.6 | 0.6 | CFG |
| Commissioning and calibration | 1.0 | 1.0 | CFG |
| Eccentricity control (η 0.928) | 1.5 | 1.62 | CFG; NUMBERS_ch09 |
| Disposal, 513 → 390 km perigee (η 0.964; 459 arcs, 30.1 days) | 34.32 | 35.60 | H4a; NUMBERS_ch09, ch15 |
| Subtotal | 55.53 | 56.93 | NUMBERS_ch10 |
| Margin 5 % | 2.78 | 2.85 | NUMBERS_ch10 |
| Reserve 10 % | 5.83 | 5.98 | NUMBERS_ch10 |
| Total required | 64.14 | 65.76 | H5a; NUMBERS_ch10 |
| Margin on Δv against 326.9 m/s | | +261.1 | NUMBERS_ch10 |
| Arcs (starts) for the mission | | 848 | NUMBERS_ch10 |
| Disposal reserve policy | | 40 m/s, 170 h, 500 cycles configured (505 by its basis) | CFG; NUMBERS_ch10; finding S5-DR-15 |
| Collision-avoidance manoeuvre for 500 m one orbit ahead | 29.4 mm/s | 455 s of firing (1.1 s with the former module) | H6a; NUMBERS_ch11 |
| Former monopropellant margin, mean Isp / blowdown | +2.74 / +1.64 | | NUMBERS_ch10 |

**Table D.6** — Lifetime and disposal.

| Quantity | Value | Source |
|---|---|---|
| Natural lifetime from 513 km, exponential mean / 0.35 × mean | 4.95 / 14.15 years | NUMBERS_ch05 (prop.yaml 5.0 / 14.2) |
| Natural lifetime, NRLMSIS 2.1, F10.7 140 / 70 | 5.45 / 29.2 years | NUMBERS_ch05 |
| Residual lifetime 513 × 390 km, exponential mean / 0.35 × mean | 1.46 / 4.18 years | NUMBERS_ch15 |
| Residual lifetime 513 × 390 km, NRLMSIS cycle forecast nominal / weak, from 2028.63 | 4.94 / 5.20 years | NUMBERS_ch15; finding S5-DR-12 |
| Residual lifetime 513 × 390 km, NRLMSIS F10.7 70 sustained | 6.59 years | NUMBERS_ch15 (former prop.yaml 7.2) |
| Perigee for 5 years, weak cycle | 385.2 km, 35.68 m/s impulsive, 37.02 m/s and 477 arcs | NUMBERS_ch15 |
| Stored energy after passivation | none in propulsion; 19 g solid iodine at 0.28 kPa (50 °C) | NUMBERS_ch15, ch16 |
| Former module: pressurant after depletion | 9.33 bar, 1306 J | NUMBERS_ch13, ch15; finding S5-DR-13 (closed) |
| What-if drag sail | 2.0 m², 0.3U, 0.25 kg | X7 |

## D.6 Verification levels

The iodine reservoir is not a pressure vessel: its vapour pressure is 10.0 kPa at the 110 °C abort limit and 12.1 kPa at the melting point, against the 0.69 MPa threshold of ECSS-E-ST-32-02C (NUMBERS_ch16). The levels below are those of the former module, kept as the worked example of Chapter 16.

**Table D.7** — Former baseline: pressure verification levels (ECSS-E-ST-32-02C Rev.2, Table 4-1, unmanned; MDP 24.76 bar).

| Item | Proof (bar) | Design burst (bar) |
|---|---|---|
| Tank (pressure vessel, 1.25 / 1.5) | 30.9 | 37.1 |
| Lines and fittings < 38 mm (1.5 / 4.0) | 37.1 | 99.0 |
| Valves, filter, transducer (1.5 / 2.5) | 37.1 | 61.9 |
| Helium leak acceptance (1 % pressurant over 3 years) | 1.3 × 10⁻⁶ scc/s | |

*[Source: NUMBERS_ch16; finding S5-DR-11 (closed)]*
