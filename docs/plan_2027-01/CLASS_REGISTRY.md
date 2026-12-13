# Class registry: API and file format

Work package 4, written 2026-12-11. This refines ARCHITECTURE.md §3; where the two differ, this
file wins for the registry's own details and ARCHITECTURE.md wins for the shared concepts. The
fixture `shared/registry_fixture.json` has exactly the file shape of §3 below, and its `examples`
block holds real answers of the API for a few accounts and moments (§4), produced by the server's
own code (`python sim/tools/c2o_registry/fixture.py` regenerates it; a test fails when it is out
of date).

Everyone in the fixture is invented. Real class lists exist only on the ground VM.

## 1. Where it runs

The registry is part of the welcome page process (`sim/tools/portal.py`, port 8090 on the ground
VM, `https://app.<domain>`). Its code is `sim/tools/c2o_registry/`. Its files are in the ground
workspace volume, folder `registry/` (`SMO_REGISTRY_DIR`, default `workspace/registry`), on the
ground VM's disk in Toronto. Nothing of it is in the Git repository, on the public site or in
any export (the public site's audit refuses it, §7).

Locally (`sim/start.sh`, no domain) the same server runs with the laptop rule of
`smo_common.web.identity`: no sign-in header means the person at the keyboard, an instructor.
A local `X-Goog-Authenticated-User-Email` header is believed, so other packages can test as a
student:

```bash
cd sim && SMO_REGISTRY_FIXTURE=../shared/registry_fixture.json python tools/portal.py --port 8090
curl -s -H 'X-Goog-Authenticated-User-Email: accounts.google.com:zoe.nakamura@c2o.live' \
     localhost:8090/api/registry/me
```

With `SMO_REGISTRY_FIXTURE` set the server reads the fixture and refuses every write (409
`fixture-read-only`). `SMO_REGISTRY_INSTRUCTORS` (space separated) adds instructor accounts for
that run, so a test can act as `instructor.demo@c2o.live`. `SMO_REGISTRY_NOW` (ISO time) fixes
the clock for `/now` and `/timetable` in such a run.

## 2. Identity, roles and protection

* **Who.** In the cloud the account comes from IAP's signed header `X-Goog-IAP-JWT-Assertion`,
  checked against the welcome page's backend (`SMO_REGISTRY_IAP_AUDIENCES`, written by
  `vm-bootstrap.sh` from the metadata `setup.sh` sets). Until that audience is set, reads fall
  back to the plain `X-Goog-Authenticated-User-Email` header (as the welcome page does today) and
  every write answers 403 `audience-unset`.
* **Instructor** is decided exactly as the welcome page decides it: the account is in
  `SMO_INSTRUCTORS` (`VOICE_INSTRUCTORS` in `c2o.env`).
* **Teaching team** (added 2026-12-11, evening): a class's `staff` lists instructors and teaching
  assistants by account (§3.1). They are not in `SMO_INSTRUCTORS`. For **their class only** they
  read the class (`model.for_staff`: everything but contact addresses, account states and 2SV),
  every slot of it (drafts and instructor preparation included, with `sim.scenario`), the private
  pick (§3.7), and may write design roles, teams, operations positions, prepared sets, the course
  week (`settings`), the private pick, and drive the simulator during that class's slot
  (`/api/registry/teach/…`). Every account, class-list, batch, timetable-edit, platform and
  teaching-team route stays the owner's: they answer 403. On the simulator hosts the teaching team is
  a viewer (`/now` `sim.as: viewer`, `reason: staff`), so mission control seats them read-only; the
  instructor powers of mission control and the instructor console stay with `SMO_INSTRUCTORS` (a TA
  who needs them is added there with `c2o users role NAME instructor`).
* **Students** see only their own classes and only the names (id, given, family) of their
  classmates. Accounts, contact addresses, language and level of other people are for
  instructors. Instructor-only routes answer 403 to everyone else; a class the caller is not in
  answers 404.
