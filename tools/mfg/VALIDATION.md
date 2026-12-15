# c2o_mfg validation cases

Written by `c2o-mfg validate --document` (c2o-mfg 0.1.0) on 2026-12-04 with Python 3.13.18, numpy 2.5.3, scipy 1.18.1.
External programs: kicad-cli 7.0.11 (GPL-3.0, run as a separate process by one test only); cyclonedx-python-lib 11.14.0 (Apache-2.0, tests only).

Status column: **V** = source read and confirmed on the date given; **consistency** = agreement with a number another C2O volume already publishes (D1, D2, V1 NUMBERS or their analysis scripts); **closed form** = no source needed.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| D1 §13.3.4 6U BOM summary, total cost (kCAD, illustrative) | 273.7 | 273.7 | ±0.05 | pass | books/D1-concurrent-spacecraft-design chapter 13 §13.3.4 worked example table, total 273.7 kCAD (open, CC BY 4.0) (consistency, 2026-12-04) |
| D1 §13.3.4 6U BOM summary, total mass (g) | 2620 gram | 2620 gram | ±0.5 gram | pass | books/D1-concurrent-spacecraft-design chapter 13 §13.3.4 worked example table, total 2620 g (open, CC BY 4.0) (consistency, 2026-12-04) |
| EOSAT-1 cost standard deviation by the method of moments, kCAD | 158 | 158.47 | ±0.5 | pass | consistency with books/D2 NUMBERS 4.5 check column (moment method: mean 2 132, sigma 158) (consistency, 2026-12-04) |
| EOSAT-1 cost Monte Carlo P50 from the PFM BOM + WBS lines (200 000 draws, seed 20261201), kCAD | 2126 | 2126.04 | ±0.5 | pass | consistency with books/D2 NUMBERS 4.5 (P50 2 126 kCAD) and analysis/baseline_results.json H4 p50 2126.04 (consistency, 2026-12-04) |
| EOSAT-1 cost Monte Carlo P80 from the PFM BOM + WBS lines (200 000 draws, seed 20261201), kCAD | 2261 | 2261.47 | ±0.5 | pass | consistency with books/D2 NUMBERS 4.5 (P80 2 261 kCAD) and analysis/baseline_results.json H4 p80 2261.47 (consistency, 2026-12-04) |
| EOSAT-1 PFM BOM mass roll-up with the D2 X-01 unallocated line (kg) | 12 | 12 | ±0.0005 | pass | consistency with sim/configs/eosat1/subsystems/prop.yaml sc_dry_mass_kg 12.0 and D2 X-01 (nodes 10.90 kg with the iodine unit + 1.10 kg unallocated: 0.77 kg of D2 X-01 plus the 0.33 kg saved against the former module) (consistency, 2026-12-04) |
| EOSAT-1 AIT campaign, V1 Table 4.3 network, CPM duration (working days) | 85 | 85 | ±1e-09 | pass | consistency with books/V1 NUMBERS C4.9 (85 working days, enumerated longest path 85 d) and ch04_ait_schedule.py (consistency, 2026-12-04) |
| PERT example network A-G, critical path a-c-e-g, critical time (work days) | 19.51 | 19.5 | ±0.02 | pass | Wikipedia, 'Program evaluation and review technique', section Example: 'The critical path is aceg and the critical time is 19.51 work days.' (V, 2026-12-04) <https://en.wikipedia.org/wiki/Program_evaluation_and_review_technique> |
| PERT expected time te = (o + 4m + p)/6, activity B (3, 5, 9) | 5.33 | 5.33333 | ±0.005 | pass | Wikipedia, 'Program evaluation and review technique', section Example, activity B (te 5.33) (V, 2026-12-04) <https://en.wikipedia.org/wiki/Program_evaluation_and_review_technique> |

Notes.

* The Wikipedia PERT network gives 19.50 work days from the unrounded expected times (4 + 3 x 31/6); the article prints 19.51 because it adds the rounded values 4.00 + 5.17 + 5.17 + 5.17.
* The cost benchmarks reproduce D2's Monte Carlo draw for draw (same seed, same numpy calls, same line order), so the tolerance only covers the rounding of the printed values.
* Methods without a V benchmark: the procurement order-by arithmetic and the beta-PERT lead-time quantiles (checked by sampling only). Their NUMBERS rows are written as kind `estimated` (engineering estimate) and may not close a verification item on their own.

## 2. Independent-route checks (tests)

