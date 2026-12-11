# SYS 5186 / GNG 3100, winter 2027: architecture of the course build

Owner: Franz Newland. Written 2026-12-11 from his brief of that day (kept verbatim in
`BRIEF_2026-12-11.md`). This file is the contract between the work packages. Each package
reads it first and keeps to its own folders.

## 1. Calendar (fixed)

Class: Mondays 17:30 to 20:30 (America/Toronto), one 3-hour session a week, 12 sessions.
Term runs 11 January to 14 April 2027. No class on 15 February (reading week, 14 to 20
February) or 29 March (Easter break, 26 to 29 March). Homework is due the Thursday after each
class at 23:59. A notice goes out after each class (20:45 the same evening), in English and
French, with three parts: a brief summary of that day's class; the homework and its deadline;
what happens the following week.

| Week | Class date | Homework due | Theme |
|---|---|---|---|
| 1 | Mon 11 Jan | Thu 14 Jan | Introductions, Canadian landscape, set-up on communiversity.studio and c2o.live, mission need and alternatives, "Create mission and start design" |
| 2 | Mon 18 Jan | Thu 21 Jan | MCR presentations (5 slides, 1 minute each, individual); everyone as customer; mission and segment level; non-space segments defined together; simple trades |
| 3 | Mon 25 Jan | Thu 28 Jan | Space-segment subteams, part 1 |
| 4 | Mon 1 Feb | Thu 4 Feb | Space-segment subteams, part 2: every part of the subsystem looked at |
| 5 | Mon 8 Feb | Thu 11 Feb | Whole team: resolve conflicts across subsystems; prepare the PDR |
| (none) | Mon 15 Feb | | Reading week |
| 6 | Mon 22 Feb | Thu 25 Feb | PDR, whole class, top level and each subsystem; graded presentation; PDR report due end of week |
| 7 | Mon 1 Mar | Thu 4 Mar | Operations training starts: the mission, all the tools, operations roles assigned, first pass walked through |
| 8 | Mon 8 Mar | Thu 11 Mar | LEOP and commissioning walkthrough, both teams, known contingencies (1) |
| 9 | Mon 15 Mar | Thu 18 Mar | LEOP and commissioning walkthrough, both teams, known contingencies (2) |
| 10 | Mon 22 Mar | Thu 25 Mar | Simulation: one team on console, the other observing; instructor injects failures |
| (none) | Mon 29 Mar | | Easter break |
| 11 | Mon 5 Apr | Thu 8 Apr | Simulation: teams swap |
| 12 | Mon 12 Apr | portfolio date set by WP1 | Two mission review presentations (15 min per team); course review; MSE overview; skills against the SE outcomes; portfolio brief |

Every class has a large block of hands-on time. Homework per week is in the brief.

## 2. Where things live

| Thing | Place | Rule |
|---|---|---|
| Course content, videos (H5P), handouts, notices | Moodle on communiversity.studio | Outside the university firewall: no graded or submitted work, no grades |
| Submissions and grades (decision logs weekly, readiness form, MCR slides, PDR report, reflections, portfolios) | Brightspace (Franz creates the spaces) | We supply instructions, templates and file-naming rules only |
| Design work | design.c2o.live (SpaceCDF) | Signed in |
| Tools, simulator, mission control | tools/ops/… .c2o.live | Signed in; simulator only during timetabled slots |
| Open material (books, docs, videos, worked example) | c2o.live (public static site) | No sign-in |
| Class lists, accounts, role assignments, timetable | Class registry on the ground VM, in Canada | Never in the Git repository, never on the public site |

## 3. Shared concepts and the registry contract

One **class** (cohort) per course offering. A class has: a roster of **people**; one or more
**missions** (mission spaces); **design role assignments**; **operations teams**; a
**timetable**.

- **Person:** `id` (slug), given name, family name, preferred language (`en`/`fr`), level
  (`ug`/`grad`), account (`name@c2o.live`), status. No student numbers.
- **Design roles:** the instructor chooses how many roles are in the room (solo, 4, 6, 7 to 9,
  as SpaceCDF offers today) and assigns **any number of people to each role**; one person may
  hold several roles; everyone may hold the same role at once (for example all as Customer in
  week 2). People in a role work as one seat: same permissions, each action attributed to the
  person.
