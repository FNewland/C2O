# c2o_dvbud

Tool T9 of `tools/TOOL_MAP.md`: delta-v and propellant budgets, blow-down propulsion, finite-burn
losses, and disposal options (natural decay, propulsive, drag sail) for volume S5 (*Orbit
Determination, Control and Propulsion*), also used by L2 (disposal) and V2 (injection
correction). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). Optional: `spacecdf-common`
(`design/packages/spacecdf-common`, MIT) for the NRLMSIS 2.1 global-mean density and the
solar-cycle scenarios. In a C2O checkout it is found without installing.

```
pip install -e tools/c2o_core -e tools/dvbud           # add --break-system-packages if needed
pytest tools/dvbud/tests                               # also runs without installing
c2o-dvbud validate --report md --write tools/dvbud/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/dvbud/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Rocket equation | `rocket.dv_from_masses`, `capability`, `propellant_for_dv`, `burn_time`, `total_impulse` | Tsiolkovsky; constant-thrust burn time t = m_p/mdot | benchmarked |
| Manoeuvres | `manoeuvres.hohmann`, `perigee_lowering`, `perigee_after`, `sma_change_linear`, `single_tangential`, `plane_change`, `combined_plane_change`, `edelbaum` | vis-viva and Gauss forms | benchmarked |
| Drag make-up | `drag_acceleration`, `drag_makeup_per_year`, `decay_rate` | rho v^2/(2B) x time (equal to the TOOL_MAP form pi (C_D A/m) rho a v N_rev) | benchmarked |
| Collision avoidance | `cam_alongtrack_dv`, `cw_tangential`, `cw_radial`, `cam_radial_halforbit_dv` | Clohessy-Wiltshire | engineering estimate |
| Blow-down | `BlowdownSystem` (`state`, `burn`, `sequence`, `capability`, `total_impulse`, `firing_time`, `summary`) | P V_u^n = const; F proportional to P; Isp linear in P; burns by quadrature in propellant mass, no time step | engineering estimate |
| Finite-burn loss | `finite_burn.sma_loss_fraction`, `perigee_lowering_loss_fraction`, `loss` | 1 - sinc(n t/2) for inertial burns in a; (1 - sinc)/2 for perigee lowering | benchmarked (closed form, Cowell check) |
| Budget | `budget.Budget`, `Line`, `MarginStep` | lines, margin roll-up (on the subtotal or the running sum), capability by three routes, propellant burn by burn in mission order with finite-burn losses | uses the above |
| Lifetime | `lifetime.lifetime_circular`, `lifetime_eccentric`, `lifetime_spacecdf`, `perigee_for_lifetime`, `sail_area_for_lifetime` | circular da/dt = -rho sqrt(mu a)/B; orbit-averaged Gauss equations for a, e; adaptive `solve_ivp` with a stop event; Brent inversions | benchmarked |
| Density | `Exponential` (CIRA-72 table with the configuration's scales), `SpaceCDFMsis`, `IpsKennewell`, `Constant` | shipped table / SpaceCDF import | see VALIDATION §5 |
| Cases and CLI | `cases.run_case`, `c2o-dvbud` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails | |

"Engineering estimate" is printed next to every output of a method that has no passing published
open benchmark (TOOL_MAP principle 6). The blow-down model reproduces the EOSAT-1
configuration's own numbers (prop.yaml) but no published case; do not close a verification item
on it alone.

### SpaceCDF

The spec asks the tool to import SpaceCDF's disposal model rather than re-implement it.
`spacecdf.py` imports `spacecdf_common.physics.disposal` (MIT, in-process is allowed by the
licence boundary) and vectorises its NRLMSIS 2.1 global-mean table (a test asserts it reproduces
`density_kg_m3` to 1e-12). `lifetime_spacecdf` calls SpaceCDF's own `decay_lifetime_years`, so a
Phase A and a Phase B number can be the same number. The tool adds eccentric orbits, the
configuration's exponential method, perigee and sail sizing. One test runs the tool at SpaceCDF's
Phase A inputs (Hohmann, deorbit, plane change, Tsiolkovsky, station keeping, decay lifetime).

### Conventions

* **Units.** SI inside. Case files take strings with units (`"513 km"`, `"3.0 m/s"`, `"2 yr"`,
  `"0.05 deg"`, `"6.45e-13 kg/m3"`) or `{eosat1: file.yaml:key}` references. Keys with a unit
  suffix take bare numbers: `ballistic_coefficient_kg_m2`, `isp_s`, `propellant_floor_g` (grams,
  as prop.yaml's `interlocks.prop_min_g`). A bare number elsewhere is refused.
* **Radius.** r = R_E + h with the WGS-84 equatorial radius, the convention of prop.yaml and S5.
* **Years.** Julian (365.25 d). `start_year` is a decimal calendar year (a label for the
  solar-cycle model, not a quantity).
* **Margins.** `margins: [{name, pct, base: subtotal|running}]`. EOSAT-1 uses 5 % on the
  subtotal, then 10 % on the running sum. (The key is `base`, not `on`, because YAML reads `on`
  as true.)
* **NUMBERS rows** keep English labels (like identifiers); the Markdown report, notes, checks
  and table headings follow `--lang`.

### EOSAT-1 propulsion (2026-12)

EOSAT-1 flies an iodine gridded-ion thruster (`sim/configs/eosat1/subsystems/prop.yaml`,
`docs/compliance/EOSAT1_IODINE_BASELINE.md`). `propulsion: eosat1` now builds an
`electric.ElectricSystem` (constant thrust and Isp; the blow-down API with P = 0), and the
finite-burn loss of each 20-min arc comes from `finite_burn` as for any burn. The S5 numbers for
the former LMP-103S blow-down module are reproduced by the `s5_former_monoprop_*.yaml` cases,
which carry the former values inline and read nothing removed from `prop.yaml`.

## Command line

```
c2o-dvbud budget   --input examples/eosat1/eosat1_budget.yaml [--out DIR] [--plot]
c2o-dvbud blowdown --input examples/eosat1/s5_former_monoprop_blowdown.yaml   # former LMP-103S module (S5 teaching case)
c2o-dvbud disposal --input examples/eosat1/eosat1_disposal.yaml
c2o-dvbud run      --input <any case>                      # dispatch on the schema line
c2o-dvbud rocket   --m0 "12.4 kg" --isp 208 --dv "34.32 m/s" --thrust "0.33 N"
c2o-dvbud hohmann  --from "513 km" --to "390 km"
c2o-dvbud perigee  --alt "513 km" --perigee "390 km"
c2o-dvbud lifetime --alt "513 km" [--perigee "390 km"] --B 77.9 [--scale solar_minimum | --f107 70 | --scenario weak --start-year 2028.63]
c2o-dvbud validate [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, appends rows to `DIR/NUMBERS.md`, and with `--plot` a figure), `--plot`.
Exit status 1 when a check fails: a dv margin below the stated minimum, propellant that runs out,
a burn sequence that does not fit, a disposal option that misses the lifetime rule.

