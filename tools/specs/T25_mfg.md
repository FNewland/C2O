### T25 `mfg`: manufacturing, procurement and build

*Spec written 2026-12-04 in the form of a `tools/TOOL_MAP.md` §3 entry. P1 is built at `tools/mfg/`
(see its README for what is not yet built).*

- **Owner volume.** V2 *Launch Interfaces and Procurement* (Ch. 6 procurement and contracts).
- **User volumes and chapters.** V1 (Ch. 1 equipment inventory, Ch. 4 AIT flow and the quality
  witness's as-built list, Ch. 14 NCRs); D2 (Ch. 6 configuration management: CIDL, ABCL, status
  accounting, PCA; Ch. 8 product tree; Ch. 11 cost, schedule and reserves); D4 (Ch. 13
  workmanship: travellers and mandatory inspection points; Ch. 15 EIDP and bought-in units);
  D1 (Ch. 13 BOM and make/buy, Ch. 16 cost) as the Phase A reference; S-volumes for their unit
  rows in the BOM.
- **Purpose.** Carry EOSAT-1 from the CDR design baseline to the start of AIT with one
  configuration-controlled bill of materials from which mass, cost with uncertainty, the
  procurement plan, the build travellers, the as-built configuration and the hand-over data
  package are all derived, so the volumes cannot quote different part lists, masses or costs.
- **Sub-commands.** `bom` (roll-up, CIDL, checks), `explode`, `whereused`, `cost`, `schedule`,
  `procure`, `traveller`, `asbuilt`, `handover`, `kicad` (KiCad BOM to parts file), `pert`,
  `run`, `validate [--document]`.

#### Inputs and outputs

| Schema | In | Out |
|---|---|---|
| `c2o.mfg.parts/1` | item master: PN, revision, kind (make/buy/modify/reuse/material/software/allowance), CI number, supplier and supplier PN, unit mass, unit cost and NRE as distributions, lead time, heritage category A-D, TRL, export-classification field (left for L1), source and basis | (read by a BOM) |
| `c2o.mfg.bom/1` | product structure of one model at one baseline, parts files, imports (KiCad CSV/XML, `pcb` tool BOM CSV, harness wire list, parts lists from other tools), mass allocation | indented BOM, flattened BOM, mass by level-1 assembly, cost point estimate, CIDL rows, findings |
| `c2o.mfg.harness/1` | wire list with wire types (mass per metre), lengths, service loop, connectors, contacts | harness parts and quantities |
| `c2o.mfg.cost/1` | BOM and/or WBS lines with distributions, seed, draws, percentiles, correlation, budget | P-levels by Monte Carlo and by moments, variance shares, point-estimate percentile |
| `c2o.mfg.schedule/1` | activity network (working days or PERT three-point), milestones, calendar, margin | CPM table, critical path, calendar dates laid back from the anchor |
| `c2o.mfg.procurement/1` | BOM, status date, confidence, transit allowance, AIT network and anchor, milestones, need overrides, orders | need date, P50/Pxx lead time, order-by date, float, late and long-lead lists |
| `c2o.mfg.traveller/1` | steps with workstation, time, inspection class (none/KIP/MIP), criteria, records | printable traveller, labour hours, hold-point and self-inspection violations, completeness |
| `c2o.mfg.asbuilt/1` | as-designed BOM, items installed (PN, revision, serial, lot, quantity, traveller, measured mass, NCR/RFW, software checksum), NCRs, RFWs, measured system mass | ABCL, discrepancies with their coverage, as-built mass |
| `c2o.mfg.handover/1` | as-built record, travellers, EIDP document references, evidence definitions | EIDP index (18 items), `c2o.se_trace.evidence/1` file, `c2o.mfg.integration_status/1` file for `ait_kit`, CycloneDX 1.6 JSON |

Every file is versioned and refuses unknown keys; masses are strings with units or
`{eosat1: ...}` references; durations are `"12 wk"`/`"60 d"`; money is a number in the file's
declared currency. Exit status 1 on any failed check (TOOL_MAP principle 2).

#### Methods

- **BOM.** Multi-level structure (ERPNext's "tree of items" concept); explosion with extended
  quantities, where-used, cycle detection. Mass by two routes: recursive tree and flat leaf sum;
  an assembly's stated mass (for EOSAT-1 the `tcs.yaml` node) is a check on its roll-up.
- **Configuration.** CI identifiers from D2 X-08a, occurrence `<CI>-<model>`. CIDL rows (ECSS-M-ST-40C
  Rev.1 Annex C content) and ABCL rows and discrepancy list (Annex D, D.2.1 <3>a-b): every
  difference between as-designed and as-built (missing, extra, revision, quantity, substitute)
  must cite an NCR or an approved RFW.
- **Cost.** Line distributions with D2's conventions (normal; lognormal with median at the
  estimate and sd = sigma x estimate; symmetric triangular and uniform from sigma) plus beta-PERT
  and three-point triangular. Monte Carlo, seeded, lines independent or joined by an
  equicorrelated Gaussian copula; method of moments as the second route.
