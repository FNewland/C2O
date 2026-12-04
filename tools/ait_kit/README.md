# c2o_ait_kit

Tool T16 of `tools/TOOL_MAP.md`: AIT test procedures and test reports with the simulator's
MCS as EGSE, for volume V1 (*Assembly, Integration and Test*), also used by D2 (verification
close-out), O1 (commissioning cards) and the S-volumes' subsystem tests. MIT licence
(`tools/LICENSE`). This is the P1 core: `procedure` and `report`, with the coverage count and
NCR records they need. The `run` automation is P2 and is not built (see the end).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`) and `pyyaml`.

```
pip install -e tools/c2o_core -e tools/ait_kit          # add --break-system-packages if needed
pytest tools/ait_kit/tests                              # also runs without installing
c2o-ait_kit validate --report md                        # validation appendix table
c2o-ait_kit validate --document > tools/ait_kit/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/ait_kit/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Operations card | `card.load`, `card.parse` | reads an EOSAT-1 Markdown card (dialect 3 of `sim/docs/PROCEDURE_SCHEMA.md`) as data: header fields, prerequisites, steps with their `**TC:**`, `**Verify:**`, `**Action:**`, `**GO/NO-GO:**`, `**LABEL:**`, `**BRANCH:**` lines in order, off-nominal section, post-conditions |
| Catalogues | `catalog.load` | `commands/tc_catalog.yaml` and `telemetry/parameters.yaml` through `c2o_core.eosat1`, with their git blob SHAs as provenance |
| Verify lines | `criteria.parse` | `strict` grammar (V1-DR-09 constrained form: `` `param` (0xID) in range [a, b] within Ns `` or `<op> value within Ns`; also the sim's `` `param op value` `` predicate); `lenient` adds remarks before `within` and `returns to [a, b]`. A range gives two checks. The rest stays an operator check |
| Procedure | `procedure.build` | card -> AIT test procedure: commands (arguments encoded from the catalogue), telemetry checks placed where the card puts them (order inside a step kept), operator GO/NO-GO steps, G/S/O class per step, header of ECSS-E-ST-10-03C Rev.1 Annex C (14 headings); output in the MCS canonical form (`schema_version: 1`) and as a Markdown step table for the as-run record |
| Checks on a card | (in `procedure.build`) | errors: unknown mnemonic or parameter, name/ID disagreement, service/subtype/func_id against the catalogue, schema problems; warnings: GET_PARAM comment that shares no word with the catalogue entry (finds V1-DR-08), unit disagreement, approximate criteria (`= ~0W`), arguments not encodable |
| Canonical form | `canonical.validate`, `describe`, `compare` | clean-room checker written from `PROCEDURE_SCHEMA.md` |
| Coverage | `coverage.card_coverage`, `totals`, `variant`, `duration_h` | steps, TC and Verify lines per card and per ground class (G bench, S stimulus, O orbit); variants that move steps; functional-test duration from unit times (**engineering estimate**) |
| Report | `report.evaluate` | as-run record -> test report with the 6 headings of ECSS-E-ST-10-02C Rev.1 Annex C: every telemetry check re-evaluated from its measured value, margin to the limit, passes within 10 % of a limit listed for a written assessment (V1 App. C.3), version check (App. C.2), deviations, NCR stubs, requirement verdicts and VCD evidence |
| NCR | `ncr.template`, `ncr.check`, `ncr.summary` | the 38 fields of ECSS-Q-ST-10-09C Rev.1 Annex A plus V1's retest and VCD effect; completeness by status, dispositions and classification from the standard |
| DRDs | `drd.load`, `drd.covered` | heading lists in `src/c2o_ait_kit/data/` (with `MANIFEST.yaml` SHA-256), used to check every generated document |
| Cases and CLI | `cases.run_case`, `c2o-ait_kit` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Conventions

* Counts are integers. Times in case files are strings with units (`"60 min"`); a bare number
  is refused. Telemetry values keep the catalogue's units (V, W, %), which the tool records
  next to each check; they are compared as written in the card, not converted.
* Step numbers are `<card step>.<n>`; `<card step>.0` is the card step heading. The same
  numbers are used in the procedure table, the as-run file and the report.
* The G/S/O classification is an engineering judgement and is always supplied by the case
  file. Counts that depend on it are written to `NUMBERS.md` as `estimated`.
* An as-run file with `synthetic: true` is illustrative. The report then carries a banner and
  its numbers are written as `estimated` with the basis `[ILLUSTRATIVE AS-RUN DATA]`.
* Nothing is written into `sim/`. Documents go to `--out`; the canonical YAML can then be
  loaded into the MCS by the user (for example `POST /api/procedure/load` with `steps`).

## Command line

```
c2o-ait_kit procedure --input examples/eosat1/ait_eps_001_procedure.yaml [--out DIR]
c2o-ait_kit coverage  --input examples/eosat1/cpt_commissioning_coverage.yaml
c2o-ait_kit report    --input examples/eosat1/ait_eps_001b_report.yaml [--out DIR]
c2o-ait_kit ncr       --input examples/eosat1/ncr_log_tvac.yaml
c2o-ait_kit ncr-new   --id NCR-018                     # blank record with every DRD field
c2o-ait_kit run       --input <any case>                # dispatch on the schema line
c2o-ait_kit card      --card commissioning/eps_checkout.md [--grammar lenient]
c2o-ait_kit duration  --tc 20 --verify 30 --setup "30 min"
c2o-ait_kit drd       [tpro|trpt|ncr]
c2o-ait_kit validate  [--report md|json|yaml] [--document]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH` (config root,
default `sim/configs/eosat1`), `--out DIR` (writes the documents, `<kind>_result.<fmt>` and
appends rows to `DIR/NUMBERS.md`), `--plot` (accepted; this tool draws no figures).
`procedure --out` writes `<id>.md` (the TPRO) and `<id>.yaml` (canonical steps); `report --out`
writes `<id>.md`, `<id>_vcd_evidence.yaml` (schema `c2o.ait_kit.evidence/1`, for T1 `se_trace`)
and, if a step failed, `<id>_ncr_stubs.yaml` (an NCR log).

Exit status 1 when: the canonical form or a catalogue reference has an error; an `expected:`
number is not reproduced; a step failed, was not recorded, or its recorded status disagrees
with its measured value; a near-limit pass has no assessment; the run used another procedure
version; a closed NCR lacks a closure field; a benchmark fails. The NCR example exits 1 on
purpose: V1's NCR-017 has no "Verification" entry (VALIDATION.md §4).

### Case files

| Schema | Keys |
|---|---|
| `c2o.ait_kit.procedure/1` | `id`, `version`, `title`, `card`, `include_steps`, `classification` (letters, or `{step: [class, reason]}`), `grammar`, `approx_tolerance {param: value}`, `operator_checks go_nogo/note`, `step_notes`; TPRO header: `test_spec`, `purpose`, `open_issues`, `documents`, `definitions`, `requirements [{id, text, steps}]`, `item_under_test`, `setup`, `preconditions`, `gse [{name, id, version, cal_due}]`, `instrumentation`, `facility`, `conditions`, `documentation`, `participants [{role, name}]`, `constraints {safety, hazards, change_rules, qa}`, `abort_criteria`, `stimulus`; `duration {setup, per_tc, per_verify}`; `checks {max_warnings, max_operator_checks}`; `expected {quantity: value or {value, tol, source}}` |
| `c2o.ait_kit.coverage/1` | `cards [{card, id, classification}]`, `variants [{name, move: [{card, steps, to}]}]`, `duration {setup, per_tc, per_verify, classes}`, `expected`, `source` |
| `c2o.ait_kit.asrun/1` | `run_id`, `procedure {id, version}`, `configuration`, `item`, `facility`, `start_utc`, `end_utc`, `operators`, `synthetic`, `note`, `records [{ref, status pass/fail/skip/done, measured, time_utc, by, note, anomaly}]`, `redlines`, `deviations`, `anomalies` |
| `c2o.ait_kit.report/1` | `id`, `title`, `procedure` (a procedure case), `asrun`, `near_limit_pct`, `purpose`, `open_issues`, `assumptions`, `constraints`, `documents`, `definitions`, `assessment`, `assessments {ref or parameter: text}`, `judgement`, `open_items`, `analyses`, `expected` |
| `c2o.ait_kit.ncr_log/1` | `project`, `company`, `title`, `ncrs [{ncr_no, status, the 38 DRD keys, disposition, retest, vcd_effect, rfw_id}]` |

## How V1 calls it

From an `analysis/` script (the drafting brief asks that every number come from a script):

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "ait_kit" / "src"))
from c2o_ait_kit import load_card, load_catalogue, build_procedure
from c2o_ait_kit.cases import run_case

