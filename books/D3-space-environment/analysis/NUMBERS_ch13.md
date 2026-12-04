# NUMBERS — Chapter 13, The geomagnetic field for attitude control

Run 2026-12-01: `python3 ch13_igrf_vs_dipole.py; python3 ch13_mtq_authority.py; python3 ch13_problems.py`
(numpy 2.5, sgp4 2.27, pymsis 0.13 / NRLMSIS 2.1, ppigrf 2.1 for the check only). Inputs: orbit.yaml TLE and
epoch; aocs.yaml (magnetorquers, residual dipole, disturbances, inertia); smo_common/attitude.py dipole constants;
aocs_basic.py magnetometer noise; IGRF-14 coefficients (ch13_igrf14_coeffs.py, from the NOAA file); GFZ Kp file.
Labels: all C (calculated) unless marked. `[ASSUMPTION: Ap = 15 for densities]`, `[ASSUMPTION: 500 nT storm perturbation]`.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| C13.1 | Own IGRF-14 synthesis vs ppigrf 2.1, max component difference | 0.11 | nT | ch13_igrf_vs_dipole.py | 4 points incl. SAA, Svalbard; 2026.634 | Independent code, same coefficients ✓ |
| C13.2 | B vs −∇V (central differences), max difference | 6.9e-07 | nT | ch13_igrf_vs_dipole.py | SAA point 506 km | Second route ✓ |
| C13.3 | div B relative to |B|/r | 8.5e-11 | — | ch13_igrf_vs_dipole.py | SAA point | Physical law ✓ |
| C13.4 | Degree-1 field at geomagnetic pole / equator, 506 km | 47240.7 / 23620.3 | nT | ch13_igrf_vs_dipole.py | IGRF-14 g10,g11,h11 at 2026.634 | Closed form 47240.7 / 23620.3; ratio 2 ✓ |
| R13.1 | IGRF-14 dipole B0 at 6371.2 km; pole colatitude; pole longitude | 29706.9; 9.14; -72.83 | nT; deg; deg | ch13_igrf_vs_dipole.py | IGRF-14 2025.0 + SV | Matches ch02 dipole_2026 (pole lat 80.86°) ✓ |
| R13.2 | Simulator B0 referred to 6371.2 km; excess over IGRF | 31302; 5.37 | nT; % | ch13_igrf_vs_dipole.py | attitude.py B0 31.2 µT at 6378.137 km | Equals ch02 value 5.37 % ✓ |
| R13.3 | Simulator pole vs IGRF pole separation | 0.27 | deg | ch13_igrf_vs_dipole.py | colat 9.41°, lon −72.7° | — |
| R13.4 | IGRF |B| min / mean / max along 24 h track | 18.33 / 36.19 / 51.76 | µT | ch13_igrf_vs_dipole.py | TLE, 30 s, 2880 samples | ch02 track 18.33/36.19/51.76 ✓; min at 24.2°S 54.7°W (SAA) |
| R13.5 | Simulator dipole |B| min / mean / max | 24.90 / 38.14 / 50.06 | µT | ch13_igrf_vs_dipole.py | same track | NUMBERS.md H2 24.9/38.1/50.1 ✓ |
| R13.6 | Ratio sim/IGRF |B| min / mean / max | 0.742 / 1.080 / 1.815 | — | ch13_igrf_vs_dipole.py |  | ch02 max rel 81.5 % ✓ |
| R13.7 | Magnitude error RMS / max | 6.34 / 18.19 | µT | ch13_igrf_vs_dipole.py |  | ch02 6.34 / 18.19 ✓ |
| R13.8 | Raw angle sim vs IGRF, mean / min (polarity) | 171.3 / 144.9 | deg | ch13_igrf_vs_dipole.py |  | >90° everywhere ⇒ reversed; analytic: sim m̂ at +north pole with B0>0, Earth g10<0 |
| R13.9 | Direction error after sign: mean / RMS / p95 / max | 8.73 / 10.67 / 20.98 / 35.08 | deg | ch13_igrf_vs_dipole.py |  | Equals IGRF degree-1 error (next row) ⇒ truncation ✓ |
| R13.10 | IGRF degree-1 direction error mean / max; magnitude RMS | 8.72 / 34.75; 5.93 µT | deg | ch13_igrf_vs_dipole.py |  | — |
| R13.11 | Vector error RMS / max (sign corrected) | 8.97 / 19.09 | µT | ch13_igrf_vs_dipole.py |  | — |
| R13.12 | MTQ torque min / mean / max (1.6 A·m² ⊥ B) | 2.93e-05 / 5.79e-05 / 8.28e-05 | N·m | ch13_mtq_authority.py | aocs.yaml max_dipole_am2 | aocs.yaml 4.8e-5 at 30 µT inside range ✓ |
| R13.13 | Residual-dipole torque min / max / RMS | 4.18e-08 / 5.2e-07 / 3.42e-07 | N·m | ch13_mtq_authority.py | [0.008,−0.005,0.006] A·m² | ≤ bound |m||B|max 5.79e-07; aocs.yaml ≈5e-7 ✓ |
| R13.20 | Dump authority, h along X: mean sinψ; frac ψ<30°; mean torque; ideal time 0.020 N·m·s | 0.793; 15.5 %; 4.83e-05 N·m; 6.9 min | — | ch13_mtq_authority.py | IGRF body frame NOMINAL | Lower bound vs aocs.yaml measured 25.4/47.6 min ✓ |
| R13.21 | Dump authority, h along Y: mean sinψ; frac ψ<30°; mean torque; ideal time 0.020 N·m·s | 0.987; 0.0 %; 5.72e-05 N·m; 5.8 min | — | ch13_mtq_authority.py | IGRF body frame NOMINAL | Lower bound vs aocs.yaml measured 25.4/47.6 min ✓ |
| R13.22 | Dump authority, h along Z: mean sinψ; frac ψ<30°; mean torque; ideal time 0.020 N·m·s | 0.504; 55.2 %; 2.58e-05 N·m; 12.9 min | — | ch13_mtq_authority.py | IGRF body frame NOMINAL | Lower bound vs aocs.yaml measured 25.4/47.6 min ✓ |
| R13.23 | Aero torque: cfg ρ 2.0e-12; design ρ 6.45e-13 | 2.34e-07; 7.54e-08 | N·m | ch13_mtq_authority.py | A 0.06, d 0.03, CD 2.2, v 7685 m/s | aocs.yaml comment 2.3e-7 ✓ |
| R13.24 | Track-mean NRLMSIS 2.1 ρ F70/F140/F200 | 7.62e-14 / 4.69e-13 / 1.11e-12 | kg/m³ | ch13_mtq_authority.py | Ap 15 [ASSUMPTION], 2026-08-20 | Monotonic ✓; cfg/F200 = 1.80 |
| R13.25 | Aero torque F70/F140/F200; momentum/orbit F200 | 8.92e-09 / 5.48e-08 / 1.3e-07; 0.000738 N·m·s | N·m | ch13_mtq_authority.py |  | Dimensional ✓ |
| R13.26 | Gravity-gradient torque at 1° / 45° pitch | 7.71e-09 / 2.21e-07 | N·m | ch13_mtq_authority.py | |Ix−Iz| = 0.12 kg·m² | aocs.yaml quotes 4.5e-7 with 3μ/R³ΔI (factor 2 definition) — noted |
| R13.27 | Angle error 50 nT at Bmax/Bmin; 500 nT at Bmax/Bmin | 0.055/0.156; 0.55/1.56 | deg | ch13_mtq_authority.py | mag noise 50 nT (aocs_basic.py); 500 nT [ASSUMPTION] | Small angle δB/B ✓ |
| R13.30 | Days with max Kp ≥5/6/7/8/9, Analogue 2016-02-20–2018-02-20 | 74/17/3/1/0 of 731 | days | ch13_mtq_authority.py | GFZ Kp file | Counts monotonic ✓ |
| R13.31 | Days with max Kp ≥5/6/7/8/9, 1957–2025 | 3809/1427/523/175/20 of 25202 | days | ch13_mtq_authority.py | GFZ Kp file | Counts monotonic ✓ |
| R13.32 | Days with max Kp ≥5/6/7/8/9, 2024 | 36/22/13/6/1 of 366 | days | ch13_mtq_authority.py | GFZ Kp file | Counts monotonic ✓ |
| T13.bdot_tau_shorter_pct_mean | B-dot time constant shorter (dipole vs IGRF), mean | 5.525 | % | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.ratio_sq_max | max (|B|sim/|B|igrf)² | 3.293 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.min_rod_over_max_res | min MTQ torque / max residual torque | 56.36 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.mean_rod_over_aero_cfg | mean MTQ torque / aero torque at cfg ρ | 247.6 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.cfg_over_F140 | cfg ρ / track ρ F140 | 4.266 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.bias_field_nT_0p15m | Field of 0.0112 A·m² at 0.15 m on axis | 662.5 | nT | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.mres_2pct_Am2 | Residual dipole at 2 % rule | 0.01133 | A·m² | ch13_problems.py | from rows above | Arithmetic ✓ |
| P13.1 | P13_1_torque_equator_Nm | 3.779e-05 |  | ch13_problems.py |  | see chapter |
| P13.1 | P13_1_Beq_uT | 23.62 |  | ch13_problems.py |  | see chapter |
| P13.2 | P13_2_vec_rms_uT | 8.972 |  | ch13_problems.py |  | see chapter |
| P13.2 | P13_2_mag_rms_uT | 6.34 |  | ch13_problems.py |  | see chapter |
| P13.2 | P13_2_dir_rms_deg | 10.67 |  | ch13_problems.py |  | see chapter |
| P13.3 | P13_3_mres_allow_Am2 | 0.005664 |  | ch13_problems.py |  | see chapter |
| P13.3 | P13_3_eosat_over_allow | 1.974 |  | ch13_problems.py |  | see chapter |
| P13.4 | P13_4_err_min_deg | 0.5534 |  | ch13_problems.py |  | see chapter |
| P13.4 | P13_4_err_max_deg | 1.563 |  | ch13_problems.py |  | see chapter |
| P13.5 | P13_5_frac_psi_lt30 | {"X": 0.1545138888888889, "Y": 0.0, "Z": 0.5517361111111111} |  | ch13_problems.py |  | see chapter |
| P13.6 | P13_6_ratio_cfg_over_F200 | 1.796 |  | ch13_problems.py |  | see chapter |
| P13.6 | P13_6_orbits_to_0p030 | 40.62 |  | ch13_problems.py |  | see chapter |
| P13.6 | P13_6_days_to_0p030 | 2.666 |  | ch13_problems.py |  | see chapter |
| P13.7 | P13_7_noise_err_max_deg | 0.1563 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_B0_2026_nT | 2.971e+04 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_B0_2029_nT | 2.966e+04 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_change_nT | -48.45 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_change_pct | -0.1631 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_pole_move_deg | 0.1242 |  | ch13_problems.py |  | see chapter |
