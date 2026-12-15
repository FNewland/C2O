# c2o_mfg

Tool T25 (`tools/specs/T25_mfg.md`): manufacturing, procurement and build. It takes the design
baseline at CDR and carries it to the start of AIT: a configuration-controlled bill of materials,
cost with uncertainty, a procurement plan against the V1 and V2 schedules, manufacturing and
inspection travellers, the as-built configuration against the as-designed one, and the hand-over
data package for T16 `ait_kit` and T1 `se_trace`. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`. Optional, tests only: `cyclonedx-python-lib[json-validation]` (Apache-2.0, validates the
CycloneDX export) and `kicad-cli` (KiCad, GPL-3.0, run as a separate program).

```
pip install -e tools/c2o_core -e tools/mfg          # add --break-system-packages if needed
pytest tools/mfg/tests                              # also runs without installing
c2o-mfg validate --report md                        # validation appendix table
c2o-mfg validate --document > tools/mfg/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/mfg/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Item master and BOM | `load_parts`, `load_bom`, `Bom.explode`, `.leaves`, `.where_used`, `.cidl`, `.check` | part number, revision, kind (make, buy, modify, reuse, material, software, allowance), CI number (D2 X-08a), supplier, heritage category, TRL; multi-level structure with extended quantities; cycle, unknown-PN, empty-assembly, duplicate-line and reference-designator checks |
| Mass roll-up | `Bom.mass_tree`, `Bom.mass_flat` | recursive tree and flat leaf sum (two routes); assembly masses stated in the item master are checked against the roll-up; `allocation` check with exit status 1 |
| Imports | `importers.run_import` | KiCad BOM CSV (`kicad-cli sch export bom`) and intermediate-netlist XML; the `pcb` tool's BOM CSV; harness wire lists (`c2o.mfg.harness/1`: length per wire type with service loop, connectors, contacts); parts lists written by other tools |
| Cost | `cost.rollup`, `cost.moments`, `cost.lines_from_bom` | Monte Carlo with a recorded seed (independent lines or an equicorrelated Gaussian copula) and the method of moments; normal, lognormal (median at the estimate), symmetric triangular and uniform (D2's conventions), beta-PERT and three-point triangular |
| Schedule | `schedule.cpm`, `longest_path`, `lay_back`, `Calendar` | CPM forward and backward pass, path enumeration as the check, working-day calendar with holidays, network laid back from a milestone with a margin |
| Procurement | `procure.build_plan` | need date from the AIT activity or milestone, lead time at a confidence level, order-by date, float, long-lead flag, ordered and received status |
| Travellers | `load_traveller` | steps with workstation, planned time, MIP/KIP hold points and records; no self-inspection, no step past an open hold point, failed steps need an NCR |
| As-built | `load_asbuilt` | ABCL rows (ECSS-M-ST-40C Rev.1 Annex D content), discrepancies (missing, extra, revision, quantity, substitute) each covered by an NCR or an approved RFW, as-built mass with measured item masses |
| Hand-over | `handover.build`, `handover.cyclonedx` | EIDP index against ECSS-Q-ST-20C Rev.2 Annex B (18 items), `c2o.se_trace.evidence/1` records, integration status for `ait_kit`, CycloneDX 1.6 JSON |
| Cases and CLI | `cases.run_case`, `c2o-mfg` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Conventions

* **Units.** Masses are kilograms inside; case files give strings with units (`"0.35 kg"`,
  `"185 gram"`) or `{eosat1: <file.yaml:key>}` references. A bare number for a mass is refused,
  and `"5 g"` is refused because `g` is acceleration in `c2o_core`. Lead times and schedule
  durations are kept in days (calendar `_d`, working `_wd`) and written as `"12 wk"` or `"60 d"`;
  months are refused because they have no fixed length. Money is a bare number in the currency the
  file declares (`currency: kCAD`); the tool does no currency conversion.
* **Distributions.** `{est, dist, sigma}` with `sigma` the standard deviation as a fraction of
  `est` (D2 X-06), or `{dist: pert, o, m, p}` / `{dist: triangular, low, mode, high}`. Identical
  parts on one BOM line are fully correlated (quantity x one draw); different lines are
  independent unless `correlation:` is set.
* **Part numbers.** `EO1-<CI>-<nnn>` for EOSAT-1, CI numbers from D2 X-08a. A CI occurrence is
  named `<CI>-<model>` (for example `1230-PFM`), as D2 proposes.
* **Basis.** Every part says whether its numbers come from the configuration (`config`, set
  automatically for `eosat1:` references), a datasheet or comment (`estimated`), a quotation
  (`quoted`), a measurement (`measured`) or an assumption (`assumed`). NUMBERS rows carry the
  weakest basis of their inputs.

## Command line

```
c2o-mfg bom        --input examples/eosat1/eosat1_bom_pfm.yaml
c2o-mfg explode    --input examples/eosat1/eosat1_bom_pfm.yaml
c2o-mfg whereused  --input examples/eosat1/eosat1_bom_pfm.yaml --pn EO1-1210-001
c2o-mfg cost       --input examples/eosat1/eosat1_cost.yaml
c2o-mfg schedule   --input examples/eosat1/eosat1_ait_schedule.yaml
c2o-mfg procure    --input examples/eosat1/eosat1_procurement.yaml
c2o-mfg traveller  --input examples/eosat1/eosat1_traveller_harness.yaml
c2o-mfg asbuilt    --input examples/eosat1/eosat1_asbuilt_pfm.yaml
c2o-mfg handover   --input examples/eosat1/eosat1_handover_pfm.yaml --out out/
c2o-mfg run        --input <any case>                 # dispatch on the schema line
c2o-mfg kicad      --csv board.csv --parent EO1-1140  # KiCad BOM -> parts + structure lines
c2o-mfg pert       --o 8 --m 12 --p 20 --conf 80
c2o-mfg validate   [--report md|json|yaml] [--document]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, the extra files of a hand-over and appends rows to `DIR/NUMBERS.md`).
Exit status 1 when a check fails: a structural BOM error, mass over its allocation, a P-level
cost over budget, an item that arrives after its need date, an AIT plan that ends after its
milestone, a traveller with self-inspection or a bypassed hold point, an as-built discrepancy
that no NCR or approved RFW covers, a measured mass outside its tolerance, a CI that is not ready
to integrate, a benchmark not reproduced.

### Case files

| Schema | Keys |
|---|---|
| `c2o.mfg.parts/1` | `currency`, `source`, `parts [{pn, rev, name, kind, ci, supplier, supplier_pn, mass, mass_added, cost, nre, lead, heritage A-D, trl, export_class (eccn accepted), source, basis, uom, serialised, inspection, note}]` |
| `c2o.mfg.bom/1` | `top`, `model`, `baseline`, `currency`, `parts [files]`, `part_list`, `structure {parent: [{pn, qty, refdes, find, note}]}`, `imports [{kicad_csv or kicad_xml or harness or parts, parent, prefix, pn_field, mass_field, cost_field, lead, kind, basis, qty, exclude_dnp, source}]`, `allocation {mass, source}` |
| `c2o.mfg.harness/1` | `prefix`, `service_loop`, `wire_types {id: {pn, name, mass_per_m, cost_per_m, lead, supplier, source}}`, `wires [{id, type, from, to, length}]`, `connectors [{ref, pn, name, mass, lead}]`, `contacts [{pn, qty, mass, lead}]` |
| `c2o.mfg.cost/1` | `currency`, `bom`, `bom_wbs_level`, `lines [{name, wbs, basis, est, dist, sigma or o/m/p or low/mode/high}]`, `draws`, `seed`, `percentiles`, `correlation`, `checks {budget, at}` |
| `c2o.mfg.schedule/1` | `activities [{id, name, d or pert [o, m, p], pred, resource}]`, `milestones`, `anchor`, `margin_pct` or `margin_wd`, `calendar {workdays, holidays}`, `unit`, `checks {max_duration, finish_before}` |
| `c2o.mfg.procurement/1` | `bom`, `status_date`, `confidence`, `transit`, `default_need`, `needs {PN: activity or milestone}`, `milestones`, `calendar`, `ait {file or activities, anchor, margin_pct}`, `orders [{pn, po, ordered, promised, received}]`, `long_lead_before`, `kinds`, `checks {min_float, finish_before}` |
| `c2o.mfg.traveller/1` | `id`, `item {pn, rev, serial, ci, model, name}`, `workmanship`, `prepared_by`, `approved_by`, `steps [{n, op, station, time, inspection none/KIP/MIP, criteria, evidence, record {operator, inspector, date, result open/done/pass/fail, ncr, measured}}]` |
| `c2o.mfg.asbuilt/1` | `bom`, `configuration_tag`, `model`, `serial`, `date`, `items [{pn, rev, serial, lot, qty, traveller, ncr, rfw, mass, replaces, software, checksum, note}]`, `ncrs [{id, status, class, disposition, title, items, rfw}]`, `rfws [{id, status, title, items, requirement}]`, `measured {mass, method, date}`, `checks {mass_tol_pct}` |
| `c2o.mfg.handover/1` | `id`, `asbuilt`, `travellers`, `date`, `documents {EIDP item key: reference}`, `evidence [{id, requirement, from mass/abcl/traveller:<id>, limit {max or min}, document, produced_by, checked_by, test}]` |

## EOSAT-1 examples (`examples/eosat1/`)

| File | What | Result |
|---|---|---|
| `eosat1_parts.yaml`, `eosat1_bom_pfm.yaml` | PFM item master and BOM at the CDR baseline; masses from `tcs.yaml` through `c2o_core.eosat1`, D2 X-01 unallocated line, D2 X-06 costs, D2 X-08a CI numbers | 12.000 kg dry (= `prop.yaml` 12.0), 944 kCAD hardware, mass margin 0.000 kg to the CDS 12.00 kg |
| `eosat1_switch_board_kicad_bom.csv` | separation-switch and RBF board (V2 X2) as a KiCad 9 BOM CSV | 19.63 g, C1 not fitted |
| `eosat1_harness.yaml` | main harness wire list, 84 wires, 20 connectors | 195.2 g |
| `eosat1_cost_d2_wbs.yaml`, `eosat1_cost.yaml` | D2's 15 WBS lines, and the same from the BOM plus six non-hardware lines | P50 2126, P70 2209, P80 2261 kCAD by both routes (D2 NUMBERS 4.5) |
| `eosat1_ait_schedule.yaml` | V1 Table 4.3 network laid back from AR 2026-05-11 with 20 % margin | 85 working days, 2025-12-12 to 2026-04-16 |
| `eosat1_procurement.yaml` | 33 procured items at CDR, P80 lead times | no late item, smallest float +102 d |
| `eosat1_traveller_harness.yaml`, `eosat1_traveller_switch_board.yaml` | D4 Table 13.5 harness traveller; board traveller | complete, no rule broken |
| `eosat1_asbuilt_pfm.yaml` | PFM as-built at AR: OBC stack rev B (NCR-PFM-004), substituted harness plug (NCR-PFM-007, RFW-PFM-002) | 2 discrepancies, both covered; 12.029 kg as built vs 12.03 kg measured |
| `eosat1_handover_pfm.yaml` | EIDP index, evidence for SR-MASS-001, SR-RED-001, PA-05; integration status; CycloneDX | 26 CIs ready; SR-MASS-001 evidence fails (12.03 kg dry against 11.60 kg), as D2 says it should |

Order dates, serial numbers, travellers, NCRs, measured masses and lead times are teaching data or
engineering estimates and are labelled so in each file.

## How V1, V2, D2 and D4 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mfg" / "src"))
from c2o_mfg import load_bom, rollup, CostLine, Dist, load_traveller, load_asbuilt
from c2o_mfg.cases import run_case

bom = load_bom(".../tools/mfg/examples/eosat1/eosat1_bom_pfm.yaml")
m, per_node, _ = bom.mass_tree()                    # 12.0 kg; per_node["EO1-1400"] = 0.9 kg
cost = run_case(".../eosat1_cost.yaml").data        # P80 2261.47 kCAD
plan = run_case(".../eosat1_procurement.yaml").data["items"]
```

* **V2** Ch. 6 (procurement and contracts): `procure` for the order-by and long-lead tables; the
  cost Monte Carlo replaces the readiness arithmetic only where it is cost, the launch-date Monte
  Carlo of `ch06_procurement.py` stays in V2.
* **V1** Ch. 1 and 4: the BOM replaces the inventory and mass bookkeeping of
  `ch01_equipment_inventory.py`; `schedule` reproduces `ch04_ait_schedule.py` and lays it on
  the calendar; `asbuilt` gives the as-built list the quality witness checks in Ch. 4.
* **D2** Ch. 6, 8, 11: CIDL and ABCL rows, configuration status accounting, the X-06 cost
  baseline from the BOM.
* **D4** Ch. 13 and 15: travellers with MIP/KIP rules, the EIDP index.

## Licence boundary

No module imports `sim/`, KiCad, ERPNext or Odoo code (a test checks the import lines). KiCad
(GPL-3.0) is run only by one test, as a separate program, to produce an XML file that the importer
reads. ERPNext (GPL-3.0) and Odoo (LGPL-3.0) were read as documentation for BOM concepts only.
`cyclonedx-python-lib` (Apache-2.0) is used by the tests to validate the export; the export itself
uses the standard library. The EOSAT-1 configuration is read through `c2o_core.eosat1` as data.
No network access at run time.

## Validation

`VALIDATION.md` (written by `c2o-mfg validate --document`) lists the 9 benchmarks (Wikipedia
PERT example, read 2026-12-04; D1 §13.3.4 BOM totals; D2 cost percentiles and moments; V1 AIT
duration; EOSAT-1 dry mass), the 14 independent-route checks and the EOSAT-1 results.

## Legal notice

Parts lists, procurement sheets and hand-over packs carry supplier, export and licensing content.
Every case output prints a general notice between the markers `<!-- legal-notice:v1 -->` and
`<!-- /legal-notice:v1 -->` (and under `notice` in JSON and YAML results): the content is provided
for education, is no legal advice, has not been reviewed by a legal or export-control office, and
must be checked against the current text and with the authority concerned. The wording is held
once, in `i18n/en.yaml` and `i18n/fr.yaml` under `mfg.legal_notice`.

## The two harness descriptions

`examples/eosat1/eosat1_harness.yaml` here is a manufacturing wire list (84 wires, 20 connectors,
195.2 g). `tools/harness/examples/eosat1/eosat1_harness.yaml` is the routed design case (0.158 kg).
They differ in scope, and the wire list now says so in `design_reference`: the BOM run prints a
`harness-reference` finding with both figures, the difference and the scope note, and a test keeps
the reference equal to the harness tool's result. The EOSAT-1 configuration holds no harness mass
of its own (the harness is inside the 3.2 kg structure node of `tcs.yaml`), so the BOM check is
that structure plus harness reproduces that node. Importing the routed wiring list directly is
still to be built.

## Not yet built

* P2: SPDX 2.3 / CycloneDX software BOM of the flight software from `fsw_kit`; EM and FlatSat
  BOMs with shared parts (one item master, several models); learning-curve labour estimates for
  repeated builds; NRE and recurring split per model; currency conversion with dated rates.
* P2: procurement for the launch service and the V2 X7 campaign (payment milestones, dispenser
  deliverables); resource-levelled build schedule; supplier performance (promised vs received).
* P2: `ait_kit` as-run records generated from the integration status; NCR records in the
  `c2o.ait_kit.ncr_log/1` format rather than the short form used here.
* P2: direct import of the `pcb` and `harness` tools' result files once their output schemas are
  fixed (today the `pcb` BOM CSV is read by the KiCad CSV importer and the harness wire list has
  its own schema here).
* P3: ECSS-M-ST-40C Rev.1 change requests, change proposals and RFD/RFW forms; configuration
  status accounting reports across baselines (baseline-to-baseline BOM diff); DML/DPL/DCL
  (declared materials, processes and components lists) checks against ECSS-Q-ST-70.
* No benchmark yet confirms the procurement arithmetic against a published worked example; its
  rows are written as engineering estimates.