* **Writes** (`PUT`, `POST`, `DELETE`) need the header `X-C2O-CSRF` with the token the admin
  page receives (`GET /api/registry/csrf` gives it too), a JSON or multipart body, and, when the
  browser sends `Origin`, the welcome page's own origin. Every write is appended to the audit
  trail (§3.6).
* **Concurrency.** Every class and the timetable carry `rev`. Answers have `ETag: "<rev>"`. A
  write with `If-Match: "<rev>"` that no longer matches answers 409 `stale` with the current
  revision; without `If-Match` the write applies.
* **Logs** (stdout, Cloud Logging) name accounts by an 8-character hash (`acct#1a2b3c4d`), never
  by address or name. Passwords never reach the server.

## 3. Files

All JSON, UTF-8, indented by one space, written atomically (temporary file, `fsync`,
rename). The previous 20 versions of each file are kept in `registry/history/`. Every file starts
with `"c2o_registry": 1` so that tools (the public-site audit, exports) can recognise and refuse it.

```
registry/
  classes/<class-id>.json      one class: people, missions, design roles, teams, ops, access
  timetable.json               every slot of every class
  accounts.json                the directory as last read from Google (c2o users import / c2o class sync)
  batches/<batch-id>.json      account batches prepared for `c2o users import` (no passwords)
  control.json                 instructor overrides: extend, session running
  controller_status.json       what the timetable controller last decided (copied from its bucket)
  sim_breakpoints.json         the simulator's own breakpoint list, as last read over the link
  picks.json                   the teaching team's private pick of failure scenarios per sim slot (§3.7)
  agent_state.json             what the agent loaded and saved, per slot
  audit.jsonl                  one line per change: who, when, what
  history/                     earlier versions
```

### 3.1 Class (`classes/<id>.json`)

```json
{
 "c2o_registry": 1, "kind": "class", "rev": 7,
 "id": "orbit-north-2027w",
 "title": {"en": "ORBIT NORTH (GNG 3100 / SYS 5186), winter 2027", "fr": "ORBIT NORTH (GNG 3100 / SYS 5186), hiver 2027"},
 "term": {"starts": "2027-01-11", "ends": "2027-04-14"},
 "state": "active",
 "people": [ PERSON, … ],
 "missions": [ MISSION, … ],
 "design": {"mission": "boreale", "preset": "9", "optional": ["propulsion_engineer"],
            "roles": {"team_leader": ["etienne-gagnon", "priya-raman"], …, "customer": [ everyone ], "observer": []}},
 "teams": {"garnet": {"members": [ids]}, "grey": {"members": [ids]}},
 "ops": {"garnet": {"flight_director": {"operators": [ids], "observers": [ids]}, … seven positions},
         "grey": { … }},
 "access": {"missions": {"boreale": {"class": "edit"}, "eosat1": {"class": "view"}},
            "sim": {"configs": ["eosat1"], "start_points": ["cold", "card-LEOP-001", …],
                    "outside_slot": "view"}}
}
```

* `state`: `active`, or `archived` (alumni tier, designed in §8, not built: archived classes are
  read-only).
* **PERSON** `{"id", "given", "family", "lang": "en"|"fr", "level": "ug"|"grad", "account",
  "contact", "status", "account_state", "twosv"}`. `id` is the account's local part with dots as
  hyphens (`sam.lee2@c2o.live` → `sam-lee2`) and never changes. `contact` is the address the
  class list gave (instructors only). `status`: `active` or `withdrawn`. `account_state`: `none`
  (not asked for), `prepared` (in a batch not yet applied), `active`, `suspended`, `missing`
  (was active, no longer in the directory), `error` (the last apply failed for it). `twosv`:
  `true`/`false` from the directory, `null` while unknown. No student numbers, ever.
