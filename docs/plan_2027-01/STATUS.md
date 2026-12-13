# SYS 5186 / GNG 3100, winter 2027: status of the build

Written 11 December 2026 at the end of the integration pass, for Franz. Read with
`ARCHITECTURE.md` (the contract between the packages) and `BRIEF_2026-12-11.md` (your brief).
Branch `oer-book-design`; nothing has been pushed.

## 1. What is built

| Package | Built | Where to look |
|---|---|---|
| WP1 course design pack | 12 session plans with timings; 24 notices (EN, FR) in three parts; `schedule.yaml` with every date computed; release calendar; Brightspace folder list; templates and briefs in both languages (readiness form as a fillable PDF, MCR template, decision-log guide, reflection, observation log, critique, PDR and mission-review briefs, portfolio briefs UG and graduate); outcomes map; new syllabus; instructor runbook; a checker (`tools/check_pack.py`, passes) | `design/docs/orbit_north/winter2027/` (README) |
| WP2 Moodle course | 12 weekly sections on the new calendar, dated release (20:45 the previous class day), timed bilingual notices, assignment pages (instructions only, Brightspace folder, file name, deadline), French H5P restored in the build with checks that refuse a missing or wrong-language package, upload and verify scripts, rollback, anonymous video statistics report | `design/moodle/` (README, `REBUILD_AND_UPLOAD_2027-01.md`) |
| WP3 videos | 28 new storyboards in EN and FR (V-CRS, V-SEAT, V-SCDF-25/26, V-OPS-14 to 16, V-CNSL), the 55 existing ones placed in the new weeks, silent draft packages, a languages check, the render-and-publish checklist. 11 videos render now; 17 wait on a check of their screens (`hold:`) | `video/RENDER_AND_PUBLISH_2027.md`, `video/new_video_ids.yaml` |
| WP4 registry and platform | Class registry on the welcome page (classes, class-list import CSV/XLSX in EN or FR, account batches for `c2o users import`, design roles with prepared sets, Garnet and Grey with operators and observers, missions and simulator access, timetable with drafts and import from the schedule); admin pages EN/FR; timetable controller (Cloud Scheduler and a Cloud Run function) that starts and stops the VMs; 2-step verification policy and checklist | `docs/plan_2027-01/CLASS_REGISTRY.md`, `deploy/gcp/README.md` ("Class registry and accounts", "Timetable controller") |
| WP5 operations crews | Several operators per position with one command key (or every operator), observers who cannot command and write timed comments with five tags, comments private until the instructor releases them, observation log and console log exports EN/FR, pause for the break, breakpoints of the slot, the outside-slot gate in mission control, listen-only voice for observers, the instructor's class panel | `sim/packages/smo-mcs/src/smo_mcs/crew*.py`, screenshots `docs/plan_2027-01/ops_seats/` |
| WP6 SpaceCDF model | Roles separate from people, any number of people per role, everyone in one role, prepared role sets with a time; create-mission page with three choices and supporting material, revisable later; proposals with accept, reject and counter-proposal; lists and issues scoped to the level in work; decision-log export (date range, header with name, role and mission, Brightspace file name, AI-use field); PDR snapshot; the course hold on logbooks | `docs/plan_2027-01/SPACECDF_HANDOFF.md`, screenshots `spacecdf_wp6/` |
| WP7 SpaceCDF guided use | Ordered task list per role and week with the rest hidden, help per task (EN, FR), the logbook always open with its "Now" box, the orbit trade on a chosen subset of A to H, analyses that state purpose, inputs and outputs, hold a second option and (with `SPACECDF_GUIDED=1`) refuse to run before their inputs are confirmed; coverage list (week 4) and conflict list (week 5) | `docs/plan_2027-01/SPACECDF_GUIDED.md`, screenshots `spacecdf_guided/` |
| Integration (this pass) | Video ids through the pack, Moodle and SpaceCDF's help; decision-log instructions matched to the tool; « journal de bord » everywhere; session plans weeks 1 to 5 and 7 to 11 checked against the tools; runbook for the platform; console plan by position for week 9; deployment wiring; accessibility pass; the failing checks fixed | this file, section 6 |

## 2. What you do, and when

