# c2o_struct

Tool T3 of `tools/TOOL_MAP.md`: the structural hand methods an engineer runs before and
alongside finite elements. Owning volume S1 (*Spacecraft Structures*); also used by V1 (test
predictions, notching) and V2 (launcher load factors). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). No network at run time.

```
pip install -e tools/c2o_core -e tools/struct           # add --break-system-packages if needed
pytest tools/struct/tests                               # also runs without installing
c2o-struct validate --report md --full                  # the whole VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/struct/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Sub-command | Module | Method | Status (see VALIDATION.md) |
|---|---|---|---|
| `loads` | `loads` | limit force m n g0; factor sets from ECSS-E-ST-32-10C Rev.2 (chain DLL = KQ KP KM LL, DYL = FOSY KLD DLL, DUL = FOSU KLD DLL), GSFC-STD-7000B and NASA-STD-5001B (FoS x limit); MoS = allowable / (factor x applied) - 1 on yield and ultimate; interaction MoS | validated |
| `beam` | `sections`, `beam` | equal angle, tube, rectangle, rail box (rails as flanges, walls as shear webs), Bredt torsion; bending of uniform beams; Euler and Johnson columns; local flange buckling; Euler-Bernoulli and shear-beam frequencies with Dunkerley | validated |
| `plate` | `plate` | D = E h^3 / 12(1 - nu^2); sandwich D and core shear stiffness; SSSS Navier frequency (with core shear for sandwiches); SSSS and CCCC by finite differences on three grids with Richardson extrapolation | validated [TO CONFIRM] |
| `joint` | `joint` | ISO 68-1 thread; preload range from torque (variation, relaxation as a factor or as in NASA TM-106943); bolt and cone stiffness, phi, n; separation, slip, tension at ultimate (separated or not), yield, tension-shear interaction; thermal preload change; thread stripping area; tightening stress | validated |
| `modal` | `modal` | lumped stick model: Timoshenko beam, distributed and point masses, local oscillators; eigenmodes, effective masses, Rayleigh (1 g static shape) and Dunkerley bounds | validated |
| `random` | `randvib` | break-point ASD integrated exactly per log-log segment; envelope of several spectra; Miles' equation and the direct SDOF integral; 3-sigma peak and interface force | validated |
| `sine` | `sine` | absolute transmissibility and its peak; sweep through resonance (half-power time, cycles, sweep parameter eta); notch for a response or force limit; highest sine-burst frequency | engineering estimate |

`c2o-struct status` prints the status of each method from the benchmark files. A method is
*validated* when a benchmark of status V (a published open source, read and confirmed) passes;
*validated [TO CONFIRM]* when the only published benchmark still needs its reference re-read;
otherwise every output of the method says *engineering estimate* and may not close a
verification item (principle 6). Sine is in that last group: its checks are closed forms and
S1 consistency cases only.

### The code holds no factors and no material values

Factors are in `src/c2o_struct/data/factors.yaml` (schema `c2o.struct.factors/1`), each row with
its clause, status and the date it was read. Materials are in `data/materials.yaml` (schema
`c2o.struct.materials/1`), each row with its source. All shipped materials are **typical
values for teaching, not design allowables**: every output that uses one says so. A case can
give an inline material (`material: {name: X, E: "70 GPa", nu: 0.33, sy: "250 MPa", ...}`) or a
user factor file by path. `data/MANIFEST.yaml` holds the SHA-256 of each shipped file and the
tool refuses a file that does not match (`c2o-struct data verify`).

### Conventions

* **Units.** SI floats inside. Case files give lengths, masses, forces, stresses, torques,
  temperatures and frequencies as strings with units (`"8.5 mm"`, `"12.4 kg"`, `"1.2 N m"`,
  `"72 GPa"`, `"20 degC"`) or as `{eosat1: <ref>}`; a bare number is refused for them. Load
  factors, accelerations and ASD stay in g and g^2/Hz in keys named `*_g` and `breakpoints`
  (principle 5: g is never parsed from a string). A list of masses is summed.
* **EOSAT-1.** References are resolved read-only through `c2o_core.eosat1`. A case may list
  `extensions:` overlay files; `examples/eosat1/s1_extensions.yaml` carries the S1 values
  EOSAT-1 does not define (E-02 load factors, E-06 substrate, E-07 frequency requirements, E-12
  Q, E-13 imager mode), each tagged `[EXTENSION]` by the loader.
* **"+3 dB" on an ASD** is a factor 2 (`factor: 2.0`), as GEVS and S1 write it; `scale_db: 3`
  gives 10^0.3.
* **Margins.** `MoS = allowable / (factor x applied) - 1`. For joints the gapping and sliding
  factor is the yield multiplier of the factor set, so `factors: {standard: ecss, kld: typical}`
  gives the 1.98 / 2.25 of S1 Ch. 7.

## Command line

```
c2o-struct loads  --input examples/eosat1/eosat1_loads_rail_end.yaml
c2o-struct beam   --input examples/eosat1/eosat1_beam_frame.yaml
c2o-struct plate  --input examples/eosat1/eosat1_plate_panels.yaml
c2o-struct joint  --input examples/eosat1/eosat1_joint_imager_m3.yaml
c2o-struct modal  --input examples/eosat1/eosat1_modal_x.yaml
c2o-struct random --input examples/eosat1/eosat1_random_imager.yaml --out DIR --plot
c2o-struct sine   --input examples/eosat1/eosat1_sine.yaml
c2o-struct run    --input <any case>                      # dispatch on the schema line
c2o-struct factors --standard ecss --verification test --km early --kld typical
c2o-struct miles  --fn 300 --q 10 --asd 0.04
c2o-struct materials | status | data verify
c2o-struct validate [--report md|json|yaml] [--full] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (random and sine). Exit
status 1 when a check fails: a negative margin, a first mode below its requirement, a failed
benchmark. Two EOSAT-1 examples exit 1 on purpose, as the book teaches: the unbraced rail
buckles (S1 N5.12) and the imager joint slips at mu = 0.10 (N7.12) before S1 adds deck ribs and
dowel pins.

