# c2o_gnc_lab

Tool T24 (spec: `tools/specs/T24_gnc_lab.md`): design and test of the attitude and orbit
determination and control software of a small spacecraft, from the end of the concurrent design
(SpaceCDF) to the hand-over to the operations tools (the EOSAT-1 simulator in `sim/`). Owner
volumes S4 (*Attitude Determination and Control*) and S5 (*Orbit Determination, Control and
Propulsion*); used by V1 (AOCS functional tests). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core`, `c2o-adcsbud` (T8, for the geomagnetic
field, the disturbance torques and the pointing budget), `numpy`, `scipy`, `pyyaml`, `sgp4`,
`matplotlib` (figures only).

```
pip install -e tools/c2o_core -e tools/adcsbud -e tools/gnc_lab   # add --break-system-packages if needed
pytest tools/gnc_lab/tests                                       # also runs without installing
c2o-gnc_lab validate --report md                                 # benchmark table
c2o-gnc_lab validate --write tools/gnc_lab/VALIDATION.md         # the whole validation file
```

Without installing, a volume's `analysis/` script can put `tools/gnc_lab/src` on `sys.path`; the
package then finds `tools/c2o_core/src` and `tools/adcsbud/src` by itself.

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Quaternions | `quat.dcm`, `qmul`, `error`, `propagate`, `nadir_attitude` | scalar last, inertial to body, Shuster product: the simulator's and S4's convention | support |
| Vector observations | `wahba.triad`, `q_method`, `quest`, `svd_method`, `covariance`, `triad_covariance`, `average`, `monte_carlo` | Wahba's problem; Fisher covariance; Shuster-Oh TRIAD covariance; Markley quaternion averaging | covariance benchmarked (Markley and Mortari 2000); solvers engineering estimate |
| Estimator | `mekf.MEKF`, `GyroModel`, `steady_state_axis`, `coast_sigma`, `tracker_covariance`, `fuse_trackers`, `nees_run`, `chi2_band` | 6-state multiplicative EKF (attitude error, gyro bias, Gauss-Markov or random walk), Joseph update, chi-square gate; single-axis discrete Riccati | Riccati benchmarked (Markley 2000); filter Monte Carlo engineering estimate |
| Magnetometer calibration | `magcal.calibrate`, `simulate` | attitude-independent bias (and diagonal scale) by Gauss-Newton on \|B\|^2 residuals | engineering estimate |
| Control laws | `control.pd_gains`, `loop_design`, `bdot_dipole`, `bdot_closed_form`, `desat_dipole`, `desat_planar`, `allocation_matrix` | quaternion PD in the simulator's parameterisation (Kp = 2 I wn^2, Kd = 2 zeta I wn); crossover, phase and delay margins; B-dot; cross-product dump | engineering estimate |
| Closed loop | `dynamics.simulate`, `CircularOrbit`, `Environment`, `Spacecraft`, `Sensors`, `ModeSettings` | rigid body with a wheel pyramid, RK4 with zero-order-hold control; environment from adcsbud (tilted dipole or IGRF-14, gravity gradient, aero, SRP, residual dipole); gyro, star trackers, magnetometer; detumble, point (truth or MEKF), dump | engineering estimate |
| Monte Carlo | `montecarlo.campaign`, `child_seeds`, `summary` | one master seed, SeedSequence child seeds recorded per run; percentiles flagged when the sample is too small | support |
| Verification | `verify.budget_with_mc`, `evaluate`, `empirical_check` | the S4 pointing budget of adcsbud with the Monte Carlo control line; empirical 99.73rd percentile | uses adcsbud (benchmarked summation) |
| Orbit determination | `od.batch`, `ekf`, `covariance_analysis`, `propagate`, `gauss_newton` | two-body + J2..J4, variational STM, batch weighted least squares, EKF with state noise compensation, GNSS and two-way range | batch solver benchmarked (NIST StRD Misra1a); EKF engineering estimate |
| Manoeuvre hand-off | `manoeuvre.plan_sma_correction`, `handoff_document`, `dvbud_case` | mean a by orbit averaging, Delta-a = 2 a Delta-v / v, two-burn split or, with `max_burn`, an even train of equal arcs half an orbit apart, sigma from the OD covariance; the burns also written as a T9 `dvbud` blow-down case (`c2o.dvbud.blowdown/1`) | engineering estimate |
| Simulator export | `export.overlay_from_design`, `check_overlay`, `write` | `aocs.yaml` overlay in the simulator's keys, checked against its schema key list, merged file and config-directory copy | support |
| Software in the loop | `sil.run_simulator_detumble`, `predict_detumble` | the simulator's AOCS model run in a separate process on the exported file; gnc_lab's prediction for the same case | engineering estimate |
| Cases and CLI | `cases.run_case`, `c2o-gnc_lab` | YAML in; Markdown, JSON or YAML out; `NUMBERS.md` rows; exit status 1 when a check fails | |

"Benchmarked" means the method reproduces a published open case listed in `VALIDATION.md`. Every
other method prints "engineering estimate" and writes `NUMBERS.md` rows of kind `estimated`, so
it cannot close a verification item on its own (TOOL_MAP principle 6).

### Conventions

* **Units.** SI inside. Case files give scalars as strings with units (`"513 km"`, `"6 arcsec"`,
  `"0.001 deg/rt(s)"`, `"30 uT"`, `"20 mN m s"`), `{eosat1: <ref>}` references, or bare numbers
  under keys named with the simulator's unit suffix (`arw_dps_rtsec`, `bias_tau_s`,
  `inertia_kgm2`, `bdot_gain_am2_per_tps`, `gain_per_s`). Units `c2o_core.units` lacks are handled
  in `caseio.py`: `deg/h`, `deg/rt(h)`, `deg/rt(s)`, `rad/rt(s)`, `rpm`, `T`/`mT`/`uT`/`nT`.
* **Frames.** Body axes of EOSAT-1 (`aocs.yaml` ruling Q4): -Z nadir (payload boresight), +X near
  the velocity, +Y orbit normal. Attitude errors are body rotation vectors with
  `q_true = dq(dtheta) (x) q_est`. The PD error is the rotation angle (twice the quaternion
  vector part), as in the simulator, so the effective loop is sqrt 2 omega_n, zeta / sqrt 2.
* **Orbit for attitude runs.** Circular Keplerian orbit with a fixed Sun at the beta angle of the
  run and the Earth rotating from a given angle (the geometry of books/S4 `sim_harness.py`).
  Orbit determination uses its own numerical force model (J2..J4) and the EOSAT-1 TLE through
  SGP4 for the epoch state.
* **Determinism.** Every random draw comes from a seed in the case file; Monte Carlo runs record
  the master seed and each child seed.

## Command line

```
c2o-gnc_lab attitude   --input examples/eosat1/eosat1_attitude.yaml
c2o-gnc_lab estimator  --input examples/eosat1/eosat1_estimator.yaml
c2o-gnc_lab magcal     --input examples/eosat1/eosat1_magcal.yaml
c2o-gnc_lab control    --input examples/eosat1/eosat1_control.yaml [--out DIR --plot]
c2o-gnc_lab closedloop --input examples/eosat1/eosat1_fine_point.yaml
c2o-gnc_lab od         --input examples/eosat1/eosat1_od_gnss.yaml --out DIR    # writes manoeuvre_handoff.yaml, dvbud_blowdown.yaml
c2o-gnc_lab export     --input examples/eosat1/eosat1_export.yaml --out DIR     # overlay, merged aocs.yaml, config/
c2o-gnc_lab run        --input <any case>                                       # dispatch on the schema line
c2o-gnc_lab gains      --inertia 0.180,0.150,0.060 --wn 0.04 --zeta 0.7 --delay "0.75 s"
c2o-gnc_lab riccati    --arw "0.001 deg/rt(s)" --meas "16.43 arcsec" --bias "2.8e-5 deg/s" --tau "1800 s"
c2o-gnc_lab validate   [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, appends rows to `DIR/NUMBERS.md` and writes the files a case produces),
`--plot` (detumble rate history). Exit status 1 when a check fails.

