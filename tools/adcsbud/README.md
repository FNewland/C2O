# c2o_adcsbud

Tool T8 of `tools/TOOL_MAP.md`: attitude determination and control budgets for volume S4
(*Attitude Determination and Control*), also used by S5 (thruster offsets) and P1 (pointing
needed by the imager). It gives disturbance torques, momentum build-up, wheel and magnetorquer
sizing, slew times and pointing error budgets in the indices of ECSS-E-ST-60-10C, for EOSAT-1
or any small spacecraft. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `sgp4`, `matplotlib` (figures only).

```
pip install -e tools/c2o_core -e tools/adcsbud     # add --break-system-packages if needed
pytest tools/adcsbud/tests                         # also runs without installing
c2o-adcsbud validate --report md                   # benchmark table
c2o-adcsbud validate --report md --write tools/adcsbud/VALIDATION.md   # the whole validation file
```

Without installing, a volume's `analysis/` script can put `tools/adcsbud/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Environment | `env.orbit_rate`, `orbital_speed`, `dipole_field`, `dipole_field_range`, `field_model`, `igrf_ecef`, `gmst`, `solar_pressure` | circular orbit; centred dipole B0 (R/r)^3 sqrt(1 + 3 sin^2 lambda); IGRF-14 to degree 13 from the shipped NOAA coefficients; the EOSAT-1 simulator's tilted dipole as coded | support |
| Worst-case torques | `torques.gravity_gradient`, `gravity_gradient_max`, `gravity_gradient_vector`, `aero_torque`, `srp_torque`, `magnetic_torque`, `worst_case` | (3 mu/2r^3) dI sin 2theta; 1/2 rho v^2 Cd A d; (S/c) A (1+q) d cos i; D B | aero, SRP, magnetic: benchmarked. Gravity gradient: engineering estimate |
| Along-orbit torques and momentum | `profile.track_tle`, `track_circular`, `model_preset("sim"/"worst")`, `torques_along`, `wheel_momentum`, `momentum_summary` | perfect nominal attitude, SGP4 or circular orbit, vector torques per source, dh/dt = -tau - omega x h | engineering estimate |
| Wheels | `wheels.pyramid`, `envelope` (LP), `envelope_exact` (facets), `inscribed`, `trigger_momentum(_exact)`, `worst_trigger`, `subsets`, `orbits_to_threshold` | zonotope envelope of the array; the simulator's trigger rule (most-loaded wheel, pseudo-inverse plus null-space bias) | engineering estimate |
| Magnetorquers | `mtq.torque_range`, `dipole_needed`, `dipole_for_momentum`, `dump_time_lower_bound`, `desat_gain_ratio` | m B, T/B, H/(P B eta), H/(m B), k/2n | benchmarked (D = T/B) |
| Slews | `slew.slew`, `bang_bang_time`, `bang_bang_torque`, `slew_table`, `simulate` | bang-bang and rate-limited rest-to-rest; ODE route with event detection | engineering estimate |
| Thrust misalignment | `torques.thrust_misalignment`, `thrust_angular_impulse`, `max_offset_for_momentum` | F d; d m dv | closed form |
| Pointing budget | `pointing.Contributor`, `Budget`, `combine`, `n_sigma`, `periodic_window_change`, `radial_value`, `position_to_angle`, `timing_to_angle` | ECSS-E-HB-60-10A 5.5.4: classes (bias, random, periodic, drift), sum of means plus n_P x RSS, linear sum inside a correlation group, windowed indices | benchmarked (windowed periodic terms) |
| Stability helpers | `pointing.deadband_drift`, `imbalance_allocation` | free drift under a torque in a deadband; U_d = theta I, U_s = theta I / r | engineering estimate |
| Cases and CLI | `cases.run_case`, `c2o-adcsbud` | YAML in; Markdown, JSON or YAML out; `NUMBERS.md` rows; exit status 1 when a check fails | |

"Benchmarked" means the method reproduces a published open case listed in `VALIDATION.md`.
Every other method prints "engineering estimate" in its output and writes its `NUMBERS.md`
rows with kind `estimated`, so it cannot close a verification item (TOOL_MAP principle 6).

### Conventions

* **Units.** SI floats inside. Case files give scalars as strings with units (`"513 km"`,
  `"2 mN m"`, `"0.5 deg/s"`), or `{eosat1: <ref>}`. Bare numbers are refused except for
  dimensionless keys (`cd`, `cr`, fractions, confidence). Matrices and vectors are bare
  numbers under keys that name the unit (`inertia_kgm2`, `residual_dipole_am2`, `aero_arm_m`).
  Two units `c2o_core.units` does not have are handled here: `rpm` for wheel speeds and
  `T`, `mT`, `uT`, `nT` for magnetic fields (keys `b0`, `b_min`, `dump_field`, ...).
