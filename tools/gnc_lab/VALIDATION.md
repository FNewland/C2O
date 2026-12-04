# c2o_gnc_lab validation cases

Written by `c2o-gnc_lab validate --write` on 2026-12-04 with c2o_gnc_lab 0.1.0, Python 3.13.18, numpy 2.5.3, scipy 1.18.1.

Status column: **V** = published open source read on the date shown (PDF or data file fetched); **consistency** = agreement with a number a C2O volume already publishes in its `NUMBERS.md`; closed forms are tested in section 2.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| Steady-state drift-bias sigma, random-walk bias, star tracker every 1 s (rad/s) | 4.675e-08 | 4.67027e-08 | ±6e-11 | pass | Markley, F. L., Analytic Steady-State Accuracy of a Spacecraft Attitude Estimator, NASA GSFC preprint, 2000, NTRS 20000086664, Numerical Example, Eqs. (56a)-(56d): steady-state drift bias sigma between 0.0467 and 0.0468 urad/s for star-tracker update times 0.01-100 s (V, 2026-12-04) <https://ntrs.nasa.gov/citations/20000086664> |
| Steady-state drift-bias sigma, random-walk bias, star tracker every 100 s (rad/s) | 4.675e-08 | 4.67051e-08 | ±6e-11 | pass | Markley, F. L., Analytic Steady-State Accuracy of a Spacecraft Attitude Estimator, NASA GSFC preprint, 2000, NTRS 20000086664, Numerical Example, Eqs. (56a)-(56d): steady-state drift bias sigma between 0.0467 and 0.0468 urad/s for star-tracker update times 0.01-100 s (V, 2026-12-04) <https://ntrs.nasa.gov/citations/20000086664> |
| QUEST covariance about the boresight, five-star tracker scenario (arcsec2) | 1565 | 1564.76 | ±1.0 | pass | Markley, F. L. and Mortari, D., New Developments in Quaternion Estimation from Vector Observations, Richard H. Battin Astrodynamics Symposium, College Station TX, 20-21 March 2000, NASA preprint NTRS 20000034107, Eq. (88) (star-tracker scenario, Eq. (87) vectors, 6 arcsec per axis) (V, 2026-12-04) <https://ntrs.nasa.gov/citations/20000034107> |
| QUEST covariance across the boresight, five-star tracker scenario (arcsec2) | 7.2 | 7.2166 | ±0.05 | pass | Markley, F. L. and Mortari, D., New Developments in Quaternion Estimation from Vector Observations, Richard H. Battin Astrodynamics Symposium, College Station TX, 20-21 March 2000, NASA preprint NTRS 20000034107, Eq. (88) (star-tracker scenario, Eq. (87) vectors, 6 arcsec per axis) (V, 2026-12-04) <https://ntrs.nasa.gov/citations/20000034107> |
| Gauss-Newton batch solver, NIST Misra1a: certified rss (covariance scaled by the residual variance) | 0.124551 | 0.124551 | ±0.0001 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Gauss-Newton batch solver, NIST Misra1a: certified sd_b1 (covariance scaled by the residual variance) | 2.70701 | 2.70701 | ±0.0001 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Gauss-Newton batch solver, NIST Misra1a: certified sd_b2 (covariance scaled by the residual variance) | 7.26687e-06 | 7.26687e-06 | ±0.0001 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Gauss-Newton batch solver, NIST Misra1a from start 1: b1 | 238.942 | 238.942 | ±1e-05 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Gauss-Newton batch solver, NIST Misra1a from start 1: b2 | 0.000550156 | 0.000550156 | ±1e-05 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Gauss-Newton batch solver, NIST Misra1a from start 2: b1 | 238.942 | 238.942 | ±1e-05 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Gauss-Newton batch solver, NIST Misra1a from start 2: b2 | 0.000550156 | 0.000550156 | ±1e-05 % | pass | NIST/ITL Statistical Reference Datasets (StRD), nonlinear regression, Misra1a (Misra, D., NIST 1978), certified values (V, 2026-12-04) <https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat> |
| Planar B-dot gain optimum k* = 2 omega_B I_max / B^2 | 522000 | 522462 | ±0.2 % | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 9 (k* = 5.22e5 A m2 (T/s)^-1 with I 0.180 kg m2, B_rms 39.0 uT, omega_B = 2 n) (consistency, 2026-12-04) |
| Cross-product dump 20 -> 5 mN m s, planar model, k = 0.002 1/s | 1386 s | 1386.29 s | ±0.5 s | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 9 (planar, configured k 0.002: 20 -> 5 in 1386 s) (consistency, 2026-12-04) |
| NOMINAL loop about Y: crossover_rad_s | 0.0716 | 0.0716346 | ±5e-05 | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (crossover 0.0716 rad/s) (consistency, 2026-12-04) |
| NOMINAL loop about Y: delay_margin_s | 11.8 s | 11.7783 s | ±0.05 s | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (delay margin 11.8 s) (consistency, 2026-12-04) |
| NOMINAL loop about Y: kp | 0.00048 | 0.00048 | ±0.2 % | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (Kp Y 4.80e-4 N m/rad) (consistency, 2026-12-04) |
| NOMINAL loop about Y: ramp_lag_rad | 1.107 deg | 1.10665 deg | ±0.0005 deg | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (lag without rate feed-forward 1.107 deg) (consistency, 2026-12-04) |
| NOMINAL loop about Y: disturbance_offset_rad | 0.0773 deg | 0.0773493 deg | ±5e-05 deg | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (disturbance offset 0.0773 deg (RSS torque, Y)) (consistency, 2026-12-04) |
| NOMINAL loop about Y: overshoot | 0.167 | 0.167025 | ±0.0005 | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (actual overshoot 16.7 %) (consistency, 2026-12-04) |
| NOMINAL loop about Y: phase_margin_delay_deg | 48.3 | 48.3424 | ±0.05 | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (phase margin 48.3 deg with 0.75 s delay) (consistency, 2026-12-04) |
| NOMINAL loop about Y: settling_2pct_s | 143 s | 142.857 s | ±0.5 s | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (2 % settling 143 s) (consistency, 2026-12-04) |
| NOMINAL loop about Y: omega_eff | 0.0566 | 0.0565685 | ±5e-05 | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (effective omega 0.0566 rad/s) (consistency, 2026-12-04) |
| NOMINAL loop about Y: zeta_eff | 0.495 | 0.494975 | ±0.0005 | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 10 (effective damping 0.495) (consistency, 2026-12-04) |
| B-dot detumble time, closed form (stowed inertia) | 2279 s | 2279.02 s | ±1.0 s | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md H6 (2279 s, 0.40 orbit) (consistency, 2026-12-04) |
| B-dot detumble time, RK4 rigid body with ideal B-dot (EOSAT-1 control example) | 4086 s | 4086 s | ±1.0 s | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md H6 and NUMBERS_ch09 (4086 s, 0.72 orbit; independent of the simulator code) (consistency, 2026-12-04) |
| TRIAD RSS error, 30 deg separation, 2 deg on both vectors | 6 deg | 6 deg | ±0.005 deg | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md Chapter 7 Table 7.1 (6.00 deg formula, 5.94 deg Monte Carlo) (consistency, 2026-12-04) |
| Dual star tracker fused sigma about X (ST1 +Z, ST2 45 deg towards +Y) | 4.24 arcsec | 4.24264 arcsec | ±0.005 arcsec | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE7.3 Table 7.3 (fused 4.24, 5.82, 9.79 arcsec) (consistency, 2026-12-04) |
| Dual star tracker fused sigma about Y (ST1 +Z, ST2 45 deg towards +Y) | 5.82 arcsec | 5.81755 arcsec | ±0.005 arcsec | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE7.3 Table 7.3 (fused 4.24, 5.82, 9.79 arcsec) (consistency, 2026-12-04) |
| Dual star tracker fused sigma about Z (ST1 +Z, ST2 45 deg towards +Y) | 9.79 arcsec | 9.78903 arcsec | ±0.005 arcsec | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE7.3 Table 7.3 (fused 4.24, 5.82, 9.79 arcsec) (consistency, 2026-12-04) |
| EOSAT-1 knowledge 3 sqrt(tr P), NOMINAL (deg) | 0.0143 deg | 0.0142928 deg | ±5e-05 deg | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE8.1 (knowledge 3 sigma 0.0143 deg; simulator manual ~0.015 deg) (consistency, 2026-12-04) |
| EOSAT-1 MEKF cross-boresight sigma after update, NOMINAL | 7.29 arcsec | 7.2899 arcsec | ±0.005 arcsec | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE8.1 Table 8.1 (DARE posterior 7.29 arcsec) (consistency, 2026-12-04) |
| EOSAT-1 MEKF cross-boresight sigma before update, FINE (4 fixes averaged) | 7.95 arcsec | 7.94564 arcsec | ±0.005 arcsec | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE8.1 Table 8.1 (7.95 arcsec) (consistency, 2026-12-04) |
| EOSAT-1 MEKF cross-boresight sigma before update, NOMINAL (1 fix/s) | 8.13 arcsec | 8.13423 arcsec | ±0.005 arcsec | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE8.1 Table 8.1 (DARE prior 8.13 arcsec) (consistency, 2026-12-04) |
| NEES acceptance band, 3 dof, 50 runs, 95 %: lower edge | 2.36 | 2.35969 | ±0.005 | pass | consistency with books/S4-attitude-determination-control/NUMBERS.md WE8.2 (band 2.36-3.72 from chi2(150)/50) (consistency, 2026-12-04) |
| Semi-major-axis change for a 0.85 m/s along-track impulse, 2 a dv / v | 1533.9 m | 1533.9 m | ±0.05 m | pass | consistency with books/S5-orbit-determination-control-propulsion/NUMBERS.md Chapter 8 F1 (2 a dv / v = 1533.9 m) (consistency, 2026-12-04) |
| NEES acceptance band, 6 dof, 25 runs, 95 %: upper edge | 7.43 | 7.43202 | ±0.005 | pass | consistency with books/S5-orbit-determination-control-propulsion/NUMBERS.md Chapter 7 K2 (EKF NEES bounds 4.72-7.43, M = 25) (consistency, 2026-12-04) |