### Case files

| Schema | Keys |
|---|---|
| `c2o.gnc_lab.attitude/1` | `observations {name, body, sigma}`, `monte_carlo {runs, seed, solvers, noise_on}`, `triad [{name, separation, sigma1, sigma2, mc_runs, seed}]`, `trackers {boresights, nea_cross, nea_roll}`, `checks {predicted_sigma_arcsec, predicted_tol_pct, mc_tol_pct}` |
| `c2o.gnc_lab.estimator/1` | `gyro {arw_dps_rtsec, bias_ss_dps, bias_tau_s, rrw}`, `star_tracker {nea_cross_arcsec, nea_roll_arcsec, lf_bias_arcsec, misalign_arcsec, floor}`, `dt`, `cases [{name, n_average}]`, `coast {from_case, durations}`, `nees {runs, seed, duration, rate, from_case, truth_arw_scale}`, `benchmark_rw {sigma_v, sigma_u, sigma_meas, dts}`, `checks {max_knowledge_3sigma, expected_prior_cross_arcsec, expected_tol_pct, nees_confidence}` |
| `c2o.gnc_lab.magcal/1` | `orbit {altitude, inclination, raan, u0, gmst0}`, `field_model`, `attitude {kind nadir/tumble, rate, axis}`, `duration`, `step`, `bias`, `scale`, `sigma`, `seed`, `estimate_scale`, `monte_carlo {runs, seed}`, `checks {max_z, mc_sigma_tol_pct}` |
| `c2o.gnc_lab.control/1` | `inertia_kgm2`, `modes {NAME: {omega_n_rad_s, zeta}}`, `modes_from_eosat1`, `delay`, `disturbance`, `orbit_rate` or `altitude`, `rate_cap`, `bdot {gain_am2_per_tps, max_dipole_am2, field, omega0, omega_exit, eta, b_rms, field_rate, simulate {orbit, h, duration, exit_hold, field_model, sensor_pipeline, mag_sigma, seed, omega0_axes}}`, `desat {gain_per_s, h0, h1, field_rate, simulate}`, `checks {min_phase_margin_deg, min_delay_margin, max_detumble_time, max_dump_time}` |
| `c2o.gnc_lab.closed_loop/1` | `spacecraft {inertia_kgm2, max_dipole_am2, wheels {elevation, rotor_inertia_kgm2, bias_rpm, bias_signs, max_torque_nm, capacity_nms}}`, `orbit`, `environment {disturbances none/sim/worst, field_model, rho_kgm3, cd, drag_area_m2, cp_cg_offset_m, srp_area_m2, cr, srp_offset_m, residual_dipole_am2}`, `sensors {...}`, `mode {name, omega_n_rad_s, zeta, estimator truth/mekf, integral, reference, rate_cap}`, `run {duration, h, ctrl_dt, settle}`, `monte_carlo {runs, seed, inertia_pct, phase, attitude_error, rate_error}`, `verification {pointing_case, budget, replace, requirement_ape, percentile}`, `checks {max_control_sigma, max_knowledge_sigma}` |
| `c2o.gnc_lab.orbit_determination/1` | `orbit {tle: eosat1 or circular {...}, gmst0}`, `truth {zonals}`, `measurements {kind gnss_pos/gnss_pv/range, sigma, step, duration, stations: eosat1 or list}`, `seed`, `initial_error`, `batch {zonals}`, `ekf {sigma_a, zonals, p0_position, p0_velocity}`, `monte_carlo {runs, seed}`, `manoeuvre {target_mean_a or target_altitude, first_burn, name}`, `checks {max_position_error, max_nrms, nees_confidence}` |
| `c2o.gnc_lab.export/1` | `modes`, `transitions`, `bdot_gain_am2_per_tps`, `desaturation {gain_per_s, deadband_nms}`, `coarse_sun_mag`, `sensors {gyro, star_tracker}`, `deadband_deg`, `base`, `sil {detumble {omega0_dps, phase0_deg, gmst0_deg, seed, tolerance_pct, duration_s}}` |
| `c2o.gnc_lab.manoeuvre_handoff/1` (output) | `spacecraft`, `epoch`, `producer`, `consumer`, `orbit_estimate {mean_a_m, sigma_a_m, source}`, `target {mean_a_m}`, `manoeuvres [{name, type, epoch_offset_s, delta_v_m_s, direction_ric, sigma_delta_v_m_s, basis}]`, `delta_v_total_m_s`, `note` |

