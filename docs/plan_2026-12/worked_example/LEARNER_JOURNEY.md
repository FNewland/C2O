# EOSAT-1 worked example: the learner's journey through the thread

**Written:** 2026-12-04, with the first build of `tools/missions/eosat1` (31 steps, 25 tools, SpaceCDF and
the simulator configuration, 80 runs, 50 open actions). **Package version 3 (2026-12-05)** corrects the
package after its independent check (`CORRECTIONS_V3.md`): 37 actions after merging, ten tool-chain
observations moved to platform notes; the facts below that changed are marked "v3".
**Method.** Each stage was worked as a student team with seats would work it, with what the platform
gives: the textbooks (`books/`), the course workbooks (`design/docs/course`, `sim/docs`), each tool's
README and page, and the outputs of the step before. Before opening a tool's EOSAT-1 example I wrote
down what the team would hold at that point and whether it could write the case. Every decision met
on the way is classed TRIVIAL (a default or a lookup, scripted in the thread job), JUDGEMENT (one
seat weighing a trade) or COLLABORATIVE (several seats needed at once).
**Limits of this log.** One pass by one reader, on one day. The books were being revised for the
iodine thruster while I read them, so chapter citations are as of 4 December 2026. The counts are
my tally of the decisions I met; another reader would split some of them differently.

---

## 1. Summary

### 1.1 Headline findings

1. **A team can pass through all 25 tools without deciding anything.** Every tool page offers
   "Edit a copy" of an EOSAT-1 example in which every value is filled in. I logged 113 decisions;
   61 are trivial. The other 52 appeared in three situations only: a result failed a requirement,
   a seeded value disagreed with the prefilled one, or two tools needed the same number and held
   different ones. Where nothing fails and nothing conflicts, the examples leave nothing to decide.
2. **Nothing in the reading material says which tool comes next.** 15 of the 25 tools are named in
   no book chapter (`grep` for `c2o-<tool>`, `c2o_<tool>` and `tools/<tool>` over
   `books/*/chapters`: orbenv, mmod, struct, fe_bridge, powerbal, adcsbud, sclink, optpay, pcb,
   harness, fsw_kit, mfg, fsw_sil, ait_kit, launch_if). No workbook or worksheet names any tool or
   the tools host. The learner workbook covers SpaceCDF (worksheets 1.1 to 2.4) and the simulator
   worksheets cover operations (3.x); the five stages between them have no worksheet.
3. **The design stage and the detailed-design stage do not meet.** The SpaceCDF study built from
   knowledge-base parts gives 4.65 kg dry against the 12.0 kg of `sim/configs/eosat1`, 0.1 kg of
   propellant against 0.378 kg, and an exported `prop.yaml` that the simulator's loader refuses
   (it writes `thrust_bol_n` and `isp_bol_s`, retired with the iodine thruster). The tools
   therefore read `sim/configs/eosat1` by reference, and the study contributes requirements and a
   Phase A mass budget only. No EOSAT-1 study ships with SpaceCDF; I built one headless.
4. **One parameter, the length of a firing arc, carries the best collaborative decision of the
   lifecycle.** Twenty minutes gives a thruster module at 50.6 °C against 50 °C (simulator; 47.1 °C
   orbit mean in thermnet), a generation-to-load ratio of 1.165 against 1.10, 22.8 % depth of
   discharge, 848 firing cycles against 109 qualified, a 30-day disposal campaign and 5.95 A at
   the PDM input against a derated 3.75 A. Thermal, power, propulsion, operations and product
   assurance each see one of these numbers in a different tool. No page shows them together.
5. **The environment stretch is all lookup.** Across orbenv, radenv and mmod I met 10 trivial
   decisions and 2 judgements. Altitude, solar-activity cases, shielding depth, confidence level
   and wall thickness are all fixed by the series baseline or the example. The same holds for the
   link and payload stretch (sclink, optpay: 6 trivial, none other) and for most of the build stage.
6. **Hand-offs that exist on the command line fail on the tools host.** The fe_bridge, review_pack,
   launch_if and dependability examples name files in another tool's folder (`../../../struct/...`);
   the host refuses any path that leaves the case folder, so those examples cannot be edited and
   run by a student. A VCD run on the host never reads evidence files. No tool result fills
   `scalars`, so a seed has to address a path inside the result data.