36 of 36 pass.

## 2. Independent-route checks (tests)

| # | Quantity | Check | Tolerance | Test |
|---|---|---|---|---|
| 1 | Quaternion algebra | dcm(q1 q2) = dcm(q1) dcm(q2), dcm/quaternion round trip, exact propagation against RK4 of q' = 1/2 Omega q, 2000 random attitudes | rel. 1e-12 | `test_gnc_lab_quat_wahba.py::test_quaternion_identities` |
| 2 | Wahba solvers | TRIAD, q-method, QUEST and SVD agree with the truth on noise-free data (four routes), incl. a 180 deg rotation (QUEST sequential rotation) | 1e-8 rad | `test_gnc_lab_quat_wahba.py::test_solvers_agree_noise_free` |
| 3 | q-method covariance | 1000-run Monte Carlo RSS of the q-method, QUEST and SVD errors against sqrt(diag P) and against Markley and Mortari's Table 1 (38.41, 3.829 arcsec) | 8 % | `test_gnc_lab_quat_wahba.py::test_star_tracker_scenario_monte_carlo` |
| 4 | TRIAD covariance | Shuster-Oh formula against 20 000-draw Monte Carlo (books/S4 Table 7.1 method) | 2 % at 90 and 30 deg; 7 % at 10 deg (2 deg noise on a 10 deg separation is no longer small) | `test_gnc_lab_quat_wahba.py::test_triad_covariance_against_monte_carlo` |
| 5 | Riccati steady state | solve_discrete_are against the iterated covariance recursion; continuous closed form lies between prior and posterior | rel. 1e-9 | `test_gnc_lab_mekf.py::test_riccati_two_routes` |
| 6 | MEKF filter | 6-state filter covariance after 3000 steps equals the single-axis DARE prior on each cross axis (zero rate) | 1 % | `test_gnc_lab_mekf.py::test_filter_converges_to_riccati` |
| 7 | MEKF consistency | Attitude NEES over 50 seeded runs inside the chi-square band; 1.5 x truth ARW pushes it out (books/S4 WE8.2 cases A and D) | band | `test_gnc_lab_mekf.py::test_nees_matched_and_mismatched` |
| 8 | Coast growth | closed-form random-walk bound against propagating the 6-state filter without updates | 2 % | `test_gnc_lab_mekf.py::test_coast_closed_form_against_filter` |
| 9 | Magnetometer calibration | formal sigmas against the scatter of 40 seeded solutions | 30 % | `test_gnc_lab_magcal_control.py::test_magcal_covariance_honest` |
| 10 | Loop design | closed-form overshoot and 4/(zeta omega_n) settling against RK4 integration of the closed loop | 1 % (overshoot), 5 % (settling) | `test_gnc_lab_magcal_control.py::test_loop_closed_form_against_integration` |
| 11 | Phase margin | atan(Kd wc / Kp) against the phase of L(j wc) evaluated numerically | 1e-9 | `test_gnc_lab_magcal_control.py::test_phase_margin_numeric` |
| 12 | Desaturation | mean decay rate k/2 against the slope of ln|h| from RK4 of h' = -k (h - (h.b) b) with the field rotating at 2 n; the first crossing of 5 mN m s (1226 s) comes before ln 4/(k/2) = 1386 s because |h| oscillates about the mean decay | 3 % | `test_gnc_lab_magcal_control.py::test_desat_planar_against_simulation` |
| 13 | B-dot | closed form (lower bound) below the rigid-body simulation; one-rod-failed limiting case (eta 1/3 doubles the time) | ordering, exact | `test_gnc_lab_magcal_control.py::test_bdot_closed_form_and_limits` |
| 14 | Rigid body | momentum conservation (torque-free, wheels spinning) and constant-torque response against the closed form | rel. 1e-9 / 1e-6 | `test_gnc_lab_dynamics.py::test_rigid_body_invariants` |
| 15 | Environment (adcsbud) | disturbance torque at the nadir attitude equals adcsbud's torques_along for the same orbit and model | rel. 1e-9 | `test_gnc_lab_dynamics.py::test_disturbances_match_adcsbud_profile` |
| 16 | Closed loop | PD hold under a constant torque settles at the loop-design offset T/Kp; with the integral term the clamp (|Ki integ| <= Kp x 0.05 deg) leaves T/Kp - 0.05 deg | 2 %, 3 % | `test_gnc_lab_dynamics.py::test_closed_loop_offset_matches_design` |
| 17 | Zonal gravity | J2-J4 accelerations against the central-difference gradient of the zonal potential (books/S5 Ch 7 check) | 1e-10 m/s2 | `test_gnc_lab_od.py::test_zonal_acceleration_is_potential_gradient` |
| 18 | STM | variational state-transition matrix against finite differences of the propagated trajectory over 1 h | rel. 1e-5 | `test_gnc_lab_od.py::test_stm_against_finite_difference` |
| 19 | Batch least squares | formal covariance against the scatter of 20 seeded batch solutions (NEES band); covariance analysis on the truth equals the batch covariance | band / rel. 1e-4 | `test_gnc_lab_od.py::test_batch_consistency` |
| 20 | EKF | mean NIS over five seeded runs equals the measurement dimension within its band; final EKF state agrees with the batch solution mapped by the STM within 3 sigma | band, 3 sigma | `test_gnc_lab_od.py::test_ekf_against_batch` |
| 21 | Manoeuvre | 2 a dv / v against the exact Hohmann transfer; the mean semi-major axis from averaging against books/S5 P8.3 | 0.1 %, 0.5 km | `test_gnc_lab_od.py::test_manoeuvre_plan` |
| 22 | Pointing verification | adcsbud's budget with the Monte Carlo control line, and the empirical 99.73rd percentile of the simulated pointing error, both against APE 0.10 deg | pass/fail | `test_gnc_lab_cases_cli.py::test_fine_point_verification` |
| 23 | Export / SIL | the simulator's own schema loads the exported aocs.yaml; simulator detumble (AOCSBasicModel in a separate process) against gnc_lab's prediction | 30 % | `test_gnc_lab_export_sil.py::test_sil_detumble_against_simulator` |

