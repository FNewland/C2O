# New videos needed for winter 2027

For the video package (WP3). The list is held in `tools/new_videos.py`; this file and the `new_videos` block of `schedule.yaml` are written from it (`python3 tools/build_schedule.py`).

There are 28 new videos, 148 minutes in total. Each is needed in English and French, as an H5P activity like the existing ones, with two or three practice questions. Priority 1 means the week does not run as planned without it. Priority 2 means a handout can stand in for a first offering.

The existing 55 storyboards are placed in the new weeks in `schedule.yaml` (`videos.before_class`, `videos.in_class` and `videos.assigned_as_homework` per week). `tools/check_pack.py` checks that every storyboard is placed.

House rules for the scripts: plain wording, no slogans, the same term for the same thing as the tool's screen, identifiers in English in both languages. Show the real screens of the winter 2027 build (the guided task list and the always-open logbook from WP7, the roles from WP6, the Garnet and Grey teams and the observer view from WP5). The seat and console videos are best recorded after those packages land.

Each video has the pipeline id that the video package gave it (`video/new_video_ids.yaml`) and, in the second column, the working id it was planned under.

| Id | Working id | Title | Week | When watched | Min | Priority |
|---|---|---|---|---|---|---|
| `V-CRS-01` | `NEW-ONBOARD` | Getting set up: communiversity.studio, c2o.live and Brightspace | 1 | before class 1 | 4 | 2 |
| `V-CRS-02` | `NEW-MCR` | Our Mission Concept Review: five slides, one minute | 1 | homework of week 1 | 5 | 1 |
| `V-SCDF-25` | `NEW-EXPORT-01` | Exporting your decision log | 1 | homework of week 1 | 3 | 1 |
| `V-SEAT-01` | `NEW-SEAT-TL` | Your subteam: Team leader | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-02` | `NEW-SEAT-SYS` | Your subteam: Systems | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-03` | `NEW-SEAT-MA` | Your subteam: Mission analysis and operations | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-04` | `NEW-SEAT-PL` | Your subteam: Payload | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-05` | `NEW-SEAT-PWR` | Your subteam: Power | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-06` | `NEW-SEAT-AOCS` | Your subteam: Attitude and orbit control | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-07` | `NEW-SEAT-COM` | Your subteam: Communications and on-board data handling | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-08` | `NEW-SEAT-TH` | Your subteam: Thermal | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-09` | `NEW-SEAT-STR` | Your subteam: Structures and configuration | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 1 |
| `V-SEAT-10` | `NEW-SEAT-PROP` | Your subteam: Propulsion | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 2 |
| `V-SEAT-11` | `NEW-SEAT-COST` | Your subteam: Cost and risk | 2 | homework of week 2 (your own subteam); the others by week 4 | 5 | 2 |
| `V-CRS-03` | `NEW-PDR` | The Preliminary Design Review in this course | 3 | homework of week 3 | 6 | 1 |
| `V-SCDF-26` | `NEW-EXPORT-02` | Exporting content from SpaceCDF for the PDR | 4 | homework of week 4 | 5 | 1 |
| `V-OPS-14` | `NEW-OPS-INTRO` | Introduction to operations: from the design to the control room | 6 | homework of week 6 | 6 | 1 |
| `V-OPS-15` | `NEW-OPS-TOOLS` | A tour of the operations tools | 6 | homework of week 6 | 7 | 1 |
| `V-OPS-16` | `NEW-OPS-TEAMS` | Seven positions, two teams, and the observer | 7 | homework of week 7 | 5 | 1 |
| `V-CNSL-01` | `NEW-CONSOLE-FD` | At the console: Flight Director | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CNSL-02` | `NEW-CONSOLE-EPS` | At the console: Power and Thermal | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CNSL-03` | `NEW-CONSOLE-FDYN` | At the console: Flight Dynamics (AOCS) | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CNSL-04` | `NEW-CONSOLE-TTC` | At the console: TT&C | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CNSL-05` | `NEW-CONSOLE-PAY` | At the console: Payload Operations | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CNSL-06` | `NEW-CONSOLE-FDIR` | At the console: FDIR / Systems | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CNSL-07` | `NEW-CONSOLE-PROP` | At the console: Propulsion | 8 | homework of week 8 (your own position) | 6 | 1 |
| `V-CRS-04` | `NEW-SIM-BRIEF` | Simulation day: how the session runs | 9 | homework of week 9 | 5 | 1 |
| `V-CRS-05` | `NEW-PORTFOLIO` | The individual reflective portfolio | 11 | homework of week 11 | 5 | 2 |