7. **Three requirement vocabularies never meet.** SpaceCDF writes `REQ-MIS-001`, D2's seed set
   writes `MR-001` and `SR-PWR-001`, and the AIT procedure writes `R-EPS-BUS`. The thread job maps
   one AIT requirement to one system requirement by hand; nothing else connects them.

### 1.2 Decisions by class and stage

| Stage | Steps | Trivial | Judgement | Collaborative | Total |
|---|---|---|---|---|---|
| Design | 3 | 9 | 3 | 2 | 14 |
| Detailed design | 14 | 34 | 11 | 10 | 55 |
| Build | 5 | 10 | 4 | 3 | 17 |
| Test | 4 | 5 | 6 | 3 | 14 |
| Launch | 1 | 2 | 1 | 1 | 4 |
| Operate | 2 | 0 | 2 | 2 | 4 |
| Review | 2 | 1 | 2 | 2 | 5 |
| **All** | **31** | **61** | **29** | **23** | **113** |

### 1.3 Stretches where every decision is trivial

| Stretch | Steps | What the team does | Why nothing is decided |
|---|---|---|---|
| Space environment | orbenv, radenv, mmod | sets altitude, F10.7 cases, shielding depth, confidence, wall | all fixed in `EOSAT1_SERIES_BASELINE.md` or the example; every check passes |
| Link and payload | sclink, optpay | reads `ttc.yaml` and the instrument file | both cases are `from_eosat1`; the one failing requirement (2 GB per day) is checked by neither tool |
| Gateware and software timing | fpga_flow, fsw_kit (rate groups) | copies an upset rate, accepts given execution times | the inputs are book extensions with no alternative offered |
| Manufacturing | mfg | runs BOM, as-built, hand-over | serial numbers, masses and non-conformances are given teaching data |
| Requirement import | se_trace (first step) | imports the RTM, adopts the 47-requirement set | the set is already written and already traced |

### 1.4 The best collaborative moments

| Moment | Seats | What each brings | Where it shows today |
|---|---|---|---|
| Arc length and arcs per orbit | Thermal, Power, Propulsion, Operations, Product assurance | module temperature; energy balance and battery life; cycle count and firing hours; campaign length and commit points; connector and wire derating | five tools, five approvals (A-15, A-19, A-23, A-24, A-29); no shared view |
| Mass above the 6U figure | Systems, Structures, Launch interface, Propulsion | budget and policy; what can be lightened; the slot allowance and waiver route; the 0.33 kg saved by the new module | se_trace margins, mfg as-built, launch_if fit, review_pack (NO GO) |
| Disposal perigee, 390 or 360 km | Propulsion, Mission analysis, Operations, Systems, Power | 8.8 m/s more; residual lifetime 4.17 against 2.90 years at solar minimum (v3: judged on the cycle-25/26 forecast, 5.19 years at 390 km, over the limit, action A-51); 7.5 more campaign days; the 5-year rule; energy per arc | dvbud only; the option is described in the iodine note §4 and in no tool case |
| PDM input connector over its rating | Power, Operations, Payload, Communications, Product assurance | line currents; a flight rule that excludes imaging and high-rate downlink during arcs; what that costs each of them; the derating rule | pcb check "J1 within its current rating" (1.19 against 0.75) |
| TVAC ranges outside unit limits | AIT, Thermal, unit owners | the test levels; the predictions and their uncertainty; what each unit tolerates | testlevels (three units fail), thermnet (same three) |
| Tool outputs against the simulator configuration | every seat, Flight director | each seat's analysed value; which value flies | `sim-configuration` step: 6 of 21 values differ |
| Failure-mode ratings | each seat, Product assurance | severity and likelihood of its own failure modes; the common scale | dependability FMECA (ratings are prefilled) |

### 1.5 The worst information gaps

