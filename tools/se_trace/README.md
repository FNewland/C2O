# c2o_se_trace

Tool T1 of `tools/TOOL_MAP.md`: requirements, traceability, configuration traces, the
verification control document (VCD), the test matrix, and technical-budget margins through the
lifecycle. Owned by volume D2 (*Space Systems Engineering Through the Lifecycle*, Appendices B
and C), used by V1 (VCD, test matrix) and D4 (PA traceability). It joins the two tools D2's
`TOOLS.md` proposed, `reqtrace` and `margintrack`. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `pyyaml`,
`matplotlib` (figures only). StrictDoc and `reqif` (Apache-2.0) are optional, used only as
independent parsers in the tests (`pip install c2o-se-trace[strictdoc]`).

```
pip install -e tools/c2o_core -e tools/se_trace       # add --break-system-packages if needed
pytest tools/se_trace/tests                           # also runs without installing
c2o-se_trace validate --report md                     # validation appendix table
```

Without installing, a volume's `analysis/` script can put `tools/se_trace/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Requirement files | `load_requirements`, `load_evidence`, `load_vcd` | versioned YAML, unknown keys refused, levels MR/SR/SSR/IR/OR, methods A/T/I/R/D |
| Structure and coverage | `structure`, `impact`, `tbx_register`, `graph.rtm_rows` | unique ids, parents exist, no cycles; upward, downward, method and verification coverage; orphans and widows; TBD/TBC burn-down; impact set of a change |
| Quality | `check_all(reqs, "d2" or "spacecdf")` | D2's ECSS-E-ST-10-06C 8.3.3 term list and NASA SEH App. C checks, or SpaceCDF's own INCOSE/EARS engine imported from `design/` |
| Configuration traces | `evaluate_requirements`, `flowdown_findings` | read the key through `c2o_core.eosat1` (file, key, blob SHA), derive, compare with a threshold in units; a child that passes while its parent fails is reported with the shortfall |
| VCD | `rollup`, `drd_rows`, `test_matrix` | ECSS-E-ST-10-02C Annex B content; planned closure by stage, closure achieved at a review, deviation/waiver/operating-rule/in-orbit lists; evidence results read from tool result files |
| Margins | `load_budget`, `evaluate_budget`, `load_policy` | mass: CBE -> MEV -> system margin -> margin against the allocation; capability budgets (power, delta-V): line or category margins, system margin, compound factors, (C - D)/C, policy thresholds, zero-margin factor on a line |
| Exchange | `exchange.to_reqif/from_reqif`, `to_sdoc/from_sdoc`, `rtm_csv`, `import_spacecdf_rtm` | ReqIF 1.2 in SpaceCDF's attribute layout; StrictDoc `.sdoc` with a grammar; SpaceCDF `rtm.csv` import |

The code holds no policy numbers. Margin policies are `c2o.margin_policy/1` files in
`src/c2o_se_trace/data/policies/`, each with its source, read by `c2o_core.margins.MarginPolicy`:

| Name | Source | Budgets |
|---|---|---|
| `d1_table_8_4` | D1 Table 8.4 (ESA SRE-PA/2011.097 categories, GSFC-STD-1000 Rev I phase margins) | mass |
| `esa_sre_pa_2011_097` | ESA margin philosophy for science assessment studies, Iss.1 Rev.3 | mass, power, dv |
| `gsfc_std_1000_rev_i` | GSFC-STD-1000 Rev I Table 1.06-1 | power thresholds |
| `eosat1_prop_rule` | EOSAT-1 `prop.yaml` (+5 % Phase C, +10 % operations) | dv |
| `eosat1_reserve_rule` | EOSAT-1 `prop.yaml` 38 m/s disposal reserve | dv |
| `esa_eop_dv_2019` | ESA EOP delta-V and propellant guideline, 2019 | dv |

A user may pass the path of their own policy wherever a name is accepted. `data/MANIFEST.yaml`
holds the SHA-256 of every data file.

### Conventions

* **Units.** SI inside. Thresholds and budget values carry units as strings (`"64.1 m/s"`,
  `"1800 s"`, `"-15 degC"`, `"0.6 kg"`), parsed by `c2o_core.units`; a bare number for a budget
  quantity is refused. A trace threshold with a unit is compared with the SI value of the
  configuration key (the loader converts by key suffix), and a key whose suffix gives another
  dimension is an error. A bare threshold is compared with the value as written in the file.
* **References.** `file.yaml:key.path`, or the Appendix B form `file.yaml#key.path`, list elements
  by name (`network.nodes.structure.mass_kg`), `numbers:<O1 numbers.json row>`, `ext:<extension>`.
