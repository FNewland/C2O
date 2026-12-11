# SpaceCDF walked as a student, weeks 1 to 5 (work package 7)

**Written:** 2026-12-11, before any WP7 code change. **Build walked:** branch `oer-book-design` at
`9c47fba`, server and front end run locally (`uvicorn spacecdf_server.app:app`, `vite`), SQLite, no
instructor list (laptop mode), Chromium at 1366 × 768, English, light theme.
**Method.** One new study, "Northern Fire and Ice", made from the start screen with the four wizard
steps, then worked in the order the course uses the tool. For each step: what the student is trying
to do; what the screen offers; whether the next action is evident; where the information needed is
(screen, help, book, nowhere); what is filled in before the student has defined anything; what
"done" means and whether the tool shows it; defects with their reproduction.
**Limits.** One reader, one pass, one browser. Weeks 3 to 5 were walked as the Power seat and by
reading the other seats' tabs; the remaining domain seats see the same structure with other tabs.
The session plans of WP1 (`design/docs/orbit_north/winter2027/sessions/`) did not exist yet; the
order below follows `schedule.yaml` and the brief.
**Book** means *Concurrent Spacecraft Design* (`books/D1-concurrent-spacecraft-design`). **Catalogue
decision** means one of the 67 workbook decisions the logbook already knows
(`GET /api/logbook/decisions`), for example `D-2.3-ORBIT`.

---

## 1. Main findings

1. **The tool never says what to do next in the weeks the course uses it.** The status bar reads
   "Level 0 readiness 3/4 · Next: All elements frozen" for a person with no seat, "Nothing waiting
   for Customer" for a Customer and "Nothing waiting for Power" for Power, on a study where nothing
   has been designed. `GET /studies/{id}/team/next` answers `kind: none` for every seat: it only
   knows failing gate items, proposals to review and changed subscriptions.
2. **A new study arrives designed.** After the wizard, with a problem statement and two objectives
   typed, the study holds an orbit (SSO, 500 km, 97.39°, LTAN 10:30), a 3-year life, a 6 kg target,
   a payload (1 kg, 10 W, 10 Mbit/s, 25 % duty), eight subsystems with masses and powers, and a
   Harness block. Nobody chose these. Every analysis then returns "ok" with numbers (§4.3).
3. **The operational-orbit trade and its decision are built from two different lists** (five
   against eight), and neither lets the team choose which candidates to carry (§4.1).
4. **A second design option exists but is reached by a link named "branch"** in the presence bar,
   and the comparison sits behind a toggle on another tab (§4.2).
5. **Each activity tab is a long page.** Decide at mission level stacks nine sections (decision
   categorisation, mission trade, orbit trade, trade studies, open items, change control, change
   proposals, negotiations, sensitivity). A seat sees 6 to 17 tabs; with no seat, 19.
6. **The logbook is good at capturing a decision once the student is inside it** (options and
   numbers arrive prefilled, the catalogue question is shown, the book section is linked). It is
   closed by default, opens on "Entries", lists 67 decisions, and nothing asks for a record when
   a choice is applied.
7. **"Done" is shown for gates, not for steps.** Readiness counts (3/4) and the gate checklists
   exist; no step of weeks 1 to 5 shows its own completion.
8. **Help is one modal guide** ("Guide" button) written around the review gates. No screen has
   help for the field in front of the student; the book section is linked only from the logbook's
   decision view.

Counts from the walk: 35 steps in the tables below; the next action was evident at 10 of them.

---

## 2. Week 1: need, alternatives, "Create mission and start design"

