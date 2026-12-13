# Week 9: Commissioning walkthrough with both teams; known contingencies (2)

**Monday 15 March 2027, 17:30 to 20:30.** Outcomes: LO6, LO7, LOG2.

Hands-on time: 140 of 180 minutes (78 %). Student-led time without the instructor leading (presenting, reviewing, debating): 0 minutes. Together: 78 %.

## Before class

- Timetable: the class slot of kind `sim`, 17:30 to 20:30, `eosat1`, start point `crs-com-01-eps`; other breakpoints `crs-com-02-wheels`, `crs-com-03-modes`, `crs-com-04-payload`, `crs-com-05-first-light`, `crs-com-06-closure`. Practice slots: Garnet 20:35 to 21:45, Grey 21:50 to 23:00, both from `crs-rout-01-day-start`.
- Failure scenarios ready: `rw_bearing` (card CTG-007), `fpa_overtemp` (card CTG-004). A telecommand rejection is produced by hand for CTG-030.
- Printed commissioning cards in flight order and the three contingency cards.
- Clocks changed on 14 March: check the timetable slot shows 17:30 local.
- On the admin page, the slot's Console plan by position holds block E's mixed crew (Flight Director, TT&C and Payload Operations: Grey; the rest: Garnet). Blocks A to D override it from the class panel.
- COM-009: on real passes the unpowered detector reads about −15 °C, outside the range printed on the card. Decide before class whether to tell Garnet or to leave it as an observer moment (OPEN_QUESTIONS, Q22).
- Required of students before class (20 minutes of video): `V-OPS-10`, `V-OPS-11`, and one of `V-CNSL-01` to `V-CNSL-07` (the console video of your own position). Everything else in the section is optional.
- This week's section opened on the course site at 20:45 on Monday 8 March.

## Timetable

| Time | Min | Mode | What | The instructor | The students |
|---|---|---|---|---|---|
| 17:30–17:40 | 10 | talk | Report-back and plan | Freeze the simulator at 17:30. Traffic-light results. Tonight: commissioning on real passes. Eight cards are flown, the others are read from their entry and exit states. Grey starts on console. | Sit at your position. |
| 17:40–18:10 | 30 | hands-on | Block A: Grey flies COM-001 and COM-002 | Class panel: Grey on console; Load `crs-com-01-eps` at 17:40. A sunlit contact, 17:45 to 17:56 (two stations in turn). | Grey: the power and thermal checkout. Garnet observes with timed comments. |
| 18:10–18:40 | 30 | hands-on | Block B: Garnet flies COM-004, then COM-003 | Class panel: Garnet on console; Load `crs-com-02-wheels` at 18:10. Contacts 18:15 to 18:24 and 18:29 to 18:35. | Garnet: the actuator checkout, then the sensor checkout. Grey observes. |
| 18:40–18:45 | 5 | survey | Traffic-light survey | As every week. | Answer. |
| 18:45–18:55 | 10 | break | Break | Class panel: Load `crs-com-03-modes`; freeze; Grey on console. |  |
| 18:55–19:25 | 30 | hands-on | Block C: Grey flies COM-005, with a wheel anomaly | Resume at 18:55 and start `rw_bearing` (it fires three minutes after the start and degrades over five). Say nothing. Contacts 19:00 to 19:09, then ten times real speed, then 19:21 to 19:37. | Grey: the mode transitions, then card CTG-007 when the wheel misbehaves. Garnet observes. |
| 19:25–19:55 | 30 | hands-on | Block D: Garnet flies COM-009 and COM-010, with an over-temperature | Class panel: Garnet on console; Load `crs-com-04-payload` at 19:25 and start `fpa_overtemp`. Contacts 19:30 to 19:36 and 19:41 to 19:49. | Garnet: payload power-on and cooler activation, then card CTG-004. Grey observes. |
| 19:55–20:15 | 20 | hands-on | Block E: mixed crew flies COM-012 | Class panel: Load `crs-com-05-first-light` at 19:55, then As the timetable says (the prepared mixed crew: Flight Director, TT&C and Payload from Grey; the other positions from Garnet). Contact 20:00 to 20:15. Reject one telecommand by hand. | First light, with card CTG-030 when the command is rejected. Those not on console observe. |
| 20:15–20:30 | 15 | talk | Simulation briefing, export and homework | On 22 March Garnet is on console for the whole session and Grey observes; on 5 April they swap. No class on 29 March. Both evenings fly a routine day of operations from the first contact of the morning: pass start-up, a downlink, an imaging session, an orbit-maintenance arc with the iodine thruster, the post-burn checks and a handover. Expect the unexpected: the instructor plays the station network and the mission manager. Hand out the simulation brief and the observer critique brief. Tonight's practice slots give each team a first look at the routine day, with no failure: Garnet 20:35 to 21:45, Grey 21:50 to 23:00. Homework: decision log, observation log, the required video and chapter for week 10. | My console log as ON27_W09_DL_…, Observation log as ON27_W09_OBS_…, both printed to PDF. |