## `V-CRS-01` Getting set up: communiversity.studio, c2o.live and Brightspace

- Working id: `NEW-ONBOARD`
- Purpose: So that set-up in class 1 fits in 25 minutes.
- Audience: all students, before the first class
- Length: about 4 minutes
- Watched: week 1, before class 1
- Content, in order:
  - the three places and what each is for: course site (Moodle), tools (c2o.live), submissions and grades (Brightspace)
  - first sign-in to c2o.live with the account you were sent; setting the second factor
  - choosing your language in each place
  - where the weekly notice appears and when (Mondays 20:45)
  - nothing graded is ever uploaded to the course site

## `V-CRS-02` Our Mission Concept Review: five slides, one minute

- Working id: `NEW-MCR`
- Purpose: Explains what an MCR is in a real programme, and what this course's light version asks of each person.
- Audience: all students
- Length: about 5 minutes
- Watched: week 1, homework of week 1
- Content, in order:
  - what a Mission Concept Review decides in a real programme (NASA usage; ECSS uses the same letters for another review)
  - our version: each person presents their own understanding of the mission the class chose
  - the five slides: purpose of the mission; who needs it; the key needs; the key stakeholders; how it might be put together at very high level
  - one minute in total, strict timer, one merged class deck, slides advance on their own every 12 seconds
  - what the marking guide looks for; how to submit the PDF in Brightspace by Thursday 23:59; the AI-use note

## `V-SCDF-25` Exporting your decision log

- Working id: `NEW-EXPORT-01`
- Purpose: The decision log is submitted every week; this shows the export once, slowly.
- Audience: all students
- Length: about 3 minutes
- Watched: week 1, homework of week 1
- Content, in order:
  - the logbook is yours: it records what you decided, in which role, and why
  - export this week's entries (logbook, Export, this week, PDF or print-ready page)
  - check the export: your name, the mission, the dates, every decision has a reason
  - name the file ON27_W01_DL_Familyname_Givenname.pdf and upload it to Brightspace
  - export at the end of every class; do not leave it to Thursday night

## `V-SEAT-01` Your subteam: Team leader

- Working id: `NEW-SEAT-TL`
- Purpose: Introduces the Team leader role before the subteam weeks.
- Audience: students assigned to Team leader; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `team_leader`
- Content, in order:
  - what the role owns: the mission element, the gate checklist, the next action per role
  - running a 10-minute stand-up across subteams
  - when to call a conflict to the whole table and when to let two roles settle it
  - what the team leader shows at the PDR
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-02` Your subteam: Systems

- Working id: `NEW-SEAT-SYS`
- Purpose: Introduces the Systems role before the subteam weeks.
- Audience: students assigned to Systems; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `systems_engineer`
- Content, in order:
  - what the role owns: segments, budgets with margins, the requirement tree, interfaces
  - the margin policy and who may spend margin
  - reading the budget view when a subteam changes a number
  - what Systems shows at the PDR
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-03` Your subteam: Mission analysis and operations