| # | The student is trying to | The screen offers | Next action evident? | Information needed, and where it is | Filled in before anything is defined | "Done", and is it shown | Defects |
|---|---|---|---|---|---|---|---|
| 1.1 | get in | "Join the design session", one name field | yes | none | on c2o.live the signed-in name | joined: the start screen | none |
| 1.2 | start a mission | four buttons: Create New Mission, Join Active Study, Load from File, Load Example Mission | yes for the first person; for the other 24 "Join Active Study" is the right button and nothing says so | which study to join: nowhere on the screen | nothing | n/a | W1-1 |
| 1.3 | state the problem | name, problem statement, operational context, seven mission types | yes ("Next" is disabled with the reason until the statement is typed) | what a good problem statement contains: one prompt line on screen; book §4.1; workbook 1.4 Part B | mission type "Earth Observation" is preselected | the step gets a tick | W1-2 |
| 1.4 | name stakeholders and objectives | rows with role and key need; objectives with priority and measure; two "Record … decision" links | yes | stakeholder roles: on screen; measurable objectives: book §4.3 | first objective row "O1, Primary" | tick; needs two objectives | none |
| 1.5 | record the stakeholder decision | the logbook opens on `D-1.4-STAKEHOLDERS` with the typed stakeholder as an option | yes once open | the question to answer is on screen; book §4.2 linked | the options, from the step | "Save decision record" | W1-3 |
| 1.6 | decide whether space is the answer | 13 alternatives, each already numbered "#1 … #13" with GSD, revisit and cost; a rationale box appears after a choice | partly: "Next" stays disabled until a rationale is typed, and the reason shown is the generic "Complete the required fields" | how the ranking was made: nowhere; book §4.6 | the ranking and every figure; the list is the same for a fire mission and a farming mission | tick | W1-4, W1-5 |
| 1.7 | choose the starting architecture | five presets; then "Mission definition": spacecraft class, life, mass, orbit type, altitude, inclination, LTAN, launcher, disposal, payload (11 fields), communication link (7 fields), team size | no: one page carries about 35 fields, most of which cannot be decided in week 1 | spacecraft class: book §12.1; orbit type: §7.3; launch: §3.5; none linked from the page | class Nano, 3 years, 6 kg, SSO, 500 km, 97.39°, LTAN 10:30, natural decay, payload 1 kg / 10 W / 10 Mbit/s / 25 % / 1°, team of 7 to 9 | the mission is created | W1-6 (WP6) |
| 1.8 | export the week's decisions | Logbook › Download (Markdown, printable HTML) in the panel foot | no: the buttons are at the bottom of a closed panel | schedule.yaml asks for a PDF named `ON27_W01_DL_…`; the tool gives Markdown or HTML to print | n/a | "Everything is downloaded" appears in the end-of-session dialog | W1-7 |

Week 1 defects

- **W1-1** Start screen does not say which study the class is in. Reproduce: second person opens
  the site. Hand to WP6 (missions per class) and WP4 (registry).
- **W1-2** Mission type is preselected. Reproduce: open step 1; "Earth Observation" is pressed.
  Hand to WP6.
- **W1-3** Below 900 px of window width the logbook covers the whole page (`logbook.css`, the
  `max-width: 899px` rule), so the step being recorded is hidden while its record is written. At
  1366 px it docks (400 px, 480 px on Decisions) and leaves about 890 px for the work. WP7.
- **W1-4** Alternatives are ranked before the team has said what matters. Reproduce: reach step 3
  with any objectives; cards read "#1 — Commercial tasking" and so on. The ranking comes from
  `runTradeAnalysis()` on wizard defaults. Hand to WP6 (create-mission page); WP7 help says how to
  read the cards.
- **W1-5** The disabled "Next" on step 3 gives a generic reason. The missing item is the
  rationale. WP6.
- **W1-6** Design choices that cannot be made yet are asked for, with defaults that then count as
  the team's definition (finding 2). WP6 is reducing the page to class, orbit type and launch.
  WP7 takes over: the payload and link fields become tasks of weeks 2 to 4, and the analyses stop
  treating the defaults as defined (§4.3).
- **W1-7** The decision-log export is three clicks deep and not in the format the course asks
  for. WP6 owns the export; WP7 puts the download in the always-open panel.

---

