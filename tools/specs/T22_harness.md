# T22 `harness`: spacecraft wire harness, electrical ICD, derating and AIT harness tests

Written 2026-12-04 in the form of a `tools/TOOL_MAP.md` §3 entry. Built at P1 scope in
`tools/harness/` (README, VALIDATION.md). Status letters as in TOOL_MAP §6: **V** = read and
confirmed on 2026-12-04, **C** = to confirm.

- **Volumes and chapters.** Owner S3 (Ch. 10 distribution, protection, harness, grounding and
  bonding). Also D4 (Ch. 10 derating, Ch. 13 workmanship and wire derating), V1 (Ch. 8 harness
  checks, safe-to-mate, bonding and isolation; Ch. 14 test reports), S6 (Ch. 6 buses and
  interfaces), S8 (Ch. 12 RF feeds, Ch. 13 EMC), S1 (harness routing, tie-downs, later), D1
  (Ch. 8 harness mass allocation).
- **Purpose.** Carry the spacecraft from the SpaceCDF concept (where the harness is a mass
  fraction) to a harness that can be built and tested: an electrical ICD built from EOSAT-1's
  units and buses, pin allocation per connector, routing and lengths on a simple 3D placement,
  gauge selection with voltage drop and current derating, mass roll-up, grounding and shielding
  rules, a WireViz drawing and a pin-to-pin wiring list, and the continuity, isolation and
  dielectric tables that T16 `ait_kit` runs at AIT.

## Inputs

* `sim/configs/eosat1/` read through `c2o_core.eosat1`: `eps.yaml` (`power_lines`, line powers,
  battery voltages), `simulation.yaml` (`eps.line_power_w`, `eps.overcurrent.thresholds_a`,
  `eps.load_shed.levels_v`, `eps.bus_protection.ov_v`), `aocs.yaml` (`control.modes` powers,
  dry mass), `ttc.yaml` (`sband_antennas`, `beacon`), `geometry.yaml` (bus size, payload, star
  trackers, antennas, thruster positions). The line-to-key map is data
  (`src/c2o_harness/data/eosat1_map.yaml`).
* Case files, versioned, unknown keys refused, quantities with units:
  * `c2o.harness.case/1`: `eosat1 {power_lines, pdm_unit, current_model s3|d4, aocs_power
    line|max_mode, line_units, rf {sband_unit, uhf_unit, loss_allocation}}`; `units [{id, name,
    position_m | geometry: <id>, connectors [{id, family, contacts|auto, classes
    [power|signal|rf], offset_m}], ground_tie, return_isolated, bonded, antenna, source}]`;
    `nets [{id, type power|heater|hpc|can|rs422|tsm|bsm|bdm|asm|rf, from, to | bus [units],
    power | current, voltage {min, nom, max}, trip, shielded, twisted, drop_allocation,
    loss_allocation, max_length, source}]`; `routing {nodes, edges, service_loop, growth}`;
    `rules {standard msfc|ecss, wire_rating_c, max_awg, awg_candidates, harness_temp, lab_temp,
    drop_allocation, spare_fraction, contact_standard, size_to_trip, shield_termination,
    dwv_mode, awg_diameter astm|formula, ...}`; `checks`; `expected`.
  * `c2o.harness.lines/1`: the PDM lines alone with given lengths (S3 Table 10.2, D4 Table 13.4
    style): `lines: eosat1 | [...]`, `current_model`, `lengths | length`, `awg`, `harness_temp`,
    `drop_allocation`, `bundle {n, awg, standard, ratings_c}`, `expected`.
* Data files with clause, URL, date and status: `derating.yaml` (copper, MSFC-STD-3012A,
  ECSS-Q-ST-30-11C Rev.2), `tests.yaml` (NASA-STD-8739.4A, V1-X19), `signals.yaml`
  (ECSS-E-ST-50-14C wiring rules per interface), `parts.yaml` (connector families, wire and
  cable constructions).

## Outputs

