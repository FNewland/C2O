# Appendix B — Requirements and Traceability Tool: User Guide and Validation Cases

This appendix specifies the requirements and traceability functions that the series' systems engineering tool provides, and the validation cases it must reproduce. TOOLS.md of this volume proposed the function under the name `reqtrace`; the C2O tool map of the series places it, with the margin tracker of Appendix C, in one package, `se_trace` (tool T1, owned by D2, used also by V1 and D4). The tool was built in December 2026 and is in `tools/se_trace` with its tests and a validation file; this appendix was written before the build, as its specification. Every number in this appendix is produced by the volume's analysis scripts, which implement the subset of the function each chapter needs; the tool's tests must reproduce the same numbers, and its `README.md` governs the command line where it differs from section B.4.

## B.1 Purpose

`se_trace` keeps a project's requirements as plain YAML files under version control, checks their structure and quality, produces the requirements traceability matrix (RTM) and the verification control document (VCD), and traces each requirement to the configuration key that shows compliance, failing when the configuration drifts from the requirement. It is meant for the Phase B to F work of a small team that keeps its baseline in Git (Chapters 2, 6 and 13); SpaceCDF (D1) covers the same ground for Phase 0 to B inside its web server and exports to the same formats.

## B.2 Inputs

### B.2.1 Requirement records

One YAML file per specification, one record per requirement. The schema follows the series convention (`schema:` line first, unknown keys are errors).

```yaml
schema: c2o.se_trace.requirements/1
spec: EOSAT1-SRS            # specification identifier (specification tree node)
requirements:
  - id: SR-DV-001
    text: >-
      The propulsion subsystem shall provide a total velocity change capability of
      at least 65.76 m/s, of which at least 40 m/s shall remain reserved for disposal
      from mid-mission.
    type: performance         # functional | performance | interface | operations | design | ...
    level: system             # mission | system | subsystem | interface | operations
    parent: [MR-003]
    rationale: >-
      2-year active phase plus disposal flown as 20-minute iodine arcs (prop.yaml
      budget, 2026-12-04), with the EOSAT-1 rule of +5 % Phase C margin and +10 %
      operations reserve. Was 64.1 m/s and 38 m/s before ECR-006.
    method: [A]               # any of A, T, I, R, D
    verification_level: system
    closes_at: CDR            # CDR | QR | AR | ORR | CRR
    owner: propulsion lead
    status: closed            # draft | baselined | closed | closed-rfd | closed-rfw | closed-ops | open
    tbx: []                   # list of {kind: TBD|TBC, field, due}
    config:                   # optional trace to the configuration
      - key: subsystems/prop.yaml#propellant_mass_kg
        derive: rocket_equation(isp=subsystems/prop.yaml#isp_s, dry=subsystems/prop.yaml#sc_dry_mass_kg)
        compare: ">="
        threshold: 65.76
        unit: m/s
```

### B.2.2 Evidence records

```yaml
schema: c2o.se_trace.evidence/1
evidence:
  - id: EV-PWR-0007
    requirement: SR-PWR-001
    kind: analysis            # test | analysis | inspection | review | demonstration
    document: analysis/ch13_power_budget_run.json
    tool: sim/tools/power_budget.py
    configuration_tag: d2-ar-2026-05-11
    result: pass
    produced_by: power lead
    checked_by: systems lead
```

## B.3 Checks

**Structure.** Every requirement has a unique identifier, a parent (except mission requirements) and at least one method; no cycles in the parent graph; every parent exists.

**Coverage.** Upward coverage is the share of non-mission requirements with a valid parent; downward coverage is the share of requirements at a level above the lowest that have at least one child; verification coverage is the share with a method and a closure stage. Orphans (no parent) and widows (no child where one is expected) are listed. The definitions follow Chapter 2 and D1 §5.4.3.