| Gap | Where it blocks | Where I looked |
|---|---|---|
| No stage-to-tool guide for learners | every transition from one tool to the next | all `books/*/chapters`, `design/docs/course`, `sim/docs` worksheets, tool READMEs; only `tools/TOOL_MAP.md` §4 and the host's chain page show an order, and both are written for builders |
| No EOSAT-1 study in SpaceCDF, and its export does not load | Design to detailed design | `design/configs/examples/6u_eo_cubesat.yaml` (450 km, superseded), `design/configs/templates/6u_eo_cubesat.yaml`, `design/tests/test_api/test_sim_export.py` |
| Orbit-average loads per mode | powerbal sizing and balance, thermnet loads, se_trace power budget | S3 chapters 2 and 6 state 22.9 W; the source is `sim/tools/power_budget.py`, which is not on the tools host; the SpaceCDF roll-up gives `orbit_average_w: null` until modes are entered |
| Unit temperature limits in one place | thermnet `limits`, testlevels `units[].limits` | V1 Table 3.5 (battery, OBC), the thruster brochure (module), the SpaceCDF payload entry (imager); no table lists all units |
| What the iodine thruster changes for each seat | every propulsion-related input | `docs/compliance/EOSAT1_IODINE_BASELINE.md` holds it; the books still describe the former module in places (revision under way); several tool examples keep former values by design (`s5_former_monoprop_*`, `d2_former_prop.yaml`, `fe_s1_extensions.yaml`, `eosat1_parts.yaml`); v3: the package's own copies of the fe_bridge, mfg, se_trace and launch_if files carry the iodine values |
| How one equivalent fluence maps to three cell parameters | radenv to powerbal `fluence {pmax, voc, isc}` | powerbal README line on T10; S3 chapter 4; neither says which radenv output to use |
| What to do with a failed check | every failing step | tool READMEs give the exit status; the approval pattern exists only in the workflow study |

---

## 2. The journey, step by step

Columns: what the team holds when it arrives; the decisions met (T, J, C); who decides; where the
information was (book, chapter, section, or where I looked without finding it); the gap; the
recommendation. Seats are named as in SpaceCDF and the MCS.

### 2.1 Design (Phase 0/A)

| Step | Tool | The team has | Decisions (class) | Who | Information source | Gap | Recommendation |
|---|---|---|---|---|---|---|---|
| 1 spacecdf-study | SpaceCDF | the course brief; learner workbook worksheets 1.1 to 1.4 | mission need and four objectives with measures (C); orbit (T, template); parts from the knowledge base (J per seat); accept 11 suggested requirements (T); stations (T); TM/TC database import (T) | Systems, Payload, Operations, a Customer role for the need; every seat for its parts | Learner workbook 1.4 Parts B to D (problem statement, objectives, MoE trace); D2 §2 for requirement wording; D1 for the budgets | the next step after the study is not stated; the export route (`/export/rtm.csv`, sim-config) is in the API document only; roll-up at 4.65 kg never touches the 12 kg limit, so seats never compete | ship an EOSAT-1 study; set the template mass limit at the CDS 12.00 kg with realistic unit masses so the first roll-up exceeds it; remove the template orbit and ask for it |
| 2 se-requirements | se_trace | `rtm.csv` with 11 rows | import (T, scripted); adopt the 47-requirement set (T); thresholds already traced (T) | Systems | D2 chapter 2 (requirements), D2 `EOSAT1_EXTENSIONS.md` X-04; se_trace README "Exchange" | the imported and the adopted sets share no identifiers; the host runs the structure check only (no quality check, no trace); `REQ-STD-011` (25 years) contradicts `REQ-MIS-004` (5 years) and nothing reports it | give each seat the parent requirements and ask for the children; run `check --rules` and `trace` from the page; add a contradiction check on thresholds of the same quantity |
| 3 se-mass-budget | se_trace | the roll-up; `tcs.yaml` node masses | maturity class per item (J; SpaceCDF derives it from TRL, T there); margin policy (J); answer to a negative margin (C); module dry mass 0.82 kg (T) | Systems, Structures, Launch interface, Propulsion | D2 §7.2 (margin policies), §7.3 (mass budget PDR to launch); series baseline "Mass status" | two budgets 7.35 kg apart with no reconciliation step; SpaceCDF had no budget exporter (seeder written) | make the waiver-or-lighten decision a named review item with the launch-interface fit result beside it |

### 2.2 Detailed design (Phases B and C)

