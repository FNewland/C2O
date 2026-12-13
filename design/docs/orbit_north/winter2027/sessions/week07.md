# Week 7: Operations training starts: the mission, the tools, roles assigned, the first pass

**Monday 1 March 2027, 17:30 to 20:30.** Outcomes: LO6, LO7.

Hands-on time: 120 of 180 minutes (67 %). Student-led time without the instructor leading (presenting, reviewing, debating): 0 minutes. Together: 67 %.

## Before class

- Timetable: the class slot of kind `sim`, 17:30 to 20:30, configuration `eosat1`, start point `crs-com-07-commissioned`, other breakpoint `crs-leop-01-first-pass`; then the two practice slots (Grey 20:35 to 21:45, Garnet 21:50 to 23:00). Check at 17:00 that the simulator is up.
- Teams Garnet and Grey and the positions decided from the PDR subteams and the reflections; entered on the admin page (Roles) as a prepared set, applied at 18:35. The class panel open on the instructor's laptop (mission control's seat page, or the instructor console's Crew view).
- Voice loop tested. Wall display on the room screen.
- Printed: LEOP-001 card, first-pass log template, the positions sheet.
- PDR results summary (three strengths, three things operations will test).
- Required of students before class (23 minutes of video): `V-OPS-14`, `V-OPS-15`, `V-OPS-01`, `V-CON-06`. Everything else in the section is optional.
- This week's section opened on the course site at 20:45 on Monday 22 February.

## Timetable

| Time | Min | Mode | What | The instructor | The students |
|---|---|---|---|---|---|
| 17:30–18:00 | 30 | talk | Report-back, PDR summary, the mission we fly | Freeze the simulator at 17:30. Traffic-light results and the PDR summary (10 minutes). Then EOSAT-1 and how it relates to the class design (what is the same, what differs and why); the phases LEOP, commissioning and routine; what a pass is and why nothing can be sent or seen outside one; why operators follow cards. | Note one decision from your design that you expect to meet again in operations. |
| 18:00–18:35 | 35 | hands-on | Tool hunt | Load `crs-com-07-commissioned` and switch the pass override on; say that this is a training aid for the hunt and that every later pass is real. Hand out the list of eight things to find (a telemetry value, an alarm limit, the next pass time, the command stack, a procedure card, the wall, the logbook, the voice loop). Circulate. | In pairs, signed in to the tools: find each item in mission control, the planner or the wall, and write where it is. The planner and the wall show the next two real contacts. Swap who drives halfway. |
| 18:35–18:50 | 15 | hands-on | Teams, positions, observers | Apply the prepared set on the admin page (Roles). Each position has one or more operators and, from the other team, one or more observers. In the class panel, Who may send at each position: One command key (default) or Every operator. Voice check by position. | Sit with your team at your position. Mission control's top bar shows your team, position and role. Operators agree who takes the command key (Take the command key; the others Ask for the key), who reads and who logs. Observers open Comment. Say your position on the loop. |
| 18:50–18:55 | 5 | survey | Traffic-light survey | As every week. | Answer. |
| 18:55–19:05 | 10 | break | Break | Class panel: Breakpoints of this slot, Load `crs-leop-01-first-pass` (the pass override goes off with it); freeze. |  |
| 19:05–19:20 | 15 | talk | LEOP-001, read through | The simulator stays frozen, five minutes before acquisition of signal. Read the card aloud with the class: entry state, each step, the expected telemetry, the exit state. Practise one go/no-go poll with the Garnet Flight Director. | Follow on the card; mark the steps that belong to your position. |
| 19:20–19:40 | 20 | hands-on | First pass: Garnet on console | Class panel: Garnet on console (all positions). Resume at real speed at 19:20. Acquisition of signal comes at 19:25 and the pass ends at 19:38, finished or not. Coach on the loop only when the team is stuck for more than a minute. No failures tonight. | Garnet flies LEOP-001: TT&C sends the connection test and the beacon housekeeping request; FDIR / Systems confirms the boot loader and commands the boot on the Flight Director's go; TT&C enables housekeeping. Power and Thermal reads the battery, Flight Dynamics the tumble rates; Payload and Propulsion find their parameters and report them in the poll. Grey observes at the matching position: Comment, one of the five tags (P procedure, C communication, D decision, T teamwork, A anomaly), what happened, what the operator did, the effect, Save comment. |
| 19:40–19:55 | 15 | hands-on | Notes and comments | Once the Flight Director calls it, run at ten times real speed so the wall shows how long the wait for the next contact is. Then freeze. | Garnet: notes for the first-pass log while the pass is fresh. Grey: finish the timed comments. |
| 19:55–20:15 | 20 | hands-on | First pass: Grey on console | Reload `crs-leop-01-first-pass` at 19:55 from the class panel; switch to Grey on console; real speed. Acquisition of signal at 20:00, end of pass at 20:13. | Grey flies LEOP-001. Garnet observes and comments. |
| 20:15–20:30 | 15 | hands-on | First-pass log and homework | Homework: the first-pass log, due Thursday 4 March 23:59; the required videos for week 8. Tonight the simulator stays up for practice: Grey 20:35 to 21:45, Garnet 21:50 to 23:00, from the first pass and, if wanted, the second. | Finish the notes for your first-pass log. Operators: My console log in the top bar, print to PDF for your notes. Observers: Observation log, print or PDF, in the comment panel. |

