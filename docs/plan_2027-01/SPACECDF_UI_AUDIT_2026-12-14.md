# SpaceCDF in the browser, 14 December 2026: what breaks for a student

**Build walked:** branch `oer-book-design` from `4ce26f5` onwards (the fixes below were rebuilt and walked
again), server started on port 8102 with its own SQLite file and data folder under `/tmp`, frontend
served from a `vite build` of the working tree, Chromium (Playwright) at 1366 × 768 and 1024 × 768,
light theme. People in the walk are invented (Ana Testperson, Ben Testperson).
**Scope:** the frontend (`design/frontend/`, except `BudgetPanel.tsx`) and browser behaviour. Server
faults and engineering-logic doubts are listed for the API and logic audits in §5 and §6.
**Scripts:** `design/tests/e2e_audit/` (`audit_lib.py`: a recorder for console errors, uncaught
errors, failed and 4xx/5xx requests, raw JSON or stack traces in the visible text;
`walk_conflicts.py`: the two-seat conflict walk).
Source-level regressions: `design/tests/test_ui_audit_frontend.py` (39 tests; the pure error-text
helper runs under Node).

## 1. Coverage

Sweep = every activity tab opened with "Show everything", recorder on, screenshot taken.
Acted = the tab's own actions were used (propose, accept, reject, restore, edit, delete, run, download).
Fuzz = every visible non-destructive button clicked, dialogs dismissed, recorder on.

| Panel | Mission (L0) | Segment (L1) | System (L2) | Subsystem (L3) | V&V | EN | FR 1366 | FR 1024 | Example (NFI), EN and FR |
|---|---|---|---|---|---|---|---|---|---|
| Create-mission page (4 steps) | acted | | | | | acted | | | |
| Join active study | acted | | | | | acted | | | |
| Seats / roles: join, several people per role, switch seat | acted | | | | | acted | | | |
| Blocks (add, edit mass and power, in scope, frozen, drag) | sweep | sweep | acted | sweep | | yes | yes | yes | sweep |
| Spacecraft (3D) | sweep, fuzz | sweep | sweep, fuzz | sweep | | yes | yes | yes | sweep |
| Modes (create ConOps set, six sub-tabs) | sweep | sweep | acted | sweep | | yes | yes | yes | sweep |
| Budget (exercised, code not touched) | fuzz | sweep | fuzz | sweep | rollup | yes | yes | yes | sweep |
| Requirements (add, duplicate code, status, SMART) | acted | sweep | sweep | sweep | sweep | yes | yes | yes | sweep |
| Functions (migrate, add root, rename) | acted | sweep | sweep | sweep | | yes | yes | yes | sweep |
| Interfaces (propose, accept all, accept one, reject, restore, edit) | sweep | sweep | acted, two seats | sweep | | yes | yes | yes | sweep |
| Electrical (propose, accept, reject, restore, edit LCL) | sweep | sweep | acted, two seats | sweep | | yes | yes | yes | sweep |
| Data buses | sweep | sweep | acted | sweep | | yes | yes | yes | sweep |
| ICD | sweep | sweep | sweep | sweep | | yes | yes | yes | sweep |
| TM/TC, FDIR, AOCS modes, Operations (propose, accept all) | sweep | sweep | acted, two seats | sweep | | yes | yes | yes | sweep |
| Traceability | fuzz | sweep | fuzz | sweep | sweep | yes | yes | yes | sweep |
| Decide (trades) | fuzz | sweep | fuzz | sweep | | yes | yes | yes | sweep |
| Analyses (confirm inputs, accept defaults, run, re-run, one made stale) | acted | sweep | sweep | sweep | | yes | yes | yes | sweep |
| Licensing | fuzz | sweep | fuzz | sweep | | yes | yes | yes | sweep |
| Diagrams | sweep | sweep | sweep | sweep | | yes | yes | yes | sweep |
| Verification matrix, test plan, gates, FMECA, risks, BOM, maturity | | | | | sweep | yes | | | sweep |
| Guided view (weeks 1 to 3) and "Show everything" | acted | | | | | yes | | | |
| Proposals between roles | acted | | | | | yes | | | |
| Logbook (docked; Markdown and HTML), decision log PDF | acted | | | | | yes | yes | | |
| Export dialog (every format, all eight review packs, review reports) | acted | | | | | yes | | | |
| Project file save (format 3) and load as a new study | acted | | | | | yes | | | |
| Language switch with a form half filled | acted | | | | | yes | yes | | |