| Step | Tool | The team has | Decisions (class) | Who | Information source | Gap | Recommendation |
|---|---|---|---|---|---|---|---|
| 4 orbenv-environment | orbenv | orbit from the study | 513 or 505.8 km (T); F10.7 cases (T); Ap (T); ballistic coefficient 77.9 or 21 kg/m² (J); Kapton thickness (J) | Mission analysis; Thermal for the outer layer | D3 chapters 10 and 14; series baseline (orbit and environment rows) | the tool is named in no chapter; result has no `scalars`; three of its checks have empty names on the host | let the team choose the solar-activity case for each use (sizing, lifetime, erosion) and defend it; name the checks |
| 5 radenv-environment | radenv | orbit, design life | shielding depth (T); confidence (T); design margin 2 (T); device parameters (T) | Mission analysis, OBDH | D3 chapters 6 to 8; ECSS-E-ST-10-12C as cited there | all four are given; the computed cell factor (0.996) and the configured one (0.9175) differ by a factor of 20 in loss and nothing asks why | expose shielding depth against part rating as a trade with mass (Structures) and parts cost (Product assurance) |
| 6 mmod-environment | mmod | orbit, geometry | wall list and material (T); target 0.90 (T); debris model (T) | Mission analysis, Structures | D3 chapter 15 (§15.6 worked example) | none met; nothing to decide | ask Structures for the wall thickness the mass budget can afford, then check it here |
| 7 struct-loads | struct | masses, launch environment | load factors (T); factor sets (T); masses by reference (T); new module mass (T); module local frequency (J); 113 mm unit in a 100 mm bus (C) | Structures; Propulsion and Launch interface for the envelope | S1 chapters 4, 8, 9; S1 `EOSAT1_EXTENSIONS.md` E-02, E-10; iodine note §11.3 item 3 | the tool is named in no chapter; the envelope problem appears in no tool | add an envelope check for protruding units to launch_if and link it from struct |
| 8 fe-bridge-frame | fe_bridge | the stick model | mesh density (J); tolerance (T) | Structures | S1 chapter 10 (WE 10.2 to 10.4) | the example cannot run on the host (path into `tools/struct`; starts Gmsh and CalculiX) | accept an upstream case by reference to an approved run in place of a relative path |
| 9 thermnet-cases | thermnet | network in `tcs.yaml`, unit limits from three places | which cases to run (J); loads per node per mode (C); arc-campaign loads (C); limits (T, scattered); 10 K uncertainty (T); answer to three failing units (C) | Thermal with Power, Payload, Propulsion, Communications; Systems for the answer | S2 §11.1 (cases, WE11.1), §11.1.3 (dissipation), §11.2.1 (10 K before correlation), chapter 9 (heaters); iodine note §7 | one constant load per node, so the arc peak cannot be shown; limits are not in the configuration | add a load profile over the orbit; hold unit limits in one file read by thermnet and testlevels; remove the prefilled `loads` so seats must supply their dissipation |
| 10 powerbal-cases | powerbal | `eps.yaml`, orbit, radenv fluence | nominal and imaging loads (T once found); arc-campaign load (C); depth-of-discharge limit (T); chemistry (T); fluence into three fields (J); answer to the cycle-life result (J) | Power with Propulsion, Thermal, Operations | S3 chapters 4 to 7 (WE5.2, WE7.1); iodine note §6 and §11.1 | the tool is named in no chapter; loads come from a simulator script outside the host; life is checked at one depth of discharge for the whole mission | add mission phases with their own load and duration to the life check; take loads from the mode table the seats fill in SpaceCDF |
| 11 adcsbud-budgets | adcsbud | `aocs.yaml`, orbenv densities | densities (T, seeded); accumulation rate (T, seeded from its own disturbance case); APE requirement (T, from the study); pointing allocations (J) | AOCS; Payload and Thermal for alignment terms | S4 chapters 4, 6, 11 | two hand-typed values inside the tool's own examples repeat another case's output; the alignment terms are marked `[ASSUMPTION]` with no owner | have Payload and Thermal supply the imager-to-tracker alignment and thermo-elastic terms, so the budget has three contributors |
| 12 gnc-lab-control | gnc_lab | disturbance torque, `aocs.yaml` | bandwidth and damping (J in principle, T as shipped: the example equals the configuration); delay (T) | AOCS, OBDH | S4 chapters 9 and 10; S5 names the tool for manoeuvres | the export's SIL block is refused by the host sandbox; the firing attitude is not simulated | start the case from the adcsbud limits with empty gains |
| 13 dvbud-budget | dvbud | orbenv density, `prop.yaml` | design density (C; approved with a change); budget lines (J); 5 % and 10 % margins (T); disposal perigee (C); arc length (C) | Propulsion, Mission analysis, Operations, Systems | S5 §10.2 (drag make-up, the 6.45 × 10⁻¹³ kg/m³ design case), §10.6 (budget line by line), chapter 15 (disposal); iodine note §3 to §5 | cycles and firing hours, the limiting quantities of the new thruster, are checked nowhere | add cycle and firing-hour limits to the budget; offer the 360 km perigee as a second case |
| 14 sclink-budget | sclink | `ttc.yaml`, stations | elevation mask (T); 3 dB margin (T); stations (T); power level (T) | Communications | S8 chapters 2 and 3 (WE 2.2, WE 3.3); `sim/docs/LINK_BUDGET_AND_RATES.md` | the tool is named in no chapter; the daily-volume requirement is not an input | add the required daily volume as a check and let Communications, Payload and Power trade rate tier, contact time and transmitter power |
| 15 optpay-budget | optpay | instrument file | all values from the instrument file (T); frames per day (T; v3: two, from the routine plan) | Payload | P1 (H2, chapter 11) | the tool is named in no chapter; ground sample distance, pointing and altitude are not traded | expose altitude and pointing stability as inputs seeded from orbenv and adcsbud |
| 16 dependability-analysis | dependability | failure catalogue, parts | severity and likelihood per row (J per seat, C as a workshop); block diagram (J); target 0.80 (T); derating standard (T); answer to the overstressed monitor (J) | every seat, Product assurance | D4 chapter 3 (reliability), chapter 10 (derating), FMECA appendix | ratings are prefilled; the rate table is a declared input of the tool (the host copies it beside the case) | blank the ratings of each seat's rows; show the criticality matrix to the whole team before approval |
| 17 se-margins | se_trace | powerbal and dvbud results | margin rule for the arc mode (C); line classes (T, scripted) | Systems, Power, Propulsion | D2 §7.2, §7.4, §7.5 | no exporter from dvbud or powerbal (seeder written for dvbud; the power capability is one seeded value) | add "modes" to the power budget so a manoeuvre mode can carry its own policy |