## Class size: 10, 20 or 40

Operations positions. Two teams, seven positions each. At 10 students a team has five people: the Flight Director and FDIR / Systems hold one position each, and three people hold two (Power and Thermal with Propulsion, Flight Dynamics with Payload, TT&C alone if a sixth person is present); each observer watches two positions of the other team. At 20 students a team has ten: three positions have two operators (Flight Dynamics, TT&C, FDIR / Systems) and each observer has one position. At 40 students a team has twenty: about three operators per position (one holds the command key, one reads the telemetry aloud, one keeps the log; they rotate at each pass), and observers work in pairs with one log each.

| Block | 10 students | 20 students | 40 students |
|---|---|---|---|
| Tool hunt | Pairs; five pairs. | Pairs; ten pairs. | Groups of three on two screens; a second helper circulates. |
| Teams, positions, observers | Five per team, three people with two positions; observers watch two positions. | Ten per team, three positions doubled. | Twenty per team, about three operators per position; agree key, reader and logger. |
| First pass: Garnet on console | As the operations rule. | As the operations rule. | As the operations rule; the reader calls each value aloud so that all three follow. |
| Notes and comments | As written. | As written. | As written. |
| First pass: Grey on console | As for Garnet. | As for Garnet. | As for Garnet. |
| First-pass log and homework | As written. | As written. | As written. |

## Decisions the students make

Classes as in the learner-journey study: trivial (a default or a lookup), judgement (one role weighing a trade), collaborative (several roles needed at once).

| Decision | Class | Who | What keeps it from being a click-through |
|---|---|---|---|
| Go or no-go for the pass | collaborative | the Flight Director with every position | Each position answers from its own display, with the value it is looking at. |
| When to send the boot command | judgement | TT&C and FDIR / Systems, on the Flight Director's go | The card gives the condition; the operators must judge that it is met from live telemetry, inside a pass of 13 minutes. |
| Who commands, who reads, who logs at a shared position | collaborative | the operators of each position | Agreed before the pass and noted in the first-pass log. |
| What is worth a timed comment | judgement | each observer | The observer writes what happened and its effect, with the time. |
| Finding things in the tools | trivial | pairs | Clicking around by design; it is orientation. |

## Done by the end of class

- Everyone knows their team, position, and who observes whom.
- Both teams have flown LEOP-001 once on a real pass and observed it once.
- Everyone has notes for the first-pass log and has printed a console log or an observation log.

## If things run long

- Cut the mission talk to 12 minutes; the videos cover the rest.
- If Garnet's pass ends with the card unfinished, say so and move on: the pass ending is part of what tonight teaches. Grey still flies the full pass.
- If the simulator fails to start, run the tool hunt against recorded telemetry and move the first pass to the start of week 8; the first-pass log is then due with week 8's homework.

## Traffic-light survey

Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). Report the counts and what changes because of them in the first minutes of the next class.

## After class

- The notice goes out at 20:45 (`notices/week07.en.md`, `notices/week07.fr.md`). Edit its one marked line first if the class did not get as far as planned.
- Homework: First-pass log (Brightspace folder "W07 First-pass log"; due Thursday 4 March, 23:59).
- Homework: Required watching for week 8 (about 19 minutes) (nothing to upload; due Thursday 4 March, 23:59).
- The portfolio briefs open with this week's material.
- Observers' comments stay private to the observer and the instructor until the instructor uses Release to Garnet (or Grey) in the class panel after the session.
- What the first pass shows without being told: nothing comes down before acquisition of signal; the first command keys the transmitter; the pass ends whether the card is finished or not.
- The registry agent loads the slot's start point once and the simulator then runs, so the freeze at 17:30 and the reloads are done by hand from the class panel (runbook, Simulator evenings).
