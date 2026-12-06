# C2O workflow, mission context and navigation

Design study for Franz Newland, 4 December 2026. Nothing here is built: this document and the
clickable mockups in `mockups/` are for review before any product code changes. Screenshots are in
`screenshots/`. Open any mockup in a browser straight from disk (no network needed); every page has
Dark | Light and EN | FR switches, and the pages link to each other.

| Mockup | What it shows |
|---|---|
| `mockups/space_dashboard.html` | c2o.live for a signed-in team member: context bar, lifecycle timeline, progress by part and stage, open items, baselines, next simulator slot |
| `mockups/tool_thermnet.html` | A tool page (thermnet) with seeded inputs, a proposed baseline to approve, upstream and downstream links, and the approval dialog |
| `mockups/planner_tree.html` | The planner with a product-tree panel, subsystem swimlanes and the Phase E steps |
| `mockups/navigator.html` | The product tree and phase navigator, with one element followed across the lifecycle |
| `mockups/instructor_spaces.html` | Instructor view: all mission spaces, and the class-list upload that creates accounts and fills spaces |
| `mockups/timetable.html` | The simulator timetable (instructor week view, slot editor) and what a team sees about its next slot |

How the study was done: I read the tool map, every tool's README and examples, the c2o_web
front-end, SpaceCDF's server routers and gate configuration, the EOSAT-1 configuration, the series
baseline and D2 chapters 1, 6 and 8. I ran the simulator, MCS, planner, wall, welcome page and the
tools web front-end locally and took screenshots of the current screens
(`screenshots/current_*.png`). SpaceCDF's front-end was not started: it needs `npm install`, which
needs the network, so its UI is described from the source.

---

## 1. Findings

1. **A team's own design can already reach most tools.** Every tool takes `--eosat1 PATH` and reads
   values by reference (`{eosat1: subsystems/eps.yaml:battery.capacity_wh}`). SpaceCDF's simulator
   export (`GET /api/studies/{id}/export/sim-config.zip`) writes a directory with the same layout as
   `sim/configs/eosat1`. Pointing the tools at a team's exported directory instead of EOSAT-1 is the
   largest seed in the whole chain. It needs a per-space configuration root in c2o_web; the tools
   themselves need no change.
2. **There is no team-level store.** c2o_web workspaces are per person and are deleted 7 days after
   the last change (runs after 48 h). SpaceCDF studies are shared but carry no link to a team or to
   tool results. An approved thermal case or a test report has nowhere to live for a whole term.
   The mission space (section 6) is that store.
3. **Three lifecycle vocabularies.** The welcome page has 7 stages (Design … Review), c2o_web's
   `chain.py` has 8 different ones (Concept design, Requirements, Space environment, …), and
   SpaceCDF has phases and gate ids (`phase_b1`, `srr`, …). The sim has a fourth axis, the on-board
   phase (PRE_SEPARATION … NOMINAL). One shared file should define all of them and the mapping.
4. **One broken seam.** `ait_kit report` writes `c2o.ait_kit.evidence/1`; `se_trace` reads only
   `c2o.se_trace.evidence/1` and skips any other schema in an evidence directory without a message.
   Test results therefore never reach the VCD. `mfg handover` already writes the se_trace schema.
5. **Hand-typed values that a tool now computes.** `testlevels/examples/eosat1/eosat1_tvac_protoflight.yaml`
   carries the battery and OBC predicted ranges by hand with `[ASSUMPTION V1-X06] … to be replaced
   by S2`; thermnet now produces those extremes. `dvbud` takes ρ = 6.45e-13 kg/m³ by hand where
   orbenv computes it. These are the first seeds to wire.
6. **Defaults to approve already exist and are labelled.** The series baseline marks every line
   "AUTHOR TBC"; testlevels marks rows `C` / `[TO CONFIRM]`; se_trace ships named margin policies;
   powerbal labels `[ASSUMPTION]`; D2's extensions X-01 to X-11 are "proposed". Each is a ready-made
   "proposed baseline with provenance". SpaceCDF already has seats, ownership with pending changes,
   gate states with baselines (`baseline_kinds: srr functional, pdr allocated, cdr product …`), a
   change-control flow with impact preview, and frozen studies. The approval pattern in section 3
   reuses these.