* **EOSAT-1 references.** `c2o_core.eosat1` converts by key suffix; it leaves `_rpm`, `_arcsec`,
  `_dps`, `_nm` unconverted and reads `_per_s` as seconds. `cases._Resolver` converts those
  suffixes itself (rpm to rad/s, arcsec and deg/s to rad and rad/s). No value is changed in
  the configuration.
* **Gravity gradient.** The tool uses (3 mu/2r^3) dI sin 2theta. TOOL_MAP T8 and the
  `aocs.yaml` comment write 3 mu/r^3, which is twice the torque (see VALIDATION.md section 4).
* **Torque models along the orbit.** Preset `sim` is the simulator's `_disturbance_torques` as
  coded (aero arm +X along the flow, SRP arm +Y 0.05 m, P = 4.5e-6 N/m^2, simulator dipole).
  Preset `worst` is the physical worst case of S4 (both arms along +Z, P = S/c, IGRF-14).
  Every arm, pressure and field can be overridden in the case file.
* **Confidence.** 68.27, 95.45 and 99.73 % give n_P = 1, 2, 3 exactly; other levels use the
  normal quantile. The line-of-sight value of two equal cross-boresight axes is `sqrt2`
  (sqrt 2 times the axis value, as S4 Chapter 11) or `rayleigh`.
* **Determinism.** No random numbers in the package. Worst directions use a Fibonacci sphere
  and exact facet minima; the Monte Carlo checks in the tests use fixed seeds.

## Command line

