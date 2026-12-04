# c2o_fe_bridge

Tool T4 of `tools/TOOL_MAP.md`: the scripted open finite element route of volume S1
(*Spacecraft Structures*, Chapter 10), usable on its own to design and test a CubeSat primary
structure mechanically end to end:

```
parameters (YAML) --> geometry --> Gmsh mesh --> CalculiX deck --> ccx --> modes, effective masses,
   |                 (.geo script                                         reactions, stresses
   |                  or CadQuery STEP)                                         |
   +-- EOSAT-1 values through c2o_core.eosat1          model checks, random response, margins of
                                                       safety through the T3 factor sets, comparison
                                                       with the T3 hand model
```

MIT licence (`tools/LICENSE`). Python 3.11 or later. Runtime dependencies: `c2o-core`, `c2o-struct`
(T3, for materials, factor sets, closed forms and the hand model), `numpy`, `scipy`, `pyyaml`,
`matplotlib`. Optional extra `cad`: CadQuery (Apache-2.0) for the parametric geometry front end.
No network at run time.

**External programs (GPL, never imported, never vendored).** Gmsh (GPL-2.0-or-later) and CalculiX
`ccx` (GPL-2.0) run as separate executables through `c2o_core.external.run_external`; the tool writes
text input files and reads text output files. The Gmsh Python module is not used. Set `C2O_GMSH` and
`C2O_CCX` to use programs that are not on `PATH`. Tested with Gmsh 4.15.2 (pip wheel) and CalculiX
2.21 (Ubuntu package `calculix-ccx`); CadQuery 2.8.0 for the front end.

```
apt install calculix-ccx            # or the CalculiX site build; gmsh from pip or apt
pip install gmsh                    # provides the gmsh executable
pip install -e tools/c2o_core -e tools/struct -e "tools/fe_bridge[cad]"   # add --break-system-packages if needed
pytest tools/fe_bridge/tests        # also runs without installing; FE tests skip without gmsh/ccx
c2o-fe_bridge validate --report md
```

## What it does

| Command | Schema | What runs | Second route (tests) |
|---|---|---|---|
| `plate` | `c2o.fe_bridge.plate/1` | rectangular plate (S4 or S8R, SSSS or CCCC) on a mesh series | Navier closed form or the T3 finite-difference route |
| `beam` | `c2o.fe_bridge.beam/1` | cantilever as B32 beams, an S8R strip or C3D20R bricks: tip deflection, frequencies, root stress | Euler-Bernoulli; beam theory at the Gauss points |
| `frame` | `c2o.fe_bridge.frame6u/1` | 6U primary structure: decks and walls as S8R shells, rails as B32 beams, units as point masses on rigid spiders or as oscillators tuned to their local frequency; fixed-base modes for two support conditions; unit-g reactions (mass, CG); ECSS-E-ST-32-03 model checks; base-excitation random response of a unit by modal superposition; quasi-static stresses superposed from unit-g cases into design load cases, with margins of safety from `c2o_struct.loads` | Python mass bookkeeping; T3 stick model; Miles at the dominant mode |
| `cad` | `frame6u` | CadQuery STEP files only (mid-surface analysis model and solid design model) | - |
| `run` | any | dispatch on the schema line | |
| `programs`, `status`, `validate` | | program versions; method status; benchmarks and VALIDATION.md | |

### Two geometry routes for the same model

* `geometry.route: geo` writes a Gmsh script with a transfinite mesh. It reproduces the mesh of S1's
  `ch10_eosat1_fe.py` (Gmsh API) node for node: same ids, same coordinates (a test checks this against
  `analysis/out/ch10_eosat1_mesh.npz`).
* `geometry.route: cadquery` builds the structure from the same parameters with CadQuery, exports a
  mid-surface STEP (deck and wall faces, rail axes as edges) and a solid STEP (equal-angle rails, walls
  with their windows, decks) that opens in FreeCAD, then meshes the mid-surface STEP unstructured with
  Gmsh. Faces are sorted into decks and walls by position. Walls can carry one lightening window per bay
  (`geometry.windows: "15 mm"`, the inset from rails and decks); the frame mass is then smeared on the net
  wall area, and unit attachment points that fall in a window move to the nearest land (reported as
  `spider_snap_mm`). This is the step S1-X10-01 asks for: replacing the 3.0 mm bending-equivalent wall
  by a model of the drawn wall pattern.