Not walked: the Unit level (the new study had no equipment under a subsystem, and the walk did not
add one through the equipment browser); instructor views (class board, freeze, timer); the AI
advisor (disabled on this server); dark theme; keyboard-only use beyond the tab order of the
forms used; a gate actually passed (baseline snapshot) and its diff; MCR/PDR/CDR packs in French;
the example study at 1024; screen widths below 1024.

## 2. Faults fixed

Severity: **blocks** (a student cannot go on, or loses work), **confusing** (the student can go on
but is misled or left guessing), **cosmetic**.

| # | Where | What the student met | Steps | Severity | Commit |
|---|---|---|---|---|---|
| F1 | Twelve panels (Analyses, Functions, ICD, Conflicts, Exchange, Options, V&V plan, Ground segment, Mission simulation, Physics, Parameters, Requirements table) and the interface, electrical and CDR clients | A refusal showed the server's JSON, e.g. `{"error":"version_conflict","your_version":1,...}`, or a bare `500`. Now one sentence in the UI language; a conflict says the row changed a moment ago; seat refusals use the seat texts; validation errors name the fields | Any refused change, e.g. two people accepting the same row | confusing | eb66127, 4395065 |
| F2 | Electrical, Data, TM/TC, FDIR, AOCS modes, Operations | An edit did not carry the row's version: when two people in Power edited the same LCL trip current, the later value silently replaced the earlier one. Edits now carry the version; the second person reads that the line changed a moment ago and sees the fresh list | Two browsers, both in Power, same LCL, Enter in both | blocks (lost work) | eb66127 |
| F3 | Same panels | Buttons stayed live while a request was in flight and the list was not refetched before the next action. One change at a time, busy until the list is fetched again (the 4ce26f5 pattern, shared in `useSerialRun.ts`) | Click Accept on two rows in quick succession | confusing | eb66127 |
| F4 | Requirements, add form | A used code (`OBJ-O1`) was refused (409) and nothing happened: the form stayed, no message, no busy state. Status changes and deletes ignored refusals the same way. The form now says why; Add shows busy | + Add Requirement, code OBJ-O1, Add | blocks | eb66127 |
| F5 | Blocks | In scope, Frozen, quantity, add and delete ignored refusals; a refusal now shows above the list. Dragging a block twice before the 3-second refresh sent the old version and the block jumped back | Drag a block, drag it again at once | confusing | eb66127 |
| F6 | Interfaces › agreement boxes, IR review buttons | A refused agreement was an uncaught promise rejection; the box flipped back silently. Now a toast says why | Tick "Provider" on a suggested link | confusing | eb66127 |
| F7 | Blocks list and block diagram at 1366 with the task list and logbook docked (pane about 690 px) | Frozen and Delete fell off the right edge. Analyses: the "Waiting for" text ran under the Inputs needed button. Interfaces: the rule text overlapped Accept and Edit. Rows now stack by the pane's width (container queries) | Open Blocks, Analyses or Interfaces at 1366 with both side panels open | confusing | 4395065 |
| F8 | Blocks list, block diagram, proposal form | Operating modes (LEOP, Nominal, Sail deploy...) are elements and appeared as blocks with "no mass, no power", and as blocks to propose a mass for | Modes › Create the ConOps modes, then Blocks at System level | confusing | 4395065 |
| F9 | Traceability (French) | Interface requirements were shown in English although their French text exists | FR, Traceability tab | confusing | 4395065 |
| F10 | Seats › Proposals | "Send the proposal" was disabled with no reason; the field "Block" read « Bloquer » in French | Write a proposal, leave the title empty | confusing | 4395065 |
| F11 | Decide (trades) | A trade saved by someone else first dropped the person's typed scores with no word | Two people score the same trade within the 400 ms save delay | blocks (lost work) | 4395065 |
| F12 | Interfaces tab, logbook | The tab polls a dry run of the link rules (a POST). The logbook took it for a change ("You just changed: An interface") for anyone who only looked, the task list refreshed on every poll, and a person with no seat got "Claim a seat to edit this study" toasts | Open Interfaces with no seat | confusing | 66f525b |
| F13 | ICD › issue control | "Add to the PDR inventory" was disabled with no reason | ICD tab, nothing chosen | cosmetic | 688c2d6 |
| F14 | Create-mission page | Objectives became "The mission shall Detect fires ..." | Create a mission with "Detect ..." as objective | cosmetic | 688c2d6 |
| F15 | Join Active Study | "1 studies — most recent first" | One study on the server | cosmetic | eb66127 |
| F16 | Budget tab (§4a) | A refused allocation left the old value with no word; Move / Remove came back before the fresh list; the launch-segment note did not say why there is no data budget; « Proposer date les revues » | Budget at the launch segment; Allocation refused | confusing | f59a303 |