### Case files

| Schema | Keys |
|---|---|
| `c2o.struct.loads/1` | `mass`, `load_cases [{name, axial_g, lateral_g}]`, `factor_sets [{standard, verification, model, km, kld, label, file}]`, `elements [{name, material, area, share, directions}]`, `checks {min_mos}` |
| `c2o.struct.beam/1` | `material`, `rail {type: equal_angle/tube/rectangle, ...}`, `box {wall_t, shear_eff, widths {x, y}}`, `length`, `mass`, `lateral_g`, `axial_g`, `n_members`, `factors`, `columns [{name, length, end or K}]`, `frequency_bc`, `local_buckling {k}` |
| `c2o.struct.plate/1` | `panels [{name, a, b, mass + mass_share or areal_density, material + thickness or sandwich {face_material, face_t, core_t, core_shear_modulus}, bc SSSS/CCCC, fd, grids, requirement}]` |
| `c2o.struct.joint/1` | `thread {d, p}`, `bolt_material`, `member_material`, `torque`, `nut_factor`, `preload_variation`, `relaxation`, `relaxation_model factor/chambers`, `n_bolts_slip`, `grip`, `layers [{t, material}]`, `bearing_diameter`, `hole_diameter`, `cone_half_angle_deg`, `load_introduction`, `friction`, `shear_allowable_fraction`, `thread_friction`, `temperatures {assembly, range}`, `factors`, `loads {force, n_bolts, square_side, cg_height}` and/or `cases [{name, T, V}]`, `thread_engagement`, `insert_diameter` |
| `c2o.struct.modal/1` | `length`, `beam {material, rail, box, axis}` or `EI` (+ `GA`), `n_el`, `bc fixed/pinned/cantilever`, `origin end/centre`, `masses [{name, mass, z, kind point/dist}]`, `oscillators [{name, mass, f_local, z}]`, `n_modes`, `first_mode_min` |
| `c2o.struct.random/1` | `spectra [{name, breakpoints, factor or scale_db, source}]` (several are enveloped), `responses [{name, fn_hz, q, mass}]`, `sigma` |
| `c2o.struct.sine/1` | `modes [{name, fn_hz, q, input_g, rate_oct_per_min, at_hz, response_limit_g, m_eff + force_limit}]`, `bursts [{name, f1_hz, q, overshoot, freq_hz}]` |

Every case also accepts `title`, `note` and `extensions`. Unknown keys are errors at every level.

## How S1 chapters call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "struct" / "src"))
from c2o_struct import factor_set, column, StickModel, PSD, Envelope, miles, sdof_grms
from c2o_struct.sections import equal_angle, box_from_rails
from c2o_struct.joint import preload, joint_case
from c2o_struct.cases import run_case