### Results feed the T3 margins

`analysis.static` names the parts to check, the support, the load cases (axial in g along Z, lateral in
g swept in the X-Y plane, or both together) and a T3 factor set (`{standard: ecss, verification: test,
km: early}` gives 1.65 / 1.875). The tool superposes the unit-g element stresses, takes the largest von
Mises stress per part and case, applies a stress-recovery factor (computed from the rib geometry for a
ribbed deck modelled as a bending-equivalent shell, or given), and calls
`c2o_struct.loads.element_margins`: MoS = allowable / (factor x applied) - 1 on yield and ultimate.
Material allowables come from `c2o_struct`'s table or an inline material; shipped values are typical,
not design allowables, and every output says so.

### Conventions

* **Units.** SI floats inside. Lengths, masses, moduli, rigidities and frequencies in case files are
  strings with units (`"8.5 mm"`, `"72 GPa"`, `"1316 N m"` for a plate rigidity per width) or
  `{eosat1: <ref>}`; a bare number is refused. Load factors stay in g in keys named `*_g`; ASD in g^2/Hz
  in `breakpoints`. A list of masses is summed.
* **EOSAT-1.** Read-only through `c2o_core.eosat1`; `examples/eosat1/fe_s1_extensions.yaml` carries the S1
  values EOSAT-1 does not define (E-02, E-07, E-08, E-10, E-12, S1-X5-01, S1-X6-01), each tagged
  `[EXTENSION]`. The propellant load is pinned to S1's 0.400 kg (`s1.e10.propellant_mass`): `prop.yaml`
  changed to 0.378 kg (iodine thruster) on 2026-12-04 after S1 was computed; reference
  `prop.propellant_mass_kg` instead to follow the live configuration.
* **Method status.** Families `modal`, `static`, `random` (README of `tools/struct` uses the same rule):
  *validated* when a benchmark of status V passes. A family without one writes its NUMBERS rows as
  *estimated* with the basis "engineering estimate". All three are validated in this release
  (VALIDATION.md section 2).
* **Exit status** 1 when a check fails (margin, frequency requirement, model check, benchmark), 2 when
  Gmsh, CalculiX or CadQuery is missing or the case file is wrong.

## Command line

```
c2o-fe_bridge plate --input examples/eosat1/eosat1_wing_panel_s8r.yaml --plot --out DIR
c2o-fe_bridge beam  --input examples/eosat1/eosat1_cantilever.yaml
c2o-fe_bridge frame --input examples/eosat1/eosat1_frame_fe.yaml --out DIR --format json   # nx 10: 20 min or more
c2o-fe_bridge frame --input examples/eosat1/eosat1_frame_fe.yaml --nx 5 --quick           # about 1 min
c2o-fe_bridge frame --input examples/eosat1/eosat1_frame_cad.yaml --nx 5                 # CadQuery route
c2o-fe_bridge cad   --input examples/eosat1/eosat1_frame_cad_windows.yaml --out DIR        # STEP files
c2o-fe_bridge validate --full --results DIR --write VALIDATION.md
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, appends rows to `DIR/NUMBERS.md`, keeps the solver decks in `DIR/work`), `--plot`.
`frame` also takes `--nx`, `--quick` (no free-free or rigid-body runs) and `--workdir`.

### Case file `c2o.fe_bridge.frame6u/1`

| Key | Content |
|---|---|
| `geometry` | `route` geo/cadquery, `size` [X, Y, Z], `windows` (cadquery only) |
| `mesh` | `nx` (elements across X), `order` 1/2, `h` (element size for the STEP route) |
| `rails` | `area`, `material` (an equal-area square B32 section) |
| `walls` | `material`, `web_thickness`, `stiffness_fraction`, `bending_thickness`, `frame_mass` (rails' own mass taken out), `smeared_mass`, `face_mass {px mx py my}` |
| `decks` | list in ascending z: `name`, `z`, `material`, `thickness` or `rigidity`, `mass`, `face_mass` |
| `units` | `name`, `mass`, `cg`, `attach` (points or `{x: [..], y: [..], z: [..]}` grids), `f_local` [fx, fy, fz] or absent (rigid) |
| `analysis` | `supports` [A, B], `n_modes`, `model_checks`, `random {unit, q, spectra, axes, supports}`, `static {support, load_cases, factors, parts [{name, material, ribs or recovery_factor}]}` |
| `requirements` | `first_mode_min`, `mass`, `cg` |
| `compare` | `struct_case` (a T3 `modal` case), `axis`, `tol_pct` |

Support A holds the eight rail-end nodes in translation; support B also holds the rails laterally along
their length. Supports are SPRING2 elements to ground nodes so the reactions are read at pure ground nodes.

## How S1 Chapter 10 calls it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "fe_bridge" / "src"))
from c2o_fe_bridge import plate, cantilever
from c2o_fe_bridge.cases import run_frame
r = plate(0.209, 0.342, 1.6e-3, 20e9, 0.13, 0.535 / (0.209 * 0.342 * 1.6e-3), 32, "S8R")   # F10.9 47.45 Hz
res = run_frame(".../tools/fe_bridge/examples/eosat1/eosat1_frame_fe.yaml")              # WE 10.2 to 10.4
```

