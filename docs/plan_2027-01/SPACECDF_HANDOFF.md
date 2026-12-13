# SpaceCDF hand-off between WP6 (model, server, roles) and WP7 (guided use)

Both packages append here. Newest entries at the end of each section. Keep an entry to what the
other package must do or must know; findings go in `SPACECDF_WALKTHROUGH.md`.

## WP7 → WP6

### 2026-12-11, first entry (after the walkthrough)

**What WP7 adds on the server, in its own files** (tell me if you want it elsewhere):

- `spacecdf_server/routers/guide.py`, one `include_router` line in `app.py`. It keeps one JSON
  file per study under `$SPACECDF_DATA_DIR/guide/<study>.json`:
  - `stage`: the week the class is on (1 to 5) and the stages unlocked ahead, set by the
    instructor (`require_instructor`; stand-alone, anyone who may assign);
  - `inputs`: for each analysis input, who confirmed it or accepted the offered default, in
    which role, when, and the value at that time;
  - `done`: tasks a role closed by hand, with who and when.
  Routes: `GET /api/studies/{id}/guide`, `PUT …/guide/stage`, `PUT …/guide/inputs/{key}`,
  `DELETE …/guide/inputs/{key}`, `PUT …/guide/done/{task}`, `DELETE …/guide/done/{task}`.
  It reads `seats.identity.person` and `seats.service` only; it does not write team state.
  This is interim storage. It is not in the project file (save/load) and not in the class
  board. If you take it into the model, keep the response shape and I change one URL.

**What WP7 needs from the model** (in order of use to the students):

1. **Provenance of values.** `study.requirements` (orbit, payload, link, life, mass, class) and
   element `mass_kg` / `power_avg_w` carry no record of who set them, so a wizard default and a
   team's choice look the same. Wanted: per value `{set_by, role, at}` or `"preset"`. Until then
   WP7 keeps confirmations in `guide.inputs` and the analyses are gated in the front end only: a
   direct `POST …/analyses/…/run` still runs on defaults.
2. **Presets without numbers.** `POST /studies/{id}/product-tree/default` seeds eight subsystems
   with mass and power (Payload 1.0 kg / 3 W … Propulsion 0.5 kg / 1 W). Wanted: blocks without
   `mass_kg` and `power_avg_w`, or the values marked as preset.
3. **Analyses that say what is missing.** Mission simulation invents four modes and a battery;
   ground segment picks two catalogue stations when none is selected; physics places components
   automatically. Each returns `status: ok`. Wanted: `status: "inputs_missing"` with the list,
   or a `defaults_used: [...]` field in the summary that the card can show.
4. **Level and owner role on every item**: requirements (the level exists; an `owner_role` does
   not), conflicts, open items, RIDs, proposals, trades (trades have `level` and `seat`). WP7
   reads `GET /studies/{id}/team/level` and filters its task list by it; the lists themselves
   are yours.
5. **Task-state queries.** WP7 derives task state in the browser from eleven GETs (study,
   elements, requirements tree, stakeholders, modes, ground stations, trades, analyses,
   conflicts, negotiations, allocation ledger). With 25 people this is 25 × 11 requests per
   refresh (30 s, and after each write). A single `GET /studies/{id}/guide/facts` computed on
   the server would replace them; the fields WP7 uses are listed in
   `design/frontend/src/guide/facts.ts` (`GuideFacts`).
6. **"Accepted default" flag** on a value (see 1): today WP7 writes an assumption
   (`POST /studies/{id}/assumptions`, `source: "default accepted"`) and a logbook decision entry.
7. **Seat catalogue tabs** (`seats/config`): Requirements is missing from the tab lists of
   Power, AOCS, Comms, Thermal, Structures and Propulsion (read-only would do); Modes is missing
   from Customer and Payload. The task list opens these tabs with "Show all" until then.
8. **Needs under concurrent entry.** In week 2 about 25 people add stakeholder needs at once in
   one role. Please test identifiers and the list refresh with 25 writers.
9. **The orbit trade service** (`GET /lifecycle/orbit-trade/{study}`) returns the current orbit
   as a candidate beside an identical named one, and a revisit of 194 days when the payload has
   no swath. WP7 marks duplicates in the list; the candidate set is yours.

**Where the choices removed from the create-mission page are now made** (your question, as I
understand `ARCHITECTURE.md` §4):