### Before Monday 21 December

1. **Read the revised course pack** (section 7): the syllabus PDFs, the sheet of candidate mission needs, the table "What differs for graduate students". Your rulings of 11 December are applied; what is still open is in section 4 and in `design/docs/orbit_north/winter2027/OPEN_QUESTIONS.md`, and none of it blocks the start of term. Make the private pick list for weeks 10 and 11 and keep it off the repository.
2. **Commit the three files the privacy check kept out** (section 6.4), from your own terminal.
3. **Accounts, first checks** (`deploy/gcp/README.md`, "First class: accounts and 2-step verification checklist"): `deploy/gcp/c2o users seats` (room under 50?), `deploy/gcp/c2o users policy` (2-step verification enforced), organisational unit `Students` and `STUDENTS_OU` if wanted, a test with `test.student` in a private window.
4. **Deploy this version to the cloud** (section 2.6).

### Before Monday 4 January (week 1 opens at 09:00)

1. **Brightspace**: create the course space (Q19), the folders in `BRIGHTSPACE_FOLDERS.md` with their opening and due times, and the anonymous traffic-light survey. Attach the rubrics named there.
2. **Class list and accounts** (between 4 and 8 January, as soon as the list exists): admin page, Classes, upload, check the dry run, apply; Accounts, *Prepare a batch*; on your Mac `deploy/gcp/c2o users import ~/Downloads/c2o-b-….json`, then the same with `--apply`; print the slips (handed out in class on 11 January).
3. **Timetable**: admin page, Timetable, *Import from the course schedule* (dry run, then apply): twelve class slots and, in weeks 7 to 11, two practice slots after each class (to 23:00); untick *Draft* on the Wednesday and Thursday slots you keep (Q6); `deploy/gcp/c2o schedule show`.
4. **Registry roles for week 1**: Roles, Customer, *Everyone to this role*. Missions: the class mission entry (its SpaceCDF study is linked after class 1).
5. **Videos, first batch** (`video/RENDER_AND_PUBLISH_2027.md`): render `V-CRS-01` (set-up, needed 4 January) and `V-CRS-02` (MCR), French first; check `V-SCDF-25` with a silent take, remove its `hold:` line and render it. `python -m c2ovideo langs` before bundling.
6. **Moodle** (`design/moodle/REBUILD_AND_UPLOAD_2027-01.md`, sections 2 to 5): one-time server settings; on the Mac `python3 -m pytest -q tests` and `python3 course/manifest.py --bundle ~/orbit_north_bundle --allow-missing`; rsync; on the server `build_course.php --dry-run`, `build_course.php`, `notices.php --sync`, `verify_course.php`. The course is new (`ORBIT-NORTH-W27`); check that week 1 opens on 4 January at 09:00 and that the French H5P activities play.
7. **Candidate mission needs**: read `templates/mission_need_examples.{en,fr}.md` (the class chooses in week 1), change the candidates if you wish, rebuild the templates, print one per person.
8. Send students the set-up guide and the readiness form (`build/{en,fr}/setup_guide.pdf`, `templates/readiness_form.{en,fr}.pdf`).

### Before Monday 11 January (class 1)

1. 17:15: `https://app.c2o.live` opens (the controller started the ground VM). Sign in as a test student and walk week 1: design.c2o.live, a logbook entry in the Now box, Seats, Decision log, Download PDF.
2. `V-CRS-02` and `V-SCDF-25` published on Moodle by 20:45 (the week 2 section opens with the notice).
3. In class: slips, 2-step enrolment, the class mission created on the room screen; then in SpaceCDF Seats, Roles, *Copy roles from the registry*, and the task list's week set to 1.
4. After class: `deploy/gcp/c2o class sync`; link the class mission's SpaceCDF study in the registry (Missions).

### Each later date

