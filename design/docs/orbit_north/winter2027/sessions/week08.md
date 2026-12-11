# Week 8: LEOP walkthrough with both teams; known contingencies (1)

**Monday 8 March 2027, 17:30 to 20:30.** Outcomes: LO6, LO7, LOG2.

Hands-on time: 155 of 180 minutes (86 %). Student-led time without the instructor leading (presenting, reviewing, debating): 0 minutes. Together: 86 %.

## Before class

- Timetable slot of kind `sim`, 17:30 to 20:30, `eosat1`, breakpoint `card-LEOP-001`; breakpoints `card-LEOP-004` and `card-LEOP-005` in the library.
- Failure scenarios ready: `ttc_no_tm_at_aos` (card CTG-019) and `eps_undervoltage` (card CTG-001).
- Printed LEOP cards in flight order and the two contingency cards.
- Feedback on the first-pass logs (class-level, two minutes).
- Students have watched: `NEW-OPS-TEAMS`, `V-OPS-02`, `V-OPS-03`, `V-PLN-01`, `V-CON-04`.
- This week's section opened on the course site at 20:45 on Monday 1 March.

## Timetable

| Time | Min | Mode | What | The instructor | The students |
|---|---|---|---|---|---|
| 17:30–17:40 | 10 | talk | Report-back and plan | Traffic-light results. First-pass log feedback. Tonight: all of LEOP in flight order, the teams alternating by block, then two known contingencies. | Sit at your position. |
| 17:40–18:10 | 30 | hands-on | Block A: Garnet flies LEOP-001 and LEOP-002 | Start from `card-LEOP-001`. Coach only on request from the Flight Director. | Garnet: first acquisition and the initial health check. Grey observes with timed comments. |
| 18:10–18:40 | 30 | hands-on | Block B: Grey flies LEOP-004 and LEOP-007 | Load `card-LEOP-004`. | Grey: solar array verification and sequential power-on. Garnet observes. |
| 18:40–18:45 | 5 | survey | Traffic-light survey | As every week. | Answer. |
| 18:45–18:55 | 10 | break | Break | Load `card-LEOP-005`. |  |
| 18:55–19:30 | 35 | hands-on | Block C: Garnet flies LEOP-005, LEOP-006 and LEOP-003 | Speed the simulator through the quiet stretches of Sun acquisition if the instructor controls allow it. | Garnet: monitor the Sun acquisition, set the clock, check the orbit and declare the end of LEOP. Grey observes. |
| 19:30–19:55 | 25 | hands-on | Contingency 1: Grey, no telemetry at pass start | Load `card-LEOP-002` with `ttc_no_tm_at_aos`. Say only that the pass has started. | Grey works card CTG-019: is the fault on the ground or on the spacecraft? Garnet observes. |
| 19:55–20:20 | 25 | hands-on | Contingency 2: Garnet, under-voltage | Inject `eps_undervoltage` after LEOP-007. Say nothing. | Garnet works card CTG-001: confirm the cause before shedding loads. Grey observes. |
| 20:20–20:30 | 10 | hands-on | Export and homework | Homework: decision log (operations), observation log, the console video for your position and the LEOP card videos. | Export the console log and the observer comments. Note the two decisions you will write up. |

## Decisions the students make

Classes as in the learner-journey study: trivial (a default or a lookup), judgement (one role weighing a trade), collaborative (several roles needed at once).

| Decision | Class | Who | What keeps it from being a click-through |
|---|---|---|---|
| Go or no-go at each card | collaborative | the Flight Director with every position | Each position answers with the value it read. |
| Is the spacecraft healthy enough to power on the next load | collaborative | Power and Thermal, FDIR / Systems, Flight Director | The card gives limits; the telemetry is live and moves. |
| Ground or spacecraft (CTG-019) | collaborative | TT&C with the Flight Director and FDIR / Systems | No hint is given; the team must rule out causes in order. |
| Shed loads now or confirm the cause first (CTG-001) | judgement | Power and Thermal, on the Flight Director's decision | A real trade between time and information. |
| When to declare the end of LEOP | collaborative | the Flight Director with every position | Exit criteria read from the card and checked position by position. |
| Stepping through a card when nothing is wrong | trivial | the operators | It can become reading aloud. The operator states the expected value before sending each command, and the observer notes whether it matched. |

## Done by the end of class

- Every LEOP card has been flown once by one of the teams and observed by the other.
- Each team has worked one contingency card.
- Everyone has exported a console log or observer comments.

## If things run long

- Block C: jump to `card-LEOP-006` and talk through LEOP-005 from the wall display.
- If only one contingency fits, run CTG-019 with a mixed crew (Flight Director and TT&C from Grey, the other positions from Garnet).
- Do not shorten the export block.

## Traffic-light survey

Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). Report the counts and what changes because of them in the first minutes of the next class.

## After class

- The notice goes out at 20:45 (`notices/week08.en.md`, `notices/week08.fr.md`). Edit its one marked line first if the class did not get as far as planned.
- Homework: Decision log (Brightspace folder "W08 Decision log"; due Thursday 11 March, 23:59).
- Homework: Observation log (Brightspace folder "W08 Observation log"; due Thursday 11 March, 23:59).
- Homework: The console video for your position, and the LEOP card videos (nothing to upload; due Thursday 11 March, 23:59).
- Optional practice slots this week: Garnet on Wednesday, Grey on Thursday (if confirmed).
