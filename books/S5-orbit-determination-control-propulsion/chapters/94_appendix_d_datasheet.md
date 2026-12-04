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
| Dry mass | 12.0 kg (includes 1.15 kg propulsion dry mass) | CFG `prop.yaml` |
| Wet mass at BOL | 12.40 kg | CFG; SB mass status |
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

**Table D.4** — Propulsion module.

| Quantity | Value | Source |
|---|---|---|
| Propellant | LMP-103S (ADN-class), 0.400 kg, 1240 kg/m³ (322.6 cm³) | CFG `prop.yaml` |
| Tank | 560 cm³, 237.4 cm³ initial ullage, nitrogen | CFG; NUMBERS_ch13 |
| Propellant management | elastomeric diaphragm | X8 (`EOSAT1_EXTENSIONS.md`); finding S5-DR-13 |
| Pressure, BOL / EOL | 22.0 / 9.33 bar (blowdown ratio 2.36, isothermal) | CFG; NUMBERS_ch13 |
| Pressurant mass | 6.00 g of nitrogen at 20 °C loading | NUMBERS_ch13 [ASSUMPTION: loading temperature] |
| Hot-case pressure, 50 °C | 24.76 bar | NUMBERS_ch13; finding S5-DR-11 |
| MEOP / MDP | not defined; 24.76 bar recommended for the 50 °C case | X6 (`EOSAT1_EXTENSIONS.md`); finding S5-DR-11 |
| Thrust, BOL / EOL | 0.33 / 0.140 N, proportional to tank pressure | CFG; NUMBERS_ch12 |
| Specific impulse, BOL / EOL / mean / mass-averaged | 220 / 196 / 208 / 204.6 s | CFG; NUMBERS_ch12, ch13 |
| Thruster identity | generic LMP-103S thruster scaled to 0.33 N; nearest real unit ECAPS 1 N HPGP | X4 |
| Minimum on-time, impulse bit | 0.10 s; 0.033 N s (2.66 mm/s) at BOL | X4; NUMBERS_ch12 |
| Thrust-vector misalignment | 0.5° (3σ) | X4 |
| Thrust offset from centre of mass | 5.0 mm (1.65 mN m at BOL, 0.70 mN m at EOL) | CFG; NUMBERS_ch13; finding S5-DR-10 |
| Thrust axis | +X body; retrograde burns need a 180° yaw | CFG |
| Capability, mean Isp / blowdown / 5 g floor | 66.9 / 65.8 / 65.0 m/s | H2a, H2b; NUMBERS_ch10; finding S5-DR-08 |
| Total impulse, mean Isp / blowdown | 816 / 803 N s | H2c; NUMBERS_ch12, ch13 |
| Total firing time | 4055 s (1.13 h) | H2c; NUMBERS_ch13 |
| Catalyst-bed heater | 12 W; preheat to 180 °C in 15.5–21.6 min (3.1–4.3 Wh) for module at 25 to −10 °C; 20 min nominal (4.0 Wh) | CFG `prop.yaml`, `tcs.yaml`; NUMBERS_ch13 |
| Catalyst-bed thermal model | 50 J/K, 0.0417 W/K to module, τ 1199 s; thermostat 190–230 °C | CFG `tcs.yaml` |
| Valve power | 2.0 W while armed or firing | CFG |
| Arming | `PROP_SET_BURN` then `PROP_ARM` with code 0xA5C3 within 300 s | CFG |
| Arm interlocks | catbed ≥ 180 °C; tank 6–24 bar; propellant ≥ 5 g; AOCS mode 4, 5 or 9; attitude error < 2°; SoC ≥ 45 %; phase ≥ 6; no eclipse burn; a latch branch open | CFG `prop.yaml`; `prop_basic` |
| Burn aborts | attitude error > 2°; P < 4 bar; catbed > 350 °C; burn > 300 s (raised by `PROP_SET_LIMITS`) | CFG |
| Valves | latch A (open at power-on in the simulator), latch B (normally closed) in parallel; FCV normally closed | CFG; `prop_basic`; finding S5-DR-14 |
| EPS line | `prop` switched line, off by default, last in load-shed order | CFG `eps.yaml` |
| Leak isolation | S19 rule `prop_isolate_on_leak` closes both latch branches | CFG `monitoring/s19_rules.yaml` |
| Wheels | four RW-0.03 class, 30 mN m s and 2 mN m each; 36.7 mN m s about X/Y, 60 mN m s about Z | CFG `aocs.yaml` |
| Magnetorquer torque | about 4.8 × 10⁻⁵ N m | CFG `aocs.yaml` |
| Battery | 100 Wh (GomSpace NanoPower BPX class) | CFG `eps.yaml` |

