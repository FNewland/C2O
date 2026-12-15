# D2 tools — what the volume needs

D2 is the systems-engineering volume, so most of its tool needs are already met by SpaceCDF (`design/`, D1's
tool), which covers Phase 0/A and reaches into Phase B (requirements, budgets, ICD issues, change control,
gates up to PDR, Capella/SysML v2/ReqIF export). D2 should **use SpaceCDF for Phase 0–B work and add three small
file-based tools for Phases B–F**, where a student team needs to keep a baseline under version control in Git
rather than in a running web server. `tools/TOOL_MAP.md` now exists and settles the names (D4 has the risk and FMECA side in `tools/dependability`).

**Status, 15 December 2026.** The tools proposed in section 2 are built. `tools/se_trace` (tool T1) joins the
proposed `reqtrace` and `margintrack`; `tools/review_pack` (tool T2) is the proposed `reviewpack`. Each has
source, tests, a README and a VALIDATION file. Section 2 is kept as the record of what this volume asked for;
the tool READMEs govern the command names and file formats.

## 1. Existing capabilities used

### 1.1 Simulator side (`sim/`)

| Module | What D2 uses it for | Chapters |
|---|---|---|
| `sim/tools/power_budget.py` | EOL power margin by profile and beta (H2); the "closure in CI" example of a verification-by-analysis that runs on every config change | 7, 12 |
| `sim/tools/link_budget_ladder.py` | link margin per rung and station (SR-LNK-001 evidence) | 7, 12 |
| `sim/tools/pass_gap_analysis.py`, `smo_common OrbitPropagator.contact_windows` | contact statistics behind data and operations requirements | 2, 7 |
| `sim/tools/procedure_audit.py`, `tests/test_content/test_procedure_gates.py` | operations requirements (OR-xxx) verified by demonstration; the card set as ORR evidence | 12, 14 |
| `sim/configs/eosat1/**` + `tests/test_content/test_sim_consistency.py` | the configuration as a controlled baseline: keys, comments recording rulings, consistency gates (the CM case study) | 6 |
| `books/O1-.../scripts/number_log.py` | pattern for a generated, commit-stamped number log (configuration status accounting) | 6 |

### 1.2 SpaceCDF (`design/`)

| Module (package `spacecdf_server` unless stated) | Capability | D2 use | Chapters |
|---|---|---|---|
| `routers/requirements.py`, `services/requirement_engine.py`, `services/requirement_quality.py`, `configs/requirement_rules.yaml` | requirement tree (stakeholder → subsystem, interface), quality checks (EARS detection, unit-less numbers, bounds) | write and check the X-04 baseline; compare its quality rules with NASA SEH App. C and ECSS-E-ST-10-06C | 2 |
| `services/allocation_ledger.py`, `services/allocation_requirements.py` | allocation of budgets to elements | requirement allocation at PDR | 2, 7 |
| `routers/exchange.py`; `spacecdf_agents/exporters/{capella,sysmlv2,reqif,ecss_10_25}` | export to Eclipse Capella, textual SysML v2, ReqIF 1.2, ECSS-E-TM-10-25 | the MBSE chapter's bridge: generate a Capella project and a SysML v2 file from the same study, open them in the open tools | 4 |
| `routers/interfaces.py`, `routers/icd_issues.py`, `services/interface_model.py`, `configs/interface_rules.yaml`, `configs/interface_requirement_templates.yaml` | N² interfaces, ICD issues, interface requirement templates | ICD lifecycle from IRD to as-built | 5 |
| `routers/change_control.py`, `routers/changes.py`, `services/change_control.py`, `routers/snapshots.py` | change proposals (ECP), seat agreement, board decision, baseline update, snapshot diff | change control and CCB worked example | 6 |
| `services/margin_policy.py`, `configs/margin_policy.yaml`, `services/ecss_margin_enforcer.py` | maturity categories and system margin by gate (D1 Table 8.4) | the same policy as D2's tracker; D2 extends it to QR/AR/FRR and to ΔV and data margins | 7 |
| `routers/gates.py`, `services/gate_evaluator.py`, `configs/gate_profiles.yaml`, `configs/gate_exit_criteria.yaml`, `configs/ecss_review_gates.yaml` | gate profiles (full ECSS MDR→FRR, ESA IOD, NASA), deliverable maturity per gate, team risk register | review packs to PDR; D2 adds the post-CDR gates' evidence | 9 |
| `routers/schedule.py`, `services/cost_engine.py` (`estimate_study_cost`, `monte_carlo`) | milestones, WBS from the product tree, long-lead items, bottom-up cost and Monte Carlo | WBS and cost for Phase B; D2 adds EVM | 11 |
| `routers/ait.py`, `services/ait.py`, `services/docx/vp.py` | model philosophy, test matrix, verification plan document | verification planning; V1 owns the campaign itself | 12 |
| `routers/fmeca.py`, `services/fmeca.py`, `routers/reliability.py` | FMECA and reliability | risk inputs; D4 owns the depth | 10 |
| `routers/se_phase.py`, `configs/se_protocol.yaml` | what each phase asks of each seat; SEMP issue record | SEMP and tailoring | 3 |