| By | What |
|---|---|
| Sun 17 Jan | Merge the MCR PDFs into one deck; post the running order. Draft the subteams from the readiness forms. In SpaceCDF prepare the week 2 role set (assign, *Save the current roles*, *Apply at* 19:20, then Customer, *Put everyone in*). |
| Mon 11 Jan 20:45 | `V-SCDF-27` (saying how each requirement will be checked; owner ruling 4) in the week 2 section, after its silent take. |
| Mon 18 Jan 20:45 | Videos `V-SEAT-01` to `V-SEAT-11` published (batch 2; they wait on a check of their captures against the guided screens: ask for the storyboards to be finished). |
| Mon 25 Jan 20:45 | `V-CRS-03` (PDR) published. |
| Mon 1 Feb 20:45 | `V-SCDF-26` (exports for the PDR) published, after a silent take. |
| Sun 21 Feb | Schedule the PDR snapshot for 22 February 17:30 (runbook, "PDR snapshot"). |
| Mon 22 Feb 20:45 | `V-OPS-14` and `V-OPS-15` published (`V-OPS-15` after its capture check). Prepared set for teams and positions (week 7, applied at 18:35). |
| Mon 1 Mar 20:45 | `V-OPS-16` published. |
| Mon 8 Mar 20:45 | `V-CNSL-01` to `V-CNSL-07` published (after their capture checks). |
| By Mon 22 Feb | Course breakpoints built on the simulator VM (`SIM_SESSIONS.md` §8; nothing in the deployment builds them yet). |
| Sun 14 Mar | Week 9 slot: *Console plan by position* for block E's mixed crew. Clocks change: check the slot shows 17:30. |
| Mon 22 Mar, Mon 5 Apr | The evening's scenario from your private pick list, started from the instructor console at 17:45; the slot's scenario field stays empty. |
| Mon 15 Mar 20:45 | `V-CRS-04` (simulation day) published. |
| Mon 5 Apr 20:45 | `V-CRS-05` (portfolio) published. |
| Thu 22 Apr | Portfolio deadline (Q2). |
| After the term | Set the class to archived (not built: section 5), close the accounts on the agreed date, delete the Moodle backups. |

### 2.6 Deploying this version (commands)

On the Mac, from the repository (after pushing the branch where the VMs pull from, or setting `REPO_REF`):

```bash
cd ~/c2o && git pull
bash deploy/gcp/setup.sh                    # new metadata: the design screen's IAP audience for the registry
deploy/gcp/c2o users login                  # once, if not done since the registry landed
deploy/gcp/c2o schedule deploy              # the controller function, after a code update
```

On the ground VM:

```bash
gcloud compute ssh c2o-ground-vm --zone=northamerica-northeast2-a --tunnel-through-iap
sudo nano /opt/c2o/sim/docker/ground.env    # SMO_LOGBOOK_KEEP_UNTIL=<date you choose>, see O1
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh update     # pull, rebuild (SpaceCDF image with reportlab), restart
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh    # writes registry.env with both IAP audiences
```

Then the smoke test of `deploy/gcp/README.md` §10, plus: a student account opens design.c2o.live and
the instructor's Seats, Roles, *Copy roles from the registry* succeeds (it needs the design
audience); `https://ops.c2o.live/seats` shows the class panel during a `sim` slot.

`SPACECDF_GUIDED=1` and `SPACECDF_REGISTRY_URL=http://portal:8090` are compose defaults for the
SpaceCDF service; `SMO_LOGBOOK_KEEP_UNTIL` is read from `ground.env` by every logbook service.

## 3. WP5 deployment notes

* Mission control reads the class registry from the ground workspace volume (`workspace/registry`,
  the same folder the welcome page writes; `SMO_REGISTRY_DIR` overrides). It needs `SMO_SEATS=iap`
  (set by the GCP env example) and the registry code from the image's `tools/`. `SMO_CREW=off`
  turns the crews off (the seat board then works as before).
* Comments and console records of a class session are deleted 14 days after the session
  (`SMO_OPS_RETENTION_DAYS`) or 30 days after the end of term for a class session
  (`SMO_OPS_AFTER_TERM_DAYS`), whichever is later, and never before `SMO_LOGBOOK_KEEP_UNTIL`. The
  class panel shows the date.
* `SMO_CREW_OUTSIDE_SLOT` overrides the class's outside-slot setting (`view` or `blocked`).
* The instructor's class panel is on `https://ops.c2o.live/seats` and in the instructor
  console's Crew view (`https://sim.c2o.live`); the admin pages link to both.