ICD table (nets, ends, class, worst-case current, trip, contacts per role, twist, shield,
source); connector table (family, size, used, spare, keep-out); pin allocation; pin-to-pin
wiring list (Markdown, CSV); per-net gauge with the criterion that set it, length, current,
derated current, bundle N, drop against allocation, loss, RF feed loss; bundle count per trunk
edge; mass roll-up; checks and findings; AIT test table `c2o.harness.ait_tests/1` (YAML and
Markdown) for T16; WireViz YAML and, with WireViz installed, SVG/PNG drawing and BOM;
`NUMBERS.md` rows; a 3D routing figure; `VALIDATION.md` from `c2o-harness validate --document`.
Exit status 1 when a check fails.

## Methods

* **Conductor.** AWG diameter $d_n = 0.127\,\mathrm{mm}\times 92^{(36-n)/39}$ rounded to 0.1 mil
  (ASTM B258 as NIST HB100 tabulates; unrounded on request, as the books compute),
  $R' = \rho_{20}[1+\alpha_{20}(T-20)]/A$ with $\rho_{20}$ = 1.7241e-8 Ω m, $\alpha_{20}$ = 0.00393 /K;
  conductor mass $\rho_{Cu} A$ (8890 kg/m³) times a stranding factor.
* **Worst-case current.** S3: $I = P/V_{min}$. D4: electronic loads $P/V_{shed}$ (24.0 V if
  never shed), heaters $V_{OV}/R$ with $R = V_{nom}^2/P$; trip ratio to $P/28$ V.
* **Wire derating.** MSFC-STD-3012A App. A: $I_{BW} = I_{SW}\,(29-N)/28$ for N < 15, $0.5\,I_{SW}$
  above, with 0.65 (150 °C) and 0.45 (135 °C) wire factors. ECSS-Q-ST-30-11C Rev.2 6.32.4b:
  $I_{SW}^2 R_{20}[1+C_t(T_w - T_{ref})] = \varepsilon\sigma\pi D (T_w^4 - T_{env}^4)$ with the wire
  surface 50 K below its rating, then K (Table 6-41, next larger listed count) and L
  (Table 6-42). N is the routed bundle count of the densest trunk edge a wire uses.
* **Gauge.** Thinnest candidate no thinner than the class minimum that meets the derated current
  and the round-trip drop allocation (optionally the trip level). Drop $\sum I R' L$ over supply
  and return at the hot case.
* **Protection.** Trip ≤ derated wire current (D4 rule); contact current ≤ 50 % of rating (ECSS
  Table 6-10) or the lesser of wire derating and rating (MSFC); contact voltage ≤ 25 % DWV;
  wire voltage ≤ 50 % rating (ECSS) or DWV ≥ 2 × application voltage (MSFC).
* **Pin allocation.** Greedy on the contact adjacency graph of the insert: power first (largest
  current), fewest new keep-outs then nearest to the line's other contact; ECSS 6.11.3a
  separation (no supply touches a return; contacts touching both stay unassigned); pairs on
  touching contacts; paralleled contacts when $I > I_{contact}$; spare fraction; smallest size
  of the family that fits.
* **Routing.** Trunk graph, Manhattan breakout to the nearest node, Dijkstra, two service loops,
  growth allowance, twist take-up.
* **Interface rules.** ECSS-E-ST-50-14C wiring per interface (twisted, shielded, shields both
  ends, $C_{cc}$ ≤ 1 nF, $C_{cs}$ ≤ 2 nF with per-metre capacitance), RS-422 ≤ 16 m, CAN bus
  length against the S6 bit-timing limit, coax loss $\alpha L + \sum$ connector losses.
* **Grounding.** One single-point ground (S3 hybrid scheme), all other units with isolated
  returns, dedicated return per power net; shield termination of the project rule compared
  with ECSS-E-ST-50-14C.
