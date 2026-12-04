"""The whole VALIDATION.md (``c2o-gnc_lab validate --write VALIDATION.md``).

Section 1 is computed from the benchmark files at run time; sections 2-5 list the
independent-route checks, the EOSAT-1 numbers and the external programs, each with the test
that asserts it, so a reader can rerun every line with ``pytest tools/gnc_lab/tests``.
"""
from __future__ import annotations

import platform
from datetime import date

from . import __version__
from ._core import bench

INDEPENDENT = [
    ("Quaternion algebra", "dcm(q1 q2) = dcm(q1) dcm(q2), dcm/quaternion round trip, exact propagation against RK4 of q' = 1/2 Omega q, 2000 random attitudes", "rel. 1e-12", "test_gnc_lab_quat_wahba.py::test_quaternion_identities"),
    ("Wahba solvers", "TRIAD, q-method, QUEST and SVD agree with the truth on noise-free data (four routes), incl. a 180 deg rotation (QUEST sequential rotation)", "1e-8 rad", "test_gnc_lab_quat_wahba.py::test_solvers_agree_noise_free"),
    ("q-method covariance", "1000-run Monte Carlo RSS of the q-method, QUEST and SVD errors against sqrt(diag P) and against Markley and Mortari's Table 1 (38.41, 3.829 arcsec)", "8 %", "test_gnc_lab_quat_wahba.py::test_star_tracker_scenario_monte_carlo"),
    ("TRIAD covariance", "Shuster-Oh formula against 20 000-draw Monte Carlo (books/S4 Table 7.1 method)", "2 % at 90 and 30 deg; 7 % at 10 deg (2 deg noise on a 10 deg separation is no longer small)", "test_gnc_lab_quat_wahba.py::test_triad_covariance_against_monte_carlo"),
    ("Riccati steady state", "solve_discrete_are against the iterated covariance recursion; continuous closed form lies between prior and posterior", "rel. 1e-9", "test_gnc_lab_mekf.py::test_riccati_two_routes"),
    ("MEKF filter", "6-state filter covariance after 3000 steps equals the single-axis DARE prior on each cross axis (zero rate)", "1 %", "test_gnc_lab_mekf.py::test_filter_converges_to_riccati"),
    ("MEKF consistency", "Attitude NEES over 50 seeded runs inside the chi-square band; 1.5 x truth ARW pushes it out (books/S4 WE8.2 cases A and D)", "band", "test_gnc_lab_mekf.py::test_nees_matched_and_mismatched"),
    ("Coast growth", "closed-form random-walk bound against propagating the 6-state filter without updates", "2 %", "test_gnc_lab_mekf.py::test_coast_closed_form_against_filter"),
    ("Magnetometer calibration", "formal sigmas against the scatter of 40 seeded solutions", "30 %", "test_gnc_lab_magcal_control.py::test_magcal_covariance_honest"),
    ("Loop design", "closed-form overshoot and 4/(zeta omega_n) settling against RK4 integration of the closed loop", "1 % (overshoot), 5 % (settling)", "test_gnc_lab_magcal_control.py::test_loop_closed_form_against_integration"),
    ("Phase margin", "atan(Kd wc / Kp) against the phase of L(j wc) evaluated numerically", "1e-9", "test_gnc_lab_magcal_control.py::test_phase_margin_numeric"),
    ("Desaturation", "mean decay rate k/2 against the slope of ln|h| from RK4 of h' = -k (h - (h.b) b) with the field rotating at 2 n; the first crossing of 5 mN m s (1226 s) comes before ln 4/(k/2) = 1386 s because |h| oscillates about the mean decay", "3 %", "test_gnc_lab_magcal_control.py::test_desat_planar_against_simulation"),
    ("B-dot", "closed form (lower bound) below the rigid-body simulation; one-rod-failed limiting case (eta 1/3 doubles the time)", "ordering, exact", "test_gnc_lab_magcal_control.py::test_bdot_closed_form_and_limits"),
    ("Rigid body", "momentum conservation (torque-free, wheels spinning) and constant-torque response against the closed form", "rel. 1e-9 / 1e-6", "test_gnc_lab_dynamics.py::test_rigid_body_invariants"),
    ("Environment (adcsbud)", "disturbance torque at the nadir attitude equals adcsbud's torques_along for the same orbit and model", "rel. 1e-9", "test_gnc_lab_dynamics.py::test_disturbances_match_adcsbud_profile"),
    ("Closed loop", "PD hold under a constant torque settles at the loop-design offset T/Kp; with the integral term the clamp (|Ki integ| <= Kp x 0.05 deg) leaves T/Kp - 0.05 deg", "2 %, 3 %", "test_gnc_lab_dynamics.py::test_closed_loop_offset_matches_design"),
    ("Zonal gravity", "J2-J4 accelerations against the central-difference gradient of the zonal potential (books/S5 Ch 7 check)", "1e-10 m/s2", "test_gnc_lab_od.py::test_zonal_acceleration_is_potential_gradient"),
    ("STM", "variational state-transition matrix against finite differences of the propagated trajectory over 1 h", "rel. 1e-5", "test_gnc_lab_od.py::test_stm_against_finite_difference"),
    ("Batch least squares", "formal covariance against the scatter of 20 seeded batch solutions (NEES band); covariance analysis on the truth equals the batch covariance", "band / rel. 1e-4", "test_gnc_lab_od.py::test_batch_consistency"),
    ("EKF", "mean NIS over five seeded runs equals the measurement dimension within its band; final EKF state agrees with the batch solution mapped by the STM within 3 sigma", "band, 3 sigma", "test_gnc_lab_od.py::test_ekf_against_batch"),
    ("Manoeuvre", "2 a dv / v against the exact Hohmann transfer; the mean semi-major axis from averaging against books/S5 P8.3", "0.1 %, 0.5 km", "test_gnc_lab_od.py::test_manoeuvre_plan"),
    ("Pointing verification", "adcsbud's budget with the Monte Carlo control line, and the empirical 99.73rd percentile of the simulated pointing error, both against APE 0.10 deg", "pass/fail", "test_gnc_lab_cases_cli.py::test_fine_point_verification"),
    ("Export / SIL", "the simulator's own schema loads the exported aocs.yaml; simulator detumble (AOCSBasicModel in a separate process) against gnc_lab's prediction", "30 %", "test_gnc_lab_export_sil.py::test_sil_detumble_against_simulator"),
]