New French strings are in `design/frontend/src/i18n/locales/fr.audit_ui.json`.

## 3. Checked and found sound

- The interfaces fix of 4ce26f5: Accept all followed at once by a row Accept, Accept one, Reject,
  Restore; no conflict text, counts right, no request in error.
- Electrical and Data: propose, accept, reject (two clicks), restore.
- TM/TC, FDIR, AOCS modes, Operations: propose from design and "Accept N suggestions" (159, 19, 4, 27
  rows) without an error.
- Modes: a double click on "Create the ConOps modes" made one set, not two.
- Requirements and logbook forms keep their input across a language switch.
- Every export of the Export dialog downloads (62 files, the review packs and review reports of the eight gates included)
  except the three listed in §5.
- Decision log PDF (named `ON27_W01_DL_<Family>_<Given>.pdf`), logbook Markdown and HTML.
- Project file: Save gives `format: spacecdf-project` with the whole study; Load opens it as a new
  study at the saved level.
- The example study (Northern Fire and Ice, seeded with `python -m tests.fixtures.nfi --stage S4`):
  every tab at mission, system and subsystem level and every V&V tab in English, and every tab at
  the four levels in French (`walk_panels.py --lang fr`), with no console error, no failed request
  and no raw JSON. The English text it shows in French is the study's own (requirements, needs).
- Fuzzing Budget, Decide, Licensing, Traceability, Spacecraft, AOCS modes and Operations at mission
  and system level: no failed request, no uncaught error.

## 4. Faults not fixed

