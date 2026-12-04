**Table B.1** — Mass properties.

| Quantity | Value | Unit | Key |
|---|---|---|---|
| Mass (dry, as configured) | 12.0 | kg | aocs.yaml mass_properties.mass_kg |
| Inertia diagonal (stowed) | 0.180, 0.150, 0.060 | kg m² | mass_properties.inertia_kgm2 |
| Products of inertia I_xy, I_xz, I_yz | 0.002, -0.003, 0.001 | kg m² | same |
| Principal moments (derived) | 0.0599, 0.1499, 0.1802 | kg m² | eigenvalues |
| Inertia diagonal, wings deployed `[EXTENSION E1]` | 0.43, 0.14, 0.30 | kg m² | EOSAT1_EXTENSIONS E1 |
| Bus envelope | 0.100 × 0.226 × 0.366 | m | geometry.yaml bus.size_m |

*[Source: EOSAT1-CFG; NUMBERS H2]*

**Table B.2** — Reaction wheels (four, pyramid).

| Quantity | Value | Unit | Key |
|---|---|---|---|
| Geometry | pyramid, azimuth 45/135/225/315°, elevation 30° | — | reaction_wheels.geometry; aocs_basic._pyramid_axes |
| Rotor inertia | 5.2e-05 | kg m² | rotor_inertia_kgm2 |
| Speed limit | 5500 | rpm | max_speed_rpm |
| Bias speed (signs +, −, +, −) | 1200 | rpm | nominal_speed_rpm |
| Desaturation target speed | 200 | rpm | desaturation_speed_rpm |
| Torque limit | 2.0 | mN m | max_torque_nm |
| Motor time constant | 0.05 | s | motor_tau_s |
| Coulomb friction | 2e-06 | N m | coulomb_friction_nm |
| Viscous friction | 1e-08 | N m s rad⁻¹ | viscous_friction_nm_per_rads |
| Capacity per wheel (derived) | 29.95 | mN m s | I_w ω_max |
| Bias momentum per wheel (derived) | 6.53 | mN m s | I_w ω_bias |
| Body envelope X, Y (derived) | 73.4 | mN m s | 4 cos30 cos45 h (NUMBERS H4) |
| Body envelope Z (derived) | 59.9 | mN m s | 4 sin30 h |
| Manual speed limits yellow / red | ±5000 / ±5500 | rpm | manual 02_aocs.md §5 |
| Imbalance `[EXTENSION E6]` | to be sourced | — | EOSAT1_EXTENSIONS E6 |

*[Source: EOSAT1-CFG; NUMBERS H4]*

**Table B.3** — Magnetorquers and magnetic laws.

| Quantity | Value | Unit | Key |
|---|---|---|---|
| Rods | 3 | — | magnetorquers.count |
| Dipole limit per rod | 1.6 | A m² | max_dipole_am2 |
| B-dot gain | 5.0e+05 | A m² (T s⁻¹)⁻¹ | bdot_gain_am2_per_tps |
| COARSE_SUN rod law k_p / B-dot k / k_d | 6.0e-05 / 1.0e+06 / 5.0e-03 | N m / A m² (T s⁻¹)⁻¹ / N m s | coarse_sun_mag |
| Desaturation gain | 0.002 | s⁻¹ | desaturation.gain_per_s |
| Desaturation deadband | 0.0005 | N m s | desaturation.deadband_nms |
| Desaturation timeout | 3600.0 | s | desaturation.timeout_s |
| Bang-bang dump | False | — | desaturation.saturate_rods |
| Torque authority at 24.7–49.5 µT (derived) | 3.95e-05 – 7.92e-05 | N m | NUMBERS H5 |

*[Source: EOSAT1-CFG; NUMBERS H5]*

**Table B.4** — Sensors.

