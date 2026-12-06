# c2o_review_pack

Tool T2 of `tools/TOOL_MAP.md`: review data packs and earned value. Owned by volume D2
(*Space Systems Engineering Through the Lifecycle*, Chapters 9 to 11 and Appendix D), used by V1
for test review boards. D2's `TOOLS.md` proposed it as `reviewpack`. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `c2o-se-trace`
(`tools/se_trace`, tool T1, for requirement, VCD and margin data), `numpy`, `scipy`, `pyyaml`,
`matplotlib` (figures only).

```
pip install -e tools/c2o_core -e tools/se_trace -e tools/review_pack   # add --break-system-packages if needed
pytest tools/review_pack/tests                                        # also runs without installing
c2o-review_pack validate --report md                                  # validation appendix table
```

Without installing, a volume's `analysis/` script can put `tools/review_pack/src` on `sys.path`;
the package then finds `tools/c2o_core/src` and `tools/se_trace/src` by itself.

## What it does

A pack answers, from the project's controlled files, the five questions D2 Appendix E.4 says every
review asks: is the baseline identified, do the requirements hold, do the budgets close, what is
verified, what could still go wrong. It then scores the gate criteria and recommends an outcome.

| Area | Functions | Method |
|---|---|---|
| Pack | `build`, `write_pack` | reads a `c2o.review_pack.pack/1` file; writes `pack.md`, `pack.html`, `pack.json`, `rid_sheet.csv`, `NUMBERS.md`, `SHA256SUMS` |
| Gate criteria | `load_gate`, `evaluate_gate`, `outcome`, `import_spacecdf` | reviewers' statuses or auto checks (`budgets_close`, `metric`, `vcd_due_closed`, `no_blocking_risk`, `no_open_major`, `items_closed`, `no_stale_results`); outcome rule of D2 §9.2.2 |
| Margins | `margins.evaluate` | tool T1's budget files evaluated at the review's phase; no margin arithmetic here |
| VCD | (through T1) | `c2o_se_trace.vcd.rollup` and `drd_rows` at the review |
| Risks | `load_register`, `assess`, `load_scheme` | score x band (D1 5 x 5) or matrix (ECSS-M-ST-80C example index); history by review; blocking risks |
| Open items | `load_items`, `items_summary`, `expected_open`, `time_to_close`, `p_any_open` | RIDs, NCRs, RFDs, RFWs, actions; tallies for teaching data sets; T16 NCR logs read as data; RID closure model of D2 §9.2 |
| Earned value | `indicators`, `load_evm`, `evaluate_evm`, `earned_schedule`, `earned_schedule_curve` | CV, SV, CPI, SPI, three EACs, VAC, TCPI (BAC and EAC), T/SPI, earned schedule by Lipke's interpolation or as a root of a beta PV curve |
| Stale results | `load_manifest`, `stamp`, `check_results` | input hashes (git blob SHA of a file, SHA-256 of a key's value) recorded when a result is produced, compared with the configuration on disk |

Earned value indicators follow NASA/SP-2018-599 (Appendix H glossary) and D2 Appendix D.3:

    CV = EV - AC   SV = EV - PV   CPI = EV/AC   SPI = EV/PV
    EAC = BAC/CPI;  AC + (BAC - EV);  AC + (BAC - EV)/(CPI SPI)   VAC = BAC - BAC/CPI
    TCPI = (BAC - EV)/(BAC - AC)  (or against a management EAC)
    ES: PV(ES) = EV;  SV(t) = ES - AT;  SPI(t) = ES/AT;  IEAC(t) = T/SPI(t)

### Board outcome

NO GO when more must-pass criteria fail than `max_must_fail` allows (default 1), or when a failed
must-pass criterion has no disposition in the change process (`fail_needs_disposition`, default
true); GO WITH ACTIONS when a must-pass criterion fails with a disposition or is partial; GO when all
pass; NOT READY when a must-pass criterion has not been assessed. This is the rule of D2 §9.2.2 and
Worked Example 9A. The pack recommends; the board decides.

### Conventions

* **Deterministic.** The pack reads no clock and prints no absolute path. Dates come from the pack
  file. An unchanged baseline rebuilds byte for byte (D2 case D-8); `SHA256SUMS` lets CI check it.
* **Baseline tag.** A label. No git command is run: check out the tag, then build. The stale list
  compares each result's recorded input hashes with the configuration on disk. File hashes equal
  `git hash-object`, so they can be compared with a commit.
* **Money** is carried in the unit the EVM file names (kCAD in D2); it is a label, not SI.
* **Units** of margins come from T1 (SI inside, display units from the budget file).
* **No template engine.** TOOL_MAP §3 T2 names Jinja2; Principle 1 limits runtime dependencies, so
  the Markdown, HTML and CSV are built with the standard library.
* **Languages.** `--lang fr` translates every string the tool writes (Canadian French, the series'
  terms from O1). Text from input files (criteria, risk titles) is printed as written. Numbers use a
  decimal point in both languages.
* **Teaching data sets** marked `kind: assumed` in an input file are listed in the pack under
  "Assumed data sets" with their `[ASSUMPTION ...]` basis.

## Command line

```
c2o-review_pack build   --input examples/eosat1/pdr/pack_pdr.yaml --out packs/PDR/ [--review PDR] [--baseline TAG]
c2o-review_pack evm     --input examples/eosat1/evm_month15.yaml [--month 15] [--plot --out DIR]
c2o-review_pack risks   --input examples/eosat1/risks_x09.yaml --review PDR
c2o-review_pack items   --input examples/eosat1/ar/items_ar.yaml --review AR
c2o-review_pack stale   --input examples/eosat1/results/results_eosat1.yaml [--evidence ev.yaml] [--vcd vcd.yaml]
c2o-review_pack stamp   --input results.yaml [--id RES-PWR-001]          # after re-running a result
c2o-review_pack gates   --input examples/eosat1/pdr/gates_pdr_d1.yaml
c2o-review_pack gates-import --spacecdf design/configs/gate_exit_criteria.yaml --review CDR --out gates/
c2o-review_pack rid-sheet --input pack.yaml [--out DIR]
c2o-review_pack run     --input <any review_pack file>
c2o-review_pack reviews | schemes [d1_5x5|ecss_m_st_80c_example]
c2o-review_pack validate [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`, `--plot`.
Exit status 1 when a check fails: a margin below its policy, a stale result, a recommended outcome
of NO GO or NOT READY, a blocking risk (`risks`), a benchmark not reproduced. A pack file's
`fail_on: [budgets, stale, outcome]` chooses which checks set the exit status. The EOSAT-1 PDR pack
exits 1 on purpose (mass margin -24.7 %, as T1 reports) and the AR pack exits 1 because two major
NCRs are open without approved waivers (D2 9B).

### Input files

| Schema | Keys |
|---|---|
| `c2o.review_pack.pack/1` | `project`, `review`, `baseline`, `date`, `phase`, `title`, `note`, `gates`, `requirements` (T1 files) or `requirement_status {n, by_level, sr_without_child, without_method, tbd, tbc, source, kind, basis}`, `vcd`, `evidence`, `vcd_at`, `vcd_stages`, `budgets`, `risks`, `items`, `rid_closure {tau_minor, tau_major, horizon, unit}`, `evm`, `evm_month`, `results`, `eosat1`, `fail_on` |
| `c2o.review_pack.gates/1` | `review`, `title`, `source`, `note`, `outcome_rule {max_must_fail, fail_needs_disposition}`, `criteria [{id, question, priority must/should, status P/PA/F/open or auto {check, metric, pass_at, partial_at, direction, types}, evidence, disposition, owner}]` |
| `c2o.review_pack.risks/1` | `scheme`, `compare_scheme`, `kind`, `basis`, `risks [{id, title, owner, scores {REVIEW: [L, C]} or likelihood + consequence, status, mitigation, disposition, due}]` |
| `c2o.review_pack.items/1` | `items [{id, type RID/NCR/RFD/RFW/action, severity, status, review, closed_at, requirements, originator, reference, recommendation, response, actions...}]`, `tallies [{type, review, raised, withdrawn, rejected, major, closed_collocation, to_board, closed {REVIEW: {major, minor}}}]`; also `c2o.ait_kit.ncr_log/1` |
| `c2o.review_pack.evm/1` | `title`, `unit`, `duration_months`, `status_month`, `bac` or `elements [{wbs, name, bac, pv, ev, ac}]`, `pv` (number, `{fraction}`, `{curve: beta, a, b or fit_month + fit_fraction}`, `{cumulative: [[t, PV]...]}`), `ev`, `ac`, `eac_management`, `kind`, `basis` |
| `c2o.review_pack.results/1` | `config_root`, `results [{id, file, tool, produced, inputs, supports, ci, input_shas, inputs_sha}]` |
| `c2o.review_pack.risk_scheme/1` | shipped in `data/schemes/`; a user may pass their own |

Unknown keys are errors in every file. Data files (`data/`) carry their source and status; their
SHA-256 is in `data/MANIFEST.yaml`.

## EOSAT-1 examples (`examples/eosat1/`)

| File | What | D2 |
|---|---|---|
| `pdr/pack_pdr.yaml` | PDR pack: D1 Table 16.5.2 criteria, T1 budgets at Phase B, E9-1 counts, X-09 risks, E9-2 RIDs, RID closure to CDR | 9A; D-6 |
| `ar/pack_ar.yaml` | AR pack: T1's 30-line VCD sample and evidence, E9-3 NCR tally, measured mass, EOL power, stale list | 9B, 13A; D-7 |
| `evm_month15.yaml` | EVM at month 15 of 31, beta PV curve fitted to 55 % | H5, 11D; D-1 to D-5 |
| `risks_x09.yaml` | X-09 register at PDR and CDR, D1 bands and ECSS example cells | 10A |
| `results/results_eosat1.yaml` | the cached `power_budget.py` run, stamped on the current configuration | D-9 |

Results:

| Case | Tool | D2 |
|---|---|---|
| D-1 CV, SV; CPI, SPI | -100.5, -87.9 kCAD; 0.857, 0.873 | same |
| D-2 EAC (CPI, budget, composite); VAC | 1 465, 1 356, 1 576; -209.3 kCAD | same |
| D-3 TCPI; D-4 T/SPI; earned schedule | 1.182; 35.5 months; ES 13.62, forecast 34.1 months | same |
| D-6 PDR | mass -24.7 % (14.96 kg needed), power 41.2 %, dV +288.6 / +278.7 m/s (iodine thruster; +2.8 / -7.2 m/s with the former module), 1 critical and 3 high risks, GO WITH ACTIONS | same |
| D-7 AR VCD | 20 due, 14 closed, 6 open, 3 in orbit | same |
| D-8, D-9 | byte-identical rebuild; stale after one EPS line changes, with SR-PWR-001 and SR-PWR-002 | tests |

The stamp in `results_eosat1.yaml` was made on the configuration of 2026-12-04. When
`sim/configs/eosat1` changes, the AR pack lists RES-PWR-001 as stale until the power budget is
re-run and `c2o-review_pack stamp` records the new hashes. That is the intended behaviour.

## How D2 and V1 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "review_pack" / "src"))
from c2o_review_pack import build, write_pack, indicators, load_evm, evaluate_evm

pk = build(".../tools/review_pack/examples/eosat1/pdr/pack_pdr.yaml")
pk.sections["gates"]["outcome"]                     # 'GO WITH ACTIONS'
e = evaluate_evm(load_evm(".../examples/eosat1/evm_month15.yaml"))
e["indicators"]["tcpi_bac"], e["earned_schedule"]["ieac_t"]   # 1.182, 34.1
```

* **D2** Chapters 9 to 11 and Appendix D: replace the scorecard, RID model and EVM parts of
  `ch09_reviews.py`, `ch10_risk_reserve.py` (10A) and `ch11_cpm.py` (11D) and the H5 block of
  `00_baseline_check.py` with these calls; put `c2o-review_pack validate --report md` in Appendix D.
* **V1**: test review boards with a gate file of the board's criteria, the campaign NCR log of T16
  (`c2o.ait_kit.ncr_log/1`, read as data) and the VCD and evidence of T1.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*`, `jinja2` and `spacecdf` imports).