* **MISSION** `{"id", "title": {en, fr}, "kind": "design"|"example", "from": "blank"|"eosat1",
  "spacecdf_study": "<study id>"|null}`. `access.missions[<id>]` gives the class `edit`, `view`
  or `none`, and may add `"teams": {"garnet": "edit"}`.
* **Design roles.** `preset` is SpaceCDF's room size (`solo`, `4`, `6`, `9`); `optional` the
  optional seats in use (`propulsion_engineer`, `cost_engineer`). A **role key** is the preset's
  seat group joined with `+` (`team_leader+systems_engineer` in the 4- and 6-role rooms; a seat
  id in the 7-9 room), exactly WP6's `roles.role_key`, plus `customer` and `observer`, which
  every room has. Any number of people per role, a person in several roles, everyone in one role.
* **Teams and ops.** Teams are `garnet` and `grey`. Positions are the seven of
  `sim/configs/eosat1/mcs/positions.yaml`: `flight_director`, `eps_tcs`, `aocs`, `ttc`,
  `payload_ops`, `fdir_systems`, `propulsion`. A position takes one or more operators (members of
  that team) and observers (normally the other team). A person may hold two positions. A person
  is in one team at most.
* `access.sim.outside_slot`: what a class member may do with the simulator hosts when the slot in
  force is not theirs: `view` or `blocked` (workflow decision 2).
* `staff`: the teaching team, `[{"account", "given", "family", "role": "instructor"|"ta"}]`
  (owner only: `PUT /api/registry/admin/classes/{class}/staff`). A student of the class cannot be on
  it. Members see names and roles, no accounts.
* `settings`: `{"week": null | 1-20, "breaks": ["2027-02-15", "2027-03-29"]}`. The course week in
  force is `week` when pinned, else the week of the term the date falls in, a week whose Monday is
  in `breaks` counting with the week before (reading week shows 5). The one place to set the week:
  `/teach` and Classes. Returned in the class views; SpaceCDF's task list and decision-log names can
  read it from `GET /api/registry/classes/{class}` (`settings.week`) instead of their own setting
  (not wired on SpaceCDF's side: a handoff for its package).
* `staged` (instructors only, never in a member's view): **prepared sets**, `{name: {"title",
  "design"?, "teams"?, "ops"?}}`, checked against the roster when kept and applied in one action
  (`POST …/staged/{name}/apply`): role assignments made before class and switched on mid-class
  (week 2 at about 19:20, week 7 at 18:35).

### 3.2 Timetable (`timetable.json`)

```json
{"c2o_registry": 1, "kind": "timetable", "rev": 3, "time_zone": "America/Toronto",
 "slots": [ SLOT, … ]}
```

**SLOT** (stored form; times are wall-clock in `time_zone`, so a weekly copy keeps 17:30 across
the change to summer time on 14 March 2027):

```json
{"id": "w10-class", "date": "2027-03-22", "start": "17:30", "end": "20:30",
 "kind": "sim", "class": "orbit-north-2027w", "team": null, "audience": "class",
 "runs": ["design", "tools", "sim"],
 "title": {"en": "Week 10: Simulation", "fr": "Semaine 10 : Simulation"},
 "sim": {"config": "eosat1", "start": {"type": "breakpoint", "name": "card-LEOP-001"},
         "scenario": null, "voice": true, "on_console": "garnet", "observing": "grey",
         "others": "view", "also": []},
 "draft": false}