7. **The planner has the hierarchy data and does not show it.** Every activity type lists
   `requires_subsystems`; procedures carry `category: leop | commissioning | nominal` and
   `required_positions`; the MCS has a subsystem rail and a four-question strip ("Can I see it?
   Can I talk? Is it well? What's next?"). The planner groups constraint checks by subsystem but its
   timeline has one "Activities" row. Subsystem swimlanes need no new data.
8. **The four-question strip is the right pattern for the context bar.** The MCS strip already
   answers "where am I" for operators; the same shape, with lifecycle questions, works on every
   screen (section 5.1).
9. **Colour conflict.** The tokens describe the eight categorical colours as subsystem identity; the
   new welcome page uses them for the seven stages. Both cannot hold once a page shows stages and
   subsystems together. The mockups keep categorical colour for subsystems (always with a letter
   badge) and draw stages and phases in neutral ink with the accent for "now".
10. **French register.** `portal_redesign/README.md` says the new strings use Canadian usage; the
    project decision (Oct 2026) is international French. Worth a check before more strings are
    written.

---

## 2. The data thread

### 2.1 Every tool and screen, inputs and outputs

Status of each tool today: **built** = package with CLI, tests and examples; **in progress** = code
present, being built by other agents (no README yet); **planned** = map only.

| Tool or screen | Stage | Main inputs | Main outputs | Today |
|---|---|---|---|---|
| SpaceCDF | Design (0, A, into B) | mission need, objectives, equipment KB | requirements (RTM csv, ReqIF), budgets (mass, power, link, data, pointing, cost), product tree, FMECA, ICDs, SysML v2 / 10-25 JSON, gate criteria, sim config export, test plan, thermal report | built |
| se_trace | Detailed design → all | requirement YAML, budgets, margin policy, evidence files, SpaceCDF rtm.csv / ReqIF | RTM, configuration traces, VCD, test matrix, margin report, ReqIF / sdoc | built |
| review_pack | Review | review type, gate criteria (incl. SpaceCDF import), se_trace data, results register with input hashes, risks, EVM | data pack, RID sheet, stale-result list | in progress |
| struct | Detailed design | mass properties, launch environment, geometry | loads, MoS, modal estimate, random response | built |
| fe_bridge | Detailed design | geometry, loads | FE results back to struct | in progress |
| thermnet | Detailed design | tcs.yaml network, orbit, environment case, dissipation, heaters | node extremes hot/cold with margins, heater duty, ESATAN export | built |
| powerbal | Detailed design | eps.yaml, orbit, loads, radiation fluence | array sizing, energy balance, DoD, cycle life, EOL | built |
| adcsbud | Detailed design | mass properties, geometry, orbit, density | disturbance torques, momentum, actuator sizing, pointing budget | built |
| gnc_lab | Detailed design | aocs.yaml, actuator sizing | controller and estimator design, `aocs.yaml` overlay for the sim | in progress |
| dvbud | Detailed design | prop.yaml, orbit, density | Δv and propellant budget, disposal | in progress |
| orbenv, radenv, mmod | Detailed design | orbit, solar activity | density, AO, lifetime; dose, SEE, fluence; flux, impact risk | in progress |
| sclink, optpay | Detailed design | ttc.yaml, payload.yaml, orbit, ground stations | link budget, data volume; GSD, SNR, data rate | in progress |
| dependability | Detailed design | failure catalogue, parts | FMECA, RBD, parts count, derating | in progress |
| pcb, harness, fpga_flow, fsw_kit | Build | power tree, lines, HDL, TM/TC catalogue | stack-ups, harness lines, SEU budget, dictionary diff | in progress |
| mfg | Build | BOM, KiCad exports, harness list | as-built record, travellers, procurement, handover (se_trace evidence) | in progress |
| fsw_sil | Test | flight software, simulator | SIL test results | in progress |
| testlevels | Test | launch environment, predicted temperatures, mass | random, sine, shock, TVAC levels and margins | built |
| ait_kit | Test | operations cards, TM/TC catalogues, test levels, as-run logs | procedures (MCS canonical form), test reports, NCRs, evidence | built (core) |
| launch_if | Launch | dispenser spec, mass properties, test levels | compliance matrix, procurement sheet | in progress |
| compliance | Review | SpaceCDF disposal, orbenv, mmod | debris-mitigation report | planned |
| Simulator, MCS, planner, wall, radio, delayed TM, orbit tools, docs | Operate | `sim/configs/<mission>` | telemetry, pass logs, plans, events, dumps | built |

### 2.2 Edges (which output seeds which input)

**E** = works today; **S** = small change (both sides exist; an adapter, a key mapping or a
"use upstream value" step is missing); **N** = new work.

| # | From (output, field) | To (input) | Status | What is missing |
|---|---|---|---|---|
| 1 | SpaceCDF `export/rtm.csv`, ReqIF | se_trace `import_spacecdf_rtm`, `from_reqif` | E | nothing; run it per space |
| 2 | SpaceCDF `configs/gate_exit_criteria.yaml` | review_pack `gates.import_spacecdf` | E | nothing |
| 3 | SpaceCDF sim-config export (whole directory) | every tool's `--eosat1 PATH` and `{eosat1: …}` references | S | per-space config root in c2o_web and the CLI default; export at each baseline |
| 4 | SpaceCDF rollup: mass and power budget lines, design life, P_sun / P_ecl | se_trace `c2o.se_trace.budget/1`; powerbal `sizing` (`p_sun`, `p_ecl`, `t_sun`, `t_ecl`) | S | a budget exporter in SpaceCDF (rollup to budget YAML) |
| 5 | SpaceCDF equipment limits (operating ranges) | thermnet `limits {node: [lo, hi]}`; testlevels `units[].limits` | S | node-to-equipment mapping (by CI number) |
| 6 | thermnet node extremes (`hot`, `cold` per node) | testlevels `thermal` `units[].predicted` | S | result-to-case seed; removes the V1-X06 assumption |
| 7 | testlevels TVAC profile (plateaus, cycles, dwell) and random/sine levels | ait_kit `procedure` test configuration; launch_if levels check | S / N | ait_kit has no environmental-test procedure type yet (N); launch_if S |
| 8 | struct loads, modal estimate | testlevels sine notching; launch_if; fe_bridge | S | key mapping |
| 9 | orbenv density (case: solar activity) | dvbud `drag.rho`; adcsbud drag torque density | S | dvbud takes ρ by hand today |
| 10 | radenv mission fluence | powerbal `radiation` (input exists); fpga_flow SEU rate | S | seed step only |
| 11 | adcsbud wheel capacity, MTQ dipole | gnc_lab actuator limits | S | key mapping |
| 12 | dvbud Δv lines and disposal | se_trace dv budget; compliance; gnc_lab manoeuvre planning | S | dv budget exporter |
| 13 | gnc_lab `export` (gains, sensor noise) | sim `aocs.yaml` overlay | E | an approval step before it enters a configuration |
| 14 | sclink rate tiers, optpay data volume | `ttc.yaml tm_rate_tiers`, `payload.yaml image_size_mb` → planner budgets | S | config overlay as for gnc_lab |
| 15 | SpaceCDF FMECA; sim `fdir/`, failure catalogue | dependability `fmeca` | S | importer |
| 16 | dependability FMECA items | se_trace requirements and risks | S | listed in `chain.py`, no exporter |
| 17 | pcb power tree | harness lines | S | listed in `chain.py` |
| 18 | harness lines and ICD | mfg `c2o.mfg.harness/1` | S | harness does not write the mfg schema |
| 19 | harness ICD (connectors, pin-outs) | ait_kit harness continuity and isolation tests | N | new procedure type |
| 20 | mfg as-built (serials, measured mass, `configuration_tag`) | ait_kit item under test; launch_if `massprops` | S | key mapping |
| 21 | mfg handover evidence | se_trace evidence | E | nothing |
| 22 | ait_kit report evidence | se_trace VCD | S | schema mismatch (finding 4): accept `c2o.ait_kit.evidence/1` or write the se_trace schema |
| 23 | se_trace VCD, margins | review_pack | E | nothing |
| 24 | any tool result with inputs hash | review_pack stale-result list | E | results must be registered per space |
| 25 | fsw_sil results | ait_kit | S | listed in `chain.py` |
| 26 | final design (SpaceCDF export + approved overlays) | `sim/configs/<mission>` for operations | E / S | export exists; the merge of overlays and its approval do not |
| 27 | sim configs | MCS, planner, wall | E | nothing |
| 28 | MCS pass logs, events, commissioning card results | review_pack CRR evidence; se_trace in-orbit closure (`open-iov`) | N | ops results register per space |
| 29 | planner budgets (SoC, storage) and pass statistics | O1 volume, review_pack ORR | N | export |

```mermaid
flowchart LR
  classDef ops fill:none,stroke-dasharray:0
  SC[SpaceCDF<br/>Phase 0/A]
  CFG[(Space config<br/>sim-config layout)]
  SE[se_trace]
  RP[review_pack]
  ST[struct]
  FE[fe_bridge]
  TN[thermnet]
  PB[powerbal]
  AD[adcsbud]
  GN[gnc_lab]
  DV[dvbud]
  OE[orbenv]
  RE[radenv]
  MM[mmod]
  LK[sclink]
  OP[optpay]
  DP[dependability]
  PCB[pcb]
  HN[harness]
  FP[fpga_flow]
  MF[mfg]
  SIL[fsw_sil]
  TL[testlevels]
  AIT[ait_kit]
  LI[launch_if]
  CP[compliance]
  OPS[Simulator, MCS,<br/>planner, wall]

  SC -->|1 RTM, ReqIF| SE
  SC -->|2 gate criteria| RP
  SC -.->|3 sim-config export| CFG
  CFG -.->|3 values by reference| TN & PB & AD & ST & LK & OP & DV
  SC -.->|4 budgets| SE
  SC -.->|4 P_sun, P_ecl| PB
  SC -.->|5 unit limits| TN
  TN -.->|6 node extremes| TL
  TL -.->|7 levels| LI
  TL ==>|7 TVAC procedure| AIT
  ST -.->|8 loads, modes| TL
  ST -.-> FE
  OE -.->|9 density| DV
  OE -.->|9 density| AD
  RE -.->|10 fluence| PB
  RE -.->|10 SEE| FP
  AD -.->|11 actuators| GN
  DV -.->|12 dv budget| SE
  DV -.-> CP
  GN -->|13 aocs overlay| CFG
  LK -.->|14 rate tiers| CFG
  OP -.->|14 image size| CFG
  SC -.->|15 FMECA| DP
  DP -.->|16 items| SE
  PCB -.->|17 power tree| HN
  HN -.->|18 lines| MF
  HN ==>|19 harness tests| AIT
  MF -.->|20 as-built| AIT
  MF -.->|20 mass props| LI
  MF -->|21 evidence| SE
  AIT -.->|22 evidence| SE
  SE -->|23 VCD, margins| RP
  SIL -.->|25| AIT
  MM -.-> CP
  OE -.-> CP
  CFG -->|26, 27 flies| OPS
  OPS ==>|28 pass logs, card results| RP
  OPS ==>|28 in-orbit closure| SE
```

Solid arrows work today, dashed arrows need a small change, thick arrows need new work.

### 2.3 How a seed works

A seed is a value copied from an upstream result or baseline into a downstream case file, with its
source kept beside it. The mechanism reuses what the tools already have:

* Case files already accept `{eosat1: file.yaml:key}`. Add one more reference form,
  `{from: <tool>:<CI>:<result key>}` (for example `{from: thermnet:1600-TH-CASES:nodes.battery.hot}`),
  resolved by c2o_core against the space's results register. The tool never reaches into another
  tool's code; the register holds the result files and their input hashes.
* c2o_web shows each seeded input with its source, the baseline it belongs to and a status
  (current, stale, inherited from the worked example, overridden). An override stays in the case file
  with the person's name and reason. See `mockups/tool_thermnet.html`.
* When an upstream value changes after a run, every result that used it turns **stale**, using the
  inputs-hash comparison review_pack already does. Stale results appear in the space's open items and
  on the tool page.

### 2.4 The five seeds to wire first

1. SpaceCDF sim-config export → every tool (edge 3). One change makes a team's design the input of
   the whole detailed-design stage.
2. SpaceCDF budgets → se_trace budgets and the powerbal sizing case (edge 4).
3. thermnet node extremes → testlevels TVAC predicted ranges → ait_kit TVAC procedure (edges 6, 7).
4. ait_kit and mfg evidence → se_trace VCD → review_pack (edges 21 to 23), starting with the schema fix.
5. orbenv density → dvbud and adcsbud (edge 9), then gnc_lab, sclink and optpay overlays into the
   configuration that flies (edges 13, 14, 26).

---

## 3. Baselines to approve

### 3.1 Where sensible defaults already exist

| Source | Example | Offered to the team as |
|---|---|---|
| EOSAT-1 configuration (`sim/configs/eosat1`) | thermal network, battery, wheel set, stations | "inherited from the worked example, not reviewed" until a seat approves it for the team's mission |
| Series baseline (`books/kit/EOSAT1_SERIES_BASELINE.md`, all AUTHOR TBC) | protoflight model philosophy, 3-year sizing case, 2.5 mm Al shielding | a proposed decision with its basis column as provenance |
| D2 extensions X-01 to X-11 | ~200-requirement seed set (X-04), review schedule (X-07), configuration baselines (X-10), risk seed (X-09) | proposed requirement baseline and risk register for a space started from EOSAT-1 |
| Standards' default levels | testlevels GEVS / ECSS rows, se_trace margin policies, thermnet environment presets | proposed test levels, margin policy and design cases, each row with its clause; rows with status `C` stay flagged "to confirm" |
| SpaceCDF outputs | budgets, equipment, product tree, FMECA, ICDs, gate criteria | the team's own Phase A results, proposed into the functional and allocated baselines |
| Tool defaults labelled `[ASSUMPTION]` | MPPT 0.97, uncertainty margins | proposed values in the same panel, marked as assumptions |

### 3.2 The pattern: propose, then approve, modify or reject

Every proposed baseline item is shown in the same panel (mockup: "Proposed baseline: thermal design
cases"): the values, a provenance column per value, the configuration item it belongs to, the
baseline it is proposed for, and three actions.

* **Approve** records the item at its version in the named baseline.
* **Modify** opens the values for edit; saving records "approved with changes" and keeps both the
  proposed and the approved values.
* **Reject** records the decision and a reason; the item stays open and the tool shows it as blocked
  downstream.

A rationale is always required. The record links the evidence automatically (run id, inputs hash,
source documents).

### 3.3 Who may approve

| Situation | Who decides | Mirrors |
|---|---|---|
| Developmental work between gates, inside one seat's area | the owning seat holder | D2 §6.1.2 developmental configuration; SpaceCDF ownership rule |
| An item entering a baseline at a gate (functional at SRR, allocated at PDR, product at CDR, as-built at AR, operational at ORR) | owning seat + Team lead (or Systems seat) | SpaceCDF gate review actions are Team leader or instructor |
| A change to an item already in a baseline | change request → SpaceCDF change control (`/changes/{id}/control`: impact preview, affected seats agree, Team leader or instructor decides) | ECSS-M-ST-40C change control |
| Anything, or an override | instructor (recorded as instructor approval, visible to the team) | SpaceCDF instructor role |
| Students' view-only roles (Observer, Customer) and alumni | cannot approve | SpaceCDF roles |

Roles come from the space roster (section 6) and SpaceCDF seats; one person may hold several seats,
as SpaceCDF allows.

### 3.4 What an approval records

```yaml
schema: c2o.context.approval/1
id: APR-0042
space: boreale
ci: 1600-TH-CASES          # configuration item (product-tree number + item)
version: 1
baseline: AB-1              # allocated baseline, proposed for PDR
element: "1600"
phase: B
decision: approved          # approved | approved_with_changes | rejected
changes: []                 # [{key, proposed, approved}]
proposed_by: c2o-seed       # or a person
sources:                    # provenance of each proposed value
  - {kind: standard, ref: "ECSS-E-ST-10-04C", key: solar_flux}
  - {kind: spacecdf, study: 8f2c…, rev: 15, key: orbit.altitude}
  - {kind: eosat1, file: subsystems/tcs.yaml, key: network, blob: 8957abe…}
evidence:
  - {tool: thermnet, run: 1733338920-9c41e0aa12bf, inputs_sha: 9c41e0…}
decided_by:
  - {person: lchen@c2o.live, seat: thermal, role: student, at: 2026-12-04T15:10:00Z}
  - {person: amartin@c2o.live, seat: team_leader, role: student, at: 2026-12-04T15:31:00Z}
rationale: "Hot and cold cases bound the 540 km orbit; environment from NASA/TM-2001-211221."
actions:                    # optional: open findings carried with the decision
  - id: A-16                # unique in the space; a merged action keeps the lowest id
    owner: Payload seat     # a seat that signed, or one the deciding seats assigned
    assigned: true          # optional: the owner did not sign
    due: CDR                # the review gate by which it closes
    merges: [A-25]          # optional: ids folded into this one (never reused)
    text: {en: "Decide on a survival heater.", fr: "Décider d'un réchauffeur de survie."}
supersedes: null
content_sha: 3b7d…          # digest of the approved values
```

`decision` stays one of three values: an approval with open findings is `approved` with
`actions`, and each action names its owner and its gate. Observations about the tools that no seat
of the team can close are not actions; they go in the step's notes (worked example: "platform
notes", `P-nn`). `c2o_core.mission` checks the action fields of a package.

### 3.5 How this ties to ECSS-M-ST-40 and se_trace

* **Identification.** The CI id is the product-tree number plus an item name (`1600-TH-CASES`),
  following D2 Worked Example 8A (`1230-PFM` style). Versions are integers per CI.
* **Control.** Before a baseline exists: propose and approve. After: SpaceCDF's change-control flow,
  which already updates the study baseline on approval.
* **Status accounting.** The space keeps an append-only approvals log and, per baseline, a manifest
  of CI versions and their digests, as in D2 Worked Example 6D. A Git repository per space gives
  this for free (one commit per approval, a tag per baseline: `AB-1`, `PB-1`); this is the
  configuration practice D2 Chapter 6.4.1 teaches.
* **Audit.** review_pack's stale-result check compares each result's inputs hash with the baseline;
  se_trace's requirement status vocabulary (`draft`, `baselined`, `closed`, …) already matches.
  Approved budgets and evidence are written as se_trace files in the space repository, so `c2o-se_trace
  vcd --at PDR` runs on the space directly.

---

## 4. The shared mission context

### 4.1 The two navigation axes

**Lifecycle axis** (ECSS-M-ST-10C, as D2 Table 1.1):

| Phase | Reviews | Baseline set | c2o.live stage |
|---|---|---|---|
| 0 Mission analysis | MDR | mission | 1 Design |
| A Feasibility | PRR | mission | 1 Design |
| B Preliminary definition | SRR, PDR | functional (SRR), allocated (PDR) | 2 Detailed design |
| C Detailed definition | CDR | product | 2 Detailed design, 3 Build starts |
| D Qualification and production | QR, AR, ORR | as-built (AR), operational (ORR) | 3 Build, 4 Test, 5 Launch starts |
| E Utilisation | FRR, LRR, CRR, ELR | | 5 Launch, 6 Operate |
| F Disposal | MCR | | 7 Review |

Phase E has three steps, read from telemetry: on-board phases 0 to 4 (PRE_SEPARATION to LEOP) are
**LEOP**, 5 is **Commissioning** (ends at the CRR), 6 NOMINAL is **Routine**. Procedure categories
`leop`, `commissioning`, `nominal` follow the same split.

"Review" is the odd stage: reviews happen at every gate. The mockups draw reviews as diamonds on
the phase timeline and keep stage 7 for Phase F, compliance and the end-of-life review. That is a
decision for you (section 11).

**Product axis** (ECSS-M-ST-10C product tree; SpaceCDF levels 0 to 4: Mission, Segment,
System/element, Subsystem, Equipment):

```
0000 Mission BOREAL-1
 1000 Space segment (the spacecraft, D2 Worked Example 8A numbering)
   1100 Structure and mechanisms … 1800 Payload      level 2, 8 elements
   1110 … 1840                                       level 3, 31 items (units)
   parts                                             level 4, from mfg BOMs
 2000 Ground segment (proposed numbering)
   2100 Ground stations (Iqaluit, Troll, Svalbard, Inuvik, O'Higgins)
   2200 Mission control (TM/TC database, procedures)
   2300 Mission planning   2400 Flight dynamics
 3000 Launch segment (proposed): 3100 dispenser interface
```

### 4.2 Context held for each space

| Field | Example | Source of truth |
|---|---|---|
| space | `boreale` | space registry |
| mission | BOREAL-1, product tree, CI numbering | SpaceCDF study (tree) + context service (number mapping) |
| phase, next gate, gate states | B, PDR, 9 of 14 must-pass | SpaceCDF `gate_states` |
| baselines | FB-1 approved, AB-1 draft | space repository tags + approvals log |
| on-board phase (ops only) | 5 COMMISSIONING | MCS telemetry |
| open items | approvals waiting, blocked, stale | computed by the context service |
| selected element | 1600 | **the URL**, per tab, never stored server-side |

### 4.3 The context service

A small HTTP service on the ground VM (`c2o-context`, MIT, in `shared/` beside the tokens), next to
the welcome page and the tools host. GPL sim code and MIT tools talk to it only over HTTP, so the
licence boundary in TOOL_MAP §1.8 holds.

```
GET  /api/me                                   person, roles, spaces
GET  /api/spaces                               spaces the person may see
GET  /api/spaces/{sid}                         name, mission, members, seats, state (active | archived)
GET  /api/spaces/{sid}/context                 phase, gate, baselines, on-board phase, counts of open items
GET  /api/spaces/{sid}/tree                    product tree with CI numbers and per-element status for a phase
GET  /api/spaces/{sid}/progress?phase=B        the stage × element matrix of the dashboard
GET  /api/spaces/{sid}/items                   open items (approvals, blocked, stale)
GET  /api/spaces/{sid}/seeds?tool=thermnet&el=1600   upstream values for a case, with sources
POST /api/spaces/{sid}/results                 a tool registers a run (CI, element, inputs hash, files)
POST /api/spaces/{sid}/proposals               propose a baseline item
POST /api/spaces/{sid}/proposals/{id}/decision approve | approve_with_changes | reject (+ rationale)
GET  /api/spaces/{sid}/baselines               baselines and their manifests
GET  /api/spaces/{sid}/events                  server-sent events: context changed (for live bars)
GET  /api/spaces/{sid}/slot                    current and next simulator slot (section 7)
# instructor
POST /api/roster/import?apply=0|1              class-list CSV (section 6.2)
POST /api/spaces                               {name, mission, from: eosat1 | blank}
POST /api/spaces/{sid}/archive                 freeze, export, alumni read-only
GET/PUT /api/timetable                         slots (section 7)
```

Storage per space on the ground VM data disk:

```
/srv/c2o/spaces/<sid>/
  space.yaml                 name, mission, created_from, members and roles, SpaceCDF study id
  repo/                      Git: requirements/, budgets/, evidence/, approvals/, cases/, baselines manifest
  results/<tool>/<run id>/   registered runs (files + inputs hash), referenced from repo/
  sim/states/                saved simulator states at the end of each slot
  sim/archive/               MCS TM archive, pass logs, plans of the space's slots
  exports/                   sim-config exports per baseline, course-end package
```

### 4.4 URL scheme

Every app accepts the same query parameters, so a link carries the context:

| Parameter | Meaning |
|---|---|
| `space=boreale` | mission space (required once signed in to more than one) |
| `el=1600` | selected product-tree element (CI number) |
| `phase=B` | phase being viewed; absent means the space's current phase; another phase is shown read-only with a banner ("looking back at Phase A") |

Examples: `https://tools.c2o.live/thermnet?space=boreale&el=1600`,
`https://design.c2o.live/?space=boreale&el=1230` (SpaceCDF opens the study at that element),
`https://mcs.c2o.live/?space=boreale&el=1400` (opens the AOCS page),
`https://planner.c2o.live/?el=1400`. A short form `https://c2o.live/s/boreale/1600/thermnet`
redirects to the long one.

### 4.5 How each app reads and shows it

| App | Reads | Shows |
|---|---|---|
| c2o.live (welcome page) | `/context`, `/progress`, `/items`, `/slot` | the space dashboard (section 5.4); the current 7-stage page stays as the "all tools" view |
| SpaceCDF | `/context` (and writes gate states, which it owns) | context bar above its app bar; `el` selects the element in the level workbench |
| Tool pages (c2o_web) | `/context`, `/tree`, `/seeds`; writes `/results`, `/proposals` | context bar, tree panel, seeded inputs, approval panel, flow strip |
| MCS | `/context`, `/slot`; on-board phase from its own telemetry | context bar in operations form (section 5.1); `el` opens the subsystem page |
| Planner | `/context`, `/slot`, product tree | tree panel, subsystem lanes, Phase E steps |
| Wall (public, no sign-in) | the slot only | phase and on-board phase; no space or person names (it is public) |

---

## 5. Interface design

All mockups use only the C2O tokens (`shared/ui-tokens/c2o.tokens.json`, converted to CSS
variables by the mockup builder), the four type sizes and the state treatments of
`docs/ui/C2O_UI_BRIEF.md`. IBM Plex is not embedded in the mockups (no network), so they fall back
to the system sans and mono.

### 5.1 The context bar (every screen)

![Context bar and dashboard, dark](screenshots/space_dashboard_dark_en.png)

Four cells under the app bar, in the shape of the MCS strip:

| Cell | Design screens | Operations screens |
|---|---|---|
| Where in the lifecycle? | phase and its name, last and next gate, must-pass count, a seven-segment phase bar | Phase E step from telemetry ("Commissioning · on board: phase 5 · 8 of 13 COM cards") |
| Which part? | product-tree breadcrumb (each crumb opens the navigator), owner seat, CI, requirements allocated | breadcrumb of the subsystem in view, position held |
| Which baseline? | last approved baseline and the one in work | the operational baseline and configuration tag being flown |
| What's next? | the next action for this person and the counts of blocked, stale and waiting items | next pass and next card |

The app bar keeps the existing controls (logbook, Dark | Light, EN | FR) and adds the space
selector. The bar is a `nav` landmark; each cell's question is its label. Long text truncates with
the full text available to screen readers and on focus.

### 5.2 Product-tree navigator

![Navigator](screenshots/navigator_dark_en.png)

A WAI-ARIA tree (arrow keys, Enter selects, typing filters) with CI numbers, letter badges in the
subsystem colour and a status dot per element for the phase in view. Selecting an element updates
the breadcrumb and the URL. The full navigator page adds the phase rail, "what this phase asks of
this element" (tasks with their tool and status) and the element across all phases (which tools act
on it, phase by phase). The same tree, narrowed, sits in the left panel of the tool pages and the
planner.

### 5.3 Phase timeline

Seven columns 0 to F, reviews as diamonds (filled when passed, accent outline for the next), the
current phase washed in the accent, and the seven c2o.live stages drawn below as spans. Phase E
lists its three steps. In operations the same rail sits in the planner's side panel as "Phase E
steps".

### 5.4 "Where am I" on c2o.live (the space dashboard)

The signed-in home page of a team member (mockup `space_dashboard.html`):

* the lifecycle timeline with "today";
* **progress by part and stage**: rows are the product tree to level 2 plus ground and launch
  segments; columns are the seven stages; each cell is a link to the tool at that place and reads
  Approved, In work, Review (approval waiting), Blocked, Stale or Not started; cells of stages that
  open at a later gate are hatched with "opens at CDR";
* open items, grouped: awaiting your approval, blocked (with the missing input), stale (with what
  changed);
* baselines with their state;
* the team's next simulator slot.

The current seven-stage page stays as the catalogue of tools ("all tools"), reached from the app bar.

Dashboard in French: `screenshots/space_dashboard_dark_fr.png`; at 390 px:
`screenshots/space_dashboard_dark_en_390.png` (the progress table scrolls inside its panel).

### 5.5 Accessibility (WCAG 2.2 AA)

* axe-core 4.x (wcag2a, 2aa, 21a, 21aa, 22aa) on all six mockups, dark and light: no violations
  after one fix (radio-button target size on the timetable).
* Status always carries text and a shape (check, flag, warning triangle, dashed outline for
  stale), never colour alone; subsystem colours always come with a letter badge.
* Trees, tables with captions or headers, ordered lists for phases and steps; `aria-current` marks
  the current phase, step and breadcrumb item.
* Keyboard: skip link, tree arrow keys, dialogs are native `dialog` with focus kept inside.
* Reflow: at 390 px the context bar stacks and wide tables scroll inside their panel; no page
  scrolls sideways.
* Motion only on hover background, inside `prefers-reduced-motion: no-preference`.

### 5.6 Bilingual EN/FR

Identifiers stay English (CI numbers, tool names, procedure ids, review acronyms); labels and
descriptions are translated. French strings for the new elements are in section 10. The mockups
switch the elements marked with `data-fr`; layouts were checked in French on the dashboard. Review
acronyms keep the ECSS English forms in French text, as ECSS documents do.

---

## 6. Mission spaces

### 6.1 What a space is

A mission space is the container of one team's mission: its members and roles, its SpaceCDF study,
its tool cases and results, its baselines and approvals, its simulator states and operations
archive, and its context. Every screen opens inside a space. Uploading a new group creates new,
separate spaces. The EOSAT-1 worked example is a read-only space every account can open.

### 6.2 Registry and roster upload

The instructor uploads a class list. The format extends `c2o users import` (deploy/gcp/c2o):

```
email,first,last,role,space,contact
lchen,Li,Chen,student,boreale,l.chen@uottawa.ca
```

The first four columns are today's format (a bare name becomes `name@c2o.live`); `space` puts the
student in a space (created if the instructor ticks "create missing spaces"); `contact` is the
university address the first password is sent to, which the current import leaves to the instructor.
A dry run shows each line as new account, exists, check or error, and the seat count against the
Cloud Identity limit before anything changes (mockup `instructor_spaces.html`). Applying:

1. runs the existing Directory API path (accounts, 2-step verification, groups C2O Students /
   C2O Instructors);
2. writes the members into `space.yaml` and into the SpaceCDF study's team (`Study.team`) and seat
   list;
3. writes the passwords file for the instructor, as `--out` does today.

IAP admits only `@c2o.live` accounts (decided). Space membership is enforced in the apps, from
`/api/me`.

### 6.3 Per-space storage and access

| Data | Today | In a space |
|---|---|---|
| Tool cases and runs | per person, deleted after 7 days (runs 48 h) | personal scratch keeps that rule; "Save to space" moves a case and its run into `spaces/<sid>/repo` and `results/`, kept for the course and the alumni window |
| Baselines and approvals | none | space repository (section 3) |
| SpaceCDF study | shared, no owner | `Study` gains `space_id`; listing filters by the person's spaces; the worked-example study is frozen (SpaceCDF already supports frozen studies) |
| Logbooks | private, purged 48 h after last write | unchanged; each entry is stamped with space, phase and element so a downloaded logbook is organised by the mission |
| Context | none | context service |
| Simulator states, ops archive | one global workspace | per space (section 7.3) |

Access: members read and write their own space; other spaces are invisible to students; instructors
see all; the worked example is read-only for everyone.

### 6.4 The worked-example space and copy-on-start

The EOSAT-1 space holds the configuration, the D2 requirement seed (X-04), budgets, the example cases
of every tool and their results, and the operations baselines. "New space from EOSAT-1" copies it;
every copied item starts as **inherited, not reviewed**, so the team re-approves each one for its own
mission and the dashboard shows that work. "New blank space" starts with an empty SpaceCDF study.
Either way the EOSAT-1 space stays open beside the team's for comparison ("compare" links on the
navigator).

