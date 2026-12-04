# T24 `gnc_lab`: AOCS and orbit determination and control software, design and test

Written 2026-12-04 in the structure of a `tools/TOOL_MAP.md` section 3 entry. Not merged into
TOOL_MAP. P1 is built at `tools/gnc_lab/` (README, VALIDATION.md).

- **Volumes and chapters.** Owner S4 (Ch 7 attitude from vector observations, Ch 8 MEKF, Ch 9
  magnetic control, Ch 10 three-axis control, Ch 11 pointing budgets as verification, Ch 13 software
  and simulation V&V, Ch 15 in-flight calibration) and S5 (Ch 6 measurements, Ch 7 estimation, Ch 8
  orbit products, Ch 9 manoeuvre design). Also used by V1 (AOCS functional and closed-loop tests in
  AIT, the configuration loaded into the simulator used as EGSE) and O1 (expected behaviour of
  detumble, dumps and OD products in operations).
- **Purpose.** Carry the guidance, navigation and control software from the SpaceCDF Phase A
  sizing to a configuration that the EOSAT-1 simulator's AOCS model loads: design the estimators
  and control laws, test them in a closed loop with their own models and in Monte Carlo campaigns,
  verify them against the S4 pointing budgets (T8 `adcsbud`), determine the orbit and plan the
  corrections that T9 `dvbud` turns into propellant, and fly the exported configuration in the
  simulator (software in the loop). It sits between T8 (budgets: what the AOCS must achieve) and
  `sim/` (operations: the flying configuration).
- **Inputs.** `aocs.yaml` (inertia, wheels, rods, sensors, per-mode `omega_n_rad_s`/`zeta`, B-dot
  and dump gains, transition guards) and `orbit.yaml` (TLE, stations) through `c2o_core.eosat1`;
  S4 extensions (deployed inertia E1, AKE/APE requirements E2) through the extension overlay;
  the T8 pointing case (`c2o.adcsbud.pointing/1`); case YAML (below).
- **Outputs.** Attitude covariances and solver statistics; MEKF steady state, coast growth and
  NEES; magnetometer calibration with honest covariance; loop design tables (gains, effective
  loop, overshoot, settling, crossover, phase and delay margins, disturbance offset, ramp lag);
  B-dot and dump times; closed-loop error statistics (control, knowledge, pointing) with seeds;
  the S4 budget re-evaluated with the Monte Carlo control line and a pass/fail; OD solutions
  (epoch state, formal covariance in RIC, residuals, NEES/NIS); a manoeuvre hand-off file for T9;
  an `aocs.yaml` overlay, the merged file and a config-directory copy; SIL comparison; `NUMBERS.md`
  rows, figures (series style).
- **Case schemas.**
  - `c2o.gnc_lab.attitude/1`: observations (body vectors, sigma), Monte Carlo (runs, seed,
    solvers), TRIAD cases, tracker fusion, checks.
  - `c2o.gnc_lab.estimator/1`: gyro (ARW, Gauss-Markov bias or rate random walk), star tracker
    (NEA cross/roll, low-frequency error, misalignment), update interval, cases (fixes averaged),
    coast durations, NEES campaign (runs, seed, duration, rate, truth mismatch), checks.
  - `c2o.gnc_lab.magcal/1`: orbit and field model, attitude profile, duration and step, injected
    bias and scale, noise, seed, Monte Carlo, checks.
  - `c2o.gnc_lab.control/1`: inertia, modes (from `aocs.yaml` or the case), loop delay,
    disturbance, orbit rate, rate cap, B-dot (gain, rod limit, field, initial and exit rates,
    simulation), dump (gain, h0, h1), checks (phase margin, delay margin, detumble and dump times).
  - `c2o.gnc_lab.closed_loop/1`: spacecraft (inertia, wheel pyramid, rods), orbit, environment
    (adcsbud preset and parameters), sensors, mode (gains, estimator, integral), run (duration,
    step, control interval, settling), Monte Carlo (runs, seed, dispersions), verification
    (pointing case, budget, line to replace, APE requirement), checks.
  - `c2o.gnc_lab.orbit_determination/1`: orbit (EOSAT-1 TLE or circular), truth force model,
    measurements (GNSS position/velocity or two-way range, stations), estimators (batch, EKF),
    Monte Carlo, manoeuvre target, checks.
  - `c2o.gnc_lab.export/1`: per-mode gains, guards, B-dot and dump gains, sensor models, SIL
    scenario and tolerance. Output schema `c2o.gnc_lab.manoeuvre_handoff/1`, plus the same burns as a T9 case
    `c2o.dvbud.blowdown/1` that `c2o-dvbud run` reads unchanged (checked in the tests).
