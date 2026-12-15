# c2o_harness

Tool T22 of the C2O tool suite (spec: `tools/specs/T22_harness.md`): the spacecraft wire
harness, from the units and buses of EOSAT-1 to the harness test tables that T16 `ait_kit`
runs at AIT. Owner volume S3 (*Spacecraft Power Systems*, Ch. 10); used by D4 (Ch. 13,
workmanship and wire derating), V1 (Ch. 8, harness checks and safe-to-mate), S6 (Ch. 6,
buses) and S8 (Ch. 12, RF feeds). MIT licence (`tools/LICENSE`). This is the P1 scope; see
"Not yet built" at the end.

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `pyyaml`,
`matplotlib` (figure only). Optional external program: WireViz (GPL-3.0) with Graphviz, run as
a separate executable for the drawings; never imported.

```
pip install -e tools/c2o_core -e tools/harness          # add --break-system-packages if needed
pip install wireviz; apt install graphviz               # optional, for drawings (tested: WireViz 0.4.1)
pytest tools/harness/tests                              # also runs without installing
c2o-harness validate --report md                        # validation appendix table
c2o-harness validate --document > tools/harness/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/harness/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Wire | `wire.resistance_per_m`, `awg_diameter_m`, `conductor_mass_per_m` | AWG law with ASTM B258 rounding (NIST HB100), annealed copper 1.7241e-8 ohm m, 0.00393 /K; `rounded=False` gives the unrounded law the books use |
| Wire derating | `wire.derated_current`, `msfc_bundle_factor`, `ecss_single_wire_A`, `ecss_annex_c_current`, `ecss_bundle_k`, `ecss_partial_l` | MSFC-STD-3012A App. A (vacuum table, (29 - N)/28, 150/135 C factors); ECSS-Q-ST-30-11C Rev.2 6.32.4b radiative balance with Annex C parameters, Table 6-41 K, Table 6-42 L; wire voltage rules (ECSS 50 %, MSFC DWV >= 2 x) |
| PDM lines | `lines.eosat1_lines`, `lines.bus` | the nine lines of `eps.yaml` with powers, trips, shed levels; worst-case current by the S3 or the D4 convention |
| Connectors | `connectors.family`, `allocate`, `allocate_auto`, `contact_current_A`, `contact_voltage_limit_V` | Micro-D, D-sub, SMA, MMCX data; pin allocation with ECSS-Q-ST-30-11C 6.11.3a (power and return never touch, keep-outs), pairs on touching contacts, paralleled power contacts above the 50 % contact derating, spare fraction, smallest size that fits |
| Routing | `routing.Trunk`, `route` | trunk graph in the body frame, Manhattan breakouts, Dijkstra, service loops, growth and twist take-up; bundle count N per trunk edge |
| Model | `model.build` | units (positions from `geometry.yaml` where it has them), connectors, nets (PDM lines and RF feeds from the config, buses and the rest from the case), conductors |
| Analysis | `analysis.analyse` | gauge per net (thinnest that meets derating in its densest bundle and the drop allocation), drop and loss at the hot case, trip against derated wire, contact current and voltage, ECSS-E-ST-50-14C capacitance limits, bus and RS-422 length, RF feed loss, single-point ground and return isolation, shield termination against ECSS-E-ST-50-14C, mass roll-up |
| AIT tables | `aittests.tables` | NASA-STD-8739.4A Ch. 18: continuity (R'L + contact resistance), DWV (least of 1500 V dc and each datasheet DWV in the path), IR (500 V dc, > 100 Mohm), in that order; V1-X19 bonds and isolation after integration. Schema `c2o.harness.ait_tests/1` |
| Drawing | `wireviz.to_yaml`, `wireviz.run`, `wireviz.bom_wire_length` | WireViz input (connectors with pin labels, one cable per net segment); WireViz run as an external program; its BOM gives a second route for the lengths |
| Cases and CLI | `cases.run_case`, `c2o-harness` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Data, not code

Every number from a standard or a datasheet is in `src/c2o_harness/data/*.yaml` with its clause,
URL, the date read and a status (`V` read, `C` to confirm, `project` a volume's choice,
`estimate`); `data/MANIFEST.yaml` holds their SHA-256. VALIDATION.md section 6 lists the rows
that are still `C` or `estimate` (connector masses, D-sub and SMA ratings, wire voltage rating,
cable capacitance per metre). Outputs that rest on them carry `[TO CONFIRM]`.

### Conventions

* SI inside. Case files give quantities as strings with units (`"0.35 m"`, `"60 degC"`,
  `"0.8 W"`, `"1 %"`, `"0.5 dB"`); a bare number for a physical quantity is refused. Positions
  are `[x, y, z]` in metres in the body frame of `geometry.yaml` (+X velocity, +Y orbit normal,
  +Z zenith).
* Worst-case currents: `current_model: d4` (books/D4 §13.7.3, shed levels and resistive heaters)
  or `s3` (constant power at 24.0 V). `aocs_power: max_mode` takes FINE_POINT 15 W from
  `aocs.yaml`; `line` takes 12 W from `simulation.yaml` (finding H-F2).
* AWG diameters: `awg_diameter: astm` (default, ASTM B258 as NIST tabulates) or `formula`
  (unrounded, as the books compute; up to 0.8 % lower resistance).
* The tool never writes into `sim/`, `design/` or `books/`.

## Command line

```
c2o-harness case     --input examples/eosat1/eosat1_harness.yaml [--out DIR] [--plot]
c2o-harness lines    --input examples/eosat1/s3_we10_2_drop.yaml
c2o-harness lines    --input examples/eosat1/d4_pdm_bundle.yaml
c2o-harness icd      --input examples/eosat1/eosat1_harness.yaml       # nets, connectors, pins
c2o-harness wirelist --input examples/eosat1/eosat1_harness.yaml [--csv FILE]
c2o-harness tests    --input examples/eosat1/eosat1_harness.yaml [--out DIR] [--format yaml]
c2o-harness drawing  --input examples/eosat1/eosat1_harness.yaml --out DIR [--no-run]
c2o-harness mass     --input examples/eosat1/eosat1_harness.yaml
c2o-harness wire     --awg 24 --temp "60 degC" --length "0.5 m" --current 0.458
c2o-harness derate   --awg 24 --n 18 --rating 150 [--standard msfc|ecss] [--env "70 degC"]
c2o-harness validate [--report md|json|yaml] [--document]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH` (default
`sim/configs/eosat1`), `--out DIR` (writes `harness_result.<fmt>`, `icd.md`, `wiring_list.md`,
`ait_tests.yaml` and `.md`, `harness.yml` for WireViz, and appends rows to `DIR/NUMBERS.md`),
`--plot` (3D view of the trunk and units).

Exit status 1 when a check fails: no gauge meets derating and drop, a drop over its allocation,
a trip above the derated wire current (`checks.trip_coordination: report` makes it a note), an
allocation that breaks a connector rule or lacks spares, a contact over its derated current or
voltage, a capacitance or length over the interface limit, a feed loss over its allocation, not
exactly one single-point ground, a unit without an isolated return, an `expected:` value not
reproduced, a benchmark that fails. **The EOSAT-1 harness example exits 1 on purpose**: the
payload and OBC trips are above the derated current of their wires (books/D4 D4-DR-13) and the
nadir S-band feed is over its 0.5 dB allocation (VALIDATION.md findings H-F6, H-F7).

### Case files

| Schema | Keys |
|---|---|
| `c2o.harness.case/1` | `title`, `note`, `source`; `eosat1 {power_lines, pdm_unit, current_model, aocs_power, line_units {line: unit}, rf {sband_unit, uhf_unit, uhf_antenna, loss_allocation}}`; `units [{id, name, position_m or geometry, connectors [{id, family, contacts, classes, offset_m}], ground_tie, return_isolated, bonded, antenna, source}]`; `nets [{id, type, from, to or bus [units], power or current, voltage {min, nom, max}, trip, shielded, twisted, drop_allocation, loss_allocation, max_length, source, note}]`; `routing {nodes, edges, service_loop, growth}`; `rules {standard, wire_rating_c, max_awg {class: awg}, awg_candidates, harness_temp, env_temp, lab_temp, drop_allocation, spare_fraction, contact_standard, size_to_trip, shield_termination, loaded_threshold, dwv_mode, contact_allowance, power_contact_redundancy, awg_diameter}`; `checks {trip_coordination, mass_max}`; `expected {quantity: value or {value, tol, source}}` |
| `c2o.harness.lines/1` | `lines: eosat1` (or a list), `current_model`, `aocs_power`, `bus`, `lengths {line: length}` or `length`, `awg`, `harness_temp`, `drop_allocation`, `awg_diameter`, `bundle {n, awg, standard, ratings_c}`, `checks`, `expected` |

Net types (`data/signals.yaml`): `power`, `heater`, `hpc`, `can`, `rs422`, `tsm`, `bsm`, `bdm`,
`asm`, `rf`. The test table for `ait_kit` has schema `c2o.harness.ait_tests/1`: `order`,
`dwv_levels`, `counts`, `tests [{id, kind continuity/dwv/ir/bond/isolation, item, from, to, limit,
unit, method, clause, expected, flag}]`.

## How the volumes call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "harness" / "src"))
from c2o_harness import resistance_per_m, derated_current, eosat1_lines
from c2o_harness.cases import run_case

r = resistance_per_m(24, 333.15)                         # ohm/m at 60 C
d = derated_current(24, 18, "msfc", 150).current_A       # 1.5275 A (books/D4 Table 13.2)
res = run_case(".../tools/harness/examples/eosat1/s3_we10_2_drop.yaml")   # S3 Table 10.2
```

* **S3** Ch. 10: `s3_we10_2_drop.yaml` reproduces Table 10.2 and N10.1, N10.8, N10.10, N10.11;
  `eosat1_harness.yaml` gives the routed lengths, pinouts and grounding checks the chapter
  assumes.
* **D4** Ch. 13: `d4_pdm_bundle.yaml` reproduces Tables 13.2 and 13.4; the harness case gives
  the bundle counts from routing.
* **V1** Ch. 8: `c2o-harness tests` writes the continuity, DWV, IR, bond and isolation rows
  (Tables 8.1 and 8.3) for every conductor of the harness.
* **S6** Ch. 6 and **S8** Ch. 12: CAN and RS-422 lengths and capacitance checks; coax feed loss.

## Additions of 15 December 2026

* **Signal types `i2c`, `uart`, `spi`** in `data/signals.yaml`, each with its wiring row and
  source. An I2C net is a bus; its wiring capacitance is checked against the 400 pF bus limit,
  which is status C until read in the bus specification.
* **Both-end shields on CAN and RS-422.** These two types now carry `shield_both_ends` with the
  EMC basis (NASA-HDBK-4001A 5.2.6 and 5.2.8, as recorded in the research). A case whose rule is
  `single_end` gets one `SHIELD-<net>` finding per such net. On EOSAT-1 that is six findings (two
  CAN buses, four RS-422 links). They are design-review findings: no check fails because of them
  and the example exits as it did before.
* **Fixed pin tables.** A unit connector may carry `pins: {<pin>: {net, role, name}}` with
  `contacts` set, for a real unit whose pin-out its maker fixed. The allocator is skipped for that
  connector, the table is used as given, and the power and return separation rule of
  ECSS-Q-ST-30-11C 6.11.3a is checked on it. On a bus the role carries the direction (`H_in`,
  `SDA_out`). The books print no vendor pin table and none is shipped here.
* **Connector families as data.** `c2o-harness families` lists the rows of `data/parts.yaml`.
  Three families found on bought CubeSat boards are listed with layout and sizes (`pc104-header`,
  `wire-to-board-1.25`, `dual-row-1.25`) and no electrical value: a case that selects one stops
  with the name of the maker document to read. Layouts `dual_row` and `single_row` are built.
* **GenCube part records (optional).** `c2o-harness parts --mission <gencube mission file>` prints
  each selected part's connectors, public pin tables, ports, buses and grounding class with what is
  still to upload, and runs GenCube's stack check. It needs `gencube.core`; without it the command
  says how to install it and everything else runs as before.

## Licence boundary

No module imports `sim/` code or WireViz (a test checks both). EOSAT-1 configuration values are
read through `c2o_core.eosat1` as data. WireViz is called with `c2o_core.external.run_external`
on a YAML file the tool writes. The tests import two book analysis scripts read-only (S3
`ch10_harness.py`, D4 `ch13_harness.py`, bytecode writing off) as second routes, and read
SpaceCDF's `heritage_mass.py` with `ast` (MIT, no import).

## Validation

`VALIDATION.md` (written by `c2o-harness validate --document`) lists the 38 benchmarks (NIST
HB100 copper tables, all 17 single-wire currents of ECSS-Q-ST-30-11C Rev.2 Annex C, the
MSFC-STD-3012A bundle rule, S3, D4 and V1 numbers), the 15 independent-route checks, the EOSAT-1
numbers, nine findings for the volume owners and the values still to confirm. The mass roll-up
and the cable capacitance checks rest on engineering estimates and are labelled so.

## Not yet built

P2 and P3 items of the spec, and parts of P1 left out of this pass:

* KiCad route: export of the harness as a KiCad schematic and netlist (KiCad GPL-3.0, run as an
  external program through `kicad-cli`) and import of a KiCad netlist as the ICD.
* FreeCAD Cables workbench (LGPL-3.0) route: 3D routing from a STEP model instead of the trunk
  graph, and bend-radius and clearance checks.
* EEE-INST-002 W1 wire derating (the document was not read for this tool; status C).
* Array, SADA (slip ring or twist capsule) and battery-to-PDM harness; the bottom-up mass omits
  them (finding H-F9). The array-side harness efficiency of S3 §10.3.2 stays in S3's script.
* Bundle diameter, bend radius, clamp spacing and tie-down loads (S1); harness thermal model
  per ECSS-Q-ST-30-11C 6.32.6 (T6 `thermnet`).
* Shield termination drawing in WireViz (shields are listed, not wired to the backshell pins);
  connector keying and mis-mate analysis (ECSS-Q-ST-30-11C 6.11.3c).
* Reader of `c2o.harness.ait_tests/1` in `ait_kit` and an as-run template for the harness test
  (T16 owns it).
* Fuse and LCL coordination curves (S3 Figure 10.2), inrush; the trip check here is the steady
  derated-current comparison only.
