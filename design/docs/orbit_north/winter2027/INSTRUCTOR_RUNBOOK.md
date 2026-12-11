# Instructor runbook, winter 2027

What the instructor does before term and each week. Dates and folder names come from `schedule.yaml`; the two generated companions are `RELEASE_CALENDAR.md` (what opens when) and `BRIGHTSPACE_FOLDERS.md` (the folders to create). Session plans are in `sessions/`.

## Before term (done by Monday 4 January, when week 1 opens)

### Decisions

1. Answer `OPEN_QUESTIONS.md`. Q1 (the need brief), Q2 (the portfolio date) and Q3 (the weights) block the syllabus.
2. Approve or edit the syllabus (`syllabus_winter2027.en.md`, `.fr.md`), then rebuild: `python3 tools/build_templates.py --only syllabus`.

### Brightspace

1. Create the course space (one space for both course codes if the registrar allows it, so that the class shares folders).
2. Create the assignment folders listed in `BRIGHTSPACE_FOLDERS.md`, with their opening and due times. The PDR deck and the mission-review slides are due at 12:00 on a class day; everything else on a Thursday at 23:59.
3. Create group sets: the design subteams (after week 2) for the PDR report, and Garnet and Grey (after week 7) for the mission review.
4. Attach the rubrics: the programme CLO rows named in the folder list. The level wording is in each brief under `build/en` and `build/fr`.
5. Create one anonymous survey for the weekly traffic light (pace, clarity, tools: green, amber or red, and one line of comment), or print slips.
6. Post the syllabus PDFs and a pointer to the course site. Nothing else needs to live in Brightspace.

### Course site (Moodle on communiversity.studio)

1. The Moodle package (WP2) builds the twelve sections from `schedule.yaml`. Check that each section's opening time matches `RELEASE_CALENDAR.md`.
2. Check that the 24 notices are scheduled for 20:45 on each class day, in both languages.
3. Check the French H5P videos play.
4. Confirm that no page on the site asks for an upload.

### Class list, accounts and the registry (c2o.live)

1. Export the class list from the university system. Keep only what the registry needs: given name, family name, preferred language, level (undergraduate or graduate). No student numbers.
2. Upload it on the admin page of app.c2o.live. The registry creates `name@c2o.live` accounts and initial passwords.
3. Send each student their account before 4 January, with the set-up guide (`build/en/setup_guide.pdf`, `build/fr/setup_guide.pdf`) and the readiness form.
4. Create the class `orbit-north-2027w`, with every student holding the Customer role for week 1.
5. Enter the timetable: the twelve class slots from `schedule.yaml` (kind `class` for weeks 1 to 6 and 12, kind `sim` for weeks 7 to 11 with the configuration and breakpoint shown), and any open-lab or practice slots you confirm (Q6). The simulator stays off outside `sim` slots.
6. Sign in as a test student and walk the week 1 path: sign in, second factor, design.c2o.live, logbook entry, export.

### Materials

1. Write the need brief (Q1) and replace `templates/need_brief.en.md` and `.fr.md`; rebuild.
2. Print for week 1: the mission need worksheet (one per table), the need brief (one per person), the set-up guide (one per table).
3. Shorten deck L01 to 15 minutes for the Canada talk.
4. Check the room: tables that seat 4 or 5, a room screen, power for laptops, and for weeks 7 to 11 a layout with seven positions per team.

### Videos

The new videos and the dates by which each must exist are in `RELEASE_CALENDAR.md`. The MCR video (`NEW-MCR`) and the decision-log export video (`NEW-EXPORT-01`) are needed by 11 January at 20:45. If a priority 1 video is late, the matching handout stands in and the notice says so.

## Every week

| When | What |
|---|---|
| Friday before class | Open next week's section as a student and check the videos and handouts. Check the Brightspace folders for the coming homework. Check the timetable slot. Read the session plan. |
| Monday, by 16:30 | Print what the session plan lists. Prepare the survey report-back (counts and what changes). |
| Monday, 17:00 | Room and room screen. In weeks 7 to 11: check the simulator is up and the breakpoint loaded. |
| In class | Report back on last week's survey in the first minutes. Run this week's survey at the time in the plan. Make sure everyone exports before leaving. |
| Monday, 20:30 to 20:40 | Edit the one marked line of the notice in both languages if the class did not get as far as planned. If nothing is edited the notice goes out as written at 20:45. |
| Tuesday | Read the survey. Note the one or two things to change. |
| Thursday, 23:59 | Homework closes. |
| Friday to Sunday | Mark the weekly logs (out of 3, about two minutes each). Return marks within a week. Message anyone who submitted nothing. |