fs = factor_set("ecss", "test", km="early")                  # 1.50 / 1.65 / 1.875 (H6)
res = run_case(".../tools/struct/examples/eosat1/eosat1_joint_imager_m3.yaml")   # WE 7.1
```

* Ch. 4: `factor_set`, `element_margins` replace the factor chain of `ch04_factor_chain.py`.
* Ch. 5: `equal_angle`, `box_from_rails`, `bending`, `column`, `bending_frequency`,
  `shear_frequency`, `dunkerley` reproduce `ch05_common.py` and WE 5.2 to 5.4.
* Ch. 6: `rigidity`, `sandwich_rigidity`, `ssss_frequency`, `fd_study` reproduce H4 and 6A.
  The point-supported Ritz plate (6B, 6C) stays in S1 for now (see "Not yet built").
* Ch. 7: `thread`, `preload`, `bolt_stiffness`, `cone_stiffness`, `joint_case`,
  `thermal_preload_change` reproduce WE 7.1 and 7.2.
* Ch. 8: `StickModel` reproduces WE 8.1 and 8.2 (modes, effective masses, Rayleigh, Dunkerley).
* Ch. 9 and 13: `PSD`, `Envelope`, `miles`, `sdof_grms`, `response`; sine `transmissibility`,
  `peak`, `sweep_through`, `burst_max_frequency`. Test levels themselves come from
  `tools/testlevels` (T5), which this tool does not import; its tests compare the two codes.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 values are read
through `c2o_core.eosat1` as data. The tests read the S1 analysis outputs (`analysis/out/*.json`)
and import `books/S1 .../analysis/ch05_common.py` read-only, with bytecode writing off, only to
show that the book prototypes and the tool agree. Nothing is written outside `tools/struct/`.

## Validation

`VALIDATION.md` is generated by `c2o-struct validate --report md --full --write VALIDATION.md`
and a test fails if it is out of date. It lists every benchmark with its source, the method
status, the EOSAT-1 numbers of S1 recomputed from the examples beside the printed values, the
independent-route tests and the open points.

## Not yet built

The P1 scope of TOOL_MAP T3 is covered for the methods above. Left for a later pass:

* `plate`: Navier and Levy static solutions (pressure and patch loads, moments); Leissa
  coefficients for edge conditions other than SSSS and CCCC (CFFF, SCSC...); point-supported
  plates by Rayleigh-Ritz (S1 WE 6.3, 6.4 and the 127.97 Hz wing that `eosat1_modal_x.yaml`
  takes as an input).
* `joint`: a joint diagram figure; multi-bolt patterns other than the square four-bolt one;
  the ECSS-E-HB-32-23A worked examples as benchmarks (numbers still to extract).
* `modal`: reading the first-mode requirement from a dispenser specification file (today a
  case value); multi-axis models.
* `random`: Rice zero crossings, Davenport peak statistics and Miner damage (S1 R9.10-R9.36);
  response PSD output; MDOF random response and SRSS interface forces (S1 WE 9.2, 13.24).
* `sine`: time-domain sweep response (S1 R9.37-R9.40 peak ratios), notching on modal force for
  several modes, and a published open benchmark so the method leaves "engineering estimate".
* `loads`: axial and lateral combination rules other than the linear sum of magnitudes.
* `--plot` draws only the random and sine figures.

## What c2o_core should gain

Each item has a local helper here that can be deleted once the core has it.

* `c2o_core.units.parse`: units `GPa`, `kN`, `N/m`, `N/mm`, `kN/mm`, `N m2` (flexural rigidity),
  `mm4`, `m4`, `kg/m`, `kg/m2`, `1/K`, with dimensions `stiffness`, `flexural_rigidity`,
  `second_moment`, `linear_density`, `areal_density`, `expansion` (local: `_core.parse`).
* `c2o_core.data`: a manifest reader for a tool's own data directory, for example
  `data.Manifest(path).load_yaml(name)` with the same SHA-256 check (local: `datafiles.py`).
* `c2o_core.casefile`: a quantity reader that tells a resolved `{eosat1: ...}` value from a
  string with units and sums lists (local: `cases._Q`; `tools/testlevels` has its own `_q`).
* A shared `CaseResult` / `Check` / Markdown renderer with i18n check names: `testlevels` and
  `struct` now carry near copies.
* `c2o_core.bench`: warn when a YAML number such as `20.0e9` is read as a string (PyYAML 1.1
  needs `2.0e+10`); one benchmark here hit it.