* The outside-slot gate covers mission control only. The planner, the delayed-TM viewer, the
  orbit tools and the radio view have their own identity code and no shared middleware: they
  stay open to every signed-in account during and outside slots (gap G9).

## 4. Open questions for you, with the default the build uses

Course design. Your rulings of 11 December (evening) settled Q1 to Q5, Q7 to Q12, Q14 to Q21, the after-class part of Q6, and O1; the table shows each as decided. `design/docs/orbit_north/winter2027/OPEN_QUESTIONS.md` holds the same list with where each decision is applied, and the questions the revision raised (Q22 to Q33).

| # | Question | Default now |
|---|---|---|
| Q1 | The need brief for week 1: theme; one mission for the class? | **Decided:** one class mission; the class chooses the need in week 1 from a sheet of candidates. |
| Q2 | Portfolio deadline Thursday 22 April 23:59? | **Decided:** yes. |
| Q3 | Assessment weights (`ASSESSMENT_WEIGHTS.md`) | **Decided:** A1 2/2, A2 8/8, A3 15/10, A4 25/25, A5 5/3, A6 15/15, A7 10/10, A8 10/7, A9 10/20 (GNG 3100 / SYS 5186); row 1.3 inside A4, shares recomputed (Q23). |
| Q4 | What each team flies in weeks 10 and 11 | **Decided:** the same routine operations day for both, a different contingency each week, the choice kept private. |
| Q5 | MCR logistics | **Decided:** individual, 5 slides, 1 minute; you build the deck; 30 minutes in class (about 15 students). Above 20 students: Q28. |
| Q6 | Optional open labs (Wednesdays, weeks 3 to 5 and reading week) and Wednesday or Thursday simulator practice slots: which, when? | **Decided in part:** on simulator days the simulator stays up to 23:00 with two team practice slots after class. The other slots are imported as drafts; nothing starts until you untick *Draft*. |
| Q7 | PDR report due Thursday 25 February or Sunday 28? Guest reviewer? Deck at 12:00? | **Decided:** Thursday 25 February; deck Monday 22 February at 12:00; no guest planned. |
| Q8 | Do students hold the Team leader role? | Yes, every role. |
| Q9 | Regulation | **Decided:** worked in weeks 3 and 4 as tasks in the tool; assessed in the PDR. |
| Q10 | Late and missed work | **Decided:** no policy text in the syllabus. |
| Q11 | Traffic-light survey: paper or Brightspace; which three questions? | Pace, clarity, tools; either medium. |
| Q12 | Observer critique reports individual; passed to the observed team with names? | Individual; passed on 9 April, with names. |
| Q13 | Rooms, and the recording notice in the syllabus | To be confirmed; notice kept. |
| Q14 | Contact address for students | As in the syllabus and set-up guide. |
| Q15 | Graduate students spread one per subteam? | Yes. |
| Q16 | Simulator speed | **Decided** (`SIM_SESSIONS.md` §1): frozen for the break; real speed around each pass, ten times between passes on the Flight Director's call. |
| Q17 | Team names in French | Grenat and Gris. |
| Q18 | A teaching assistant for weeks 1 and 2? | Planned for one instructor. |
| Q19 | One Brightspace space or two; file prefix `ON27`? | One space; `ON27`. |
| Q20 | Delete the November 12-week syllabus files? | Kept. |
| Q21 | Which weeks carry a decision log | Weeks 1 to 5, 8 and 9, and the simulation week in which the student's team is on console. |

Q8, Q11, Q12, Q14, Q15, Q17 to Q21: the defaults shown are accepted. Q13 (rooms) is still open.

Your rulings of 11 December (afternoon, `OWNER_RULINGS_2026-12-11.md`) are applied by the packages concerned: the open site offers the two published books only and has no documentation page; must-have mission requirements need a path to acceptance or orbit; two must-pass PDR lines; subsystem verification from week 3; the video `V-SCDF-27`; rubric row 1.3 inside A4, with its shares recomputed in `ASSESSMENT_WEIGHTS.md` (3 % on each of rows 1.2, 1.3, 3.1, 3.2, 2.4 and 4.4, 2 % on row 3.4, 5 % on the reflection).