EOSAT-1 values are read through `c2o_core.eosat1` and tool T1 as data. SpaceCDF (`design/`, MIT) is
imported only in one test, to compare its gate readiness rule with this tool's. The tests run D2's
`00_baseline_check.py` as a separate process with its JSON in a temporary folder; the other D2
scripts write a temporary file into `books/` when they run, so their committed results files are
read instead. Nothing is written into `books/` or `sim/`.

## Not yet built

* **PDF output.** The pack is Markdown and standalone HTML; PDF would need an external converter
  (pandoc, GPL) run through `c2o_core.external`. Not wired.
* **Baseline tags.** The tool does not resolve a git tag (no git at run time); the user checks out
  the tag first. The pack's input hash covers the files the pack names, not the configuration files
  that T1 reads through `eosat1:` references.
* **SpaceCDF document register** (R1 N4): the pack does not list or link SpaceCDF's generated
  documents.
* **D1 §16.5.1 SRR checklist for EOSat-3U** (D2 TOOLS.md validation example): not reproduced; no
  data file of that checklist exists.
* **NASA vocabulary packs** (MCR to DRR gate files): the review list maps the names, but no NASA gate
  file is shipped.
* **Review sizing** (reviewer-hours against pack pages, D2 9A "depth"): not computed.
* **EVM depth:** time-phased PV per WBS element, earned schedule per element, EVM trend over months,
  independent EACs from a cost Monte Carlo.
* **Engineering-estimate gating of evidence:** the stale list does not yet flag a result produced by
  a method without a passing benchmark.
* **V1 test readiness reviews (TRR)** are not in the review list (they are not ECSS project reviews);
  a TRR gate file has to use the nearest review id.

## Validation

`VALIDATION.md` (written by `c2o-review_pack validate --report md --write VALIDATION.md`) lists
every benchmark with its source and status, the status of each method, the independent-route
checks, the EOSAT-1 numbers reproduced and the findings made while reproducing D2.