```

* `kind`: `class`, `open-lab`, `sim`. `runs`: what must be up (`design` and `tools` need the
  ground VM; `sim` the simulator VM, and the ground VM because mission control is there).
* `audience`: `class` (everyone in the class), `team` (only `team`), `instructors`
  (preparation; nobody else).
* `sim.start.type`: `cold`, `breakpoint` (a card breakpoint or a saved one by `name`) or `saved`
  (a team's own end-of-slot state, by `name`). `sim.others`: what people outside the slot may do
  on the simulator hosts (`view`, `blocked`). `on_console` / `observing`: which team commands and
  which watches; both `null` means both teams command (walkthroughs, and week 9's mixed crews:
  every operator of either team may command from their positions). `also`: other breakpoints the
  instructor reloads during the slot from the instructor console (weeks 7 to 9); only `start` is
  loaded automatically, once, between the lead time and 20 minutes after the start.
* `sim.console` (optional, added at integration): a console plan by position, `{position: team}`,
  for a mixed crew prepared in advance (week 9: three positions from Grey, four from Garnet). A
  position not listed follows `on_console` (or both teams). Edited in the admin timetable's slot
  editor ("Console plan by position"); mission control reads it as the starting plan of the slot and
  the instructor's class panel can still switch a position during the slot. `/now` applies it per
  position (below).
* `sim.hold` (added 2026-12-11): after the agent loads the start point it freezes the simulator,
  until the instructor starts it (`/teach` *Start*, or resume in the instructor console). Default:
  on for `audience: class`, off for a team's practice. Replaces the 17:30 freeze-and-reload of
  SIM_SESSIONS.md §1 for the first block.
* `sim.start` of type `saved`: the end state the agent saved after an earlier slot,
  `<class>-<slot>-end` (weeks 10 and 11, practice 2). From `schedule.yaml`: `sim.start_saved: <slot id>`.
  The slot editor offers the earlier simulator slots of the class under "End state of an earlier slot".
* `sim.scenario` is for the teaching team: `timetable.view(..., staff=False)`, the default, drops it,
  so `/now`, `/timetable` and mission control's slot view (`smo_mcs.crew._slot_view`) never give it
  to a student. Failures of a graded simulation are not put here at all (§3.7).
* `draft: true`: a proposed slot. Instructors see it; students do not; the controller starts
  nothing for it and it does not count for overlaps. WP1's `proposed: true` slots import as drafts.
* A slot is never stopped in its middle: a break (weeks 10 and 11) is a pause in the instructor
  console, not a gap in the timetable.
* Slots never overlap for the simulator (one simulator, decided). The server refuses an
  overlapping `sim` slot with 409 `overlap`.
* The class id and the slots of the fixture follow WP1's `schedule.yaml` (`course.class_id`
  `orbit-north-2027w`); `POST /api/registry/timetable/import` reads that file: a sim slot at
  class time with one team named becomes the class session with that team on console and the
  other observing; a team slot on another day is that team's practice; `proposed` slots keep
  "Proposed:" in their note.

### 3.2.1 Simulator days

Class 17:30-20:30, practice 1 20:35-21:45, practice 2 21:50-23:00 (one simulator, so 5-minute
gaps). Gaps under 30 minutes merge into one run window: the VMs start at 17:15 and stop at 23:10.
The agent never loads a slot's start point while another simulator slot is in force or its end
state is not yet saved (the lead time of practice 1 begins at 20:20, inside the class), so it saves
the class's end state at 20:30 and then loads practice 1 in the same pass.

### 3.3 Accounts snapshot (`accounts.json`)

Written by `c2o users import --apply` and `c2o class sync` on the owner's computer (through the
ground VM's IAP SSH; the VM holds no Google admin credential):

```json
{"c2o_registry": 1, "kind": "accounts", "read_at": "2027-01-05T15:02:11Z", "cap": 50, "count": 31,
 "accounts": {"zoe.nakamura@c2o.live": {"suspended": false, "twosv": true, "twosv_enforced": true,
              "created": "2027-01-05T14:58:40Z", "last_login": null, "group": "student"}}}
```

### 3.4 Batch (`batches/<id>.json`, and the file the owner downloads)

```json
{"c2o_registry": 1, "kind": "batch", "id": "b-20270105-1458-3f2a", "class": "orbit-north-2027w",
 "domain": "c2o.live", "made_at": "2027-01-05T14:58:00Z", "made_by": "acct#1a2b3c4d",
 "accounts": [{"account": "zoe.nakamura@c2o.live", "given": "Zoë", "family": "Nakamura",
               "lang": "en", "role": "student"}],
 "sig": "hmac-sha256:<base64url>"}
