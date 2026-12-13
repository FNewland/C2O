# Patch note for the course pack: simulator slots and content, weeks 7 to 11

For the lead, to apply in the next revision of `design/docs/orbit_north/winter2027/`
(`schedule.yaml` and `sessions/week07.md` to `week11.md`), which another package is
regenerating now. Design and reasons: `SIM_SESSIONS.md`. Written 2026-12-11.

Start points named here are the course breakpoints of
`sim/configs/eosat1/course_breakpoints.yaml` (prefix `crs-`). They replace the card
breakpoints (`card-LEOP-001`, `card-COM-001`, …) as session start points; the card ones stay
for videos and demos.

## 1. Slots on every simulator day (weeks 7 to 11)

| Local time | Slot | `schedule.yaml` |
|---|---|---|
| 17:15 | Simulator VM boots | (controller lead time; nothing to add) |
| 17:30–20:30 | Class | `kind: sim`, `team: all` (weeks 7 to 9) or the team on console (weeks 10, 11), `sim.breakpoint` = the start point below, `sim.further_breakpoints` = the extra start points below |
| 20:35–21:45 | Practice 1 | `kind: sim`, `team:` the first practice team, `sim.breakpoint` below |
| 21:50–23:00 | Practice 2 | `kind: sim`, `team:` the other team, `sim.breakpoint` below |
| 23:10 | Simulator off | (controller grace after the last slot) |

The practice slots are new and are not `proposed`: the owner asked for the simulator until
23:00 on simulator days. The Wednesday and Thursday optional practice slots of the current
schedule can stay as `proposed`. Slots must not overlap (one simulator), hence the 5-minute
gaps, which also give the agent time to save the previous slot's end state
(`<class>-<slot>-end`).

The class slot's `note` should say: "The instructor freezes the simulator at 17:30 and reloads
the start point of each block at the block's start (SIM_SESSIONS.md §1)."

## 2. Per week

### Week 7 (1 March)

* Class: `breakpoint: crs-com-07-commissioned` (tool hunt, pass override on while the hunt
  lasts), `further_breakpoints: [crs-leop-01-first-pass]` (first pass, flown by Garnet, then
  reloaded for Grey). `scenario: null` (drop `first_contact`: it forces the pass override on,
  and the first pass is now real). `failures: []`.
* Practice 1: Grey, `crs-leop-01-first-pass`. Practice 2: Garnet, `crs-leop-01-first-pass`.
  Both may go on to `crs-leop-02-second-pass`.
* `sessions/week07.md`: the first pass opens 5 minutes after the load and lasts 13 minutes
  (19:25–19:38 for Garnet, 20:00–20:13 for Grey). Replace "Reload `card-LEOP-001`" by
  "Load `crs-leop-01-first-pass`".

### Week 8 (8 March)

* Class: `breakpoint: crs-leop-01-first-pass`,
  `further_breakpoints: [crs-leop-03-wings, crs-leop-04-sun-acq, crs-leop-02-second-pass, crs-leop-05-time-orbit]`,
  `failures: [ttc_no_tm_at_aos (CTG-019), eps_undervoltage (CTG-001)]` (known contingencies,
  public as before).
* Cards per block change to follow the passes: A Garnet LEOP-001 (17:40–18:05,
  `crs-leop-01-first-pass`); B Grey LEOP-004 and LEOP-007 (18:05–18:35, `crs-leop-03-wings`);
  break 18:40–18:50; C Garnet LEOP-005, LEOP-006, LEOP-003 (18:50–19:25,
  `crs-leop-04-sun-acq`, two contacts with ×10 between); contingency 1 Grey CTG-019 then
  LEOP-002 (19:25–19:55, `crs-leop-02-second-pass` + `ttc_no_tm_at_aos`); contingency 2 Garnet
  CTG-001 (19:55–20:20, `crs-leop-04-sun-acq` + `eps_undervoltage`).
* CTG-019 on a real pass ends at the 24-hour command-loss timer; the instructor runs ×1000 for
  about 90 seconds and freezes before the next AOS (SIM_SESSIONS.md §4.1).
* Practice 1: Grey, `crs-leop-01-first-pass`. Practice 2: Garnet, `crs-leop-02-second-pass`.

### Week 9 (15 March)

* Class: `breakpoint: crs-com-01-eps`,
  `further_breakpoints: [crs-com-02-wheels, crs-com-03-modes, crs-com-04-payload, crs-com-05-first-light, crs-com-06-closure]`,
  `failures: [rw_bearing (CTG-007), fpa_overtemp (CTG-004), TC rejection by hand (CTG-030)]`.
* Blocks keep their cards and teams; the passes now fix their times: A 17:45–17:56, B
  18:15–18:35 (two stations), C 19:00–19:09 and 19:21–19:37, D 19:30–19:49 (two stations),
  E 20:00–20:15.
* COM-009: the unpowered detector reads about −15 °C on the real-pass timeline, outside the
  card's range; the owner decides (SIM_SESSIONS.md §10, question 1).