Platform, tools and videos (from the packages' reports and this pass):

| # | Question | Default now |
|---|---|---|
| O1 | The course hold date for logbooks (`SMO_LOGBOOK_KEEP_UNTIL`) | **Decided:** 2027-05-14. It is still unset in the repository: set it in `ground.env` on the ground VM (section 2.6). Without it a logbook is deleted 48 hours after its last entry. |
| O2 | Released observer comments: with the observer's name, or anonymous? (WP5) | Named, as Q12 assumes for the critique reports. |
| O3 | Deletion dates of operations comments and console records (WP5) | 14 days after the session, or 30 days after the end of term for class sessions, whichever is later, never before O1. |
| O4 | The "where am I" bar (team, position, role, command key) on the planner and the other operations tools, not only mission control? (WP5) | Mission control only. |
| O5 | Show the team on console on the wall display? (WP5) | Not shown. |
| O6 | The outside-slot gate for the planner, delayed TM, orbit tools and radio view (G9) | Open to every signed-in account; the simulator itself runs only in slots, so these show archived data outside them. |
| O7 | A single `guide/facts` request in SpaceCDF (WP7 measured 40 people at 21.5 requests per second with no errors on 2 CPUs) | Not built; enough for one class of 25 to 40. |
| O8 | Provenance of every model value and an "accepted default" flag on the value itself (WP7 asked WP6) | Confirmations kept in the guide's own record; defaults logged as decisions and assumptions. |
| O9 | The orbit trade service still offers the current orbit as an extra candidate (WP7) | The list marks it "same orbit as …". |
| O10 | A screen to change the launch option after week 1 (WP6/WP7) | Only on the create-mission page or by a proposal; no workbench screen. |
| O11 | Short need codes (`SN-01`) in place of `REQ-xxxxxxxx` (WP6) | Not built. |
| O12 | Alumni access after the term (WP4, designed, not built) | One term of read-only access, if built; the 50-account cap counts suspended accounts. |
| O13 | Keep the old summer-intensive Moodle layout (`C2O_COURSE_LAYOUT=intensive`)? (WP2) | Kept. |
| O14 | Render the 17 held videos: who checks each capture against the real screens, and when? (WP3) | Asked per batch, in the order of the need-by dates in section 2. |
| O15 | Grade item for the operator session (A6), which has no folder | One Brightspace grade item without a folder, marked live. |
| O16 | Outcome tags proposed at integration for ten new worksheets and the 29 new videos (`design/configs/outcomes/orbit_north_outcomes.yaml`, marked "owner to confirm"); the split of A4 with row 1.3 (ruling 5) | As tagged. A4 split recomputed in the course pack (Q23); the outcomes file itself still holds the November assessments (Q33). |

## 5. Gaps between the plans and the tools

The session plans were changed to use what exists. What the tools cannot do yet:

| # | Gap | What the plan does instead |
|---|---|---|
| G1 | Logbook decisions a student writes before the class mission exists are not copied into the mission's decision log (only the person who creates the mission gets that copy). | Week 1: students note the need and the alternatives on the worksheet, then save three entries in the Now box once the class mission is open (about 20:05). |
| G2 | No screen to raise an issue (open item) at a level; the API exists (`POST /api/studies/{id}/open-items`). | Week 4 reviewers send proposals to the owning role; week 6 boards raise RIDs at the PDR gate. |
| G3 | No button for the PDR snapshot. | The runbook gives a one-line console command, scheduled on 21 February for 17:30. |
| G4 | The launch option cannot be changed from the workbench after week 1 (O10). | The owning role changes it on request; others write a proposal. |
| G5 | The three must-have needs per table are not enforced by the tool (the must-have flag exists). | The instructor enforces it at the merge. |
| G6 | The instructor console has no address that opens the Crew view directly. | The admin pages link to the console; choose Crew. The same panel is on `ops.c2o.live/seats`. |
| G7 | The task list's week and the role sets are set separately in SpaceCDF and in the registry. | The weekly routine in the runbook lists both. |
| G8 | The paper conflict board and coverage checklist duplicate the tool's lists. | Kept as spares for a tool failure. |
| G9 | Outside-slot gate on mission control only (O6). | As O6. |

### 5.1 Gaps found by the simulator sessions and the course-pack revision

| # | Gap | What the plan does instead |
|---|---|---|
| G10 | The registry cannot hold a private scenario for a slot: `sim.scenario` is returned to students by `/api/registry/now` and the console's slot view. | Weeks 10 and 11: the field stays empty; the instructor starts the evening's scenario from the instructor console at 17:45. |
| G11 | The registry agent loads a slot's start point once and lets the simulator run. | The instructor freezes at 17:30 and reloads the start point at each block. |
| G12 | The timetable import does not carry a saved state as a slot's start (`sim.start_saved` in `schedule.yaml`). | Practice slot 2 of weeks 10 and 11 imports the day-start point; the instructor chooses the saved state of the class slot on the admin page. |
| G13 | Nothing in the deployment builds the course breakpoints. | The command of `SIM_SESSIONS.md` §8, run by hand after each simulator update, before 22 February. |
| G14 | The video order places the licensing, verification, LEOP card and commissioning videos after the class that works the topic. | Left as it is; task help and the textbooks cover the topics; question Q26. |
| G15 | The 55 older storyboards state no length. | Lengths estimated from the narration (75 English words a minute) for the 30-minute limit; question Q25. |

All of these, with G1 to G9, are in the instructor runbook under "Tool gaps and what the plans do instead".

## 6. What this pass changed, and what was not checked

### 6.1 Changes (commits on `oer-book-design`, 11 December)

1. The 28 new videos (and `V-SCDF-27`, added today) cited by pipeline ids in `schedule.yaml`, the session plans, notices,
   `course_order_winter2027.yaml` (now identical to `video/course_order.yaml`), the Moodle
   assessments and SpaceCDF's help (titles in both languages); weeks 3 and 9 in role and position
   order; `check_pack.py` refuses working ids.
2. Decision-log instructions (guide EN/FR with two screenshots, session plans, notices, Moodle
   page, help, `V-SCDF-25`) follow Seats › Decision log › Download PDF; the operations-week log is
   the console log printed to PDF, now named `ON27_Wnn_DL_…` by mission control.
3. « journal de bord » in all French material and in SpaceCDF's guide strings (three of them said
   « carnet de bord »).