EOSAT1 = [
    ("S4 WE8.1", "MEKF cross-axis sigma before / after update, NOMINAL", "8.13 / 7.29 arcsec", "8.134 / 7.290 arcsec"),
    ("S4 WE8.1", "FINE (4 fixes) before update; knowledge 3 sigma NOMINAL / FINE", "7.95 arcsec; 0.0143 / 0.0125 deg", "7.946 arcsec; 0.01429 / 0.01247 deg"),
    ("S4 WE8.1", "bias knowledge; continuous closed form NOMINAL / FINE", "0.0831 deg/h; 7.71 / 7.51 arcsec", "0.0830 deg/h; 7.707 / 7.506 arcsec"),
    ("S4 WE8.2", "mean attitude NEES, matched case, 50 runs", "2.99 (band 2.36-3.72)", "2.94 (seed 800)"),
    ("S4 WE8.4", "random-walk coast bound at 35.2 min, per axis and 3 sigma total", "0.0851 / 0.442 deg", "0.0850 / 0.4417 deg"),
    ("S4 WE7.3", "dual-tracker fused sigma X / Y / Z", "4.24 / 5.82 / 9.79 arcsec", "4.243 / 5.818 / 9.789 arcsec"),
    ("S4 Table 7.1", "TRIAD RSS at 90 / 30 / 10 deg", "3.46 / 6.00 / 16.41 deg", "3.464 / 6.000 / 16.41 deg"),
    ("S4 WE5.1", "magnetometer bias 1 sigma X / Y / Z, one nadir orbit; body Y field RMS", "4 / 65 / 3 nT; 1103 nT", "3.6 / 68 / 2.7 nT; 1103 nT"),
    ("S4 Ch 10", "NOMINAL Kp X/Y/Z; effective omega and damping; overshoot; settling", "5.76e-4, 4.80e-4, 1.92e-4; 0.0566, 0.495; 16.7 %; 143 s", "same to 3 figures"),
    ("S4 Ch 10", "phase margin with 0.75 s delay / delay margin, NOMINAL FINE SLEW DESAT", "48.3/11.8, 47.9/5.6, 56.2/8.0, 49.9/24.3", "48.3/11.8, 47.9/5.6, 56.2/8.0, 49.9/24.3"),
    ("S4 Ch 10", "disturbance offset (RSS torque, Y); lag without feed-forward", "0.0773 deg; 1.107 deg", "0.0773 deg; 1.107 deg"),
    ("S4 H6", "B-dot closed form; RK4 rigid body (ideal B-dot); mean rod dipole", "2279 s; 4086 s; 0.44 A m2", "2279 s; 4086 s; 0.44 A m2"),
    ("S4 Ch 9", "planar dump 20 -> 5 mN m s at k = 0.002; gain optimum with I = 0.180 kg m2", "1386 s; 5.22e5", "1386 s; 5.225e5"),
    ("S4 Ch 11", "FINE estimator noise, actual (books: single-axis Riccati 4.81 arcsec)", "4.81 arcsec", "4.2 arcsec per cross axis (closed-loop MEKF, 8 runs)"),
    ("S5 Ch 8 F1", "2 a dv / v for 0.85 m/s", "1533.9 m", "1533.9 m"),
    ("S5 P8.3", "mean semi-major axis of the orbit.yaml TLE orbit", "6868.9 km (orbit.yaml), Brouwer 6868.88 km", "6868.91 km"),
    ("S5 Ch 7 K2", "NEES band, 6 dof, 25 runs", "4.72-7.43", "4.72-7.43"),
    ("aocs.yaml", "simulator B-dot sweep: detumble from 14 deg/s at k = 5e5", "4322 s (config comment)", "SIL: simulator 3764 s, gnc_lab 3774 s (seed 1, phase 0)"),
]

