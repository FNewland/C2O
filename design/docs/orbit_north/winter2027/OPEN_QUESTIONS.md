# Questions for the owner

Decisions only Franz can make. The first table records what he decided on 11 December 2026 and where it is applied. The second lists what is still open, each with the choice the pack makes meanwhile, so that nothing is blocked.

## Decided on 11 December 2026

| # | Question | Decision | Where it is applied |
|---|---|---|---|
| Q1 | The mission, and the need brief for week 1 | One class, one mission. The class chooses the need in week 1 from a sheet of candidates, with a process for the room and a record in the tool and the decision log. | `templates/mission_need_examples.*.md`, `sessions/week01.md`, week 1 notice |
| Q2 | Portfolio deadline | Thursday 22 April 23:59. | `PORTFOLIO_DUE` in `tools/build_schedule.py` |
| Q3 | Weights | A1 2/2, A2 8/8, A3 15/10, A4 25/25, A5 5/3, A6 15/15, A7 10/10, A8 10/7, A9 10/20 (GNG 3100 / SYS 5186). Rubric row 1.3 sits inside A4. | `assessments_block()` in `tools/build_schedule.py`, `tools/course_data.py`, `ASSESSMENT_WEIGHTS.md` |
| Q4 | What each team flies in weeks 10 and 11 | A routine operations day, the same for both teams, with a different contingency each week. The choice of contingency is private. | weeks 10 and 11 in `tools/build_schedule.py` and `tools/sessions_data.py`; runbook |
| Q5 | MCR logistics | Individual, 5 slides, 1 minute. The instructor builds the deck. Thirty minutes in class, for about 15 students. | `sessions/week02.md`, `templates/mcr_brief.*.md` |
| Q6 (part) | Simulator after class | On simulator days the simulator stays up until 23:00: class, then two team practice slots; off at 23:10. | `practice()` in `tools/build_schedule.py` |
| Q7 | PDR dates | Merged deck Monday 22 February 12:00; report Thursday 25 February 23:59; no guest reviewer planned. | week 6 in `tools/build_schedule.py` |
| Q8 | Roles in the room | Students hold every role, Team leader included. | `sessions/week02.md` |
| Q9 | Regulation (outcome LO 3) | Worked in weeks 3 and 4 as tasks in the tool; each obligation becomes a requirement with its verification; assessed in the PDR. | `sessions/week03.md`, `week04.md`, `templates/pdr_brief.*.md` |
| Q10 | Late and missed work | No policy text in the syllabus. | syllabus |
| Q11 | Traffic-light survey | Pace, clarity, tools; paper or Brightspace. | session plans |
| Q12 | Observer critique reports | Individual; passed to the observed team on Friday 9 April, with names. | `templates/observer_critique.*.md`, runbook |
| Q14 | Contact address | As in the syllabus and the set-up guide. | syllabus, `templates/setup_guide.*.md` |
| Q15 | Graduate students | Spread across subteams and positions. GNG 3100 is expected at programme level 3, SYS 5186 at level 4; every assessment says what is the same and what SYS 5186 adds. | `tools/course_data.py` (`DIFFERS`), syllabus, every brief |
| Q16 | Simulator handling | Frozen for the break; real speed around each pass and ten times real speed between passes on the Flight Director's call. | `tools/sessions_data.py` |
| Q17 | Team names in French | Grenat and Gris. | notices and templates |
| Q18 | A second pair of hands | Planned for one instructor; a second marker is needed only for the MCR above 20 students (Q28). | session plans |
| Q19 | Brightspace | One space; file prefix `ON27`. | `tools/build_schedule.py` |
| Q20 | The November files | Kept. | `design/docs/orbit_north/` |
| Q21 | Which weeks carry a decision log | Weeks 1 to 5, 8 and 9, and the simulation week in which the student's team is on console. | `tools/build_schedule.py` |
| | Homework and notices | Homework due Thursdays at 23:59. Notices keep three parts: the class, the homework and its deadline, next week. | `tools/build_notices.py` |
| | Video load | At most 30 minutes of required video a week, or a book chapter in its place; the rest is optional. | `REQUIRED` in `tools/course_data.py` |
| | Class size | 10 to 40; every session plan says how each hands-on block runs at 10, 20 and 40. | `SCALE` in `tools/sessions_data.py`; runbook |
| | Other defaults accepted | Lecture decks are not posted on Moodle. Design margin 10 %. Logbooks kept to 14 May 2027. Guided mode on. | `DECIDED` in `tools/course_data.py`; runbook |

## Still open