## EOSAT-1 examples (`examples/eosat1/`)

| File | Reproduces |
|---|---|
| `eosat1_attitude.yaml` | Markley and Mortari (2000) star-tracker covariance at the EOSAT-1 NEA; S4 Table 7.1 (TRIAD), WE7.3 (dual tracker 4.24 / 5.82 / 9.79 arcsec) |
| `eosat1_estimator.yaml` | S4 WE8.1 (8.13 / 7.29 arcsec, 7.95 arcsec, 0.0143 deg), WE8.2 (NEES 2.94 in 2.36-3.72), WE8.4 (0.085 deg, 0.442 deg after 35.2 min) |
| `eosat1_magcal.yaml` | S4 WE5.1 one nadir orbit (Y 1 sigma 68 nT against 65 nT; body Y field RMS 1103 nT) |
| `eosat1_control.yaml` | S4 Ch 10 gains and margins for every mode; H6 B-dot 2279 s (closed form) and 4086 s (rigid body); Ch 9 dump 1386 s |
| `eosat1_fine_point.yaml` | FINE_POINT Monte Carlo (8 runs): control 10.5 arcsec, knowledge 4.2 arcsec per cross axis; S4 budget with this line: APE 108 arcsec against 360 arcsec (E2); empirical P99.73 0.010 deg |
| `eosat1_od_gnss.yaml` | 6 h GNSS batch (formal 0.15 / 0.52 / 0.32 m RIC), EKF, NEES over 20 runs, mean a 6868.91 km (S5 P8.3: 6868.9 km), +1 km plan 0.603 m/s in 8 arcs of 0.075 m/s (`max_burn: 0.078 m/s`, the 20 min iodine arc); writes `manoeuvre_handoff.yaml` and `dvbud_blowdown.yaml` (T9 `c2o-dvbud run` runs it on the iodine system of prop.yaml: about 19.5 min of firing and 0.08 g of iodine per arc) |
| `eosat1_od_range.yaml` | two-way range from the five `orbit.yaml` stations over 12 h |
| `eosat1_export.yaml` | overlay for the simulator; SIL detumble: simulator 3764 s, gnc_lab 3774 s |

