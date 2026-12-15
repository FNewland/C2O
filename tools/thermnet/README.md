# c2o_thermnet

Tool T6 of `tools/TOOL_MAP.md`: a design-grade lumped-parameter thermal network solver for volume S2
(*Spacecraft Thermal Control*), also meant for V1 (TVAC prediction), S3 (battery temperature) and S6
(OBC hot spot). It reads the same network description as the simulator (the `network:` block of
`sim/configs/eosat1/subsystems/tcs.yaml`) as data, so the book's hot and cold cases and the flying
simulator use one model. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`, `pyyaml`,
`matplotlib` (figures only). Optional extra `[viewfactor]` (`pyviewfactor`, MIT) is declared for the
ray-cast increment and is not used yet.

```
pip install -e tools/c2o_core -e tools/thermnet          # add --break-system-packages if needed
pytest tools/thermnet/tests                              # also runs without installing
c2o-thermnet validate --report md --write tools/thermnet/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/thermnet/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Network | `Network`, `from_eosat1`, `from_spec`, `Network.lump`, `.copy_with`, `.eigen`, `.time_constants` | nodes (C or m c_p), conductors G, internal radiation (eps A)_eff, external surfaces with area-weighted coatings, thermostat heaters; lumping (the single-node body of S2 H4), multipliers on alpha, eps, G, stowed wings; linearised eigenvalues (stiffness, explicit step limit) |
| Orbit heat loads | `Orbit`, `orbit_from_eosat1`, `orbit_loads`, `ArrayModel`, `preset`, `presets` | nadir-pointing body frame, Sun-tracking wings, cylindrical shadow (or a given eclipse fraction), Q_sun = alpha A S cos, Q_alb = alpha A S a F_E max(0, r.s), Q_IR = eps A q_OLR F_E with the flat-plate Earth view factor of `c2o_core.orbit`; orientation averages for a tumbling spacecraft; cell faces give up K (S/1361) A_cell cos as electricity (K from the eps.yaml loss stack, 291.2 W/m2) |
| Solvers | `steady`, `integrate`, `periodic` | Newton-Raphson with the analytic Jacobian (held nodes return the heat they need); backward Euler with Newton per step; the simulator's explicit Euler with its sub-stepping rule (0.4 tau_min, 20 s cap) for like-for-like comparison; BDF and Radau through `scipy.integrate.solve_ivp`; orbit-to-orbit iteration to the periodic state with thermostats, energy closure, per-orbit duty history |
| Heaters | `authority`, `required_power_hand`, `required_power_network`, `installed_power`, `network_rise` | P/G with conduction and linearised internal radiation, tau = C/G; G (T - T_sink) by hand and the network form (node held at the target in the orbit-average steady state); installed power for a duty limit (70 % rule) |
| View factors and insulation | `parallel_rectangles`, `perpendicular_rectangles`, `coaxial_discs`, `plate_to_sphere`, `gebhart`, `radiative_couplings`, `mli_ideal`, `mli_lockheed` | Howell catalogue closed forms C-11, C-14, C-41; plate to sphere; Gebhart factors and (eps A)_ij for `radiative:`; ideal N-shield MLI; NASA-CR-134477 Eq. (4-14) (engineering estimate) |
| Closed forms | `analytic.*` | single-node equilibrium and exact heating/cooling time, two-node exchange, slab series solution and its k-node model |
| Cases and CLI | `cases.run_case`, `c2o-thermnet` | YAML in; Markdown, JSON or YAML out; `NUMBERS.md` rows; ESATAN-style export; exit status 1 when a check fails |

### Validation status of each method

Every result carries the status of the methods it used (`methods.py`). A method is "validated" when
all its benchmark files pass, otherwise its numbers are labelled **engineering estimate** and may not
close a verification item (TOOL_MAP principle 6). The Lockheed MLI correlation is an engineering
estimate: no published heat flux from CR-134477 is reproduced yet. See `VALIDATION.md`.

### Conventions

* **Units.** SI inside (K, W, J/K, W/K, m2). Case files give quantities as strings with units
  (`"513 km"`, `"-30.44 deg"`, `"3 W"`, `"5 degC"`, `"1361 W/m2"`) or `{eosat1: <file.yaml:key>}`
  references; a bare number for a temperature, power, length or angle is refused. A temperature
  difference is written `"10 K"`. Output tables print degC where the book does.
