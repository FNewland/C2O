# T21 `pcb`: printed circuit board design for spacecraft electronics

Written 2026-12-04 in the form of a `tools/TOOL_MAP.md` §3 entry. Built at P1 scope in
`tools/pcb/` (README, VALIDATION.md). Status letters as in TOOL_MAP §6: **V** = read and
confirmed on 2026-12-04, **C** = to confirm.

- **Volumes and chapters.** Owner S6 (Ch. 13 board design: power tree, derating of the OBC power
  path, junction temperatures, stack-up, design rules; Ch. 14 test and handover). Also D4 (Ch. 9
  EEE parts and the PDM declared components list, Ch. 10 derating and part stress analysis),
  S3 (Ch. 10 power distribution: the PDM board), V1 (board inspection and the inputs of unit
  tests), P1 and S8 (payload and transponder boards, later), D1 (the concept's unit list).
- **Purpose.** Take a subsystem's electrical design (units, rails, loads, parts list) to a board
  that a qualified PCB supplier can build: a stack-up with controlled impedance, trace widths
  that carry each net's worst-case current in vacuum within a drop allocation, a rail budget,
  derated parts, hot parts below their junction limits, a KiCad netlist and BOM, KiCad design
  rules that hold the widths during layout, and Gerber, drill and placement files produced by
  KiCad itself. Boundary: the harness beyond the board connector belongs to T22 `harness`; the
  unit thermal model to T6 `thermnet`; reliability prediction and FMECA to T13
  `dependability`; the product structure and procurement to T25 `mfg` (which reads this tool's
  BOM CSV); FPGA content to T17.

## Inputs

* `sim/configs/eosat1/` through `c2o_core.eosat1`, by reference in a case file: battery range
  and nominal (`eps.yaml battery.soc_0_v`, `voltage_nom`), the 34.0 V over-voltage flag
  (`simulation.yaml eps.bus_protection.ov_v`), unit and line powers (`eps.yaml *_power_w`,
  `simulation.yaml eps.line_power_w`), shed levels (`eps.load_shed.levels_v`), trips
  (`eps.overcurrent.thresholds_a`), unit temperature limits (`tcs.yaml
  event_thresholds.temperature_alarm`).
* Books data read as files: the D4 PDM declared components list
  (`books/D4-.../analysis/data/ch09_pdm_dcl.yaml`), the S6 Ch. 13 stack-up and power-tree values
  (copied into the example cases with their source).
* Case files, versioned, unknown keys refused, every dimensioned value a string with units
  (`"2 oz"`, `"10 mil"`, `"0.18 mm"`, `"34.0 V"`, `"20 mohm"`, `"60 degC"`, `"10 K"`, `"8 K/W"`):

| Schema | Keys |
|---|---|
| `c2o.pcb.stackup/1` | `name`, `finish`, `layers [{name, type copper/prepreg/core/mask, thickness, role signal/plane/mixed, er, tan_d, k, material, copper_fill, net}]` top to bottom; `controlled [{name, layer, target, pair, spacing}]`; `checks {max_thickness, symmetric, agreement_pct, pair_agreement_pct}`; `fieldsolve` |
| `c2o.pcb.powertree/1` | `source {net, min, nom, max}`; `elements [{name, type load/series/buck/ldo, from, to, power, current, model constant_power/constant_current/resistive, v_rated, on_above, trip, r, v_out, efficiency, iq, i_rating, note}]`; `budget {input_power, at}`; `checks {min_trip_ratio, max_current_ratio}` |
| `c2o.pcb.traces/1` | `stackup`, `powertree`, `dt`, `environment vacuum/air`, `ambient`, `min_width`, `rho_factor`, `via {hole, plating, diameter}`, `nets [{net, layer, length, current, class, clearance, max_drop, min_width}]`, `board` (routed `.kicad_pcb` to check) |
| `c2o.pcb.derating/1` | `standards [eee-inst-002, ecss or a file]`, `policy`, `rating_series`, `parts [{ref, part, family, temperature / temperature_case / temperature_ambient, ratings {...}, applied {...}}]` |
| `c2o.pcb.thermal/1` | `stackup` or `g_s`, `board {length, width, clamped, edge_temperature}`, `emissivity`, `uniform_power`, `cell`, `parts [{name, power, x, y, size, theta_jc, theta_cb, theta_interface, via_field {n, hole, plating, pad, fill_k, target, board_thickness}, tjmax, family, standard, tj_limit}]` |
| `c2o.pcb.board/1` | `name`, `parts [{ref, value, footprint, part, mfr, dcl, fields, pins {number: net or NC}}]` (`for_each` templates), `single_node_ok`, `powertree`, `dcl` |

* Data files with clause and status per row: `derating_eee_inst_002.yaml` and
  `derating_ecss_q_st_30_11c_rev2.yaml` (the families D4 Ch. 10 read: ceramic and solid
  tantalum capacitors, chip resistors, power MOSFETs, digital and linear ICs), and
  `brooks_adam_2015.yaml` (the published fit coefficients).

## Outputs

Stack-up table, thickness, symmetry, reference planes per layer, in-plane conductance; width,
Z0, er_eff and delay per controlled-impedance class with the field-solver value beside it;
rail currents and losses at three source voltages, design current per net, worst current and
trip ratio per load, budget margin; width per net by IPC-2221, by the Brooks-Adam fits, by the
drop allocation and by the minimum track, the governing criterion, drop, loss and temperature
rise at the chosen width, vias for a 5 mV drop; part stress table against both standards;
board rise, via-field resistance, junction temperature and margin per hot part, and a
temperature map; KiCad netlist (version E), BOM CSV, `.kicad_pro` with net classes,
`.kicad_dru` minimum-width rules, a coupon `.kicad_pcb`, Gerber/Excellon/placement files with a
SHA-256 manifest through `kicad-cli`; findings on a routed board; `NUMBERS.md` rows (kind
`estimated` for methods without a benchmark); `VALIDATION.md` from `c2o-pcb validate`. Exit
status 1 when a check fails. Text in English and French (`--lang fr`).

## Methods

* **Copper.** IACS resistivity $\rho = 1.7241\times10^{-8}[1 + 0.00393(T-20)]$ Ω m (NBS HB100);
  trace $R=\rho L/(wt)$; via barrel $A = \pi t(d+t)$ for a finished hole $d$ (KiCad's drill
  field, S6 problem 13.3); vias for a drop $n = \lceil I R_v/\Delta V\rceil$; skin depth.
* **Trace current.** IPC-2221 chart fit $I = k\,\Delta T^{0.44}A^{0.725}$ (A in mil², k = 0.048
  external, 0.024 internal). Brooks-Adam (2015) fits to the IPC-2152 data
  $\Delta T = K I^a W^b Th^c$ (mil): external all weights (Eq. 3-2), internal and vacuum by copper
  weight (Table 3-1, App. 6); between tabulated weights both neighbours and the hotter kept.
  Required width = largest of IPC-2221, Brooks-Adam (vacuum by default), the drop allocation
  $w = \rho(T_{amb}+\Delta T) L I/(t\,\Delta V)$ and the minimum track.
* **Impedance.** Microstrip: Hammerstad and Jensen (1980) with their thickness correction;
  IPC-2141 printed beside it. Stripline: Cohn's exact $Z_0 = 30\pi/\sqrt{\varepsilon_r}\,K(k)/K(k')$,
  $k=\mathrm{sech}(\pi w/2b)$, for $t=0$; Wheeler (1978) for $t>0$; offset stripline as the two
  symmetric halves in parallel. Pairs: IPC-2141 approximations, corrected by the field solver.
  Width for a target by root finding.