## 3. Week 2: everyone as Customer, then mission and segment level

After "Create Mission" the workbench opens with the Seats drawer over it.

| # | The student is trying to | The screen offers | Next action evident? | Information needed, and where it is | Filled in before anything is defined | "Done", and is it shown | Defects |
|---|---|---|---|---|---|---|---|
| 2.1 | take the Customer role | Seats drawer: ten seat cards with "Claim", then Customer "Join", Observer "Join" | yes | what a Customer may do: one line on the card | nothing | the seat switch shows "Customer" | none |
| 2.2 | find where needs are written | tabs Blocks, Requirements, Traceability, Diagrams; status bar "Nothing waiting for Customer"; Requirements opens on a list with the two objectives as OBJ-O1, OBJ-O2 | no: the word "need" appears only as a filter chip "Stakeholder need" and inside Traceability | what a need is, against a requirement: book §4.2, §5.2; not on screen | objectives restated as "The mission shall Detect fires…" (capital kept, verb glued) | nothing shows that the needs are complete | W2-1, W2-2 |
| 2.3 | add a need | "+ Add Requirement" opens a form with level, type, text, verification method, threshold | partly: the form is a requirement form; level must be set to "Stakeholder need" by hand | measurable wording: book §5.3 (SMART); "SMART Check" button on screen | level defaults to the current level, method to Analysis | the row appears | W2-3 |
| 2.4 | see the mission need as a whole | Traceability › Mission need card: problem, stakeholders, objectives, MOEs | no (it is under Traceability) | on screen once found | from the wizard | no completeness mark | W2-2 |
| 2.5 | look at the mission and segment blocks | Blocks: one "Mission" block with "5 children"; level tabs 1 to 3 disabled with "Double-click a block at level 0 to open this level" | partly: the hint is in a tooltip on a disabled tab | segments: book §8.1 | five segments (Space, Ground, Launch, User, Operations), a Spacecraft system, a Ground Station system | readiness "Elements defined" | W2-4 |
| 2.6 | define modes | Modes tab (not on the Customer's tab list; Mission analysis has it): mode machine, power by mode, energy per orbit, data chain, equipment, rules and proposals | no: six sub-views, the first asks for a mode table | modes: book §18.2; power per mode: §8.4 | a proposed mode set appears after "Propose" | energy balance per mode | W2-5 |
| 2.7 | write mission requirements | Requirements › "Suggested templates · 7 for this level"; flow-down; SMART check | yes | book §5.2 to §5.5 | seven template sentences with blanks to fill ("[N] years", "[band]"): a good prompt, nothing decided for the student | "Requirements defined" in readiness turns true with one requirement | W2-6 |
| 2.8 | make mission-level decisions | Decide, level 0: nine stacked sections (finding 5) | no | which of the nine belongs to this week: nowhere | "Sensitivity" shows capacity 1,227 MB/day against a science target nobody entered | none | W2-7 |
| 2.9 | run the operational-orbit trade | "Evaluate Orbit Options" → 13 candidates ranked with score, each with Apply and Record; one "Record as trade" under the table | partly | what the score weighs: nowhere; book §7.3, §7.4 | every candidate and its score; rows 1 and 3 are the same orbit | none | W2-8, §4.1 |
| 2.10 | try a simple trade study | Decide › Trade studies: list, "New trade", then absolute-scale matrix or Pugh, weights, sensitivity, "Links and decision" | partly: a new trade starts with criteria Mass, Power, Cost, TRL, Risk and options "Option A/B/C" | weighting and scoring: book §4.5; video V-SCDF-10 | five criteria and three option names | the trade's status changes to "decided" when a decision with rationale is saved | W2-9 |
| 2.11 | define the non-space segments together | double-click Mission, then Ground Segment, Launch Segment, User Segment, Operations; Decide at level 1 adds constellation, ground trade, contact schedule | no: nothing says the four segments are this week's shared work | ground stations: book §17.1, §17.2; launch: §3.5; users and operations: §18.1 | Ground Station system; the ground analysis uses two catalogue stations (SvalSat and one more) with none selected | none | W2-10 |
| 2.12 | hand in the decision log | as 1.8 | no | as 1.8 | n/a | as 1.8 | W1-7 |

Week 2 defects

- **W2-1** No task for the Customer. Reproduce: join as Customer on a new study; the status bar
  says "Nothing waiting for Customer". WP7 (task list).
- **W2-2** Needs have no place of their own. They are a level filter in Requirements and a card
  under Traceability. WP7 task and help point to both; WP6 asked for an owner role and level on
  each requirement (handoff).
- **W2-3** The add form is the general requirement form: a Customer writing a need must set the
  level to "Stakeholder need" by hand. Not tested with 25 people writing at once; WP6 is asked to
  check identifiers under concurrent adds (handoff).
- **W2-4** Levels 1 to 3 look locked. They open by double-clicking a block, which nothing on the
  screen says. WP7 task steps name the action and offer a button.
- **W2-5** Modes is missing from the Customer and Payload tab lists although both own inputs to
  it. Seat catalogue (`seats/config`), WP6.
- **W2-6** "Requirements defined" in the readiness list is true as soon as one requirement
  exists (here the two restated objectives), so the mission level looks complete before the
  Customers have written anything. WP7 task state counts needs per stakeholder; the readiness
  rule is WP6's.
- **W2-7** Decide shows every tool of the level at once. WP7 (focus on the current task).
- **W2-8** Orbit trade: duplicate candidate "Current mission orbit (500 km, 97.4°)" beside "SSO
  500 km"; revisit reads 194 d for a 2.7 m GSD because the default payload has no swath; the
  three top scores tie at 80 %. Server (`lifecycle/orbit-trade`), WP6; WP7 removes the duplicate
  from the option list it builds and states which inputs the scores rest on.
- **W2-9** A new trade is pre-seeded with five criteria and "Option A/B/C". WP7.
- **W2-10** The ground-segment analysis runs with stations nobody selected. WP7 gating (§4.3);
  server default, WP6.

---

## 4. The owner's three examples, with causes

### 4.1 Operational-orbit trade: no subset, five against eight

*Reproduce.* Mission analysis seat, level 0, Decide › Orbit Trade Study › Evaluate Orbit Options.
Thirteen candidates are listed. "Record as trade" creates trade `T-M01` with eight options
lettered A to H. "Record" on a row opens catalogue decision `D-2.3-ORBIT` with five options (six
when the row picked is not in the first five).

*Cause, in `design/frontend/src/workbench/DecisionPanel.tsx`.*

- line 605, `orbitOptions()`: `const top = candidates.slice(0, 5)` builds the decision record's
  options ("the trade's top five … plus the one picked");
- line 746, `RecordAsTradeButton`: `options={result.candidates.slice(0, 8).map((c, i) => ({ id:
  String.fromCharCode(65 + i), … }))}` builds the trade's options A to H.

Two slices of one ranked list, made in two places, with no shared state. The count in each is a
constant in the code; the team's choice does not enter. Nothing in the widget holds a selection,
so a subset cannot be chosen: `RecordAsTradeButton` takes the array it is given. The server is not
the limit: `POST /studies/{id}/trades/from-tool` accepts any two or more options.

The same pattern is in the ground trade (line 929, `result.alternatives.slice(0, 8)`).

A third list exists: after the trade is decided, `POST …/trades/{id}/decision` writes a study
decision record from the trade's own options, so a team that used both buttons holds one decision
with five or six options in a person's logbook and one with eight in the study.

*Fix (WP7).* One selection in the widget (a checkbox per candidate, the current orbit and the
duplicates marked), used by "Record as trade" and by "Record"; letters assigned to the chosen
candidates in their order; the logbook decision shows the trade's options when a trade exists.

### 4.2 Analyses: a second option to compare; purpose, inputs and outputs

*How a second option is made today.* In the presence bar (top right, beside the name list) is
"Option [Baseline ▾] branch". "branch" opens a prompt "Branch "Baseline" as:". The new option
becomes active; every analysis run and parameter read is then scoped to it. The comparison is in
the Analyses tab behind the toggle "Compare options", which renders `OptionCompare`. Nothing on
the Analyses tab says that options exist, and "branch" is the only word for it.

*What each analysis says about itself today.* One line, "needs: …", shown only before the first
run (`CARD_NEEDS` in `workbench/AnalysesPanel.tsx`); after a run the line is replaced by three
headline numbers. No purpose, no outputs, no statement of what decision the result informs, no
owner per input.

| Analysis | Purpose (as the code does it) | Inputs it reads | Outputs it writes | Decision it informs |
|---|---|---|---|---|
| Design loop | sizes each subsystem from the mission definition and iterates to consistent budgets | orbit, payload, life, mass limit (study.requirements); subsystems by domain | about 150 agent parameters; mass, power, data and cost budgets | budget allocations (`D-2.4-MASS`, `D-2.4-POWER`) |
| Mission simulation | flies the mode sequence over 15 orbits for energy and data | modes with power and data rate; battery capacity; array EOL power; orbit | minimum state of charge, energy balance per orbit, data backlog, time in safe mode | modes and duty cycles (`D-5.2-MODES`, `D-2.4-POWER`), battery (`D-3.1-BATTERY`) |
| Ground segment | contact time and data return for the chosen stations | selected stations; band and rate; orbit; data generated | contact min/day, GB/day returned against generated, minimum link margin | station network (`D-5.1-GROUND`), data budget (`D-3.3-DATA`) |
| Physics | mass properties, disturbance torques and wheel margin, thermal extremes | component masses, sizes and positions; wheel; pointing requirement; dissipations | total mass, centre of mass, inertia, torques, wheel margin, worst thermal margin | configuration (`D-3.4-FORMFACTOR`), wheels (`D-3.2-WHEELS`), thermal approach (`D-3.1-THERMAL`) |
| V&V | closes requirement thresholds against analysis results | requirements with a method and a threshold parameter | closure %, items passed and failed | verification methods (`D-4.2-METHODS`) |
| FMECA | failure modes per component, single points on critical functions | components with domain, quantity or redundancy; functions allocated | maximum RPN, single-point failures | accepted single points (`D-4.3-SPF`) |

### 4.3 Results before their inputs are defined

*Reproduce.* New study from the wizard with only the problem, one stakeholder and two objectives
typed, preset "Single Spacecraft (LEO)". Claim any seat. Run each analysis.

| Analysis | Result on the untouched study | Where the inputs came from |
|---|---|---|
| Design loop | converged in 3 iterations, 156 parameters; dry mass 4.74 kg; margin to limit 0.31 kg | orbit, payload, life and mass limit from the wizard's prefilled fields; class-based sizing |
| Mission simulation | ok; minimum state of charge 73.75 %; +2.77 Wh per orbit; modes "Nominal Science, Safe Mode, Downlink, Eclipse" | a default mode set and battery made by the server when none exists |
| Ground segment | ok; 125 min/day contact; 1.88 of 27 GB/day returned; 2 stations (SvalSat first) | two catalogue stations chosen by the server; 10 Mbit/s from the default payload |
| Physics | ok; 3.95 kg; wheel margin 636 %; thermal margin −12.2 °C; "8 components auto-placed" | masses and powers of the preset's eight subsystems; automatic placement |
| V&V | ok; 0 of 2 | the two objectives restated as requirements |
| FMECA | ok; 14 modes, 8 single points | the preset subsystems |

The Analyses tab then lists seven conflicts (six major), for example "Data return below
generation: add 1675 min/day of contact", against numbers no one entered. The Budget tab shows
"Spacecraft 4.74 kg" with a mass per subsystem.

*Cause.* Three layers each supply a value when none is given, and none records that it did:

1. the wizard's architecture step (`MissionWizard.tsx`, `MissionDefinitionFields.tsx`) starts its
   fields at working values and posts them as `study.requirements`;
2. the architecture preset seeds subsystem blocks with `mass_kg` and `power_avg_w`
   (`POST /studies/{id}/product-tree/default`, "Single Spacecraft (LEO)", class Nano: Payload 1.0 kg / 3 W, EPS 0.6 / 0.5,
   AOCS 0.5 / 1.5, Communications 0.3 / 2.0, OBC 0.15 / 0.5, Thermal 0.1 / 0.5, Structure 0.8 / 0,
   Propulsion 0.5 / 1.0);
3. each analysis service fills what is still missing (default modes, default stations, automatic
   placement) and returns status `ok`.

The front end has no notion of an input being defined: `AnalysesPanel` enables "Run" always, and
"Run Analysis" in the status bar is the primary button of the screen from the first minute.

*Fix (WP7, front end).* Each analysis declares its required inputs with the owner role. An input
counts as defined when a person has confirmed it or accepted an offered default (stored per
study, shown with name, role and date). "Run" is unavailable until the required inputs are
defined, and the card says which are missing and who owns them. Accepting a default writes a
decision entry marked "default accepted" and an open assumption in the study's register. Results
of earlier runs made on unconfirmed inputs are shown as "run on unconfirmed inputs".
*For WP6 (model).* A provenance field on mission-definition values and element budgets (who set
it, or "preset"), presets that seed blocks without masses and powers, and analysis services that
report missing inputs in place of filling them.

---

## 5. Weeks 3 and 4: space-segment subteams

Walked as Power (`power_engineer`). Switching to the seat moves the view to the Spacecraft
(level 2) and opens Budget.

| # | The student is trying to | The screen offers | Next action evident? | Information needed, and where it is | Filled in before anything is defined | "Done", and is it shown | Defects |
|---|---|---|---|---|---|---|---|
| 3.1 | find the subsystem | level 2 block diagram with nine subsystem blocks; tabs Blocks, Spacecraft, Modes, Budget, Interfaces, Electrical, FDIR, AOCS modes, Decide, Analyses, Diagrams | partly: the seat lands on Budget at level 2; its own subsystem is one double-click away and nothing says so | which blocks are mine: owner shown on allocation rows only | EPS 0.6 kg / 0.5 W | none | W3-1 |
| 3.2 | know what the subsystem must do | Requirements is not on the Power tab list; "Show all" adds it read-only | no | parent requirements: Requirements (hidden); book §9.1 | none flowed down | none | W3-2 |
| 3.3 | size the array and battery | Budget › Power; Modes › Energy per orbit; Analyses › Mission simulation; Electrical | no: four places, no order | book §9.2, §9.3; videos V-DES-07, V-SCDF-02 | orbit-average load from default modes | energy balance sign per mode | W3-3 |
| 3.4 | choose equipment | Blocks at level 3 › "Equipment" browser, by category, with need marks | yes once inside | book §13.1 to §13.3; video V-SCDF-09 | catalogue items carry mass and power (expected: catalogue data) | the block lists its children | none |
| 3.5 | look at every part of the subsystem | each child block has parameters, interfaces, modes, FDIR rows | no: no list of parts with a "looked at" state | schedule.yaml week 4 gives a coverage checklist as a handout | preset values | none | W3-4 |
| 3.6 | use rules and proposals | Modes › "Rules & proposals": run the rule set, accept or reject each proposal; Interfaces › "Propose"; Budget › "Propose from the roll-up" | partly | what a rule checks: `design/docs/RULES_AND_AI.md`; not linked | proposals are computed from the preset masses | accepted / rejected counts | W3-5 (WP6) |
| 3.7 | change a value another seat owns | the edit is intercepted: "owned by Power, your change goes to them for review"; Seats › Review lists pending changes | yes | on screen | n/a | the change shows as pending, then accepted or rejected with a comment | none |
| 3.8 | raise an issue | Analyses › Conflicts › "Resolve"; Decide › Open items; V&V › RIDs | no: three registers | which register for what: nowhere | seven conflicts from default data | open counts | W3-6 (WP6 for level scope) |
| 3.9 | record subsystem decisions | "Record decision" on Budget, Blocks, Electrical; catalogue decisions `D-3.1-*` for Power | yes where the button is; nothing prompts | on screen in the logbook | options and numbers from the tab | the catalogue shows recorded against open per gate | W3-7 |

Weeks 3 and 4 defects

- **W3-1** The seat lands on the whole spacecraft, on a budget table. WP7 first task for a
  subteam opens its own subsystem block.
- **W3-2** Requirements is not on the tab list of Power, AOCS, Thermal, Structures, Propulsion
  or Comms. Seat catalogue, WP6; WP7 task steps open it read-only.
- **W3-3** Sizing is spread over four tabs with no order. WP7 (task steps name each place in
  turn).
- **W3-4** No per-part coverage. WP7 derives it from the subsystem's child blocks (opened,
  sized, or marked open).