* **Thermostats** switch ON at or below the ON temperature and OFF at or above the OFF temperature,
  checked at the start of each (sub-)step, as in books/S2 and the simulator. In heater case files the
  keys are `on_temp` / `off_temp` (YAML reads a bare `on`/`off` as a boolean).
* **Array extraction** follows the simulator: the full maximum-power point leaves as electricity
  (`array_scale` scales it, for the "physical" convention of S2 Ch. 9).
* **Earth radius**: the EOSAT-1 orbit uses the simulator's 6371 km sphere (`orbit.yaml earth_radius_km`)
  and the period from the TLE mean motion, as books/S2 does.

## Command line

```
c2o-thermnet orbit      --input examples/eosat1/eosat1_we63_nominal.yaml [--out DIR] [--plot]
c2o-thermnet viewfactor --input examples/eosat1/eosat1_viewfactors.yaml
c2o-thermnet run        --input <any case>            # dispatch on the schema line
c2o-thermnet network    [--input net.yaml] [--t-ref "15 degC"]   # summary, time constants, eigenvalues
c2o-thermnet export     [--input net.yaml]           # ESATAN-style node/conductor listing
c2o-thermnet vf perpendicular "1 m" "1 m" "1 m"
c2o-thermnet environments
c2o-thermnet validate [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, appends rows to `DIR/NUMBERS.md`, writes attachments such as
`network_esatan.txt`), `--plot` (node temperatures over the last orbit, series style).
Exit status 1 when a check fails: a margin against limits (with the case's uncertainty), an
installed heater below the need at the duty limit, an `expect` value not reproduced, or no periodic
convergence (unless `require_convergence: false`).

### Case files

| Schema | Keys |
|---|---|
| `c2o.thermnet.network/1` | `network` (tcs.yaml form: `nodes`, `surfaces`, `conductors`, `radiative`, `heater_nodes`, ...), `heaters` (tcs.yaml form), `source` |
| `c2o.thermnet.orbit/1` | `network` (`eosat1` or a network file), `modify {g_mul, rad_mul, alpha_mul, eps_mul, alpha_add, all_g, all_alpha, all_eps, stowed, add_conductors, add_radiative}`, `lump {groups, drop}`, `orbit {from, altitude, earth_radius, period, beta, n_phase, eclipse_fraction}`, `environment` (preset name or `{solar_flux, albedo, olr}`), `attitude nadir/tumble`, `wings`, `array` (`eosat1`, `none` or `{K, cell_areas_m2}`), `array_scale`, `loads {node: power}`, `heaters` (EOSAT-1 names or `{name, node, power, on_temp, off_temp}`), `stuck {heater: true/open}`, `analysis periodic/steady/both`, `solver {method, tol_K, max_orbits, require_convergence, average_orbits}`, `fixed {node: T}`, `limits {node: [lo, hi]}`, `uncertainty`, `heater_sizing [{node, heater, target, duty_limit, T_ref}]`, `sensitivity {delta, params [alpha, eps, G], nodes}`, `report_nodes`, `export esatan`, `expect {key: [value, tol]}` |
| `c2o.thermnet.viewfactor/1` | `items [{name, type, ...}]` with types `parallel_rectangles`, `perpendicular_rectangles`, `coaxial_discs`, `plate_to_sphere`, `parallel_plates`, `mli_ideal`, `mli_lockheed`; `expect` |

`expect` keys name their unit: `<node>.mean_c` / `.min_c` / `.max_c` / `.steady_c` (degC),
`<node>.q_abs_w`, `<heater>.duty` and `.duty_avg` (fractions), `<heater>.authority_k`,
`<node>.p_required_w`, `<node>.tau_s`, `<node>.cold_margin_k`, `q_abs_total_w`, `q_el_total_w`,
`sunlit_fraction`, `orbits`; view-factor items `<name>.F`.

Environment presets (`data/environments.yaml`, each row with its source): `nominal`, `hot`, `cold`
(the simulator's and THERMAL_MODEL.md's sets) and `tm90_hot`, `tm90_cold`, `tm896_hot`, `tm896_cold`
(NASA/TM-2001-211221 Table 4.2.3-3 as transcribed by S2 Ch. 2).

## EOSAT-1 numbers reproduced (books/S2)

The example cases in `examples/eosat1/` carry `expect` blocks with the book's values and are run by
`tests/test_eosat1_book.py`. The tests also read the S2 scripts' JSON outputs and compare node by node.

| S2 number | Book | Tool | Case / test |
|---|---|---|---|
| WE6.3 network, nominal (cooler off) and hot, 16 nodes mean/min/max | `ch06_network.json` | identical to 1e-9 K; orbits 9 / 10; battery duty 9.17 % / 0 | `eosat1_we63_*.yaml` |
| R2, R3, R4, R12 | 2.3e-9 J; 5 Newton iterations; Radau 0.19 K; 272.1 / 50.1 W | same | `test_we63_energy_closure_and_radau` |
| H3 face fluxes, beta -31.2 / -20.8 | 62.65 / 61.94 W | 62.652 / 61.939 W (every face to 1e-9 W) | `eosat1_h3_face_fluxes.yaml` |
| H4 single-node body, hot / nominal / cold | +23.7 / +7.1 / -11.2 C; swings | T_eq to 1e-9 K; transients within 0.01 K | `eosat1_h4_single_node.yaml` |
| H5 heater authority, time constants | battery 26.7 K, 1800 s; OBC 6.1 K (6.7 conduction only), 481 s; catbed 287.8 K, 1199 s | same | `test_heaters.py` |
| WE6.2 stiffness | tau_min 80.9 s (panel_mz), lambda_max 0.01374 /s, slowest 8101 s, ratio 111 | same to 1e-9 | `test_eigen_stiffness_matches_book` |
| Slab benchmark L1, L2, L4 | 0.120, 0.034, 0.0091, 0.0015; order -1.99 | same to 1e-9 | `test_slab_convergence_matches_book` |
| WE7.3 battery blanket (three variants) | duty 53.6 / 68.9 / 52.6 % | same | `test_we73_battery_blanket_variants`, `eosat1_we73_load_shed.yaml` |
| Ch. 4 configuration factors, H2 Earth factors, Problem 4.4 | 0.20004, 0.19982, 0.50899, 0.23285, 0.11643; 0.8565 / 0.6322 / 0.5086 / 0.2647 / 0.3106; B 0.0358 / 0.3220 | same | `eosat1_viewfactors.yaml` |
| H7 / I1 / I2 MLI | 7.25e-4; 7.50e-4; Lockheed 0.230 W/m2, 1.28e-3 | same | `test_mli_ideal_and_lockheed` |
| Engine residuals R6, R7 | e.g. structure +0.75 K nominal | same, against the recorded engine run | `test_against_recorded_engine_run` |

### Findings for the editor (the book is not edited)

1. **WE7.3 duty is one orbit of a run that does not repeat.** In the cold-season load shed the battery
   thermostat settles into a two-orbit cycle, so the state never repeats from one orbit to the next
   within 1e-3 K in 80 orbits and the single-orbit duty alternates between 51.9 % and 53.6 %.
   `ch07_mli.py` reports the 80th orbit
   (configured 53.6 %, with radiation 68.9 %, blanketed 52.6 %). The tool reproduces those values with
   the same stopping rule, and the 20-orbit average of the configured case is 52.8 %
   (`average_orbits` in the solver block). Ch. 9 already averages the last three orbits; Ch. 7 should do
   the same or quote a range. The comparison with the simulator's 49 % is unaffected in substance.
2. No other disagreement: every S2 number checked above is reproduced to round-off by an independent
   implementation (the tool imports no book or simulator code; the tests read the books' JSON).

### The network these cases read

books/S2 was computed with the propulsion nodes of the former monopropellant module. On
2026-12-04 `tcs.yaml` took the iodine thruster (prop node 600 J/K on a 1.0 W/K doubler to the
-X panel, reservoir node 200 J/K on 0.057 W/K, reservoir heater 20 W at 85/95 C;
`docs/compliance/EOSAT1_IODINE_BASELINE.md`). The S2 cases, benchmarks and tests read the frozen
copy `examples/eosat1/networks/s2_tcs_network.yaml` (`network.s2_network()` in code), so the
table above still holds; `network: eosat1` and `c2o-thermnet network` without `--input` read
the live file, where the stiffness ratio is 100 against 111 for the S2 network.

## How S2 (and V1, S3, S6) call it

```python
import sys, math; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "thermnet" / "src"))
from c2o_thermnet import (from_eosat1, orbit_from_eosat1, orbit_loads, preset, ArrayModel, periodic, steady,
                          authority, perpendicular_rectangles)