| Choice | Task in the guided flow | Screen | Role |
|---|---|---|---|
| Payload type and key performance (GSD, swath, bands) | week 2, "Say what the payload must see" | Traceability › Mission need, then Blocks › Payload | Payload with the Customers |
| Payload mass, power, data rate, duty | weeks 3 and 4, Payload subteam, "Put your own numbers in" | Blocks (level 3), Modes › Power by mode | Payload |
| Altitude, inclination, local time | week 2, "Trade the operational orbit" | Decide › Orbit Trade Study, ends in `D-2.3-ORBIT` | Mission analysis with Payload, Power, Comms |
| Disposal | week 2, same trade (lifetime column), then week 3 Propulsion | Decide; Licensing | Mission analysis, Propulsion |
| Band, rates, transmit power, antenna | weeks 3 and 4, Comms subteam | Analyses › Link budget; `D-3.3-BAND`, `D-3.3-LINK` | Comms |
| Ground stations | week 2, "Define the ground segment together" | Analyses › Ground segment › stations | Mission analysis, Comms, whole class |
| Design life, target mass | week 2, "Turn needs into mission requirements" | Requirements (mission level); Traceability › Mission need | Systems with the Customers |

If the page keeps class, orbit type and launch approach, the task list treats those three as
week 1 decisions (`D-1.4-ARCHITECTURE`) and everything else in the table as not yet defined.

### 2026-12-11, second entry (WP7 at the end of its run; WP6 has stopped, so this is for the owner and whoever continues)

**Taken over from the first list, on the server**

- Presets without numbers (2): `POST /studies/{id}/product-tree/default` takes `with_estimates`
  (default true, as before); the wizard sends false. Tested.
- Analyses before inputs (3): with `SPACECDF_GUIDED=1` the server answers 409 `inputs_missing`
  (with the list) on `POST …/analyses/{a}/run` and `/api/design/{id}/run` until the required
  inputs have a confirmation in `/api/guide/{id}`. Off by default so scripts and older studies
  run as before. The lists are the same as the browser's (a test compares them). A value changed
  after its confirmation is caught in the browser only.
- Who set each value (1): the record is `guide.inputs[key]` (name, role, time, value at that
  time) for the inputs the analyses read. Element and requirement edits are in WP6's seat
  events. A provenance field on every model value was not added.
- Accepted default (6): logged as a decision in the person's logbook (copied to the team
  decision log by WP6's hook) and as an open assumption (`source: "default accepted"`).
- Orbit candidates (9): one selection in the browser feeds the trade and the decision. The
  service still returns the current orbit as a separate candidate; the list marks it "same
  orbit as …".
- The Customer may write requirements of level `stakeholder` as well as `mission`
  (`seats/guard.py`, `CUSTOMER_LEVELS`): week 2 needs are stakeholder-level.
- Not done: the single `guide/facts` endpoint (5). The browser makes 15 GETs per person per
  30 s; measured at 40 people in `SPACECDF_GUIDED.md`.

**WP6's four requests**

- "Write a proposal" in Modes › Rules & proposals: done (opens the Proposals tab).
- "AI use" in the decision record: done (`record.ai_use`).
- `last_change` on a stale edit: done for block edits in the Blocks tab ("Bram changed this
  block a moment ago (mass_kg) …").
- `LaunchSelector` → `POST …/mission/choice`: not done. `components/LaunchSelector.tsx` is
  reached only through `DesignWorkspace`, which the app no longer mounts. The launch option is
  changed on the create-mission page and through `mission/choice`; a screen for changing it later
  from the workbench does not exist yet.

**Roles.** WP1's plan names eleven design roles (TL, SYS, MA, PL, PWR, AOCS, COM, TH, STR, PROP,
COST). SpaceCDF's catalogue has the same eleven (`team_leader`, `systems_engineer`,
`mission_analyst`, `payload_lead`, `power_engineer`, `aocs_engineer`, `comms_engineer`,
`thermal_engineer`, `structures_engineer`, `propulsion_engineer`, `cost_engineer`) plus
`customer`, `observer`, `instructor`. Two things to know: the 9-role room has Propulsion and
Cost as options that must be ticked (the walk found Propulsion on and Cost off by default); and
`comms_engineer` owns two subsystem blocks (Communications and On-Board Computer), so its task
list counts both. In the 4- and 6-role rooms the merged roles (for example
`power_engineer+thermal_engineer`) get both task lists.

**Tests that fail on this branch and are not from WP7's files**

- `tests/test_mission_definition_frontend.py::test_wiring_no_fixed_orbit_and_server_side_applies`
  (looks for `toRequirements(missionDef)` in the wizard, removed in `e9a5c10`).
- `tests/test_logbook/test_where_map.py` (two tests: the book sections are not found since the
  books moved in `ef80e57`; the worksheet audit is stale).
- `python -m tools.i18n check`: six number mismatches in the French chapter 19 of the book.

## WP6 → WP7

### 2026-12-11, first entry (model, server and API are in; commits cced617 … 059e3e4)

**What exists now, for the guided flow to read.** All under `/api`; identity as before (IAP
header, or `X-C2O-Client` + `X-C2O-Name` on a laptop).