- Working id: `NEW-SEAT-MA`
- Purpose: Introduces the Mission analysis and operations role before the subteam weeks.
- Audience: students assigned to Mission analysis and operations; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `mission_analyst`
- Content, in order:
  - what the role owns: orbit, ground segment, operations concept
  - the orbit trade: choosing which of options A to H to compare and why
  - contact time and what it does to the data budget and to operations
  - what the role hands to Power, Thermal, Comms and Propulsion
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-04` Your subteam: Payload

- Working id: `NEW-SEAT-PL`
- Purpose: Introduces the Payload role before the subteam weeks.
- Audience: students assigned to Payload; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `payload_lead`
- Content, in order:
  - what the role owns: the instrument and its data
  - from a customer need to a payload requirement with a number
  - data volume per day and who has to carry it
  - what Payload asks of AOCS, Power, Thermal and Comms
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-05` Your subteam: Power

- Working id: `NEW-SEAT-PWR`
- Purpose: Introduces the Power role before the subteam weeks.
- Audience: students assigned to Power; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `power_engineer`
- Content, in order:
  - what the role owns: generation, storage, distribution
  - power by mode, the eclipse case, depth of discharge
  - where Power's inputs come from (every other role's loads) and what to do before they arrive
  - the first sizing pass in the tool, with a second option to compare
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-06` Your subteam: Attitude and orbit control

- Working id: `NEW-SEAT-AOCS`
- Purpose: Introduces the Attitude and orbit control role before the subteam weeks.
- Audience: students assigned to Attitude and orbit control; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `aocs_engineer`
- Content, in order:
  - what the role owns: sensors, actuators, modes
  - pointing needs from Payload and Comms turned into a budget
  - detumble, Sun pointing and fine pointing as design cases
  - what AOCS needs from Structures (inertia) and Power
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-07` Your subteam: Communications and on-board data handling

- Working id: `NEW-SEAT-COM`
- Purpose: Introduces the Communications and on-board data handling role before the subteam weeks.
- Audience: students assigned to Communications and on-board data handling; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `comms_engineer`
- Content, in order:
  - what the role owns: the links, the on-board computer, data storage
  - the link budget, band choice and licensing consequences
  - downlink volume against contact time
  - housekeeping telemetry as a design decision
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-08` Your subteam: Thermal

- Working id: `NEW-SEAT-TH`
- Purpose: Introduces the Thermal role before the subteam weeks.
- Audience: students assigned to Thermal; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `thermal_engineer`
- Content, in order:
  - what the role owns: temperatures of every unit
  - hot and cold cases and where their inputs come from
  - unit limits: who gives them and where they are recorded
  - a radiator or heater proposal as a change other roles must accept
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-09` Your subteam: Structures and configuration

- Working id: `NEW-SEAT-STR`
- Purpose: Introduces the Structures and configuration role before the subteam weeks.
- Audience: students assigned to Structures and configuration; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `structures_engineer`
- Content, in order:
  - what the role owns: the mass budget, the envelope, where things sit
  - the CubeSat Design Specification limits
  - centre of gravity, deployables and the launch option chosen in week 1
  - asking other roles to give mass back
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-10` Your subteam: Propulsion

- Working id: `NEW-SEAT-PROP`
- Purpose: Introduces the Propulsion role before the subteam weeks.
- Audience: students assigned to Propulsion; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `propulsion_engineer`
- Content, in order:
  - what the role owns: delta-v, propellant, disposal
  - when a small satellite needs propulsion at all
  - the delta-v budget line by line
  - what a firing costs Power and Thermal
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-SEAT-11` Your subteam: Cost and risk

- Working id: `NEW-SEAT-COST`
- Purpose: Introduces the Cost and risk role before the subteam weeks.
- Audience: students assigned to Cost and risk; everyone by week 4
- Length: about 5 minutes
- Watched: week 2, homework of week 2 (your own subteam); the others by week 4
- SpaceCDF role id: `cost_engineer`
- Content, in order:
  - what the role owns: the cost model and the risk register
  - writing a risk someone can act on
  - severity and likelihood rated with the owning role
  - what the PDR asks about cost and risk
  - your first three tasks in week 3 and where they are in the tool
  - who you will need to talk to in the first hour

