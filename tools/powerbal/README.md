# c2o_powerbal

Tool T7 of `tools/TOOL_MAP.md`: solar array sizing, energy balance over the year and battery
cycling, owned by volume S3 (*Spacecraft Power Systems*) and used by S2 (dissipation) and D2
(power budget as a technical budget). MIT licence (`tools/LICENSE`).

It answers the design what-ifs that `sim/tools/power_budget.py` does not: other array areas, cell
types, battery packs, attitude laws, BOL against EOL, radiation-degraded cells. The simulator
verifies the flying configuration; this tool is the independent design route, and each checks the
other.

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `sgp4`, `matplotlib` (figures only). Optional extra `pybamm` is reserved for the
electrochemical route (not built yet).

```
pip install -e tools/c2o_core -e tools/powerbal      # add --break-system-packages if needed
pytest tools/powerbal/tests                          # also runs without installing
c2o-powerbal validate --report md                    # validation appendix table
c2o-powerbal run --input tools/powerbal/examples/eosat1/eosat1_balance.yaml
```

Without installing, a volume's `analysis/` script can put `tools/powerbal/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Plane-of-array constant | `array.LossStack` (`k_bol`, `k`, `age_factor`, `temp_factor`) | K = S eta_cell I_d [1 + gamma (T - T_ref)] eta_MPPT eta_harn L_age; ageing linear (`eps_basic`) or compounded (D1) |
| Generation | `array.orbit_average`, `orbit_average_numeric`, `instantaneous`, `profile`, `peak`, `sunlit_average`, `tumbling_average` | six body faces plus two wings on a drive about body Y; nadir attitude (+Z zenith, orbit normal on Y); wings tracking (cos beta), fixed at an angle, or absent; closed-form orbit averages checked by quadrature; Cauchy S/4 for a tumbling body |
| Orbit inputs | `geometry.OrbitCase`, `year_sweep`, `Sweep.case` | beta and eclipse over a year from `c2o_core.orbit`; node rate J2 or the TLE's SGP4 secular rate; cylindrical, conical or penumbra shadow; worst-beta and longest-eclipse sizing cases |
| Array sizing | `sizing.d1_chain`, `array_power_eol`, `array_power_bol`, `array_area`, `wing_area_required`, `max_load_for_area`, `array.wing_area_for` | D1 section 9.2 Steps 2 to 4; tracked-wing area for a load and a margin (S3 WE5.2), with the forward route as a check |
| Battery sizing and life | `sizing.battery_energy`, `cycle_life`, `dod_allowed`, `cycles_per_year` | E = P_e T_e / (DoD eta n); N = A DoD^-k fits of D1 section 9.3.2 to Preger et al. (2020) for NMC, NCA, LFP |
| Battery cycling | `battery.BatterySpec`, `simulate`, `periodic`, `orbit_swing`, `eclipse_dod`, `ocv_after_discharge` | the `eps.yaml` energy-bucket model: linear OCV, series R, coulombic efficiency, CV taper; periodic orbit by repetition; variable step lengths |
| Radiation | `radiation.annual_fluence`, `mission_fluence`, `remaining_factor`, `fluence_for_rf`, `equivalent_thickness_cm` | JPL equivalent 1 MeV fluence (Tada 1982; Anspaugh 1996 tables for GaAs/Ge, 80 and 90 deg, 277-833 km); remaining factors from Anspaugh's fits. A fluence from T10 `radenv` can be given instead of the tables. |
| EOSAT-1 | `eosat1io.loss_stack`, `geometry`, `battery` | reads `eps.yaml` and `orbit.yaml` through `c2o_core.eosat1`, with provenance |
| Cases and CLI | `cases.run_case`, `c2o-powerbal` | YAML in; Markdown, JSON or YAML out; `NUMBERS.md` rows; exit status 1 when a check fails |

Methods without a passing benchmark are labelled **engineering estimate** in every output and
their NUMBERS rows are of kind `estimated` (TOOL_MAP principle 6). Today that is only the
remaining-factor fits (see `VALIDATION.md`). `methods.py` holds the register.

### Conventions

* **Units.** SI floats inside. In case files, dimensioned values are strings with units
  (`"513 km"`, `"65 degC"`, `"22.9 W"`, `"100 Wh"`, `"2554 kg/m3"`) or `{eosat1: <file.yaml:key>}`
  references; a bare number for a dimensioned key is refused. Efficiencies, factors, fractions and
  the temperature coefficient (`temp_coeff_per_k`) are bare numbers.