cat = load_catalogue()
proc = build_procedure(load_card(cat.procedures_dir / "commissioning/eps_checkout.md"), cat,
                       id="AIT-EPS-001", classification="GGSSSSG")
proc.counts["tlm_checks"]           # 11 (C7.4); proc.findings holds V1-DR-08
res = run_case(".../tools/ait_kit/examples/eosat1/cpt_commissioning_coverage.yaml")   # C8.11-C8.14
```

* **Chapter 7** (Worked example 7.1): `ait_eps_001_procedure.yaml` replaces the conversion part
  of `ch07_egse.py` and no longer needs the GPL adapter in-process; Figure 7.3 can be drawn from
  the canonical YAML it writes. The static audit (`procedure_audit.py`) and the XTCE check stay
  in the script.
* **Chapter 8**: `cpt_commissioning_coverage.yaml` gives C8.11 to C8.14; `c2o-ait_kit duration`
  gives P8.6.
* **Chapter 13**: `leop_svt_coverage.yaml` gives C13.24 to C13.26.
* **Chapter 14 and Appendix C**: the procedure, report and NCR documents follow the C.2, C.3 and
  C.4 templates and are checked against the ECSS DRDs; the validation appendix can print
  `c2o-ait_kit validate --report md`.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). Cards and catalogues are read
as data. The tests run the simulator's Markdown adapter and step validator in a separate Python
process (`c2o_core.external.run_external`, `python -I -B`) and compare results; they import one
V1 analysis script (`ch13_svt_coverage.py`, standard library only) read-only with bytecode
writing off.

## Validation

`VALIDATION.md` (written by `c2o-ait_kit validate --document`) lists the 19 benchmarks (the three
ECSS DRDs, read from the open PDFs on 2026-12-04; the schema document example; the V1 numbers),
the independent-route checks, the EOSAT-1 numbers reproduced and the findings. The duration
model has no published benchmark and is labelled "engineering estimate" wherever it appears.

## Not yet built

P2 items of TOOL_MAP T16 and pieces of P1 left out of this pass:

* `run`: upload and start a procedure through the MCS HTTP API on `:9090`, poll procedure status
  and telemetry, record the as-run log (and the `smo-link` split deployment). Until then the
  as-run file is written by hand or from the runner's log.
* Import of the MCS `ProcedureRunner` log and `tm_report.py` output into the as-run format.
* The headless end-to-end run of the EPS functional test against the simulator (TOOL_MAP
  validation item); the generated procedures are validated by the simulator's own validator.
* Telemetry vocabulary check against `GET /api/procedure/tlm-vocabulary` (needs a running MCS;
  `tlm_check` parameters are checked against `parameters.yaml` only).
* `plan`: integration sequence and test flow from the T1 test matrix and T5 levels (T1
  `se_trace` is not built; the report writes VCD evidence YAML for it to read).
* Test specification (TSPE, ECSS-E-ST-10-03C Annex B), the TRR checklist (V1 App. C.5) and the
  campaign log (App. C.6) as generated documents.
* Encoding of non-uint8 command arguments (`data_hex`); such commands carry `args` and a warning.
* Optional StrictDoc rendering; figures (`--plot`).