- **Operations teams:** two teams, **Garnet** and **Grey** (uOttawa's colours). Each team has
  the seven operations positions. A position takes **one or more operators**; a person may hold
  two positions. Each position also takes **observers** (normally members of the other team),
  who see what the operator sees, cannot command, and can attach timed comments that go to an
  observation log.
- **Timetable slot:** start, end, kind (`class`, `open-lab`, `sim`), which class and team,
  what must be running (`design`, `tools`, `sim`), and for `sim` the simulator configuration
  and breakpoint to load. The simulator VM is off outside `sim` slots. Everything follows
  `docs/plan_2026-12/workflow/WORKFLOW_AND_NAVIGATION.md` §6 (mission spaces) and §7
  (timetabled simulator); where this file differs, this file wins.

Registry API (WP4 owns and may extend; consumers code against this shape):

```
GET  /api/registry/me                       -> person, classes, design roles, ops positions (operator/observer), team
GET  /api/registry/classes/{class}          -> class, roster (instructors only see all), missions, teams
GET  /api/registry/classes/{class}/design-roles   -> {role_key: [person_id, …]}
PUT  /api/registry/classes/{class}/design-roles   (instructor)
GET  /api/registry/classes/{class}/ops      -> {team: {position: {operators: […], observers: […]}}}
PUT  /api/registry/classes/{class}/ops      (instructor)
GET  /api/registry/timetable?from=&to=      -> slots
PUT  /api/registry/timetable                (instructor)
GET  /api/registry/now                      -> the slot in force for the caller, what is open, next slot
```

Identity is the signed-in account that Identity-Aware Proxy asserts. Until WP4 lands, consumers
use a local JSON fixture of the same shape (`shared/registry_fixture.json`, written by WP4 first).

## 4. Work packages and folders

| WP | What | Owns (writes) | Reads |
|---|---|---|---|
| 1 | Course design pack: 12 session plans with timings, homework, notices EN/FR, release schedule, templates (readiness form as fillable PDF, MCR brief, decision-log, reflection, observer log, PDR and mission-review briefs and rubrics, portfolio briefs UG and graduate), outcomes map, new syllabus; machine-readable `schedule.yaml` | `design/docs/orbit_north/winter2027/` | everything |
| 2 | Moodle course: 12 weekly sections on the new calendar, dated release, scheduled notices in both languages, French H5P restored, upload and verify scripts | `design/moodle/` | WP1 `schedule.yaml`, `video/` |
| 3 | Videos: map the 55 storyboards to the new weeks, write the missing ones (MCR, subteam introductions, PDR, exporting, operations), rebuild EN and FR H5P packages | `video/` | WP1 list of videos needed |
| 4 | Class registry, class-list upload and accounts, admin pages on app.c2o.live, timetable and simulator on/off, 2FA policy | `sim/tools/` (registry, admin), `deploy/gcp/`, `shared/` | workflow §6, §7 |
| 5 | Operations: several operators per position, Garnet and Grey teams, observer role with comments and observation log, timetable gating in mission control | `sim/packages/` | WP4 registry |
| 6 | SpaceCDF model: roles in the room separate from people; several people per role; create-mission page limited to the choices that can be made then, with supporting material and later adjustment; propose (not only accept/reject) in rules and proposals; lists and issues scoped to the level in work; decision-log export | `design/packages/`, `design/frontend/src/{seats,stores,types}` and server | WP4 registry |
| 7 | SpaceCDF guided use: walk weeks 1 to 5 as each role; ordered task list per role with the rest hidden; contextual help per task; one always-open logbook showing what matters at the current place; fix the orbit trade (choose a subset of A to H; 5 against 8 options) and the analyses (second option to compare; purpose, inputs, outputs stated; nothing pre-populated before its inputs are defined) | `design/frontend/src/` (other folders), help content | WP6 model |

WP1, 2, 4, 6 and 7 start together. WP3 starts when WP1 has listed the videos needed; WP5 when
WP4 has the registry working.

## 5. Rules for every package

- English and International French for everything students see; identifiers stay English.
- House writing rules (no "not A but B" frames, no label-colon reveals, no slogans, few em
  dashes, plain concrete wording), in both languages.
- No student personal data in the repository, in test fixtures, on the public site or in logs
  kept outside Canada. Fixtures use invented people.
- Nothing from GNG 1103. Nothing that would be a controlled good.
- WCAG 2.2 AA for every page.
- The machine is shared (2 CPUs, 7 GB): run only the tests of what you change, one suite at a
  time. Commit often, only your own paths, never push. Check `git status` and `git log` before
  editing a file another package may touch.
- You cannot reach the live Google Cloud project or the Moodle server: produce code, scripts and
  packages the owner runs, with exact commands, and test against stubs.
- Report decisions you made for the owner, and questions only he can answer.
