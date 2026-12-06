`pytest tools/se_trace/tests`: 72 tests; 70 pass and 2 are skipped when the optional parsers of
section 2 rows 13 and 14 are absent, 72 pass with them (2026-12-04, Python 3.13, numpy 2.5).

Notes on section 1.

* **Published open cases (V).** The mass-margin method (MEV by maturity category, system margin by
  phase, margin against the allocation) reproduces the two Phase A budgets that *Concurrent
  Spacecraft Design* (books/D1, CC BY 4.0) prints: EOSat-3U (§8.4.2, 11.7 %, 5.30 kg) and
  UniSat-1 (§8.5, 25.3 %). The delta-V line-margin method and the rocket equation reproduce Annex A
  of ESA's *Guidelines for the computation of Delta-V and propellant budget* (EOP-ΦMP/2019-07-2155,
  Issue 1 Rev 0, 2019), read on 2026-12-04: total 293.9 m/s with 100 % on the collision-avoidance
  line and 15 % on the final re-entry burn, and 90 kg of end-of-life propellant. That document's
  in-plane yearly lines sum to 7.2 m/s while its table prints 6.3 m/s; the benchmark uses 6.3 m/s,
  as the document's own total does.
* **Graph, quality and VCD functions** count; they have no numerical benchmark in the TOOL_MAP
  sense (T1 "Validation: no numerical benchmark"). They are checked by closed-form counts on small
  graphs written for the tests, by agreement with D2 Chapters 2 and 13, by the OMG ReqIF 1.2 schema
  and by StrictDoc's parser (section 3).
* **Engineering estimate.** No method of this tool is left without a passing benchmark, so no
  output carries the `[ENGINEERING ESTIMATE]` label. The power capability method (C, D, (C - D)/C,
  GSFC thresholds) has consistency cases only; it is plain arithmetic on the inputs.

## 2. Independent-route checks (tests)