### 2.3 Build (Phases C and D)

| Step | Tool | The team has | Decisions (class) | Who | Information source | Gap | Recommendation |
|---|---|---|---|---|---|---|---|
| 18 pcb-pdm | pcb | line powers and trips | thruster line 82 W (T, seeded); topology (T, given); trip ratio (T); answer to the input connector at 1.19 of its rating (C) | Power, Operations, Payload, Communications, Product assurance | D4 chapters 9 and 10; iodine note §11.3 item 4 | the tool is named in no chapter; the shipped example keeps the former 14 W line | let the flight rule be an input (which lines may be on together) owned by Operations |
| 19 harness-pfm | harness | the same lines, unit positions | positions and connectors (T, given extensions); gauge for the 82 W line (J, solved in the example); trip against wire (J); feed loss against its allocation (C) | Power, AIT, Communications | D4 chapter 13; `tools/specs/T22_harness.md` | the tool is named in no chapter; it does not write the mfg harness schema | seed the 0.75 dB loss into the sclink case so the link margin answers it |
| 20 fpga-seu | fpga_flow | radenv upset rate | rate (T, seeded; was hand-typed); essential fraction (T); scrub period (J) | OBDH | S6 chapters 8 and 11 | the rate was typed from D3 by hand | none beyond the seed |
| 21 fsw-kit-checks | fsw_kit | catalogues, extension timings | priorities and execution times (T, given); resolving dictionary differences (C, small) | Software, Operations | S7 chapter 3 (WE3.2), S7 extension E-3 | the tool is named in no chapter | let seats supply execution times for their own tasks from a budget they must fit |
| 22 mfg-asbuilt | mfg | parts list, BOM | everything given (T); non-conformance dispositions (J, given) | AIT, Product assurance | D4 chapter 15 (§15.6.2); V1 | teaching data throughout; the parts list keeps the former propulsion module | give the team a measured-mass sheet with one discrepancy to disposition |

