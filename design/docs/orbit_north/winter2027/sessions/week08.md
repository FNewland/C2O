# Week 8: LEOP walkthrough with both teams; known contingencies (1)

**Monday 8 March 2027, 17:30 to 20:30.** Outcomes: LO6, LO7, LOG2.

Hands-on time: 155 of 180 minutes (86 %). Student-led time without the instructor leading (presenting, reviewing, debating): 0 minutes. Together: 86 %.

## Before class

- Timetable: the class slot of kind `sim`, 17:30 to 20:30, `eosat1`, start point `crs-leop-01-first-pass`; other breakpoints `crs-leop-03-wings`, `crs-leop-04-sun-acq`, `crs-leop-02-second-pass`, `crs-leop-05-time-orbit`. Practice slots: Grey 20:35 to 21:45, Garnet 21:50 to 23:00.
- Failure scenarios ready: `ttc_no_tm_at_aos` (card CTG-019) and `eps_undervoltage` (card CTG-001).
- Printed LEOP cards in flight order and the two contingency cards.
- Feedback on the first-pass logs (class-level, two minutes).
- Class panel open: the slot's breakpoints are listed under Breakpoints of this slot (from the slot's Other breakpoints on the admin page).
- Required of students before class (19 minutes of video): `V-OPS-16`, `V-OPS-02`, `V-OPS-03`, `V-PLN-01`. Everything else in the section is optional.
- This week's section opened on the course site at 20:45 on Monday 1 March.

## Timetable

| Time | Min | Mode | What | The instructor | The students |
|---|---|---|---|---|---|
| 17:30–17:40 | 10 | talk | Report-back and plan | Freeze the simulator at 17:30. Traffic-light results. First-pass log feedback. Tonight: LEOP on real passes, one card or one tight pair of cards per contact, the teams alternating by block, then two known contingencies. Between passes the simulator runs at ten times real speed once the Flight Director calls "ready for AOS". Two alarms are expected in LEOP and are not faults: the battery temperature before the heaters are commissioned, and the GPS limits before LEOP-006. | Sit at your position. |
| 17:40–18:05 | 25 | hands-on | Block A: Garnet flies LEOP-001 | Class panel: Garnet on console; Load `crs-leop-01-first-pass` at 17:40. Contact 17:45 to 17:58. Coach only on request from the Flight Director. If time remains, read LEOP-002 from its entry and exit states in two minutes. | Garnet: first acquisition and the boot. Grey observes with timed comments. |
| 18:05–18:35 | 30 | hands-on | Block B: Grey flies LEOP-004 and LEOP-007 | Class panel: Grey on console; Load `crs-leop-03-wings` at 18:05. A sunlit contact, 18:10 to 18:23. | Grey: solar array verification and sequential power-on. Garnet observes. |
| 18:35–18:40 | 5 | survey | Traffic-light survey | As every week. | Answer. |
| 18:40–18:50 | 10 | break | Break | Class panel: Load `crs-leop-04-sun-acq`; freeze; Garnet on console. |  |
| 18:50–19:25 | 35 | hands-on | Block C: Garnet flies LEOP-005, then LEOP-006 and LEOP-003 | Resume at 18:50. First contact 18:55 to 19:09; ten times real speed in the gap on the Flight Director's call; second contact 19:20 to 19:31. | Garnet: monitor the Sun acquisition on the first contact; set the clock, check the orbit and declare the end of LEOP on the second. Grey observes, and notes how the team uses the gap between the passes. |
| 19:25–19:55 | 30 | hands-on | Contingency 1: Grey, no telemetry at pass start | Class panel: Grey on console; Load `crs-leop-02-second-pass` at 19:25, then start `ttc_no_tm_at_aos` from the instructor console. Say only that the pass has started (19:30). Leave the pass override off. When the team concludes that the switch to the redundant unit can only happen on board, at the command-loss timer, run the simulator at 1000 times real speed for about 90 seconds (24 hours) and freeze five minutes before the next acquisition of signal. | Grey works card CTG-019: is the fault on the ground or on the spacecraft? Then, on the redundant unit, the initial health check (LEOP-002). Garnet observes. |
| 19:55–20:20 | 25 | hands-on | Contingency 2: Garnet, under-voltage | Class panel: Garnet on console; Load `crs-leop-04-sun-acq` at 19:55 and start `eps_undervoltage` (it fires as the pass opens, at 20:00). Say nothing. Contact 20:00 to 20:14. | Garnet works card CTG-001: shed loads now, or confirm the cause first? Grey observes. |
| 20:20–20:30 | 10 | hands-on | Exports and homework | Homework: decision log (operations), observation log, the required videos for week 9. Release tonight's comments to each team in the class panel if you have read them. Practice tonight: Grey 20:35 to 21:45, Garnet 21:50 to 23:00. | My console log, print to PDF as ON27_W08_DL_Familyname_Givenname.pdf (the page shows the name). Observation log, print or PDF, as ON27_W08_OBS_Familyname_Givenname.pdf. Note the two decisions you will write up. |