- **Method.**
  - Attitude determination: TRIAD, Davenport q-method, QUEST with sequential rotations, SVD;
    covariance P = [sum (I - b b^T)/sigma^2]^-1; Shuster-Oh TRIAD covariance; quaternion averaging
    (Markley et al. 2007); star-tracker fusion by information sum.
  - Estimation: 6-state MEKF (body rotation-vector error and gyro bias), Farrenkopf process noise
    (Gauss-Markov or random-walk bias), Joseph update, chi-square innovation gate, reset
    q <- dq (x) q; star-tracker and unit-vector updates. Analytic route: single-axis discrete
    Riccati (`solve_discrete_are`) and the continuous closed form; coast growth p(t) = p0 + ...
    + sigma_u^2 t^3/3. Consistency by NEES/NIS against chi-square bands.
  - Magnetometer: attitude-independent |B|^2 residual, linear first guess then weighted
    Gauss-Newton for bias (and diagonal scale).
  - Control: quaternion PD with gyroscopic feed-forward and the simulator's acquisition error
    saturation and clamped FINE integral; Kp = 2 I omega_n^2, Kd = 2 zeta I omega_n on an error of
    2 q_v (effective sqrt 2 omega_n, zeta/sqrt 2); open-loop crossover of (Kd s + Kp)/(I s^2),
    phase margin with a loop delay, delay margin. B-dot m = -k dB/dt with uniform clipping;
    closed-form detumble (saturated + linear phases) and gain optimum 2 omega_B I/B^2.
    Cross-product dump m = k (h x B)/|B|^2, planar mean decay k/2, optimum 4n. Wheel torque by the
    pseudo-inverse of the pyramid axis matrix.
  - Closed loop: rigid body with wheels (H = I omega + A h_w), RK4 with zero-order-hold control,
    environment and disturbance torques from T8 `adcsbud` through its API (field models
    `sim_tilted_dipole`/`igrf14`, `torques.gravity_gradient_vector`, `magnetic_torque_vector`,
    the arms and pressure of `profile.model_preset`, `env.eclipse_cylindrical`); sensors with
    seeded noise; estimator in the loop.
  - Monte Carlo: SeedSequence child seeds from one master seed, recorded per run; dispersions of
    inertia, orbit phase, Earth angle, initial attitude and rate; percentile statistics with the
    sample-size flag; Clopper-Pearson bound for success rates.
  - Verification: replace the "Control error" line of the S4 budget (adcsbud case) by the
    Monte Carlo sigma and mean, evaluate with `c2o_adcsbud.cases.run_pointing`; second route: the
    empirical 99.73rd percentile of the simulated line-of-sight error.
  - Orbit determination: Cowell two-body + J2..J4 (DOP853) with variational STM; batch weighted
    least squares (Gauss-Newton, a priori optional); EKF with state noise compensation; GNSS
    and two-way range from WGS-84 sites rotated by the Earth angle; covariance analysis; RIC.
  - Manoeuvres: mean a by orbit averaging, Delta-a = 2 a Delta-v / v (checked against the
    Hohmann transfer), two-burn split, sigma from the OD covariance; hand-off YAML for T9.
  - Export and SIL: overlay in the simulator's key names, checked against a key list read from
    the simulator's schema (`data/sim_aocs_keys.yaml`) and against the shipped `aocs.yaml`; the
    simulator's `AOCSBasicModel` loads the merged file through its own schema and flies the
    scenario in a separate `python -I -B` process (`c2o_core.external.run_external`).