* **Derivations** are arithmetic expressions over named references, evaluated by a small safe
  evaluator (no attributes, no imports): `derive: "rocket_dv(mean(isp_bol, isp_eol), dry + mp, dry)"`
  with `refs:` (SI values) and `raw_refs:` (values as written).
* **Status vocabulary** of a requirement or VCD line: `draft`, `baselined`, `open`, `open-ncr`,
  `open-iov`, `closed`, `closed-rfd`, `closed-rfw`, `closed-ops`. Review stages follow
  ECSS-M-ST-10C (`SRR` ... `CRR`, `ELR`, `MCR`); `IOV` means closure at the CRR.

## Command line

```
c2o-se_trace check      --input requirements/ [--rules d2|spacecdf|FILE] [--strict]
c2o-se_trace rtm        --input requirements/ [--csv]
c2o-se_trace trace      --input requirements/ [--eosat1 sim/configs/eosat1] [--report-only]
c2o-se_trace vcd        --input requirements/|vcd.yaml [--evidence evidence/] [--at AR]
c2o-se_trace testmatrix --input requirements/|vcd.yaml --evidence evidence/
c2o-se_trace export     --input requirements/ --to reqif|sdoc|csv|yaml [--out DIR]
c2o-se_trace import     --input rtm.csv|file.reqif|file.sdoc [--out DIR]
c2o-se_trace margins    --input budgets/ [--policy NAME|FILE] [--budget dv]
c2o-se_trace history    --input budgets/ --budget mass [--plot --out DIR]
c2o-se_trace policies
c2o-se_trace run        --input <any se_trace file>
c2o-se_trace validate   [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`
(writes `<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot`. Exit status 1
when a check fails: a structural error in the requirement graph (or an error-level quality
finding with `--strict`), a configuration trace that fails (the configuration drifted from a
requirement), evidence that contradicts a closed VCD line, a negative margin or a missed policy
threshold, a benchmark not reproduced. The EOSAT-1 examples fail on purpose where D2 says they
should: SR-MASS-001 (12.40 kg against 12.00 kg), SR-CDS-001 (separation timer 900 s short of the
CDS 45-minute rule), the mass budget against 12.00 kg at every review, and the delta-V budget under
ESA's rule.

### Case files

| Schema | Keys |
|---|---|
| `c2o.se_trace.requirements/1` | `spec`, `title`, `note`, `expect_children`, `requirements: [{id, text, level, parent, method, type, rationale, verification_level, closes_at, owner, status, tbx [{kind, field, due, closed_at}], config [{key or keys or number or derive+refs/raw_refs or manual, compare, threshold, unit, all_equal}], acceptance, verification_model, title, note}]` |
| `c2o.se_trace.evidence/1` | `evidence: [{id, requirement, kind, document, tool, configuration_tag, result pass/fail/auto, produced_by, checked_by, test, model, date}]` |
| `c2o.se_trace.vcd/1` | `title`, `source`, `stages`, `at`, `lines: [{id, level, method, closes_at, status, evidence, text, parent}]` |
| `c2o.se_trace.budget/1` | `budget` (mass, power, dv, data...), `kind` (allocation/capability), `policy` (one or a list), `unit`, `allocation` or `capability`, `propellant {value, residual}`, `items [{name, cbe or value, category or {phase: category}, class, source}]`, `snapshots [{review, phase, measured}]`, `sensitivity` |
| `c2o.margin_policy/1` | as `c2o_core.margins`; inside a budget block also `propellant_residual`, `harness_fraction`, `measured_phases`, `classes`, `compound`, `capability_margin_min` |

`result: auto` reads the referenced file: a C2O tool result (`--format json`, key `passed`) or a
cached `sim/tools` run (key `exit_status`, 0 = pass).

## EOSAT-1 examples (`examples/eosat1/`)

| Folder | What | D2 |
|---|---|---|
| `requirements/eosat1_seed_set.yaml` | the 47-requirement seed set of Chapter 2, with its deliberate defects | Ch. 2; X-04, E2-2 |
| `timers/eosat1_ops_timers.yaml` | OR-001 traced to SR-CDS-001 (CDS 45-minute rule), OR-002 | B-4, B-5 |
| `vcd/eosat1_vcd_ar_sample.yaml` | the 30-line VCD sample at the AR | Ch. 13 13A; B-6 |
| `evidence/eosat1_evidence.yaml` | evidence records, one read from the cached `power_budget.py` run | App. B.2.2 |
| `budgets/eosat1_mass.yaml` | mass by review SRR, PDR, CDR, AR | C-1 to C-5 |
| `budgets/eosat1_power.yaml` | EOL power, GSFC and ESA rules | C-6 |
| `budgets/eosat1_dv.yaml` | delta-V under EOSAT-1's rule and ESA's | C-7, C-8 |
| `budgets/eosat1_dv_elr_reserve.yaml` | delta-V left at ELR against the 38 m/s reserve | C-11 |

`tests/test_book.py` runs D2's analysis scripts as separate processes (JSON to a temporary
folder, no bytecode) and asserts that the tool gives their numbers; `tests/test_cli.py` runs every
example through the command line with the exit status its content implies.