* **AIT tables.** NASA-STD-8739.4A 18.3: continuity limit $R'(T_{lab})L + R_{c,a} + R_{c,b}$;
  DWV at the least of 1500 V dc (or 1050 V rms) and every datasheet DWV in the item's path
  (ac rms × √2 for a dc test, flagged), ≥ 5 s, ≥ 500 V/s, ≤ 1 mA; IR at 500 V dc, > 100 MΩ;
  order continuity, DWV, IR; V1-X19 bonds ≤ 10 mΩ and isolation ≥ 1 MΩ at ≤ 50 V.
* **Mass.** Conductor + insulation annulus (to the ECSS Table C-1 minimum diameter) + shields
  + coax + connectors + ties and sleeving (fraction); labelled engineering estimate.

## Open tools: survey and use

| Tool | Licence (checked 2026-12-04) | What it does | Use in T22 |
|---|---|---|---|
| WireViz 0.4.1 | GPL-3.0 (V, GitHub wireviz/WireViz; PyPI metadata "GPLv3") | YAML → Graphviz harness diagram, BOM (TSV), HTML | P1: the tool writes WireViz YAML; WireViz runs as an external program through `c2o_core.external` when installed; its BOM is the second route for routed lengths. Tested here with WireViz 0.4.1, Graphviz 2.43; tests skip without it |
| Graphviz | EPL-1.0 | layout engine called by WireViz | system package, never called directly |
| KiCad 9 (`kicad-cli`) | GPL-3.0 (C) | schematic capture; a harness can be drawn as a schematic with connector symbols, netlist export | P2: export the ICD as a KiCad schematic/netlist and import a KiCad netlist, by files only |
| FreeCAD Cables workbench 0.3.7 (17 Aug 2026) | LGPL-3.0 (V, GitHub sargo-devel/Cables); presets CC BY 4.0 | 3D cable routing with WireFlex objects attached to parts, lengths update with the model | P3: route on the STEP model from SpaceCDF/CadQuery instead of the trunk graph; exchange files only |
| ECSS-E-ST-50-14C (31 July 2008) | open standard (V, ecss.nl PDF) | spacecraft discrete interfaces: ASM, TSM, BDM, BSM, HPC, LPC, serial digital; wiring type, shields, capacitance | net types and wiring rules in `data/signals.yaml` |

## Validation benchmarks (P1, all passing; VALIDATION.md)

* NIST Handbook 100, *Copper Wire Tables* (1966), Tables 11 and 12: resistance of AWG 20-28 at
  20, 75 and 100 °C, mass of AWG 24-28 (V).
* ECSS-Q-ST-30-11C Rev.2 Annex C Tables C-3 and C-4: all 17 single-wire currents (copper 28-12
  AWG at 70 °C / 150 °C, aluminium 22-8 AWG at 70 °C / 100 °C), which also confirm the
  rebuilt 6.32.4b formula (the printed formula is an image) (V).
* MSFC-STD-3012A App. A: bundle rule at N = 10, 15, 18 with the 150 °C factor (V).
* Consistency: books/S3 Table 10.2 and N10.1/N10.10/N10.11; books/D4 Tables 13.2 and 13.4;
  books/V1 C8.7 and C8.8.
* Independent routes in the tests: NIST printed diameters; heat-balance bisection; Micro-D
  insert geometry against the index adjacency; random allocations checked geometrically;
  brute-force shortest paths; the S3 and D4 analysis scripts imported read-only; WireViz BOM;
  conductor counts from the net list; SpaceCDF `heritage_mass.py` read with `ast`.
* Engineering estimate (no published benchmark): mass roll-up (insulation, shields, coax,
  connectors, ties), cable capacitance per metre.
* Not used: EEE-INST-002 Table 4 W1 (C: copy could not be downloaded 2026-12-04).

## EOSAT-1 examples (`tools/harness/examples/eosat1/`)

