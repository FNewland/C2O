# NUMBERS — Chapter 4 (V2)
Script(s): `analysis/ch04_dispenser_fit.py, ch04_detumble.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Assumptions: ejection 1.5 m/s (A5); CG and stowed-wing positions from S1 E-10; spring energy 20 J and 12U case (problems only). Detumble model: centred aligned dipole B0 = 3.12e-5 T, stowed diagonal inertia from aocs.yaml (products < 2 % neglected), rods saturating at 1.6 A m2, k = 5e5, 1 Hz finite-difference B-dot, no sensor noise, RK4 dt 0.5 s, eight seeded random rate directions per case (seed 20261201).
Independent checks: mass margins reproduce NUMBERS H1b-H1d; CG utilisation reproduces S1 H1b.3; aocs.yaml inertia vs uniform-box formula (within 5 %); detumble 14 deg/s mean 3 936 s / worst 4 299 s vs simulator sweep 4 322 s (aocs.yaml comment); detumble time constant I/(k B_rms^2) = 235 s and saturation boundary 4.7 deg/s explain the two regimes in Table 4.3; dry CG shift -1.73 mm vs S1 H1b.2 -1.7 mm.

## Output of `ch04_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| mass.wet | 12.378 | kg | prop.yaml |
| mass.margin[CDS 6U] | -0.378 | kg | -3.2 % of 12 kg |
| mass.margin[EXOpod Nova 6U] | 1.622 | kg | +11.6 % of 14 kg |
| mass.margin[EXOpod Nova 6UXL] | 3.622 | kg | +22.6 % of 16 kg |
| mass.margin[J-SSOD W6U 366.0 mm] | -1.578 | kg | -14.6 % of 10.8 kg |
| mass.margin[J-SSOD W6U 340.5 mm] | -2.178 | kg | -21.4 % of 10.2 kg |
| mass.margin[J-SSOD in-line 6U, 1.33 kg/U x 6] | -4.398 | kg | -55.1 % of 7.98 kg |
| env.size | [100.0, 226.0, 366.0] | mm | geometry.yaml |
| env.Z_minus_6U_rail | 25.5 | mm | EXOpod 6U rail 340.5 mm (Exolaunch naming; CDS Rev 14.1 6U is 366.0 mm) |
| env.Z_minus_CDS_6U | 0.0 | mm | CDS Rev 14.1 Appendix B drawing CDS-14-007: 6U rail 366.0 mm |
| env.Z_minus_6UXL_rail | 0.1 | mm | 6UXL 365.9 mm, tolerance +-0.5 mm |
| env.Y_minus_rail_width | -0.3 | mm | EXOpod rail width 226.3 +-0.1 mm (geometry.yaml value rounded) |
| env.rail_standoff_Y | 6.4 | mm | (226.3 - 213.5)/2, rail width seen from the +-Y faces |
| env.rail_standoff_X | 6.4 | mm | (100.0 - 87.2)/2 |
| env.stowed_wing_outer_face | 128.0 | mm | S1 E-10 centroid 123 mm + half of 10 mm stack |
| env.stowed_wing_beyond_rail_plane | 14.85 | mm | against EXOpod 39.5 mm tabulated protrusion |
| env.wing_spare_vs_39.5 | 24.65 | mm | if the 39.5 mm allowance applies to the +-Y faces |
| cg.wet | [0.0, -5.1, 0.4] | mm | S1 E-10 |
| cg.box_EOSAT_axes | [20.0, 45.0, 70.0] | mm | CDS Table 2 and EXOpod Table 2 mapped |
| cg.utilisation | [0.0, 11.3, 0.6] | % |  |
| prob.cg_shift_battery_30mm | 1.45 | mm | 0.60 kg x 30 mm / 12.378 kg |
| cg.dry_z_shift | -1.64 | mm | propellant at z = +52 mm (S1 E-10) removed; S1 H1b.2 gives -1.7 mm |
| I.config_diag | [0.18, 0.15, 0.06] | kg m2 | aocs.yaml |
| I.uniform_box | [0.185, 0.144, 0.061] | kg m2 | m/12 (b^2 + c^2), 12.0 kg |
| ej.momentum | 18.6 | kg m/s | 12.378 kg x 1.5 m/s |
| ej.kinetic_energy | 13.93 | J |  |
| ej.distance_120s | 180 | m | straight-line, before orbital effects |
| ej.distance_1800s_straight | 2700 | m | straight-line; Ch 13 CW gives 4 962 m along-track |
| tip.offset_in_XY | 5.1 | mm |  |
| tip.unguided_bound | 30.1 | deg/s | omega = m v e / I_xx, whole impulse unguided |
| tip.guided_fraction_for_10dps | 0.33 | - | fraction of the impulse acting after the rails release that gives 10 deg/s |
| tip.H_at_10dps_about_X | 0.0314 | N m s |  |
| tip.H_vs_wheel_axis_capacity | 0.8 | x | against 0.037 N m s per X/Y axis of the wheel pyramid (aocs.yaml comment) |
| prob.tip_5mm_unguided | 29.6 | deg/s | about X |
| prob.tip_5mm_unguided_aboutY | 35.5 | deg/s | about Y |
| prob.guided_frac_5mm_X | 0.34 | - |  |
| prob.guided_frac_5mm_Y | 0.28 | - |  |
| prob.spring_20J_fraction | 0.7 | - | [ASSUMPTION 20 J stored] |
| prob.battery_moved_cg_y | -6.55 | mm |  |
| prob.battery_moved_util | 14.6 | % |  |
| prob.12U_margin_pct | 7.7 | % |  |
| prob.12U_cg_util | [22, 67, 57] | % | CG (10,30,40) mm vs +-45/45/70 |
| prob.12U_margin_EXOpod | 2.0 | kg | [ASSUMPTION 24.0 kg spacecraft]; EXOpod 12U 26.0 kg |

## Output of `ch04_detumble_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| detumble[2 deg/s] | mean 1207 s, range 617-1712 s, 0.21 orbits | s | 8/8 converged |
| detumble[3.5 deg/s] | mean 2141 s, range 1831-2576 s, 0.38 orbits | s | 8/8 converged |
| detumble[5 deg/s] | mean 2575 s, range 2389-2860 s, 0.45 orbits | s | 8/8 converged |
| detumble[10 deg/s] | mean 3248 s, range 2934-3751 s, 0.57 orbits | s | 8/8 converged |
| detumble[14 deg/s] | mean 3936 s, range 3645-4299 s, 0.69 orbits | s | 8/8 converged |
| orbit_period_s | 5693.1 | | |
| check_time_constant_s | 235.0 | | |
| check_saturation_rate_dps | 4.69 | | |
| sim_reference_14dps_s | 4322 | | |