`ch10_fe_common.py`, `ch10_fe_benchmarks.py` and `ch10_eosat1_fe.py` can be replaced by these calls;
the reference values the tool reproduces are listed in `src/c2o_fe_bridge/data/s1_ch10_reference.yaml`
and compared in VALIDATION.md section 3. The figure scripts can read `frame6u_result.json` and the
`.frd` files in `--out DIR/work`.

## Validation

`pytest tools/fe_bridge/tests`: 46 tests (about 3 minutes on two free cores; Gmsh, CalculiX and CadQuery
tests skip cleanly when a program is absent, and a solver stopped by the operating system's
out-of-memory killer is reported as skipped, not failed). The nx 10 EOSAT-1 run takes 9 to 20 minutes
and about 2 GB of memory, so the tests check it two ways without re-running it: the recorded run in
`examples/eosat1/results_nx10/` (the tool's own, 2026-12-04), and a replay that proves the four nx 10
decks the tool writes are the decks S1 ran (`replay.py`) and post-processes S1's cached `.dat` files.
`C2O_FE_SLOW=1` runs nx 10 again.

`VALIDATION.md` is generated by `c2o-fe_bridge validate --full --results examples/eosat1/results_nx10
--write VALIDATION.md`. It
lists every benchmark with its source, the method status, the S1 Chapter 10 numbers recomputed beside the
printed values, the independent-route tests and the findings. Published benchmarks: the CalculiX manual
cantilever (frequencies and buckling load, read on 2026-12-04), GEVS Table 2.4-4 (random route), Leissa
NASA SP-160 (CCCC plate, status C); the rest are closed forms and S1 consistency cases.

## Not yet built

P1 of the TOOL_MAP T4 spec (scripted Gmsh -> CalculiX route, modal, linear static, base-excitation
response with modal damping, MoS table, comparison with T3) and the author's CadQuery front end are done.
Left for a later pass:

* **Code_Aster** deck writer and reader (`.comm` / `.med`), the alternative solver of the spec, and the
  Code_Aster validation cases (SSLL102 is a candidate published static case for the shell route).
* **pyNastran** optional extra to read and write Nastran decks.
* **Sine** base-excitation frequency response with notching on the FE model (the random route has the
  transfer function already; sine needs the force recovery at the interface).
* **Mode-shape figures** and kinetic-energy shares (S1 `ch10_fe_modeshapes.py`, F10.39) and the MAC /
  correlation functions of S1 Ch. 14 (TOOLS.md section 2.7).
* **Solid models of the CadQuery design STEP** (C3D10 tetrahedra): the reader and node order for tet10
  are in place and tested, the case schema is not.
* **Thermo-elastic** load cases for S2.

## What c2o_core should gain

* `c2o_core.units`: GPa, N/m (stiffness), N m2 and N m (flexural rigidity, per width), kg/m2. This tool and
  `c2o_struct` parse them locally (`_core.parse`).
* `c2o_core.data`: a manifest check for a tool's own `data/` directory (`load_yaml(name, schema,
  data_dir)`); `datafiles.py` here is a copy of `c2o_struct`'s helper.
* `c2o_core.external.run_external`: an option to return a non-zero exit code as an exception with the
  signal name (ccx killed by the kernel for memory returns -9 and an empty `.dat`), and an `env_extra`
  argument so callers need not copy `os.environ`.
* `c2o_core.bench`: a `requires` field (external programs) so a benchmark is reported as skipped rather
  than failed when its solver is absent; `validation.py` does this locally.