* `eosat1_harness.yaml`: 15 units, 26 nets (9 PDM lines, 3 RF feeds, dual CAN over 7 nodes,
  4 RS-422 links, 3 secondary 5 V feeds, battery thermistor, 2 burn wires, 2 deploy switches),
  22 connectors, 69 conductors, 19 shields, 20.85 m of conductor, largest bundle N = 29, mass
  0.154 kg (estimate), worst drop 34 % of allocation, 88/88/88 continuity/DWV/IR rows and 16/15
  bond/isolation rows. Exits 1 on purpose: payload (2.5 A) and OBC (2.0 A) trips above the
  1.53 A derated current (D4-DR-13 with routed N); nadir S-band feed 0.75 dB against 0.5 dB.
* `s3_we10_2_drop.yaml`: S3 Table 10.2 exactly (e.g. propulsion AWG 28 drop 115.0 mV, total loss
  0.154 / 0.245 W).
* `d4_pdm_bundle.yaml`: D4 Tables 13.2 and 13.4 exactly (cooler 0.540 A, payload trip/I28 12.73,
  24 AWG N = 18: 2.35 / 1.53 A).

### Extensions the example proposes (for S3 to adopt or replace)

| Id | Value | Why |
|---|---|---|
| H-01 | Unit placement: battery, PDM, OBC, transceiver stacked at y = −0.06 m, z = 0.03-0.12 m; ADCS and GPS at y = +0.06 m; wing roots at the ±Y face centres; connectors 0.03 m towards +X | `geometry.yaml` places only the payload, star trackers, antennas and thruster |
| H-02 | Trunk: raceway at x = +0.035 m, y = 0 along Z from −0.17 to +0.17 m, branch to the propulsion module; 0.03 m service loop each end, 10 % growth | no harness route exists in the configuration |
| H-03 | Dual CAN daisy chain PL-PROP-PDM-ADCS-OBC-GPS-TTC; RS-422 OBC-payload (2 links, S6 E6) and ADCS-star trackers | S6 E6 names the buses, not the topology |
| H-04 | 5 V secondary feeds from the ADCS module: star trackers 0.8 W each, GPS 1.0 W | the 12 W AOCS line feeds the whole suite |
| H-05 | Battery thermistor (TSM) to the OBC; burn wires 1.0 A (HPC) and deploy switches (BSM) per wing | D4 X8 names the burn-wire switch; currents not configured |

## Scope

* **P1 (built).** Everything above for point-to-point and daisy-chained harnesses on a trunk
  graph; MSFC and ECSS wire derating; Micro-D, D-sub, SMA, MMCX; WireViz route; AIT tables;
  EOSAT-1 examples; en/fr.
* **P2.** KiCad schematic/netlist exchange; `ait_kit` reader and as-run template for
  `c2o.harness.ait_tests/1`; fuse/LCL and inrush coordination curves (S3 Fig. 10.2); array,
  SADA and battery-feed harness; bundle diameter, bend radius and tie-down spacing; connector
  keying and mis-mate check (ECSS 6.11.3c); EEE-INST-002 W1 once read.
* **P3.** FreeCAD Cables 3D routing on the STEP model; harness thermal model per ECSS 6.32.6
  with T6; EMC coupling estimates between bundles (S8 Ch. 13).

## What `sim/` and `c2o_core` would need

* `c2o_core.units`: milliohm, kilohm, megohm, gigohm, millivolt, kilovolt, V dc/V rms forms,
  pF, nF, pF/m, dB/m (T22 parses them locally in `qty.py` until then).
* `sim/configs/eosat1/geometry.yaml`: positions of the PDM, battery, OBC, transceiver, ADCS
  and GPS, the wing hinge points and a harness route (H-01, H-02); a connector list per unit.
* `sim/configs/eosat1`: the CAN topology and bit rate (S6 E6), burn-wire currents, and the
  power returns' grounding (single-point ground location); `obc` and `ttc_rx` trips are
  configured but not enforced by `eps_basic.py` (D4-DR-04).
* `simulation.yaml eps.line_power_w.aocs_wheels` (12 W) below the FINE_POINT 15 W of
  `aocs.yaml` (finding H-F2).

## Effort / priority

M / P2 (P1 core built 2026-12-04, about 3 400 lines with tests and data).