- **W3-5** Rules and proposals offer run, accept and reject; a seat cannot write its own
  proposal. In the brief; WP6.
- **W3-6** Conflicts, open items and RIDs are three lists, none filtered to the level in work.
  WP6 (level scoping); WP7 shows the count for the current level in the task list.
- **W3-7** Applying a value does not ask for a decision record. WP7 (logbook "record now" after
  a change, and on closing a task).

---

## 6. Week 5: conflicts across subsystems, PDR preparation, exports

| # | The student is trying to | The screen offers | Next action evident? | Information needed, and where it is | Filled in before anything is defined | "Done", and is it shown | Defects |
|---|---|---|---|---|---|---|---|
| 5.1 | see every conflict between subsystems | Analyses › Conflicts (by analysis); Decide › Negotiations (N1, N3, N7, GS4 templates); Budget › allocation ledger; Seats › Review | no: four places | which shared numbers exist and who owns each: the server has `GET /studies/{id}/key-numbers`; no screen lists them for the whole team | conflict texts with suggested fixes | negotiation "agreed n of m"; ledger "agreed by their owners" | W5-1 |
| 5.2 | resolve one | a negotiation record: options with computed effects, choice, each seat signs; or "Resolve" on a conflict | yes inside a negotiation | book §8.4, §12.5; videos V-SCDF-18, V-SCDF-19 | the options' computed effects | signatures; a changed choice clears them | none |
| 5.3 | re-check what an earlier change broke | analyses show "stale" after an input changes | partly: the badge is on the Analyses tab only | which task to redo: nowhere | n/a | "stale" clears on re-run | W5-2 |
| 5.4 | check readiness for PDR | level tab V&V › gate checklist for PDR; logbook catalogue "PDR 0/2 … open" | partly | PDR criteria: on screen; book §16.5; video V-SCDF-23 | criteria computed from the model | must-pass items pass or fail | none |
| 5.5 | export for the PDR | "Export" opens a dialog that starts with model exchange (Capella, ECSS-E-TM-10-25, ReqIF, SysML v2, COMET) and imports; "PDR review data pack · ZIP" is the fourth row of the second group | no | which export the course wants: schedule.yaml (PDR report and deck); video NEW-EXPORT-01 planned | n/a | a file downloads | W5-3 |
| 5.6 | hand in the decision log | as 1.8 | no | as 1.8 | n/a | as 1.8 | W1-7 |

