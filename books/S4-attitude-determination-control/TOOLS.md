# S4 — Tools

> **Review note (2026-12-03).** `tools/TOOL_MAP.md` now exists and assigns the AOCS tool to S4 as T8 `adcsbud`; Appendix C adopts it in place of T1–T3 below. No AOCS tool has been built; every number in the volume comes from `analysis/`.

What S4 needs from software: the existing EOSAT-1 simulator modules it uses and documents, and three new C2O tools. The series tool map `tools/TOOL_MAP.md` does not exist yet (only `tools/LICENSE` is present), so no other volume has claimed these tools; the editor should register them before anyone builds them (open question 7). All new tools follow the brief: MIT licence, Python package under `tools/<name>/`, README, CLI, YAML inputs, tests that reproduce an open published benchmark.

## 1. Existing capabilities in `sim/` and `design/`

| Module | What it provides | Chapters | How S4 uses it |
|---|---|---|---|
| `sim/packages/smo-common/src/smo_common/attitude.py` | Scalar-last quaternion algebra (`quat_mult`, `quat_to_dcm` mapping ECI to body, `dcm_to_quat`, `quat_error_vec`, `quat_slerp`), `lvlh_dcm`, `sun_frame_dcm`, tilted-dipole field `igrf_dipole_eci`, `gmst_from_position`, `triad` | 2, 4, 7 | Conventions box in Chapter 2 is written from this file; Chapter 7's TRIAD example calls `triad` and checks it against the q-method. Chapter 4 compares the tilted dipole with IGRF-13. |
| `sim/packages/smo-simulator/src/smo_simulator/models/aocs_basic.py` (`AOCSBasicModel`) | Rigid-body truth (RK4, h = 0.5 s, wheel gyroscopic coupling), pyramid wheels with pseudo-inverse allocation, null-space bias control, torque clamp, motor lag, coulomb and viscous friction, bearing degradation; magnetorquers (τ = m × B, clamp, per-rod failure); four disturbance torques plus thrust-misalignment torque; sensor models (dual star tracker with sun blinding, six CSS heads, single magnetometer, three gyros with Gauss–Markov bias, temperature coefficient, saturation, GPS TTFF); modes 0–9 with guards, B-dot (`_tick_detumble`), magnetic sun pointing (`_mag_sun_dipole`), quaternion PD with gyroscopic feed-forward and FINE integral (`_pd_torque`), slew, cross-product desaturation (`_tick_desat`), SECULAR fast path; failure injection | 3–6, 9, 10, 12, 15 | Source of every EOSAT-1 closed-loop example. Chapters cite function names and configuration keys, never screens (screens stay in O1 Appendix C). |
| `sim/packages/smo-simulator/src/smo_simulator/models/aocs_estimator.py` (`MEKF6`) | 6-state MEKF (attitude error + gyro bias), Farrenkopf process noise, Joseph update, ST quaternion update with NEA/bias split, vector updates, 3σ innovation gate, knowledge 3σ output | 8 | Chapter 8 derives the filter and then reads this implementation line by line as the worked example; consistency tests (NEES) run against it. |
| `sim/tests/test_simulator/test_aocs_dynamics.py` and siblings | Momentum conservation, constant-torque response, MTQ torque magnitude, gravity gradient at 45°, SRP in eclipse, MEKF convergence and consistency, NOMINAL and FINE error bands, slew, detumble, desat, fine-ready gating | 13 | Chapter 13 uses these as the model's verification evidence (unit tests against closed-form cases) and as the template for the student problems. |
| `sim/configs/eosat1/fdir/`, `subsystems/fdir.yaml`, `aocs/aocs_mode_codes.yaml` | FDIR rules (att_error > 5° for 420 s → COARSE_SUN, wheel temperature, undervoltage → AOCS safe), mode table | 12 | Mode and FDIR chapter tables are generated from these files. |
| `sim/ADCS_failure_sim/cubesat_adcs_sim.py` and `sim/tools/adcs_sim_viewer.py` | Stand-alone 3U nadir-pointing ADCS telemetry simulator with a debris-strike fault, 38 channels, CSV output, browser viewer | 12, 15 | Anomaly diagnosis exercise (CERISE-style strike) in Chapters 12 and 15. |
| `sim/tools/power_budget.py`, `sim/tools/orbit_tools.py` | β-angle and eclipse over the year; orbit propagation | 4, 5, 12 | β range (−20.8° to −31.2°) for sun-sensor and star-tracker geometry. |
| `design/packages/spacecdf-common/src/spacecdf_common/physics/aocs.py` | SpaceCDF concept-level `compute_disturbance_torques` and `compute_aocs_design` (wheel and MTQ sizing, sensor selection by pointing requirement) | 1, 4, 6 | Bridge from D1: Chapter 1 shows what the concept tool computes, Chapters 4 and 6 refine it. |