- **Open tools (researched 2026-12-04) and how they are used.**

  | Tool | Licence | Use in T24 |
  |---|---|---|
  | scipy (DOP853, `solve_discrete_are`, chi-square) | BSD-3 | in process (P1) |
  | sgp4 2.27 | MIT | EOSAT-1 TLE epoch state, via `c2o_core.orbit.propagate_sgp4` (P1) |
  | T8 `c2o_adcsbud` | MIT | field models, disturbance torques, pointing budget (P1) |
  | SpaceCDF `spacecdf_common.physics.aocs` | MIT | Phase A limiting-case test (P1) |
  | EOSAT-1 simulator (`sim/`, `AOCSBasicModel`, `MEKF6`) | GPL-3.0 | external program only: SIL driver in a separate process (P1 detumble; P2 other modes, TC/TM route) |
  | Basilisk `bsk` 2.12.2 (PyPI, 1 Nov 2026) | ISC | optional extra `[basilisk]`: independent closed-loop route (mrpFeedback, mtbMomentumManagement, InertialUKF) (P2). Note: the PyPI name `basilisk` is an unrelated 2015 package |
  | 42 (NASA GSFC, GSC-16720-1, sourceforge/github ericstoneking/42) | NASA open source (licence name to confirm from its License folder) | external program with socket IPC for flight-software-in-the-loop (P3) |
  | hapsira 0.18.0 (MIT fork of poliastro, archived Oct 2023) | MIT | not needed: Lambert and element conversions are not in scope; optional cross-check of two-body propagation (P3) |
  | Orekit via `orekit-jpype` (Apache-2.0, JVM) | Apache-2.0 | verification-grade OD cross-check (batch least squares, Kalman) per R1 (P2) |
  | GMAT R2025a | Apache-2.0 | alternative OD cross-check by script export (P3) |

- **Validation benchmarks.** Published, verified 2026-12-04: Markley and Mortari, *New
  Developments in Quaternion Estimation from Vector Observations*, Battin Symposium 2000, NTRS
  20000034107, Eq. (88) star-tracker covariance diag[1565, 7.2, 7.2] arcsec^2 and Table 1
  (Monte Carlo 38.41, 3.829 arcsec) (V). Markley, *Analytic Steady-State Accuracy of a Spacecraft
  Attitude Estimator*, NTRS 20000086664, numerical example: bias sigma 0.0467-0.0468 urad/s (V).
  NIST StRD nonlinear regression Misra1a: certified parameters, standard deviations and residual
  sum of squares from both starts (V). Consistency with books/S4 (WE7.3, Table 7.1, WE8.1, WE8.2,
  WE8.4, WE5.1, Ch 9, Ch 10, H6) and books/S5 (F1, P8.3, K2). Closed forms and independent routes
  for everything else (VALIDATION.md section 2). Cross-check with the simulator by SIL.
- **EOSAT-1 examples.** Attitude (NST star field, TRIAD, dual tracker); MEKF NOMINAL/FINE steady
  state, coast, NEES; magnetometer bias over one nadir orbit; control design for every mode with
  B-dot and dump; FINE_POINT Monte Carlo with S4 budget verification (APE 108 arcsec against 360);
  GNSS and range OD with a +1 km semi-major-axis plan; export and SIL detumble (simulator 3764 s,
  gnc_lab 3774 s).
- **Scope.**
  - P1 (built): everything above except the items listed under P2/P3; 8 EOSAT-1 examples, 36
    benchmark files, CLI, i18n en/fr, VALIDATION.md.
  - P2: SIL for NOMINAL/FINE/slew/dump and MEKF-to-MEKF6 comparison on a shared measurement file;
    live SIL through the simulator server and MCS (TC/TM); Basilisk route; drag/SRP and drag-scale
    estimation in OD, consider covariance, CCSDS TDM in and OEM out; Orekit cross-check; slew
    planning; coarse sun pointing with rods; wheel friction, motor lag and failure cases in the
    closed loop; star-tracker blinding.
  - P3: 42 FSW-in-the-loop; flexible appendages and jitter transfer; UKF; autocode-style export
    of the estimator and controller for F' (T18 `fsw_kit`).
- **Interfaces.** Reads T8 cases and calls T8's API; writes the T9 hand-off; reads S4 extension
  overlays through `c2o_core`; gives V1/T16 the exported configuration and expected detumble.
  Needs nothing new from `c2o_core`. Would benefit from a `sim/` command-line entry point that
  loads a config directory, runs one AOCS scenario headless and prints JSON, so the SIL route need
  not drive the model's Python interface.
- **Effort / priority.** L / P1 (core built), P2 increments M.