* Practice 1: Garnet, `crs-rout-01-day-start`. Practice 2: Grey, `crs-rout-01-day-start`. Both
  teams see the routine-day baseline once before week 10, without a failure.

### Weeks 10 and 11 (22 March, 5 April): changed content

* Theme, EN: "Simulation 1: a routine operations day; team Garnet on console, team Grey
  observing" (week 11: "Simulation 2: a routine operations day; the teams swap").
  FR: « Simulation 1 : une journée d'opérations de routine ; l'équipe Grenat aux consoles,
  l'équipe Gris en observation » (semaine 11 : « Simulation 2 : une journée d'opérations de
  routine ; les équipes échangent »).
* Class: `breakpoint: crs-rout-01-day-start`,
  `further_breakpoints: [crs-rout-02-midday, crs-rout-03-afternoon]`, `scenario: null`.
* **Remove `failures_menu`** from both weeks. The repository is public; which contingency runs
  in which week must not appear in `schedule.yaml`, the session plans or the notices. Put
  instead, in both weeks: `failures: instructor's choice, kept on the server`.
* Student-facing wording for both session plans and notices (the same both weeks): "A routine
  day of operations from the first contact of the morning: pass start-up, a downlink, an imaging
  session, an orbit-maintenance arc with the iodine thruster, the post-burn checks and a
  handover. Expect the unexpected: the instructor plays the station network and the mission
  manager." FR: « Une journée d'opérations de routine dès le premier contact du matin : mise en
  route du passage, un vidage, une prise de vue, un arc de maintien d'orbite avec le propulseur
  à iode, les contrôles après poussée et une relève. L'imprévu fait partie de la journée :
  l'enseignant joue le réseau de stations et le responsable de mission. »
* Timeline (SIM_SESSIONS.md §5.2): 17:30–17:45 briefing; 17:45–19:05 on console part 1; 19:05–19:15
  break (frozen); 19:15–20:05 part 2 with the handover note at 20:00; 20:05–20:25 hot debrief;
  20:25–20:30 survey and export.
* Cards to print for the room: NOM-001, NOM-002, NOM-003, NOM-004, NOM-007, NOM-009, NOM-011,
  NOM-012, NOM-013, and every CTG and EMG card (as now, so the printed set reveals nothing).
* Before class (instructor only, from the private pick list): which scenario to start and when.
* Practice, week 10: 1 Grey, `crs-rout-01-day-start`; 2 Garnet, start `saved`
  `<class>-w10-class-end`. Week 11: 1 Garnet, `crs-rout-01-day-start`; 2 Grey, `saved`
  `<class>-w11-class-end`.

## 3. Registry import (for WP4)

`timetable.from_schedule` already maps `sim.breakpoint` to `start` and `further_breakpoints` to
`also`. Two additions are needed for the shape above: a practice slot at 20:35 on the class day
with a team named imports today as `sim-<date>-<team>` (correct); a `start` of type `saved`
from `schedule.yaml` (practice 2 in weeks 10 and 11) has no source field yet: suggest
`sim.start_saved: <slot id>` in `schedule.yaml`, imported as
`{"type": "saved", "name": "<class>-<slot id>-end"}`.

## 4. The private pick (for WP4)

Add an instructor-only field to the slot's `sim` block, for example
`sim.failure_scenarios: [<scenario name>, …]`, and:

* drop it (and `sim.scenario` while it is used for a graded slot) from every view that is not an
  instructor's: `timetable.view` as called by `access.now` (`/api/registry/now` returns the
  current and the next slot to students), `access.visible_slots`, and
  `smo_mcs.crew._slot_view` (the console's where-am-I bar and gate page);
* never import it from `schedule.yaml` (it is entered on the admin page on the server only);
* optionally, have the agent start the named scenario right after it loads the start point
  (`POST /api/command` with `{"type": "start_scenario", "name": …}` on the simulator), so the instructor does not have to.

Until it exists, `sim.scenario` stays empty for weeks 10 and 11 and the instructor starts the
scenario from the instructor console.

## 5. Building the breakpoints on the server (for WP4)

Nothing in `deploy/` builds breakpoints today (neither the course ones nor the card ones).
Suggested: `c2o breakpoints build|check` running
`python tools/make_course_breakpoints.py --ensure` (or `--check`) inside the sim container on
the sim VM, followed by a restart of the `sim` service; and the same `--ensure` at the end of
`c2o update sim`. The command the owner can run today is in SIM_SESSIONS.md §8. The agent loads
a start point once and the simulator then runs; a "load and freeze" option for the class slot
would save the instructor the 17:30 freeze and reload.

The admin page offers start points from `catalog.known_breakpoints`: the card breakpoints by
name, and the simulator's own list once it has been read over the link. The course
breakpoints therefore appear only after the simulator has been up and linked once with them
built. Reading `sim/configs/eosat1/course_breakpoints.yaml` in `catalog.py` (ids and EN/FR
titles) would list them from the start.
