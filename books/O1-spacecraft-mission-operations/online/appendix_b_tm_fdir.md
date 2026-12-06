# Appendix B — Telemetry, Monitoring and FDIR Reference

*Online appendix to* Spacecraft Mission Operations. *Generated from the EOSAT-1 simulator configuration; do not edit by hand.*

Configuration baseline: C2O commit 2b4ff9c.

This appendix lists, for EOSAT-1, every downlinked telemetry parameter with its unit, meaning and ground limits; every event the spacecraft reports; every on-board monitoring definition (PUS service 12); every event-action rule (service 19); and the on-board fault detection, isolation and recovery (FDIR) logic, from the threshold rules to the escalation ladder. The chapters explain how these are used: Chapter 6 (limits, staleness and alarms), Chapter 17 (on-board FDIR and the anomaly method) and Chapter 18 (contingency cards). Parameters, events and commands are named by their EOSAT-1 identifiers; numeric identifiers are deliberately left out.

## How to read the tables

- **Yellow** and **red** are the ground limits checked by the mission control system. A value outside the yellow band is a warning; outside the red band, the operator acts. A dash means the parameter has no ground limit.
- **Packet** names the housekeeping packet that carries the parameter periodically. *On request* means the parameter is not in a periodic packet and is read with a parameter-management request when needed.
- **Card** is the operations card the mission control system offers when the parameter or event raises an alarm. Card IDs match Appendix A.
- Telecommands are written TC[service,subtype] and telemetry reports TM[service,subtype], as in the book; the numbers are taken from the EOSAT-1 command catalogue.

## B.1 Telemetry parameters

EOSAT-1 defines 395 spacecraft telemetry parameters, grouped below by subsystem. A further 28 quantities are computed on the ground and are listed in B.2. Simulator-only values (model coefficients visible to an instructor, 33 in all) and 14 reserved placeholders are not spacecraft telemetry and are omitted.

### Electrical power (EPS)

**Table B.2** — Electrical power (EPS): telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| eps.actual_charge_current_a | A | Actual battery charge current | — | — | EPS | — |
| eps.bat_capacity_wh | Wh | Battery capacity | — | — | On request | — |
| eps.bat_current | A | Battery current | — | — | EPS | — |
| eps.bat_cycles | — | Battery charge/discharge cycle count | — | — | EPS | — |
| eps.bat_dod | % | Battery depth of discharge | 0 to 60 | 0 to 80 | EPS | CTG-023 |
| eps.bat_soc | % | Battery state of charge | 25 to 100 | 15 to 100 | EPS, Beacon | CTG-001 |
| eps.bat_temp | °C | Battery temperature | 2 to 40 | 0 to 45 | EPS | CTG-013 |
| eps.bat_voltage | V | Battery voltage | 25.9 to 33.8 | 24.6 to 34.3 | EPS, Beacon | CTG-001 |
| eps.battery_health_pct | % | Battery health percentage | — | — | EPS | — |
| eps.battery_heater_on | — | Battery heater status | — | — | EPS | — |
| eps.battery_heater_setpoint | °C | Battery heater setpoint | — | — | EPS | — |
| eps.bus_load_current | A | Total load bus current (sum of all line currents) | — | — | EPS Power Management | — |
| eps.bus_voltage | V | Bus voltage | 28.4 to 34 | 27.7 to 34.6 | EPS | CTG-001 |
| eps.charge_rate_a | A | Battery charge rate override | — | — | EPS | — |
| eps.eclipse_active | — | Eclipse active flag (0=sun, 1=eclipse) | — | — | EPS Power Management | — |
| eps.eclipse_flag | — | Eclipse flag | — | — | EPS | — |
| eps.eps_mode | — | EPS mode (0=nominal, 1=safe, 2=emergency) | — | — | EPS | — |
| eps.fpa_cooler_cmd | — | EPS-side FPA cooler command flag  | — | — | On request | — |
| eps.line_current_0 | A | Power line 0 (OBC) current | 0 to 1.8 | 0 to 2 | EPS | CTG-012 |
| eps.line_current_1 | A | Power line 1 (TTC RX) current | 0 to 0.25 | 0 to 0.3 | EPS | CTG-012 |
| eps.line_current_2 | A | Power line 2 (TTC TX) current | 0 to 0.9 | 0 to 1 | EPS | CTG-012 |
| eps.line_current_3 | A | Power line 3 (Payload) current | 0 to 2.2 | 0 to 2.5 | EPS | CTG-012 |
| eps.line_current_4 | A | Power line 4 (FPA cooler) current | 0 to 0.8 | 0 to 1 | EPS | CTG-012 |
| eps.line_current_5 | A | Power line 5 (Heater bat) current | 0 to 0.4 | 0 to 0.5 | EPS | CTG-012 |
| eps.line_current_6 | A | Power line 6 (Heater OBC) current | 0 to 0.25 | 0 to 0.3 | EPS | CTG-012 |
| eps.line_current_7 | A | Power line 7 (AOCS wheels) current | 0 to 0.7 | 0 to 0.8 | EPS | CTG-012 |
| eps.line_current_8 | A | Power line 8 (Propulsion) current | — | — | EPS | — |
| eps.load_shed_stage | — | Load shedding stage (0-3) | — | — | EPS | — |
| eps.oc_trip_flags | — | Overcurrent trip status bitmask | — | — | EPS | — |
| eps.ov_flag | — | Overvoltage flag | — | — | EPS | — |
| eps.pdm_unsw_status | — | PDM unswitchable lines status bitmask (RX/OBC) | — | — | On request | — |
| eps.per_switch_state | — | Bitmask of all load switch states | — | — | EPS | — |
| eps.pl_aocs_wheels | — | Power line AOCS wheels | — | — | EPS | — |
| eps.pl_fpa_cooler | — | Power line FPA cooler | — | — | EPS | — |
| eps.pl_htr_bat | — | Power line Battery heater | — | — | EPS | — |
| eps.pl_htr_obc | — | Power line OBC heater | — | — | EPS | — |
| eps.pl_obc | — | Power line OBC (non-switchable) | — | — | EPS | — |
| eps.pl_payload | — | Power line Payload | — | — | EPS | — |
| eps.pl_prop | — | Power line Propulsion (catbed heater + valve drivers; LAST in the shed order) | — | — | EPS | — |
| eps.pl_ttc_rx | — | Power line TTC RX (non-switchable) | — | — | EPS | — |
| eps.pl_ttc_tx | — | Power line TTC TX | — | — | EPS | — |
| eps.power_cons | W | Power consumption | — | — | EPS | — |
| eps.power_gen | W | Power generation | — | — | EPS | — |
| eps.power_margin | W | Power margin (generation - consumption) | — | — | EPS Power Management | — |
| eps.power_margin_w | W | Power generation minus consumption | — | — | EPS | — |
| eps.sa_a_current | A | Solar array A current | — | — | EPS | — |
| eps.sa_a_voltage | V | Solar array A voltage | — | — | EPS | — |
| eps.sa_a_yield_pct | % | String A yield: measured current as % of what a healthy string A delivers at the present geometry (0 while not lit, see eps.sa_string_lit) | — | — | On request | — |
| eps.sa_b_current | A | Solar array B current | — | — | EPS | — |
| eps.sa_b_voltage | V | Solar array B voltage | — | — | EPS | — |
| eps.sa_b_yield_pct | % | String B yield: measured current as % of what a healthy string B delivers at the present geometry (0 while not lit, see eps.sa_string_lit) | — | — | On request | — |
| eps.sa_lifetime_hours | h | Solar array cumulative sunlit hours | — | — | On request | — |
| eps.sa_mx_current | A | Solar panel -X current | — | — | EPS | — |
| eps.sa_my_current | A | Solar panel -Y current | — | — | EPS | — |
| eps.sa_mz_current | A | Solar panel -Z current | — | — | EPS | — |
| eps.sa_px_current | A | Solar panel +X current | — | — | EPS | — |
| eps.sa_py_current | A | Solar panel +Y current | — | — | EPS | — |
| eps.sa_pz_current | A | Solar panel +Z current | — | — | EPS | — |
| eps.sa_string_lit | — | Solar-array strings lit enough to judge (bit0 = A, bit1 = B): sunlit, enabled and a healthy string would give at least 0.2 A. Validity parameter of the string-yield monitors | — | — | EPS Power Management | — |
| eps.sa_wing_my_current | A | -Y deployable wing current (wing only, excl. body face) | — | — | EPS Power Management | — |
| eps.sa_wing_py_current | A | +Y deployable wing current (wing only, excl. body face) | — | — | EPS Power Management | — |
| eps.sep_timer_active | — | Separation timer active (0=no, 1=yes) | — | — | On request | — |
| eps.sep_timer_remaining | s | Separation timer remaining seconds | — | — | On request | — |
| eps.solar_array_drive_angle | ° | Solar array drive angle | — | — | EPS, EPS Power Management | — |
| eps.spacecraft_phase | — | Spacecraft phase (0=pre-sep,1=sep-timer,2=init-pwr,3=bootloader,4=leop,5=commission,6=nominal) | — | — | Platform | — |
| eps.subsys_power_aocs | W | AOCS subsystem power draw | — | — | EPS Power Management | — |
| eps.subsys_power_eps | W | EPS subsystem power draw | — | — | EPS Power Management | — |
| eps.subsys_power_obdh | W | OBDH subsystem power draw | — | — | EPS Power Management | — |
| eps.subsys_power_payload | W | Payload subsystem power draw | — | — | EPS Power Management | — |
| eps.subsys_power_tcs | W | TCS subsystem power draw | — | — | EPS Power Management | — |
| eps.subsys_power_ttc | W | TTC subsystem power draw | — | — | EPS Power Management | — |
| eps.sun_fraction | — | Illuminated fraction of the solar disc from the single eclipse authority (0.0 = umbra, 1.0 = full sun; between = penumbra). eps.eclipse_flag/eps.eclipse_active are its boolean spelling | — | — | EPS Power Management | — |
| eps.uv_flag | — | Undervoltage flag | — | — | EPS | — |
| eps.wing_deploy_timer | s | Solar wing deployment timer (countdown, 0=complete) | — | — | On request | — |
| eps.wing_status | — | Solar wing deployment status bitmask (bit0=+Y deployed, bit1=-Y deployed) | — | — | EPS, EPS Power Management | — |

### Attitude and orbit control (AOCS)