Week 5 defects

- **W5-1** Cross-subsystem conflicts have no single list. WP7 task list for week 5 gathers the
  open counts and links; a single register is a model question for WP6.
- **W5-2** A stale analysis does not become anyone's task. WP7 (iteration tasks: "the orbit
  changed after the power sizing: re-check").
- **W5-3** The export dialog leads with tool-exchange formats a student will not use. WP7 help
  for the PDR task names the two exports the course needs; reordering the dialog is offered to
  the owner as a question.

---

## 7. What is pre-filled, in one place

| Value | Set by | Seen by the student as |
|---|---|---|
| Mission type "Earth Observation" | wizard step 1 default | a pressed chip |
| Alternatives ranked #1 to #13 with GSD, revisit, cost | wizard step 3, from a fixed catalogue scored on defaults | a ranking |
| Class Nano, 3 years, 6 kg | wizard step 4 defaults | the mission definition |
| SSO, 500 km, 97.39°, LTAN 10:30, natural decay | wizard step 4 defaults | the mission orbit; candidate 3 of the orbit trade |
| Payload 1 kg, 10 W, 10 Mbit/s, 25 %, 1° | wizard step 4 defaults | a payload |
| Five segments, Spacecraft, Ground Station | architecture preset | blocks |
| Eight subsystems with mass and power, Harness | architecture preset | a mass budget of 4.74 kg |
| Modes Nominal Science, Safe, Downlink, Eclipse | mission-simulation service default | a mode set |
| Two ground stations | ground-segment service default | "2 stations" |
| Component positions | physics service automatic placement | a centre of mass |
| Trade criteria Mass, Power, Cost, TRL, Risk; options A, B, C | `DEFAULT_CRITERIA` in `DecisionPanel.tsx` | a new trade |
| Science-volume sensitivity 5 to 25 MB/day | `SensitivityView` on the study's models | a chart under Decide |