```
c2o-adcsbud disturbances --input examples/eosat1/eosat1_disturbances.yaml [--out DIR] [--plot]
c2o-adcsbud momentum     --input examples/eosat1/eosat1_momentum_sim.yaml
c2o-adcsbud actuators    --input examples/eosat1/eosat1_actuators.yaml
c2o-adcsbud pointing     --input examples/eosat1/eosat1_pointing.yaml
c2o-adcsbud run          --input <any case>                    # dispatch on the schema line
c2o-adcsbud field     --alt "513 km" [--b0 "31.2 uT"]
c2o-adcsbud envelope  --elevation "30 deg" --capacity "29.95 mNms" [--bias "6.53 mNms"]
c2o-adcsbud slew      --angle "30 deg" --inertia "0.15 kg m2" --torque "4.9 mN m" [--rate-max "0.5 deg/s"]
c2o-adcsbud data                                               # check the SHA-256 of the shipped tables
c2o-adcsbud validate [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`
(writes `<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (momentum
history or torque bars, series style from `c2o_core.plotting`). Exit status 1 when a check
fails. The EOSAT-1 actuators example exits 1 on purpose: one 5.72 m/s disposal burn at the
configured 5 mm thrust offset stores 350 mN m s, 4.78 times the Y envelope (S4-DR-05).

### Case files

| Schema | Keys |
|---|---|
| `c2o.adcsbud.disturbances/1` | `orbit {altitude, r_earth, period, mean_motion_rev_day, tle: eosat1}`, `inertia_kgm2`, `aero {rho, cd, area, cp_offset, density_cases [{name, rho}]}`, `srp {area, cr or q, cp_offset, flux, incidence}`, `magnetic {residual_dipole_am2, b0, r_ref or field_model, latitude: pole/equator}`, `checks {max_rss, gg_search_rel_tol}` |
| `c2o.adcsbud.momentum/1` | `orbit {tle: eosat1 or line1/line2, start, circular {altitude, inclination, raan, start}}`, `duration_orbits`, `step`, `model sim/worst`, `field_year`, `orbit_rate_altitude`, `spacecraft {inertia_kgm2, residual_dipole_am2, rho, cd, drag_area, cp_offset, srp_area, cr, srp_offset, aero_arm_m, srp_arm_m, srp_pressure, field_model, include_gyro}`, `threshold`, `checks {min_orbits_to_threshold}` |
| `c2o.adcsbud.actuators/1` | `period`, `orbit_altitude`, `wheels {geometry pyramid/axes, elevation, azimuths, axes, rotor_inertia, max_speed or capacity, max_torque, bias_speed, bias_signs, trigger_fraction}`, `accumulation [{name, per_orbit, direction worst/X/Y/Z}]`, `magnetorquers {max_dipole, b_min/b_max or b0, desat_gain_per_s, dump_momentum, dump_field, disturbance_torque, sizing_field, margin, momentum_per_orbit, efficiency}`, `slews [{name, angle, inertia, torque or axis, rate_max}]`, `thrust {thrust, offset, mass, delta_v, axis, fraction}`, `checks {min_orbits_to_trigger}` |
| `c2o.adcsbud.pointing/1` | `confidence`, `radial`, `output_unit arcsec/deg/urad`, `budgets [{name, windows {RPE: "8.4 s"}, requirements {APE: "0.1 deg"}, contributors [{name, kind, value, value_type sigma/mean/bound/amplitude/rate, scale, indices, knowledge, frequency, group, basis}]}]`, `stability {deadband [...], imbalance [...], rate_gate}` |

A contributor value is an angle string, an EOSAT-1 reference, `{position, range}` (orbit
knowledge as an angle) or `{time, rate}` (time-tag error as an angle).

## EOSAT-1 examples (`examples/eosat1/`)

| File | Reproduces in books/S4 |
|---|---|
| `eosat1_disturbances.yaml` | NUMBERS H3 and H4 (worst-case torques, sum, RSS, momentum bounds), WE4.1, WE4.4 aero torque for the NRLMSIS 2.0 density cases (E3) |
| `eosat1_momentum_sim.yaml` | WE4.3 model S (simulator torques as coded), per source, 1 and 3 orbits; 72 orbits to 70 % of Z |
| `eosat1_momentum_worst.yaml` | WE4.3 model W (worst-case physical model with IGRF-14) |
| `eosat1_actuators.yaml` | H4, H5, WE6.1 envelopes and triggers, Table 6.2, WE6.3 slew, Chapter 4 thrust misalignment |
| `eosat1_pointing.yaml` | Chapter 11 AKE and APE (per axis and line of sight), deadband drift, imbalance allocation, rate-gate motion |

`VALIDATION.md` section 3 lists 55 S4 numbers and the tool's value for each; all agree within
the stated tolerance, and `tests/test_adcsbud_cases_cli.py` asserts them.

## How S4 chapters call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "adcsbud" / "src"))
from c2o_adcsbud import worst_case, dipole_field_range, pyramid, envelope_exact, inscribed
from c2o_adcsbud.pointing import Contributor, Budget, ARCSEC
from c2o_adcsbud.cases import run_case

res = run_case(".../tools/adcsbud/examples/eosat1/eosat1_disturbances.yaml")
print(res.data["rss"])            # 6.482e-7 N m
```

* Chapter 4: `worst_case`, `profile.torques_along` + `momentum_summary` replace the torque and
  momentum parts of `ch04_disturbances.py`; NRLMSIS density stays in the volume until T11
  `orbenv` exists (density enters as `density_cases`).
* Chapter 6: `wheels.*` and `mtq.*` replace the envelope, trigger and authority parts of
  `ch06_actuators.py`; simulator runs stay in the volume.
* Chapter 11: `pointing.Budget` replaces the summation in `ch11_budget_eosat1.py`; the MEKF
  Riccati model that gives the estimator line stays in the volume (it is estimation, not budget).

## Not yet built

* **Basilisk cross-run** (TOOL_MAP: `bsk` as the independent numerical route). Basilisk is not
  installed here; no scenario generator was written.
* **Cross-check against the simulator as an external program** (Principle 7). The along-orbit
  momentum is checked against books/S4 WE4.3, whose model S copies the simulator torque law;
  no `sim/` program was run.
* **Published benchmarks for gravity gradient, momentum build-up, wheel envelopes, slews and the
  stability helpers.** These carry closed-form and S4-consistency checks only and stay
  "engineering estimate" (VALIDATION.md section 5 says what was tried).
* **Density from T11 `orbenv`.** Density is user input (`rho`, `density_cases`).
* **B-dot detumble time** (S4 H6) and **magnetic desaturation simulation** (dump time with the
  cross-product law). Only the dump-time lower bound and the k/2n ratio are built.
* **Attitude-dependent plate models** (per-plate aero and SRP, shadowing). Torques use one
  area and one arm per source.
* **Jitter transfer functions** beyond the rigid-body imbalance allocation, and PSD-based
  windowed variances for random terms (random terms are carried unchanged into RPE).
* **French exception messages.** All tables, check names, method labels, NUMBERS labels and
  figure labels are in `i18n/fr.yaml`; error messages raised for bad case files are English.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values
are read through `c2o_core.eosat1` as data. The simulator's field constants (B0, pole position)
are copied as data into `data/field_models.yaml` with their source. The tests import one book
analysis script (`ch04_disturbances.py`, read-only, bytecode writing off) to show that the field
models agree, and SpaceCDF's MIT `spacecdf_common.physics.aocs` for the Phase A limiting case.

## Data

`src/c2o_adcsbud/data/MANIFEST.yaml` lists the shipped tables with source, licence and SHA-256:
`igrf14.yaml` (IGRF-14 coefficients, NOAA) and `field_models.yaml`. `c2o-adcsbud data` and a
test check the hashes. Nothing is downloaded at run time.