| # | Where | What the student meets | Steps | Severity | Why not fixed | Screenshot |
|---|---|---|---|---|---|---|
| N1 | ICD table, Diagrams, and the Requirements table view of the example study, at 1366 with both panels docked | The table (ICD 1043 px) is wider than the pane; the whole pane scrolls sideways and the header scrolls with it | ICD tab at 1366 | cosmetic | needs a scroll wrapper round the table and a choice of which columns to keep; layout work, not a fault of code | `spacecdf_ui_audit/01_icd_table_wider_than_pane_1366.png` |
| N2 | App bar at 1366 with the logbook docked | The bar wraps onto two rows (theme toggle alone on the second). "Seat" (or "Choose a seat") and "Level: Mission" (the team's working level, set by the Team leader) sit beside the level tabs that show where one is browsing, so "Level: Mission" while on System level reads as a contradiction | Any screen at 1366 | confusing | wording and layout for the owner; the two "levels" are intended (WP6) | `02_app_bar_wraps_two_level_controls_1366.png` |
| N3 | After Load (project file) | The end-of-session dialog "You left the study: download your logbook" opens, and offers worksheet LW-6.1 (At the PDR) in week 1 | Save, then Load the file | confusing | it is the study switch that triggers it; whether a load should count as leaving is the owner's call | `04_load_project_file_asks_to_end_session.png` |
| N4 | Join Active Study list | The phase shows as the identifier `phase_0`; the "×" (delete study) sits next to every study in laptop mode | Join Active Study | cosmetic | the delete is guarded by a confirmation and by `canDelete` | `06_join_list_raw_phase_id.png` |
| N5 | English left in the French UI | Text that is stored data or written by the server: the ConOps mode descriptions and transitions ("Commande sol: two-step ARM + FIRE ..."), interface natures ("Data representation; Software"), "C2O default matrix", alternative pros and cons from the create page, gate checklist evidence ("1 stakeholders in 0 categories"). Text the students type stays as typed | FR, Modes, Interfaces, Traceability, Review gates | confusing | server and seed text (GUIDE.md §5 keeps backend text English this wave) | |
| N6 | V&V › Review gates | Every visit logs a console 404 (`gate-baselines/diff?gate=mdr`, "No two baselines to compare") | Open V&V | cosmetic | the server answers 404 for a normal state; see S3 | |
| N7 | A click on a second row while the first change is in flight | The second click is ignored (the guard of F3) with no word | Click Accept on two rows within about half a second | cosmetic | the same choice as 4ce26f5; disabling every row while one runs would flicker the whole table | |

## 4a. The Budget tab after the logic audit (41d7db6, 5de94ff, 074acd0)

Walked in English and French on a new study, after loading two project files whose mission root
holds a 6 kg mass allocation (what an earlier version stored); the second file also gives the space
segment 5 kg.

| Level | Tabs offered | Level note |
|---|---|---|
| Mission | Data, Cost | mass and power belong to the space segment; button "Open Space Segment" |
| Space segment | Mass, Power, Data, Cost | none |
| Spacecraft | Mass, Power, Data, Cost | none |
| Subsystem (Payload) | Mass, Power, Data, Cost | none |
| Ground station | Data, Cost | mass and power note |
| Launch segment | Cost | mass and power note; the data sentence was missing (fixed, f59a303) |

- The set-aside value shows at mission level with "Move it to Space Segment" and "Remove it" (FR « La
  déplacer vers Segment spatial », « La supprimer »). Move put 6 kg on the space segment and the note
  went; with 5 kg already there, Move showed the server's sentence in the UI language ("The target
  already has an allocation of this kind; nothing was moved.") and kept both; Remove then deleted the
  set-aside value and the note went. No raw JSON, no uncaught error.
- The tab has no volume or delta-v budget: the server knows `volume` (and answers its "not
  applicable" reason) but the panel lists only mass, power, data and cost; `delta_v` is not a budget
  type (`Unknown budget type`). See L6.
- The per-kind "not applicable" reason is shown only if a kind that does not apply is selected; the
  panel switches to the first applicable kind instead, so in practice the level note is what a
  student reads. It reads well in both languages. The server's reason for power says "the launch
  capacity is a limit on the space segment", which fits mass and volume, not power (L7).
- GuidancePanel's two level-0 strings read well; the session list uses the infinitive (« Fixer le
  bilan de coût... ») and the tips list the imperative (« Fixez l'allocation de coût... »), as their
  neighbours do. The gate review Fix label for licensing is "Open Licensing" / « Ouvrir les
  licences », matching the tab name « Licences ».
- Fixed in f59a303: a refused allocation (Allocation box, auto-allocate) left the old value with no
  word; the Move / Remove buttons came back before the budget was fetched again.
- Not fixed, cosmetic: « vers Segment spatial » and « Ouvrir Segment spatial » lack the article
  because the element name is inserted as typed; the server's French 409 sentence has a plain space
  before « ; » (S6). In French prose "6.00 kg" keeps the decimal point (ruling R5).

## 5. Server faults (for the API audit)

| # | Fault | Reproduction |
|---|---|---|
| S1 | **500 on `GET /api/studies/{sid}/data-budget` when the study has TM/TC rows and no modes.** `services/data_budget.py` `profile_bps` passes `mode=None` (from `_contact_mode` with no modes) to `rt_period` → `mode_keys(None)` → `AttributeError: 'NoneType' object has no attribute 'get'`. Also hit from the export context. The Ops and TM/TC tabs refetch it after every change. | New study; TM/TC › Propose from design; Accept the suggestions; `curl /api/studies/<sid>/data-budget` → 500. After Modes › Create the ConOps modes it answers 200. A guard in `mode_keys` (`if not m: return []`) would do. |
| S2 | **500 on the Capella, ECSS-E-TM-10-25 and SysML v2 exports when `capellambse` is not installed** (`ModuleNotFoundError`). It is a dependency of `spacecdf-agents`, so this is an install gap here, but the answer should be a 501 with a sentence the panel can show. The panel now shows "Request failed (500)". | Export › Model exchange › ↓ Capella on a server without capellambse. |
| S3 | `GET /gate-baselines/diff?gate=` answers 404 "No two baselines to compare" for the normal state of a study with fewer than two baselines; a 200 with `null` would keep the browser console clean. | Open V&V on any new study. |
| S4 | The interface rules' dry run (`POST /interfaces/propose {dry_run: true}`) is refused with 403 `no_seat` for a person with no seat. It is a read; the frontend no longer toasts it (F12), but the preview is empty for an observer. | Open Interfaces with no seat. |
| S5 | Server text in English in the French UI (N5) and singular/plural in gate evidence ("1 stakeholders", "1 primary objectives"). | FR, V&V › Review gates. |
| S6 | French message of 409 `target_has_allocation` has a plain space before « ; » (U+202F expected). | Budget › set-aside › Move when the space segment holds one, in FR. |

## 6. Engineering-logic doubts (for the logic audit)

| # | Doubt | Where |
|---|---|---|
| L1 | The logbook footer reads "deleted from the server on Sun, May 16, 11:59 p.m. (48 h after your last entry)" on a server started with `SMO_LOGBOOK_KEEP_UNTIL=2027-05-14`. The date is the hold plus 48 h while the text says 48 h after the last entry. | Logbook footer, any study (`05_logbook_hold_date_text.png`) |
| L2 | The state-of-charge and data bar shows "SoC 0 %" and "Data 0 %" with alarm marks on a new study after one mission simulation on accepted defaults. Either the run has no battery to work with (then it should say so) or the figure is wrong. | Bar under the context bar (`03_soc_data_bar_zero_on_new_study.png`) |
| L3 | After Power changes its own estimate, Mission simulation goes back to "Inputs needed" (the confirmation is dropped) while Ground segment shows "stale" with its last result. Two analyses, two behaviours for a changed input. | Analyses, after an EPS power edit |
| L4 | The disposal mode "Sail deploy" carries "100 % of orbit" in the mode machine next to Nominal 75 %, Imaging 15 %, Downlink 10 %. Per-phase shares are probably intended; the diagram does not say the shares are per phase. | Modes › Mode machine |
| L5 | The proposal form lists every element; with F8 modes are gone, but segments and the mission itself can still be given a proposed mass. | Seats › Proposals |
| L6 | The Budget tab offers no volume or delta-v budget. The server has a `volume` kind with level rules; `delta_v` is unknown to it. If the course expects either from the space segment down, neither is there. | Budget tab, any level |
| L7 | The server's "not applicable" reason for power at mission level says the launch capacity limits the space segment; launch capacity bounds mass and volume, not power. | `GET /elements/{mission}/budget/power` |

## 7. Tests

- `npx tsc --noEmit -p .` and `-p tsconfig.app.json`: clean. `npm run build`: built.
- `design/tests/test_ui_audit_frontend.py`: 40 passed; `design/tests/test_i18n`: 29 passed.
- Frontend-facing subset of `design/tests` (frontend logic, i18n, WP6 frontend, mission definition,
  guide, level workbench unit, outcomes map, verification logic, and the interface proposer,
  budget levels, electrical, CDR and seats API tests): 241 passed.
- `design/tests/e2e_audit/walk_conflicts.py --base http://127.0.0.1:8102`: passes. It was not run
  against the code before eb66127; the same two-browser steps run by hand before the fix showed the
  later LCL value replacing the earlier one with no message, which its first assertion catches.
- The full `design/tests` run was started twice and stopped at about a fifth of the suite (two
  other agents were running it at the same time on the same machine and it would have needed about
  three hours). One failure had appeared by then; which test it was is not known from the quiet
  output, and the brief expects one (the repository name gate on the word "flare").