---

## 8. Decisions met, by kind

Following the classes of `docs/plan_2026-12/worked_example/LEARNER_JOURNEY.md`: TRIVIAL (a
default or a lookup), JUDGEMENT (one role weighing a trade), COLLABORATIVE (several roles needed
at once).

| Week | As the tool stands | With defaults removed and the task flow |
|---|---|---|
| 1 | problem, stakeholders, objectives (collaborative); space or not (judgement, but ranked for them); class, orbit, payload, link (trivial: defaults) | class, orbit type, launch approach become judgements with the book section beside them |
| 2 | needs (collaborative in intent, unguided); orbit (trivial: "Apply" on rank 1); non-space segments (trivial: preset) | orbit becomes collaborative (Payload brings resolution and swath, Mission analysis lifetime and eclipse, Comms contact time, Power eclipse energy); stations and users become a whole-class decision |
| 3 and 4 | most sizing is trivial because the budget closes at 4.74 of 6 kg on preset masses | each role must enter or accept its numbers, so the first roll-up is theirs and can fail |
| 5 | negotiations are well built (collaborative) but optional | each stale analysis and each open negotiation is a task with the roles named |

---

## 9. What WP7 builds from this (order of work)

1. Task list per role and level, derived from the study's state, with the stage set by the
   instructor (findings 1, 5, 7; W2-1, W2-4, W3-1, W3-3, W3-4, W5-1, W5-2).
2. Contextual help per task and screen, English and International French, with the NFI example,
   book section and video (finding 8).
3. Analyses: purpose, inputs with owner and state, outputs, decision informed; gating on defined
   inputs; accepted defaults logged; "Compare a second option" as one action (§4.2, §4.3).
4. Trades: one chosen option list for the orbit and ground trades, used by the trade and the
   decision; new trades start empty (§4.1, W2-9).
5. Logbook: always open, collapsible to a strip, a "Now" view for the current task (finding 6,
   W3-7, W1-7).

Handed to WP6 or the owner: W1-1, W1-2, W1-4, W1-5, W1-6, W2-3, W2-5, W2-8 (server part), W2-10
(server part), W3-2, W3-5, W3-6, the provenance field and the unseeded presets of §4.3, and the
export dialog order (W5-3).

Screenshots of the build as walked are in `docs/plan_2027-01/spacecdf_guided/before/`.