* **Frames.** Orbit angle phi is measured from orbit noon; the Sun in body axes is
  (cos b sin phi, sin b, cos b cos phi). EOSAT-1 flies negative beta, so its -Y face is lit.
* **Eclipse altitude.** `orbit.altitude: tle` (default for `source: eosat1`) uses a - R_eq from
  the TLE mean motion, 493.8 km, as S3 does; `config` uses the configured 513 km.
* **MPPT efficiency 0.97** is a code constant of the simulator's EPS model, not a config key; the
  loader labels it `[ASSUMPTION]`.
* **The loader and `temp_coeff_per_c`.** `c2o_core.eosat1` reads the trailing `_c` of
  `array_losses.temp_coeff_per_c` as degrees Celsius and returns 273.148 K for -0.002. This tool
  reads that key raw (`eosat1io.py`) until the loader is fixed.

## Command line

```
c2o-powerbal array     --input examples/eosat1/eosat1_array.yaml       [--out DIR] [--plot]
c2o-powerbal balance   --input examples/eosat1/eosat1_balance.yaml
c2o-powerbal sizing    --input examples/eosat1/eosat1_sizing.yaml
c2o-powerbal battery   --input examples/eosat1/eosat1_eclipse_discharge.yaml
c2o-powerbal radiation --input examples/eosat1/eosat1_radiation.yaml
c2o-powerbal run       --input <any case>                 # dispatch on the schema line
c2o-powerbal d1chain   --p-sun "13.5 W" --p-ecl "4.5 W" --t-sun "58.8 min" --t-ecl "35.8 min" --theta "23 deg"
c2o-powerbal battsize  --p-ecl "22.9 W" --t-ecl "34.94 min" --dod 0.35
c2o-powerbal crosscheck [--orbits 12] [--tol-pct 2]       # runs sim/tools/power_budget.py as a separate program
c2o-powerbal validate  [--report md|json|yaml]
c2o-powerbal data                                         # SHA-256 of the shipped tables
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (balance: generation over
the year; battery: SoC trace). Exit status 1 when a check fails: a closure ratio, a GSFC margin, a
DoD, a cycle-life ratio, a minimum SoC or voltage, a configured/required wing ratio, or a number in
an `expect:` block not reproduced. `crosscheck` exits 1 when generation or the closure ratio
differs from the simulator by more than the tolerance.

### Case files

Every case may carry `title`, `note`, `source: eosat1` (fill the loss stack, panels, battery and
orbit from the loader; any key given overrides) and `expect: {<value name>: {value, tol_abs |
tol_pct, source}}` (checks a result against a published number).

| Schema | Keys |
|---|---|
| `c2o.powerbal.array/1` | `loss_stack {cell_efficiency, inherent_degradation, temp_coeff_per_k, temp_ref, array_temp, mppt_efficiency, harness_efficiency, annual_degradation, life, age_law, solar_constant}`, `geometry {faces {px..mz}, wing_py, wing_my, wing_law track/fixed/none, wing_angle}`, `orbit {altitude tle/config, alt, inc, raan0, epoch, node_rate j2/sgp4, eclipse_model, days, step_days, cases [worst_beta, max_eclipse, min_beta], points [{name, beta, f_ecl or auto}]}`, `tumbling` |
| `c2o.powerbal.balance/1` | the array keys, `loads {orbit_average, eclipse, sunlit}`, `battery {capacity, soc_0_v, soc_100_v, internal_r, charge_efficiency, discharge_efficiency, cv_taper_start, max_charge, soc_start}`, `life {chemistry, mission, fade, eclipses_per_orbit}`, `simulate {dt, max_orbits}`, `checks {min_margin_ratio, min_gsfc_margin, max_dod, min_cycle_life_ratio, min_soc, min_voltage}` |
| `c2o.powerbal.sizing/1` | `d1_chain {p_sun, p_ecl, t_sun, t_ecl, eta_sun, eta_ecl, annual_degradation, life, age_law, temp_coeff_per_k, cell_temp, temp_ref, eta_cell, theta, f_pack, f_cover, solar_constant}`; `wing {loads {name: power}, eta_ecl, margin}` with the array keys; `battery_sizing {chemistry, mission, cases [{name, p_ecl, t_ecl or max_eclipse, dod or cycle_life, eta_dis, fade}]}`; `checks {min_configured_ratio}` |
| `c2o.powerbal.battery/1` | `battery {...}`, `profile {dt, segments [{name, duration, power}] or array {case, life, load, eclipse_load}, repeat, periodic}`, `checks {min_soc, min_voltage}` |
| `c2o.powerbal.radiation/1` | `alt`, `inc`, `years` (or `source: eosat1`), `front {thickness, density}`, `rear {...}`, `solar e_max/e_min`, `params [pmax, voc, isc]`, `cells [ASEC, Spectrolab]`, `floor`, `interpolation loglog/linear`, `fluence {pmax, voc, isc}` (from T10), `loss_stack` |

Unknown keys are errors at every level.

## EOSAT-1 examples

`examples/eosat1/` reproduces the S3 volume's EOSAT-1 numbers through the tool's own API. Each
file's `expect:` block names the S3 number it reproduces; `pytest` runs them all.

| File | Reproduces |
|---|---|
| `eosat1_array.yaml` | S3 H1.1, H1.4, H1.6, H2.1-H2.3, H3.1-H3.5, ch. 2 peak and tumbling generation |
| `eosat1_balance.yaml` | S3 H5.1-H5.6, H6.1-H6.3, ch. 6 allowable DoD; checks the power_budget.py CI gate (1.10), the manual's 35 % DoD and the 28.4 V UV flag |
| `eosat1_sizing.yaml` | S3 N5.22-N5.27 (WE5.2) and WE7.1 battery cases A, B, C |
| `eosat1_radiation.yaml` | S3 ch. 4 fluences and remaining factors |
| `eosat1_eclipse_discharge.yaml` | S3 H5.2 and H5.6 by time stepping |
| `../d1_eosat3u_sizing.yaml` | D1 ch. 9 EOSat-3U array chain |

## How S3, S2 and D2 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "powerbal" / "src"))
from c2o_powerbal import eosat1io, array, sizing, battery
from c2o_powerbal.geometry import OrbitCase, year_sweep
from c2o_powerbal.cases import run_case

cfg = eosat1io.load()
ls, _ = eosat1io.loss_stack(cfg); geom = eosat1io.geometry(cfg)
sw = year_sweep(OrbitCase.from_spec(cfg.orbit))
beta, f, day = sw.case("worst_beta")
gen = array.total(array.orbit_average(geom, ls.k(), beta, f))      # 45.67 W, S3 H3.2
res = run_case(".../tools/powerbal/examples/eosat1/eosat1_balance.yaml")
```