* **Field solver (independent route).** 2-D finite volumes on a graded rectilinear grid with
  lines on every interface and strip edge; capacitance from the field energy with and without
  dielectric; $Z_0 = 1/(c\sqrt{C C_{air}})$; three resolutions and Richardson extrapolation.
* **Power tree.** Fixed-point solution of the tree (constant-power loads, series resistances,
  buck $P_{in}=P_{out}/\eta$, LDO $I_{in} = I_{out}+I_q$); design current per net = the larger
  of the sum of each load's own worst case (constant power at its shed level, resistive at the
  maximum voltage; D4 Table 10.2) and the all-on current at either end of the source range.
* **Derating.** Load ratio $S$ = applied/rating against the allowed ratio of the family at the
  part temperature (case for ECSS, ambient for EEE-INST-002, piecewise-linear curves), junction
  limit $\min(T_{abs}, T_{j\max}-40, f\,T_{j\max})$; project policy decides pass/fail (EOSAT-1:
  EEE-INST-002, ECSS shown beside it, D4 10.2.3); minimum rating and next preferred value.
* **Copper spreading.** Board plate equation $\nabla\cdot(G_s\nabla T) - h(T-T_s) + q = 0$ with
  $G_s = \sum k_i t_i$ (copper weighted by fill), clamped card edges, rectangular sources, by
  finite volumes; closed forms for checks (two-edge strip, radial disc $\Delta T = P\ln(r_o/r_s)/(2\pi G_s)$
  plus the inside-source term, radial fin with linearised radiation); via field
  $R = 1/(n/R_v + k_z A/L)$; $T_j = T_{edge} + \Delta T_{board} + P(\theta_{interface}+\theta_{vias}+\theta_{jc})$
  (the S6 Ch. 13 network with the board term computed).