## `V-CRS-03` The Preliminary Design Review in this course

- Working id: `NEW-PDR`
- Purpose: Describes the week 6 PDR: who presents what, how it is graded, what the report contains.
- Audience: all students
- Length: about 6 minutes
- Watched: week 3, homework of week 3
- Content, in order:
  - what a PDR decides: is the preliminary design complete and consistent enough to go to detailed design
  - our PDR on 22 February: top level first (need, concept, requirements, budgets, risks), then each subteam in turn, with board questions
  - the timing per subteam and the rule of one speaker per slide
  - the report: one team document with a named section per subteam, built from the tool's review package
  - the rubric rows and the levels; the individual reflection due the same Thursday

## `V-SCDF-26` Exporting content from SpaceCDF for the PDR

- Working id: `NEW-EXPORT-02`
- Purpose: Shows every export the PDR report and deck draw on, and what each contains.
- Audience: all students
- Length: about 5 minutes
- Watched: week 4, homework of week 4
- Content, in order:
  - the review package and what is inside it
  - budgets, the requirement tree, the block diagrams and trade tables as figures
  - the decision records with their reasons
  - what the tool does not export and has to be written by the subteam
  - naming and where each export goes in the report template

## `V-OPS-14` Introduction to operations: from the design to the control room

- Working id: `NEW-OPS-INTRO`
- Purpose: Opens the second half of the course.
- Audience: all students
- Length: about 6 minutes
- Watched: week 6, homework of week 6
- Content, in order:
  - EOSAT-1, the spacecraft the class will fly, and how it relates to the class design
  - mission phases: LEOP, commissioning, routine operations
  - what a pass is and why everything is planned around it
  - procedure cards and why operators follow them
  - what weeks 7 to 11 will ask of you

## `V-OPS-15` A tour of the operations tools

- Working id: `NEW-OPS-TOOLS`
- Purpose: So that week 7's tool walkthrough starts from recognition.
- Audience: all students
- Length: about 7 minutes
- Watched: week 6, homework of week 6
- Content, in order:
  - the mission control system: displays, alarms, the command stack, the procedures tab
  - the mission planner and the pass plan
  - the wall display and the voice loop
  - the operations logbook and its export
  - the simulator runs only in timetabled slots; where to see your next slot

## `V-OPS-16` Seven positions, two teams, and the observer

- Working id: `NEW-OPS-TEAMS`
- Purpose: Explains how Garnet and Grey work, what sharing a position means, and what an observer does.
- Audience: all students
- Length: about 5 minutes
- Watched: week 7, homework of week 7
- Content, in order:
  - the seven positions and what each watches
  - several operators on one position: who commands, who reads, who logs
  - the observer on a position: sees what the operator sees, cannot command, attaches timed comments
  - what a useful observation looks like (time, what happened, what the operator did, effect)
  - the observation log export and where it is submitted

## `V-CNSL-01` At the console: Flight Director

- Working id: `NEW-CONSOLE-FD`
- Purpose: Shows the Flight Director console in use during LEOP and commissioning.
- Audience: operators and observers of Flight Director in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `flight_director`
- Content, in order:
  - the go/no-go poll and how to run it
  - the pass plan and the clock
  - deciding with incomplete information: what to ask, of whom
  - handover notes
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CNSL-02` At the console: Power and Thermal

- Working id: `NEW-CONSOLE-EPS`
- Purpose: Shows the Power and Thermal console in use during LEOP and commissioning.
- Audience: operators and observers of Power and Thermal in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `eps_tcs`
- Content, in order:
  - the displays to keep open
  - the parameters to call out at acquisition of signal
  - the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-004, COM-001, COM-002, CTG-001, CTG-004)
  - what an under-voltage looks like before the alarm
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CNSL-03` At the console: Flight Dynamics (AOCS)