## 3. EOSAT-1 numbers the tool reproduces

| Source | Quantity | Value in the source | Tool |
|---|---|---|---|
| S4 WE8.1 | MEKF cross-axis sigma before / after update, NOMINAL | 8.13 / 7.29 arcsec | 8.134 / 7.290 arcsec |
| S4 WE8.1 | FINE (4 fixes) before update; knowledge 3 sigma NOMINAL / FINE | 7.95 arcsec; 0.0143 / 0.0125 deg | 7.946 arcsec; 0.01429 / 0.01247 deg |
| S4 WE8.1 | bias knowledge; continuous closed form NOMINAL / FINE | 0.0831 deg/h; 7.71 / 7.51 arcsec | 0.0830 deg/h; 7.707 / 7.506 arcsec |
| S4 WE8.2 | mean attitude NEES, matched case, 50 runs | 2.99 (band 2.36-3.72) | 2.94 (seed 800) |
| S4 WE8.4 | random-walk coast bound at 35.2 min, per axis and 3 sigma total | 0.0851 / 0.442 deg | 0.0850 / 0.4417 deg |
| S4 WE7.3 | dual-tracker fused sigma X / Y / Z | 4.24 / 5.82 / 9.79 arcsec | 4.243 / 5.818 / 9.789 arcsec |
| S4 Table 7.1 | TRIAD RSS at 90 / 30 / 10 deg | 3.46 / 6.00 / 16.41 deg | 3.464 / 6.000 / 16.41 deg |
| S4 WE5.1 | magnetometer bias 1 sigma X / Y / Z, one nadir orbit; body Y field RMS | 4 / 65 / 3 nT; 1103 nT | 3.6 / 68 / 2.7 nT; 1103 nT |
| S4 Ch 10 | NOMINAL Kp X/Y/Z; effective omega and damping; overshoot; settling | 5.76e-4, 4.80e-4, 1.92e-4; 0.0566, 0.495; 16.7 %; 143 s | same to 3 figures |
| S4 Ch 10 | phase margin with 0.75 s delay / delay margin, NOMINAL FINE SLEW DESAT | 48.3/11.8, 47.9/5.6, 56.2/8.0, 49.9/24.3 | 48.3/11.8, 47.9/5.6, 56.2/8.0, 49.9/24.3 |
| S4 Ch 10 | disturbance offset (RSS torque, Y); lag without feed-forward | 0.0773 deg; 1.107 deg | 0.0773 deg; 1.107 deg |
| S4 H6 | B-dot closed form; RK4 rigid body (ideal B-dot); mean rod dipole | 2279 s; 4086 s; 0.44 A m2 | 2279 s; 4086 s; 0.44 A m2 |
| S4 Ch 9 | planar dump 20 -> 5 mN m s at k = 0.002; gain optimum with I = 0.180 kg m2 | 1386 s; 5.22e5 | 1386 s; 5.225e5 |
| S4 Ch 11 | FINE estimator noise, actual (books: single-axis Riccati 4.81 arcsec) | 4.81 arcsec | 4.2 arcsec per cross axis (closed-loop MEKF, 8 runs) |
| S5 Ch 8 F1 | 2 a dv / v for 0.85 m/s | 1533.9 m | 1533.9 m |
| S5 P8.3 | mean semi-major axis of the orbit.yaml TLE orbit | 6868.9 km (orbit.yaml), Brouwer 6868.88 km | 6868.91 km |
| S5 Ch 7 K2 | NEES band, 6 dof, 25 runs | 4.72-7.43 | 4.72-7.43 |
| aocs.yaml | simulator B-dot sweep: detumble from 14 deg/s at k = 5e5 | 4322 s (config comment) | SIL: simulator 3764 s, gnc_lab 3774 s (seed 1, phase 0) |