from c2o_thermnet.cases import run_case

net = from_eosat1()                                         # tcs.yaml network, battery + OBC thermostats
L = orbit_loads(net, orbit_from_eosat1(beta=math.radians(-30.44)), preset("nominal"), array=ArrayModel.from_eosat1())
r = periodic(net, L, net.vector({"obc": 3, "structure": 3, "ttc": 5.75, "aocs": 9, "payload": 2.4}))
r.stats_c()["structure"]                                    # {'mean': 10.69, 'min': 2.99, 'max': 16.76}
authority(net, "battery", 8.0)["authority_K"]               # 26.67
res = run_case(".../tools/thermnet/examples/eosat1/eosat1_we63_nominal.yaml")
```

* **S2** Ch. 2-4, 6, 7, 9, 11-13: `ch06_network.py`, `ch13_netlib.py` and the network parts of the
  Ch. 2-4 scripts can call these functions; `00_baseline_check.py` H2-H5 are reproduced exactly. The
  Ch. 9-12 harness (which loads the simulator's own module) stays in the book as the second route.
* **V1** Ch. 10 (TVAC prediction) can build its chamber network as a `c2o.thermnet.network/1` file and
  use `steady` / `integrate`; T5 `testlevels` keeps the test levels and margins.
* **S3** battery temperature and **S6** OBC hot spot: `lump`, `copy_with`, `heater_sizing`.

## Measured joint conductance (added 15 December 2026)

Published board-to-structure conductances for a PC/104 stack span a factor of about twenty:
0.0125 W/K per spacer path and 0.05 W/K for a whole board path where they were measured or
correlated, against 1.04 W/K from the handbook estimate for four screws. An orbit case can say what
kind of joint a conductor is:

```yaml
joints:
  obc-structure: T0                                   # keep the network value, report if above the range
  radio-structure: {class: T0, conductance: measured}  # solve with the top of the measured range