## How S4, S5 and V1 chapters call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "gnc_lab" / "src"))
from c2o_gnc_lab import steady_state_axis, loop_design, bdot_closed_form, q_method, batch
from c2o_gnc_lab.cases import run_case

res = run_case(".../tools/gnc_lab/examples/eosat1/eosat1_control.yaml")
print(res.data["bdot"]["simulated_exit_s"])          # 4086.0 s
```

* **S4** Ch 7: `wahba.*` replaces the solvers of `ch07_vector_methods.py`; Ch 8: `mekf.steady_state_axis`,
  `coast_sigma` and `nees_run` replace the Riccati and coast parts of `ch08_mekf.py` (the runs of the
  simulator's own `MEKF6` stay in the volume); Ch 9-10: `control.*` and `dynamics.simulate` replace
  `ch09_bdot.py`, `ch09_desat_gain.py` and `ch10_loop_design.py`; Ch 11: `closedloop` + `verify`
  feed the budget of `adcsbud`; Ch 13: `montecarlo` gives the seeded campaign pattern.
* **S5** Ch 7: `od.batch`, `od.ekf`, `covariance_analysis` replace `ch07_odlib.py` (drag estimation is
  not built yet, see below); Ch 9: `manoeuvre` writes the hand-off to T9 (`dvbud_blowdown.yaml` runs
  in `c2o-dvbud` as it is).
* **V1** AOCS tests: `export` + `sil` give the configuration under test and the expected detumble.

## Not yet built

* **Live SIL over the simulator's TC/TM interface.** P1 runs the simulator's AOCS model as a
  separate program through its Python interface (configure, set_mode, tick). Running the server
  (`smo-simulator --config DIR`) with the exported config directory and commanding modes through
  the MCS, with telemetry compared against gnc_lab, is P2.
* **SIL scenarios other than detumble** (NOMINAL/FINE pointing, slews, dumps), and comparison of
  the simulator's `MEKF6` with `mekf.MEKF` on the same measurement file.
* **Basilisk cross-route** (`bsk` 2.12.2, ISC): installation was not permitted in this environment;
  no scenario generator was written. 42 (NASA open source) over its socket interface is P3.
* **Drag and SRP in orbit determination**, drag-scale estimation, consider covariance, CCSDS TDM
  input and OEM output (books/S5 Ch 7-8). The OD force model is two-body + J2..J4.
* **Slew planning and the coarse sun-pointing law** (`coarse_sun_mag`), wheel friction and motor
  lag, rod failure cases in the closed loop, star-tracker blinding, flexible modes.
* **Desaturation in the 3-D closed loop** is implemented (`mode: desat`) but has no example or test.
* **Published benchmarks** for the MEKF filter itself, B-dot, the loop numbers, the closed loop and
  the EKF. These carry closed-form, consistency and model-to-model checks only and stay
  "engineering estimate".
* **French exception messages.** Tables, check names, NUMBERS labels and figure labels are in
  `i18n/fr.yaml`; error messages raised for bad case files are English.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values are
read through `c2o_core.eosat1` as data; the simulator schema's key names are copied as data into
`data/sim_aocs_keys.yaml`. The SIL driver is the simulator's own headless runner,
`sim/tools/aocs_headless.py` (GPL-3.0, part of `sim/`); gnc_lab copies it into a temporary
directory and runs it with a separate `python -I -B` through `c2o_core.external.run_external`, so
the GPL simulator is loaded only by that separate program (TOOL_MAP principle 8, the pattern of
`ait_kit`'s tests). gnc_lab ships no simulator code. `c2o_adcsbud` (MIT) and SpaceCDF's
`spacecdf_common` (MIT, one test) are imported.

## Data

`src/c2o_gnc_lab/data/MANIFEST.yaml` lists the shipped files with source, licence and SHA-256:
`nist_misra1a.dat` (NIST StRD, public domain), `sim_aocs_keys.yaml`.
A test checks the hashes. Nothing is downloaded at run time.