| # | Question | What the pack does meanwhile | Where to change it |
|---|---|---|---|
| Q6 | **Optional slots outside Mondays.** Design open labs on Wednesdays (weeks 3 to 5 and reading week) and the Wednesday and Thursday simulator practice slots (weeks 8, 9, and Grey before week 11): which, when? | Listed with `proposed: true`; they are imported as drafts and nothing starts until *Draft* is unticked. | `open_lab(...)` in `tools/build_schedule.py` |
| Q13 | **Rooms.** Where do the Monday sessions and the simulations take place? The syllabus text on recording still mentions the Cyberrange and cameras. | Room to be confirmed in Brightspace; recording notice kept as it was. | syllabus |
| Q22 | **COM-009 in week 9.** On real passes the unpowered detector reads about −15 °C, outside the range printed on the card. Widen the card's range, or keep the disagreement as a moment for the observers? | The card is unchanged; the session plan asks you to decide before class whether to tell Garnet. | `sim/configs/eosat1/procedures/commissioning/`, `sessions/week09.md` |
| Q23 | **Shares inside A4.** With row 1.3 added, the 20 % of the presentation and report is split 3 % on each of rows 1.2, 1.3, 3.1, 3.2, 2.4 and 4.4 and 2 % on row 3.4 (risk); the reflection keeps 5 % on row 6.2. | As stated. | `RUBRIC_ROWS` in `tools/course_data.py` |
| Q24 | **What SYS 5186 adds, assessment by assessment.** The additions were written for this revision from outcomes LO G1 to G4: two points on the MCR slides, one decision a week argued with a number, a signed interface section and a one-page trade evaluation at the PDR, a named part to lead in the simulation, section 7 of the critique, the "Next time" part of the mission review, and the portfolio's own brief. | As written; the table is in the syllabus and on every brief. | `DIFFERS` in `tools/course_data.py` |
| Q25 | **The required videos, week by week.** The choice of which videos are required was made for this revision, and the lengths of the 55 older videos are estimates from their narration (75 words a minute). | As listed in `RELEASE_CALENDAR.md`; totals are 16, 24, 16, 22, 22, 26, 25, 19, 20, 5, 0 and 5 minutes for weeks 1 to 12. | `REQUIRED` in `tools/course_data.py`; `length_min` in each storyboard |
| Q26 | **Videos that arrive after their topic.** The video order (`video/course_order.yaml`) places the licensing video and the verification video in week 6, while regulation and verification are now worked in weeks 2 to 4; the LEOP card videos sit in week 9, after LEOP is flown; the commissioning videos sit in week 10. Move them earlier? | Left where the video order has them. The task help and the textbook chapters cover the topics in class; the videos serve as revision. | `video/course_order.yaml`, then `videos_before` in `tools/build_schedule.py` |
| Q27 | **The simulation-day video (`V-CRS-04`).** Its storyboard gives the timeline of the evening and how it is marked, and says nothing about the routine day, the real passes or the practice slots. Revise it? | Required for week 10 as it is, with chapter 16 of Book 2 and the simulation brief, which describe the routine day. | `video/storyboards/V-CRS-04.yaml` |
| Q28 | **MCR above 20 students.** Two rooms with a second marker, or 40 minutes in one room (10 minutes taken from the Customer block)? | One room; the class-size table of week 2 gives both. | `SCALE[2]` in `tools/sessions_data.py` |
| Q29 | **Practice between weeks 10 and 11.** The Easter week gives Grey more time with the routine day. Offer Garnet the optional slots of 17 and 18 March as well, or accept the difference? | Both teams have the same after-class slot on the routine day in week 9; the other slots stay drafts (Q6). | `tools/build_schedule.py` |
| Q30 | **Week 7 tool hunt with the pass override on.** Acceptable as an announced training aid, or run the hunt on recorded telemetry? | Override on for the hunt only, announced; every pass flown is real. | `sessions/week07.md` |
| Q31 | **Week 8, first contingency.** Keep CTG-019 with the jump through the 24-hour command-loss timer, or choose a known contingency that is recoverable inside one pass? | CTG-019 with the jump. | `sessions/week08.md` |
| Q32 | **The candidate needs.** Eight candidates were written for this revision; candidate A is close to the worked example of the two textbooks. Change the list? | As written, with a note on the sheet about candidate A. | `templates/mission_need_examples.*.md` |
| Q33 | **The Learning Facts label.** Row 1.3 is marked "not on the label" in `design/configs/outcomes/orbit_north_outcomes.yaml`, and that file still holds the November assessments. Add row 1.3 to the SYS 5186 label, and move the file to the winter scheme? | The file is unchanged; the winter rows and shares are in `schedule.yaml` and the Moodle pages read them from there. | `design/configs/outcomes/orbit_north_outcomes.yaml` |