```

`data/thermal_classes.yaml` holds classes T0 to T4 with the measured range where one is published
and a capacity for each class; every capacity is marked an estimate. When a named joint's
conductance is above its class's measured range the result carries a design-review finding with
the configured value, the range, its source and the conduction-only temperature rise for the
node's own load at the configured value and at both ends of the range. A finding is never a failed
check. `conductance: measured` is the default to use for a new design: the joint is solved at the
top of the measured range and the finding says so.

EOSAT-1 keeps 0.6 W/K for `obc-structure`, as `tcs.yaml` has it. `eosat1_we63_nominal.yaml` names
that joint T0 and records the finding (5.0 K by conduction as configured, 60 K at 0.05 W/K, for the
3 W OBC load); no temperature and no check changes. The class cannot be written on the conductor
in `tcs.yaml`, because the simulator refuses unknown conductor keys.

Node limits may now be given as references to configuration temperatures (`tcs.yaml` keeps them in
degC); the same example reads the OBC and battery warning limits that way.

## Not yet built

* Ray-cast (Monte Carlo) view factors for arbitrary geometry and the optional `pyviewfactor` route;
  wing-body shadowing and exchange (S2 Ch. 4 computes them with its own tracer).
* Correlation module (mean error, sigma, heater-duty error against test data; least-squares parameter
  adjustment), and the synthetic correlation benchmark (S2 Ch. 14).
* Monte Carlo uncertainty runs (S2 Ch. 11); the one-at-a-time sensitivity table is built.
* Solar-zenith-angle albedo correction (TM-2001-211221 section 4.2.1) as an option; attitudes other than
  nadir and tumble (sun-pointing safe mode); time-varying dissipation schedules from the case file
  (the API takes an n_phase x n table, the case file a constant load); thermostat events by root finding
  (the switch is resolved to one step); the FPA cooler model (S2 Ch. 10).
* A published benchmark for the Lockheed MLI correlation (CR-134477 data points) and for an orbiting
  multi-node model with absolute temperatures (SATMO prints only differences; FUNcube-1 not yet read).
* Running the simulator's thermal solver as an external program: the engine run
  (`docs/plan_2026-11/obc_thermal/thermal_network_runs.py`) writes into `docs/`, which this tool may not
  do, so the comparison uses its recorded `network_summary.json`.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values are
read through `c2o_core.eosat1` as YAML data. The tests read books/S2 JSON outputs and the recorded
simulator run read-only; one test imports `spacecdf_common` (MIT) for the Phase A limiting case.

## Validation

`VALIDATION.md` is generated by `c2o-thermnet validate --report md --write VALIDATION.md`: benchmark
files with sources, method status, independent-route checks and the published cases looked at and not
used.
