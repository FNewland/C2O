# Week 11: Simulation 2: a routine operations day; team Grey on console, team Garnet observing

**Monday 5 April 2027, 17:30 to 20:30.** Outcomes: LO6, LO7, LOG2, LOG3.

Hands-on time: 130 of 180 minutes (72 %). Student-led time without the instructor leading (presenting, reviewing, debating): 20 minutes. Together: 83 %.

## Before class

- Timetable: the class slot of kind `sim`, On console Grey, Observing Garnet, 17:30 to 20:30, `eosat1`, start point `crs-rout-01-day-start`; other breakpoints `crs-rout-02-midday` and `crs-rout-03-afternoon`. Practice slots: Garnet 20:35 to 21:45 from the day start, Grey 21:50 to 23:00 from its own end state of the class. Check at 17:00.
- Before class, from the private pick list (it is not in this repository): which scenario to start, and when. The slot's scenario field on the admin page stays empty; start the scenario from the instructor console after the reload at 17:45.
- The class panel shows Grey on console at every position and each Garnet member as observer of the matching position.
- Rubric sheets, one per position. Voice loop tested.
- Printed for the room: NOM-001, NOM-002, NOM-003, NOM-004, NOM-007, NOM-009, NOM-011, NOM-012, NOM-013, and every contingency and emergency card, so that the printed set says nothing about the evening.
- Class panel open for Pause for the break and the observers' comments as they arrive.
- Required of students before class (0 minutes of video): no video; reading: Book 2, Spacecraft Mission Operations, chapter 17 (Handling Anomalies), sections 17.4 to 17.7. This chapter takes the place of a video this week.. Everything else in the section is optional.
- This week's section opened on the course site at 20:45 on Monday 22 March.

## Timetable

| Time | Min | Mode | What | The instructor | The students |
|---|---|---|---|---|---|
| 17:30–17:45 | 15 | talk | Report-back, briefing, desks | Freeze the simulator at 17:30. Traffic-light results. Briefing in five minutes: A routine day of operations from the first contact of the morning: pass start-up, a downlink, an imaging session, an orbit-maintenance arc with the iodine thruster, the post-burn checks and a handover. Expect the unexpected: the instructor plays the station network and the mission manager. The session runs to 20:05. The first command of a pass keys the transmitter, so a command sent before the pass start-up is refused and nothing says so. | Grey: check the top bar (team, position, operator), agree the command key per position, voice check, the Flight Director runs the first poll. Garnet: the top bar says observer; open Comment. |
| 17:45–19:05 | 80 | hands-on | On console, part 1 | Reload `crs-rout-01-day-start` at 17:45 (ten minutes before the first contact), then start the evening's scenario from the instructor console. Real speed from five minutes before each contact to five minutes after; ten times real speed in the gaps, on the Flight Director's call; real speed while an anomaly is open. Nothing is injected in the first 25 minutes. Mark the rubric by position. Answer as the station network or the mission manager only. | Grey flies the first three contacts of the day (about 17:50, 18:20 and 18:40): pass start-up and health check, the housekeeping store, an image downlink at the high rate; the imaging session; the upload of the orbit-maintenance arc. Garnet observes and writes timed comments with a tag (P, C, D, T, A), noting the first sign of anything unexpected, when the team named it and when it acted. |
| 19:05–19:15 | 10 | break | Break | Class panel: Pause for the break (commands are refused, the simulator is frozen, nobody loses their desk); Resume after the break at the end. | Operators leave the consoles; no discussion between the teams. |
| 19:15–20:05 | 50 | hands-on | On console, part 2 | Continue with the next two contacts (about 19:18 and 19:40). Nothing new is injected after 19:45. At 20:00 ask the Flight Director for the handover note. | Grey watches the arc, runs the post-burn checks and the second downlink, and closes with a handover note for the next shift at 20:05 (NOM-012). Garnet observes. |
| 20:05–20:25 | 20 | student-led | Hot debrief | Freeze. Chair. Operators speak first (what we saw, what we did, what we would do again). Then one observer per position, one minute each: one thing done well, one to change. Say what was injected tonight, and nothing about the other evening. Then, in the class panel, Release to Grey for the comments, so the operators read them under Observer comments. | Speak for your position. Listeners add nothing that has already been said. |
| 20:25–20:30 | 5 | survey | Traffic-light survey, export, homework | Grey: decision log from the live session (My console log, printed to PDF, ON27_W11_DL_…). Garnet: the observer critique report with the observation log attached (Observation log, print or PDF, ON27_W11_OBS_…). Both due Thursday 23:59. For 12 April each team prepares a 15-minute mission review; slides in Brightspace by Monday 12 April 12:00. | Answer the survey. Print your log to PDF before you leave. |