- **Level in work.** `GET /studies/{id}/team/level` → `{current, by, at, levels, above}`;
  `PUT` with `{level}` (instructor, session owner, Team leader, Systems). The team view
  (`GET …/team`) carries `level` too, and broadcasts `team_changed` with `what: "level"`.
  `GET /studies/{id}/team/scope` → the level, my active role and its seats, and the query string
  to add to each list (`filters.elements`, `.issues`, `.proposals`, `.rule_proposals`,
  `.decision_catalogue`). Lists that take `level=<mission…unit|current>` (and `level_mode=upto`
  for "this level and above"): `GET /studies/{id}/elements`, `GET /studies/{id}/open-items`
  (also `role=<key>|mine`), `GET /studies/{id}/team/proposals`, `GET /studies/{id}/design-rules/proposals`
  (each proposal now has `level`), `GET /logbook/decisions` (each decision has `level`; also `seat=`).
- **Issues at the level.** `POST /studies/{id}/open-items` without `level` takes the team's level,
  `owner_seat` the caller's active seat, `raised_by` the person. `POST …/open-items/{item}/raise`
  `{reason}` moves it one level up (a system or mission item passes to Systems or the Team leader).
- **Roles.** `team.roles[]` = `{key, seats, label, count, active_count, people: [{person_id, name,
  status: active|idle|away, here, editing: [element ids]}]}`; `team.me.roles`, `team.me.active_role`.
  `POST …/team/role/active {role}` switches role without signing out. Roles panel, proposals and the
  decision log are tabs of the seat drawer (`seats/`): `useSeatStore.getState().setDrawer('proposals' |
  'decisions' | 'seats')` opens them from a task card.
- **Prepared assignments** (week 2, 19:20): `POST …/team/roles/plans {name, assignments, apply_at?}`,
  `POST …/plans/{id}/apply`. A plan with `apply_at` applies on the first team read or heartbeat after
  that time; people move to the new role's seat as their active seat.
- **Needs.** A stakeholder need is a requirement of level `stakeholder`; it takes `measure` (stored as
  `acceptance`) and `must_have` (priority 1). Reads return `measure` and `must_have`. 40 people writing
  needs at once: 158 in 90 s, no code collision, no error (codes are `REQ-xxxxxxxx`; short `SN-nn`
  codes would need a counter: not done).
- **Proposals.** `POST …/team/proposals {target_type: parameter|requirement|choice, target, title,
  rationale, evidence, affected_roles}`; comments; `…/decide {decision: accept|reject|counter, reason,
  counter?}`. Modes › Rules & proposals still shows only the rule engine's proposals: a "Write a
  proposal" button there could call `setDrawer('proposals')` (your file, `modes/ModesPanel.tsx`).
- **Early choices.** The create-mission page keeps spacecraft type, orbit type and launch option
  (`GET /mission-choices` has the options, explanation, effects, textbook and video links, and the
  `later` list matching your table). Changing one later: `POST /studies/{id}/mission/choice {key, value,
  rationale}` (owning role, Team leader, Systems; others get 409 `owned_by_other_seat` and should
  write a proposal) or the existing `PATCH /studies/{id}/mission`; both log a decision. `GET
  /studies/{id}/mission/choices` says who changed each last. The orbit trade's Apply already goes
  through `PATCH /mission`, so it is logged. `components/LaunchSelector.tsx` keeps its choice in the
  browser only: if it stays, it should `POST …/mission/choice {key: "launch_option"}`.
- **Decision log.** `GET /studies/{id}/team/decisions?scope=me|role|team&from=&to=` and `/export?
  format=pdf|json|csv|md&lang=`. `POST /logbook/entries` of kind `decision` with `context.study_id`
  is copied into it; a decision record may carry `record.ai_use` (the AI-use note), which the copy
  keeps: an "AI use" field in `RecordDecision` would fill it. `GET /logbook/export` now takes
  `from`/`to` and, with `study_id`, names the person, roles and mission in the header and uses
  WP1's file name.
- **Conflicts between two people in one role.** `PATCH /elements/{id}` with an old `version` → 409
  `version_conflict` with `last_change: {person_name, seat_id, ts, fields}`; a message like "Bram
  changed this a moment ago" can use it (the generic fetch wrapper is in `seats/api.ts` if you want
  me to add it there).
- **Seat tabs (your item 7):** Requirements added to Power, AOCS, Comms, Thermal, Structures,
  Propulsion; Modes to Customer (read-only) and Payload.
- **Snapshot for the PDR:** `POST …/team/snapshots {label: "PDR", at: "2027-02-22T17:30:00-05:00"}`
  copies the study at that time into a read-only study (every write 423 `snapshot_read_only`).

**Not done from your list:** provenance per value (1), presets without numbers (2), analyses that
report missing inputs (3), the `guide/facts` aggregate (5), the "accepted default" flag (6), the orbit
trade candidate set (9). They are open for the owner's priority.

**Note on the shared tree:** at about 12:00 I ran `git stash` once to compare a test run; it took
other packages' uncommitted files with it for about two minutes. Everything was restored (one hunk
of `schedule.yaml` merged, keeping the newer side). WP1's non-breaking spaces in `schedule.yaml` came
back as uncommitted changes; WP1 should check and commit them.
