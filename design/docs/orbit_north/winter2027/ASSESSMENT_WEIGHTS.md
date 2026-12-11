# Assessment weights proposed for winter 2027

For the owner's decision. The November 2026 scheme (A1 to A9 in `design/configs/outcomes/orbit_north_outcomes.yaml` and `design/moodle/course/assessments.yaml`) is kept: the same nine assessments, the same identifiers, adapted to the sequence in the brief of 11 December. Nothing below is in force until approved; the syllabus, the briefs and `schedule.yaml` take their figures from the `assessments` block of `tools/build_schedule.py`, so one edit there and a rebuild changes them everywhere.

| | November 2026 | GNG | SYS | Winter 2027 (proposed) | GNG | SYS | What changed and why |
|---|---|---:|---:|---|---:|---:|---|
| A1 | Pre-course readiness quiz | 5 | 3 | Pre-course readiness form | 2 | 2 | Was a quiz on Brightspace (5 % / 3 %). The brief replaces it with a fillable form about the student; it is marked for completion only, so the weight drops to 2 %. |
| A2 | Mission Concept Review (MCR, informal) | 15 | 15 | Mission Concept Review, individual (5 slides, 1 minute) | 8 | 8 | Was a 10-minute team review (15 %). It is now an individual one-minute presentation, so 8 %. The same three rubric rows apply, through a short marking guide. |
| A3 | CDF daily worksheets and participation | 10 | 5 | Weekly decision logs (weeks 1 to 5 and 8 to 11) | 15 | 10 | Was "CDF daily worksheets and participation" (10 % / 5 %). The weekly decision log replaces the worksheets; each student submits eight, so 15 % / 10 %. Each log is marked out of 3. |
| A4 | Preliminary Design Review (PDR-style) | 20 | 22 | Preliminary Design Review: presentation, report and individual reflection | 25 | 25 | Was 20 % / 22 %, in week 7. Now week 6, with three parts: graded presentation 10 %, report 10 %, individual reflection 5 % (new; the brief asks for it). Total 25 % for both codes. |
| A5 | Operations training quiz | 5 | 2 | Operations training logs (first-pass log, observation logs) | 5 | 3 | Was an operations training quiz (5 % / 2 %). The brief asks for a first-pass log and observation logs in its place; 5 % / 3 %. |
| A6 | Simulation performance — operator shift | 15 | 18 | Simulation: operator session | 15 | 15 | Was 15 % / 18 %. Each team now flies one three-hour session where the November plan had a six-hour block, so 15 % for both codes. The live-session decision log counts under A3. |
| A7 | Observer critique report | 10 | 10 | Observer critique report | 10 | 10 | Unchanged at 10 %. Now individual, due the Thursday after the session observed (it was a team report presented in week 12). |
| A8 | Final mission review | 10 | 5 | Team mission review (15 minutes) | 10 | 7 | Was 10 % / 5 % and covered the whole mission from the need to the last pass (rows 1.3 and 4.4). The brief narrows it to the simulation and the team, so the rows become 4.2 and 4.4, and row 1.3 Integration & verification is no longer assessed. 10 % / 7 %. |
| A9 | Individual reflective portfolio | 10 | 20 | Individual reflective portfolio | 10 | 20 | Unchanged at 10 % / 20 %. Briefs rewritten: GNG 3100 reviews all the decisions submitted; SYS 5186 writes a critical, literature-informed review. |
| | **Total** | **100** | **100** | | **100** | **100** | |

## Things to notice

- Individual work is 55 % of the GNG 3100 grade and 58 % of the SYS 5186 grade (A1, A2, A3, A5, A7, A9 and the reflection in A4). Team work is the PDR presentation and report, the operator session and the mission review.
- The two quizzes of the November scheme are gone, because the brief replaces them with a form and with logs. If a knowledge check is wanted, the video practice questions on the course site already give one without grades.
- A7 has moved from a team report to an individual one, as the brief describes it ("observer critique report if observing the team"). If a team report is preferred, the template works for a team with one section per position.
- A8 no longer assesses rubric row 1.3 (Integration & verification), which no other assessment covers. Adding the question "what did the simulation show about the design?" to the mission review would bring it back; the brief currently asks for it only under "Next time".
- The reflection in week 6 adds rubric row 6.2 to A4. Parts B and C of the reflection (feedback on the tool and the course) are not marked for content.
- SYS 5186 differs from GNG 3100 in A3, A5, A8 and A9 only. Row 3.3 (Technical decision leadership) in A6 and the two extra portfolio criteria apply to SYS 5186.
- Late penalties and the rule for a missed one-minute MCR or a missed simulation are not set here (OPEN_QUESTIONS, Q10).

## Share of the grade per programme outcome (for the Learning Facts label)

Each assessment's weight is split equally over its rubric rows (A4: 80 % over the six PDR rows, 20 % on row 6.2) and each row counted under its PLO.

| PLO | | GNG 3100 | SYS 5186 |
|---|---|---:|---:|
| PLO1 | SE principles | 13.1 % | 13.1 % |
| PLO2 | Design, V&V | 3.3 % | 3.3 % |
| PLO3 | Communication | 18.7 % | 17.2 % |
| PLO4 | Professional practice | 24.2 % | 26.0 % |
| PLO5 | Interdisciplinary & digital (MBSE) | 27.1 % | 20.1 % |
| GDLE6 | Reflective practice thread (limits of knowledge) | 11.7 % | 18.3 % |
|  | Course-specific (A1, no programme row) | 2.0 % | 2.0 % |