**Table B.3** — Attitude and orbit control (AOCS): telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| aocs.att_error | ° | — | −1 to 1 (checked only while aocs.pointing_limits_valid allows) | −2 to 2 | AOCS | CTG-002 |
| aocs.att_q1 | — | Attitude quaternion q1 | — | — | AOCS | — |
| aocs.att_q2 | — | Attitude quaternion q2 | — | — | AOCS | — |
| aocs.att_q3 | — | Attitude quaternion q3 | — | — | AOCS | — |
| aocs.att_q4 | — | Attitude quaternion q4 | — | — | AOCS | — |
| aocs.attitude_source | — | Attitude source (0=ST,1=CSS,2=Gyro) | — | — | AOCS | — |
| aocs.commanded_mode | — | Operational mode last commanded from ground. Every transient and every automatic demotion resolves its return path against this | — | — | AOCS | — |
| aocs.control_err | ° | Control/pointing error angle(q_est, q_ref) | — | — | AOCS_DETERMINATION | — |
| aocs.control_err_arcsec | arcsec | Control error, fine-resolution channel | — | — | AOCS_DETERMINATION | — |
| aocs.css_mx | — | CSS -X face illumination | — | — | AOCS | — |
| aocs.css_my | — | CSS -Y face illumination | — | — | AOCS | — |
| aocs.css_mz | — | CSS -Z face illumination | — | — | AOCS | — |
| aocs.css_px | — | CSS +X face illumination | — | — | AOCS | — |
| aocs.css_py | — | CSS +Y face illumination | — | — | AOCS | — |
| aocs.css_pz | — | CSS +Z face illumination | — | — | AOCS | — |
| aocs.css_sun_confidence | — | CSS sun-pointing confidence (0..1) | — | — | On request | — |
| aocs.css_sun_x | — | CSS sun vector X | — | — | AOCS | — |
| aocs.css_sun_y | — | CSS sun vector Y | — | — | AOCS | — |
| aocs.css_sun_z | — | CSS sun vector Z | — | — | AOCS | — |
| aocs.css_valid | — | CSS sun vector valid flag | — | — | AOCS | — |
| aocs.desat_ineffective | — | 1 = the last desaturation timed out without converging (see event AOCS_DESAT_INEFFECTIVE) | — | — | AOCS | — |
| aocs.desat_inhibit | — | 1 = momentum dumps are inhibited (operator latch, or asserted automatically while the payload is imaging) | — | — | AOCS | — |
| aocs.est_innov_rej_count | — | Rejected ST fixes since boot (innovation gate) | — | — | AOCS_DETERMINATION | — |
| aocs.est_source | — | Estimator source bitmask: bit0 ST, bit1 CSS, bit2 MAG, bit3 gyro | — | — | AOCS_DETERMINATION | — |
| aocs.fine_degraded | — | 1 = FINE_POINT is running on a degraded 3-wheel set (permitted per R3, relaxed jitter/deadband spec) | — | — | AOCS | — |
| aocs.fine_ready | — | FINE-entry precondition bitmask (0 = ready): bit0 ST<5 stars, bit1 <3 wheels (a 3-of-4 pyramid still spans R^3 and flies FINE degraded — see aocs.fine_degraded; two wheels cannot), bit2 MEKF unconverged, bit3 rates high, bit4 momentum >70%, bit5 propagate-only, bit6 slew not idle 60s | — | — | AOCS_DETERMINATION | — |
| aocs.geoloc_err_m | m | Altitude x total pointing error — ground geolocation error | — | — | AOCS_DETERMINATION | — |
| aocs.gps_alt | km | GPS geodetic altitude (measured; valid when gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_ecef_x | m | GPS ECEF position X (measured; valid when gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_ecef_y | m | GPS ECEF position Y (measured; valid when gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_ecef_z | m | GPS ECEF position Z (measured; valid when gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_fix | — | GPS fix type (0=none, 1=2D, 2=3D, 3=3D+vel) | — | — | AOCS, GPS_NAV | — |
| aocs.gps_lat | ° | GPS geodetic latitude (measured; valid when gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_lon | ° | GPS geodetic longitude (measured; valid when gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_num_sats | — | GPS tracked satellite count | — | — | AOCS, GPS_NAV | — |
| aocs.gps_pdop | — | GPS position dilution of precision | 0 to 4 | 0 to 6 | AOCS, GPS_NAV | CTG-027 |
| aocs.gps_vel_x | m/s | GPS ECEF velocity X (measured; valid when gps_fix = 3) | — | — | GPS_NAV | — |
| aocs.gps_vel_y | m/s | GPS ECEF velocity Y (measured; valid when gps_fix = 3) | — | — | GPS_NAV | — |
| aocs.gps_vel_z | m/s | GPS ECEF velocity Z (measured; valid when gps_fix = 3) | — | — | GPS_NAV | — |
| aocs.gyro_bias_resid | °/s | Magnitude of the bias still present at the gyro output after on-board compensation. This is what drives GYRO_BIAS_HIGH; a successful calibration drives it to zero even while the hardware bias persists | — | — | AOCS | — |
| aocs.gyro_bias_x | °/s | Gyroscope X-axis bias estimate | — | — | AOCS | — |
| aocs.gyro_bias_y | °/s | Gyroscope Y-axis bias estimate | — | — | AOCS | — |
| aocs.gyro_bias_z | °/s | Gyroscope Z-axis bias estimate | — | — | AOCS | — |
| aocs.gyro_cal_bias_x | °/s | Bias estimated by the LAST completed gyro calibration, X body axis | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_bias_y | °/s | Bias estimated by the last completed gyro calibration, Y body axis | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_bias_z | °/s | Bias estimated by the last completed gyro calibration, Z body axis | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_comp_mag | °/s | Magnitude of the gyro bias compensation currently applied on board. Non-zero after a successful calibration; the HARDWARE bias is unchanged — calibration compensates the fault, it does not repair it | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_progress | % | Gyro bias calibration progress through the averaging arc (0-100) | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_reject | — | Failure code of the last gyro-calibration refusal or abort (0 = none). 0x0A01 unpowered, 0x0A02 a gyro unit off, 0x0A03 no star-tracker reference, 0x0A04 rate too high, 0x0A05 already running, 0x0A06 preconditions lost mid-run, 0x0A07 abort with nothing running | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_result | — | Outcome of the last gyro calibration attempt: 0=never run, 1=SUCCESS, 2=FAILED/ABORTED | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_state | — | Gyro bias calibration state: 0=IDLE, 1=RUNNING, 2=COMPLETE, 3=ABORTED | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_enabled | — | Gyroscope enabled (0=off, 1=on) | — | — | AOCS | — |
| aocs.gyro_saturated | — | 1 = at least one gyro channel is at its measurement-range limit (rate knowledge lost on that axis) | — | — | AOCS | — |
| aocs.gyro_temp | °C | Gyroscope assembly temperature | 0 to 50 | −10 to 60 | AOCS | CTG-025 |
| aocs.gyro_units_mask | — | Per-unit gyro power state as a bitmask: bit0 = X unit, bit1 = Y, bit2 = Z. 0x07 = all three on. Tells the operator WHICH unit is off, which the aocs.gyro_units_on count cannot | — | — | AOCS | — |
| aocs.gyro_units_on | — | Number of gyro units powered. 0 = the MEKF has no rate reference and coasts on CSS+MAG only | — | — | AOCS | — |
| aocs.h_body_mag | N·m·s | /h_body/ | — | — | AOCS_DETERMINATION | — |
| aocs.h_body_nms | N·m·s | Magnitude of the stored BODY momentum /A.h_wheel/ — the quantity a magnetic dump actually removes | — | — | AOCS | — |
| aocs.h_body_x | N·m·s | VECTOR wheel momentum in body frame X | — | — | AOCS_DETERMINATION | — |
| aocs.h_body_y | N·m·s | Vector wheel momentum Y | — | — | AOCS_DETERMINATION | — |
| aocs.h_body_z | N·m·s | Vector wheel momentum Z | — | — | AOCS_DETERMINATION | — |
| aocs.h_env_frac | % | Momentum envelope usage (most-loaded wheel), monitored by S12 for auto-desat | 0 to 70 | 0 to 90 | AOCS_DETERMINATION | CTG-007 |
| aocs.knowledge_err_3sig | arcsec | Attitude knowledge error 3σ from √(trace P_att) — MEKF covariance | — | — | AOCS_DETERMINATION | — |
| aocs.mag_enabled | — | Magnetometer valid/enabled (0=off, 1=valid) | — | — | AOCS | — |
| aocs.mag_field_total | nT | Magnetometer total field magnitude | — | — | AOCS | — |
| aocs.mag_x | nT | Measured body-frame field Bx (noisy, failure-affected; 0 when invalid — see aocs.mag_enabled) | — | — | AOCS | — |
| aocs.mag_y | nT | Measured body-frame field By | — | — | AOCS | — |
| aocs.mag_z | nT | Measured body-frame field Bz | — | — | AOCS | — |
| aocs.mode | — | — | — | — | AOCS | — |
| aocs.mode_demoted | — | 1 = the spacecraft is NOT in its commanded mode (transient or automatic demotion in progress) | — | — | AOCS | — |
| aocs.momentum_saturation_pct | % | Total momentum as percentage of max | — | — | AOCS | — |
| aocs.mtq_dipole_x | A·m² | Commanded MTQ dipole X | — | — | AOCS_DETERMINATION | — |
| aocs.mtq_dipole_y | A·m² | Commanded MTQ dipole Y | — | — | AOCS_DETERMINATION | — |
| aocs.mtq_dipole_z | A·m² | Commanded MTQ dipole Z | — | — | AOCS_DETERMINATION | — |
| aocs.mtq_enabled | — | Magnetorquer enabled (0=off, 1=on) | — | — | AOCS | — |
| aocs.mtq_x_duty | % | Magnetorquer X duty cycle | — | — | AOCS | — |
| aocs.mtq_y_duty | % | Magnetorquer Y duty cycle | — | — | AOCS | — |
| aocs.mtq_z_duty | % | Magnetorquer Z duty cycle | — | — | AOCS | — |
| aocs.nadir_body_x | — | Nadir unit vector in body frame X (from the estimated attitude) | — | — | AOCS_DETERMINATION | — |
| aocs.nadir_body_y | — | Nadir unit vector in body frame Y | — | — | AOCS_DETERMINATION | — |
| aocs.nadir_body_z | — | Nadir unit vector in body frame Z | — | — | AOCS_DETERMINATION | — |
| aocs.pointing_frame | — | 0=INERTIAL, 1=LVLH_NADIR, 2=TARGET_TRACK, 3=SUN | — | — | AOCS_DETERMINATION | — |
| aocs.pointing_limits_valid | — | Attitude-error limit validity: 1 = wheel-controlled hold (NOMINAL, FINE_POINT, INERTIAL), the aocs.att_error limits and its S12 monitor are checked; 0 = unchecked (DETUMBLE, COARSE_SUN, SAFE, DESAT, SLEW) | — | — | AOCS | — |
| aocs.power_w | W | AOCS suite power draw by mode (COARSE 4 / NOMINAL 9 / FINE 15 W); EPS bills the aocs_wheels line from this | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_1 | — | Estimated quaternion X (MEKF — what the FSW believes) | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_2 | — | Estimated quaternion Y | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_3 | — | Estimated quaternion Z | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_4 | — | Estimated quaternion W (scalar) | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_w | — | Commanded reference quaternion W | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_x | — | Commanded reference quaternion X | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_y | — | Commanded reference quaternion Y | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_z | — | Commanded reference quaternion Z | — | — | AOCS_DETERMINATION | — |
| aocs.rate_est_x | °/s | Bias-corrected rate estimate X | — | — | AOCS_DETERMINATION | — |
| aocs.rate_est_y | °/s | Bias-corrected rate estimate Y | — | — | AOCS_DETERMINATION | — |
| aocs.rate_est_z | °/s | Bias-corrected rate estimate Z | — | — | AOCS_DETERMINATION | — |
| aocs.rate_pitch | °/s | Pitch rate | −0.5 to 0.5 | −2 to 2 | AOCS | CTG-002 |
| aocs.rate_roll | °/s | Roll rate | −0.5 to 0.5 | −2 to 2 | AOCS | CTG-002 |
| aocs.rate_stability_3sig | °/s | Rate-error jitter metric over the last 60 s | — | — | AOCS_DETERMINATION | — |
| aocs.rate_yaw | °/s | Yaw rate | −0.5 to 0.5 | −2 to 2 | AOCS | CTG-002 |
| aocs.rw1_current | A | Reaction wheel 1 current | — | — | AOCS | — |
| aocs.rw1_enabled | — | Reaction wheel 1 enabled | — | — | AOCS | — |
| aocs.rw1_speed | rpm | Reaction wheel 1 speed | −5000 to 5000 | −5500 to 5500 | AOCS | CTG-007 |
| aocs.rw1_temp | °C | — | 0 to 60 | −5 to 70 | AOCS | CTG-007 |
| aocs.rw2_current | A | Reaction wheel 2 current | — | — | AOCS | — |
| aocs.rw2_enabled | — | Reaction wheel 2 enabled | — | — | AOCS | — |
| aocs.rw2_speed | rpm | — | — | — | AOCS | — |
| aocs.rw2_temp | °C | — | — | — | AOCS | — |
| aocs.rw3_current | A | Reaction wheel 3 current | — | — | AOCS | — |
| aocs.rw3_enabled | — | Reaction wheel 3 enabled | — | — | AOCS | — |
| aocs.rw3_speed | rpm | — | — | — | AOCS | — |
| aocs.rw3_temp | °C | — | — | — | AOCS | — |
| aocs.rw4_current | A | Reaction wheel 4 current | — | — | AOCS | — |
| aocs.rw4_enabled | — | Reaction wheel 4 enabled | — | — | AOCS | — |
| aocs.rw4_speed | rpm | — | — | — | AOCS | — |
| aocs.rw4_temp | °C | — | — | — | AOCS | — |
| aocs.rw_cmd_sum | N·m | RW command sum diagnostic | — | — | On request | — |
| aocs.settle_time_s | s | Time since last mode/target change until inside the gate | — | — | AOCS_DETERMINATION | — |
| aocs.slew_progress | % | Slew maneuver progress percentage | — | — | AOCS | — |
| aocs.slew_state | — | Slew state (0=IDLE, 1=SLEWING, 2=SETTLING, 3=COMPLETE) | — | — | On request | — |
| aocs.slew_time_remaining | s | Time remaining in active slew maneuver | — | — | AOCS | — |
| aocs.st1_num_stars | — | Star tracker 1 tracked star count | — | — | AOCS | — |
| aocs.st1_status | — | Star tracker 1 status (0=off,1=boot,2=tracking,3=blind,4=failed) | — | — | AOCS | — |
| aocs.st2_num_stars | — | Star tracker 2 tracked star count | — | — | AOCS | — |
| aocs.st2_status | — | Star tracker 2 status (0=off,1=boot,2=tracking,3=blind,4=failed) | — | — | AOCS | — |
| aocs.st_selected | — | Selected star tracker (1 or 2) | — | — | AOCS | — |
| aocs.submode | — | AOCS sub-mode | — | — | AOCS | — |
| aocs.sun_body_x | — | Sun vector body X (from CSS composite) | — | — | On request | — |
| aocs.sun_body_y | — | Sun vector body Y (from CSS composite) | — | — | On request | — |
| aocs.sun_body_z | — | Sun vector body Z (from CSS composite) | — | — | On request | — |
| aocs.time_in_mode | s | Time in current AOCS mode | — | — | AOCS | — |
| aocs.total_momentum | N·m·s | Total system angular momentum | 0 to 0.018 | 0 to 0.03 | AOCS | CTG-007 |
| aocs.total_pointing_err_3sig | ° | RSS of knowledge + control error | — | — | AOCS_DETERMINATION | — |
| aocs.wheels_commissioned | — | Latched 1 once >=3 wheels have been simultaneously enabled; cleared by an AOCS power-down. Lets FDIR tell a double wheel failure apart from an uncommissioned bus | — | — | AOCS | — |
| aocs.wheels_enabled | — | Number of enabled reaction wheels | — | — | On request | — |

### Thermal control (TCS)

**Table B.4** — Thermal control (TCS): telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| tcs.cooler_fpa | — | — | — | — | TCS | — |
| tcs.decontamination_active | — | Decontamination heating active (0=no, 1=yes) | — | — | TCS | — |
| tcs.fpa_cooler_floor_c | °C | Coldest FPA temperature the cooler can hold at the present sink and load | — | — | On request | — |
| tcs.fpa_cooler_margin_k | K | Commanded FPA setpoint minus achievable floor; <= 0 means the setpoint is out of reach | — | — | On request | — |
| tcs.fpa_limits_valid | — | FPA limit validity: 1 = payload powered (mode >= 1) or FPA cooler / decontamination running, the FPA monitors are checked; 0 = unchecked (uncooled imager in survival) | — | — | TCS | — |
| tcs.htr_battery | — | — | — | — | TCS | — |
| tcs.htr_duty_battery | % | Battery heater duty cycle | — | — | TCS | — |
| tcs.htr_duty_obc | % | OBC heater duty cycle | — | — | TCS | — |
| tcs.htr_duty_thruster | % | Thruster catalyst-bed heater duty cycle (real 12 W catbed heater) | — | — | On request | — |
| tcs.htr_obc | — | — | — | — | TCS | — |
| tcs.htr_thruster | — | Iodine reservoir heater state (20 W, EPS prop line) | — | — | On request | — |
| tcs.htr_total_power | W | Total heater power consumption | 0 to 12.5 | 0 to 14 | TCS | CTG-004 |
| tcs.setpoint_bat | °C | Battery heater setpoint | — | — | On request | — |
| tcs.setpoint_obc | °C | OBC heater setpoint | — | — | On request | — |
| tcs.temp_battery | °C | — | 2 to 40 | 0 to 45 | TCS | CTG-004 |
| tcs.temp_fpa | °C | — | −22 to 14 (checked only while tcs.fpa_limits_valid allows) | −25.5 to 17.5 | TCS | CTG-004 |
| tcs.temp_obc | °C | — | −10 to 60 | −20 to 70 | TCS | CTG-004 |
| tcs.temp_panel_mx | °C | — | — | — | TCS | — |
| tcs.temp_panel_mx_ilm | °C | -X panel temperature (illumination-coupled) | — | — | On request | — |
| tcs.temp_panel_my | °C | — | — | — | TCS | — |
| tcs.temp_panel_my_ilm | °C | -Y panel temperature (illumination-coupled) | — | — | On request | — |
| tcs.temp_panel_mz | °C | — | — | — | TCS | — |
| tcs.temp_panel_mz_ilm | °C | -Z panel temperature (illumination-coupled) | — | — | On request | — |
| tcs.temp_panel_px | °C | — | — | — | TCS | — |
| tcs.temp_panel_px_ilm | °C | +X panel temperature (illumination-coupled) | — | — | On request | — |
| tcs.temp_panel_py | °C | — | — | — | TCS | — |
| tcs.temp_panel_py_ilm | °C | +Y panel temperature (illumination-coupled) | — | — | On request | — |
| tcs.temp_panel_pz | °C | — | — | — | TCS | — |
| tcs.temp_panel_pz_ilm | °C | +Z panel temperature (illumination-coupled) | — | — | On request | — |
| tcs.temp_radiator_n | °C | Radiator North temp (first-order proxy off the -Z panel) | — | — | On request | — |
| tcs.temp_radiator_s | °C | Radiator South temp (first-order proxy off the -Z panel) | — | — | On request | — |
| tcs.temp_regulation_margin | °C | Minimum margin of any regulated zone (battery/OBC/FPA) to its alarm band; negative = out of band | — | — | On request | — |
| tcs.temp_thruster | °C | Iodine reservoir temperature (propulsion arm interlock >= 80 C, limit 110 C) | — | — | On request | — |
| tcs.thermal_gradient | °C | Thermal gradient (max-min temperature between all zones) | — | — | TCS | — |

### On-board data handling (OBDH)

**Table B.5** — On-board data handling (OBDH): telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| obdh.active_bus | — | Active CAN bus (0=A, 1=B) | — | — | Platform | — |
| obdh.active_obc | — | Active OBC unit (0=A, 1=B) | — | — | Platform, Beacon | — |
| obdh.alarm_buf_fill | % | S15 store 4 (Alarm_Store) fill — same value as TM[15,13] for store 4 | 0 to 80 | 0 to 95 | Platform | CTG-016 |
| obdh.boot_count_a | — | Total boot count for OBC-A | — | — | On request | — |
| obdh.boot_count_b | — | Total boot count for OBC-B | — | — | On request | — |
| obdh.boot_state | — | Application boot state (0=BOOTLOADER idle, 1=VERIFYING image CRC, 2=APPLICATION running, 3=FAILED — last boot failed its CRC) | — | — | Platform | — |
| obdh.boot_time_remaining_s | s | Seconds left in the OBC_BOOT_APP CRC verification window (0 when no boot is in flight) | — | — | Platform | — |
| obdh.bus_a_status | — | Bus A status (0=OK, 1=ERROR) | — | — | Platform | — |
| obdh.bus_b_status | — | Bus B status (0=OK, 1=ERROR) | — | — | Platform | — |
| obdh.can_bus_status | — | CAN bus status (0=offline, 1=nominal, 2=degraded) | — | — | On request | — |
| obdh.cpu_load | % | — | 0 to 85 | 0 to 98 | Platform | CTG-010 |
| obdh.event_buf_fill | % | S15 store 2 (Event_Store) fill — same value as TM[15,13] for store 2 | 0 to 80 | 0 to 95 | Platform | CTG-016 |
| obdh.heap_usage | % | Heap memory usage | 0 to 80 | 0 to 95 | Platform | CTG-010 |
| obdh.hktm_buf_fill | % | S15 store 1 (HK_Store) fill — same value as TM[15,13] for store 1 | 0 to 80 | 0 to 95 | Platform | CTG-016 |
| obdh.last_reboot_cause | — | Last reboot cause (0=none,1=commanded,2=watchdog,3=memory,4=switchover) | — | — | On request | — |
| obdh.last_tc_error_code | — | S1 failure code of the most recently refused telecommand (0=none since boot; see FAILURE_CODES) | — | — | Platform | — |
| obdh.mem_errors | — | Memory error count (correctable + uncorrectable) | — | — | Platform | — |
| obdh.mmm_used | % | — | — | — | Platform | — |
| obdh.mode | — | — | — | — | Platform, Beacon | — |
| obdh.obc_b_status | — | Backup OBC status (0=OFF, 1=STANDBY) | — | — | Platform | — |
| obdh.obc_time | s | Onboard CUC time (seconds since epoch) | — | — | Platform | — |
| obdh.obc_time_fine | — | Onboard CUC sub-second, units of 1/65536 s (~15.26 us) | — | — | Platform | — |
| obdh.reboot_count | — | — | 0 to 2 | 0 to 5 | Platform, Beacon | CTG-011 |
| obdh.scrub_progress | % | Memory scrub progress | — | — | Platform | — |
| obdh.seu_count | — | Single-event upset counter | 0 to 10 | 0 to 50 | Platform | CTG-016 |
| obdh.stack_usage | % | Stack memory usage | 0 to 80 | 0 to 95 | Platform | CTG-010 |
| obdh.storage_fill | % | Mass-memory unit usage (mirror of obdh.mmm_used) — NOT an S15 store fill | — | — | On request | — |
| obdh.sw_image | — | Running image (0=bootloader, 1=application) | — | — | Platform, Beacon | — |
| obdh.sw_version | — | Software version | — | — | On request | — |
| obdh.task_count | — | Active OS task count | — | — | Platform | — |
| obdh.tc_acc_count | — | — | — | — | Platform | — |
| obdh.tc_rej_count | — | — | — | — | Platform | — |
| obdh.tc_rx_count | — | — | — | — | Platform | — |
| obdh.temp | °C | — | — | — | On request | — |
| obdh.time_ref | — | Onboard time reference (0=NONE, 1=GROUND, 2=GPS, 3=HOLDOVER) | — | — | Platform | — |
| obdh.time_since_sync_s | s | Onboard seconds since the last successful time sync; saturates rather than wrapping. 4294967295 (0xFFFFFFFF) = never synced | 0 to 43200 | 0 to 86400 | Platform | NOM-008 |
| obdh.tm_pkt_count | — | — | — | — | Platform | — |
| obdh.uptime | s | — | — | — | Platform | — |

### Telemetry, tracking and command (TT&C)

**Table B.6** — Telemetry, tracking and command (TT&C): telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| ttc.antenna_deployed | — | Antenna deployment status (0=stowed, 1=deployed) | — | — | TTC | — |
| ttc.antenna_deployment_ready | — | Antenna deployment ready (pyro continuity OK; 0=fault, 1=ready) | — | — | On request | — |
| ttc.antenna_deployment_sensor | — | Antenna deployment sensor status (0=unknown, 1=stowed, 2=deployed, 3=partial/jammed) | — | — | TTC | — |
| ttc.beacon_dl_freq | MHz | UHF beacon downlink frequency (435-438 MHz amateur-satellite segment; 437.5 MHz as flown) | — | — | On request | — |
| ttc.beacon_mode | — | Beacon mode active (0=no, 1=yes) | — | — | TTC | — |
| ttc.beacon_tx_on | — | UHF beacon transmitter commanded on (TTC_BEACON_TX_ON/OFF, S8 funcs 97/98). 0=off, 1=on | — | — | On request | — |
| ttc.beacon_tx_power | W | UHF beacon RF output (1.0 W = 30 dBm, EnduroSat UHF Type II typical). 0 W when the beacon transmitter is commanded off | — | — | On request | — |
| ttc.bit_sync | — | Bit sync (0=no, 1=yes) | — | — | TTC | — |
| ttc.carrier_lock | — | Carrier lock (0=no, 1=yes) | — | — | TTC | — |
| ttc.cmd_auth_status | — | Command authentication (0=disabled, 1=enabled, 2=locked) | — | — | TTC | — |
| ttc.cmd_decode_timer | s | Dedicated command channel timer (15 min countdown) | — | — | TTC | — |
| ttc.cmd_rx_count | — | Total received command counter | — | — | TTC | — |
| ttc.doppler_hz | Hz | Doppler shift on downlink | — | — | TTC | — |
| ttc.downlink_mode | — | DOWNLINK / payload-dump mode (TTC_SET_DOWNLINK_MODE). 0=off, 1=on. This is the mode gate on the HIGH tier | 0 to 1 | 0 to 1 | TTC | CTG-003 |
| ttc.eirp_dbw | dBW | Live S-band EIRP at the COMMANDED PA power = eirp_dbw + 10*log10(P/pa_ref_power_w). Moves 3.01 dB down at LOW and 3.98 dB up at HIGH — the proof that TTC_SET_TX_POWER reaches the link and not just telemetry ttc.tx_fwd_power | — | — | On request | — |
| ttc.frame_sync | — | Frame sync (0=no, 1=yes) | — | — | TTC | — |
| ttc.link_status | — | — | — | — | TTC | — |
| ttc.mode | — | — | — | — | TTC | — |
| ttc.modulation_mode | — | Modulation scheme (0=BPSK, 1=QPSK, 2=8PSK, 3=OQPSK) | — | — | On request | — |
| ttc.pa_on | — | PA status (0=off, 1=on) | — | — | TTC, Beacon | — |
| ttc.pa_temp | °C | Power amplifier temperature | 0 to 55 | −10 to 65 | TTC | CTG-004 |
| ttc.ranging_status | — | Ranging active (0=no, 1=yes) | — | — | TTC | — |
| ttc.time_since_last_tc | s | On-board command-loss timer: seconds since the OBC last accepted a telecommand (restarts on every TC acceptance). Every cmd_loss_switch_timeout_s (24 h, 48 h, ...) event CMD_LOSS_TIMEOUT fires and event-action rule 4003 switches to the other transponder (FDIR TTC-01) | — | — | On request | — |
| ttc.tm_data_rate | bit/s | Active TM information rate (SAFE 1000 / LOW 16000 / HIGH 128000) | 16000 to 128000 | 900 to 130000 | TTC | CTG-003 |
| ttc.tm_symbol_rate | Bd | Symbol rate now on air = active bit rate / bits-per-symbol. 16 kBd at LOW (BPSK), 64 kBd at HIGH (QPSK) — the tier step is visible on the radio | 16000 to 64000 | 900 to 65000 | TTC | CTG-003 |
| ttc.tm_tier | — | ACTIVE TM rate tier index (0=SAFE 1 kbps, 1=LOW 16 kbps, 2=HIGH 128 kbps) — what is on air now, after the permission gates | 1 to 2 | −1 to 2.5 | TTC | CTG-003 |
| ttc.tm_tier_cmd | — | COMMANDED TM rate tier index (TTC_SET_DATA_RATE). Differs from ttc.tm_tier whenever a gate demotes the active tier | 1 to 2 | −1 to 2.5 | TTC | CTG-003 |
| ttc.total_bytes_rx | byte | Total bytes received this pass | — | — | TTC | — |
| ttc.total_bytes_tx | byte | Total bytes transmitted this pass | — | — | TTC | — |
| ttc.tx_active | — | S-band prime downlink radiating (0=inhibited, 1=transmitting). AND of: PA on and not in thermal shutdown, transponder alive, EPS ttc_tx line on, station in view. This is the gate on every TM packet except the UHF beacon's SID 11 | — | — | TTC | — |
| ttc.tx_fwd_power | dBm | Transmit forward power | — | — | TTC | — |
| ttc.tx_gate_status | — | Downlink gate breakdown, SET bit = permissive: bit0 PA on, bit1 EPS ttc_tx line on, bit2 station in view, bit3 S-band radiating, bit4 UHF beacon TX commanded on, bit5 UHF beacon radiating, bit6 S-band antenna deployed, bit7 beacon MODE off. 0xDF = transmitting normally | — | — | On request | — |
| ttc.xpdr_temp | °C | — | — | — | TTC | — |

### Payload

**Table B.7** — Payload: telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| payload.active_bands | — | Number of active spectral bands | — | — | On request | — |
| payload.att_error_deg | ° | Attitude error used for quality calculation | — | — | On request | — |
| payload.band_enable_mask | — | Spectral band enable bitmask (bits 0-3: blue/green/red/nir) | — | — | On request | — |
| payload.bias_frame_cnt | — | Flat/bias frames acquired in the current/last calibration | — | — | On request | — |
| payload.cal_abort_reason | — | Why the last calibration stopped (0=none/completed, 1=detector unpowered, 2=shutter moved, 3=lamp state changed, 4=FPA left its band, 5=operator abort) | — | — | Payload | — |
| payload.cal_flag | — | Calibration active flag (mirror of payload.calibration_active) | — | — | On request | — |
| payload.cal_lamp_on | — | Calibration lamp status (0=off, 1=on) | — | — | Payload | — |
| payload.cal_mode | — | Requested calibration phase set (0=DARK, 1=FLAT, 2=BOTH) | — | — | Payload | — |
| payload.cal_valid_mask | — | Bands with BOTH a bias and a gain coefficient (bits 0-3 blue/green/red/nir; 0x0F = fully calibrated) | — | — | Payload | — |
| payload.calibration_active | — | Calibration active (0=no, 1=yes) | — | — | Payload | — |
| payload.calibration_progress | % | Calibration progress percentage | — | — | Payload | — |
| payload.checksum_errors | — | — | — | — | Payload | — |
| payload.compression_algo | — | Compression algorithm (0=none, 1=CCSDS-121, 2=CCSDS-122, 3=CCSDS-123) | — | — | On request | — |
| payload.compression_ratio | — | Image compression ratio | — | — | Payload | — |
| payload.cooler_floor_c | °C | Coldest FPA temperature the cooler can hold at the present sink and load | — | — | Payload | — |
| payload.cooler_margin_k | K | Commanded setpoint minus achievable floor; <= 0 means the setpoint is out of reach | — | — | Payload | — |
| payload.cooler_pwr | W | — | — | — | Payload | — |
| payload.dark_frame_cnt | — | Dark frames acquired in the current/last calibration | — | — | On request | — |
| payload.detector_temp | °C | CCD/CMOS detector temperature | −22 to 14 (checked only while tcs.fpa_limits_valid allows) | −25.5 to 17.5 | Payload | CTG-006 |
| payload.duty_cycle_pct | % | Imaging duty cycle | — | — | On request | — |
| payload.filter_pos | — | Filter wheel position (0=CLEAR, 1=ND2, 2=DIFFUSER, 3=DARK) | — | — | On request | — |
| payload.fpa_ready | — | FPA temperature in range (0=no, 1=yes) | — | — | Payload | — |
| payload.fpa_setpoint | °C | FPA cooler regulation setpoint (PAYLOAD_COOLER_SETPOINT readback) | — | — | On request | — |
| payload.fpa_temp | °C | — | −22.5 to 13.5 (checked only while tcs.fpa_limits_valid allows) | −26 to 17 | Payload | CTG-006 |
| payload.gain_code | × | Detector gain (PAYLOAD_SET_GAIN readback) | — | — | On request | — |
| payload.gsd_m | m | Ground sample distance (33.4 m at 513 km = h * pitch / focal length; swath / 8192 px) | — | — | On request | — |
| payload.image_count | — | — | — | — | Payload | — |
| payload.imager_temp | °C | Imager electronics temperature | — | — | Payload | — |
| payload.int_time_blue | ms | Blue band integration time | — | — | On request | — |
| payload.int_time_green | ms | Green band integration time | — | — | On request | — |
| payload.int_time_nir | ms | NIR band integration time | — | — | On request | — |
| payload.int_time_red | ms | Red band integration time | — | — | On request | — |
| payload.integration_ms | ms | Integration time setting (average of 4 bands; PAYLOAD_SET_INTEGRATION_TIME readback) | — | — | On request | — |
| payload.integration_time | ms | Detector integration time | — | — | On request | — |
| payload.integration_time_ms | ms | Detector integration time (average of all bands) | — | — | Payload | — |
| payload.last_calibration_time | s | Timestamp of last calibration completion | — | — | Payload | — |
| payload.last_scene_id | — | Last captured scene ID | — | — | Payload | — |
| payload.mem_segments_bad | — | Number of bad memory segments | — | — | Payload | — |
| payload.mem_total_mb | MB | Total payload memory | — | — | Payload | — |
| payload.mem_used_mb | MB | Used payload memory | — | — | Payload | — |
| payload.mode | — | — | — | — | Payload | — |
| payload.product_count | — | Number of image products held in the catalogue | — | — | Payload | — |
| payload.product_mb | MB | Volume occupied by CATALOGUED image products (distinct from mem_used_mb, which includes the store's pre-existing fill) | — | — | Payload | — |
| payload.readout_active | — | 1 while a commanded strip is being read out (imaging no longer produces data on its own) | — | — | Payload | — |
| payload.scene_entropy | — | Scene entropy estimate for compression | — | — | On request | — |
| payload.scene_id | — | Current scene ID (PAYLOAD_SET_SCENE readback; PAYLOAD_CAPTURE overwrites) | — | — | On request | — |
| payload.shutter_pos | — | Shutter position (0=closed, 1=open) | — | — | On request | — |
| payload.store_used | % | — | — | — | Payload | — |
| payload.swath_width_km | km | Ground swath width (~273 km at the 513 km mean altitude; 2*h*tan(FOV/2), FOV 29.856 deg from the payload optics) | — | — | On request | — |
| payload.transfer_active | — | S13 transfer active (0=no, 1=yes) | — | — | Payload | — |
| payload.transfer_progress | % | S13 transfer progress percentage | — | — | Payload | — |

### Propulsion

**Table B.8** — Propulsion: telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| prop.abort_reason | — | Last abort: 0=none, 1=att_err, 2=low_flow (reservoir cold / iodine depleted), 3=reservoir_overtemp, 4=low_SoC/shed, 5=eclipse, 6=ground, 7=timeout, 8=beam_fault (grid short / neutraliser) | — | — | PROP | — |
| prop.arm_inhibit_mask | — | Bitmask of interlocks blocking arm: b0 reservoir cold, b1 reservoir hot, b2 iodine, b3 AOCS mode, b4 att err, b5 SoC, b6 phase, b7 eclipse, b8 neutraliser, b9 inhibit latched, b10 no burn loaded | — | — | PROP | — |
| prop.beam_current | mA | Ion beam current (about 12 mA while firing in N1; 0 otherwise) | — | — | PROP | — |
| prop.burn_count | — | Completed/aborted firing count | — | — | PROP | — |
| prop.burn_dv_achieved | m/s | Achieved delta-V, last arc (post-burn OD cross-check) | — | — | PROP | — |
| prop.burn_dv_cmd | m/s | Commanded arc delta-V | — | — | PROP | — |
| prop.burn_status | — | Burn status: 0=idle, 1=armed, 2=igniting/firing, 3=complete, 4=aborted | — | — | PROP | — |
| prop.burn_time_cmd | s | Predicted firing duration of the loaded arc (excludes the 60 s ignition) | — | — | PROP | — |
| prop.burn_time_elapsed | s | Elapsed firing time of the current arc | — | — | PROP | — |
| prop.dv_accum | m/s | Accumulated delta-V, lifetime (NOM-013 'dv vs plan') | — | — | PROP | — |
| prop.dv_remaining | m/s | Tsiolkovsky remaining delta-V on the usable iodine (CTG-028 usable envelope) | 40 to 400 | 10 to 400 | PROP | CTG-028 |
| prop.grid_voltage | V | Screen-grid high voltage (1100 V while firing; 0 otherwise) | — | — | PROP | — |
| prop.isp_est | s | Specific impulse at the locked flow (1165 s design; falls with thrust degradation) | 900 to 3000 | 600 to 3000 | PROP | CTG-028 |
| prop.neut_a_state | — | Neutraliser A: 0=off, 1=emitting, 2=failed | — | — | PROP | — |
| prop.neut_b_state | — | Neutraliser B: 0=off, 1=emitting, 2=failed | — | — | PROP | — |
| prop.neut_select | — | Neutraliser selected for the next ignition: 0=A, 1=B | — | — | PROP | — |
| prop.power_draw | W | Live propulsion power draw (PPU 2 W standby, 35 W ignition, 60 W firing, + 20 W reservoir heater) — the EPS prop line bills this | — | — | On request | — |
| prop.propellant_mass | g | Iodine remaining (378 g at BOL; 19 g unusable residual) | 40 to 379 | 19 to 379 | PROP | CTG-028 |
| prop.propellant_pct | % | Iodine remaining, percent of load | — | — | PROP | — |
| prop.reservoir_vapour | kPa | Iodine vapour pressure in the reservoir, from its temperature (about 2 kPa at 80 C, 6 kPa at 100 C) | — | — | PROP | — |
| prop.sc_mass | kg | Spacecraft mass m_dry + m_iodine (12.378 BOL -> 12.019 at the residual) | — | — | PROP | — |
| prop.state | — | Propulsion state: 0=SAFED, 1=ARMED, 2=FIRING, 3=INHIBIT, 4=IGNITION | — | — | PROP | — |
| prop.tank_temp | °C | Iodine reservoir temperature (mirror of tcs.temp_thruster; arm >= 80 C, limit 110 C) | −20 to 105 | −30 to 110 | PROP | CTG-028 |
| prop.thrust_est | mN | Thrust the PPU locks to in the selected mode incl. degradation (N1 0.80, LOW 0.35 mN); physical thrust only while FIRING | — | — | PROP | — |
| prop.total_on_time | s | Cumulative beam-on time (rated life about 1500 h) | — | — | PROP | — |

### Spacecraft-level status

**Table B.9** — Spacecraft-level status: telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| sat.mode | — | Derived spacecraft mode — identical to sc_mode (0=SAFE, 1=NOMINAL, 2=SCIENCE, 3=EMERGENCY) | — | — | On request | — |

### FDIR status

**Table B.10** — FDIR status: telemetry parameters

| Parameter | Unit | Description | Yellow | Red | Packet | Card |
|---|---|---|---|---|---|---|
| fdir.active_alarms | — | Number of active alarms | — | — | Platform | — |
| fdir.critical_alarms | — | Number of critical alarms | — | — | Platform | — |
| fdir.high_alarms | — | Number of high-severity alarms | — | — | Platform | — |
| fdir.level | — | FDIR alert level (0=nominal, 1=caution, 2=warning, 3=critical) | — | — | Platform | — |

## B.2 Ground-derived quantities

These values are not measured on board. The ground computes them from received telemetry, the orbit prediction, the station's receiver or the procedure runner, and displays them beside the telemetry. They can be limit-checked on the ground, but no on-board monitor or rule can use them.

**Table B.11** — Ground-derived quantities

| Quantity | Unit | Description | Yellow | Red |
|---|---|---|---|---|
| aocs.solar_beta | ° | Solar beta angle | — | — |
| aocs.time_to_mom_70pct | s | Time until aocs.momentum_saturation_pct reaches 70% (the fine_ready bit-4 / desat-planning threshold) at the current archive slope | — | — |
| contact.current_gs | — | Current ground station index (ground: orbit propagation against the station list) | — | — |
| contact.in_contact | — | Currently in contact (ground: elevation above the station mask) | — | — |
| contact.time_to_aos | s | Time to acquisition of signal (ground: next contact window) | — | — |
| eps.soc_at_eclipse_exit_pred | % | Predicted battery SoC at eclipse exit (ground: archive SoC slope projected over time_to_eclipse_exit; valid only in eclipse) | — | — |
| eps.time_to_soc_yellow | s | Time until eps.bat_soc crosses its ground yellow-low at the current archive slope (valid only while falling) | — | — |
| obdh.time_offset_ms | ms | Measured on-board minus ground clock offset (spacecraft CUC vs sim time), in milliseconds | — | — |
| obdh.time_to_buf_full | s | Worst-case time until an OBDH store (HK/event/alarm buffer fill) reaches 100% at the current archive slope | — | — |
| proc.current_step | — | Current procedure step number | — | — |
| proc.progress | % | Procedure execution progress | — | — |
| proc.state | — | Procedure state (0=idle, 1=running, 2=paused, 3=complete, 4=aborted) | — | — |
| proc.total_steps | — | Total number of procedure steps | — | — |
| prop.reservoir_ready_eta | s | Time until the iodine reservoir temperature reaches interlocks.reservoir_min_c at the current archive warm-up slope | — | — |
| prop.sma_km | km | Semi-major axis from the active (post-burn) element set | — | — |
| ttc.active_gs | — | Active ground station: 1-based index into the station list, 0 = out of contact | — | — |
| ttc.agc_level | dB | Automatic gain control level | — | — |
| ttc.beacon_active | — | UHF beacon actually radiating to a station now (commanded on AND in contact AND its link closes). Independent of ttc.tx_active by construction — that independence is the reason the beacon is a second box | — | — |
| ttc.beacon_link_margin | dB | UHF beacon link margin against its OWN budget: 437.5 MHz, 1 W into a 0 dBi dipole, 1 kbps, conv+RS, to a -8 dB/K Yagi station. Typically ~27 dB — compare with the S-band LOW rung's ~46 dB and read off where the difference comes from | — | — |
| ttc.ber | — | Bit error rate (log10 scale, e.g. -6 = 1e-6) | — | — |
| ttc.contact_elevation | ° | — | — | — |
| ttc.eb_n0 | dB | Energy per bit to noise density | — | — |
| ttc.link_margin | dB | Downlink margin against the ground link budget | — | — |
| ttc.pass_data_capacity_bytes | bytes | Downlink capacity of the current pass remainder (in contact) or the next predicted pass: active TM tier rate x pass seconds — TC5 input | — | — |
| ttc.pass_fit_ratio | ratio | G3 verdict, one number: downlink backlog bytes / pass_data_capacity_bytes. >1.0 = will NOT fit in the pass at the active tier | — | — |
| ttc.range_km | km | — | — | — |
| ttc.range_rate | m/s | Range rate to ground station | — | — |
| ttc.rssi | dBm | Downlink signal level at the ground antenna | — | — |

## B.3 Housekeeping packets

Periodic housekeeping is grouped into the packets below (PUS service 3). The interval is the default generation period; the ground can change it, and the downlink rate decides how much of it reaches the ground during a pass.

**Table B.12** — Housekeeping packets

| Packet | Default interval | Parameters |
|---|---|---|
| EPS | 1 s | 52 |
| EPS Power Management | 8 s | 15 |
| AOCS | 4 s | 76 |
| TCS | 60 s | 18 |
| Platform | 8 s | 36 |
| Payload | 8 s | 29 |
| TTC | 8 s | 25 |
| AOCS_DETERMINATION | 4 s | 42 |
| PROP | 8 s | 24 |
| Beacon | 30 s | 7 |
| GPS_NAV | 8 s | 12 |

## B.4 Events

Events are reported by PUS service 5 with one of four severities: information, and low, medium or high. A high-severity event raises an alarm on the ground. Events are also the triggers of many event-action rules (B.6).

**Table B.13** — Events

| Event | Subsystem | Severity | Meaning | Card |
|---|---|---|---|---|
| AOS | Orbit | Info | Acquisition of Signal | — |
| LOS | Orbit | Info | Loss of Signal | — |
| ECLIPSE_ENTRY | Orbit | Info | Eclipse entry | — |
| ECLIPSE_EXIT | Orbit | Info | Eclipse exit (sunlight entry) | — |
| EPS_MODE_CHANGE | EPS | Medium | EPS mode transition | — |
| BATTERY_SOC_WARNING | EPS | Medium | Battery SoC below 20% | — |
| BATTERY_SOC_CRITICAL | EPS | High | Battery SoC below 10% | CTG-001 |
| BUS_UNDERVOLTAGE_WARNING | EPS | Medium | Bus voltage below 28.4V (bus under-voltage; load shed begins) | — |
| BUS_UNDERVOLTAGE_CRITICAL | EPS | High | Bus voltage below 27.7V (EPS safe-mode level) | CTG-001 |
| BUS_OVERCURRENT | EPS | High | Bus current exceeds rated limit | CTG-012 |
| LOAD_SHED_STAGE_1 | EPS | Medium | Load shedding stage 1 activated | — |
| LOAD_SHED_STAGE_2 | EPS | Medium | Load shedding stage 2 activated | — |
| LOAD_SHED_STAGE_3 | EPS | High | Load shedding stage 3 activated | CTG-023 |
| BATTERY_OVERTEMP | EPS | Medium | Battery temperature exceeded 45C | — |
| BATTERY_UNDERTEMP | EPS | Low | Battery temperature below -5C | — |
| SOLAR_ARRAY_DEGRADED | EPS | Low | Solar array output below expected | — |
| ECLIPSE_ENTRY_EPS | EPS | Info | Eclipse entry - solar power to zero | — |
| ECLIPSE_EXIT_EPS | EPS | Info | Eclipse exit - solar power resumed | — |
| CHARGE_COMPLETE | EPS | Info | Battery reached 100% SoC | — |
| PDU_OVERCURRENT | EPS | High | Individual power line overcurrent trip | CTG-012 |
| POWER_LINE_SWITCHED | EPS | Info | Power line state change | — |
| EPS_SAFE_MODE_ENTRY | EPS | Medium | EPS entered safe/contingency mode | CTG-005 |
| WING_PY_DEPLOYED | EPS | Info | +Y solar wing deployed successfully | — |
| WING_MY_DEPLOYED | EPS | Info | -Y solar wing deployed successfully | — |
| LOAD_SHED_ACTIVATED | EPS | Medium | Load shedding stage activated | — |
| LOAD_SHED_DEACTIVATED | EPS | Info | Load shedding stage deactivated | — |
| AOCS_MODE_CHANGE | AOCS | Low | AOCS mode transition | — |
| RW_OVERSPEED | AOCS | Medium | Reaction wheel exceeded speed threshold (5000 RPM) | CTG-007 |
| RW_BEARING_DEGRADED | AOCS | Medium | Reaction wheel bearing health < 50% | — |
| ST_BLIND | AOCS | Medium | Star tracker lost lock (blinded by sun) | CTG-008 |
| ST_RECOVERY | AOCS | Info | Star tracker reacquired lock | — |
| MOMENTUM_SATURATION | AOCS | Medium | Reaction wheel momentum > 90% of maximum | CTG-007 |
| ATTITUDE_ERROR_HIGH | AOCS | Medium | Pointing error exceeded threshold | CTG-002 |
| DESATURATION_START | AOCS | Info | Wheel desaturation sequence started | — |
| DESATURATION_COMPLETE | AOCS | Info | Wheel desaturation sequence completed | — |
| GPS_LOCK_LOST | AOCS | Medium | GPS lock lost (degraded or no fix) | CTG-027 |
| GPS_LOCK_ACQUIRED | AOCS | Info | GPS lock acquired (3D+ fix) | — |
| GYRO_BIAS_HIGH | AOCS | Low | Gyroscope bias drift exceeds threshold | — |
| CSS_DEGRADED | AOCS | Medium | Coarse Sun Sensor multiple head failures | — |
| AOCS_FAST_LOOP_BYPASSED | AOCS | Low | AOCS attitude fast loop bypassed/restored (secular fidelity mode above 60x time acceleration) | — |
| AOCS_DESAT_INEFFECTIVE | AOCS | Medium | Desaturation timed out without converging: the dump could not remove the stored body momentum within desaturation.timeout_s. AOCS returns to the pre-desat mode instead of parking in DESAT | — |
| AOCS_MODE_RESTORED | AOCS | Info | AOCS returned to the mode the ground commanded (aocs.commanded_mode) after a transient or an automatic demotion | — |
| AOCS_GYRO_CAL_START | AOCS | Info | Gyro bias calibration started. Aux text carries the commanded averaging duration; progress is aocs.gyro_cal_progress and state aocs.gyro_cal_state | — |
| AOCS_GYRO_CAL_COMPLETE | AOCS | Info | Gyro bias calibration completed. Aux text carries the estimated per-axis bias (also aocs.gyro_cal_bias_x/y/z; the estimate is applied as an on-board compensation, so the residual bias at the gyro output falls to zero while the hardware fault itself is untouched | — |
| AOCS_GYRO_CAL_ABORT | AOCS | Medium | Gyro bias calibration aborted before completion — a precondition was lost (star tracker stopped tracking, a gyro unit was switched off, body rate above the limit) or the operator abandoned it. Reason code in aocs.gyro_cal_reject | — |
| SAFE_MODE_ENTRY | AOCS | Medium | Safe mode entry commanded | — |
| SAFE_MODE_EXIT | AOCS | Info | Safe mode exit commanded | — |
| TCS_OVERTEMP_WARNING | TCS | Medium | Thermal zone temperature above warning threshold | — |
| TCS_OVERTEMP_ALARM | TCS | High | Thermal zone temperature above alarm threshold | — |
| TCS_UNDERTEMP_WARNING | TCS | Medium | Thermal zone temperature below warning threshold | — |
| TCS_UNDERTEMP_ALARM | TCS | High | Thermal zone temperature below alarm threshold | — |
| HEATER_ON | TCS | Info | Heater activated | — |
| HEATER_OFF | TCS | Info | Heater deactivated | — |
| HEATER_STUCK_ON | TCS | High | Heater failure, cannot turn off | — |
| HEATER_STUCK_OFF | TCS | High | Heater failure, cannot turn on | — |
| TCS_MODE_CHANGE | TCS | Low | TCS mode transition (e.g., decontamination) | — |
| THERMAL_RUNAWAY | TCS | High | Temperature rate of change exceeded threshold | — |
| FPA_THERMAL_READY | TCS | Info | FPA temperature reached operational range | — |
| FPA_THERMAL_NOT_READY | TCS | Medium | FPA temperature left operational range | — |
| SEPARATION_TIMER_EXPIRED | OBDH | Medium | Separation timer expired — initial power-on (phase 1 -> 2) | — |
| OBC_BOOTLOADER_STARTED | OBDH | Medium | OBC bootloader started — beacon mode (phase 2 -> 3) | — |
| OBC_APPLICATION_BOOTED | OBDH | Medium | OBC application software booted — LEOP started (phase 3 -> 4) | — |
| OBC_REVERTED_TO_BOOTLOADER | OBDH | High | OBC reboot detected — reverted to bootloader/beacon mode | — |
| MISSION_PHASE_CHANGED | OBDH | Medium | Mission phase declared by ground telecommand (SYS_SET_MISSION_PHASE) — carries the from and to phases | — |
| HK_ENABLE_SET_RESET | OBDH | High | The on-board HK enable set was reset wholesale by a boot or a bootloader entry, not by TC[3,5]/TC[3,6] — names the HK packets that were switched off and why. Those HK packets stop feeding periodic HK and the S15 HK store until HK_ENABLE is re-sent. | — |
| OBDH_MODE_CHANGE | OBDH | Medium | OBC mode transition | — |
| OBC_REBOOT | OBDH | High | OBC reboot occurred | — |
| MEMORY_ERROR | OBDH | Medium | Memory error detected | — |
| WATCHDOG_TIMEOUT | OBDH | High | Watchdog timeout trigger reboot | — |
| BUS_FAILURE | OBDH | High | CAN bus failure detected | — |
| BOOT_FAILURE | OBDH | High | Application CRC check failed | — |
| OBC_SWITCHOVER | OBDH | Medium | Redundant OBC activated | — |
| SEU_DETECTED | OBDH | Low | Single-event upset detected | — |
| SCRUB_COMPLETE | OBDH | Low | Memory scrub operation completed | — |
| TC_QUEUE_OVERFLOW | OBDH | Medium | S11 TC scheduling queue full | — |
| TM_STORE_OVERFLOW | OBDH | Medium | S15 TM storage full | — |
| COMMAND_REJECTED | OBDH | Medium | Telecommand refused at acceptance or execution; aux text carries the command identity (service/subtype/func), the failure code and the on-board software's reason | — |
| OBC_TIME_SET | OBDH | Medium | Onboard clock set by ground command (S9,128); aux text carries the signed jump in seconds and the resulting time reference | — |
| OBC_TIME_SYNC | OBDH | Medium | Onboard clock synchronised to GPS (or automatic re-acquisition after holdover); aux text carries the signed jump in seconds | — |
| OBC_TIME_REF_LOST | OBDH | Medium | GPS fix lost while the clock was disciplined — time reference falls back to HOLDOVER and oscillator drift resumes | — |
| BOOT_COMPLETE | OBDH | Medium | Application image passed its CRC and is running (obdh.sw_image = 1); the deferred S1.7 execution-complete for the OBC_BOOT_APP that started it is released on this tick | — |
| OBCP_STARTED | OBDH | Info | On-board control procedure started | — |
| OBCP_COMPLETED | OBDH | Info | On-board control procedure completed (all steps executed) | — |
| OBCP_ABORTED | OBDH | Medium | On-board control procedure aborted (TC[18,4], delete, or step failure) | — |
| OBCP_STEP_FAILED | OBDH | Medium | On-board control procedure step rejected or failed to dispatch | — |
| SCENARIO_CONFIG_INVALID | OBDH | Medium | Scenario definition rejected an event at load (unknown action or failure mode) | — |
| PROCEDURE_STARTED | OBDH | Info | Procedure execution started | — |
| PROCEDURE_COMPLETED | OBDH | Info | Procedure execution completed | — |
| PROCEDURE_FAILED | OBDH | High | Procedure execution failed | — |
| CARRIER_LOCK_ACQUIRED | TTC | Info | Carrier lock acquired | — |
| CARRIER_LOCK_LOST | TTC | Medium | Carrier lock lost | — |
| BIT_SYNC_ACQUIRED | TTC | Info | Bit sync acquired | — |
| BIT_SYNC_LOST | TTC | Medium | Bit sync lost | — |
| FRAME_SYNC_ACQUIRED | TTC | Info | Frame sync acquired | — |
| FRAME_SYNC_LOST | TTC | Medium | Frame sync lost | — |
| LINK_MARGIN_WARNING | TTC | Medium | Link margin warning (Eb/N0 < 6 dB) | — |
| LINK_MARGIN_CRITICAL | TTC | High | Link margin critical (Eb/N0 < 3 dB) | — |
| PA_OVERTEMP_WARNING | TTC | Medium | Power amplifier overtemp warning (T > 55C) | — |
| PA_OVERTEMP_SHUTDOWN | TTC | High | Power amplifier overheat shutdown (T > 65C) | — |
| PA_OVERTEMP_RECOVERY | TTC | Info | Power amplifier temperature recovered (T < 50C) | — |
| TRANSPONDER_SWITCH | TTC | Medium | Transponder switched (primary/redundant) | — |
| BER_THRESHOLD_EXCEEDED | TTC | Medium | Bit error rate threshold exceeded (BER > 1e-5) | — |
| ANTENNA_DEPLOYED | TTC | Info | Antenna deployment confirmed | — |
| RANGING_ACQUIRED | TTC | Info | Ranging sequence acquired | — |
| RANGING_LOST | TTC | Info | Ranging sequence lost | — |
| AGC_SATURATION | TTC | Low | Automatic gain control saturation detected | — |
| UPLINK_TIMEOUT | TTC | High | No valid uplink command received (timeout threshold exceeded) | — |
| ANTENNA_DEPLOY_READY_RECOVERED | TTC | Info | Antenna deployment readiness recovered (pyro continuity OK) | — |
| UPLINK_LOCK_DROPOUT | TTC | Medium | Uplink carrier lock lost and regained within 60 s (a fade mid-pass, not a LOS): the on-board sign of a marginal link. Triggers event-action rule 4001 (TX power HIGH) | — |
| CMD_LOSS_TIMEOUT | TTC | High | Command-loss timer expired: no valid telecommand for a whole multiple of cmd_loss_switch_timeout_s (24 h, 48 h, ...). Triggers event-action rule 4003 (switch to the other transponder, FDIR TTC-01) | — |
| IMAGING_START | PAYLOAD | Info | Imaging operation started | — |
| IMAGING_STOP | PAYLOAD | Info | Imaging operation stopped | — |
| PAYLOAD_MODE_CHANGE | PAYLOAD | Info | Payload mode change | — |
| STORAGE_WARNING | PAYLOAD | Low | Payload storage above 90% | — |
| FPA_OVERTEMP | PAYLOAD | Medium | FPA temperature exceeded -3C | — |
| FPA_UNDERTEMP | PAYLOAD | Medium | FPA temperature below -15C | — |
| COOLER_FAILURE | PAYLOAD | High | Cooler malfunction detected | — |
| IMAGE_CHECKSUM_ERROR | PAYLOAD | Medium | Checksum error in captured image | — |
| SNR_DEGRADED | PAYLOAD | Low | Average SNR below 25 dB | — |
| STORAGE_FULL | PAYLOAD | High | Payload storage at 100% | — |
| BAD_SEGMENT_DETECTED | PAYLOAD | Medium | Memory segment failure detected | — |
| CALIBRATION_COMPLETE | PAYLOAD | Info | Calibration sequence finished | — |
| STORAGE_CRITICAL | PAYLOAD | High | Payload storage above 95% | — |
| COMPRESSION_ERROR | PAYLOAD | Medium | Compression ratio anomaly detected | — |
| SHUTTER_TEST_COMPLETE | PAYLOAD | Info | Shutter mechanism cycle test finished | — |
| FILTER_ROTATION_COMPLETE | PAYLOAD | Info | Filter wheel reached the commanded position | — |
| TRANSFER_START | PAYLOAD | Info | On-board image transfer started (PAYLOAD_INITIATE_TRANSFER) | — |
| TRANSFER_COMPLETE | PAYLOAD | Info | On-board image transfer finished | — |
| CALIBRATION_ABORTED | PAYLOAD | Medium | Calibration stopped before completion and its products were discarded (reason at payload.cal_abort_reason) | — |
| IMAGE_CAPTURED | PAYLOAD | Info | An image product was written to the store | — |
| IMAGE_RELEASED | PAYLOAD | Info | An image product was deleted and its storage freed (S13.132 completion) | — |
| PROP_ARMED | PROP | Medium | Propulsion armed (all interlocks passed) | — |
| PROP_DISARMED | PROP | Info | Propulsion disarmed (ground command, safing or line unpowered) | — |
| PROP_ARM_REJECTED | PROP | Medium | PROP_ARM refused — an interlock failed (see prop.arm_inhibit_mask) | — |
| PROP_BURN_START | PROP | Medium | Arc started: ignition begins (PROP_EXECUTE or S11 time-tag) | — |
| PROP_BURN_COMPLETE | PROP | Info | Burn completed nominally (achieved dv in prop.burn_dv_achieved) | — |
| PROP_BURN_ABORTED | PROP | High | Arc aborted (reason in prop.abort_reason); partial dv still applied to the orbit | — |
| PROP_RESERVOIR_COLD | PROP | Medium | Iodine reservoir below 80 C while armed, igniting or firing | — |
| PROP_RESERVOIR_HOT | PROP | High | Iodine reservoir above 110 C (iodine melts at 113.7 C) — heater off, CTG-028 | — |
| PROP_IGNITION_FAILED | PROP | Medium | Ignition sequence ended without a beam (reason in the text and 0x0B14) | — |
| PROP_GRID_SHORT | PROP | High | Grid high voltage tripped: screen-accelerator short (CTG-028) | — |
| PROP_NEUTRALISER_FAULT | PROP | High | Neutraliser failed — CTG-028: select the other neutraliser | — |
| PROP_LEAK_DETECTED | PROP | High | Iodine loss outside firing above the hot-reservoir figure (injected loss) | — |
| PROP_UNDERPERFORMANCE | PROP | Medium | Thrust below the locked set point (grid erosion / low mass utilisation) | — |
| PROP_PROPELLANT_LOW | PROP | Medium | Iodine below 40 g | — |
| PROP_PROPELLANT_DEPLETED | PROP | High | Usable iodine depleted (at the 19 g residual) | — |
| PROP_ORBIT_UPDATED | PROP | Info | Burn delta-V applied to the orbit (carries da and epoch_version) | — |
| PROP_INHIBIT_LATCHED | PROP | High | Second abort — propulsion inhibit latched, cleared only by PROP_INHIBIT_CLR | — |
| PROP_ORBIT_FIT_FAILED | PROP | High | Post-burn element re-fit did not converge — orbit unchanged, FDS to investigate | — |
| PROP_BEAM_ON | PROP | Info | Ignition complete: ion beam on, thrust delivered | — |
| FDIR_FAULT_DETECTED | FDIR | Medium | FDIR fault detected | — |
| FDIR_RECOVERY_STARTED | FDIR | Medium | FDIR recovery action initiated | — |
| FDIR_RECOVERY_COMPLETE | FDIR | Info | FDIR recovery completed successfully | — |
| FDIR_RECOVERY_FAILED | FDIR | High | FDIR recovery failed, escalating to next level | — |
| FDIR_LEVEL_ESCALATION | FDIR | High | FDIR escalated to higher response level | — |

## B.5 On-board monitoring (PUS service 12)

The on-board software checks 38 monitoring definitions once a second. An *absolute* check tests the value against a low and a high limit; a *delta* check tests the change since the previous check. *Repetition* is the number of consecutive out-of-limit checks needed before the monitor reports; a *validity* condition means the monitor is checked only while another parameter says the check makes sense (for example, only while the solar-array string is lit). A crossing is reported to the ground as a check-transition report and an event; where a rule in B.6 is armed on the parameter, the spacecraft also acts on its own.

**Table B.14** — On-board monitoring definitions

| # | Monitor | Parameter | Check | Low | High | Unit | Severity | Conditions | Arms rule | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | EPS Battery SoC Warning | eps.bat_soc | Absolute | 20 | 100 | % | Warning | — | — | CTG-001 |
| 2 | EPS Battery SoC Critical | eps.bat_soc | Absolute | 10 | 100 | % | Alarm | — | — | CTG-001 |
| 3 | EPS Bus Voltage Low | eps.bus_voltage | Absolute | 28.4 | 35 | V | Warning | — | — | CTG-001 |
| 4 | EPS Bus Voltage Critical | eps.bus_voltage | Absolute | 27.7 | 35 | V | Alarm | — | — | CTG-001 |
| 5 | EPS Battery Overcurrent | eps.bat_current | Absolute | −15 | 15 | A | Warning | — | — | — |
| 6 | EPS Battery Overtemp | eps.bat_temp | Absolute | −5 | 45 | °C | Warning | — | — | CTG-013 |
| 7 | EPS Battery Undertemp | eps.bat_temp | Absolute | −5 | 50 | °C | Warning | — | — | CTG-013 |
| 8 | EPS Solar Array A Low Yield | eps.sa_a_yield_pct | Absolute | 70 | 1000 | % | Warning | repetition 30; valid only while eps.sa_string_lit matches | — | — |
| 9 | EPS Solar Array B Low Yield | eps.sa_b_yield_pct | Absolute | 70 | 1000 | % | Warning | repetition 30; valid only while eps.sa_string_lit matches | — | — |
| 10 | AOCS Reaction Wheel 1 Overspeed | aocs.rw1_speed | Absolute | −5000 | 5000 | rpm | Warning | — | 2005 | CTG-007 |
| 11 | AOCS Reaction Wheel 2 Overspeed | aocs.rw2_speed | Absolute | −5000 | 5000 | rpm | Warning | — | 2006 | — |
| 12 | AOCS Reaction Wheel 3 Overspeed | aocs.rw3_speed | Absolute | −5000 | 5000 | rpm | Warning | — | 2007 | — |
| 13 | AOCS Reaction Wheel 4 Overspeed | aocs.rw4_speed | Absolute | −5000 | 5000 | rpm | Warning | — | 2008 | — |
| 14 | AOCS Momentum Envelope High | aocs.h_env_frac | Absolute | −1 | 70 | % | Warning | — | 2001 | CTG-007 |
| 15 | AOCS Attitude Error High | aocs.att_error | Absolute | 0 | 1 | ° | Warning | valid only while aocs.pointing_limits_valid matches | 2004, 8001 | CTG-002 |
| 16 | AOCS Star Tracker 1 Blind | aocs.st1_status | Absolute | 0 | 2.5 | — | Alarm | — | 2002 | — |
| 17 | AOCS Star Tracker 2 Blind | aocs.st2_status | Absolute | 0 | 2.5 | — | Alarm | — | 2003 | — |
| 18 | AOCS Gyro X-Axis Bias High | aocs.gyro_bias_x | Absolute | −0.5 | 0.5 | °/s | Warning | — | — | — |
| 19 | AOCS Gyro Y-Axis Bias High | aocs.gyro_bias_y | Absolute | −0.5 | 0.5 | °/s | Warning | — | — | — |
| 20 | AOCS Gyro Z-Axis Bias High | aocs.gyro_bias_z | Absolute | −0.5 | 0.5 | °/s | Warning | — | — | — |
| 21 | TCS FPA Temperature Warning | tcs.temp_fpa | Absolute | −22 | 14 | °C | Warning | valid only while tcs.fpa_limits_valid matches | 3001 | CTG-004 |
| 22 | TCS FPA Temperature Alarm | tcs.temp_fpa | Absolute | −25.5 | 17.5 | °C | Alarm | valid only while tcs.fpa_limits_valid matches | 3001 | CTG-004 |
| 23 | TCS Battery Overtemp | tcs.temp_battery | Absolute | −10 | 45 | °C | Warning | — | 3002 | CTG-004 |
| 24 | TCS OBC Overtemp | tcs.temp_obc | Absolute | −20 | 60 | °C | Alarm | — | 3003 | CTG-004 |
| 25 | TCS Heater Power Limit | tcs.htr_total_power | Absolute | 0 | 24.5 | W | Warning | — | — | CTG-004 |
| 26 | TTC PA Overtemp | ttc.pa_temp | Absolute | −10 | 60 | °C | Alarm | — | 4002 | CTG-004 |
| 27 | OBDH CPU Load High | obdh.cpu_load | Absolute | 0 | 90 | % | Warning | — | 5004 | CTG-010 |
| 28 | OBDH Memory Usage High | obdh.mmm_used | Absolute | 0 | 90 | % | Warning | — | — | — |
| 29 | OBDH Excessive Reboots | obdh.reboot_count | Absolute | 0 | 3 | — | Alarm | — | 5002 | CTG-011 |
| 30 | OBDH Memory Errors | obdh.mem_errors | Absolute | 0 | 5 | — | Warning | — | 5003 | — |
| 31 | Payload FPA Temperature | payload.fpa_temp | Absolute | −22.5 | 13.5 | °C | Warning | valid only while tcs.fpa_limits_valid matches | 6002 | CTG-006 |
| 32 | Payload Storage Full | payload.store_used | Absolute | 0 | 95 | % | Warning | — | 6001 | — |
| 33 | Payload Checksum Errors | payload.checksum_errors | Absolute | 0 | 0.5 | — | Warning | — | 6003 | — |
| 34 | PROP Reservoir Temperature Band | prop.tank_temp | Absolute | −20 | 105 | °C | Warning | — | 8002 | CTG-028 |
| 35 | PROP Reservoir Overtemp | prop.tank_temp | Absolute | −30 | 110 | °C | Alarm | — | 8002 | CTG-028 |
| 36 | PROP Iodine Low | prop.propellant_mass | Absolute | 40 | 379 | g | Warning | — | — | CTG-028 |
| 37 | PROP Low Isp | prop.isp_est | Absolute | 900 | 3000 | s | Warning | — | — | CTG-028 |
| 38 | PROP dV Envelope Low | prop.dv_remaining | Absolute | 40 | 400 | m/s | Warning | — | — | CTG-028 |

## B.6 Event-action rules (PUS service 19)

An event-action rule links an on-board condition to one function that the spacecraft executes at once, with no operator in the loop. EOSAT-1 carries 30 rules, 29 enabled at launch. A rule is triggered either by an event (B.4) or by an on-board monitor (B.5) leaving its limits; *side* says whether only the high or only the low crossing arms it. The rule number is the event-action definition number the ground uses to enable, disable or report the rule. *Card* is the card the ground uses when the trigger raises an alarm.

**Table B.15** — Event-action rules

| Rule | Purpose | Trigger | Side | Action | PUS | Enabled | Card |
|---|---|---|---|---|---|---|---|
| 1001 | EPS Bus Undervoltage → Payload Off (Load Shed) | Event BATTERY_SOC_CRITICAL | — | EPS_POWER_OFF (line payload) | TC[8,1] | Yes | CTG-001 |
| 1002 | EPS Battery SoC Critical → FPA Cooler Off | Event BATTERY_SOC_CRITICAL | — | EPS_FPA_COOLER (state off) | TC[8,1] | Yes | CTG-001 |
| 1003 | EPS Battery SoC Critical → Payload Power Off | Event BATTERY_SOC_CRITICAL | — | EPS_PAYLOAD_MODE (mode off) | TC[8,1] | Yes | CTG-001 |
| 2001 | AOCS Momentum Saturated → Trigger Desaturation | Monitor on aocs.h_env_frac | either | AOCS_DESATURATE | TC[8,1] | Yes | CTG-007 |
| 2002 | AOCS Star Tracker 1 Blind → Switch to ST2 | Monitor on aocs.st1_status | either | ST_SELECT (unit 2) | TC[8,1] | Yes | — |
| 2003 | AOCS Star Tracker 2 Blind → ST Fallback | Monitor on aocs.st2_status | either | ST_SELECT (unit ST1) | TC[8,1] | Yes | — |
| 2004 | AOCS Attitude Error High → Safe Mode | Monitor on aocs.att_error | either | AOCS_SET_MODE (mode COARSE_SUN) | TC[8,1] | No | CTG-002 |
| 3001 | TCS FPA Overtemp → Payload Off | Monitor on tcs.temp_fpa | high | EPS_POWER_OFF (line payload) | TC[8,1] | Yes | CTG-004 |
| 3002 | TCS Battery Overtemp → Transponder TX Off | Monitor on tcs.temp_battery | high | TTC_PA_OFF | TC[8,1] | Yes | CTG-004 |
| 3003 | TCS OBC Overtemp → OBC Safe Mode | Monitor on tcs.temp_obc | high | OBC_SET_MODE (mode safe) | TC[8,1] | Yes | CTG-004 |
| 4001 | TTC Uplink Lock Dropout → Increase TX Power | Event UPLINK_LOCK_DROPOUT | — | TTC_SET_TX_POWER (level 2) | TC[8,1] | Yes | — |
| 4002 | TTC PA Overheat → PA Off | Monitor on ttc.pa_temp | high | TTC_PA_OFF | TC[8,1] | Yes | CTG-004 |
| 4003 | TTC Command-Loss Timer (every 24 h) → Switch to the Other Transponder | Event CMD_LOSS_TIMEOUT | — | TTC_SWITCH_OTHER | TC[8,1] | Yes | — |
| 5001 | OBC Reboot Event → Acknowledge (OBC diagnostic report) | Event OBC_REBOOT | — | OBC_DIAGNOSTIC | TC[8,1] | Yes | — |
| 5002 | OBDH Excessive Reboots → Switch CAN Bus (select bus B) | Monitor on obdh.reboot_count | either | OBC_SELECT_BUS (bus Bus B) | TC[8,1] | Yes | CTG-011 |
| 5003 | OBDH Memory Errors → Memory Scrub | Monitor on obdh.mem_errors | either | OBC_MEMORY_SCRUB | TC[8,1] | Yes | — |
| 5004 | OBDH CPU Overload → Safe Mode | Monitor on obdh.cpu_load | either | OBC_SET_MODE (mode safe) | TC[8,1] | Yes | CTG-010 |
| 6001 | Payload Storage Full → Stop Imaging | Monitor on payload.store_used | either | EPS_POWER_OFF (line payload) | TC[8,1] | Yes | — |
| 6002 | Payload FPA Overtemp → Payload Standby | Monitor on payload.fpa_temp | high | PAYLOAD_SET_MODE (mode standby) | TC[8,1] | Yes | CTG-006 |
| 6003 | Payload Checksum Errors → Verify Data (image catalogue report) | Monitor on payload.checksum_errors | either | PAYLOAD_GET_IMAGE_CATALOG | TC[8,1] | Yes | — |
| 2005 | AOCS Wheel 1 Overspeed → Disable Wheel 1 | Monitor on aocs.rw1_speed | either | AOCS_DISABLE_WHEEL (wheel 1) | TC[8,1] | Yes | CTG-007 |
| 2006 | AOCS Wheel 2 Overspeed → Disable Wheel 2 | Monitor on aocs.rw2_speed | either | AOCS_DISABLE_WHEEL (wheel 2) | TC[8,1] | Yes | — |
| 2007 | AOCS Wheel 3 Overspeed → Disable Wheel 3 | Monitor on aocs.rw3_speed | either | AOCS_DISABLE_WHEEL (wheel 3) | TC[8,1] | Yes | — |
| 2008 | AOCS Wheel 4 Overspeed → Disable Wheel 4 | Monitor on aocs.rw4_speed | either | AOCS_DISABLE_WHEEL (wheel 4) | TC[8,1] | Yes | — |
| 8001 | Attitude error out of limits during an arc → abort the arc (thrust off-axis; see CTG-002 for the AOCS recovery) | Monitor on aocs.att_error | either | PROP_ABORT | TC[8,1] | Yes | CTG-002 |
| 8002 | Iodine reservoir out of band → abort the arc | Monitor on prop.tank_temp | either | PROP_ABORT | TC[8,1] | Yes | CTG-028 |
| 8003 | Iodine reservoir over 110 C → reservoir heater off (iodine melts at 113.7 C) | Event PROP_RESERVOIR_HOT | — | HEATER_THRUSTER (state off) | TC[8,1] | Yes | — |
| 8004 | Iodine loss outside firing → set the propulsion inhibit until the ground has bounded the loss | Event PROP_LEAK_DETECTED | — | PROP_INHIBIT_SET (state set) | TC[8,1] | Yes | — |
| 8005 | Safe-mode entry → disarm propulsion (safing must always disarm) | Event SAFE_MODE_ENTRY | — | PROP_DISARM | TC[8,1] | Yes | — |
| 8006 | Battery SoC critical → abort the arc (60 W of firing is the largest switchable load) | Event BATTERY_SOC_CRITICAL | — | PROP_ABORT | TC[8,1] | Yes | CTG-001 |

The *Purpose* column is the rule's own description; the *Action* column is what the rule actually commands. Where the two disagree, the action is what the spacecraft does.

## B.7 FDIR logic and escalation ladder

On-board FDIR works in layers, from the narrowest response to the widest. Monitors (B.5) and event-action rules (B.6) handle single conditions. Above them, the FDIR threshold rules below assign each fault a level: level 1 is a local response inside one unit or subsystem, level 2 puts a subsystem or the spacecraft into a safe configuration, and level 3 is a spacecraft emergency. Under falling power, a fixed ladder of protections sheds load in a set order. If a response does not clear the fault, a recovery sequence escalates.

### FDIR threshold rules

**Table B.16** — FDIR threshold rules

| Parameter | Condition | Level | Response | Armed | Notes |
|---|---|---|---|---|---|
| eps.bat_soc | below 20 % | 1 | Payload poweroff | All | — |
| eps.bat_soc | below 15 % | 2 | Safe mode EPS | All | — |
| eps.bus_voltage | below 27.7 V | 2 | Safe mode EPS | All | — |
| tcs.temp_battery | above 42 °C | 1 | Heater off battery | All | on clear: heater auto battery |
| tcs.temp_battery | below 1 °C | 1 | Heater auto battery | All | — |
| aocs.att_error | above 5 ° | 2 | Safe mode AOCS | from phase 6 (nominal) | held 420 s |
| obdh.temp | above 65 °C | 2 | Safe mode OBC | All | — |
| obdh.reboot_count | above 4 | 3 | Spacecraft emergency | All | — |
| aocs.rw1_temp | above 65 °C | 1 | Disable RW1 | All | — |
| aocs.rw2_temp | above 65 °C | 1 | Disable RW2 | All | — |
| aocs.rw3_temp | above 65 °C | 1 | Disable RW3 | All | — |
| aocs.rw4_temp | above 65 °C | 1 | Disable RW4 | All | — |
| eps.bus_voltage | below 26.1 V | 2 | Safe mode AOCS | All | — |
| tcs.temp_battery | above 50 °C | 2 | Payload poweroff | All | — |
| aocs.wheels_enabled | below 2 | 2 | Safe mode AOCS | from phase 6 (nominal) | — |
| obdh.can_bus_status | below 1 | 3 | Spacecraft emergency | All | — |
| ttc.pa_temp | above 75 °C | 1 | PA off | All | — |

### Power protection ladder

As the bus voltage falls, the protections act in the order below, highest voltage first. Each line is shed only when the bus reaches its own level, so the ground can shed a line before the spacecraft does. Shed lines are restored one at a time, in reverse order, once the bus recovers 0.5 V above the under-voltage level.

**Table B.17** — Bus-voltage protection ladder

| Bus voltage | Approx. state of charge | What happens |
|---|---|---|
| 28.4 V | 45.8 % | Bus under-voltage: warning event, on-board monitor warning, ground yellow; the spacecraft starts shedding load |
| 28.4 V | — | Load shed: payload line switched off |
| 27.8 V | — | Load shed: fpa_cooler line switched off |
| 27.7 V | 38.5 % | EPS safe mode (FDIR level 2): alarm event, on-board monitor alarm, ground red |
| 27.2 V | — | Load shed: ttc_tx line switched off |
| 26.5 V | — | Load shed: aocs_wheels line switched off |
| 26.1 V | 21.9 % | AOCS to the sun-safe hold (FDIR level 2) |
| 26.1 V | — | Load shed: prop line switched off |
| 25.9 V | 19.8 % | Under-voltage fault cascade: AOCS safe, payload off, non-essential heaters off |

### Load-shed stages (battery state of charge)

Independently of the bus-voltage ladder, FDIR enters a load-shed stage when the battery state of charge falls below each threshold.

**Table B.18** — Load-shed stages

| Stage | Name | Entry | Lines switched off | Subsystem commands |
|---|---|---|---|---|
| 1 | Power Conservation | below 30 % | fpa_cooler | PAYLOAD mode standby; TCS heater duty 50 % |
| 2 | Payload Offline | below 20 % | payload, fpa_cooler | PAYLOAD mode off; AOCS mode COARSE_SUN; TCS heater duty 0 % |
| 3 | Survival Mode | below 10 % | payload, fpa_cooler, prop | PAYLOAD mode off; AOCS mode COARSE_SUN; TTC power level 1; TCS heater duty 10 % |

### Fault cascades

A fault cascade models the secondary responses that one primary fault sets off in other subsystems, each after a short delay.

**Table B.19** — Fault cascades

| Fault | Detected when | Secondary responses | Recovery sequence |
|---|---|---|---|
| EPS bus voltage drops below safe operating level | eps.bus_voltage below 25.9 V for 3 s | AOCS: Reduced power available, AOCS switches to safe mode to conserve power (+5 s); PAYLOAD: Non-essential payload powered off to conserve bus current (+2 s); TCS: Non-essential heaters disabled (+1 s) | EPS |
| EPS overcurrent trip on AOCS power bus | eps.oc_trip_flags flag set | AOCS: Bus power lost, AOCS enters safe mode (+0.5 s); PAYLOAD: Payload imaging stops due to attitude instability (+3 s) | EPS |
| Battery state of charge critically low | eps.bat_soc below 10 % for 3 s | PAYLOAD: Payload powered off in survival mode (+1 s); AOCS: AOCS reduced mode to minimize power draw (+2 s); TTC: TX power reduced to preserve battery (+3 s) | EPS |
| Multiple reaction wheels failed (2+ wheels) | aocs.wheels_enabled below 2 for 5 s | AOCS: Insufficient wheels for 3-axis control, entering safe mode (+1 s); PAYLOAD: Payload imaging disabled due to attitude instability (+2 s) | AOCS |
| AOCS entered safe mode due to any cause | aocs.mode equals 3 | PAYLOAD: Payload enters standby (not off) when AOCS in safe mode (+5 s) | — |
| Battery temperature exceeds safe limit | tcs.temp_battery above 45 °C for 3 s | EPS: Reduce battery charge rate to lower temps (+2 s); TCS: Emergency heater shutdown to prevent further heating (+0.5 s); PAYLOAD: Reduce payload duty cycle to lower system heat (+5 s) | — |
| OBDH CAN bus communication loss | obdh.can_bus_status equals 0 | AOCS: No commanding possible, AOCS enters autonomous safe mode (+2 s); PAYLOAD: Cannot command payload, power off for safety (+1 s); EPS: EPS enters contingency power profile (+3 s); TTC: TTC in standby awaiting comms restoration (+1 s) | — |
| OBDH watchdog triggered, system rebooted | obdh.reboot_count above 1 | AOCS: AOCS enters safe mode during OBC reboot (+2 s); PAYLOAD: Payload safed during OBC reboot (+1 s) | — |
| TTC power amplifier overheating | ttc.pa_temp above 80 °C for 3 s | TTC: Reduce TX power to lower PA temperature (+1 s); TTC: Reduce data rate to reduce PA load if power reduction insufficient (+5 s) | TTC |

### Recovery escalation

If the response at one level does not clear the fault, FDIR waits and then escalates to the next level, up to level 3, which is final. A sequence is attempted at most 3 times.

**Table B.20** — Recovery escalation sequences

| Sequence | Level | On-board procedure | Wait before escalating |
|---|---|---|---|
| AOCS | 1 | AOCS Safe Mode Recovery | 30 s |
| AOCS | 2 | AOCS Reset | 60 s |
| AOCS | 3 | Emergency Power Down | 120 s |
| EPS | 1 | Load Shedding Stage 1 | 30 s |
| EPS | 2 | Load Shedding Stage 2 | 60 s |
| EPS | 3 | Load Shedding Stage 3 | 120 s |
| TTC | 1 | TTC Reduce Power | 30 s |
| TTC | 2 | TTC Antenna Switch | 60 s |
| TTC | 3 | TTC Emergency Shutdown | 120 s |

### On-board FDIR procedures

Each on-board procedure is a short, fixed sequence of functions that the spacecraft runs on its own when FDIR calls it.

**Table B.21** — On-board FDIR procedures

| Procedure | Purpose | Steps | Time-out |
|---|---|---|---|
| AOCS Reset | Level 2 recovery: AOCS subsystem reset | 1. PAYLOAD_SET_MODE (mode off); 2. AOCS_DISABLE_WHEEL (wheel 1); 3. AOCS_DISABLE_WHEEL (wheel 2); 4. AOCS_DISABLE_WHEEL (wheel 3); 5. AOCS_DISABLE_WHEEL (wheel 4); 6. AOCS_SET_MODE (mode DETUMBLE); 7. AOCS_ENABLE_WHEEL (wheel 1); 8. AOCS_ENABLE_WHEEL (wheel 2); 9. AOCS_ENABLE_WHEEL (wheel 3); 10. AOCS_ENABLE_WHEEL (wheel 4) | 60 s |
| AOCS Safe Mode Recovery | Level 1 recovery: AOCS safe mode entry | 1. AOCS_SET_MODE (mode COARSE_SUN); 2. AOCS_RW_RAMP_DOWN (all wheels, target rpm 1200); 3. PAYLOAD_SET_MODE (mode standby) | 20 s |
| Emergency Power Down | Emergency shutdown to prevent catastrophic failures | 1. PAYLOAD_SET_MODE (mode off); 2. TCS_DECONTAMINATION_STOP; 3. AOCS_SET_MODE (mode COARSE_SUN); 4. TTC_PA_OFF; 5. EPS_EMERGENCY_LOAD_SHED (stage 3) | 15 s |
| Load Shedding Stage 1 | Activate load shedding stage 1 (SoC < 30%) | 1. PAYLOAD_SET_MODE (mode standby); 2. TCS_SET_HEATER_DUTY_LIMIT (circuit battery, max duty 50 %); 3. EPS_EMERGENCY_LOAD_SHED (stage 1) | 20 s |
| Load Shedding Stage 2 | Activate load shedding stage 2 (SoC < 20%) | 1. PAYLOAD_SET_MODE (mode off); 2. AOCS_SET_MODE (mode COARSE_SUN); 3. HEATER_OBC (state off); 4. EPS_EMERGENCY_LOAD_SHED (stage 2) | 25 s |
| Load Shedding Stage 3 | Activate load shedding stage 3 - Survival mode (SoC < 10%) | 1. PAYLOAD_SET_MODE (mode off); 2. AOCS_SET_MODE (mode COARSE_SUN); 3. TTC_SET_TX_POWER (level 0); 4. TCS_SET_HEATER_DUTY_LIMIT (circuit battery, max duty 10 %); 5. EPS_EMERGENCY_LOAD_SHED (stage 3) | 30 s |
| Safe Mode Entry | Automated transition to spacecraft safe mode | 1. PAYLOAD_SET_MODE (mode off); 2. AOCS_SET_MODE (mode COARSE_SUN); 3. TCS_SET_HEATER_DUTY_LIMIT (circuit battery, max duty 50 %); 4. EPS_EMERGENCY_LOAD_SHED (stage 1) | 30 s |
| TTC Antenna Switch | Level 2 recovery: Switch to redundant transponder | 1. TTC_PA_OFF; 2. TTC_SWITCH_REDUNDANT; 3. TTC_SET_TX_POWER (level 0) | 20 s |
| TTC Emergency Shutdown | Level 3 recovery: TTC emergency shutdown | 1. TTC_PA_OFF; 2. TTC_SWITCH_PRIMARY; 3. TTC_SWITCH_REDUNDANT | 15 s |
| TTC Reduce Power | Level 1 recovery: Reduce TTC TX power and data rate | 1. TTC_SET_DATA_RATE (rate 0); 2. TTC_SET_TX_POWER (level 0) | 15 s |

## B.8 Managing monitoring and event-action rules from the ground

The ground enables, disables, adds, deletes and reports monitoring definitions and event-action rules with the telecommands below. Changing, disabling or deleting a monitor or rule is a change to the spacecraft's configuration, made only from a card and with the flight director's authority (Chapters 4 and 17).

**Table B.22** — Monitoring and event-action telecommands

| Command | PUS | Purpose |
|---|---|---|
| MON_ENABLE_DEF | TC[12,1] | Enable ONE monitoring definition (12,15 enables the whole service) |
| MON_DISABLE_DEF | TC[12,2] | Disable ONE monitoring definition (12,16 disables the whole service) |
| MON_ADD_DEF | TC[12,5] | Add parameter monitoring definition (mon_id addresses the definition, not the parameter) |
| MON_DELETE_DEF | TC[12,6] | Delete parameter monitoring definition |
| MON_REPORT_DEFS | TC[12,8] | Report all monitoring definitions -> TM[12,9] |
| MON_ENABLE | TC[12,15] | Enable on-board parameter monitoring |
| MON_DISABLE | TC[12,16] | Disable on-board parameter monitoring |
| EA_ADD | TC[19,1] | Add event-action definition (trigger_kind 0=S5 event id, 1=S12 monitored parameter id) |
| EA_DELETE | TC[19,2] | Delete event-action definition |
| EA_ENABLE | TC[19,4] | Enable event-action definition |
| EA_DISABLE | TC[19,5] | Disable event-action definition |
| EA_REPORT_DEFS | TC[19,10] | Report all event-action definitions -> TM[19,11] |

## B.9 From alarm to card

When no parameter- or event-specific card applies, the mission control system offers a starting card for the subsystem that raised the alarm.

**Table B.23** — Default card by subsystem

| Subsystem | Starting card |
|---|---|
| EPS | CTG-005 EPS Safe Mode |
| AOCS | CTG-002 AOCS Anomaly Recovery |
| TCS | CTG-004 Thermal Exceedance |
| TTC | CTG-003 TTC Link Loss Recovery |
| OBDH | CTG-010 OBDH Watchdog Recovery |
| PAYLOAD | CTG-006 Payload Anomaly |
| PROP | CTG-028 Propulsion Anomaly |
| Orbit / contact | CTG-019 No Telemetry at Pass Start |
| FDIR | EMG-001 Emergency Safe Mode |

**Table B.24** — Cards named in this appendix

| Card | Title |
|---|---|
| CTG-001 | Under-Voltage Load Shed |
| CTG-002 | AOCS Anomaly Recovery |
| CTG-003 | TTC Link Loss Recovery |
| CTG-004 | Thermal Exceedance |
| CTG-005 | EPS Safe Mode |
| CTG-006 | Payload Anomaly |
| CTG-007 | Reaction Wheel Anomaly |
| CTG-008 | Star Tracker Failure |
| CTG-010 | OBDH Watchdog Recovery |
| CTG-011 | OBC Redundancy Switchover |
| CTG-012 | Overcurrent Response |
| CTG-013 | Battery Cell Failure |
| CTG-014 | BER Anomaly |
| CTG-016 | Memory Segment Failure |
| CTG-019 | No Telemetry at Pass Start |
| CTG-023 | Progressive Load Shed |
| CTG-025 | AOCS Sensor Loss Recovery |
| CTG-027 | GPS Time Synchronisation and AOCS Recovery |
| CTG-028 | Propulsion Anomaly |
| EMG-001 | Emergency Safe Mode |
| NOM-008 | Clock Synchronisation |