**Quality.** The quality rules are imported from SpaceCDF's `configs/requirement_rules.yaml` so that the two tools apply one rule set: one "shall" per requirement, no unbounded terms ("adequate", "as required"), every number with a unit, every threshold with a comparator. Chapter 2 compares these rules with the NASA SEH Appendix C checklist and ECSS-E-ST-10-06C.

**TBD/TBC register.** Every open TBD or TBC with its due review; the count per review is the burn-down plotted in Chapter 2.

**Configuration trace.** For each `config:` entry the tool reads the key, applies the derivation if one is given, compares with the threshold and reports pass or fail with the value found. A failing trace fails the run (non-zero exit status), so the check can run on every change to the configuration.

**VCD roll-up.** Lines by level and method, planned closure by stage, closure achieved by each review, state at a chosen review, and the lists of lines closed with a deviation, a waiver or an operating rule and of lines still open (Chapter 13).

## B.4 Command line (proposed)

```
c2o-se_trace check   --input requirements/ --eosat1 sim/configs/eosat1
c2o-se_trace rtm     --input requirements/ --format md
c2o-se_trace vcd     --input requirements/ --evidence evidence/ --at AR --format md
c2o-se_trace trace   --input requirements/ --eosat1 sim/configs/eosat1 --fail-on-drift
c2o-se_trace export  --input requirements/ --format reqif
```

## B.5 Validation cases

Each case states its inputs, the expected result and the script that produces the expected result today.

**Table B.1** — Validation cases for the requirements and traceability functions.

| Case | Inputs | Expected result | Produced today by |
|---|---|---|---|
| B-1 Requirement baseline counts | EOSAT-1 requirement set (X-04) | 205 requirements: 10 mission, 50 system, 100 subsystem, 25 interface, 20 operations | `analysis/ch09_reviews.py` (9A) |
| B-2 ΔV trace passes | SR-DV-001; prop.yaml as configured | capability 354.3 m/s ≥ 65.76 m/s: pass | `analysis/ch13_verification.py` (13E); Chapter 2 |
| B-3 ΔV trace fails on drift | SR-DV-001; temporary copy with `propellant_mass_kg` = 0.068 kg | capability 64.6 m/s < 65.76 m/s: fail, non-zero exit | Chapter 2 worked example 2C (`analysis/ch02_dv_trace.py`) |
| B-4 Timer traces | OR-001, OR-002 | 1800 s and 86 400 s found, pass | `analysis/ch13_verification.py` (13C) |
| B-5 Parent not satisfied | OR-001 traced to SR-CDS-001 (45 min) | child passes, parent fails by 900 s; both reported | `analysis/ch13_verification.py` (13C) |
| B-6 VCD roll-up at AR | 30-line sample of Chapter 13 | 20 due by AR, 14 closed (70.0 %), 1 RFD, 1 operating rule, 6 open, 3 in orbit | `analysis/ch13_verification.py` (13A) |
| B-7 Quality rules | one failing example per rule (written with the tests) | each example fails exactly its rule | to be written with the tool |
| B-8 ReqIF round trip | EOSAT-1 set exported and re-imported through SpaceCDF | field-by-field comparison as Chapter 4 reports | Chapter 4 (`analysis/ch04_exchange_audit.py`) |

*[Source: the scripts named in the table; X-04; Chapters 2, 4, 9 and 13]*

Case B-3 shows what the configuration trace catches and what it does not. With the former monopropellant module a 20 g change in the propellant load, well inside what a careless edit could produce, broke the ΔV requirement. With the iodine thruster the trace fails only when 310 g of the 378 g are removed, so it guards against gross errors alone; the propulsion requirements that a careless edit could break are the ones written in starts and firing hours, which D2-DR-20 asks the project to add.

## B.6 What the tool does not do

It does not replace the engineering judgement that writes a requirement, chooses its method or accepts its evidence; it makes the state of those judgements visible and catches the mechanical failures (a missing parent, a unit-less number, a configuration value that no longer meets its threshold). It also does not hold design models; Chapter 4's SysML v2 and Capella models remain the place for structure and behaviour, and the tool's ReqIF export is the bridge.