### 2.4 Test (Phase D)

| Step | Tool | The team has | Decisions (class) | Who | Information source | Gap | Recommendation |
|---|---|---|---|---|---|---|---|
| 23 fsw-sil-tests | fsw_sil | operations card COM-001 | which card steps to automate (J); expected verification stages (T) | Software, Operations | S7 chapter 15 (WE15.3); the card itself | the tool is named in no chapter; runs in the host sandbox with its declared loopback and child-process exceptions (package version 2) | ask Operations to choose the cards by risk |
| 24 testlevels-environment | testlevels | launch environment, thermnet extremes, first mode | GEVS or ECSS route (J); protoflight (T); TVAC ranges (T, seeded; were hand-typed); cycles and dwell (T); answer to three units outside limits (C) | AIT, Thermal, Structures, unit owners | V1 chapter 3 (Table 3.5, extension X06), S1 chapter 13 | the best-documented tool (24 chapters name it) | once ranges are seeded, the test plan becomes a negotiation between AIT and the unit owners; show both tools' results on one page |
| 25 ait-kit-eps | ait_kit | the card, limits, catalogues | ground or simulated classification per step (J); requirement-to-step mapping (J); near-limit assessment (J); non-conformance disposition (C, given) | AIT, Power, Operations, Product assurance | V1 chapters 7, 8, 13 and Appendix C | the tool is named in no chapter; no procedure type reads the TVAC levels or the harness pin-outs | add the environmental-test procedure type (workflow edge 7) |
| 26 se-vcd | se_trace | AIT and manufacturing evidence | AIT requirement to system requirement (C); status from evidence (T, scripted); closure stage (J, given by D2) | Systems, AIT | D2 chapter 13 (13A, 13B) | AIT evidence was in a schema se_trace skipped (seeder written); the host cannot pass evidence to a VCD run | use one requirement identifier set from SpaceCDF to AIT |

### 2.5 Launch, operate, review (Phases D to F)

| Step | Tool | The team has | Decisions (class) | Who | Information source | Gap | Recommendation |
|---|---|---|---|---|---|---|---|
| 27 launch-if-fit | launch_if | weighed mass, test levels | dispenser (T); no pressure vessel (T); battery move for the centre of mass (J); answer to mass, RF inhibit and first-transmission failures (C) | Launch interface, Systems, Communications, Software, Propulsion | V2 chapters 4, 5, 10; series baseline "Reference launch" | the tool is named in no chapter; the fit example points into `tools/testlevels` | seed the as-built mass and the approved test levels by reference |
| 28 sim-configuration | (comparison) | every approved result | which value flies when a tool and the configuration differ (C) | every seat, Flight director, Instructor | `sim/docs/SIMULATION_CONFIG.md`; workflow study §2.2 edges 13, 14, 26 | no step writes approved outputs into a configuration; only gnc_lab produces an overlay | build the overlay merge with an approval per changed key |
| 29 ops-readiness | ait_kit | operations cards | step classification (J); variants without a GPS simulator (J); cards for the iodine thruster (C) | Flight director, Operations, AIT, Propulsion | O1 Table 14.1; V1 chapter 13; simulator worksheets 3.x | coverage tables predate the thruster change | generate the coverage from the current card set |
| 30 review-pack-ar | review_pack | VCD, evidence, budgets | gate criteria assessment (C); RID closure (J) | Team lead, Systems, Instructor | D2 chapter 9 (reviews), extension X-09 | the example names five files outside its folder (v3: the package holds its own copies); no results register on the host | let the pack name approved steps of the space in place of file paths |
| 31 compliance-debris | compliance | disposal orbit, lifetime | rule sets (T); declared disposal probability 0.92 (C); fragment list (J) | Systems, Mission analysis, Propulsion, Product assurance | L2 chapters 5 to 9; L1 chapter 12 | lifetime, flux and reliability are recomputed or typed here; orbenv, mmod and dependability are not read | seed the three values and show the differences between the two lifetime models |

---

## 3. Decisions that are trivial today and could be real