### 6.5 Progress dashboards

* Team: the space dashboard (section 5.4).
* Instructor, all teams: one row per space with phase, next gate and must-pass count, waiting
  approvals, blocked items, last activity and next simulator slot (mockup `instructor_spaces.html`).
  Selecting a row opens that space's dashboard as the instructor.

![Instructor spaces and roster](screenshots/instructor_spaces_dark_en.png)

### 6.6 Alumni access

After the course, students keep read access to the documentation and to their own space's design
models, and cannot run tools or the simulator.

* **Group and IAP.** A third group, `c2o-alumni@c2o.live`. At archive the instructor moves the
  space's members from C2O Students to C2O Alumni. IAP grants the alumni group access to the docs
  host, the design host (SpaceCDF), the welcome page and the tools host; it gets no access to MCS,
  planner, radio, simulator, instructor screens or voice.
* **Application level.** The space's state becomes `archived`: the context service refuses writes;
  SpaceCDF freezes the study (its frozen mode already refuses every write but the instructor's);
  c2o_web shows cases and results with Run, Edit and Save disabled, each with the reason "Archived
  space: read only".
* **Export package.** At archive every member can download a zip of the space: SpaceCDF project
  file and generated documents, the space repository (requirements, budgets, approvals, cases),
  results, review packs, the sim-config export and the slot logs.
* **Cloud Identity Free cap.** 50 users by default; suspended users count, deleted users do not.
  With ~31 students and 3 to 4 staff per term, two cohorts of alumni would pass the cap. Proposal:
  an alumni window of one term (alumni accounts are deleted when the next class list is applied, after
  a reminder to download the package), plus a quota increase request filed before term if a
  class is larger than about 40. The instructor page shows seats used, alumni included.

---

## 7. Operations: one simulator, timetabled

Decided: one simulator and ground stack, booked by slot.

### 7.1 Timetable

Instructor week view (mockup `timetable.html`): slots per space with start and end, spacecraft
configuration, start point and scenario. Slot kinds:

* **team slot**: only that space's members may claim an MCS desk and command;
* **class slot**: the instructor leads, every space may watch and claim desks as the instructor
  assigns;
* **instructor preparation**: nobody else.

Outside a team's slot, other students see the MCS and wall read-only or are blocked (a setting per
slot). The timetable is data (`timetable.yaml` in the instructor's area, also written to the
controller's bucket), so the controller, the dashboard ("your next slot") and the MCS read the same
thing.

![Timetable](screenshots/timetable_dark_en.png)

### 7.2 Gating

The MCS already checks, for every telecommand, which positions the person holds
(`seats_http.py`: "Claim a desk before commanding"). During a slot the seat registry refuses desk
claims from accounts outside the slot's space (403 `not-in-slot`), and the instructor keeps their
override. Read-only viewing uses the existing observer path. This is a small change in
`smo_mcs/seats.py`.

### 7.3 Start and end of a slot

At slot start (10 minutes before):

1. the controller starts the VMs the slot needs;
2. the ground agent sets the configuration (`--config=` as `start.sh` already allows; a team's own
   export from CDR onwards);
3. it loads the start point: the space's saved state, a card breakpoint
   (`card-LEOP-001` … `card-COM-013`, `card-END` from `sim/tools/card_breakpoints.py`) or a cold
   boot, through the instructor API (`POST /api/breakpoint/load`);
4. it loads the space's MCS archive and plans (or clears them), so one team never sees another's
   passes.

At slot end it saves a breakpoint named for the space and time (`POST /api/breakpoint/save`),
copies it and the MCS archive, pass logs and plans into `spaces/<sid>/sim/`, and stops the VMs 10
minutes after the last slot of the day unless another slot follows within 30 minutes.

What the breakpoint covers is the engine state; the MCS and planner state is copied as files. A test
that saves, restores and compares telemetry for a whole card sequence should exist before teams rely
on it.

### 7.4 The controller

Today `c2o schedule set` uses a Compute Engine instance schedule: one time window for all chosen days.
Slots need many windows. The ground VM must also run during every slot, because MCS and planner live
there.

| Option | How | Cost | Notes |
|---|---|---|---|
| **A. Cloud Scheduler + a small Cloud Run function (recommended)** | one Scheduler job every 5 minutes calls a function that reads `timetable.json` from a bucket and starts or stops the ground, sim and voice VMs; the ground agent does steps 2 to 4 of 7.3 when the VM comes up | Scheduler: 3 jobs free per billing account, then USD 0.10 per job per month ([pricing](https://cloud.google.com/scheduler/pricing)); one job, so free. Function and bucket fall in free tiers **[verify]** | works while every VM is stopped; idempotent (it compares wanted and actual state each run) |
| B. Controller on the ground VM | a timer process on the ground VM | none | cannot start the ground VM itself, so the ground VM would have to stay up all week (about CAD 75/month 24/7) |
| C. Many instance schedules | one Compute Engine schedule per window | free | one window per schedule and a VM attaches to one schedule; unworkable for a weekly timetable |

VM time on option A for the example week (9 slots, 20.25 h): the sim VM costs about CAD 2.10 a week
(e2-standard-2, USD 0.0738/h, CAD at 1.39, deploy/gcp/README §12), the ground VM the same for hours
outside its normal schedule, the voice VM about half that.

### 7.5 Other costly services follow the timetable

| Service | Rule |
|---|---|
| SpaceCDF AI advisor (API cost) | on during class slots and the team's own slots, and a daily window the instructor sets; otherwise the AI buttons are disabled with the reason and the next window |
| Heavy tool runs (fe_bridge, thermnet ray casting, Monte Carlo) | queued by the tools runner when outside a window or over a CPU budget; the result appears when the runner next runs |
| fsw_sil | needs the simulator, so only inside slots |
| Voice loops VM | follows the slots (the option on the slot) |

### 7.6 Options considered for operations

Kept for the record; you chose option 1.

| Option | Cost | Work |
|---|---|---|
| 1. Shared stack, booked slots | as 7.4 | M (timetable, controller, gating, per-space state) |
| 2. One sim + MCS + planner per team, on demand | measured here at idle: simulator 77 MB, MCS 85 MB, planner 70 MB RSS, about 2 % of a core each with no clients; with a team's browsers estimate 0.3 to 0.5 vCPU per stack; five teams at once fit an e2-standard-4 (USD 0.148/h, about CAD 0.21/h) | L: per-team ports and host routing behind the load balancer (today one host per screen: mcs., planner., …), per-team space links |
| 3. Several spacecraft in one simulator | no extra VM | L+: the engine flies one configuration on one TM/TC port set; deep changes across the GPL core |

### 7.7 Choices to make now so parallel instances stay cheap later

Not to build now; build these properties in so option 2 can be added later without rework:

1. **State outside the processes.** Saved states, MCS archive and plans live under the space, never
   only in a process or in a global `workspace/`.
2. **Instances addressed through the context.** Apps find "the simulator for this space" through
   `/api/spaces/{sid}/slot` (which returns base URLs), never through a fixed host name in the page.
3. **A runner interface for heavy work.** Tools and SpaceCDF submit jobs (`submit`, `status`,
   `result`, `cancel`) to one runner; today it runs them on the ground VM, later it can start
   workers.
4. **Idempotent start and stop.** Each controller run compares the wanted state from the timetable
   with the actual state and corrects the difference, so the same function can later start one stack
   or five.
5. **Timetable as data**, with per-slot resource needs (sim, voice, AI), so a later scheduler can pack
   slots on instances.
6. **Health and idle signals.** Each service reports `/healthz` and "last command / last viewer",
   so an idle instance can be stopped.
7. **Cost labels.** Every VM, container and job carries `space`, `service` and `slot` labels, so
   billing reports per space work from day one.
8. **Configuration by directory.** Every service already takes `--config=DIR`; keep it that way
   (no compiled-in mission).

---

## 8. Within-tool changes, per screen

| Screen | What it would show, and where |
|---|---|
| **Planner** (`screenshots/current_planner.png` today, `planner_tree_*.png` proposed) | Left panel: product tree in operations form (space segment subsystems with letter badges and their activity counts; ground stations with next AOS) and the Phase E steps with card counts. Timeline: one lane per subsystem in product-tree order, from `requires_subsystems`; an activity drawn solid in its owner's lane and outlined in the lanes of other subsystems it needs; the selected subsystem's lane in the accent wash. Below: the selected subsystem's activities with their procedure and constraint result, and its cards for the current Phase E step (from `procedure_index.yaml` category and `required_positions`). Standard plan sets filtered by Phase E step (the "Nominal ops day" set opens after the CRR). |
| **MCS** (`current_mcs.png`) | Context bar in operations form above the four-question strip, or merged with it (the strip's "What's next?" is the fourth cell). The subsystem rail (OVR, EPS, TCS …) gets CI numbers on hover and follows `el=` in the URL. The slot banner ("Équipe Boréale slot until 14:00 · view only for you") when the person is outside the slot. |
| **Wall** (`current_wall.png`) | A narrow strip: Phase E step and on-board phase, and "team session in progress" during a slot, no names (public page). |
| **SpaceCDF** | Context bar above its app bar, fed by its own gate states. The level workbench's selection writes `el=` into the URL so links from tools land on the element. A "Seeds to tools" panel on the Exports tab: export the sim config and budgets for the space at each baseline (edges 3, 4). Gate passes write the baseline tag into the space repository. |
| **Tools web pages** (`current_tools_thermnet.png`) | Context bar; tree panel; "Phase B work for this element" line linked to the gate criterion; the flow strip (fed by / this tool / feeds) replacing today's "Its results feed:" line; seeded inputs table; proposed-baseline panel; results with margins drawn against limits; "Save to space". Examples from EOSAT-1 stay available under "Worked example". |
| **c2o.live** | Signed-in home becomes the space dashboard; the seven-stage page becomes "All tools"; instructors get the spaces page and the timetable. |

---

## 9. Implementation plan

Effort scale as in TOOL_MAP: S about 1 week, M 2 to 4 weeks, L over 4 weeks, one developer or agent
including tests.

| Step | Content | Effort | Depends on |
|---|---|---|---|
| 0 | Shared lifecycle file (`shared/c2o-lifecycle/lifecycle.yaml`: phases, reviews, baselines, stages, Phase E steps, on-board phase mapping) read by the welcome page, c2o_web (replacing `chain.py` stages) and SpaceCDF; ground and launch segment numbering; ait_kit → se_trace evidence fix | S | decisions 4 to 7 |
| 1 | Mission spaces: registry, `space.yaml`, storage layout, roster CSV extension of `c2o users import`, `Study.space_id`, access checks in SpaceCDF and c2o_web, worked-example space and copy-on-start | M | 0 |
| 2 | Timetable and controller: `timetable.yaml`, Cloud Scheduler + function, ground agent for start and end of slot, MCS slot gating, per-space MCS archive, save and restore test, student "next slot" | M | 1 |
| 3 | Context service and the context bar in four front-ends (shared `tool_frame` / `components.js` in sim, SpaceCDF React, c2o_web, welcome page) | M | 1 |
| 4 | Seeds wave 1 (section 2.4) and the `{from: …}` reference in c2o_core, results register, stale detection, "Save to space" in c2o_web | M | 1, 3 |
| 5 | Propose / approve / modify / reject: records, Git per space, approval panel in c2o_web, link to SpaceCDF gate baselines and change control, series-baseline items as the first proposals | M | 4 |
| 6 | Space dashboard, navigator page, instructor all-teams view | M | 3, 5 |
| 7 | Planner tree panel and lanes; MCS and wall context | S to M | 3 |
| 8 | Alumni group, archive and export package | S | 1 |
| 9 | Remaining seeds (edges marked S and N), as tools land | L, ongoing | 4 |

Steps 0 to 8 come to roughly 22 to 26 weeks for one developer. Build first: 0, 1 and 2 (spaces
are needed for everything, and the timetable saves money and lets teams fly), then 3 and 4.

### Risks

* **Save and restore fidelity across teams.** If a breakpoint misses a store, one team inherits
  another's spacecraft. Mitigation: the save-restore-compare test of 7.3 and clearing the MCS
  archive at slot start.
* **SpaceCDF keeps elements in in-process dictionaries** (`routers/elements._elements`). Element ids
  are UUIDs; CI numbers need a mapping table that survives migrations.
* **Stale noise.** A change to the orbit marks many results stale at once. Group stale items by cause
  ("orbit changed at SRR: 6 results") on the dashboard.
* **Licence boundary.** The context service and the lifecycle file are MIT and reached over HTTP
  from GPL code; no GPL module is imported by MIT code.
* **Cloud Identity cap** (section 6.6).
* **Start latency.** A VM takes about a minute to boot and the simulator some seconds more plus the
  breakpoint load; the 10-minute lead covers it.
* **Student expectations of privacy.** Tool scratch stays private; only "Save to space" shares. Say
  so on the page.
* **French string length** in the context bar; the cells truncate with full text on focus and for
  screen readers.

---

## 10. French strings for the new elements

International French, as decided in October 2026.

| English | French |
|---|---|
| Mission space | Espace de mission |
| Where in the lifecycle? | Où en est le projet ? |
| Which part? | Quelle partie ? |
| Which baseline? | Quelle configuration de référence ? (cell label: « Quelle configuration ? ») |
| What's next? | Et ensuite ? |
| Where the team is | Où en est l'équipe ? |
| Lifecycle | Cycle de vie |
| Progress by part and stage | Avancement par partie et par étape |
| Open items | Points ouverts |
| Awaiting your approval | En attente de votre approbation |
| Blocked | Bloqué |
| Stale | Périmé |
| In work | En cours |
| Approved | Approuvé |
| Not started | Non commencé |
| opens at CDR | ouvre à la CDR |
| Baselines | Configurations de référence |
| Functional / allocated / product / as-built / operational baseline | Référentiel fonctionnel / alloué / de produit / tel que construit / opérationnel |
| Proposed baseline | Configuration de référence proposée |
| Approve / Modify / Reject | Approuver / Modifier / Rejeter |
| Rationale (required, kept in the record) | Justification (obligatoire, conservée dans l'enregistrement) |
| Inputs seeded from upstream | Entrées reprises de l'amont |
| inherited, not reviewed | hérité, non revu |
| Fed by / Feeds | Alimenté par / Alimente |
| Save to space | Enregistrer dans l'espace |
| Product tree | Arborescence produit |
| Phase E steps: LEOP, Commissioning, Routine | Étapes de la phase E : LEOP, mise en service, exploitation courante |
| Your next simulator slot | Votre prochain créneau simulateur |
| Simulator timetable | Planning du simulateur |
| Team slot / Class slot / Instructor preparation | Créneau d'équipe / Créneau de classe / Préparation enseignant |
| View only | Lecture seule |
| Archived space: read only | Espace archivé : lecture seule |
| Add students from a class list | Ajouter des étudiants depuis une liste de classe |
| Worked example | Exemple traité |

Phase names in French: 0 Analyse de mission, A Faisabilité, B Définition préliminaire,
C Définition détaillée, D Qualification et production, E Utilisation, F Retrait de service.

---

## 11. Decisions for you

Already decided (recorded here so the design follows them): students sign in with `@c2o.live`
accounts from the class list; one simulator, booked by timetable; an alumni tier with read-only
documentation and design models.

Still open:

1. **Timetable controller**: Cloud Scheduler + Cloud Run function (recommended, free at one job) or
   another route.
2. **Others during a team slot**: default view-only or blocked.
3. **Alumni window**: one term, then deletion when the next class list is applied (proposed); or a
   quota increase to keep alumni longer.
4. **"Review" as a stage**: keep stage 7 for Phase F and compliance with reviews drawn as gate
   markers on the timeline (proposed), or keep it as today.
5. **One lifecycle file** in `shared/` replacing c2o_web's 8-stage `chain.py` vocabulary.
6. **Numbering** of the ground (2000) and launch (3000) segments, and whether team missions reuse
   EOSAT-1's CI numbering.
7. **Categorical colours**: subsystems (proposed) or stages.
8. **Approval rule** for items entering a baseline: seat owner plus Team lead (proposed), or seat owner
   alone; instructor approval alone allowed and recorded (proposed).
9. **Space storage**: Git repository per space with a tag per baseline (proposed) or plain files with a
   manifest.
10. **Copy-on-start content** from EOSAT-1: everything (configs, ~200 seed requirements, budgets,
    cases, operations baseline) as "inherited, not reviewed" (proposed), or a smaller set.
11. **When a team's own spacecraft may fly** in its slots: from CDR with its sim-config export
    (proposed), or only EOSAT-1 for the whole course.
12. **SpaceCDF AI advisor windows** and a budget per term.
13. **French register** on the welcome page: its README says Canadian usage; the project decision is
    international French.
14. **Wall during team slots**: show "team session" without names (proposed).

---

## 12. Files

```
docs/plan_2026-12/workflow/
  WORKFLOW_AND_NAVIGATION.md
  mockups/space_dashboard.html  tool_thermnet.html  planner_tree.html
          navigator.html  instructor_spaces.html  timetable.html
  screenshots/<page>_<dark|light>_en.png       the six mockups, full page, 1440 px
  screenshots/space_dashboard_dark_fr.png      French
  screenshots/space_dashboard_dark_en_390.png  narrow screen
  screenshots/tool_thermnet_approve_dialog_light_en.png
  screenshots/current_planner.png  current_mcs.png  current_wall.png  current_tools_thermnet.png
```

### Proposed screens, light theme

![Tool page, light](screenshots/tool_thermnet_light_en.png)

![Planner with product tree](screenshots/planner_tree_dark_en.png)

![Approval dialog](screenshots/tool_thermnet_approve_dialog_light_en.png)