| Quantity | Value | Unit | Key |
|---|---|---|---|
| Star trackers | 2 (ST1 boresight +Z; ST2 (0, 0.707, 0.707)) | — | geometry.yaml star_trackers |
| NEA cross / about boresight (1σ) | 6.0 / 40.0 | arcsec | sensors.star_tracker |
| Low-frequency bias (1σ per axis) | 3.0 | arcsec | lf_bias_arcsec |
| Mounting misalignment | 15.0 | arcsec | misalign_arcsec |
| Sun exclusion half-angle (configured) | 15.0 | ° | geometry.yaml |
| Sun exclusion, datasheet standard baffle `[EXTENSION E4]` | 45 | ° | MDA-NST; EOSAT1_EXTENSIONS E4 |
| Earth exclusion (display constraint) | 25.0 | ° | geometry.yaml |
| Update rate | 1 Hz; 4 samples averaged per 1 s tick in FINE_POINT | — | aocs_basic._tick_estimator |
| Gyros | 3 single-axis units (S2 devices 0x0206–0x0208) | — | COM-003; manual §2.1 |
| Angle random walk | 0.001 | ° s⁻¹ᐟ² | sensors.gyro.arw_dps_rtsec |
| Bias, Gauss–Markov σ / τ | 2.8e-05 / 1800 | ° s⁻¹ / s | bias_ss_dps, bias_tau_s |
| Bias instability, datasheet `[EXTENSION E5]` | 0.8 | ° h⁻¹ | EPSON-G370; E5 |
| Per-sample noise floor | 0.0005 | ° s⁻¹ | noise_dps |
| Range | 400.0 | ° s⁻¹ | max_rate_dps |
| Temperature coefficient | 2e-06 | ° s⁻¹ K⁻¹ | tempco_dps_per_k |
| Dead-axis ARW (filter) | 0.1 | ° s⁻¹ᐟ² | dead_axis_arw_dps_rtsec |
| Calibration arc default / min / max / settle | 300 / 30 / 1800 / 30 | s | gyro.calibration |
| Calibration rate gate | 0.1 | ° s⁻¹ | gyro.calibration.max_rate_dps |
| Magnetometer | 1, fluxgate on a short boom, single-string | — | manual §2.1.1 |
| Range / resolution / noise (1σ) | ±60 µT / 10 nT / 50 nT | — | manual §2.1.1 |
| Coarse sun sensors | 6 cosine heads, one per face (CSS-1 +X … CSS-6 −Z) | — | manual §2.1.2 |
| GPS receiver | 1, zenith antenna | — | manual §2.1 |

*[Source: EOSAT1-CFG; MDA-NST; EPSON-G370]*

**Table B.5** — Modes and control parameters.

| Code | Mode | ω_n (rad s⁻¹) | ζ | K_p diag = 2Iω_n² (N m rad⁻¹, derived) | 2 % settling 4/(ζω_n) (s, derived) | Min dwell (s) | Suite power (W) | Pointing σ (°) |
|---|---|---|---|---|---|---|---|---|
| 0 | OFF | — | — | — | — | 0.0 | 1.0 | — |
| 1 | SAFE_BOOT | — | — | — | — | 5.0 | 2.5 | — |
| 2 | DETUMBLE | — | — | — | — | 10.0 | 4.0 | — |
| 3 | COARSE_SUN | — | — | — | — | 20.0 | 4.0 | 1.5 |
| 4 | NOMINAL | 0.04 | 0.7 | 5.76e-04, 4.80e-04, 1.92e-04 | 143 | 10.0 | 9.0 | 0.02 |
| 5 | FINE_POINT | 0.08 | 0.75 | 2.30e-03, 1.92e-03, 7.68e-04 | 67 | 10.0 | 15.0 | 0.007 |
| 6 | SLEW | 0.06 | 0.9 | 1.30e-03, 1.08e-03, 4.32e-04 | 74 | 0.0 | 12.0 | 0.1 |
| 7 | DESAT | 0.02 | 0.7 | 1.44e-04, 1.20e-04, 4.80e-05 | 286 | 10.0 | 6.0 | 0.05 |
| 8 | ECLIPSE | 0.04 | 0.7 | 5.76e-04, 4.80e-04, 1.92e-04 | 143 | 5.0 | 7.0 | 0.05 |
| 9 | INERTIAL | 0.04 | 0.7 | 5.76e-04, 4.80e-04, 1.92e-04 | 143 | 10.0 | 9.0 | 0.02 |