4. Session plans weeks 1 to 5 and 7 to 11 against the tools; instructor runbook section "Platform
   and admin pages".
5. The failing checks: two stale tests (wizard wiring; book path), the worksheet audit regenerated,
   the French number check taught that 17:00 equals 17 h and 24/7 equals 24 h/24, two French lines
   of chapter 19 corrected; in `sim/`, the inventory snapshot (the `/vr2` routes) and the tools
   catalogue check (the scanner now reads `data-i18n` text in Python strings; nine unused French
   keys removed; one stale number in the French operations guide).
6. Deployment: compose sets `SPACECDF_GUIDED=1` and `SPACECDF_REGISTRY_URL=http://portal:8090`;
   `setup.sh` and `vm-bootstrap.sh` let the registry verify the token SpaceCDF forwards;
   `ground.env.example` documents the three settings. Checked with `docker compose config`.
7. Registry: a console plan by position on a `sim` slot (admin slot editor, EN/FR), read by
   mission control as the starting plan; `/api/registry/now` lists every position with operator or
   observer; admin pages link to the class panel.
8. Accessibility: section 6.3.
9. The link-case apply route passes the request to the mission update (25 design tests failed on
   it); the outcomes map uses the winter 2027 worksheet ids and tags the new videos.

### 6.2 Tests run

Run in this pass, each alone (this machine has 2 CPUs):