| Today | Change | Result |
|---|---|---|
| Template orbit accepted in SpaceCDF | leave the orbit empty; give Payload a ground-sample-distance need and Mission analysis the 5-year rule | altitude becomes a trade between image quality, lifetime and drag make-up, with Propulsion paying the Δv |
| Roll-up at 39 % of the mass limit | realistic unit masses and the 12.00 kg CDS limit | the first roll-up exceeds the limit and seats must give mass back |
| Shielding depth 2.5 mm from the series baseline | remove it; give Product assurance the part ratings and Structures the wall mass | radenv becomes a three-seat trade |
| Thermal `loads` prefilled | empty `loads`; each seat enters its dissipation per mode | Thermal cannot run the case alone |
| One prefilled arc length (20 min) | ask the team for it, with the five checks listed in §1.4 on one page | the collaborative decision of §1.4 happens on purpose |
| Link margin 3 dB checked against nothing else | add the daily-volume requirement and a transmitter power the power budget must carry | Communications, Payload and Power share a constraint |
| FMECA ratings prefilled | blank them per seat | a rating session with Product assurance |
| Disposal perigee fixed at 390 km | offer 360 km as a second case | Propulsion, Operations and Systems weigh 8.8 m/s and 7.5 days against 1.3 years of residual lifetime |
| Tool output and configuration never compared | show the comparison of step 28 on the mission page | each difference needs an owner and a ruling |

---

## 4. Recommended changes

### 4.1 Books

1. Add to every volume's tools appendix a short "in the lifecycle" paragraph: the stage, the
   tool that feeds it and the tool it feeds, with the command. Fifteen tools have no mention today.
2. D2 chapter 7 and S5 chapter 10: present the arc length as the shared parameter of §1.4, with
   the five consequences in one table, once the iodine revision lands.
3. S2 chapter 11: add a table of unit temperature limits with sources (it is the natural owner;
   V1 Table 3.5 holds two of them).
4. S3: state where the orbit-average loads per mode come from and how a team derives its own.
5. D3 chapter 8 and S3 chapter 4: one paragraph that reconciles the displacement-damage factor
   (0.996) with the configured 2.75 % per year.
6. D2 chapter 2: explain how SpaceCDF's generated requirements become the parents of the system
   set, with one identifier scheme.

### 4.2 Workbooks

1. Write worksheets for the five stages between SpaceCDF and operations. A possible set: one per
   stage, each built on a collaborative decision of §1.4 (mass waiver; arc length; connector rule;
   TVAC ranges; configuration ruling).
2. In worksheet 2.x, end the SpaceCDF week with the exports the tools read (`rtm.csv`, the
   roll-up, the simulator configuration) and a first run of se_trace on them.
3. In worksheet 3.x, start operations from the comparison of step 28, so the operators know which
   values differ from the analysis.
4. Give each worksheet a decision log with the three classes used here, so teams record who
   decided and on what.

### 4.3 Tools and the tools host

1. **Scalars.** Fill `CaseResult.scalars` with the headline outputs in every tool. Today only
   thermnet does. Seeds, the comparison page and review_pack all need them.