*[Source: aocs.yaml control.modes; aocs_mode_codes.yaml. The code applies K_p to the doubled error vector, so each wheel mode runs at sqrt(2) times the configured omega_n and 1/sqrt(2) times zeta (finding S4-DR-16, Chapter 10); the product zeta omega_n, and with it the settling estimate, is unchanged]*

**Table B.6** — Transition guards and other control settings.

| Quantity | Value | Unit | Key |
|---|---|---|---|
| safe boot init s | 30.0 |  | control.transitions.safe_boot_init_s |
| detumble exit rate dps | 0.5 |  | control.transitions.detumble_exit_rate_dps |
| detumble exit hold s | 30.0 |  | control.transitions.detumble_exit_hold_s |
| coarse sun error deg | 15.0 |  | control.transitions.coarse_sun_error_deg |
| coarse sun hold s | 60.0 |  | control.transitions.coarse_sun_hold_s |
| eclipse entry debounce s | 5.0 |  | control.transitions.eclipse_entry_debounce_s |
| desat exit hold s | 10.0 |  | control.transitions.desat_exit_hold_s |
| FINE control deadband | 0.005 | ° | attitude_error_deadband_deg |
| Integration step / max sub-steps | 0.5 / 120 | s / — | integration |
| SECULAR fast path above | 60.0 | × real time | integration.secular_above_speed |
| Autonomous desat entry | 70 | % envelope | manual §3.1; aocs_basic |
| FDIR: att_error > 5° for 420 s, from phase 6 | → COARSE_SUN | — | fdir.yaml |

*[Source: EOSAT1-CFG]*

**Table B.7** — Disturbance model parameters.

| Quantity | Value | Unit | Key |
|---|---|---|---|
| Residual dipole | [0.008, -0.005, 0.006] | A m² | disturbances.residual_dipole_am2 |
| |m| (derived) | 0.0112 | A m² |  |
| Drag area / C_D / cp–cg offset | 0.06 / 2.2 / 0.03 | m² / — / m | disturbances |
| SRP area / C_r / arm | 0.34 / 1.5 / 0.05 (body Y, code) | m² / — / m | disturbances; aocs_basic |
| Density (constant) | 2e-12 | kg m⁻³ | disturbances.rho_kgm3 (450 km legacy value) |
| Density cases at 513 km `[EXTENSION E3]` | NRLMSIS 2.0, F10.7 = 70, 140, 200 | — | E3; Chapter 4 |
| Worst-case torques GG / aero / SRP / dipole (derived) | 0.22 / 0.23 / 0.12 / 0.55 | µN m | NUMBERS H3 |
| Sum / RSS (derived) | 1.12 / 0.65 | µN m | NUMBERS H3 |

*[Source: EOSAT1-CFG; NUMBERS H3]*

**Table B.8** — Orbit and payload pointing scale.

| Quantity | Value | Unit | Key |
|---|---|---|---|
| Mean altitude / inclination / LTAN | 513 / 97.39 / about 10:00 | km / ° / h | orbit.yaml |
| Period (TLE) / orbit rate | 94.49 / 1.1037 × 10⁻³ | min / rad s⁻¹ | NUMBERS H1 |
| β range over the year | −20.8 to −31.2 | ° | O1 NUMBER_LOG |
| Imager boresight | −Z | — | geometry.yaml payload |
| IFOV (derived) | 65.09 µrad = 13.43″ | — | 5.5 µm / 84.5 mm (payload.yaml) |
| GSD at 513 km (derived) | 33.4 | m |  |
| Capture gates: total error / rate | 0.05 / 0.005 | ° / ° s⁻¹ | activity_types.yaml |
| Knowledge budget (3σ) / typical | 0.05 / 0.015 | ° | manual §7 |
| Requirements APE / AKE / RPE `[EXTENSION E2]` | 0.10° / 0.05° / 6.7″ over 8.4 s (3σ, mixed) | — | EOSAT1_EXTENSIONS E2 |

*[Source: EOSAT1-CFG; NUMBERS H1, H8]*

