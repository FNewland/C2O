# Instructor runbook, winter 2027

What the instructor does before term and each week. Dates and folder names come from `schedule.yaml`; the two generated companions are `RELEASE_CALENDAR.md` (what opens when) and `BRIGHTSPACE_FOLDERS.md` (the folders to create). Session plans are in `sessions/`.

## Before term (done by Monday 4 January, when week 1 opens)

### Decisions

1. The rulings of 11 December 2026 are applied (`OPEN_QUESTIONS.md`, first table; `schedule.yaml`, `decided`). What is still open is in the second table of `OPEN_QUESTIONS.md`; none of it blocks the start of term.
2. Read the syllabus PDFs (`build/en/syllabus_winter2027.pdf`, `build/fr/`). To change the text, edit `syllabus_winter2027.en.md` and `.fr.md` together, then rebuild: `python3 tools/build_templates.py --only syllabus`.
3. Make the private pick list for weeks 10 and 11 (which contingency each week, and the reserves) and keep it off the repository: on paper, or in a file on the server. `docs/plan_2027-01/SIM_SESSIONS.md` §6 has the shortlist and the rules for a fair pair.

### Brightspace

1. Create the course space (one space for both course codes if the registrar allows it, so that the class shares folders).
2. Create the assignment folders listed in `BRIGHTSPACE_FOLDERS.md`, with their opening and due times. The PDR deck and the mission-review slides are due at 12:00 on a class day; everything else on a Thursday at 23:59.
3. Create group sets: the design subteams (after week 2) for the PDR report, and Garnet and Grey (after week 7) for the mission review.
4. Attach the rubrics: the programme CLO rows named in the folder list. The level wording is in each brief under `build/en` and `build/fr`.
5. Create one anonymous survey for the weekly traffic light (pace, clarity, tools: green, amber or red, and one line of comment), or print slips.
6. Post the syllabus PDFs and a pointer to the course site. Nothing else needs to live in Brightspace.

### Course site (Moodle on communiversity.studio)

1. The Moodle package (WP2) builds the twelve sections from `schedule.yaml`. Check that each section's opening time matches `RELEASE_CALENDAR.md`.
2. Check that the 24 notices are scheduled for 20:45 on each class day, in both languages.
3. Check the French H5P videos play.
4. Confirm that no page on the site asks for an upload.

### Class list, accounts and the registry (c2o.live)