| # | Quantity | Check | Test |
|---|---|---|---|
| 1 | Upward, downward, method coverage | closed-form counts on a 6-node graph; seed set 40/41, 19/21, 46/47 by hand | `test_model_graph.py::test_closed_form_coverage_on_a_small_graph`, `::test_seed_set_metrics_match_chapter_2` |
| 2 | Cycles, duplicates, missing parents | hand-made faulty graph | `test_model_graph.py::test_structural_errors_are_found` |
| 3 | Quality rules (D2 case B-7) | one example per rule fails exactly that rule; a good requirement passes all | `test_quality.py` |
| 4 | Quality rules, second engine | SpaceCDF's INCOSE/EARS engine (imported from `design/`) flags the vague term too | `test_quality.py::test_spacecdf_engine_when_available` |
| 5 | GSD, swath, dump time, power ratio | hand formulas from payload.yaml / ttc.yaml numbers | `test_trace.py::test_seed_traces_reproduce_chapter_2` |
| 6 | SR-DV-001 capability (B-2) | series expansion of ln(1 + x); inverted rocket equation gives 0.3831 kg | `test_trace.py::test_b2_dv_trace_passes_with_provenance` |
| 7 | Drift in a temporary copy (B-3) | linearised sensitivity Isp g0 / m x 0.020 kg agrees with the 3.3 m/s drop | `test_trace.py::test_b3_dv_trace_fails_on_drift_in_a_temporary_copy` |
| 8 | Flow-down shortfall (B-5) | 2700 s - 1800 s = 900 s, also from D2 ch13 `sep_minus_cds_s` | `test_trace.py::test_b4_b5_timers_and_flowdown`, `test_book.py::test_chapter_13_script` |
| 9 | VCD closure (B-6) | hand count from the status list; SpaceCDF `build_vcd_did` closure on the same lines | `test_vcd.py::test_b6_rollup_at_ar`, `::test_closure_consistent_with_spacecdf_vcd` |
| 10 | Mass margins (C-1 to C-5) | `c2o_core.margins.margin_vs_allocation`; `MarginPolicy.check` at zero system margin; all-A and all-D limiting cases | `test_budgets.py` |
| 11 | Delta-V rules (C-7, C-8) | 38.9 x 1.05 + 16.6 x 2 and 55.5 x 1.05 x 1.10 by hand; zero-margin factor re-applied gives margin 0 | `test_budgets.py::test_c7_c8_dv_two_policies`, `::test_zero_margin_factor_really_zeroes_the_margin` |
| 12 | SpaceCDF Phase A limiting case (TOOL_MAP §0 rule) | SpaceCDF `margin_policy.evaluate_margins` on the EOSAT-1 items equals the tracker under the ESA policy (within SpaceCDF's 1 g rounding); policy numbers equal `design/configs/margin_policy.yaml` | `test_budgets.py::test_spacecdf_phase_a_limiting_case` |
| 13 | ReqIF 1.2 output | lossless round trip; SpaceCDF attribute layout read from its exporter source; OMG `reqif.xsd` validation with lxml (a broken file is refused) | `test_exchange.py` |
| 14 | StrictDoc and `reqif` parsers | StrictDoc 0.32.4 `SDReader` and `reqif` 0.1.1 `ReqIFParser`, run as a separate interpreter, read the exports with the same UIDs, parents and relations | `test_exchange.py::test_strictdoc_and_reqif_parsers_read_the_exports` |
| 15 | D2 scripts | `00_baseline_check.py`, `ch02_requirements_metrics.py`, `ch02_dv_trace.py`, `ch13_verification.py`, `ch14_operations_eol.py` run as separate processes (JSON to a temporary folder); `ch07_results.json` read | `test_book.py` |

Rows 13 and 14 need optional parsers. Row 13's schema check runs when an OMG `reqif.xsd` is found
(the `reqif` package installed in the test interpreter, or `C2O_REQIF_XSD_DIR`); row 14 runs when
`C2O_STRICTDOC_PYTHON` names an interpreter with `strictdoc` and `reqif`
(`pip install c2o-se-trace[strictdoc]`). Both are skipped otherwise. On 2026-12-04 both ran and
passed with StrictDoc 0.32.4 and reqif 0.1.1 in a separate virtual environment.

## 3. EOSAT-1 numbers the tool reproduces (D2 Appendices B and C)

| Case | Value in D2 | Tool | Example |
|---|---|---|---|
| Ch. 2 seed set | 47 requirements; 97.6 / 90.5 / 97.9 %; TBD/TBC 9 / 5 / 2; 9 quality findings; 40 traced, 33 automatic, 31 pass, SR-MASS-001 and SSR-PROP-001 fail (D2-DR-20) | same | `requirements/eosat1_seed_set.yaml` |
| B-1 | 205 requirements (10/50/100/25/20) | not reproduced: the 205-requirement set exists only as counts in `ch09_reviews.py` | - |
| B-2 | 354.3 m/s >= 65.76 m/s, pass | 354.33 m/s, +288.57 m/s | seed set, SR-DV-001 |
| B-3 | 64.6 m/s < 65.76 m/s with 0.068 kg, exit 1 | 64.6 m/s, -1.2 m/s, exit 1 | temporary copy of prop.yaml in the test |
| B-4 | 1800 s and 86 400 s | same | `timers/eosat1_ops_timers.yaml` |
| B-5 | child passes, parent fails by 900 s | same | `timers/eosat1_ops_timers.yaml` |
| B-6 | 20 due by AR, 14 closed (70.0 %), 1 RFD, 1 operating rule, 6 open, 3 in orbit | same | `vcd/eosat1_vcd_ar_sample.yaml` |
| B-7 | each rule example fails exactly its rule | same (5 rules) | `tests/test_quality.py` |
| B-8 | ReqIF round trip through SpaceCDF | round trip through this tool, the OMG schema and the `reqif` parser; the SpaceCDF HTTP import is not run (needs a running server) | `export --to reqif` |
| C-1 to C-4 | 16.29 / 14.96 / 14.09 / 12.39 kg; -35.7 / -24.7 / -17.4 / -3.2 % | same | `budgets/eosat1_mass.yaml` |
| C-5 | 10.4 % over CBE | 10.42 % | same file |
| C-6 | 41.2 % vs capability; 70.2 % over load; all GSFC phases met | same; ESA rule needs 35.0 W | `budgets/eosat1_power.yaml` |
| C-7, C-8 | 65.75 m/s, +288.6; 75.67 m/s, +278.7 | 65.754, +288.57; 75.67, +278.66 | `budgets/eosat1_dv.yaml` |
| 7C | drag factor for zero ΔV margin 17.5 | 17.53 | same file |
| C-9, C-10 | 11.7 %; 25.3 % | 11.68 %; 25.29 % | benchmarks |
| C-11 | 333.0 m/s at ELR; 40 m/s reserve met to 20.4 x design drag | 333.00 m/s; 20.39 | `budgets/eosat1_dv_elr_reserve.yaml` |

Since 2026-12-04 the D2 cases run on the iodine thruster of `prop.yaml` (D2 revised the same day); the
values with the former LMP-103S module were B-2 66.9 m/s, B-3 63.6 m/s, C-1 to C-4 16.27 / 14.95 / 14.06 /
12.41 kg, C-5 10.1 %, C-7/C-8 64.1 and 74.0 m/s (+2.8 / -7.2), zero-margin drag factor 1.16, C-11 45.7 m/s
and 1.51.

## 4. Findings while reproducing D2

* Appendix C, case C-10 cites D1 §8.4.2 for UniSat-1; the UniSat-1 mass budget is in D1 §8.5
  ("Returning to UniSat-1"). The value (25.3 %) is right.
* Appendix B.2.1 writes a derivation as `rocket_equation(isp=subsystems/prop.yaml#isp_s, dry=...)`. The
  tool takes an arithmetic expression over named references (`derive:` + `refs:`), so the example would
  need rewriting in that form; the result is the same (354.3 m/s).
* `sim/configs/eosat1/subsystems/prop.yaml` prints the margin as "+2.8 m/s (+4.4 %)"; from its own
  lines, 2.78 / 64.10 = 4.34 %, as D2 states (+4.3 %). The configuration comment rounds from
  rounded figures. No change to D2 is needed.

## 5. Sources and their status

| Source | Used for | Status |
|---|---|---|
| ESA SRE-PA/2011.097 Iss.1 Rev.3 (2012), <https://sci.esa.int/documents/34375/36249/1567260131067-Margin_philosophy_for_science_assessment_studies_1.3.pdf> | `esa_sre_pa_2011_097` policy | V (opened 2026-12-04; rules R-M1-1, -4, -6, -7, R-P-3, R-DV-11 to -13 read) |
| ESA EOP-ΦMP/2019-07-2155 Iss.1 Rev.0 (2019), <https://eopro.esa.int/wp-content/uploads/2020/10/Guidelines-for-DeltaV-and-propellant-budget-computation.pdf> | `esa_eop_dv_2019` policy, two benchmarks | V (opened 2026-12-04) |
| ECSS-E-ST-10-02C (6 March 2009) Annex B, <https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-10-02C6March2009.pdf> | VCD content (B.2.1 item 6, ten fields) | V for the 2009 issue (opened 2026-12-04); the Rev.1 (2018) annex was not opened (Word file), books/D2 SOURCES lists Rev.1 as opened |
| OMG ReqIF 1.2, formal/16-07-01, <https://www.omg.org/spec/ReqIF/1.2/About-ReqIF> | ReqIF export, namespace `http://www.omg.org/spec/ReqIF/20110401/reqif.xsd` | V (page opened 2026-12-04) |
| ECSS-E-ST-10-06C (2009) clause 8.3.3 | D2 quality rule term list | as books/D2 SOURCES (V 2026-12-01); not reopened |
| GSFC-STD-1000 Rev I (2025) Table 1.06-1 | `gsfc_std_1000_rev_i` power thresholds | as books/D2 SOURCES (V 2026-12-01); not reopened |
| D1 Table 8.4, §8.4.2, §8.5 | `d1_table_8_4` policy, three benchmarks | read in books/D1 on 2026-12-04 |
| StrictDoc 0.32.4, reqif 0.1.1 (Apache-2.0) | independent parsers | installed from PyPI on 2026-12-04 in a separate environment |