### Propulsion values of the D2 cases

books/D2 was computed with the LMP-103S blow-down module (0.400 kg, Isp 220 to 196 s, 66.9 m/s
mean-Isp capability). `prop.yaml` carries the iodine electric thruster since 2026-12-04
(0.378 kg, 0.80 mN, Isp 1165 s; `docs/compliance/EOSAT1_IODINE_BASELINE.md`) and has no
`isp_bol_s` or `isp_eol_s` key. The D2 cases read the three former values and the former node
capacitance from `examples/eosat1/d2_former_prop.yaml`, an extension overlay the tool loads
with the configuration (`ext:d2.former_prop.*`, tagged `[EXTENSION]` in every source line).
Five tests in `tests/test_book.py` run D2 analysis scripts that still read the removed keys;
they are marked expected-to-fail until D2 is revised. A trace on the live thruster uses
`subsystems/prop.yaml:isp_s` in place of the two former keys.

## How D2, V1 and D4 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "se_trace" / "src"))
from c2o_se_trace import load_requirements, structure, evaluate_requirements, load_budget, evaluate_budget
from c2o_se_trace import load_vcd, rollup
from c2o_core import eosat1

reqs = load_requirements(".../tools/se_trace/examples/eosat1/requirements")
s = structure(reqs)                                   # s.upward_pct 97.6, s.orphans ['SSR-TCS-002']
res = evaluate_requirements(reqs, eosat1.load())      # SR-DV-001 66.9 m/s PASS, SR-MASS-001 FAIL
mass = evaluate_budget(load_budget(".../budgets/eosat1_mass.yaml", eosat1.load()))
```

* **D2** Ch. 2, 7, 13, App. B and C: replace the seed-set metrics, trace and margin parts of
  `ch02_requirements_metrics.py`, `ch02_dv_trace.py`, `00_baseline_check.py` (H1-H3),
  `ch07_margins.py` (7A-7C) and `ch13_verification.py` (13A) with these calls; put
  `c2o-se_trace validate --report md` in the validation appendix.
* **V1**: `vcd` and `testmatrix` with the volume's own evidence records (test, model, facility).
* **D4**: `check` and `rtm` for PA traceability; the FMECA side belongs to T13 `dependability`.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 values are read
through `c2o_core.eosat1` as data. SpaceCDF (`design/`, MIT) is imported only for its quality
engine and, in the tests, its margin engine and VCD roll-up; StrictDoc and `reqif` (Apache-2.0)
are run as a separate interpreter in the tests only. The tests run D2's analysis scripts as
separate processes and read their committed results files; nothing is written into `books/`.

## Not yet built

* **D2 case B-1** (205 requirements, 10/50/100/25/20): the full X-04 set does not exist as data;
  `ch09_reviews.py` holds only the counts. The tool counts whatever set it is given.
* **B-8 through SpaceCDF's HTTP import**: the ReqIF output follows SpaceCDF's exporter layout,
  validates against the OMG schema and parses with the `reqif` library, but the round trip through
  a running SpaceCDF server (`/import/reqif`) is not automated.
* **Reproducing SpaceCDF's VCD for the EOSAT-1 template study** (TOOL_MAP T1 validation): only the
  roll-up formula and the `rtm.csv` import are tested; the template study's verification items need
  a running SpaceCDF study.
* **Requirement volatility** from a change history (D2 Chapter 2, 2D) and the change-impact replay
  of Chapter 6.
* **Engineering-estimate gating of evidence**: the tool does not yet refuse to close a VCD line on
  a result from another tool's method that has no passing benchmark.
* **Example budgets for data, link and pointing** (D2 §7.6): the capability engine handles them,
  but no EOSAT-1 example file is written.
* **StrictDoc HTML/PDF rendering**: the `.sdoc` export parses with StrictDoc; the tool does not wrap
  `strictdoc export`.
* Review data packs and EVM belong to T2 `review_pack`.

## Validation

`VALIDATION.md` (written by `c2o-se_trace validate --report md --write VALIDATION.md`) lists every
benchmark with its source and status, the independent-route checks, the EOSAT-1 numbers reproduced,
and the findings made while reproducing D2.