1. Export the class list from the university system. Keep only what the registry needs: given name, family name, preferred language, level (undergraduate or graduate). No student numbers.
2. Upload it on the admin page (https://app.c2o.live/admin, Classes), check the dry run, apply. Then Accounts, *Prepare a batch*, and on your Mac `c2o users import <batch file>` (dry run) and `--apply`: the command creates the `name@c2o.live` accounts and prints one slip per student with the first password ("Platform and admin pages" below).
3. Send each student the set-up guide (`build/en/setup_guide.pdf`, `build/fr/setup_guide.pdf`) and the readiness form before 4 January. The password slips are handed out in class on 11 January (Cloud Identity Free cannot send mail).
4. Create the class `orbit-north-2027w` (Classes), with every student holding the Customer role for week 1 (Roles, Customer, *Everyone to this role*).
5. Enter the timetable: Timetable, *Import from the course schedule* (dry run, then apply) brings the twelve class slots from `schedule.yaml` (kind `class` for weeks 1 to 6 and 12, kind `sim` for weeks 7 to 11 with the configuration and start point shown) and the ten practice slots that follow the simulator classes (20:35 to 21:45 and 21:50 to 23:00); the proposed open labs and the Wednesday and Thursday practice slots arrive as drafts until you untick *Draft* (Q6). The simulator stays off outside `sim` slots.
6. Sign in as a test student and walk the week 1 path: sign in, second factor, design.c2o.live, a logbook entry in the Now box, Seats, Decision log, Download PDF.

### Materials

1. Read the sheet of candidate mission needs (`templates/mission_need_examples.en.md`, `.fr.md`). Add, change or remove candidates if you wish, in both languages; rebuild. The class chooses in the room and you do not vote.
2. Print for week 1: the sheet of candidate needs (one per person), the mission need worksheet (one per table), the set-up guide (one per table). Bring blank cards and two sticky dots per person.
3. Shorten deck L01 to 15 minutes for the Canada talk. Lecture decks are shown in class and are not posted on Moodle.
4. Check the room: tables that seat 4 or 5, a room screen, power for laptops, and for weeks 7 to 11 a layout with seven positions per team.

### Videos

The new videos and the dates by which each must exist are in `RELEASE_CALENDAR.md`. The MCR video (`V-CRS-02`) and the decision-log export video (`V-SCDF-25`) are needed by 11 January at 20:45. If a priority 1 video is late, the matching handout stands in and the notice says so.

Each week has a required set of 30 minutes of video at most (`schedule.yaml`, `videos.required`, `required_minutes`); the rest of the section is optional. The lengths of the 55 older videos are estimates from their narration: when a video is rendered, put its real length in its storyboard (`length_min`) and rebuild; `build_schedule.py` stops if a week passes 30 minutes. `V-SCDF-27` (verification) is required for week 2; if its capture check is not done by 11 January, the help of the task *Say how each need will be checked* covers the same ground, and the notice's marked line should say so.

## Every week

| When | What |
|---|---|
| Friday before class | Open next week's section as a student and check the videos and handouts. Check the Brightspace folders for the coming homework. Check the timetable slot. Read the session plan. |
| Monday, by 16:30 | Print what the session plan lists. Prepare the survey report-back (counts and what changes). |
| Monday, 17:00 | Room and room screen. In weeks 7 to 11: check the simulator is up and the breakpoint loaded. |
| In class | Report back on last week's survey in the first minutes. Run this week's survey at the time in the plan. Make sure everyone downloads their decision log (design weeks: Seats, Decision log, Download PDF; operations weeks: My console log, printed to PDF) before leaving. |
| Monday, 20:30 to 20:40 | Edit the one marked line of the notice in both languages if the class did not get as far as planned. If nothing is edited the notice goes out as written at 20:45. |
| Tuesday | Read the survey. Note the one or two things to change. |
| Thursday, 23:59 | Homework closes. |
| Friday to Sunday | Mark the weekly logs (out of 3, about two minutes each). Return marks within a week. Message anyone who submitted nothing. |

## Week by week

| Week | Before class | After class |
|---|---|---|
| 1 (11 January) | Everything under "Before term". Candidate needs on the wall at the break. | Write the need the class chose into the notice's marked line before 20:45. Friday 15 January: merge the MCR PDFs from "W01 MCR slides" into one deck in running order, 12 seconds per slide, automatic advance (you build the deck; students only upload). Sunday 17 January: post the running order on the course site. Read the readiness forms and draft the design subteams (see "Class size" below; graduate students spread across roles). |
| 2 (18 January) | In SpaceCDF, Seats, Roles: assign the design roles, *Save the current roles* with *Apply at* 19:20, then Customer, *Put everyone in*. Set the task list's week to 2. Print listening sheets and the marking guide. | Publish the subteams (the notice points to them). Create the Brightspace groups. Return MCR marks within a week. |
| 3 (25 January) | MCR feedback summary. Check each role's task list shows its first three tasks, and that Comms and Payload see their licensing task. | Check the PDR brief opened with the notice. |
| 4 (1 February) | Set the week to 4. Put the pairings on the board (the paper coverage checklist is a spare; the tool's coverage list holds the states). Check that Propulsion and Mission analysis see the debris task and the team leader the launch, registration and export tasks. | The team leader's coverage view (task *Collect the coverage of every subteam*) starts week 5. |
| 5 (8 February) | With the team leader and Systems roles: list overruns, open proposals and mission-level issues; look at the verification matrix filtered to its gaps. Draft the PDR running order and the review-board rotation. | The notice says there is no class on 15 February. Confirm the reading-week open lab if offered. |
| 6 (22 February) | Sunday 21 February: schedule the PDR snapshot for 17:30 ("PDR snapshot" below). 12:00: collect the merged PDR deck. Print board sheets and rubric sheets. Invite a guest reviewer if you want one. | Mark the presentations within a week. Read the reflections before week 7: Parts B and C are feedback for the tool and the course; pass the tool feedback to the development packages. Decide the Garnet and Grey teams and the positions (balanced by design role, language and level; each position with one or more operators and its observers from the other team). |
| 7 (1 March) | Enter teams and positions on the admin page (Roles) as a prepared set, applied in class at 18:35. Test the voice loop. Print LEOP-001 and the first-pass log. Check start points `crs-com-07-commissioned` and `crs-leop-01-first-pass`. | Publish teams and positions. Create the Brightspace groups Garnet and Grey. Practice: Grey 20:35, Garnet 21:50. |
| 8 (8 March) | Check start points `crs-leop-01-first-pass`, `crs-leop-03-wings`, `crs-leop-04-sun-acq`, `crs-leop-02-second-pass`, `crs-leop-05-time-orbit` and the two failure scenarios. | Practice: Grey 20:35, Garnet 21:50. |
| 9 (15 March) | Clocks changed on 14 March: check the slot. Check start points `crs-com-01-eps` to `crs-com-06-closure` and the failure scenarios. In the slot editor, *Console plan by position* for block E's mixed crew (Flight Director, TT&C, Payload Operations: Grey; the rest: Garnet). Decide what to say about COM-009 (Q22). | Check the simulation brief and the critique brief opened with the notice. Practice on the routine day, no failure: Garnet 20:35, Grey 21:50. |
| 10 (22 March) | From your private pick list: the scenario for tonight and when to start it. Timetable slot: On console Garnet, Observing Grey, start point `crs-rout-01-day-start`, scenario field empty. Rubric sheets per position. Print the routine cards and every contingency and emergency card. In class: *Pause for the break* in the class panel; after the debrief, *Release to Garnet* for the observers' comments. | The notice says there is no class on 29 March. Mark the operator session while it is fresh. Practice: Grey 20:35 from the day start; Garnet 21:50 from its own end state. |
| 11 (5 April) | As week 10 with the teams swapped: the same routine day, the other contingency of your pair. | Practice: Garnet 20:35, Grey 21:50. Friday 9 April: pass each team the critique reports written about it (Q12), so that it can use them in its mission review. |
| 12 (12 April) | 12:00: collect both teams' slides. Print the self-review sheets. Prepare the MSE overview and the term's traffic-light chart. | Portfolio folder open until Thursday 22 April at 23:59. Export what the university requires and ask for the class's accounts to be closed on the agreed date. |

## Platform and admin pages

The deployment runbook is `deploy/gcp/README.md`; the registry's contract is `docs/plan_2027-01/CLASS_REGISTRY.md`. This section is the part an instructor uses during the term.

### The admin pages (https://app.c2o.live/admin, instructors only, EN and FR)

| Section | What you do there |
|---|---|
| Classes | Create the class; upload the class list (CSV or XLSX, English or French column names); read the dry run (new, check, already there, duplicates, errors; the account name proposed for each person); apply; edit or remove one person. Student numbers are dropped on reading and never stored. |
| Accounts | Seats used of the 50; each person's account state and 2-step verification; *Prepare a batch* downloads a signed `c2o-b-….json` for the accounts not yet made. |
| Roles | Design roles (room size, any number of people per role, one person in several roles, *Everyone to this role*) and the operations teams (Garnet, Grey, seven positions, operators and observers). **Prepared sets**: made ahead and applied in one action in class (week 2 at about 19:20, week 7 at 18:35). Links to the class panel of mission control. |
| Missions and simulator | Which class or team may edit or read each mission; which simulator configurations and start points the class may use; whether class members may watch the simulator screens outside their own slots. |
| Timetable | Week view; new and edited slots; *Copy this week to*; *Import from the course schedule* (`schedule.yaml`; its proposed slots arrive as drafts). In a `sim` slot: start point, scenario, *On console*, *Observing*, *Console plan by position* (a mixed crew prepared in advance), *Other breakpoints for this slot* (loaded from the class panel during the slot). |
| Platform | What runs now and what the controller plans; *Extend this session by 30 minutes*; *A simulator session is running* (holds a planned stop for up to an hour); the cost of the timetable. |

### Accounts: the commands on your Mac

1. Admin page, Classes: upload, check, apply. Accounts: *Prepare a batch*.
2. `c2o users import ~/Downloads/c2o-b-….json` shows a dry run; `c2o users import ~/Downloads/c2o-b-….json --apply` creates the accounts (new student accounts in `@c2o.live` only, never more than the cap), opens a sheet of slips to print (account, first password, the four sign-in steps, in the student's language first), deletes the sheet when you press Enter, and runs `c2o class sync`.
3. A student who was absent: `c2o users reset <name>`, and give the new password in person.
4. After class 1: `c2o class sync`; the Accounts section shows who has not enrolled in 2-step verification.

### First class: accounts and 2-step verification

Follow the checklist in `deploy/gcp/README.md`, section "First class: accounts and 2-step verification checklist". In short: by 21 December check the seat count (`c2o users seats`) and that `c2o users policy` reports enforcement on, and test with `test.student` from a private window; between 4 and 8 January upload the list, apply, import the batch and print the slips; on 11 January at 17:15 check that `https://app.c2o.live` opens (`c2o schedule show`); in class hand out the slips, everyone changes the password and enrols an authenticator app or a passkey and keeps the backup codes; after class `c2o class sync` and destroy the unused slips.

### Settings the course needs on the ground VM

In `sim/docker/ground.env` (from `deploy/gcp/env/ground.env.example`), then `sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh`:

| Setting | Value | Why |
|---|---|---|
| `SMO_LOGBOOK_KEEP_UNTIL` | `2027-05-14` (decided 11 December 2026) | Until that date no logbook is purged in any tool, so every week's decisions are there for the portfolio. Unset, a logbook is deleted 48 hours after its last entry. |
| `SPACECDF_GUIDED` | `1` (the compose default) | SpaceCDF refuses an analysis run until its inputs are confirmed, as the week 3 plan needs. |
| `SPACECDF_REGISTRY_URL` | `http://portal:8090` (the compose default) | SpaceCDF reads the class's design roles from the registry (Seats, Roles, *Copy roles from the registry*). `setup.sh` must have run after this version, so that the registry accepts the design screen's sign-in. |

### PDR snapshot

On Sunday 21 February, signed in at design.c2o.live as the instructor with the class mission open, schedule the snapshot from the browser's developer console (there is no button for it yet):

```js
fetch(`/api/studies/${localStorage.getItem('scdf.study')}/team/snapshots`, {method: 'POST',
  headers: {'Content-Type': 'application/json'}, body: JSON.stringify({label: 'PDR', at: '2027-02-22T17:30:00-05:00'})}).then(r => r.json()).then(console.log)
```

It is taken at the first activity after 17:30 on 22 February as a read-only copy named "<mission> · PDR · <date>"; open it from the start page (*Join Active Study*) on the room screen.

### The weekly routine on the platform

| When | What |
|---|---|
| Friday before class | Timetable: the slot of next Monday is there, not a draft, with the right start point (weeks 7 to 11) and *Other breakpoints*. Platform: the controller plans to start the VMs at 17:15. |
| Friday before class | The notice for Monday: check it on the course site in both languages (it goes out at 20:45). |
| Monday, before 17:30 | SpaceCDF (weeks 1 to 6): open the class mission, set the task list's week (*Week the class is on*). Roles: apply the prepared role set for the evening, or check that last week's assignment still holds. |
| Monday, before 17:30 | Mission control (weeks 7 to 11): the class panel shows the slot, the teams on console and who sits where; *Who may send* per position as planned. |
| Monday, during class | Role switches as the session plan says (prepared set at the time given, or *Apply now*). Weeks 10 and 11: *Pause for the break*, *Resume after the break*. |
| Monday, after class | Weeks 7 to 11: release the observers' comments to the team they are about (*Release to Garnet* or *Grey*), once read. If a session overruns, *Extend this session by 30 minutes* on the Platform section. |

## Simulator evenings (weeks 7 to 11)

Design and timings are in `docs/plan_2027-01/SIM_SESSIONS.md`; the session plans carry the clock times.

| Local time | What | You do |
|---|---|---|
| 17:15 | The controller boots the simulator; the registry agent loads the slot's start point once | Check the Platform section of the admin pages |
| 17:30 | Class starts | **Freeze** the simulator in the class panel. The agent's load is already running by now, so its lead before the first pass is spent |
| Each block | The block's start point | *Breakpoints of this slot*, **Load** (press twice), at the block's start time; resume at real speed |
| Between passes | Ten times real speed once the Flight Director calls "ready for AOS"; real speed from five minutes before a pass to five minutes after, and while an anomaly is open | Never above sixty times when pointing matters |
| Break | Frozen | *Pause for the break*, then *Resume after the break* |
| 20:30 | End of class; the agent saves the end state of the class slot | |
| 20:35 to 21:45 | Practice slot 1, one team | Nothing: the slot loads its start point. A member of the teaching team stays reachable |
| 21:50 to 23:00 | Practice slot 2, the other team | In weeks 10 and 11 the team that flew may start from its own end state: on the admin page, set the slot's start to the saved state of the class slot (the import brings the day-start point; `sim.start_saved` in `schedule.yaml` is not imported yet) |
| 23:10 | The controller stops the simulator | |

Practice uses no injected failure. The team that observed most in class practises first.

### Weeks 10 and 11: the choice of contingency stays private

The repository and the course site are public. Which contingency runs in which week is written nowhere in them: not in `schedule.yaml`, not in the session plans, not in the notices. `tools/check_pack.py` fails if a scenario name of the routine-day shortlist, or a list of failures to choose from, appears in the pack.

1. Keep the pick list on paper or in a file on the server.
2. Leave the slot's *Scenario* field empty for both weeks: students can read that field through the timetable (`/api/registry/now`) and the console's slot view until the registry filters it.
3. At 17:45, after reloading `crs-rout-01-day-start`, start the evening's scenario from the instructor console (Scenarios, start). The scenario files wait for their trigger, so starting them at 17:45 is safe.
4. A reload clears what was injected. After a reload, start the scenario again if the team had not yet worked it.
5. In the hot debrief say what was injected that evening and nothing about the other evening.

### Course breakpoints on the server

The session start points (`crs-…`, listed in `sim/configs/eosat1/course_breakpoints.yaml`) are generated files and nothing in the deployment builds them yet. After every `c2o update sim`, with the simulator VM running and outside class time, run the command in `docs/plan_2027-01/SIM_SESSIONS.md` §8 ("On the server"): it builds what is missing or stale (about 25 minutes when it rebuilds), checks all fifteen and restarts the simulator. Do it at least a week before 1 March, and again after any change to the simulator configuration. The admin page lists the course breakpoints as start points only once the simulator has been up and linked with them built.

## Class size (10 to 40)

Every session plan has a table "Class size: 10, 20 or 40" for its hands-on blocks. The rules behind it:

| | 10 students | 20 students | 40 students |
|---|---|---|---|
| Design roles (eleven) | One role each, and five people hold a second (Team leader with Cost and risk; Mission analysis with Propulsion; Power with Thermal; two more as the readiness forms suggest) | Two per role | Three or four per role: one drives the tool, one keeps the logbook and the proposals, the others check numbers and talk to the neighbours; rotate weekly |
| Operations positions (seven per team) | Five per team; three people hold two positions; each observer watches two | Ten per team; three positions doubled; one observer per operator where possible | Twenty per team; about three operators per position (command key, reader, logger, rotating at each pass); observers in pairs |
| MCR (30 minutes in class) | 15 minutes | 30 minutes with strict changeovers | Two rooms with a second marker, or 40 minutes in one room |
| Subteam mark at the PDR | Per role, which may be one person | Per subteam | Per subteam; every member speaks or answers |
| Operator mark in the simulation | By position; a person with two positions is marked on both | By position | By position, as one desk |

In the registry: *Roles* takes any number of people per role and one person in several roles. In mission control: *Who may send* per position is *One command key* by default; with three operators keep it so.

## Tool gaps and what the plans do instead

Where a plan needed something the tools do not do yet, the plan was written around what exists.

| Gap | What the plan does |
|---|---|
| G1. A logbook entry saved before the class mission exists is not copied into the mission's decision log | Week 1: the choice of the need and the alternatives are noted on the worksheet, and saved in the Now box after the mission is created (about 20:05). The instructor saves the class's own entry then too |
| G2. No screen to raise an issue at a level | Week 4 reviewers send proposals to the owning role; week 6 boards raise their actions at the PDR gate |
| G3. No button for the PDR snapshot | The console command under "PDR snapshot", scheduled on 21 February for 17:30 |
| G4. The launch option cannot be changed from the workbench after week 1 | The owning role changes it on request; others write a proposal |
| G5. The limit of three must-have needs per table is not enforced | You enforce it at the merge in week 2 |
| G6. No direct address for the Crew view of the instructor console | Open the console from the admin pages and choose Crew; the same panel is on `ops.c2o.live/seats` |
| G7. The task list's week and the role sets are set in two places | The weekly routine above lists both |
| G8. The paper conflict board and coverage checklist duplicate the tool's lists | Kept as spares for a tool failure |
| G9. The outside-slot gate covers mission control only | The planner and the other tools show archived data outside slots |
| The registry cannot hold a private scenario for a slot | Weeks 10 and 11: scenario field empty; start the scenario from the instructor console |
| The agent loads a start point once and lets the simulator run | Freeze at 17:30; reload the start point at each block |
| A scenario cannot be armed per block in the timetable | Weeks 8 and 9: start each known contingency from the instructor console after loading the block's start point |
| The import does not carry a saved state as a slot's start | Practice slot 2 of weeks 10 and 11: choose the saved state of the class slot by hand |
| Nothing in the deployment builds the course breakpoints | "Course breakpoints on the server" above |
| CTG-019 on a real pass ends only at the 24-hour command-loss timer | Week 8: run 1000 times real speed for about 90 seconds, then freeze five minutes before the next pass |
| COM-009's printed range does not hold on the real-pass timeline | Week 9: tell Garnet beforehand, or keep it as an observer moment (Q22) |
| The MCR slide template is on Moodle only | It is a material of the week 1 section (`H-MCR-PPTX`); it is not copied to the open site or to the downloads list |

## If something fails

| Failure | What to do |
|---|---|
| A student cannot sign in during week 1 | Pair them with a neighbour for the evening; fix the account at the break or the next day. They still write their own log on paper and type it in later. |
| The design tool is down during class | The need worksheet, the coverage checklist and the conflict board work on paper; decisions are entered afterwards. |
| The simulator does not start | Week 7: run the tool hunt on recorded telemetry and move the first pass to week 8. Weeks 8 and 9: talk through the cards from the wall display and the printed cards for up to 20 minutes while it is restarted. Weeks 10 and 11: reload the newest automatic snapshot or the nearest course breakpoint (`crs-rout-02-midday`, `crs-rout-03-afternoon`), restart the evening's scenario if the team had not yet worked it, tell both teams the time lost and mark what was flown. |
| A course breakpoint is missing or refused at load | The configuration changed since the breakpoints were built: rebuild them outside class time ("Course breakpoints on the server" above). In class, fall back to the card breakpoint of the same card (`card-LEOP-001`, `card-COM-001`) with the pass override on, and say that the pass is not real. |
| A team is short of people on a simulation evening | One person may hold two positions; observers from the same team fill in as operators last. |
| A notice went out with a wrong line | Post a short correction on the course site the next morning; do not edit silently. |