### Case files

| Schema | Keys |
|---|---|
| `c2o.dvbud.budget/1` | `propulsion` (`eosat1` or a prop.yaml-style mapping), `orbit {altitude, period}` (`period: eosat1_tle` uses the TLE), `drag {rho, ballistic_coefficient_kg_m2 or mass/cd/area}`, `lines [{name, kind, ..., burns, margin_inline}]`, `margins`, `propellant_floor_g`, `thrust_law`, `checks {basis, min_margin_m_s}` |
| line kinds | `given {dv, events}`, `drag_makeup {years}`, `perigee_lowering {perigee}`, `hohmann {target_altitude}`, `sma_change {da}`, `plane_change {di}`, `cam {separation, after, events}` |
| `c2o.dvbud.blowdown/1` | `propulsion`, `polytropic_n`, `propellant_floor_g`, `sequence {start_propellant, burns [{dv, repeat}]}`, `burn_times [{name, dv, start_propellant}]`, `gas {gamma, load_temperature, molar_mass_kg_mol}` |
| `c2o.dvbud.disposal/1` | `orbit`, `spacecraft {mass, ballistic_coefficient_kg_m2 or cd/area}`, `start_year`, `stop_altitude`, `target_lifetime`, `models {id: {model: exponential/msis/ips/constant, ...}}`, `propulsive {perigee, burns, isp_s, partial}`, `sail {area, mass, factor, body_area, cd, stop_altitude, size_for, size_factor, integrator}`, `checks {rule_lifetime, model, option}` |