FINDINGS = [
    "Momentum dump, planar model (books/S4 Ch 9): the rate k/2 is the mean exponential decay; |h| oscillates about it at the field sweep, so 20 -> 5 mN m s is first reached at 1226 s against ln 4 / (k/2) = 1386 s (k = 0.002 1/s, field at 2 n). The volume's 3-D model gives 1163 s. The 1386 s figure is a mean-rate estimate, not a first-passage time.",
    "FINE integral term: the simulator's clamp (|Ki integ| <= Kp x 0.05 deg) caps the offset the integral can remove at 0.05 deg. With the NOMINAL gains the worst-case RSS torque needs 0.077 deg, so 0.027 deg would remain; with the FINE gains the offset is 0.019 deg and the clamp does not bind.",
    "Software in the loop: the simulator's AOCS model, loaded from the exported aocs.yaml in a separate process, detumbles from 14 deg/s in 3764 s (seed 1, phase 0); gnc_lab with the simulator's sensor pipeline gives 3774 s (ratio 1.003). The ideal B-dot (books/S4 H6) gives 4086 s.",
    "Magnetometer calibration over one nadir orbit reproduces books/S4 WE5.1 when the orbit geometry of the TLE epoch is used (RAAN 120 deg, Earth rotation angle 148.84 deg): Y bias 1 sigma 68 nT (book 65 nT), body Y field RMS 1103 nT (book 1103 nT).",
]

ESTIMATES = [
    "MEKF Monte Carlo, coast, magnetometer calibration, loop design numbers, B-dot and momentum dump, the closed-loop simulation and Monte Carlo, the EKF, the manoeuvre plan and the SIL comparison carry only closed-form, consistency and model-to-model checks. They print \"engineering estimate\" and write NUMBERS rows of kind `estimated`.",
    "The Wahba covariance (Markley and Mortari 2000), the single-axis Riccati steady state (Markley 2000) and the batch least-squares solver (NIST StRD Misra1a) reproduce published open cases and are \"benchmarked\".",
]


def document(results) -> str:
    import numpy
    import scipy
    lines = ["# c2o_gnc_lab validation cases", "",
             f"Written by `c2o-gnc_lab validate --write` on {date.today().isoformat()} with c2o_gnc_lab "
             f"{__version__}, Python {platform.python_version()}, numpy {numpy.__version__}, "
             f"scipy {scipy.__version__}.", "",
             "Status column: **V** = published open source read on the date shown (PDF or data file "
             "fetched); **consistency** = agreement with a number a C2O volume already publishes in its "
             "`NUMBERS.md`; closed forms are tested in section 2.", "",
             "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md"),
             f"{sum(r.passed for r in results)} of {len(results)} pass.", "",
             "## 2. Independent-route checks (tests)", "",
             "| # | Quantity | Check | Tolerance | Test |", "|---|---|---|---|---|"]
    for i, (q, c, t, test) in enumerate(INDEPENDENT, 1):
        lines.append(f"| {i} | {q} | {c} | {t} | `{test}` |")
    lines += ["", "## 3. EOSAT-1 numbers the tool reproduces", "",
              "| Source | Quantity | Value in the source | Tool |", "|---|---|---|---|"]
    for s, q, v, t in EOSAT1:
        lines.append(f"| {s} | {q} | {v} | {t} |")
    lines += ["", "The examples in `examples/eosat1/` produce these values; `tests/test_gnc_lab_cases_cli.py` "
              "and the benchmark files assert them.", "",
              "## 4. External programs", "",
              "| Program | Licence | Use | Status here |", "|---|---|---|---|",
              "| EOSAT-1 simulator `AOCSBasicModel` (sim/) | GPL-3.0 | SIL route: loads the exported aocs.yaml with its own schema and flies a detumble, in a separate `python -I -B` process | run in the tests when `sim/` is present |",
              "| Basilisk `bsk` 2.12.2 (PyPI, 1 Nov 2026) | ISC | planned independent closed-loop route (P2) | not installed in this environment (installation was not permitted); no test depends on it |",
              "| 42 (NASA GSFC, GSC-16720-1) | NASA open source (licence name to confirm) | planned external FSW-in-the-loop route over its socket interface (P3) | not installed |",
              "| sgp4 2.27 | MIT | truth orbit from the EOSAT-1 TLE | installed |",
              "| scipy | BSD-3 | DOP853 integration, solve_discrete_are, chi-square | installed |", "",
              "## 5. Findings", ""]
    lines += [f"* {e}" for e in FINDINGS]
    lines += ["", "## 6. Engineering estimates", ""]
    lines += [f"* {e}" for e in ESTIMATES]
    lines.append("")
    return "\n".join(lines)