| Suite | Result |
|---|---|
| `design/docs/orbit_north/winter2027/tools/check_pack.py` | all checks pass (12 weeks, 89 authored files, 260 dates, 83 storyboards, 28 new videos) |
| `video/tests` | 368 passed |
| `design/moodle/tests` | 16 passed; `manifest.py --allow-missing`: no "no storyboard" report, only packages not built yet |
| `deploy/public_site/tests` | 44 passed |
| `sim/tests/test_registry`, `test_mcs/test_crew.py` | 105 + 16 passed (one new test each) |
| `sim/tests/test_i18n`, `test_content/test_modern_inventory.py`, `test_common` (portal, draft library, tool pages, video library, logbook hold), deploy tests | all pass; the sim i18n gate reports 0 errors |
| design: guide logic, frontend logic, WP6 frontend, mission definition, where map, i18n | all pass; design i18n check 0 errors; `tsc --noEmit` clean |
| SpaceCDF guided walk (`design/tests/e2e/walk_guided.py`) | finished, 20 states, no page errors |
| `docker compose config` (profiles ground, design) | valid; SpaceCDF gets the three settings |
| The whole `design/tests` suite (1125 tests, run once alone, 49 min) | 1034 passed, 67 failed, 18 errors, 11 skipped. Most failures had one cause, fixed afterwards (the link-case apply route called the mission update without the request; and the outcomes map named November worksheet ids). The 85 failing tests rerun after the fixes: 70 pass, 15 still fail (list in 6.2.1). |

#### 6.2.1 The 15 design tests that still fail (not from the integration files)

| Tests | Cause seen | Probably owned by |
|---|---|---|
| `fixtures/nfi/test_w3_integration.py` (2), `test_w4_packs.py`, `test_api/test_w0_seams.py::test_collect…`, `test_api/test_cdr_api.py::test_cdr_gate…` | The PDR checklist gained PDR-EC-09 and PDR-EC-10 today (owner ruling 2) with no automatic evaluation, so the seeded walkthroughs no longer pass the PDR gate | verification planning (commit 5ef0650) |
| `test_api/test_w0_seams.py::test_rollup…` | PDR system margin 10 % where the test expects 15 % | SpaceCDF model (margin ladder) |
| `test_services/test_cdr_model.py` (2), `test_api/test_cdr_api.py::test_eosat1_reference_import…` | the EOSAT-1 reference import counts 459 items, the tests expect 458 (something was added to the reference configuration since the tests were written) | simulator configuration |
| `test_api/test_project_file.py` (2), `fixtures/nfi/test_w3_close.py::test_example_project…`, `::test_round_trip…` | the project-file round trip does not yet carry the new `verification_plans` table, the decision log and the role activity counts | SpaceCDF model and verification planning |
| `fixtures/nfi/test_w3_close.py::test_name_gate_over_the_repository` | a name the gate forbids appears in `books/D3-space-environment/SOURCES.md` | book series |
| `fixtures/nfi/test_w2_requirements.py::test_w2_reqif_round_trip…` | the Python package `reqif` is not installed on this machine | environment |

### 6.3 Accessibility

axe-core 4.14 (WCAG 2.0, 2.1 and 2.2 A and AA rules) with Playwright on the guided SpaceCDF, six
screens (Customer's week 2 task, an analysis with its gate closed, the orbit trade with a subset
ticked, the logbook open, the roles screen, the create-mission page), English and French, light
and dark, at 1366 and 1024 px: 48 runs. Before: label-in-name on the theme switch, the Record
decision button and the block description; a scrollable panel not reachable by keyboard; two
check boxes under the 24 px target size. After the fixes: no violations in any run
(`docs/plan_2027-01/integration/axe_1366.json`, `axe_1024.json`, script `axe_guided.py`).
The toast that covered the logbook's Download buttons now sits beside the docked logbook; at
1024 px with the task list and the logbook both open, the links above the activity panel wrap
under the tabs (screenshot `integration/toast_logbook_docked_1024.png`). axe does not judge
reading order, the quality of the French or whether the help makes sense: a person should still
walk the week 2 path with a screen reader once. The admin pages and mission control were not
part of this pass. No page was refused by the local privacy check.

### 6.4 Not committed

The local privacy check refuses any command that names a file holding your contact address, so
three edits are in the working tree, uncommitted: `sim/tools/portal.py` (passes the class-panel
links to the admin pages), `sim/tools/draft_library.py` (marks its label tables for the French
check) and `sim/tests/test_registry/test_registry_api.py` (the console-plan test). Without the
first two the admin pages show no class-panel links and the sim French check reports three
labels again. From your own terminal:

```bash
git add sim/tools/portal.py sim/tools/draft_library.py sim/tests/test_registry/test_registry_api.py
git commit -m "Integration: class-panel links on the admin pages; draft library label tables; console-plan test"
```