Gaps in the simulator that S4 works around (the volume does not edit `sim/`): one inertia tensor for all phases (E1); constant atmospheric density (E3); no wheel imbalance or structural flexibility (jitter is done analytically in Chapter 11); tilted dipole instead of IGRF; Earth-limb blinding of the trackers is a display constraint only.

## 2. New C2O tools

### T1 — `tools/adcs_sizing/`

- **Purpose.** Environment, disturbance and actuator sizing for small spacecraft: the numbers behind Chapters 4, 6 and 9.
- **Inputs (YAML).** Orbit (TLE or elements), attitude profile (nadir, sun, inertial), mass properties (stowed and deployed), surface model (a list of flat plates with area, normal, C_D, specular and diffuse coefficients, centre of pressure), residual dipole, atmosphere case (F10.7, Ap) and field model choice (dipole, IGRF-13/14), wheel geometry and capacity, rod dipoles, B-dot gain.
- **Method.** Propagates the orbit over N orbits; evaluates gravity gradient (vector form), free-molecular aerodynamic and SRP torques per plate with shadowing ignored, residual-dipole torque with IGRF; integrates the body-frame torque to give secular and cyclic momentum per orbit; wheel envelope by linear programming (as H4); magnetorquer authority statistics over the orbit; B-dot detumble by the closed form and a rigid-body RK4 run (as H6); dump time with the cross-product law.
- **Validation benchmarks (open, citable).** (a) Closed-form torque cases in NASA SP-8024 (gravity gradient), SP-8058 (aerodynamic), SP-8027 (radiation) and SP-8018 (magnetic); (b) IGRF field values against the test values published with IGRF-13 (ALKEN-2021) and the NOAA calculator; (c) density against NRLMSIS 2.0 reference outputs (EMMERT-2021); (d) a Basilisk cross-run of gravity-gradient and momentum-management scenarios (BASILISK, BASILISK-MTB) for the same spacecraft; (e) the EOSAT-1 simulator's own measured numbers (4322 s detumble, 1521 s dump) as a regression, labelled as a model-to-model comparison because the simulator is itself under test.
- **Chapters.** 4, 6, 9; problems in 1 and 12.

### T2 — `tools/pointing_budget/`

- **Purpose.** Pointing and knowledge error budgets in the indices and statistical interpretations of ECSS-E-ST-60-10C, following the steps of ESSB-HB-E-003.
- **Inputs (YAML).** Requirement set (index, window, confidence, interpretation), error sources (type: bias, random, periodic, drift; distribution; time and ensemble parameters; projection onto the line of sight), transfer from source to line of sight (static gain or a simple transfer function for jitter), combination rules.
- **Method.** Builds the error tree; for each index computes the per-source contributions (mean and variance, or periodic amplitude), combines them per the handbook rules (sum of means, RSS of variances, periodic treated by its distribution), and returns the margin against each requirement; writes the waterfall figure data and a Markdown table for the chapter.
- **Validation benchmarks (open, citable).** The worked budget examples in ECSS-E-HB-60-10A and ESSB-HB-E-003 (free after registration); a cross-check with ESA's PEET (described in ECSS-TRN-E60-CP as an open Matlab toolbox implementing the handbook) on one shared case; the D1 §10.4 EOSat-3U budget as a regression.
- **Chapters.** 11; used in 5 (sensor lines), 6 (jitter), 15 (in-orbit budget update).

### T3 — `tools/attitude_estimation/`

- **Purpose.** Reference implementations for teaching and checking: TRIAD, Davenport q-method, QUEST, SVD (Markley), quaternion averaging, and a 6-state MEKF with gyro bias; consistency tools (NEES, NIS, innovation whiteness).
- **Inputs (YAML).** Vector observation sets with weights and noise, or a truth trajectory file from the simulator with sensor noise parameters; filter tuning.
- **Method.** Closed-form and eigenvalue solutions of Wahba's problem; error-state MEKF with the conventions of SOLA-2017 stated against the simulator's scalar-last ECI-to-body convention; Monte Carlo harness.
- **Validation benchmarks (open, citable).** (a) Noise-free two-vector case, where TRIAD, q-method and QUEST must return the same attitude to machine precision; (b) quaternion averaging test cases of MARKLEY-2007 (NTRS); (c) error-state propagation and reset equations of SOLA-2017; (d) Basilisk's InertialUKF scenario as an independent estimator on the same data (BASILISK); (e) the simulator's `MEKF6` as a model comparison.
- **Chapters.** 7, 8; used in 13 (Monte Carlo) and 15 (calibration).

## 3. Not proposed

- A full attitude simulator: the EOSAT-1 simulator, Basilisk and 42 already exist, and S4 documents the first and uses the other two for cross-checks.
- A star-identification tool: one worked example in Chapter 5 is enough; the volume cites TETRA (BROWN-2017) as an open approach.