- **Schedule and procurement.** CPM forward/backward pass, path enumeration as check;
  working-day calendar; AIT network laid back from a milestone with a schedule margin; need date
  = start of the receiving activity; order-by = need - transit - lead time at the chosen
  percentile; float against the status date or the promised date; long-lead flag before a
  milestone (normally CDR).
- **Travellers.** Hold points (MIP, KIP) inspected by someone other than the operator (D4 Ch. 1,
  PA-05); no step recorded past an open or failed hold point; failed steps carry an NCR.
- **Hand-over.** EIDP index against ECSS-Q-ST-20C Rev.2 Annex B; inspection evidence for
  `se_trace` (mass against a limit, ABCL audit, traveller close-out); per-CI readiness for
  `ait_kit` (traveller complete, no open NCR, serial recorded); CycloneDX 1.6 hardware BOM
  (`device`, `firmware`, `cdx:device:*` properties).

#### Open tools used and how

| Tool | Licence | Use |
|---|---|---|
| KiCad `kicad-cli` (7.0.11 tested; 8/9 formats read) | GPL-3.0 | Never imported. Its BOM CSV (`sch export bom`, default `Refs,Value,Footprint,Qty,DNP`) and intermediate-netlist XML are read as files; one test runs it as an external program. |
| CycloneDX specification 1.6 (ECMA-424) | Apache-2.0 (spec) | Export format for the as-built hardware BOM, written with the standard library. |
| `cyclonedx-python-lib` 11.14.0 | Apache-2.0 | Tests only: validates the export against the 1.6 JSON schema; skipped when absent. |
| SPDX 2.3 (`spdx-tools`) | Apache-2.0 | P2: software BOM of the flight software. |
| ERPNext, Odoo | GPL-3.0, LGPL-3.0 | Concepts only (multi-level BOM, routing, work orders); no code, no dependency. |
| ECSS-M-ST-40C Rev.1, ECSS-Q-ST-20C Rev.2 | free documents | Clause content paraphrased into `data/*.yaml` with SHA-256 in `MANIFEST.yaml`. |
| SpaceCDF `cost_engine` | MIT | Phase A limiting case in the tests (same lognormal WBS Monte Carlo). |
| T1 `se_trace`, T16 `ait_kit`, `pcb`, `harness` | MIT | Evidence file read back by `se_trace`'s loader in the tests; `pcb` BOM CSV accepted by the CSV importer; outputs for `ait_kit` as YAML. |

#### Validation benchmarks

Wikipedia, *Program evaluation and review technique*, Example section (read 2026-12-04): activity
B te 5.33 and critical time 19.51 work days on path a-c-e-g (V). D1 §13.3.4 6U BOM summary:
2620 g and 273.7 kCAD (consistency). D2 NUMBERS 4.5: P50 2126, P80 2261 kCAD and moments sigma
158 kCAD, reproduced draw for draw from the BOM (consistency). V1 NUMBERS C4.9: AIT network 85
working days (consistency). EOSAT-1 BOM dry mass 12.0 kg = `prop.yaml` `sc_dry_mass_kg`
(consistency). Independent routes in the tests for every computed number (VALIDATION.md §2).
Procurement order-by arithmetic has no published worked case yet and is labelled an engineering
estimate.

#### EOSAT-1 examples

PFM BOM at CDR (48 PNs including one substitute, 26 CI occurrences; 12.000 kg dry; 944 kCAD hardware), separation-switch
board from a KiCad CSV (V2 X2), main harness (84 wires, 195.2 g), cost by D2 WBS lines and by the
BOM (P80 2261 kCAD both), AIT plan (85 working days, 2025-12-12 to 2026-04-16 for AR 2026-05-11),
procurement plan at CDR (33 items, no late item), harness and board travellers (D4 Table 13.5),
PFM as-built at AR (two covered discrepancies), hand-over (EIDP 14 of 18 items, evidence for
SR-MASS-001 fails at 12.03 kg dry against 11.60 kg, as D2's mass story expects).

#### Scope

- **P1 (built).** Everything above, EOSAT-1 PFM examples, en/fr catalogues.
- **P2.** Several models (EM, FlatSat, PFM) from one item master; SPDX/CycloneDX software BOM
  from `fsw_kit`; direct import of `pcb` and `harness` result files; launch-service procurement and
  payment milestones (V2 Ch. 6, X7); `ait_kit` NCR log format; learning curves for repeated builds;
  supplier promised-vs-received statistics; dated currency conversion.
- **P3.** ECSS-M-ST-40C change request/proposal and RFD/RFW forms; baseline-to-baseline BOM
  diff and status-accounting reports; DML/DPL/DCL checks against ECSS-Q-ST-70 lists.

- **Effort / priority.** M overall (P1 about 2 weeks); P2 for V2 and V1 drafting, P1 core
  already needed by D2 Ch. 6 and D4 Ch. 15 examples.
- **Needs from others.** `c2o_core.units` has no week unit (the tool adds `wk` locally) and no
  currency; `c2o_core` could take both. The `pcb` and `harness` tools should publish their output
  schemas so P2 can import them directly. `sim/` needs nothing; EOSAT-1 unit masses not in
  `tcs.yaml` (star trackers, IMU, rods, Sun sensors, UHF beacon) would let the AOCS remainder and
  the D2 X-01 unallocated line be itemised.