## Class size: 10, 20 or 40

Operations positions. Two teams, seven positions each. At 10 students a team has five people: the Flight Director and FDIR / Systems hold one position each, and three people hold two (Power and Thermal with Propulsion, Flight Dynamics with Payload, TT&C alone if a sixth person is present); each observer watches two positions of the other team. At 20 students a team has ten: three positions have two operators (Flight Dynamics, TT&C, FDIR / Systems) and each observer has one position. At 40 students a team has twenty: about three operators per position (one holds the command key, one reads the telemetry aloud, one keeps the log; they rotate at each pass), and observers work in pairs with one log each.

| Block | 10 students | 20 students | 40 students |
|---|---|---|---|
| Block A | As the operations rule; a person with two positions keeps both displays open. | As the operations rule. | Operators of a position rotate key, reader and logger at each block. |
| Block B | As block A. | As block A. | As block A. |
| Block C | As block A. | As block A. | As block A; the gap between passes is used to rotate. |
| Contingency 1 | As block A. | As block A. | The position that leads the card keeps three operators; other positions send one person each to the Flight Director's table as a tiger team. |
| Contingency 2 | As block A. | As block A. | As contingency 1. |
| Exports and homework | As written. | As written. | As written. |

## Decisions the students make

Classes as in the learner-journey study: trivial (a default or a lookup), judgement (one role weighing a trade), collaborative (several roles needed at once).

| Decision | Class | Who | What keeps it from being a click-through |
|---|---|---|---|
| Go or no-go at each card | collaborative | the Flight Director with every position | Each position answers with the value it read. |
| Is the spacecraft healthy enough to power on the next load | collaborative | Power and Thermal, FDIR / Systems, Flight Director | The card gives limits; the telemetry is live and moves. |
| What to prepare in the gap between two passes | collaborative | the Flight Director with every position | The gap is 11 minutes of class time at most; a team that waits arrives at the next pass unprepared. |
| Ground or spacecraft (CTG-019) | collaborative | TT&C with the Flight Director and FDIR / Systems | No hint is given; the team must prove the ground station healthy before blaming the spacecraft. |
| Shed loads now or confirm the cause first (CTG-001) | judgement | Power and Thermal, on the Flight Director's decision | A real trade between time and information, on a pass of 14 minutes. |
| When to declare the end of LEOP | collaborative | the Flight Director with every position | Exit criteria read from the card and checked position by position. |
| Stepping through a card when nothing is wrong | trivial | the operators | It can become reading aloud. The operator states the expected value before sending each command, and the observer notes whether it matched. |

## Done by the end of class

- LEOP-001, LEOP-004, LEOP-007, LEOP-005, LEOP-006 and LEOP-003 have been flown once by one of the teams and observed by the other; LEOP-002 has been flown inside the first contingency.
- Each team has worked one contingency card.
- Everyone has printed a console log and an observation log.

## If things run long

- Block C behind schedule: load `crs-leop-05-time-orbit` (Sun acquired) and talk LEOP-005 through from the wall display.
- If only one contingency fits, run CTG-019 with a mixed crew: in the class panel set Flight Director and TT&C to Grey, the other positions to Garnet.
- Do not shorten the export block.

## Traffic-light survey

Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). Report the counts and what changes because of them in the first minutes of the next class.

## After class

- The notice goes out at 20:45 (`notices/week08.en.md`, `notices/week08.fr.md`). Edit its one marked line first if the class did not get as far as planned.
- Homework: Decision log (Brightspace folder "W08 Decision log"; due Thursday 11 March, 23:59).
- Homework: Observation log (Brightspace folder "W08 Observation log"; due Thursday 11 March, 23:59).
- Homework: Required watching for week 9 (about 20 minutes) (nothing to upload; due Thursday 11 March, 23:59).
- Practice slots tonight, after class: Grey from the first pass, Garnet from the second pass. The Wednesday and Thursday slots are optional extras, if confirmed.
- A scenario is started from the instructor console after the start point is loaded (the timetable cannot arm one per block).
