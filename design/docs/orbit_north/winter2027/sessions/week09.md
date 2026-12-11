# Week 9: Commissioning walkthrough with both teams; known contingencies (2)

**Monday 15 March 2027, 17:30 to 20:30.** Outcomes: LO6, LO7, LOG2.

Hands-on time: 155 of 180 minutes (86 %). Student-led time without the instructor leading (presenting, reviewing, debating): 0 minutes. Together: 86 %.

## Before class

- Timetable slot of kind `sim`, 17:30 to 20:30, `eosat1`, breakpoint `card-COM-001`; breakpoints `card-COM-004`, `card-COM-005`, `card-COM-009` and `card-COM-012` in the library.
- Failure scenarios ready: `rw_bearing` (card CTG-007), `fpa_overtemp` (card CTG-004). A telecommand rejection is produced by hand for CTG-030.
- Printed commissioning cards in flight order and the three contingency cards.
- Clocks changed on 14 March: check the timetable slot shows 17:30 local.
- Students have watched: `NEW-CONSOLE-*`, `V-OPS-04`, `V-OPS-05`, `V-OPS-06`, `V-OPS-07`, `V-OPS-08`, `V-OPS-09`, `V-OPS-10`, `V-OPS-11`.
- This week's section opened on the course site at 20:45 on Monday 8 March.

## Timetable

| Time | Min | Mode | What | The instructor | The students |
|---|---|---|---|---|---|
| 17:30–17:40 | 10 | talk | Report-back and plan | Traffic-light results. Tonight: commissioning. Five cards are flown, the others are read from their entry and exit states. Grey starts on console. | Sit at your position. |
| 17:40–18:10 | 30 | hands-on | Block A: Grey flies COM-001 | Start from `card-COM-001`. At the end, read COM-002 from its entry and exit states in three minutes. | Grey: the power subsystem checkout. Garnet observes with timed comments. |
| 18:10–18:40 | 30 | hands-on | Block B: Garnet flies COM-004 | Load `card-COM-004`. Read COM-003 afterwards. | Garnet: the actuator checkout. Grey observes. |
| 18:40–18:45 | 5 | survey | Traffic-light survey | As every week. | Answer. |
| 18:45–18:55 | 10 | break | Break | Load `card-COM-005`; arm `rw_bearing`. |  |
| 18:55–19:25 | 30 | hands-on | Block C: Grey flies COM-005, with a wheel anomaly | Inject `rw_bearing` during the mode transitions. Say nothing. | Grey: the mode transitions, then card CTG-007 when the wheel misbehaves. Garnet observes. |
| 19:25–19:55 | 30 | hands-on | Block D: Garnet flies COM-009 and COM-010, with an over-temperature | Load `card-COM-009`. Inject `fpa_overtemp` after the cooler is on. | Garnet: payload power-on and cooler activation, then card CTG-004. Grey observes. |
| 19:55–20:15 | 20 | hands-on | Block E: mixed crew flies COM-012 | Load `card-COM-012`. Reject one telecommand by hand. Flight Director, TT&C and Payload from Grey; the other positions from Garnet. | First light, with card CTG-030 when the command is rejected. Those not on console observe. |
| 20:15–20:30 | 15 | hands-on | Simulation briefing, export and homework | On 22 March Garnet is on console for the whole session and Grey observes; on 5 April they swap. No class on 29 March. Hand out the simulation brief and the observer critique brief. Homework: decision log, observation log, the commissioning videos and the simulation briefing video. | Export the console log and the observer comments. |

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

- COM-001, COM-004, COM-005, COM-009, COM-010 and COM-012 have been flown; the other commissioning cards have been read from their entry and exit states.
- Each team has worked at least one contingency card tonight.
- Everyone knows whether they are on console or observing on 22 March, and what each role must hand in.

## If things run long

- Drop block E and give its 20 minutes to blocks C and D.
- If a contingency consumes a block, stop the card where it is and debrief for three minutes; the card need not be finished.
- The briefing block stays at full length.

## Traffic-light survey

Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). Report the counts and what changes because of them in the first minutes of the next class.

## After class

- The notice goes out at 20:45 (`notices/week09.en.md`, `notices/week09.fr.md`). Edit its one marked line first if the class did not get as far as planned.
- Homework: Decision log (Brightspace folder "W09 Decision log"; due Thursday 18 March, 23:59).
- Homework: Observation log (Brightspace folder "W09 Observation log"; due Thursday 18 March, 23:59).
- Homework: Console videos: commissioning and first light, and the simulation briefing (nothing to upload; due Thursday 18 March, 23:59).
- Optional practice slots this week: Grey on Wednesday, Garnet on Thursday (if confirmed).
