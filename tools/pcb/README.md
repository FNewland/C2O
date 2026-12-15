# c2o_pcb

Tool T21 (`tools/specs/T21_pcb.md`): printed circuit board design checks for spacecraft
electronics, from a subsystem's electrical design to a manufacturable board. It sizes and
checks what a board designer decides before and during layout (stack-up, controlled impedance,
trace widths, rail currents, part derating, hot-part temperatures) and writes the KiCad files
that carry those decisions into the layout (netlist, net classes, design rules, a test coupon).
KiCad's own command line produces the fabrication files. MIT licence (`tools/LICENSE`).

Owner volume: S6 *On-Board Computers and FPGAs* (Ch. 13, board design). Also used by D4
(Ch. 9 parts, Ch. 10 derating), S3 (power distribution), V1 (board-level inspection and test
inputs) and every S-volume that designs a board.

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). Optional: `skidl` (MIT) for the second netlist route;
KiCad 7 or later on `PATH` for `kicad-cli`.

```
pip install -e tools/c2o_core -e tools/pcb          # add [skidl] for the SKiDL route
pytest tools/pcb/tests                              # also runs without installing
c2o-pcb validate --report md                        # validation appendix table
```

Without installing, a volume's `analysis/` script can put `tools/pcb/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Copper | `copper.resistivity`, `trace_resistance`, `sheet_resistance`, `via_resistance`, `vias_needed`, `skin_depth` | IACS (NBS Handbook 100): 0.017 241 ohm mm2/m at 20 degC, 0.00393 /K | benchmarked |
| Trace current | `current.ipc2221_width/_current`, `brooks_adam_dt/_width/_current`, `required_width` | IPC-2221 chart fit; Brooks-Adam (2015) closed-form fits to the IPC-2152 data, external, internal and vacuum | benchmarked (vacuum rows `[TO CONFIRM]`) |
| Impedance | `impedance.microstrip`, `stripline`, `stripline_asym`, `diff_microstrip`, `diff_stripline`, `solve_width` | Hammerstad-Jensen 1980; Cohn exact and Wheeler 1978; offset stripline by parallel halves; IPC-2141 pairs | benchmarked (pairs: estimate) |
| Field solver | `fieldsolve.solve_line` | 2-D finite volumes on a graded grid, energy capacitance, Richardson extrapolation | independent route |
| Stack-up | `Stackup`, `solve_controlled`, `Stackup.kicad_stackup` | thickness, symmetry, reference planes, in-plane conductance sum(k t) | - |
| Power tree | `powertree.Tree` | corner currents (min/nom/max), losses, design current per net, trips, budget | benchmarked |
| Derating | `derating.load_standard`, `stress_rows`, `min_rating`, `tj_limit` | EEE-INST-002 Table 4 and ECSS-Q-ST-30-11C Rev.2 as data | benchmarked |
| Copper spreading | `thermal.plate_fd`, `radial`, `radial_fin`, `strip_*`, `via_field`, `junction` | finite volumes on the board plate; closed forms; via barrels in parallel | engineering estimate |
| Netlist | `netlist.board_from_spec`, `kicad_netlist`, `read_netlist`, `bom_csv`, `Board.check`, `via_skidl` | YAML parts and pins -> KiCad netlist (version E), BOM, connectivity checks | - |
| KiCad | `kicad.project_json`, `rules_dru`, `coupon_pcb`, `check_tracks`, `export_fab`, `run_drc`, `run_erc` | files written as S-expressions/JSON; `kicad-cli` as an external program | - |
| Gerber | `gerber.read_gerber`, `read_excellon` | minimal readers of what `kicad-cli` plots (track widths per net, drill sizes) | check |

Units at the boundary: strings with units (`"1.6 mm"`, `"10 mil"`, `"2 oz"`, `"35 um"`,
`"34.0 V"`, `"50 mV"`, `"20 mohm"`, `"60 degC"`, `"10 K"`, `"8 K/W"`). A copper weight `"1 oz"` is
read as 35.0 um (1.378 mil, the convention printed with the IPC-2221 formula). Bare numbers
are refused for every dimensioned quantity.