## Class size: 10, 20 or 40

Operations positions. Two teams, seven positions each. At 10 students a team has five people: the Flight Director and FDIR / Systems hold one position each, and three people hold two (Power and Thermal with Propulsion, Flight Dynamics with Payload, TT&C alone if a sixth person is present); each observer watches two positions of the other team. At 20 students a team has ten: three positions have two operators (Flight Dynamics, TT&C, FDIR / Systems) and each observer has one position. At 40 students a team has twenty: about three operators per position (one holds the command key, one reads the telemetry aloud, one keeps the log; they rotate at each pass), and observers work in pairs with one log each.

| Block | 10 students | 20 students | 40 students |
|---|---|---|---|
| On console, part 1 | Five operators, three with two positions; five observers with two positions each. The Flight Director holds no second position. | Ten operators; ten observers, one per operator where possible. | Twenty operators, about three per position with key, reader and logger; twenty observers in pairs, one log each. The mark is by position. |
| On console, part 2 | As part 1. | As part 1. | As part 1; operators of a position may change who holds the key at the break only. |

## Decisions the students make

Classes as in the learner-journey study: trivial (a default or a lookup), judgement (one role weighing a trade), collaborative (several roles needed at once).

| Decision | Class | Who | What keeps it from being a click-through |
|---|---|---|---|
| Go or no-go at every pass and card | collaborative | the Flight Director with every position | Each position answers with a value. |
| How to spend each gap between passes | collaborative | the Flight Director with every position | The day has more work than contact time: what is prepared in a gap decides what fits in the next pass. |
| What is wrong, and how sure are we | collaborative | the position that sees it first, FDIR / Systems, the Flight Director | Nothing is announced; symptoms appear in telemetry. |
| Act now or gather more information | judgement | the Flight Director | Waiting has a cost and so does acting on the wrong cause. |
| Which card applies | judgement | the lead position | Some symptoms fit two cards. |
| Keep the plan of the day or change it | collaborative | the Flight Director with the positions concerned | The imaging session and the arc compete for power, pointing and contact time; a replan is announced with a time. |
| What to hand over | collaborative | the Flight Director with every position | The handover note must let another team continue without asking questions. |
| What to say in the critique | judgement | each observer | The report needs evidence with times, and a recommendation the operators could act on. |

## Done by the end of class

- Team Grey has flown the routine day to the handover note.
- Every member of team Garnet has an observation log with timed comments.
- The hot debrief has been held.
- Console logs and observation logs are printed to PDF.

## If things run long

- The debrief is protected: stop the simulation at 20:05 whatever its state.
- A team badly behind at the break starts part 2 from `crs-rout-02-midday` (the first two contacts done) or `crs-rout-03-afternoon` (the arc flown). A reload clears what was injected: restart the scenario after the reload if the team had not yet worked it.
- If the simulator fails, reload the newest automatic snapshot or the nearest course breakpoint and tell both teams the time lost; do not extend the evening.
- If the team is overwhelmed, hold what is next; if it clears its contingency before the break, use a reserve from the private pick list.

## Traffic-light survey

Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). Report the counts and what changes because of them in the first minutes of the next class.

## After class

- The notice goes out at 20:45 (`notices/week11.en.md`, `notices/week11.fr.md`). Edit its one marked line first if the class did not get as far as planned.
- Homework: Decision log from the live session (team Grey) (Brightspace folder "W11 Decision log"; due Thursday 8 April, 23:59).
- Homework: Observer critique report (team Garnet) (Brightspace folder "W11 Observer critique"; due Thursday 8 April, 23:59).
- Homework: Prepare the 15-minute team mission review for 12 April (Brightspace folder "W12 Mission review"; due Monday 12 April, 12:00).
- Homework: Required watching for week 12 (about 3 minutes) (nothing to upload; due Thursday 8 April, 23:59).
- Hands-on time is 130 minutes for both teams: Grey on console, Garnet in the observer view.
- For 12 April each team prepares a 15-minute mission review; slides in Brightspace by Monday 12 April 12:00.
- Which contingency runs tonight is the instructor's choice and is kept on the server. It is not written in the schedule, in this plan or in the notice, and the debrief speaks of tonight's only.
- Practice after class: Garnet 20:35 to 21:45 from the start of the day, with no failure; Grey 21:50 to 23:00 from its own end state (choose the saved state of the class slot on the admin page; the import does not carry it yet).