## Class size: 10, 20 or 40

Operations positions. Two teams, seven positions each. At 10 students a team has five people: the Flight Director and FDIR / Systems hold one position each, and three people hold two (Power and Thermal with Propulsion, Flight Dynamics with Payload, TT&C alone if a sixth person is present); each observer watches two positions of the other team. At 20 students a team has ten: three positions have two operators (Flight Dynamics, TT&C, FDIR / Systems) and each observer has one position. At 40 students a team has twenty: about three operators per position (one holds the command key, one reads the telemetry aloud, one keeps the log; they rotate at each pass), and observers work in pairs with one log each.

| Block | 10 students | 20 students | 40 students |
|---|---|---|---|
| Block A | As the operations rule. | As the operations rule. | Operators of a position rotate key, reader and logger at each block. |
| Block B | As block A. | As block A. | As block A. |
| Block C | As block A. | As block A. | As block A. |
| Block D | As block A. | As block A. | As block A. |
| Block E | The mixed crew is seven people, one per position; the other three observe. | One operator per position from the team named; the others observe. | Two operators per position from the team named; the others observe in pairs. |

## Decisions the students make

Classes as in the learner-journey study: trivial (a default or a lookup), judgement (one role weighing a trade), collaborative (several roles needed at once).

| Decision | Class | Who | What keeps it from being a click-through |
|---|---|---|---|
| Is the subsystem commissioned | collaborative | the lead position with the Flight Director | Each card ends with a declaration that someone has to make and justify from telemetry. |
| Continue the mode transitions or stop (CTG-007) | collaborative | Flight Dynamics, FDIR / Systems, Flight Director | The anomaly arrives without warning in the middle of a card. |
| Switch the cooler off or wait (CTG-004) | judgement | Payload and Power and Thermal | The temperature trend has to be read against the limit and the time left in the pass. |
| Resend, investigate or abandon a rejected command (CTG-030) | judgement | FDIR / Systems and the commanding position | The verification report has to be read; resending without reading it is the click-through to avoid. |
| How a mixed crew divides the work | collaborative | both teams | Positions from two teams must agree their calls in two minutes. |

## Done by the end of class

- COM-001, COM-002, COM-004, COM-003, COM-005, COM-009, COM-010 and COM-012 have been flown; COM-006, COM-007, COM-008, COM-011 and COM-013 have been read from their entry and exit states.
- Each team has worked at least one contingency card tonight.
- Everyone knows whether they are on console or observing on 22 March, and what each role must hand in.

## If things run long

- Drop block E and give its 20 minutes to blocks C and D.
- If a contingency consumes a block, stop the card where it is and debrief for three minutes; the card need not be finished.
- `crs-com-06-closure` (before COM-013) is the fall-back start point if a block has to be skipped.
- The briefing block stays at full length.

## Traffic-light survey

Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). Report the counts and what changes because of them in the first minutes of the next class.

## After class

- The notice goes out at 20:45 (`notices/week09.en.md`, `notices/week09.fr.md`). Edit its one marked line first if the class did not get as far as planned.
- Homework: Decision log (Brightspace folder "W09 Decision log"; due Thursday 18 March, 23:59).
- Homework: Observation log (Brightspace folder "W09 Observation log"; due Thursday 18 March, 23:59).
- Homework: Required watching (about 4 minutes) and reading for week 10 (nothing to upload; due Thursday 18 March, 23:59).
- Hands-on time is 140 minutes tonight.
- Practice slots tonight, after class: both teams fly the start of the routine day once, with no failure, so that neither meets it for the first time in its simulation.
- The Wednesday and Thursday slots this week are optional extras, if confirmed.