## Command line

```
c2o-pcb stackup   --input examples/eosat1/pdm_stackup.yaml
c2o-pcb powertree --input examples/eosat1/pdm_powertree.yaml
c2o-pcb traces    --input examples/eosat1/pdm_traces.yaml --out out/ [--fab]
c2o-pcb derate    --input examples/eosat1/pdm_derating.yaml
c2o-pcb thermal   --input examples/eosat1/obc_thermal.yaml --out out/ --plot
c2o-pcb board     --input examples/eosat1/pdm_board.yaml --out out/
c2o-pcb run       --input <any case>                       # dispatch on the schema line
c2o-pcb width     --current 3.07 --copper "2 oz" --dt "10 K" [--layer internal] [--env air]
c2o-pcb impedance --kind microstrip --w "0.3 mm" --h "0.18 mm" --er 4.3 --t "70 um" --fieldsolve
c2o-pcb via       --hole "0.3 mm" --length "1.6 mm" --current 0.694 --drop "5 mV"
c2o-pcb fab       --pcb board.kicad_pcb --out fab/         # Gerber, Excellon, placement CSV
c2o-pcb check-board --pcb routed.kicad_pcb --input examples/eosat1/pdm_traces.yaml
c2o-pcb tools                                              # external programs found
c2o-pcb validate  [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, the case's KiCad and BOM files, and appends rows to `DIR/NUMBERS.md`),
`--plot`. Exit status 1 when a check fails: a derating limit, a power allocation, a trip
margin, a voltage drop, a temperature rise, a junction limit, a closed form and the field
solver disagreeing, a connectivity error, or a routed track narrower than its net class.

### Case files

| Schema | Keys |
|---|---|
| `c2o.pcb.stackup/1` | `name`, `finish`, `layers [{name, type copper/prepreg/core/mask, thickness, role signal/plane/mixed, er, tan_d, k, material, copper_fill, net}]` top to bottom, `controlled [{name, layer, target, pair, spacing}]`, `checks {max_thickness, symmetric, agreement_pct, pair_agreement_pct}`, `fieldsolve` |
| `c2o.pcb.powertree/1` | `source {net, min, nom, max}`, `elements [{name, type load/series/buck/ldo, from, to, power, current, model constant_power/constant_current/resistive, v_rated, on_above, trip, r, v_out, efficiency, iq, i_rating}]`, `budget {input_power, at}`, `checks {min_trip_ratio, max_current_ratio}` |
| `c2o.pcb.traces/1` | `stackup`, `powertree`, `dt`, `environment vacuum/air`, `ambient`, `min_width`, `rho_factor`, `via {hole, plating, diameter}`, `nets [{net, layer, length, current, class, clearance, max_drop, min_width}]`, `board` (a routed `.kicad_pcb` to check) |
| `c2o.pcb.derating/1` | `standards`, `policy`, `rating_series`, `parts [{ref, part, family, temperature / temperature_case / temperature_ambient, ratings {voltage, vds, vgs, supply, input_cm, id, output_current, current, power, tjmax}, applied {...}}]` |
| `c2o.pcb.thermal/1` | `stackup` or `g_s`, `board {length, width, clamped, edge_temperature}`, `emissivity`, `uniform_power`, `cell`, `parts [{name, power, x, y, size, theta_jc, theta_cb, theta_interface, via_field {n, hole, plating, pad, fill_k, target, board_thickness}, tjmax, family, standard, tj_limit}]` |
| `c2o.pcb.board/1` | `name`, `parts [{ref, value, footprint, part, mfr, dcl, fields, pins {number: net or NC}}]` (an entry with `for_each` is a template), `single_node_ok`, `powertree`, `dcl` |

Any value may come from the EOSAT-1 configuration: `{eosat1: "simulation.yaml:eps.bus_protection.ov_v"}`;
add `unit:` when the key has no unit suffix (`{eosat1: "simulation.yaml:eps.load_shed.levels_v.prop", unit: V}`).
The derating rules are data (`src/c2o_pcb/data/derating_*.yaml`) with clause and status per
family; the Brooks-Adam coefficients are data (`data/brooks_adam_2015.yaml`). The code holds no
derating factor and no fit coefficient.

## EOSAT-1 examples (`examples/eosat1/`)

The worked example is the power distribution module PDM-A of books/D4 Ch. 9 (nine lines,
LM5069 hot-swap, CSD19534Q5A pass MOSFET, TPS2663 eFuses, INA901-SP monitors), with the OBC
board of books/S6 Ch. 13 as the second board.

| Case | Result |
|---|---|
| `pdm_powertree.yaml` | 73.6 / 77.2 / 81.8 W input at 24.0 / 28.8 / 34.0 V; all-on input 3.07 A at 24.0 V; worst line currents reproduce D4 Table 10.2; smallest trip ratio 1.49 (prop) |
| `pdm_stackup.yaml` | 6 layers, 1.610 mm, symmetric; CAN pair 120 ohm on L1: 0.161 mm by IPC-2141, 0.148 mm by the field solver; 50 ohm microstrip 0.301 mm |
| `pdm_traces.yaml` | input path 1.463 mm on 2 oz (vacuum, 10 K); line outputs governed by the 50 mV drop or the 0.15 mm minimum, never by heating; KiCad project, rules and coupon written; `--fab` plots it |
| `pdm_derating.yaml` | every PDM part within EEE-INST-002 and ECSS at 34.0 V and +60 degC (capacitor 0.54, INA901-SP 0.523, TPS2663 0.567) |
| `pdm_monitor_alternatives.yaml` | D4 Table 10.1: INA226-Q1 fails at 0.944 (exits 1 on purpose) |
| `pdm_board.yaml` | 74 parts, 60 nets, no connectivity errors; KiCad netlist and BOM; 73 of the 90 DCL parts placed |
| `obc_stackup.yaml` | S6 Figure 13.3: 1.381 mm; SDRAM 50 ohm offset stripline on L3 0.135 mm; not symmetric (exits 1 on purpose, finding F-PCB-3) |
| `obc_powertree.yaml`, `obc_powertree_buck.yaml` | S6 WE13.2: 3.46 W with an LDO core (over the 3 W allocation, exits 1), 2.49 W with a buck |
| `obc_thermal.yaml` | GR712RC Tj 88.6 degC at +70 degC rails, of which 7.8 K is board spreading; 6 vias of 0.3 mm already give the 8 K/W of S6 E10-c |

### Findings for the volumes

* **F-PCB-1 (D4 Ch. 9).** The 3.21 A all-on input at 24.0 V treats the two heaters as constant
  power. With the heaters resistive (D4's own assumption A10-3) and the series drops, the input
  is 3.07 A. D4's figure is conservative; no action beyond a note.
* **F-PCB-2 (D4 Ch. 9 DCL).** The PDM DCL has no low-voltage supply for the nine INA901-SP
  monitors and the U18 interface, and no current-sense resistor for the LM5069. The board file
  adds U19 as `[ASSUMPTION A-PCB-4]`. 23 of the 40 declared resistors have a function so far.
* **F-PCB-3 (S6 Ch. 13).** Figure 13.3 is not symmetric about its centre (L2 35 um against L7
  70 um), though §13.4.1 says it is. Make L2 70 um, or put the heavy plane pair in the centre.
* **F-PCB-4 (S6 E10-c).** The through-board part of theta_cb needs only 6 vias of 0.3 mm for
  8 K/W; with 100 vias it is 1.2 K/W and the body-to-pad interface dominates. The board's own
  spreading to the rails adds 7.8 K that the S6 network does not show separately.
* **F-PCB-5 (all board designs).** In vacuum the input path needs 1.46 mm of 2 oz copper for a
  10 K rise; the IPC-2221 air chart gives 0.70 mm, half of it. Use the vacuum data.
* **F-PCB-6.** The IPC-2141 pair formulas differ from the field solver by 3 to 4 % on both
  boards; the tool reports the field-solver width.

## External programs

| Program | Licence | How it is used | Tested here |
|---|---|---|---|
| KiCad `kicad-cli` | GPL-3.0 | external program through `c2o_core.external`: `pcb export gerbers/drill/pos` (KiCad >= 7), `pcb drc` and `sch erc` (KiCad >= 8) | 7.0.11 (Ubuntu 24.04 package); DRC/ERC tests skip below KiCad 8 |
| SKiDL | MIT | optional in-process second netlist route | 2.0.1 |
| KiBot | GPL-3.0 (PyPI 1.9.1) | not used; may drive KiCad outputs as an external program in P2 | - |
| InteractiveHtmlBom | MIT | not used in P1; needs KiCad's `pcbnew` module, so it would run as an external program | - |
| gerbonara, pcb-tools | Apache-2.0 | not needed: the tool's own minimal reader covers what the tests check | - |
| kicad-skip | LGPL-2.1+ | not used (R1 mentions it; LGPL would be an optional extra only) | - |

The tests skip cleanly when `kicad-cli` or SKiDL is absent.

## Licence boundary

No module imports `sim/` code, KiCad's `pcbnew` module, KiBot or kicad-skip (a test checks).
KiCad runs only as `kicad-cli` through `c2o_core.external.run_external`. EOSAT-1 values are read
through `c2o_core.eosat1` as data. The tests run the D4 analysis script `ch10_derating.py` as a
separate process and read the D4 DCL file; they write nothing into `books/`.

## Validation

`VALIDATION.md` is the output of `c2o-pcb validate --report md --write VALIDATION.md`
(a test checks that sections 1 to 4 are current): 16 benchmark cases, the method status table,
13 independent-route checks and the EOSAT-1 results.

## Additions of 15 December 2026

* **Serial buses on a board case.** `c2o.pcb.board/1` accepts `buses: [{name, type, nets: {role:
  net}}]` with the types of `data/bus_types.yaml` (`i2c`, `uart`, `spi`, `can`, `rs422`). The board
  check reports a role with no net, a net that is not on the board and a bus net with one node.
  EOSAT-1's PDM board declares no bus and is unchanged.
* **GenCube stack (optional).** `c2o-pcb stack --mission <gencube mission file>` prints the core
  pins, pin current and rail ranges of the mission's backbone profile, each board's public stack
  pin table with the pins that differ from the backbone, its ports and what is still to upload,
  and GenCube's stack conflict check. A rail the profile has not set is an open row. The command
  needs `gencube.core`; without it it says how to install it, and every other command runs as
  before.

## Not yet built

* Schematic generation (`.kicad_sch`) with real symbols, and footprint and symbol libraries
  for the EOSAT-1 parts; so no KiCad ERC on a schematic yet (the netlist checks stand in).
* Placement and routing: the tool writes a test coupon, not the PDM layout. `check-board`
  checks a routed board once one exists.
* KiCad DRC and ERC runs need KiCad 8 or later; only KiCad 7.0.11 was available here, so those
  paths are written but untested.
* Solder mask in the impedance; frequency-dependent loss (conductor roughness, tan d);
  crosstalk; return-path and plane-split checks; length matching of the SDRAM bus.
* IPC-2152 itself (charts are copyright IPC; the Brooks-Adam fits stand in); a confirmed source
  for the vacuum coefficients; a heat-balance model of a trace as a second route.
* Copper spreading has no open benchmark (engineering estimate); no radiation between boards,
  no wedge-lock contact resistance, no transient.
* Through-hole fatigue (IPC-2221 aspect ratio, plating), creepage and clearance tables by
  voltage (IPC-2221 Table 6-1, ECSS-Q-ST-70-12C), conformal coating and ESD/charging checks
  (NASA-HDBK-4002B floating copper).
* Derating families beyond those D4 read: diodes, inductors, connectors, relays, crystals,
  PEM-specific rules; worst-case analysis (D4 10.4) is not here.
* Interactive HTML BOM, pick-and-place panelisation, IPC-2581 or ODB++ output.
* Import of the SpaceCDF harness and interface model to seed the netlist (R1 X2).
* `--help` text and argparse messages are English only; all case output is in both languages.