| # | Quantity | Check | Agreement | Test |
|---|---|---|---|---|
| 1 | Mass roll-up | recursive tree vs flat leaf sum (x extended quantity) vs the tcs.yaml nodes read directly as YAML | 1e-9 kg | `test_mfg_bom.py::test_eosat1_mass_three_routes` |
| 2 | Harness wire length and connector count | importer vs hand sum over the wire list | exact | `test_mfg_bom.py::test_harness_import_matches_hand_sum` |
| 3 | KiCad board BOM | intermediate-netlist XML written by kicad-cli (external GPL program) vs the CSV route | identical lines | `test_mfg_kicad.py::test_xml_and_csv_routes_agree` |
| 4 | Distribution quantiles and moments | closed form / scipy vs 400 000 samples (normal, lognormal, triangular, uniform, beta-PERT) | 0.4 % (quantiles), 0.2 % (mean) | `test_mfg_dist.py::test_quantiles_and_moments_against_sampling` |
| 5 | Cost percentiles | BOM-derived lines vs D2's WBS lines vs D2's cached run (baseline_results.json) | 1e-9 kCAD | `test_mfg_cost.py::test_two_routes_reproduce_d2_exactly` |
| 6 | Cost mean and sd | Monte Carlo vs method of moments | 4 standard errors; sd 1 % | `test_mfg_cost.py::test_monte_carlo_against_moments` |
| 7 | Correlated cost (Gaussian copula) | Monte Carlo sd vs analytic sd with rho = 0, 0.3, 0.8 | 1 % | `test_mfg_cost.py::test_copula_correlation_against_analytic_sd` |
| 8 | SpaceCDF Phase A limiting case | SpaceCDF cost_engine.monte_carlo (lognormal per WBS leaf) vs this tool | 0.3 % | `test_mfg_cost.py::test_spacecdf_phase_a_limiting_case` |
| 9 | CPM duration and float | forward/backward pass vs enumeration of every path, 40 random networks | exact | `test_mfg_schedule.py::test_cpm_equals_path_enumeration_on_random_networks` |
| 10 | Working-day calendar | add() and between() are inverse; plan start/finish counted back | exact | `test_mfg_schedule.py::test_calendar_inverse_and_weekends` |
| 11 | Order-by dates and float | order-by + P80 lead + transit = need date; float from status date and from expected arrival | whole days | `test_mfg_procure.py::test_eosat1_plan_passes_and_is_consistent` |
| 12 | As-built mass | roll-up with measured item masses vs designed roll-up + sum of measured deltas | 1e-12 kg | `test_mfg_asbuilt.py::test_as_built_mass_two_routes` |
| 13 | Evidence hand-over | file read back by se_trace's own loader (c2o_se_trace.model.load_evidence) | same records | `test_mfg_handover.py::test_evidence_file_loads_in_se_trace` |
| 14 | CycloneDX export | validated against the CycloneDX 1.6 JSON schema by cyclonedx-python-lib (Apache-2.0) | no error | `test_mfg_handover.py::test_cyclonedx_validates_against_the_1_6_schema` |

## 3. EOSAT-1 results

| Case | Result | Value | Source of the inputs |
|---|---|---|---|
| `eosat1_bom_pfm.yaml` | pass | 12.000 kg dry; 944 kCAD hardware; 26 CI occurrences | tcs.yaml nodes, D2 X-01/X-06/X-08a |
| `eosat1_cost.yaml` | pass | P50 2126, P70 2209, P80 2261 kCAD; point 2108 at P45 | D2 X-06 |
| `eosat1_ait_schedule.yaml` | pass | 85 working days, 2025-12-12 to 2026-04-16 (17 d margin to AR) | V1 Table 4.3, D2 X-07 |
| `eosat1_procurement.yaml` | pass | 33 items, smallest float +102 d, late: none | lead times: engineering estimates (D1 §13.1.2) |
| `eosat1_traveller_harness.yaml` | pass | 10 steps, 4 MIP, 54.25 h, complete True | D4 Table 13.5, PA-05 |
| `eosat1_asbuilt_pfm.yaml` | pass | 2 discrepancies (all covered); as-built 12.029 kg vs measured 12.030 kg | teaching data |
| `eosat1_handover_pfm.yaml` | pass | 26 CIs ready; EIDP 14/18; evidence SR-MASS-001 fail, SR-RED-001 pass, PA-05 pass | ECSS-Q-ST-20C Rev.2 Annex B |

## 4. Sources read for this tool

* ECSS-M-ST-40C Rev.1 (6 March 2009), PDF from ecss.nl, read 2026-12-04: Annex A-L titles, Annex D (ABCL) clause D.2.1 <3>a-b, clauses 4.3.4.2 and 5.3.3.3b (`data/ecss_m_st_40c_r1_abcl.yaml`).
* ECSS-Q-ST-20C Rev.2 (1 February 2018) Annex B, 18 EIDP items, as verified by D4 on 2026-12-01 (`data/ecss_q_st_20c_r2_eidp.yaml`).
* KiCad 9 command-line reference (docs.kicad.org), read 2026-12-04: `sch export bom` default fields `Reference,Value,Footprint,${QUANTITY},${DNP}` and labels `Refs,Value,Footprint,Qty,DNP`; `sch export netlist --format kicadxml`.
* CycloneDX hardware use case (cyclonedx.org), read 2026-12-04: component type `device` and the `cdx:device` property namespace (serialNumber, lotNumber, quantity).
* ERPNext BOM documentation (docs.frappe.io), read 2026-12-04: multi-level BOM concepts only; no code used.

