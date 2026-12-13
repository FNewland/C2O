# Assessment weights, winter 2027

Approved by the owner on 11 December 2026. The November 2026 scheme (A1 to A9 in `design/configs/outcomes/orbit_north_outcomes.yaml` and `design/moodle/course/assessments.yaml`) is kept: the same nine assessments, the same identifiers, adapted to the sequence in the brief of 11 December. The syllabus, the briefs, `schedule.yaml` and the Moodle pages take their figures from `assessments_block()` in `tools/build_schedule.py` and the rubric rows from `tools/course_data.py`, so one edit there and a rebuild changes them everywhere.

| | November 2026 | GNG | SYS | Winter 2027 | GNG | SYS | What changed and why |
|---|---|---:|---:|---|---:|---:|---|
| A1 | Pre-course readiness quiz | 5 | 3 | Pre-course readiness form | 2 | 2 | Was a quiz on Brightspace (5 % / 3 %). The brief replaces it with a fillable form about the student; it is marked for completion only, so the weight drops to 2 %. |
| A2 | Mission Concept Review (MCR, informal) | 15 | 15 | Mission Concept Review, individual (5 slides, 1 minute) | 8 | 8 | Was a 10-minute team review (15 %). It is now an individual one-minute presentation, so 8 %. The same three rubric rows apply, through a short marking guide. |
| A3 | CDF daily worksheets and participation | 10 | 5 | Weekly decision logs (weeks 1 to 5 and 8 to 11) | 15 | 10 | Was "CDF daily worksheets and participation" (10 % / 5 %). The weekly decision log replaces the worksheets; each student submits eight, so 15 % / 10 %. Each log is marked out of 3. |
| A4 | Preliminary Design Review (PDR-style) | 20 | 22 | Preliminary Design Review: presentation, report and individual reflection | 25 | 25 | Was 20 % / 22 %, in week 7. Now week 6, with three parts: graded presentation 10 %, report 10 %, individual reflection 5 % (new; the brief asks for it). Total 25 % for both codes. Row 1.3 Integration & verification sits inside it (owner ruling, 11 December); the shares of its rows are in the section below. |
| A5 | Operations training quiz | 5 | 2 | Operations training logs (first-pass log, observation logs) | 5 | 3 | Was an operations training quiz (5 % / 2 %). The brief asks for a first-pass log and observation logs in its place; 5 % / 3 %. |
| A6 | Simulation performance — operator shift | 15 | 18 | Simulation: operator session | 15 | 15 | Was 15 % / 18 %. Each team now flies one three-hour session where the November plan had a six-hour block, so 15 % for both codes. The live-session decision log counts under A3. |
| A7 | Observer critique report | 10 | 10 | Observer critique report | 10 | 10 | Unchanged at 10 %. Now individual, due the Thursday after the session observed (it was a team report presented in week 12). |
| A8 | Final mission review | 10 | 5 | Team mission review (15 minutes) | 10 | 7 | Was 10 % / 5 % and covered the whole mission from the need to the last pass (rows 1.3 and 4.4). The brief narrows it to the simulation and the team, so the rows become 4.2 and 4.4; row 1.3 Integration & verification moves to the PDR (A4). 10 % / 7 %. |
| A9 | Individual reflective portfolio | 10 | 20 | Individual reflective portfolio | 10 | 20 | Unchanged at 10 % / 20 %. Briefs rewritten: GNG 3100 reviews all the decisions submitted; SYS 5186 writes a critical, literature-informed review. |
| | **Total** | **100** | **100** | | **100** | **100** | |

## Things to notice

- Individual work is 55 % of the GNG 3100 grade and 58 % of the SYS 5186 grade (A1, A2, A3, A5, A7, A9 and the reflection in A4). Team work is the PDR presentation and report, the operator session and the mission review.
- The two quizzes of the November scheme are gone, because the brief replaces them with a form and with logs. If a knowledge check is wanted, the video practice questions on the course site already give one without grades.
- A7 has moved from a team report to an individual one, as the brief describes it ("observer critique report if observing the team"). If a team report is preferred, the template works for a team with one section per position.
- Row 1.3 (Integration & verification) is assessed in the PDR (A4): the design weeks now produce a verification matrix and a test plan, which the report carries in section 1.1 and in its annex.
- The reflection in week 6 adds rubric row 6.2 to A4. Parts B and C of the reflection (feedback on the tool and the course) are not marked for content.
- The weights of SYS 5186 differ from GNG 3100 in A3, A5, A8 and A9. What SYS 5186 adds in each assessment, and what levels 3 and 4 look like there, is in the table below and on every brief. GNG 3100 work is expected at programme level 3, SYS 5186 at level 4.
- The syllabus carries no late or missed-work policy (owner ruling).

## Inside A4 (25 %): the rubric rows and their shares