**Gap SpaceCDF leaves for D2:** no earned value; no requirement-to-config traceability against the flown
EOSAT-1 configuration; gates after CDR are profile entries without evidence checks (gate_profiles.py notes the
C2O spine stops at PDR); no margin history across phases; the server model does not suit a long Phase C–E
project kept in Git.

## 2. C2O tools proposed by this volume and since built (`tools/<name>/`, MIT, Python, YAML in, CLI, tests)

### 2.1 `tools/reqtrace` (built as part of `tools/se_trace`) — requirements and traceability baseline

- **Purpose.** Keep a requirement set as YAML under version control; check structure and quality; produce the
  RTM and verification control document; trace each requirement to the configuration key that shows compliance
  and fail when the configuration drifts.
- **Inputs.** `requirements/*.yaml` (id, text, type, level, parent, rationale, method A/T/I/R/D, level of
  verification, phase, owner, status, `config:` path + comparator + threshold, TBD/TBC flags); the configuration
  tree; optional verification evidence records.
- **Method.** Graph checks (orphans, cycles, missing parents/children, coverage per D1 §5.4.3), quality rules
  imported from SpaceCDF's `configs/requirement_rules.yaml` (no duplicate rule set), TBD/TBC register,
  `config:` evaluation (YAML key lookup and comparison), ReqIF 1.2 export compatible with SpaceCDF's importer.
- **Validation example (open, citable).** The NASA SEH App. C checklist and ECSS-E-ST-10-06C rules as test
  cases (one failing example per rule, written for the tests); ReqIF round trip through SpaceCDF
  `/import/reqif`; the X-04 EOSAT-1 seed set passing against the current configuration and failing when a value
  is perturbed in a temporary copy.
- **Chapters.** 2, 5, 6, 9, 12, 14; Appendix B.

### 2.2 `tools/margintrack` (built as part of `tools/se_trace`) — technical budgets and margins through the lifecycle

- **Purpose.** Hold mass, power, ΔV, data, link and pointing budgets per phase with their maturity categories,
  and plot margin history against the policy envelope (the "margin burn-down" used at every review).
- **Inputs.** `budgets/<budget>.yaml` per phase snapshot (items, CBE, category, measured flag); policy file
  (reuse SpaceCDF `configs/margin_policy.yaml` shape: ESA SRE-PA categories, D1 Table 8.4 ladder, GSFC
  power ladder, ESA ΔV rule); allocation per phase.
- **Method.** CBE → MEV → system margin → margin against allocation per ECSS-E-ST-10C Annex I (technical
  budget DRD) layout; policy comparison; trend plot; reads live values from `sim/configs/eosat1` and from
  `sim/tools/power_budget.py --report json` rather than copying them.
- **Validation example.** Reproduce D1's EOSat-3U Phase A budget (§8.4.2: CBE 3.68 kg → 5.30 kg, margin
  11.7 % against 6.00 kg) and UniSat-1 (25.3 %); reproduce `analysis/00_baseline_check.py` H1–H3; ESA
  SRE-PA/2011.097 rules as unit tests.
- **Chapters.** 7, 8, 9; Appendix C.

### 2.3 `tools/reviewpack` (built as `tools/review_pack`) — review data packs and earned value

- **Purpose.** Assemble the data pack for any review MDR…ELR (ECSS) or MCR…DR (NASA) from the controlled files:
  gate criteria checklist with evidence links, requirement and verification status from `reqtrace`, margins from
  `margintrack`, risk register, open RIDs/NCRs/RFWs, and an EVM status page.
- **Inputs.** Gate criteria YAML (start from SpaceCDF `configs/gate_exit_criteria.yaml` and extend with QR, AR,
  ORR, FRR, LRR, CRR, ELR, MCR from ECSS-M-ST-10C §4.4.3 and NPR 7123.1D App. G); `risks.yaml`;
  `rids.yaml`; `evm.yaml` (BAC, time-phased PV, EV and AC per WBS element).
- **Method.** Checklist evaluation; EVM (PV, EV, AC, CV, SV, CPI, SPI, EAC variants, TCPI) per NASA EVM
  Handbook; Markdown/PDF pack generated with the series' figure style.
- **Validation example.** EVM formulas against the worked example in the NASA EVM Implementation Handbook
  (NASA/SP-2018-599) [to be selected when drafting]; D2's H5 data set (CPI 0.857, EAC 1 465 kCAD); the D1
  §16.5.1 SRR checklist reproduced for EOSat-3U.
- **Chapters.** 9, 10, 11, 14, 15; Appendix D.

### 2.4 What not to build

A new MBSE tool. Chapter 4 uses Eclipse Capella and the SysML v2 Pilot Implementation (Jupyter kernel) as
they are, fed by SpaceCDF's exporters; D2 contributes only an EOSAT-1 SysML v2 textual model
(`books/D2-.../models/eosat1.sysml`) and a Capella project generated by SpaceCDF, both kept as book sources.