* **S3** ch. 2, 4, 5, 6, 7, 12, 13 and Appendix C: the closed forms of `00_baseline_check.py`,
  `ch05_orbit_power.py`, `ch05_inverse_sizing.py`, `ch04_array_fluence.py`, `ch06_cycle_life.py`,
  `ch07_battery_sizing.py` and model S of `ch13_battery_models.py` are the tool's functions; put
  `c2o-powerbal validate --report md` in Appendix C.
* **S2** takes generation by face (`orbit_average` components) for array dissipation.
* **D2** takes the margin checks (`balance` case, GSFC margin, closure ratio).

## Not yet built

* I-V physics: single-diode cell model, strings and bypass diodes, DET against MPPT, partial
  shading (S3 ch. 3, 5, 8, 9; S3 TOOLS.md 2.1 benchmarks 1, 2, 6).
* Equivalent-circuit battery (R0 plus RC pairs, curved OCV, CC-CV charge control), rainflow cycle
  counting, calendar and cycle ageing, cell-failure cases against the bus-protection ladder
  (S3 TOOLS.md 2.2); the PyBaMM extra.
* Mode timelines read from the planner's standard plans; the `balance` case takes orbit-average,
  sunlit and eclipse loads only.
* Radiation: only the GaAs/Ge Anspaugh tables S3 transcribed (80 and 90 deg, four altitudes);
  displacement-damage-dose method; reading T10 `radenv` output files (a fluence can be given by
  hand). No benchmark of the remaining-factor fits.
* Attitude laws other than nadir with a Y-axis drive (Sun pointing, inertial).
* `--help` text and the CLI's own argparse messages are English only; all case output, check
  names, table headers, NUMBERS labels and case-file errors are in both catalogues.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). `crosscheck` runs
`sim/tools/power_budget.py` as a separate process through `c2o_core.external` and reads its JSON.
EOSAT-1 configuration values are read through `c2o_core.eosat1` as data. The tests read the S3
scripts' recorded JSON outputs (read only) and do not execute the book's scripts, which write
into the book's `out/` folder.

## Validation

`VALIDATION.md` lists every benchmark, the method register, the independent-route checks, the
EOSAT-1 numbers reproduced and the disagreements found.