- Working id: `NEW-CONSOLE-FDYN`
- Purpose: Shows the Flight Dynamics (AOCS) console in use during LEOP and commissioning.
- Audience: operators and observers of Flight Dynamics (AOCS) in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `aocs`
- Content, in order:
  - the displays to keep open
  - rates, modes and the Sun-acquisition sequence
  - the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-005, LEOP-003, COM-003 to COM-005, COM-013, CTG-007)
  - what a wheel anomaly looks like in telemetry
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CNSL-04` At the console: TT&C

- Working id: `NEW-CONSOLE-TTC`
- Purpose: Shows the TT&C console in use during LEOP and commissioning.
- Audience: operators and observers of TT&C in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `ttc`
- Content, in order:
  - the displays to keep open
  - acquisition of signal, lock, the rate ladder (BEACON, LOW, HIGH)
  - the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-001, COM-006, CTG-019, CTG-003)
  - no telemetry at pass start: ground or spacecraft
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CNSL-05` At the console: Payload Operations

- Working id: `NEW-CONSOLE-PAY`
- Purpose: Shows the Payload Operations console in use during LEOP and commissioning.
- Audience: operators and observers of Payload Operations in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `payload_ops`
- Content, in order:
  - the displays to keep open
  - payload power-on, the cooler, first light
  - the cards where this position has most to do (to confirm against each card and Book 2 appendix A: COM-009 to COM-012, CTG-006, CTG-015)
  - what Payload does during LEOP when the instrument is off
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CNSL-06` At the console: FDIR / Systems

- Working id: `NEW-CONSOLE-FDIR`
- Purpose: Shows the FDIR / Systems console in use during LEOP and commissioning.
- Audience: operators and observers of FDIR / Systems in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `fdir_systems`
- Content, in order:
  - the displays to keep open
  - events, the on-board computer, time, telecommand verification
  - the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-002, LEOP-006, LEOP-007, COM-007, COM-008, CTG-030)
  - from alarm to anomaly ticket
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CNSL-07` At the console: Propulsion

- Working id: `NEW-CONSOLE-PROP`
- Purpose: Shows the Propulsion console in use during LEOP and commissioning.
- Audience: operators and observers of Propulsion in both teams
- Length: about 6 minutes
- Watched: week 8, homework of week 8 (your own position)
- Mission-control position id: `propulsion`
- Content, in order:
  - the displays to keep open
  - what the position watches while the thruster is off
  - supporting Flight Dynamics and Power during LEOP and commissioning
  - CTG-028 and the conditions for a firing
  - what to say on the loop and when
  - what the observer of this position should watch for

## `V-CRS-04` Simulation day: how the session runs

- Working id: `NEW-SIM-BRIEF`
- Purpose: Sets expectations for weeks 10 and 11 for operators and observers.
- Audience: all students
- Length: about 5 minutes
- Watched: week 9, homework of week 9
- Content, in order:
  - the timeline of the evening: briefing, three hours on console, hot debrief
  - the instructor injects failures; nobody is told which or when
  - what operators are assessed on (the four rubric rows)
  - what observers produce: the observation log during, the critique report by Thursday
  - what to bring, when to arrive, what to export before leaving

## `V-CRS-05` The individual reflective portfolio

- Working id: `NEW-PORTFOLIO`
- Purpose: Explains the two portfolio briefs before the week 12 discussion.
- Audience: all students
- Length: about 5 minutes
- Watched: week 11, homework of week 11
- Content, in order:
  - GNG 3100: a review of all the decisions you submitted over the course
  - SYS 5186: a critical, literature-informed review of the mission design and the operations training from a systems-engineering perspective; the course textbooks count as literature
  - choosing evidence from your decision logs and linking it to a rubric row
  - the levels expected for each course code
  - the AI-use note; due Thursday 22 April 23:59 in Brightspace