* **Netlist and BOM.** YAML parts and pins expanded from templates; KiCad netlist written
  directly; connectivity checks (duplicate references, open pins, single-node nets, power-tree
  nets missing from the board); BOM grouped by part, value and footprint; comparison with the
  declared components list by DCL line.
* **KiCad files.** `.kicad_pro` net classes and patterns, `.kicad_dru` minimum-width rules, a
  coupon board with the stack-up and one track and via per class; `check_tracks` reads any
  routed board with an own S-expression reader.

## Open tools: survey and use

| Tool | Licence (checked 2026-12-04) | What it does | Use in T21 |
|---|---|---|---|
| KiCad 7-10 `kicad-cli` | GPL-3.0 (C for the KiCad 10 page; R1 records KiCad 10.0.0 of 20 Mar 2026) | `pcb export gerbers/drill/pos` (7+), `pcb drc`, `sch erc`, `sch export bom/netlist` (8+) | P1: external program through `c2o_core.external` for fabrication files; DRC/ERC wrappers written, need KiCad 8. Tested with 7.0.11 (Ubuntu 24.04 package; adding the KiCad PPA was not allowed here) |
| KiCad file formats | GPL code, documented S-expression formats | `.kicad_pcb`, `.kicad_dru`, `.kicad_pro`, netlist | written and read by the tool's own code (format 20221018, upgraded by KiCad 8-10) |
| SKiDL 2.0.1 | MIT (V, PyPI metadata) | Python netlist description, KiCad netlist output, ERC | P1: optional extra; builds the same netlist as the second route (deps kinparse, kinet2pcb, hierplace MIT; sexpdata BSD) |
| KiBot 1.9.1 | GPL-3.0 (V, PyPI metadata; not AGPL as sometimes stated) | KiCad output automation | not used; P2 option as an external program |
| InteractiveHtmlBom 2.12.0 | MIT (V) | HTML assembly BOM | P2: needs KiCad's `pcbnew` module, so run as an external program |
| gerbonara 1.6.3, pcb-tools 0.1.6 | Apache-2.0 (V) | Gerber/Excellon parsing and rendering | not needed in P1 (own minimal reader); allowed in-process if P2 needs rendering |
| kicad-skip 0.2.5 | LGPL-2.1+ (V) | S-expression editing of KiCad files | not used (LGPL: optional extra only) |
| kicad-python 0.8.0 | MIT (R1) | KiCad IPC API (GUI-bound until KiCad 11) | P3, when headless |
| IPC-2152 (2009) | copyright IPC | trace current charts incl. vacuum | not reproduced; the Brooks-Adam published fits stand in |

## Validation benchmarks (P1, 16 passing; VALIDATION.md)

* NBS Handbook 100 (1966) IACS resistivity: 1 oz sheet resistance (V).
* IPC-2221 chart fit: Advanced Circuits calculator formula and constants; worked case
  50 × 2 mil at 10 K, 3.73 A external and 1.86 A internal (pcb-toolkit 0.2.1 test suite) (V).
* Brooks and Adam, *Trace Currents and Temperatures Revisited* (2015): 2 oz, 100 mil, 10 A,
  "just under 40" °C external and "only 33" °C internal (V). Vacuum and 3 oz coefficients C
  (the paper prints two values).
* Analog Devices MT-094 (2009): 50 Ω microstrip (W 20, H 10, T 1.4 mil, er 4.0) and the
  stripline B = 2-2.2 W rule (V).
* Consistency: S6 problem 13.3 via (1.078 mΩ), S6 WE13.2 board input (3.46 / 2.49 W), D4 Ch. 9
  all-on PDM current (3.21 A), D4 Table 10.2 prop line (0.536 A), D4 H5 capacitor (63 V,
  0.54), D4 10.3.3 ECSS 95 °C rating (65.4 V), D4 Table 10.1 INA226-Q1 (0.944).