```

`sig` is HMAC-SHA256 over the canonical JSON of everything else, with the key in Secret Manager
`c2o-registry-batch-key`. `c2o users import` checks it, accepts only `role: student`, only
`@<domain>` addresses, never touches an existing account except to add it to the students
group, and shows a dry run first. The batch holds no password and no contact address.

### 3.5 Control and controller status

`control.json` (the admin page) `{"extend": {"until", "vms", "by"} | absent, "session": {"running":
bool, "by", "at"}}`, copied to the controller's bucket (§6). `override.json` (the owner's `c2o up`,
`c2o down`, `c2o schedule pause`; in the bucket, copied back for the admin page) `{"up": {"until",
"sim"}, "down": {"until", "vms"?}, "paused": true}`. Two files, so neither writer overwrites the other. `controller_status.json` is the controller's last decision:
`{"at", "wanted": {"ground": "on", "sim": "off", "voice": "off"}, "actual": {…}, "reason",
"next_change": {"at", "what"}, "warnings": […]}`.

### 3.6.0 Course start points

`catalog.course_breakpoints()` reads `sim/configs/eosat1/course_breakpoints.yaml` (ids `crs-…`,
EN/FR titles, weeks) so the admin pages offer them before the simulator has ever listed them;
`built` is `true`/`false` once the simulator's list has been read, `null` before. They are built on
the simulator VM with `c2o breakpoints build` (`vm-bootstrap.sh breakpoints ensure`: runs
`tools/make_course_breakpoints.py --ensure` in the sim container, then restarts the simulator;
`check` runs `--check`), refused while a slot is on or starts within 45 minutes.

### 3.6 Audit (`audit.jsonl`)

`{"at": "2027-01-05T14:58:00Z", "by": "prof@c2o.live", "action": "people.import", "class":
"orbit-north-2027w", "target": ["zoe-nakamura", …], "detail": {"added": 26}}`. Kept with the
registry (same disk, same protection); it names the acting account because that is its purpose.
It never holds a password or a class-list file.

### 3.7 The private pick (`picks.json`)

`{slot id: {"failures": [scenario names], "note", "at", "by": "acct#…"}}`, written by the teaching
team on `/teach` (`PUT /api/registry/teach/{class}/picks/{slot}`), read only by the teaching team's
routes. It is a separate file so that nothing built from `timetable.json` (every timetable answer,
`/now`, mission control, the controller bucket) can carry it; it is never imported from
`schedule.yaml` (`failures`, `failures_menu` are dropped) and never in the repository. The audit
line names the slot only (`timetable.pick`); starting a scenario from `/teach` audits and logs
`sim.scenario` with the slot, never the name. `sim/tests/test_registry/test_views.py` proves that a
student's token receives none of it before, during or after the slot.

## 4. API

Base `https://app.<domain>`. JSON in and out. Errors: `{"error": "<code>", "message": "<English
sentence>"}` with 400, 403, 404 or 409.

### 4.1 For everyone signed in (ARCHITECTURE §3)

