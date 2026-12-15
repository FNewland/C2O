# c2o_harness validation cases

Written by `c2o-harness validate --document` (c2o_harness 0.1.0) on 2026-12-15 with Python 3.13.18, numpy 2.5.3.

Status column: **V** = source read and confirmed on the date given; **consistency** = agreement with a number a C2O volume already publishes; **closed form** = no external source needed.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| EOSAT-1 PDM lines, books/D4 §13.7: bundle.derated_A_200C | 2.35 | 2.35 | ±0.0005 | pass | consistency with books/D4 Table 13.2 (consistency, 2026-12-04) |
| EOSAT-1 PDM lines, books/D4 §13.7: fpa_cooler.current_A | 0.54 | 0.539568 | ±0.0005 | pass | consistency with books/D4 Table 13.4 (consistency, 2026-12-04) |
| EOSAT-1 PDM lines, books/D4 §13.7: payload.trip_over_ref | 12.73 | 12.7273 | ±0.005 | pass | consistency with books/D4 Table 13.4 (consistency, 2026-12-04) |
| ECSS single-wire current, aluminium AWG 10, 70 C environment, 100 C wire (A) | 17.35 | 17.3579 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (17.3 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 12, 70 C environment, 100 C wire (A) | 12.15 | 12.1044 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (12.1 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 14, 70 C environment, 100 C wire (A) | 8.35 | 8.30929 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (8.3 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 16, 70 C environment, 100 C wire (A) | 6.45 | 6.48392 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (6.4 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 18, 70 C environment, 100 C wire (A) | 4.85 | 4.83461 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (4.8 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 20, 70 C environment, 100 C wire (A) | 3.45 | 3.48511 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (3.4 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 22, 70 C environment, 100 C wire (A) | 2.35 | 2.3122 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (2.3 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, aluminium AWG 8, 70 C environment, 100 C wire (A) | 27.45 | 27.4409 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-4 (27.4 A), parameters of Table C-2 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 12, 70 C environment, 150 C wire (A) | 26.75 | 26.7061 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (26.7 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 14, 70 C environment, 150 C wire (A) | 18.15 | 18.1354 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (18.1 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 16, 70 C environment, 150 C wire (A) | 14.05 | 14.0935 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (14 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 18, 70 C environment, 150 C wire (A) | 10.65 | 10.628 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (10.6 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 20, 70 C environment, 150 C wire (A) | 7.75 | 7.73329 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (7.7 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 22, 70 C environment, 150 C wire (A) | 5.65 | 5.61491 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (5.6 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 24, 70 C environment, 150 C wire (A) | 3.45 | 3.49665 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (3.4 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 26, 70 C environment, 150 C wire (A) | 2.75 | 2.75499 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (2.7 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| ECSS single-wire current, copper AWG 28, 70 C environment, 150 C wire (A) | 1.95 | 1.99466 | ±0.05 | pass | ECSS-Q-ST-30-11C Rev.2 (23 June 2021), Annex C, Table C-3 (1.9 A), parameters of Table C-1 and C.2 (V, 2026-12-04) <https://ecss.nl/wp-content/uploads/2022/07/ECSS-Q-ST-30-11C-Rev.2(23June2021).pdf> |
| MSFC derated current, 22 AWG, N = 10, 200 C wire (A) | 4.41071 | 4.41071 | ±1e-06 | pass | MSFC-STD-3012A (14 February 2012), Appendix A, Wire and Cable, p. 127-128 (V, 2026-12-04) <https://nepp.nasa.gov/files/26094/MSFC-STD-3012A.pdf> |
| MSFC derated current, 24 AWG, N = 18, 150 C wire (A) | 1.5275 | 1.5275 | ±1e-09 | pass | MSFC-STD-3012A (14 February 2012), Appendix A, Wire and Cable, p. 127-128; books/D4 NUMBERS ch. 13 (1.53 A) (V, 2026-12-04) <https://nepp.nasa.gov/files/26094/MSFC-STD-3012A.pdf> |
| MSFC derated current, 26 AWG, N = 15 (boundary of the bundle rule) (A) | 1.7 | 1.7 | ±1e-09 | pass | MSFC-STD-3012A (14 February 2012), Appendix A, Wire and Cable, p. 127-128 (V, 2026-12-04) <https://nepp.nasa.gov/files/26094/MSFC-STD-3012A.pdf> |
| Copper mass, AWG 24 (kg/km) | 1.82 | 1.81992 | ±0.005 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 12 (kilograms per kilometer, AWG 24: 1.82) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper mass, AWG 26 (kg/km) | 1.14 | 1.13882 | ±0.005 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 12 (kilograms per kilometer, AWG 26: 1.14) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper mass, AWG 28 (kg/km) | 0.715 | 0.715155 | ±0.0005 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 12 (kilograms per kilometer, AWG 28: 0.715) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper resistance, AWG 20 at 100 C (ohm/km) | 43.7 | 43.675 | ±0.05 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 11 (ohms per kilometer, AWG 20, 100 C: 43.7) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper resistance, AWG 22 at 20 C (ohm/km) | 53.2 | 53.1574 | ±0.05 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 11 (ohms per kilometer, AWG 22, 20 C: 53.2) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper resistance, AWG 24 at 20 C (ohm/km) | 84.2 | 84.2196 | ±0.05 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 11 (ohms per kilometer, AWG 24, 20 C: 84.2) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper resistance, AWG 24 at 75 C (ohm/km) | 102 | 102.424 | ±0.5 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 11 (ohms per kilometer, AWG 24, 75 C: 102) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper resistance, AWG 26 at 20 C (ohm/km) | 135 | 134.589 | ±0.5 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 11 (ohms per kilometer, AWG 26, 20 C: 135) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Copper resistance, AWG 28 at 20 C (ohm/km) | 214 | 214.321 | ±0.5 | pass | NIST Handbook 100, Copper Wire Tables (1966), Table 11 (ohms per kilometer, AWG 28, 20 C: 214) (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| EOSAT-1 PDM harness, books/S3 WE 10.2: aocs_wheels.trip_over_worst | 1.28 | 1.28 | ±0.005 | pass | consistency with books/S3 NUMBERS N10.1 (consistency, 2026-12-04) |
| EOSAT-1 PDM harness, books/S3 WE 10.2: prop.drop_mV_awg28 | 115 | 114.98 | ±0.05 | pass | consistency with books/S3 Table 10.2, NUMBERS N10.10 (consistency, 2026-12-04) |
| EOSAT-1 PDM harness, books/S3 WE 10.2: total_loss_W_awg26 | 0.154 | 0.154228 | ±0.0005 | pass | consistency with books/S3 NUMBERS N10.11 (consistency, 2026-12-04) |
| EOSAT-1 PDM harness, books/S3 WE 10.2: total_loss_W_awg28 | 0.245 | 0.245232 | ±0.0005 | pass | consistency with books/S3 NUMBERS N10.11 (consistency, 2026-12-04) |
| AWG 24 copper resistance with rho = 1.72e-8 ohm m (ohm/km) | 84 | 84.013 | ±0.05 | pass | consistency with books/V1 NUMBERS C8.7 (84.0 mohm/m) (consistency, 2026-12-04) |
| Round-trip drop, 0.5 m AWG 24 pair, 0.458 A (TX HIGH at 24.0 V) (mV) | 38.5 | 38.4779 | ±0.05 | pass | consistency with books/V1 NUMBERS C8.7 and C8.8 (I R from V1's own 84.0 mohm/m) (consistency, 2026-12-04) |

Notes.
* ECSS-Q-ST-30-11C Rev.2 Tables C-3 and C-4 print the single-wire currents cut (not rounded) to 0.1 A: every one of the 17 computed values lies in [printed, printed + 0.1). The 6.32.4b formula is an image in the PDF; the tool's form was rebuilt from the clause's variable list and these 17 values confirm it.
* NIST tables use the ASTM B258 diameters (rounded to 0.1 mil); the S3, D4 and V1 cases use the unrounded law as the books do (finding H-F5).

## 2. Independent-route checks (tests)

| # | Quantity | Second route | Agreement | Test |
|---|---|---|---|---|
| 1 | Copper resistance and mass, AWG 20-28 | NIST HB100 Tables 11-12 values and printed diameters typed into the test | rel. 4e-3 | `test_harness_wire.py::test_astm_diameter_resistance_and_mass_against_nist_tables` |
| 2 | Unrounded AWG law | books/S3 N10.8 values at 20 C and 60 C | equal to 0.1 mohm/m | `test_harness_wire.py::test_unrounded_law_matches_the_books` |
| 3 | ECSS single-wire current | bisection on the heat balance (separate code) returns the wire temperature | 1e-6 K | `test_harness_wire.py::test_ecss_single_wire_current_is_the_heat_balance_root` |
| 4 | MSFC bundle rule | hand values; both branches equal at N = 15 | exact | `test_harness_wire.py::test_msfc_bundle_rule_by_hand` |
| 5 | Contact adjacency | Micro-D insert geometry (1.27 mm pitch, 1.09 mm rows) built in the test | equal for all 7 sizes | `test_harness_connectors.py::test_index_neighbours_equal_geometric_neighbours` |
| 6 | Pin allocation rules | geometric checker on 12 random request sets; smaller size refused | no violation | `test_harness_connectors.py::test_random_allocations_obey_the_rules` |
| 7 | Shortest trunk path | enumeration of every simple path on random graphs | rel. 1e-12 | `test_harness_routing.py::test_dijkstra_equals_brute_force` |
| 8 | Routed length | L-shaped trunk by hand; straight-line lower bound on 200 random pairs | exact / bound holds | `test_harness_routing.py::test_l_shaped_trunk_by_hand` |
| 9 | S3 Table 10.2 | books/S3 analysis/ch10_harness.py imported read-only | rel. 1e-12 | `test_harness_lines.py::test_s3_example_reproduces_table_10_2` |
| 10 | D4 Table 13.4 and derating | books/D4 analysis/ch13_harness.py imported read-only | rel. 1e-12, same lines over the rating | `test_harness_lines.py::test_d4_example_reproduces_table_13_4` |
| 11 | Conductor count | count from the net list of the case file | equal (73) | `test_harness_case.py::test_conductor_count_from_the_net_list` |
| 12 | Drop and conductor mass | I R' L summed by hand; NIST Table 12 kg/km x length | rel. 1e-12 / 5e-3 | `test_harness_case.py::test_drop_and_conductor_mass_by_hand` |
| 13 | Total routed length | WireViz 0.4.1 BOM (external GPL program): quantity x wire count | within 0.01 m | `test_harness_case.py::test_wireviz_bom_is_a_second_route_for_lengths` |
| 14 | AIT test counts and DWV level | formulas from NASA-STD-8739.4A 18.3 and V1-X19 | exact | `test_harness_case.py::test_ait_tables_counts_levels_and_continuity` |
| 15 | SpaceCDF Phase A | heritage_mass.py MASS_FRACTIONS read with ast: 5 % x 12 kg | 0.60 kg; bottom-up fits inside | `test_harness_case.py::test_spacecdf_phase_a_allocation` |

## 3. EOSAT-1 numbers

| Volume number | Quantity | Value in the volume | Tool | Case |
|---|---|---|---|---|
| S3 N10.10 | Drop, propulsion line, AWG 28 (Table 10.2) | 115.0 mV | 115.0 mV | examples/eosat1/s3_we10_2_drop.yaml |
| S3 N10.11 | Total loss at worst currents, AWG 26 / 28 | 0.154 / 0.245 W | 0.154 / 0.245 W | same |
| S3 N10.1 | Trip / worst current, AOCS and propulsion | 1.28, 1.37 | 1.28, 1.37 | same |
| D4 T13.4 | Worst line current (FPA cooler at 27.8 V) | 0.540 A | 0.540 A | examples/eosat1/d4_pdm_bundle.yaml |
| D4 T13.4 | Trip / I28 payload; trip / worst propulsion | 12.73; 1.49 | 12.73; 1.49 | same |
| D4 T13.2 | 24 AWG, N = 18, 200 / 150 C wire | 2.35 / 1.53 A | 2.35 / 1.53 A | same |
| V1 C8.7 | AWG 24 copper, rho 1.72e-8 | 84.0 mohm/m | 84.0 mohm/m | benchmarks/v1-c8-7-awg24.yaml |
| new | EOSAT-1 harness: units / nets / conductors / shields / connectors | - | 15 / 26 / 73 / 19 / 22 | examples/eosat1/eosat1_harness.yaml |
| new | Total routed conductor length; largest bundle | - | 22.00 m; N = 29 | same |
| new | Harness mass (engineering estimate) | - | 0.158 kg | same |
| new | Worst power drop / allocation | - | 0.34 | same |
| new | Harness test rows: continuity / DWV / IR / bond / isolation | - | 92 / 92 / 92 / 16 / 15 | same |
| new | DWV test level | - | 707 V dc [TO CONFIRM] | same |

## 4. Findings for the volume owners

| Id | Finding | Owner |
|---|---|---|
| H-F1 | books/S3 §10.3.3 places supply and return contacts adjacent to keep the loop small; ECSS-Q-ST-30-11C Rev.2 cl. 6.11.3a asks for at least one unassigned contact between power and return. The tool follows ECSS and keeps the return on the nearest legal contact. | S3 |
| H-F2 | books/D4 Table 13.4 uses 12 W for the AOCS line (simulation.yaml line_power_w); aocs.yaml FINE_POINT draws 15 W, which S3 Table 10.2 uses. At the 26.5 V shed level the worst current is 0.566 A, not 0.453 A; trip/worst falls from 1.77 to 1.41. | D4 |
| H-F3 | books/D4 §13.7.5 computes 24 AWG at 78.4 mohm/m from a 0.22 mm2 section; AWG 24 is 0.205 mm2 (ASTM B258), 84.2 mohm/m (NIST HB100 Table 11). The cooler drop is 45 mV, not 42 mV. | D4 |
| H-F4 | books/V1 C8.8 prints 39 mV; 0.458 A x 84.0 mohm/m x 1.0 m is 38.5 mV. | V1 |
| H-F5 | The books use the unrounded AWG law; NIST HB100 tables use the ASTM B258 diameters rounded to 0.1 mil, up to 0.8 % more resistance (AWG 26: 135 against 133.9 ohm/km). The tool defaults to ASTM B258; the book examples set awg_diameter: formula. | S3, D4, V1 |
| H-F6 | EOSAT-1 harness case: the payload trip (2.5 A) and the OBC trip (2.0 A) are above the 1.53 A derated current of 24 AWG 150 C wire in the routed bundles (N = 25 and 29), confirming D4-DR-13 with routed bundle counts. | D4, S3 |
| H-F7 | EOSAT-1 harness case: the nadir S-band feed runs 0.55 m from a transceiver in the avionics stack to the -Z patch, 0.75 dB against the 0.5 dB of S8 extension E4. The patches are 0.366 m apart, so E10's '< 0.3 m runs' needs the transceiver near the body centre. | S8, S1 |
| H-F8 | books/V1 Table 8.1 terminates shields at one end; ECSS-E-ST-50-14C asks for both ends to structure on ASM, BDM, HPC and LPC wiring (5.2.2.3, 6.1.2.3, 7.1.6, 7.2.4). The tool reports the difference per net; the EOSAT-1 case has no shielded discrete interface. | V1, S8 |
| H-F9 | Bottom-up harness mass 0.15 kg (1.3 % of 12 kg) against the SpaceCDF Phase A heritage allocation 0.60 kg (5 %) and the books/D1 3-7 % range. The bottom-up omits the array, SADA and battery-to-PDM harness and the stack connectors. | D1, SpaceCDF |

## 5. External programs

| Program | Licence | Use | Version found |
|---|---|---|---|
| WireViz | GPL-3.0 | run as an external program on the generated YAML (drawing, BOM) | not installed here |
| Graphviz `dot` | EPL-1.0 | called by WireViz | (system package) |

## 6. Values still to confirm or estimated

| File | Key | Status | Source |
|---|---|---|---|
| derating.yaml | eee_inst_002 | C | The W1 table was not read for this tool (the copy at the cited URL could not be downloaded on 2026-12-04). No value from it is used; select msfc or ecss. |
| parts.yaml | connectors.micro-d.working_voltage_V | C | not given in the specification summary; the 25 % DWV rule alone applies |
| parts.yaml | connectors.micro-d.max_wire_awg | C | typical largest wire for Micro-D crimp contacts; confirm with the contact part number |
| parts.yaml | connectors.micro-d.mass_kg_by_size | estimate | engineering estimate, harness-side plug with backshell |
| parts.yaml | connectors.d-sub.contact_rating_A | C | typical size 20 contact rating; confirm |
| parts.yaml | connectors.d-sub.dwv | C | typical; confirm |
| parts.yaml | connectors.d-sub.ir_min_ohm | C | typical; confirm |
| parts.yaml | connectors.d-sub.contact_resistance_ohm | C | typical; confirm |
| parts.yaml | connectors.d-sub.working_voltage_V | C | not set |
| parts.yaml | connectors.d-sub.max_wire_awg | C | size 20 contact |
| parts.yaml | connectors.d-sub.mass_kg_by_size | estimate | engineering estimate |
| parts.yaml | connectors.sma.contact_rating_A | C | not relevant for RF; placeholder |
| parts.yaml | connectors.sma.dwv | C | typical SMA; confirm |
| parts.yaml | connectors.sma.ir_min_ohm | C | typical; confirm |
| parts.yaml | connectors.sma.contact_resistance_ohm | C | typical; confirm |
| parts.yaml | connectors.sma.working_voltage_V | C | not set |
| parts.yaml | connectors.sma.mass_kg_by_size | estimate | engineering estimate |
| parts.yaml | connectors.mmcx.contact_rating_A | C | placeholder |
| parts.yaml | connectors.mmcx.dwv | C | typical MMCX; confirm |
| parts.yaml | connectors.mmcx.ir_min_ohm | C | typical; confirm |
| parts.yaml | connectors.mmcx.contact_resistance_ohm | C | typical; confirm |
| parts.yaml | connectors.mmcx.working_voltage_V | C | not set |
| parts.yaml | connectors.mmcx.mass_kg_by_size | estimate | engineering estimate |
| parts.yaml | connectors.pc104-header | C |  |
| parts.yaml | connectors.pc104-header.contact_rating_A | C | not entered; see document_to_read |
| parts.yaml | connectors.pc104-header.dwv | C | not entered; see document_to_read |
| parts.yaml | connectors.pc104-header.ir_min_ohm | C | not entered; see document_to_read |
| parts.yaml | connectors.pc104-header.contact_resistance_ohm | C | not entered; see document_to_read |
| parts.yaml | connectors.pc104-header.working_voltage_V | C | not set |
| parts.yaml | connectors.pc104-header.mass_kg_by_size | estimate | not entered |
| parts.yaml | connectors.wire-to-board-1.25 | C |  |
| parts.yaml | connectors.wire-to-board-1.25.contact_rating_A | C | not entered; see document_to_read |
| parts.yaml | connectors.wire-to-board-1.25.dwv | C | not entered; see document_to_read |
| parts.yaml | connectors.wire-to-board-1.25.ir_min_ohm | C | not entered; see document_to_read |
| parts.yaml | connectors.wire-to-board-1.25.contact_resistance_ohm | C | not entered; see document_to_read |
| parts.yaml | connectors.wire-to-board-1.25.working_voltage_V | C | not set |
| parts.yaml | connectors.wire-to-board-1.25.mass_kg_by_size | estimate | not entered |
| parts.yaml | connectors.dual-row-1.25 | C |  |
| parts.yaml | connectors.dual-row-1.25.contact_rating_A | C | not entered; see document_to_read |
| parts.yaml | connectors.dual-row-1.25.dwv | C | not entered; see document_to_read |
| parts.yaml | connectors.dual-row-1.25.ir_min_ohm | C | not entered; see document_to_read |
| parts.yaml | connectors.dual-row-1.25.contact_resistance_ohm | C | not entered; see document_to_read |
| parts.yaml | connectors.dual-row-1.25.working_voltage_V | C | not set |
| parts.yaml | connectors.dual-row-1.25.mass_kg_by_size | estimate | not entered |
| parts.yaml | wire.insulation_density_kg_m3 | estimate | ETFE class insulation, engineering estimate |
| parts.yaml | wire.voltage_rating_V | C | typical 600 V rated hook-up wire; confirm against the selected wire specification |
| parts.yaml | wire.dwv_V | C | typical wire DWV; confirm |
| parts.yaml | cables.twist_takeup | estimate | engineering estimate (lay length about 10 x pair diameter) |
| parts.yaml | cables.shield_mass_kg_per_m | estimate | engineering estimate, braid plus thin jacket on a 26 AWG pair |
| parts.yaml | cables.coax_mass_kg_per_m | estimate | engineering estimate, 0.086-in flexible low-loss coax |
| parts.yaml | cables.capacitance_core_core_F_per_m | estimate | engineering estimate, 100 pF/m for a twisted pair |
| parts.yaml | cables.capacitance_core_shield_F_per_m | estimate | engineering estimate, 180 pF/m core to shield |
| parts.yaml | cables.ties_and_sleeving_fraction | estimate | engineering estimate: lacing, ties, sleeving, labels, 10 % of wire and connector mass |