The examples in `examples/eosat1/` produce these values; `tests/test_gnc_lab_cases_cli.py` and the benchmark files assert them.

## 4. External programs

| Program | Licence | Use | Status here |
|---|---|---|---|
| EOSAT-1 simulator `AOCSBasicModel` (sim/) | GPL-3.0 | SIL route: loads the exported aocs.yaml with its own schema and flies a detumble, in a separate `python -I -B` process | run in the tests when `sim/` is present |
| Basilisk `bsk` 2.12.2 (PyPI, 1 Nov 2026) | ISC | planned independent closed-loop route (P2) | not installed in this environment (installation was not permitted); no test depends on it |
| 42 (NASA GSFC, GSC-16720-1) | NASA open source (licence name to confirm) | planned external FSW-in-the-loop route over its socket interface (P3) | not installed |
| sgp4 2.27 | MIT | truth orbit from the EOSAT-1 TLE | installed |
| scipy | BSD-3 | DOP853 integration, solve_discrete_are, chi-square | installed |

## 5. Findings

* Momentum dump, planar model (books/S4 Ch 9): the rate k/2 is the mean exponential decay; |h| oscillates about it at the field sweep, so 20 -> 5 mN m s is first reached at 1226 s against ln 4 / (k/2) = 1386 s (k = 0.002 1/s, field at 2 n). The volume's 3-D model gives 1163 s. The 1386 s figure is a mean-rate estimate, not a first-passage time.
* FINE integral term: the simulator's clamp (|Ki integ| <= Kp x 0.05 deg) caps the offset the integral can remove at 0.05 deg. With the NOMINAL gains the worst-case RSS torque needs 0.077 deg, so 0.027 deg would remain; with the FINE gains the offset is 0.019 deg and the clamp does not bind.
* Software in the loop: the simulator's AOCS model, loaded from the exported aocs.yaml in a separate process, detumbles from 14 deg/s in 3764 s (seed 1, phase 0); gnc_lab with the simulator's sensor pipeline gives 3774 s (ratio 1.003). The ideal B-dot (books/S4 H6) gives 4086 s.
* Magnetometer calibration over one nadir orbit reproduces books/S4 WE5.1 when the orbit geometry of the TLE epoch is used (RAAN 120 deg, Earth rotation angle 148.84 deg): Y bias 1 sigma 68 nT (book 65 nT), body Y field RMS 1103 nT (book 1103 nT).

## 6. Engineering estimates

* MEKF Monte Carlo, coast, magnetometer calibration, loop design numbers, B-dot and momentum dump, the closed-loop simulation and Monte Carlo, the EKF, the manoeuvre plan and the SIL comparison carry only closed-form, consistency and model-to-model checks. They print "engineering estimate" and write NUMBERS rows of kind `estimated`.
* The Wahba covariance (Markley and Mortari 2000), the single-axis Riccati steady state (Markley 2000) and the batch least-squares solver (NIST StRD Misra1a) reproduce published open cases and are "benchmarked".