The presentation (10 %) and the report (10 %) are marked together on seven rows; the individual reflection (5 %) on row 6.2. Before the ruling the 20 % was split equally over six rows (3.33 % each). With row 1.3 added, six rows carry 3 % and Risk management carries 2 %, because the risk register is also marked through the weekly logs.

| Row | | PLO | Share of the course grade | Marked in |
|---|---|---|---:|---|
| 1.2 | Requirements & architecture | PLO2 | 3 % | presentation and report |
| 1.3 | Integration & verification | PLO2 | 3 % | presentation and report |
| 3.1 | Margin & budget management | PLO1 | 3 % | presentation and report |
| 3.2 | Trade study execution | PLO1 | 3 % | presentation and report |
| 3.4 | Risk management | PLO4 | 2 % | presentation and report |
| 2.4 | Concurrent design participation | PLO5 | 3 % | presentation and report |
| 4.4 | Communication & facilitation | PLO3 | 3 % | presentation and report |
| 6.2 | Reflective practice | GDLE6 | 5 % | individual reflection |
| | **Total** | | **25 %** | |

## What differs for graduate students

| | Same for both codes | SYS 5186 adds | Level 3 here (GNG 3100) | Level 4 here (SYS 5186) |
|---|---|---|---|---|
| A1 | The same form, marked for completion. | Nothing. | Every field filled. | Every field filled. |
| A2 | Five slides, one minute, the same marking guide and the same three rubric rows. | Slide 4 names two stakeholders whose needs pull in different directions. Slide 5 names one other way of putting the mission together and why you set it aside. | The need, who has it, measured needs and a picture of the segments, within the minute. | The same, plus the tension between stakeholders and what would make the class change the concept. |
| A3 | The same weekly export from the tool, the same weeks and the same key out of 3. | Each week, one decision in the log carries the number behind it (a margin, a risk rating, a comparison of two options) and what it changes for another role or position. | Each decision has its options, the choice and the reason, in your own words. | One decision a week is argued with a number and followed to its effect on another role. |
| A4 | The same presentation, the same team report, the same individual reflection and the same rubric rows. | You coordinate the interfaces of your subteam's subsystem and sign section 2.4 of its part of the report. You add one page, under your name, that evaluates a trade with numbers (margins or a risk-adjusted comparison), and answer the board's question on it. | Requirements traced, a design that meets them with margin, one alternative rejected with a reason, every requirement with its verification. | The same, plus the interfaces led across subteams, the trade defended with numbers, and a verification plan that argues its choices. |
| A5 | The same first-pass log and observation logs, on the same key out of 3. | Nothing more to hand in. The weight is lower because the portfolio carries more. | What happened, when, and what the operator did, in timed entries. | Timed entries that also give the likely cause and the effect on another position. |
| A6 | The same session, the same team mark on rows 1.4, 2.3 and 4.2. | You lead a named part of the team's operations (for example a recovery, or the plan for the next two passes) and are marked on row 3.3, Technical decision leadership, for it. | Decisions at your position taken from telemetry, with the card, and said on the loop. | The same, plus a decision that involved several positions, led to its end and handed over in writing. |
| A7 | The same report on the position you observed, sections 1 to 6, on rows 4.4 and 4.2. | Section 7: one finding related to a source on operations, human factors or systems engineering, and what the source adds to your recommendation. | Findings with times and effects, and recommendations the operators could act on. | The same, plus a finding tested against a source and a recommendation that says what it costs the team. |
| A8 | The same 15-minute team presentation and the same rubric rows; every member speaks or answers. | The SYS 5186 members of the team prepare and present the part "Next time" as a proposal argued from the logs and the observers' reports. | An accurate account of what worked and what did not, with evidence. | The same, plus a change the next team could adopt, with how they would know it worked. |
| A9 | An individual portfolio built on your own submitted logs, on rows 6.2, 6.3 and 4.3. | Its own brief: a critical, literature-informed review of 2500 to 3000 words (GNG 3100 reviews its decisions in 1500 to 2000), five sources or more, an improvement proposal, and two further criteria. | Your decisions reviewed with evidence: what changed in how you decide, and where your knowledge ran out. | A position argued from evidence and sources, which says where the course departed from recognised practice and whether that was justified. |

## Share of the grade per programme outcome (for the Learning Facts label)

Each assessment's weight is split equally over its rubric rows (A4: the shares above) and each row counted under its PLO.

| PLO | | GNG 3100 | SYS 5186 |
|---|---|---:|---:|
| PLO1 | SE principles | 12.4 % | 12.4 % |
| PLO2 | Design, V&V | 6.0 % | 6.0 % |
| PLO3 | Communication | 18.3 % | 16.8 % |
| PLO4 | Professional practice | 22.8 % | 24.7 % |
| PLO5 | Interdisciplinary & digital (MBSE) | 26.8 % | 19.8 % |
| GDLE6 | Reflective practice thread (limits of knowledge) | 11.7 % | 18.3 % |
|  | Course-specific (A1, no programme row) | 2.0 % | 2.0 % |