## Week by week

| Week | Before class | After class |
|---|---|---|
| 1 (11 January) | Everything under "Before term". | Friday 15 January: merge the MCR PDFs from "W01 MCR slides" into one deck in running order, 12 seconds per slide, automatic advance. Sunday 17 January: post the running order on the course site. Read the readiness forms and draft the design subteams (2 to 4 people per role, mixed backgrounds, graduate students spread across roles). |
| 2 (18 January) | Prepare the registry change of roles for 19:20 (everyone Customer before, design roles after). Print listening sheets and the marking guide. | Publish the subteams (the notice points to them). Create the Brightspace groups. Return MCR marks within a week. |
| 3 (25 January) | MCR feedback summary. Check each role's task list shows its first three tasks. | Check the PDR brief opened with the notice. |
| 4 (1 February) | Print coverage checklists. Put the pairings on the board. | Photograph the coverage tally; it starts week 5. |
| 5 (8 February) | With the team leader and Systems roles: list overruns, open proposals and mission-level issues. Draft the PDR running order and the review-board rotation. | The notice says there is no class on 15 February. Confirm the reading-week open lab if offered. |
| 6 (22 February) | 12:00: collect the merged PDR deck. 17:30: snapshot the class mission. Print board sheets and rubric sheets. Invite any guest reviewer (Q7). | Mark the presentations within a week. Read the reflections before week 7: Parts B and C are feedback for the tool and the course; pass the tool feedback to the development packages. Decide the Garnet and Grey teams and the positions (balanced by design role, language and level; each position with one or more operators and its observers from the other team). |
| 7 (1 March) | Enter teams and positions in the registry, hidden until 18:35. Test the voice loop. Print LEOP-001 and the first-pass log. | Publish teams and positions. Create the Brightspace groups Garnet and Grey. |
| 8 (8 March) | Check breakpoints `card-LEOP-001`, `card-LEOP-002`, `card-LEOP-004`, `card-LEOP-005` and the two failure scenarios. | Confirm practice slots if offered. |
| 9 (15 March) | Clocks changed on 14 March: check the slot. Check breakpoints `card-COM-001`, `-004`, `-005`, `-009`, `-012` and the failure scenarios. | Check the simulation brief and the critique brief opened with the notice. |
| 10 (22 March) | Choose the failures from the menu in `schedule.yaml` and their times. Registry: Garnet operators, Grey observers. Rubric sheets per position. | The notice says there is no class on 29 March. Mark the operator session while it is fresh. |
| 11 (5 April) | As week 10 with the teams swapped, from `card-COM-001`. | Friday 9 April: pass each team the critique reports written about it (Q12), so that it can use them in its mission review. |
| 12 (12 April) | 12:00: collect both teams' slides. Print the self-review sheets. Prepare the MSE overview and the term's traffic-light chart. | Portfolio folder open until Thursday 22 April at 23:59. Export what the university requires and ask for the class's accounts to be closed on the agreed date. |

## If something fails

| Failure | What to do |
|---|---|
| A student cannot sign in during week 1 | Pair them with a neighbour for the evening; fix the account at the break or the next day. They still write their own log on paper and type it in later. |
| The design tool is down during class | The need worksheet, the coverage checklist and the conflict board work on paper; decisions are entered afterwards. |
| The simulator does not start | Week 7: run the tool hunt on recorded telemetry and move the first pass to week 8. Weeks 8 and 9: talk through the cards from the wall display and the printed cards for up to 20 minutes while it is restarted. Weeks 10 and 11: reload the last saved breakpoint; if more than 30 minutes are lost, tell both teams and mark what was flown. |
| A team is short of people on a simulation evening | One person may hold two positions; observers from the same team fill in as operators last. |
| A notice went out with a wrong line | Post a short correction on the course site the next morning; do not edit silently. |