### 6.5 Not verified against the live server or the cloud

* Nothing here was run on Google Cloud or on the Moodle server: `setup.sh`, `vm-bootstrap.sh`, the
  controller function, IAP audiences (including the new design audience for registry reads), the
  load balancer's asleep page (README marks it **[verify]**), prices.
* `c2o users import` against Google (dry run only in tests), 2-step enforcement, the 50-account cap.
* SpaceCDF reading the real registry through IAP; locally it was tested against the fixture only.
* Mission control reading the registry folder inside the containers (tested with the fixture).
* The SpaceCDF image was not built here; reportlab is a declared dependency of `spacecdf-server`.
* Moodle: the build, the timed notices and the French H5P on the live site (WP2's section 9).
* The 17 held videos' screen captures; no video was rendered in this pass.
* The decision-log PDF's week number is computed from the class calendar; tested before the
  term, when it falls back to week 1.

## 7. Course-pack revision, 11 December (evening)

Your rulings on the course design were applied through the pack's generators (`design/docs/orbit_north/winter2027/tools/`), then everything was regenerated.

| Ruling | What changed |
|---|---|
| The class decides the mission need | `templates/mission_need_examples.{en,fr}.md`: eight candidate needs and the four steps of the choice (raise, speak, vote, confirm), with how it is recorded on the worksheet, in the tool and in the decision log. The fixed need brief is removed. Week 1 plan, worksheet and notice follow. |
| GNG 3100 at level 3, SYS 5186 at level 4 | One source (`tools/course_data.py`, `DIFFERS`): the one-page table in the syllabus, a three-line table on every brief and on every Moodle assignment page; the rubric tables mark levels 3 and 4. |
| Weeks 10 and 11 | A routine operations day for both teams; `SIM_SESSIONS_SCHEDULE_PATCH.md` applied (course breakpoints, slots, practice teams, neutral wording, no failures menu). The checker and a Moodle test fail if the pack points at the choice. |
| Simulator to 23:00 | Ten practice slots (two after each simulator class), not drafts. |
| Video load | Required set per week, 30 minutes at most, shown first in the notices, the syllabus and the Moodle sections; "Optional resources" after. Weeks 1 to 12: 16, 24, 16, 22, 22, 26, 25, 19, 20, 5 (with chapter 16 of Book 2), 0 (chapter 17 in place of a video), 5 minutes. `V-SCDF-27` is required in week 2 (the total is 24 minutes). |
| MCR | 30 minutes in class; the instructor builds the deck; the slide template is a Moodle material only. |
| Class size | A table "Class size: 10, 20 or 40" in every session plan; the rules are in the runbook. |
| No late-work text | Removed from the syllabus (the grade-revision sentence stays). |
| Regulation and verification | Session steps in weeks 2, 3, 4 and 5 as `SPACECDF_VERIFICATION.md` lists them; the PDR brief has the verification sections, the annex and row 1.3 with its level descriptors; A4's shares recomputed. |
| Syllabus | Garnet and grey, a banner with alt text, an at-a-glance table, five "Did you know?" boxes, the calendar tinted by block, tagged PDF, English and French. |
| Accepted defaults | Dates, design margin 10 %, logbooks to 14 May 2027, guided mode on, decks off Moodle: `schedule.yaml`, `decided`. |

Also updated: the Moodle course (`design/moodle/course/manifest.py`, `assessments.yaml`, three new tests), the week pages of the learner workbook (`design/docs/course/learner_workbook_expanded.md` and its French), the tracked student PDFs (`design/docs/pdf/course/`) and their sizes in `downloads.yaml` (the textbook category is unchanged; four sample PDFs of the verification walk-through are now listed as excluded, which the downloads test asked for).

Not done here: the workbook PDFs (`design/docs/pdf/{en,fr}/SpaceCDF_Workbook*.pdf`) were not rebuilt after the edit of the week pages; no video storyboard was changed (`V-CRS-04` needs a revision for the routine day, Q27); `design/configs/outcomes/orbit_north_outcomes.yaml` was left as it is (Q33); nothing was run on the Moodle server or in the cloud.