### EOSAT-1 examples (`examples/eosat1/`)

| File | Reproduces (books/S5 NUMBERS) |
|---|---|
| `eosat1_budget.yaml` | Ch 10 budget: 55.53 subtotal, 64.14 total, capability 66.88 / 65.79 / 64.99, margins 2.74 / 1.64 / 0.84, propellant 0.145 / 0.211 / 0.0103 kg |
| `eosat1_blowdown.yaml` | Ch 9, 12, 13: tank volumes, 9.33 bar, 803 N s, 4055 s, disposal burns 329.1 to 449.5 s, 0.0436 kg left, adiabatic 6.62 bar |
| `eosat1_disposal.yaml` | Ch 15: 34.32 m/s, residual lifetimes, perigee for 5 yr, partial disposal, sail what-if (X7) and sail area for 5 yr |
| `eosat1_natural_decay.yaml` | Ch 5: 4.95 / 14.15 yr, NRLMSIS 2.41 / 5.45 / 29.23 yr, cycles 8.50 / 9.60 / 12.17 yr, 1.46 / 4.17 yr |

`VALIDATION.md` §3 lists every number compared (75 rows) and §4 the disagreements found.

## How S5, L2 and V2 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "dvbud" / "src"))
from c2o_dvbud import BlowdownSystem, perigee_lowering, lifetime_eccentric, Exponential, YEAR
from c2o_dvbud.cases import run_case
from c2o_core import eosat1

system, prov = BlowdownSystem.from_eosat1(eosat1.load())
system.capability()                                   # 65.79 m/s
[b.t for b in system.sequence([5.72] * 6, m_p=0.255)]  # 329.1 ... 449.5 s
res = run_case(".../tools/dvbud/examples/eosat1/eosat1_budget.yaml")
```

S5 Ch 9, 10, 12, 13 and 15 scripts (`ch09_common.py` blow-down helpers, `ch10_budget.py`,
`ch12_rocket_eq.py`, `ch13_blowdown.py` B1-B4, `ch15_disposal.py`, `ch15_sail_sizing.py`) can be
replaced by these calls. The tests import `ch09_common.py` and `ch05_lifetime.py` read-only (no
bytecode written) to show the prototypes and the tool agree.

## Not yet built

* Orekit (`orekit-jpype`) and GMAT script-export cross-check routes (TOOL_MAP T9 external tools).
  The independent routes are Cowell integrations in SciPy instead.
* Monte Carlo lifetime band (C_D, area, density, solar scenario; S5 `ch05_lifetime_band.py`).
* Rotating-atmosphere and attitude-dependent drag area in the decay (the ballistic coefficient is
  an input).
* Injection-dispersion correction sizing for V2 (the manoeuvre kinds exist; no dedicated case).
* Electric-propulsion budgets (S5 Ch 14: power-limited thrust, spiral transfers beyond Edelbaum).
* Tank pressure against temperature (MEOP, S5 13-12 to 13-14) and pressure-vessel levels (Ch 16).
* A published open benchmark for the blow-down Isp(P)/F(P) model and for CAM sizing (both are
  labelled engineering estimate until one is found).

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports) and no module opens a network
connection. EOSAT-1 values are read through `c2o_core.eosat1` as data. SpaceCDF (MIT) is imported
in-process. Benchmark sources under CC BY-NC or CC BY-NC-ND (George; Leishman) are cited by value
only; no text or table is copied.