2. **References to approved runs.** Replace relative paths into other tools' folders by a
   reference the host can resolve (the workflow study's `{from: tool:CI:key}`), starting with
   fe_bridge `compare.struct_case`, launch_if `test_levels.environment`, review_pack `vcd`,
   `evidence`, `budgets`, and dependability `rates`.
3. **thermnet:** a load profile over the orbit. **powerbal:** life over mission phases.
   **dvbud:** cycle and firing-hour limits. **sclink:** a required daily volume. **launch_if:** an
   envelope check for protruding units. **se_trace:** evidence named in the VCD case so a host run
   reads it; a contradiction check between requirements on the same quantity.
4. **SpaceCDF export:** write `thrust_n` and `isp_s`; carry the propellant load from the design;
   update the "ADN thruster" wording in `sim_export/builder.py`.
5. **Host, reported to its author:** the path check refuses a bare unit string such as `/day`;
   orbenv checks arrive with empty names (fixed: names from the catalogue keys); the compliance tool
   returns no structured result (fixed in package version 2: the worker now wraps runners held in a
   CLI dispatch table); gnc_lab export with a `sil` block is refused by the sandbox (still open). Two small
   fixes were committed apart from the thread job (check names given as methods; metadata removed
   from sibling cases in a run).
6. **Tool pages:** beside "Edit a copy", offer "New case from upstream" that fills only the seeded
   values and leaves the rest empty with its book reference.
7. **Examples that still carry former values** should say so on the page, with a link to the
   current case of the worked example.

### 4.4 Workflow

1. Build the seeds in the order of the workflow study §2.4; this pass shows edges 4, 6, 9, 10, 12
   and 22 working through `c2o_core.seed`; edge 3 waits for the SpaceCDF export (§4.3 item 4).
2. Record an approval with actions as its own decision value. The package writes `approved` with
   an `actions` list and repeats the actions in the rationale, because the schema has three
   decisions. (v3: `actions` is now part of the §3.4 record and checked by `c2o_core.mission`; the
   pages show them.)
3. Show open actions by seat on the mission page. Fifty actions sat in 27 approvals in version 2; version 3
   has 37, each with an owner and a due gate, and the pages list them per step.
4. Add the "one parameter, several tools" view: for a chosen input (arc length, wet mass, design
   density) list every step that reads it and its result.
5. Decide who owns `sim/configs/<mission>` during the course: today it is both the input of the
   tools and the output of the design.

---

## 5. Seeders written and hand-offs still missing

### 5.1 Written in this pass

| Seeder | Where | Edge (workflow §2.2) | Tests |
|---|---|---|---|
| Generic value seeds: read a run's scalars, result path or NUMBERS row; write a case path; keep provenance rows | `tools/c2o_core/src/c2o_core/seed.py` | mechanism of §2.3 | `tools/c2o_core/tests/test_c2o_core_seed.py` (6) |
| SpaceCDF roll-up to a se_trace mass budget | `c2o_se_trace.seeders.mass_budget_from_spacecdf` | 4 | `tools/se_trace/tests/test_se_trace_seeders.py` (3 for the three seeders) |
| dvbud lines to a se_trace Δv budget | `c2o_se_trace.seeders.dv_budget_from_dvbud` | 12 | same file |
| ait_kit evidence to se_trace evidence | `c2o_se_trace.seeders.evidence_from_ait_kit` | 22 | same file |
| Headless EOSAT-1 study and its exports | `tools/missions/_build/spacecdf_eosat1.py` | 1, 3 | run by the thread job |
| Thread seeds declared per step (orbenv density to adcsbud; radenv fluence to powerbal; radenv upset rate to fpga_flow; adcsbud torque to gnc_lab; struct mode to testlevels and fe_bridge; thermnet extremes to testlevels; mfg weighed mass to launch_if; SpaceCDF limits and requirements to thermnet, testlevels, adcsbud, sclink) | `tools/missions/_build/steps_*.py` | 5, 6, 8, 9, 10, 11, 20 | each run is the test; the package loads with `c2o_core.mission.load` |

### 5.2 Still missing

| Hand-off | State |
|---|---|
| SpaceCDF simulator export as the tools' configuration root (edge 3) | export fails the loader with a propulsion unit; masses do not match |
| SpaceCDF power roll-up to powerbal sizing (edge 4) | `orbit_average_w` is null without modes; loads typed from the iodine note |
| Unit limits from SpaceCDF equipment (edge 5) | only the payload range is in the study; the rest were typed with their sources |
| testlevels TVAC and vibration levels to an ait_kit procedure (edge 7) | no procedure type |
| sclink rate tiers and optpay image size into the configuration (edge 14) | compared in step 28, not written |
| SpaceCDF FMECA to dependability, dependability to se_trace (edges 15, 16) | not attempted |
| pcb power tree to harness, harness to mfg (edges 17, 18) | both read the configuration; harness does not write the mfg schema |
| harness pin-outs to ait_kit continuity tests (edge 19) | no procedure type |
| fsw_sil results to ait_kit (edge 25) | recorded as provenance only |
| Approved overlays merged into the configuration (edge 26) | not built |
| Operations results to review_pack and se_trace (edges 28, 29) | not built |
| orbenv, mmod, dependability to compliance | compliance recomputes or takes typed values |
| review_pack results register (edge 24) | needs runs registered with input hashes |