* Independent routes in the tests (13): field solver for every impedance, Cohn exact and
  parallel-plate limits, root finding for every inverse, energy balance of the power tree,
  D4 Table 10.2 recomputed from the configuration, the D4 `ch10_derating.py` script run as a
  process, finite volumes against four spreading closed forms, SKiDL netlist, Gerber and
  Excellon read back from `kicad-cli` output, SpaceCDF Phase A power demand as the limiting
  case of the power tree.
* Engineering estimate (no open benchmark found): copper spreading, via fields, IPC-2141 pairs.

## EOSAT-1 examples (`tools/pcb/examples/eosat1/`)

PDM-A of D4 Ch. 9 is the worked board; the OBC board of S6 Ch. 13 is the second.

* `pdm_powertree.yaml`: 9 lines, pass MOSFET, eFuses, shunts; 3.07 A all-on at 24.0 V
  (D4: 3.21 A with heaters as constant power, F-PCB-1); trip ratios as D4 Table 10.2 (prop 1.49).
* `pdm_stackup.yaml`: 6 layers, 1.610 mm, 2 oz outer and bus planes, polyimide; CAN 120 Ω pair.
* `pdm_traces.yaml`: input path 1.463 mm of 2 oz in vacuum for 10 K (IPC-2221 air: 0.70 mm,
  F-PCB-5); line outputs set by the 50 mV drop or the 0.15 mm minimum; KiCad rules and coupon;
  Gerber, drill and placement from `kicad-cli`.
* `pdm_derating.yaml` and `pdm_monitor_alternatives.yaml`: D4 Ch. 10 stresses (capacitor 0.54,
  INA901-SP 0.523; INA226-Q1 0.944 fails).
* `pdm_board.yaml`: 74 parts, 60 nets, KiCad netlist and BOM; 73 of 90 DCL parts placed; a
  housekeeping supply and the hot-swap sense resistor missing from the DCL (F-PCB-2).
* `obc_stackup.yaml`, `obc_powertree*.yaml`, `obc_thermal.yaml`: S6 Figure 13.3 is not
  symmetric (F-PCB-3); 3.46 / 2.49 W; GR712RC Tj 88.6 °C at +70 °C rails with 7.8 K of board
  spreading, 6 vias of 0.3 mm meet the S6 8 K/W (F-PCB-4).

Assumptions the examples add (`[ASSUMPTION A-PCB-n]` in the files): eFuse R_ON 30 mΩ, harness
and contacts 10 mΩ, trip margin rule 1.25, the PDM stack-up, track lengths, 50 mV drop
allocation, 0.15 mm minimum track, PC/104 outline, 2 K/W body-to-pad interface, the U19
housekeeping regulator, illustrative pin numbers and footprints.

## Scope

* **P1 (built).** Everything above: copper, trace current, impedance and field solver, stack-up,
  power tree, derating, copper spreading, netlist/BOM, KiCad project, rules, coupon, fabrication
  export, routed-board width check, CLI, en/fr, 16 benchmarks, EOSAT-1 PDM and OBC cases.
* **P2.** Schematic generation (`.kicad_sch`) with symbol and footprint libraries for the
  EOSAT-1 parts (R1 X2), fed from the SpaceCDF interface model and the T22 ICD; KiCad 8+
  DRC/ERC in CI (Docker image); creepage and clearance by voltage (IPC-2221, ECSS-Q-ST-70-12C
  Rev.1), plated-hole aspect ratio and thermal-cycling rules; solder mask and loss in the
  impedance; length matching; interactive HTML BOM; derating families for diodes, inductors,
  connectors, crystals and PEM rules (shared data with T13 and T22, one file in `c2o_core`).
* **P3.** Heat-balance trace model as a second route for the vacuum widths; transient board
  thermal; crosstalk and return-path checks; IPC-2581 output; KiCad IPC API when headless.

## Needs from other parts of the repository

* `c2o_core`: one shared derating table (T13, T21 and T22 each carry a copy of the D4 rows),
  units `mil`, `oz`, `mV`, `mohm`, `K/W`, `W/m/K` (T21 parses them locally).
* `sim/`: nothing new for P1. P2 would like the PDM line currents and the housekeeping rail in
  `eps.yaml` named per line so a board case can reference them without a map.
* D4: add the housekeeping supply and the LM5069 sense resistor to the PDM DCL (F-PCB-2).
* S6: make Figure 13.3 symmetric or drop the claim (F-PCB-3).

- **Effort / priority.** M / P2 (P1 core built; P2 schematic generation L).