## D.5 Δv budget and disposal

**Table D.5** — Δv budget (two-year active phase and disposal).

| Line | Δv (m/s) | Source |
|---|---|---|
| Drag make-up, 2 × 7.56 m/s per year | 15.11 | H3a; finding S5-DR-04 |
| SMA/LTAN biasing | 3.0 | CFG |
| Collision avoidance, 6 events | 0.6 | CFG |
| Commissioning and calibration | 1.0 | CFG |
| Eccentricity control | 1.5 | CFG |
| Disposal, 513 → 390 km perigee (six burns of 5.720 m/s) | 34.32 | H4a; NUMBERS_ch15 |
| Subtotal | 55.53 | NUMBERS_ch10 |
| Margin 5 % | 2.78 | NUMBERS_ch10 |
| Reserve 10 % | 5.83 | NUMBERS_ch10 |
| Total required | 64.14 | H5a |
| Margin against mean-Isp / blowdown capability | +2.74 / +1.64 | NUMBERS_ch10 |
| Disposal reserve policy (disposal + 10 %) | 37.75 (≈ 38) | NUMBERS_ch10, ch15 |
| Collision-avoidance burn for 500 m one orbit ahead | 29.4 mm/s (1.1 s at BOL) | H6a |

**Table D.6** — Lifetime and disposal.

| Quantity | Value | Source |
|---|---|---|
| Natural lifetime from 513 km, exponential mean / 0.35 × mean | 4.95 / 14.15 years | NUMBERS_ch05 (prop.yaml 5.0 / 14.2) |
| Natural lifetime, NRLMSIS 2.1, F10.7 140 / 70 | 5.45 / 29.2 years | NUMBERS_ch05 |
| Residual lifetime 513 × 390 km, exponential mean / 0.35 × mean | 1.46 / 4.18 years | NUMBERS_ch15 (prop.yaml 1.5 / 4.2) |
| Residual lifetime 513 × 390 km, NRLMSIS cycle forecast nominal / weak, from 2028.63 | 4.94 / 5.20 years | NUMBERS_ch15; finding S5-DR-12 |
| Residual lifetime 513 × 390 km, NRLMSIS F10.7 70 sustained | 6.59 years | NUMBERS_ch15 (prop.yaml 7.2) |
| Perigee for 5 years, weak cycle | 385.2 km, 35.68 m/s | NUMBERS_ch15 |
| Pressurant after depletion | 9.33 bar, 1306 J | NUMBERS_ch13, ch15; finding S5-DR-13 |
| What-if drag sail | 2.0 m², 0.3U, 0.25 kg | X7 |

## D.6 Verification levels

**Table D.7** — Pressure verification levels (ECSS-E-ST-32-02C Rev.2, Table 4-1, unmanned; MDP 24.76 bar).

| Item | Proof (bar) | Design burst (bar) |
|---|---|---|
| Tank (pressure vessel, 1.25 / 1.5) | 30.9 | 37.1 |
| Lines and fittings < 38 mm (1.5 / 4.0) | 37.1 | 99.0 |
| Valves, filter, transducer (1.5 / 2.5) | 37.1 | 61.9 |
| Helium leak acceptance (1 % pressurant over 3 years) | 1.3 × 10⁻⁶ scc/s | |

*[Source: NUMBERS_ch16; finding S5-DR-11]*