| Route | Answer |
|---|---|
| `GET /api/registry/me` | see below |
| `GET /api/registry/classes/{class}` | the class (§3.1). Instructors: everything but `contact`. Members: `id`, `title`, `term`, `state`, `missions` (with the member's access), `design` (roles with ids), `teams`, `ops`, and `people` cut to `id`, `given`, `family` |
| `GET /api/registry/classes/{class}/design-roles` | `{role_key: [person_id, …]}` |
| `GET /api/registry/classes/{class}/ops` | `{team: {position: {"operators": […], "observers": […]}}}` |
| `GET /api/registry/classes/{class}/teams` | `{team: [person_id, …]}` |
| `GET /api/registry/timetable?from=&to=` | `{"time_zone", "rev", "slots": [SLOT + "starts_at", "ends_at" (ISO with offset), "state": "past"|"now"|"later"]}`. `from`/`to`: dates or ISO times, default the whole term. Students see their classes' slots, not `audience: instructors` ones |
| `GET /api/registry/now` | see below |
| `GET /api/registry/catalog` | positions, teams, design roles and presets (EN/FR labels), simulator configurations with scenarios, start points |

`/me`:

```json
{"account": "ngozi.okafor@c2o.live", "instructor": false,
 "person": {"id": "ngozi-okafor", "given": "Ngozi", "family": "Okafor", "lang": "en", "level": "grad"},
 "classes": [{"id": "orbit-north-2027w", "title": {…}, "state": "active", "team": "garnet",
              "missions": [{"id": "boreale", "access": "edit"}, {"id": "eosat1", "access": "view"}],
              "design": {"mission": "boreale", "roles": ["systems_engineer", "customer"]},
              "ops": {"operator": [{"team": "garnet", "position": "fdir_systems"},
                                   {"team": "garnet", "position": "propulsion"}],
                      "observer": []}}]}
```

An instructor gets `"instructor": true`, `person` only if also on a roster, and every class with
`"role": "instructor"`. An account on no roster gets `"classes": []`.

`/now` (for the caller, at the server's time):

```json
{"at": "2027-03-22T21:40:00Z", "time_zone": "America/Toronto",
 "slot": { SLOT with starts_at, ends_at } | null,
 "next": { SLOT } | null,
 "open": {"design": true, "tools": true, "sim": true},
 "sim": {"may_view": true, "may_command": true, "as": "operator",
         "positions": [{"team": "garnet", "position": "fdir_systems"}], "reason": null},
 "stopping": {"at": "2027-03-23T00:40:00Z", "in_s": 10800} | null}
```

* `slot` is the slot in force that concerns the caller (their class, their team or the whole
  class; any slot for an instructor). `next` is their next one.
* `open` is what runs now: `design`/`tools` while the ground VM serves this page; `sim` while a
  simulator is linked.
* `sim.as`: `instructor`, `operator` (commands from the listed positions), `observer` (sees what
  the operators see, comments, cannot command), `viewer` (read-only, outside their slot, when the
  slot allows `others: view`), or `none`. `reason` when the caller may not command:
  `not-in-slot`, `observing-team`, `instructors-only`, `no-slot`, `not-in-class`.
  WP5's mission control applies it (workflow §7.2: a desk claim from outside the slot is refused
  with 403 `not-in-slot`; instructors keep their override).
* `sim.seats` (added at integration): every position of the caller in this slot with its role,
  `[{team, position, role: operator|observer, own?}]`. With a console plan by position, an operator
  whose position is flown by the other team tonight is listed as `observer` of that team's position
  (`own` = their own team), as mission control seats them.
* `stopping`: when the platform is planned to stop within the next 3 h (end of the last slot
  plus the grace period), so pages can warn.

### 4.1.1 The teaching team (and the owner)

| Route | What |
|---|---|
| `GET /api/registry/teach/{class}` | today's slots, the slot in force, the next sessions, the class's simulator slots with their pick and what the agent did, course week, scenarios per configuration, start points, link state |
| `GET` · `PUT /api/registry/teach/{class}/picks/{slot}` | the private pick of a sim slot: `{"failures": [...], "note"}`; names must be scenarios of the slot's configuration |
| `POST /api/registry/teach/{class}/sim` | `{"action": "load", "name"}` (a start point offered, then freeze), `freeze`, `resume`, `scenario` with `name`, `stop_scenario`; through the agent and the space link, only while a sim slot of that class is in force (15 min before to 10 min after) for the teaching team; 409 `no-link`, `not-in-slot`, `sim-refused` |
| `PUT /api/registry/classes/{class}/settings` | `{"week", "breaks"}` |
| design roles, teams, ops, prepared sets of §4.2 | also open to the class's teaching team |

### 4.2 Instructors only

| Route | What |
|---|---|
| `PUT /api/registry/classes/{class}/design-roles` | body `{role_key: [ids]}` or `{"preset", "optional", "roles": {…}}`; replaces the assignment. Unknown ids or role keys: 400 |
| `PUT /api/registry/classes/{class}/ops` | body `{team: {position: {operators, observers}}}`; operators join their team |
| `PUT /api/registry/classes/{class}/teams` | body `{team: [ids]}` |
| `PUT /api/registry/classes/{class}/missions` | body `{"missions": […], "access": {…}}` |
| `GET /api/registry/classes/{class}/staged` · `PUT …/staged/{name}` · `DELETE …/staged/{name}` · `POST …/staged/{name}/apply` | prepared sets (§3.1) |
| `PUT /api/registry/timetable` | body `{"slots": […]}` replaces all slots (with `If-Match`) |
| `POST /api/registry/timetable/slots` · `PUT …/slots/{id}` · `DELETE …/slots/{id}` | one slot |
| `POST /api/registry/timetable/copy` | `{"slot": id, "weeks": [1, 2, …]}` or `{"week_of": "2027-01-18", "to": ["2027-01-25", …]}` |
| `POST /api/registry/timetable/import` | slots from WP1's `design/docs/orbit_north/winter2027/schedule.yaml` (dry run unless `?apply=1`) |
| `GET /api/registry/admin/classes` · `POST …/admin/classes` | list, create |
| `GET /api/registry/admin/classes/{class}/people` | the roster with `contact` and account states |
| `POST /api/registry/admin/classes/{class}/import?apply=0\|1` | a class list, CSV or XLSX (multipart field `file`); dry run unless `apply=1` |
| `POST …/people` · `PUT …/people/{id}` · `DELETE …/people/{id}` | add, edit, remove one person |
| `POST /api/registry/admin/classes/{class}/batches` | prepare an account batch (`{"people": [ids]}` or all without an account); answers the signed batch |
| `GET /api/registry/admin/batches/{id}` | the batch file again |
| `GET /api/registry/admin/accounts` | seat count against the cap, the snapshot's age, 2SV counts |
| `GET /api/registry/admin/platform` | controller status, next start and stop, cost estimate for the term |
| `POST /api/registry/admin/platform/extend` | `{"minutes": 30}` |
| `POST /api/registry/admin/platform/session` | `{"running": true\|false}` (the stop safeguard) |
| `GET /api/registry/admin/today` | the landing page: today's slots, wanted and actual, controller report, overrides, attention items (`attention.py`) |
| `PUT /api/registry/admin/classes/{class}/staff` | `{"staff": [{account, given, family, role}]}` |
| `GET /api/registry/csrf` | `{"token"}` for scripts |

## 5. Class lists and account names

Accepted: CSV (comma, semicolon or tab; UTF-8, UTF-8 with BOM, or Windows-1252) and XLSX (first
sheet), as exported from uOttawa's systems. The header row may be in English or French and is
matched without case or accents: given name (`first`, `given`, `prénom`, `first name`,
`preferred first name`, `prénom usuel` …), family name (`last`, `family`, `surname`, `nom`,
`nom de famille` …), e-mail (`email`, `courriel`, `preferred email`, `adresse électronique` …),
language (`language`, `langue`, `preferred language` …; `en`, `English`, `anglais`, `fr`, `French`,
`français`), level (`level`, `niveau`, `career`, `program level`, `cycle` …; `ug`, `undergraduate`,
`1er cycle`, `grad`, `graduate`, `2e cycle`, `master`, `MEng`, `MASc`, `PhD` …). A single `name`
column (`Family, Given` or `Given Family`) is split. Columns the registry does not need (student
number, program, section) are dropped on reading and never stored.

The dry run marks each row `new`, `exists` (same contact address, or same name with no address to
tell them apart, already in the class), `duplicate` (twice in the file), `check` (a value not
recognised and replaced by a default, a contact address that is not one, the same name as another
person with a different address, or a name with no Latin letters, which needs an account name by
hand) or `error` (no name). A missing language or level becomes `en` or `ug` with a note. A course
code column helps: `SYS5186` means graduate, `GNG3100` undergraduate. Nothing is written until the instructor applies. The uploaded file is read in
memory and never saved.

Account names: `given.family@<domain>`, accents removed, apostrophes dropped, spaces as hyphens,
collisions numbered (`sam.lee`, `sam.lee2`), reserved names avoided
(`sim/tools/c2o_registry/usernames.py`).

## 6. Timetable controller (summary; deploy/gcp/README.md "Timetable" has the runbook)

A Cloud Scheduler job in `northamerica-northeast2` calls a small Cloud Run function every
5 minutes. It reads `timetable.json` and `control.json` from the bucket `<PROJECT>-control`
(Toronto), works out which VMs should run (`sim/tools/c2o_registry/controller.py`, the same code
the tests run with a fake clock), starts or stops them, writes `status.json`, and rewrites the
"asleep" page in the public site's bucket. Lead time 15 min, stop 10 min after the last slot of
the day unless another slot starts within 30 min, `c2o up`/`c2o down` and "extend by 30 minutes"
as overrides; a session marked running is never stopped without a warning on the instructor page
first.

## 7. Privacy rules the code enforces

* No class list, roster, account list, batch or audit is written under the repository: the
  default folder is the workspace volume, and `workspace/registry/` is git-ignored.
* The public-site build refuses any file whose source path or name contains `registry`,
  `roster` or `classlist`, and any text file containing `"c2o_registry"`.
* `contact` leaves the server only on the instructors' people route and the dry-run preview.
* Batches carry names (Google needs them to create the account) but no contact address.

## 8. Alumni tier (designed, not built)

At the end of term an instructor sets a class to `archived`: the registry refuses writes to it,
`/me` reports `"state": "archived"` so SpaceCDF and the tools show the design read-only, and
`c2o class archive` moves its members from `c2o-students` to `c2o-alumni` (IAP: docs, design,
welcome page and tools only). The 50-account cap (suspended accounts count) is why the workflow
proposes one term of alumni access. Nothing of this is built now; the `state` field and the
read-only rule for archived classes are.

## 9. The three signed-in views (added 2026-12-11, evening)

| Address | Who | Code |
|---|---|---|
| `/admin/today` (and `/admin`) | owner | `admin.py`, `admin.js`, `attention.py` |
| `/teach` | teaching team and owner | `views.py`, `teach.js` |
| `/class`, and `/class/panel.js` (the card on `/`) | every signed-in account | `views.py`, `class.js`, `panel.js` |

Every string in English and International French (`admin_strings.py`). Screenshots at 1366 and
1024 px in both languages, and axe-core results: `docs/plan_2027-01/registry_views/` (script
`shoot_views.py`, invented registry only).

## 10. Outside-slot gate for the other operations hosts (not built)

Mission control applies `/now`'s `sim` rights (WP5). The planner (`smo_planner.server`), the
delayed-telemetry viewer (`sim/tools/delayed_tm_viewer.py`), the orbit tools (`sim/tools/orbit_tools.py`)
and the radio view (`smo_rfsim`) have no shared request hook: the only shared middleware is `smo_common.web.http.apply_http_policy`
(cache and gzip), which the planner calls and the other three do not. A gate needs,
in each of the four, an aiohttp middleware that reads the registry folder (all four containers
mount `ground-workspace`, where `registry/` lives) and calls `access.sim_rights`, plus the identity
code each already has. That is four packages owned elsewhere, so it stays as STATUS O6 says: the
simulator runs only in slots, and outside them these screens show recorded data. If wanted, the
change is one middleware in `smo_common.web` and one line per host.
