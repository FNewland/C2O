"""The twelve session plans as data. build_sessions.py computes the clock times and the hands-on
share from the durations, so the timetable of each evening always adds up to 17:30-20:30.

Row: (minutes, mode, what, instructor, students). Modes:
  hands-on     students working in a tool or on a worksheet that feeds the tool
  student-led  students presenting, reviewing or debating without the instructor leading
  talk         instructor-led
  survey       the traffic-light survey
  break
Decision: (decision, class, who, how it is kept from being a click-through). Classes follow
docs/plan_2026-12/worked_example/LEARNER_JOURNEY.md: T trivial, J judgement, C collaborative.
"""

S = {}

S[1] = dict(
    title="Introductions, Canada in space, set-up, the mission need, alternatives, \"Create mission and start design\"",
    before=["Class list uploaded and accounts sent (runbook, before term).", "Room screen on design.c2o.live, signed in as instructor, on the create-mission page.",
            "Printed: mission need worksheet (one per table), need brief (one per person), set-up guide (one per table).",
            "Tables of 4 or 5, mixed by background as far as the class list allows."],
    rows=[
        (10, "talk", "Welcome", "Land acknowledgement, who I am, the arc of the 12 weeks on one slide, how each Monday runs (a large block of work in the tools, a break, a notice at 20:45, homework due Thursday 23:59 in Brightspace). Explain the traffic-light survey.", "Listen; find the course site on a phone or laptop."),
        (20, "student-led", "Introductions", "Run the line-up: by background (mechanical, electrical, software, science, other), then by how much space experience. Form tables of 4 or 5 that mix the line.", "In pairs for 3 minutes each way: name, programme, one thing you want from the course. Introduce your partner to the table."),
        (20, "talk", "Canada in space", "15 minutes on past, present and emerging Canadian space activity (deck L01, shortened), ending on two or three current needs in the North that a small satellite could serve. 5 minutes of questions.", "Note one organisation you had not heard of; it becomes a stakeholder candidate later."),
        (25, "hands-on", "Set-up", "Circulate with a second helper if available. Fix accounts on the admin page. At minute 20, ask every table for a thumbs-up per person.", "Sign in to communiversity.studio, to c2o.live (set the second factor), and to Brightspace. Open design.c2o.live, choose your language, open the logbook and write a first entry (\"I am signed in\"). Help your neighbour before raising a hand."),
        (5, "survey", "Traffic-light survey", "Green, amber or red on pace, clarity and set-up, with one line of comment. Paper slips or the Brightspace anonymous survey.", "Answer."),
        (10, "break", "Break", "Read the slips; fix any account still failing.", ""),
        (10, "talk", "The need brief", "Present the one-page need brief (the problem area, who has raised it, what is known). State what the class must hold by 20:20: a need statement, the alternatives considered, a mission created.", "Read the brief; underline what is a need and what is already a solution."),
        (30, "hands-on", "Mission need", "Circulate. Push every table from solutions back to needs (\"who would notice if this did not exist?\"). At minute 25 collect one need statement per table on the board.", "With the mission need worksheet: write the need in one sentence, list who needs it, the three needs that matter most, and the stakeholders (including one who could stop the mission). Each person records the table's choices in their own logbook, with the reason."),
        (25, "hands-on", "Alternatives", "Give each table one approach to defend: one small satellite; a constellation; an aircraft or drone campaign; ground sensors; buying commercial data. After the pitches run a vote by hands, then ask two people why they voted as they did. Record the class decision and its reasons on the room screen.", "10 minutes to build the case for the approach you were given, with its weakest point stated. 2 minutes per table to pitch. Vote. Log the decision and the alternative you would have chosen yourself."),
        (15, "hands-on", "Create mission and start design", "On the room screen, the create-mission page. Three choices only: spacecraft type, orbit type, launch option. Take one proposal per choice from the tables assigned to it, ask for an objection, then enter it. Press \"Create mission and start design\". Say that all three can be revised in the mission-level analyses.", "Tables 1 and 2 propose the spacecraft type, 3 and 4 the orbit type, 5 and 6 the launch option, each using the supporting material linked from the page. Everyone opens the new mission and claims the Customer role."),
        (10, "hands-on", "Export and homework", "Show the logbook export once on the room screen. Then the homework: readiness form, decision log, MCR slides (5 slides, 1 minute, individual), all in Brightspace by Thursday 14 January 23:59.", "Export this evening's decision log, check it has the need, the alternatives and the three choices, and save it with the file name from the guide."),
    ],
    decisions=[
        ("The need statement and the three needs that matter most", "C", "each table, then the class", "No template text is offered. The worksheet asks who would notice if the mission did not exist, which rules out a sentence that only names a satellite."),
        ("Which alternative approach to pursue", "C", "the class", "Each table defends an approach it did not choose and must state its weakest point; the vote is followed by reasons from two voters."),
        ("Spacecraft type", "J", "tables 1 and 2, class confirms", "On the page this is one click. It becomes a decision because the table must say which need drives it and what would make the class revisit it."),
        ("Orbit type", "J", "tables 3 and 4, class confirms", "Same treatment: the proposal names the need served (revisit, latitude coverage, resolution) and the cost to another choice."),
        ("Launch option", "J", "tables 5 and 6, class confirms", "The proposal names what the option fixes for Structures and the schedule."),
        ("Signing in, choosing a language, claiming the Customer role", "T", "each person", "Clicking through. Left as it is; it is set-up."),
    ],
    done=["Every student can sign in to the course site, c2o.live and Brightspace (or is on the instructor's fix list with a time).",
          "A need statement, a list of stakeholders and the alternatives considered are recorded, with reasons, in each student's logbook.",
          "The class mission exists in SpaceCDF with spacecraft type, orbit type and launch option chosen and nothing else.",
          "Every student has exported a decision log once."],
    long=["Shorten the Canada talk to 10 minutes; the video V-DES-01 covers the rest.",
          "If set-up overruns, keep going through the break for those affected and start the need brief on time.",
          "If the alternatives run over, cut the pitches to 90 seconds and keep the vote.",
          "The create-mission step is the one that cannot move to next week. If 20:15 arrives without it, take the three proposals without discussion, press the button, and open week 2 by revisiting them."],
    notes=["The MCR brief and its video open with tonight's notice.", "Collect the tables' need worksheets; they show who was quiet."],
)

S[2] = dict(
    title="MCR presentations; everyone as customer; mission and segment levels; non-space segments together; simple trades",
    before=["Merged MCR deck built from the Brightspace uploads (runbook, Friday before class): one file, 5 slides per person, in the running order, auto-advance every 12 seconds.",
            "Running order posted on the course site by Sunday evening and on the door.", "A visible countdown timer. A second laptop as spare.",
            "Roles for weeks 3 to 5 decided from the readiness forms; the registry updated to switch at 19:20.",
            "A listening sheet per person (two columns: needs I also had; needs I did not have)."],
    rows=[
        (5, "talk", "Report-back and rules", "Traffic-light results from week 1 and what changes because of them. MCR rules: one minute, the slides advance by themselves, the next speaker waits at the front, no questions until the end.", "Find your place in the running order."),
        (40, "student-led", "MCR presentations", "Keep the timer. Mark each person on the marking guide (four rows, three levels, about 20 seconds of marking during the next changeover). Do not comment between speakers.", "Present your five slides in one minute. While others present, fill the listening sheet: needs you also had, needs you did not have."),
        (10, "student-led", "What we heard", "Ask for the needs heard most often and the ones only one or two people raised. Write both lists on the board. Name the stakeholders nobody mentioned.", "Call out from the listening sheet. Each table picks one stakeholder group to speak for in the next block."),
        (40, "hands-on", "Everyone as Customer", "Everyone holds the Customer role. Give each table a stakeholder group. At minute 20 show the list on the room screen and run the merge: duplicates combined, each need has an owner group. Enforce the limit of three must-have needs per table.", "As the stakeholder group you were given, enter its needs in the tool, each with a measure. Rank them: three may be marked must-have. Then read another table's needs and object to one. Log what you ranked first and why."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Switch the roles in the registry to the design roles. Check the task list shows the mission-level tasks.", ""),
        (10, "talk", "Roles, and the mission level", "Announce the subteams (2 to 4 people per role). Show on the room screen where the ordered task list is and the first three mission-level tasks. Show how a role proposes a change to something another role owns.", "Sit with your subteam. Claim your role."),
        (30, "hands-on", "Mission and segment blocks, modes, requirements", "Group the subteams into four segment tables: space, ground, launch, users and operations. Circulate. At minute 20 put the block diagram on the room screen and ask each table what it added.", "At your segment table: define the segment's blocks, its modes, and the three requirements that follow from the must-have needs. The ground, launch and user segments are defined now, by everyone at those tables together, and stay defined."),
        (22, "hands-on", "Simple trades", "Run the orbit trade with the whole room: each segment table nominates up to three of the options A to H and one criterion it cares about; set the weights by show of hands; read the result and ask who disagrees with it. If time allows, the ground-station trade the same way.", "Nominate options and a criterion with a reason. After the result, log whether you agree with the score and why."),
        (8, "hands-on", "Export and homework", "Homework: decision log; watch the introduction video for your subteam. Say which roles the others should watch by week 4.", "Export and save the decision log."),
    ],
    decisions=[
        ("How to present the mission in one minute", "J", "each person", "Individual and prepared at home; five fixed headings stop it from becoming a tour of the tool."),
        ("Which needs are must-have (three per stakeholder group)", "C", "each table, challenged by another", "Entering needs is typing. The limit of three and the objection from another table turn it into a ranking that has to be defended."),
        ("The measure attached to each need", "J", "each table", "A need without a number is sent back by the instructor at the merge."),
        ("The blocks and modes of each non-space segment", "C", "the segment tables", "Defined once, together, because no subteam owns them afterwards."),
        ("Which orbit options to compare, and the criteria weights", "C", "the class", "Accepting the tool's default set would be a click. Each table must nominate a subset and a criterion, and the weights are set in the room. This needs the tool to accept a chosen subset of A to H (WP7)."),
        ("Whether to accept the trade score", "J", "each person, in the log", "The log entry asks for agreement or disagreement with a reason."),
    ],
    done=["Every student has presented (or has a recorded slot for a late presentation).", "The customer needs are entered, merged and ranked, each with a measure.",
          "The mission and segment blocks, modes and top requirements exist; the ground, launch and user segments are defined.",
          "The orbit trade has been run on a chosen subset and its result recorded with the dissent.", "Every student knows their subteam for weeks 3 to 5."],
    long=["Presentations: with more than 30 students the block does not fit. Run two rooms in parallel with a second marker, or take the last ten presenters as 1-minute recordings uploaded to Brightspace by Thursday (decide before class; see OPEN_QUESTIONS).",
          "If the customer block runs over, skip the cross-table objection and do it in the first ten minutes of week 3.",
          "The trades block absorbs the delay: run the orbit trade only, and leave the ground-station trade to Mission analysis in week 3.",
          "The segment block cannot be dropped: the non-space segments must be defined tonight."],
    notes=["The subteam list goes into tonight's notice.", "MCR marks are returned in Brightspace within a week."],
    card=("Student task card, week 2", [
        "Present your five slides in one minute. While others present, fill the listening sheet.",
        "As Customer, enter the needs of the stakeholder group your table speaks for. Give each a measure.",
        "Mark three needs as must-have. Read another table's list and object to one of theirs.",
        "After the break, sit with your subteam and claim your role.",
        "At your segment table, define the blocks, the modes and three requirements.",
        "For the orbit trade, nominate up to three options and one criterion, with a reason.",
        "Log every choice with its reason as you go. Export the log before you leave.",
    ]),
)

S[3] = dict(
    title="Space-segment subteams, part 1: requirements, first sizing, first budget",
    before=["Room laid out by subteam, with Systems and the team leader at a central table.", "The room screen shows the mission budget view (Systems signs in there).",
            "The task list for each role checked in the tool (first three tasks visible, the rest hidden).", "MCR feedback summary ready (three things done well across the class, three to work on)."],
    rows=[
        (10, "talk", "Report-back and MCR feedback", "Traffic-light results. The MCR summary. Tonight's aim: each subteam ends with requirements, a first sizing with two options, and its numbers in the budget.", "Sit by subteam."),
        (15, "talk", "Working in a role", "On the room screen: the role's task list, the logbook that stays open, running an analysis with its purpose, inputs and outputs, creating a second option, and proposing a change to a value another role owns.", "Follow on your own screen; open your first task."),
        (60, "hands-on", "Subteam block 1", "Circulate with one question per subteam: \"which number are you waiting for, and from whom?\" Send people to ask in person. Systems and the team leader watch the budget and the open proposals.", "Task 1: read the requirements that land on your subsystem; write the two that are missing. Task 2: a first sizing, with a second option to compare. Task 3: enter your numbers in the budget. Log each choice with its reason. Where you need a number from another role, propose it or go and ask."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Look at the budget roll-up; pick the two largest surprises for the stand-up.", ""),
        (15, "student-led", "Stand-up", "Keep time: 60 seconds per subteam. Write the \"we need\" items on the board with the name of the role that owes them.", "One speaker per subteam: one number we produced, one number we need and from whom."),
        (50, "hands-on", "Subteam block 2", "Circulate. Look for subteams that accepted every suggestion; ask what they rejected and why. Help Systems run the first roll-up at minute 35.", "Answer the proposals addressed to you (accept, reject, or propose something else, each with a reason). Compare your two options and choose. Update the budget."),
        (15, "hands-on", "Roll-up, export and homework", "Systems shows the roll-up on the room screen: where the design is over, and by how much. No fixing tonight. Homework: decision log; subsystem videos, first half; the PDR description video. The PDR brief opens with tonight's notice.", "Note which overrun touches your subsystem. Export and save the decision log."),
    ],
    decisions=[
        ("The two requirements missing from your subsystem", "J", "each subteam", "Accepting suggested requirements is a click. The task asks for two the tool did not suggest, each traced to a need."),
        ("Which of two sizing options to carry", "J", "each subteam", "Needs the tool to hold a second option beside the first (WP7). Nothing is pre-populated before its inputs are entered, so the subteam has to find its inputs first."),
        ("The numbers you need from other roles", "C", "pairs of subteams", "A value owned by another role is proposed to that role or asked for in person; it cannot be typed over."),
        ("Accept, reject or counter a proposal", "C", "the owning role and the proposer", "Every answer needs a reason; a counter-proposal is offered beside accept and reject (WP6)."),
        ("Whether the first roll-up is acceptable", "C", "Systems, the team leader, the class", "Shown to everyone, deliberately left unresolved until week 5."),
    ],
    done=["Each subteam has at least two requirements of its own, a first sizing with two options compared, and its mass and power numbers in the budget.",
          "Every proposal received tonight has an answer with a reason.", "The first roll-up has been seen by everyone."],
    long=["Cut the demonstration to 8 minutes and point to the contextual help.", "If block 1 runs over, shorten the stand-up to 30 seconds per subteam; do not drop it.",
          "A subteam that has not reached the budget by 20:00 enters rough numbers marked as estimates and refines them in the open lab or in week 4."],
    notes=["Graduate students in each subteam take the coordination of interfaces for their subsystem (outcome LO G2); say so when you circulate."],
    card=("Student task card, week 3", [
        "Open your role's task list. The tasks are in order; do them in order.",
        "Requirements: read the ones on your subsystem, then write two that are missing. Each traces to a need.",
        "First sizing: enter your inputs, run the analysis, then create a second option and compare.",
        "Budget: enter your mass and power numbers. Mark estimates as estimates.",
        "When you need a number that another role owns, propose it to them or go and ask.",
        "Answer every proposal sent to you, with a reason.",
        "Log each choice as you make it. Export the log before you leave.",
    ]),
)

S[4] = dict(
    title="Space-segment subteams, part 2: every part of the subsystem looked at",
    before=["Coverage checklist printed, one per subteam.", "Pairings for the peer walk-through on the board: Power with Thermal; AOCS with Structures; Comms and data handling with Payload; Mission analysis with Propulsion; Systems with Cost and risk; the team leader roams.",
            "Budget roll-up from week 3 on the room screen."],
    rows=[
        (10, "talk", "Report-back and budget status", "Traffic-light results. Systems gives the budget status in two minutes. Tonight's aim: by 20:10 every element of every subsystem has been opened and is sized, decided, or marked open with an owner.", "Sit by subteam; take the coverage checklist."),
        (60, "hands-on", "Subteam block: coverage", "Circulate with the checklist. Where a subteam is clicking through elements, stop it at one and ask what would change if that element were twice as heavy or drew twice the power.", "Work down the task list and the coverage checklist. For each element of your subsystem: open it, then size it, decide it, or mark it open with an owner and a date. Choose equipment from the catalogue where the task asks for it, comparing at least two candidates. Log each choice."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "", ""),
        (30, "hands-on", "Peer walk-through", "Keep time: 15 minutes each way. Check that issues are being raised at the subsystem level in the tool.", "Walk your paired subteam through your subsystem in the tool, element by element. As reviewer, raise two issues at the subsystem level: one interface you think is unsettled, one number you do not believe."),
        (45, "hands-on", "Subteam block: respond", "Circulate. Help Systems refresh the roll-up at minute 30.", "Answer the issues raised on your subsystem. Finish the checklist. Set power by mode. Comms and data handling: the housekeeping telemetry. Update the budget."),
        (10, "student-led", "Coverage report", "Tally on the board: per subteam, elements done and elements open.", "One speaker per subteam: how many elements done, how many open, and the open one that worries you most."),
        (10, "hands-on", "Export and homework", "Homework: decision log with the coverage checklist; the remaining subsystem videos; how to export content. Next week the subteams come back together.", "Export and save the decision log. Photograph or scan the checklist."),
    ],
    decisions=[
        ("Size, decide or leave open each element", "J", "each subteam", "Opening every element could be a click-through. The checklist needs one of three states per element, and an open element needs an owner and a date."),
        ("Equipment choice from the catalogue", "J", "each subteam", "At least two candidates compared, with the reason for the one chosen."),
        ("Power by mode", "C", "each subteam with Power", "Each subteam owns its loads; Power owns the total. Neither can finish alone."),
        ("The two issues raised on another subsystem", "C", "paired subteams", "The reviewer must name an interface and a number, which requires having understood the other subsystem."),
        ("The answer to each issue", "J", "the owning subteam", "Recorded at the subsystem level with a reason."),
    ],
    done=["Every element of every subsystem is sized, decided, or marked open with an owner and a date.", "Each subteam has raised two issues and answered those raised on it.",
          "The budget is refreshed.", "The coverage tally is on the board and photographed."],
    long=["Shorten the peer walk-through to 10 minutes each way.", "A subteam behind on coverage skips equipment comparison for minor elements and marks them open.",
          "The coverage report can be done on the board without speakers."],
    notes=["The tally of open elements is the starting list for week 5."],
)

S[5] = dict(
    title="Whole team: resolve conflicts across subsystems; prepare the PDR",
    before=["Conflict board on the wall or a shared screen (columns: the shared number or interface; owner; affected roles; options; resolution; agreed by).",
            "Systems and the team leader have listed, before class, the budget overruns, the open proposals older than a week and the open issues at mission level.",
            "Five conflict tables labelled; markers.", "PDR running order drafted."],
    rows=[
        (10, "talk", "Report-back and the conflict board", "Traffic-light results. How tonight works: harvest the conflicts, settle them at mixed tables, then prepare the PDR.", "Sit by subteam for the harvest."),
        (20, "hands-on", "Conflict harvest", "Systems and the team leader present the overruns and open proposals from the room screen. Group the posted conflicts into about five and give each a table.", "Each subteam posts up to three conflicts on the board from its open issues and proposals: the number or interface, who owns it, who is affected."),
        (50, "hands-on", "Conflict tables", "Two rounds of 25 minutes. Each table has the owner of the number, every affected role, and one person from an unaffected role as chair. Circulate; refuse a resolution that has no stated cost to someone.", "At your table: state each option and what it costs each role. Agree a resolution. Enter it in the tool as a proposal accepted by the owning role, with the reason, and log who agreed. For round two, move to a second conflict."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "", ""),
        (20, "student-led", "Resolutions and the PDR gate", "The team leader chairs. Run the PDR gate checklist on the room screen and read what it still asks for.", "Each table reads its resolution in 60 seconds. Unresolved conflicts get an owner and a date before the PDR."),
        (50, "hands-on", "PDR preparation", "Circulate with the rubric. Ask each subteam which of its decisions it would least like to be asked about; that one goes in the slides.", "Subteams: draft the PDR slides and the report section from the tool's exports. Team leader and Systems: the top-level section and the running order. Decide who speaks."),
        (15, "talk", "PDR logistics, export and homework", "The PDR is on Monday 22 February. No class on 15 February (reading week). Merged deck in Brightspace by Monday 22 February 12:00. Homework: decision log; all conflicts resolved; PDR presentation and report. The reflection template opens with tonight's notice.", "Export and save the decision log. Agree when the subteam meets before the PDR."),
    ],
    decisions=[
        ("Which conflicts matter most", "C", "subteams, then Systems and the team leader", "Limited to three per subteam, so each has to choose."),
        ("The resolution of each conflict", "C", "the owner of the number with every affected role", "A resolution is refused unless it states what it costs and to whom. It is entered by the owner, with the names of those who agreed."),
        ("Who gives margin back", "C", "Systems with the subteams", "Mass and power overruns cannot be settled by one role."),
        ("What goes in the PDR and who presents it", "J", "each subteam", "The subteam must include the decision it would least like to be asked about."),
        ("Whether the design is ready for the PDR gate", "C", "the team leader with the class", "The gate checklist is read out; each failing item gets an owner."),
    ],
    done=["Every posted conflict has a resolution entered in the tool, or an owner and a date before 22 February.", "The PDR gate checklist has been run and each failing item has an owner.",
          "Each subteam has a draft of its slides and report section, and knows its speakers and its time."],
    long=["One round of conflict tables in place of two, taking the five largest conflicts.", "PDR preparation moves to the reading-week open lab (Wednesday 17 February) and to the subteams' own time.",
          "The logistics block stays at full length: the merged-deck deadline and the running order must be heard by everyone."],
    notes=["Tonight's notice says there is no class next Monday."],
)

S[6] = dict(
    title="Preliminary Design Review: top level and each subsystem; graded presentation",
    before=["Merged PDR deck loaded (due in Brightspace at 12:00 today). Timer visible.", "The design frozen at 17:30: take a snapshot of the class mission; the room screen has it read-only for board questions.",
            "Board assignments on the door: each subteam is the review board for one other subteam (a rotation, so nobody reviews the subteam that reviews it).",
            "Board sheets printed. Rubric sheets for the instructor, one per subteam.", "If a guest reviewer is coming, a seat at the front and a copy of the rubric."],
    rows=[
        (8, "talk", "Report-back and rules", "Traffic-light results from week 5. Rules: times are strict; one speaker per slide; the assigned board asks first, then anyone.", "Sit by subteam; take your board sheet."),
        (20, "student-led", "Top level", "Mark on the rubric. Ask one question about the need and one about margins.", "Team leader and Systems present for 15 minutes: the need, the concept, the requirements, the budgets with margins, the top risks, the conflicts resolved. 5 minutes of questions."),
        (50, "student-led", "Subsystems 1 to 5", "Mark on the rubric. Keep time: 7 minutes and 3 of questions each.", "Mission analysis, Payload, Power, AOCS, Comms and data handling present in turn. The assigned board asks the first question and writes down actions."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "", ""),
        (40, "student-led", "Subsystems 6 to 9", "As before.", "Thermal, Structures, Propulsion, Cost and risk present in turn, 7 minutes and 3 of questions each."),
        (12, "hands-on", "Board caucus", "Circulate; ask each board for the evidence behind its actions.", "Each board agrees two actions for the subteam it reviewed and enters them in the tool as issues at that subsystem's level."),
        (25, "hands-on", "Answer the actions", "Circulate. Tell the team leader and Systems which top-level points to answer in the report.", "Each subteam answers the actions raised on it: fix now, or record the plan and the owner. Update the report section."),
        (10, "talk", "Reflection, what comes next, homework", "Due Thursday 25 February 23:59: the PDR report (one team document) and the individual reflection, which also asks for feedback on the design tool and the course so far. Watch the introduction to operations videos. Next week operations training starts.", "Export the decision log for your own records (it is evidence for the portfolio)."),
    ],
    decisions=[
        ("What to show in seven minutes", "J", "each subteam", "Prepared in week 5; the rubric rewards the decision defended, with its alternatives, over coverage of every screen."),
        ("The two actions for the subteam you reviewed", "C", "each board", "Limited to two, each with its evidence, entered at the subsystem level."),
        ("Fix now or plan", "J", "each subteam", "Each action gets a disposition with a reason."),
        ("How the top level answers questions on margins", "C", "team leader, Systems, the subteams concerned", "Questions on a margin are passed to the role that owns the number."),
    ],
    done=["Every subteam has presented and been marked.", "Each subteam has two actions entered in the tool and a disposition for each.",
          "Everyone knows what is due on Thursday and has the reflection template."],
    long=["If a subteam overruns, its question time is cut; presentations are never cut short by the next subteam's time.",
          "If the evening is 10 minutes behind at the break, shorten the \"Answer the actions\" block; the answers go in the report.",
          "With fewer than nine domain roles in the room, give the freed time to questions."],
    notes=["Hands-on work in the tool is short tonight (37 minutes). The review itself is run by the students: presenting or sitting on a board for 110 minutes.",
           "Presentation marks and the board's actions are returned within a week."],
)

S[7] = dict(
    title="Operations training starts: the mission, the tools, roles assigned, the first pass",
    before=["Timetable slot of kind `sim` for the class, 17:30 to 20:30, configuration `eosat1`, breakpoint `card-LEOP-001`. Check at 17:00 that the simulator is up.",
            "Teams Garnet and Grey and the positions decided from the PDR subteams and the reflections; entered in the registry but not yet visible to students.",
            "Voice loop tested. Wall display on the room screen.", "Printed: LEOP-001 card, first-pass log template, the positions sheet.",
            "PDR results summary (three strengths, three things operations will test)."],
    rows=[
        (10, "talk", "Report-back and PDR summary", "Traffic-light results. PDR summary. What changes tonight: from designing a mission to flying one.", "Sit anywhere."),
        (20, "talk", "The mission we fly", "EOSAT-1 and how it relates to the class design (what is the same, what differs and why). Phases: LEOP, commissioning, routine. What a pass is. Why operators follow cards.", "Note one decision from your design that you expect to meet again in operations."),
        (35, "hands-on", "Tool hunt", "Hand out the list of eight things to find (a telemetry value, an alarm limit, the next pass time, the command stack, a procedure card, the wall, the logbook, the voice loop). Circulate.", "In pairs, signed in to the tools: find each item in mission control, the planner or the wall, and write where it is. Swap who drives halfway."),
        (15, "hands-on", "Teams, positions, observers", "Publish the teams and positions. Each position has one or more operators and, from the other team, one or more observers. Voice check by position.", "Sit with your team at your position. Claim your desk. Find your observer or the operator you observe. Say your position on the loop."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Reload `card-LEOP-001`.", ""),
        (15, "talk", "LEOP-001, read through", "Read the card aloud with the class: entry state, each step, the expected telemetry, the exit state. Practise one go/no-go poll with the Garnet Flight Director.", "Follow on the card; mark the steps that belong to your position."),
        (35, "hands-on", "First pass: Garnet on console", "Run the simulator. Coach on the loop only when the team is stuck for more than a minute. No failures tonight.", "Garnet flies LEOP-001: acquisition of signal, boot, first telemetry. Grey observes at the matching position and writes timed comments. Everyone starts the first-pass log."),
        (25, "hands-on", "First pass: Grey on console", "Reload the breakpoint. Same pass.", "Grey flies LEOP-001. Garnet observes and comments."),
        (10, "hands-on", "First-pass log and homework", "Homework: the first-pass log, due Thursday 4 March 23:59; the second set of introduction to operations videos.", "Finish the notes for your first-pass log while the pass is fresh. Export your console log and your observer comments."),
    ],
    decisions=[
        ("Go or no-go for the pass", "C", "the Flight Director with every position", "Each position answers from its own display, with the value it is looking at."),
        ("When to send the boot command", "J", "TT&C and FDIR / Systems, on the Flight Director's go", "The card gives the condition; the operators must judge that it is met from live telemetry."),
        ("Who commands, who reads, who logs at a shared position", "C", "the operators of each position", "Agreed before the pass and noted in the first-pass log."),
        ("What is worth a timed comment", "J", "each observer", "The observer writes what happened and its effect, with the time."),
        ("Finding things in the tools", "T", "pairs", "Clicking around by design; it is orientation."),
    ],
    done=["Everyone knows their team, position, and who observes whom.", "Both teams have flown LEOP-001 once and observed it once.",
          "Everyone has notes for the first-pass log and has exported a console log or observer comments."],
    long=["Cut the mission talk to 12 minutes; the videos cover the rest.", "If the first pass overruns, the second team flies a shortened pass from acquisition of signal to first telemetry.",
          "If the simulator fails to start, run the tool hunt against recorded telemetry and move the first pass to the start of week 8; the first-pass log is then due with week 8's homework."],
    notes=["The portfolio briefs open with this week's material."],
)

S[8] = dict(
    title="LEOP walkthrough with both teams; known contingencies (1)",
    before=["Timetable slot of kind `sim`, 17:30 to 20:30, `eosat1`, breakpoint `card-LEOP-001`; breakpoints `card-LEOP-004` and `card-LEOP-005` in the library.",
            "Failure scenarios ready: `ttc_no_tm_at_aos` (card CTG-019) and `eps_undervoltage` (card CTG-001).", "Printed LEOP cards in flight order and the two contingency cards.",
            "Feedback on the first-pass logs (class-level, two minutes)."],
    rows=[
        (10, "talk", "Report-back and plan", "Traffic-light results. First-pass log feedback. Tonight: all of LEOP in flight order, the teams alternating by block, then two known contingencies.", "Sit at your position."),
        (30, "hands-on", "Block A: Garnet flies LEOP-001 and LEOP-002", "Start from `card-LEOP-001`. Coach only on request from the Flight Director.", "Garnet: first acquisition and the initial health check. Grey observes with timed comments."),
        (30, "hands-on", "Block B: Grey flies LEOP-004 and LEOP-007", "Load `card-LEOP-004`.", "Grey: solar array verification and sequential power-on. Garnet observes."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Load `card-LEOP-005`.", ""),
        (35, "hands-on", "Block C: Garnet flies LEOP-005, LEOP-006 and LEOP-003", "Speed the simulator through the quiet stretches of Sun acquisition if the instructor controls allow it.", "Garnet: monitor the Sun acquisition, set the clock, check the orbit and declare the end of LEOP. Grey observes."),
        (25, "hands-on", "Contingency 1: Grey, no telemetry at pass start", "Load `card-LEOP-002` with `ttc_no_tm_at_aos`. Say only that the pass has started.", "Grey works card CTG-019: is the fault on the ground or on the spacecraft? Garnet observes."),
        (25, "hands-on", "Contingency 2: Garnet, under-voltage", "Inject `eps_undervoltage` after LEOP-007. Say nothing.", "Garnet works card CTG-001: confirm the cause before shedding loads. Grey observes."),
        (10, "hands-on", "Export and homework", "Homework: decision log (operations), observation log, the console video for your position and the LEOP card videos.", "Export the console log and the observer comments. Note the two decisions you will write up."),
    ],
    decisions=[
        ("Go or no-go at each card", "C", "the Flight Director with every position", "Each position answers with the value it read."),
        ("Is the spacecraft healthy enough to power on the next load", "C", "Power and Thermal, FDIR / Systems, Flight Director", "The card gives limits; the telemetry is live and moves."),
        ("Ground or spacecraft (CTG-019)", "C", "TT&C with the Flight Director and FDIR / Systems", "No hint is given; the team must rule out causes in order."),
        ("Shed loads now or confirm the cause first (CTG-001)", "J", "Power and Thermal, on the Flight Director's decision", "A real trade between time and information."),
        ("When to declare the end of LEOP", "C", "the Flight Director with every position", "Exit criteria read from the card and checked position by position."),
        ("Stepping through a card when nothing is wrong", "T", "the operators", "It can become reading aloud. The operator states the expected value before sending each command, and the observer notes whether it matched."),
    ],
    done=["Every LEOP card has been flown once by one of the teams and observed by the other.", "Each team has worked one contingency card.",
          "Everyone has exported a console log or observer comments."],
    long=["Block C: jump to `card-LEOP-006` and talk through LEOP-005 from the wall display.", "If only one contingency fits, run CTG-019 with a mixed crew (Flight Director and TT&C from Grey, the other positions from Garnet).",
          "Do not shorten the export block."],
    notes=["Optional practice slots this week: Garnet on Wednesday, Grey on Thursday (if confirmed)."],
)

S[9] = dict(
    title="Commissioning walkthrough with both teams; known contingencies (2)",
    before=["Timetable slot of kind `sim`, 17:30 to 20:30, `eosat1`, breakpoint `card-COM-001`; breakpoints `card-COM-004`, `card-COM-005`, `card-COM-009` and `card-COM-012` in the library.",
            "Failure scenarios ready: `rw_bearing` (card CTG-007), `fpa_overtemp` (card CTG-004). A telecommand rejection is produced by hand for CTG-030.",
            "Printed commissioning cards in flight order and the three contingency cards.", "Clocks changed on 14 March: check the timetable slot shows 17:30 local."],
    rows=[
        (10, "talk", "Report-back and plan", "Traffic-light results. Tonight: commissioning. Five cards are flown, the others are read from their entry and exit states. Grey starts on console.", "Sit at your position."),
        (30, "hands-on", "Block A: Grey flies COM-001", "Start from `card-COM-001`. At the end, read COM-002 from its entry and exit states in three minutes.", "Grey: the power subsystem checkout. Garnet observes with timed comments."),
        (30, "hands-on", "Block B: Garnet flies COM-004", "Load `card-COM-004`. Read COM-003 afterwards.", "Garnet: the actuator checkout. Grey observes."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Load `card-COM-005`; arm `rw_bearing`.", ""),
        (30, "hands-on", "Block C: Grey flies COM-005, with a wheel anomaly", "Inject `rw_bearing` during the mode transitions. Say nothing.", "Grey: the mode transitions, then card CTG-007 when the wheel misbehaves. Garnet observes."),
        (30, "hands-on", "Block D: Garnet flies COM-009 and COM-010, with an over-temperature", "Load `card-COM-009`. Inject `fpa_overtemp` after the cooler is on.", "Garnet: payload power-on and cooler activation, then card CTG-004. Grey observes."),
        (20, "hands-on", "Block E: mixed crew flies COM-012", "Load `card-COM-012`. Reject one telecommand by hand. Flight Director, TT&C and Payload from Grey; the other positions from Garnet.", "First light, with card CTG-030 when the command is rejected. Those not on console observe."),
        (15, "hands-on", "Simulation briefing, export and homework", "On 22 March Garnet is on console for the whole session and Grey observes; on 5 April they swap. No class on 29 March. Hand out the simulation brief and the observer critique brief. Homework: decision log, observation log, the commissioning videos and the simulation briefing video.", "Export the console log and the observer comments."),
    ],
    decisions=[
        ("Is the subsystem commissioned", "C", "the lead position with the Flight Director", "Each card ends with a declaration that someone has to make and justify from telemetry."),
        ("Continue the mode transitions or stop (CTG-007)", "C", "Flight Dynamics, FDIR / Systems, Flight Director", "The anomaly arrives without warning in the middle of a card."),
        ("Switch the cooler off or wait (CTG-004)", "J", "Payload and Power and Thermal", "The temperature trend has to be read against the limit and the time left in the pass."),
        ("Resend, investigate or abandon a rejected command (CTG-030)", "J", "FDIR / Systems and the commanding position", "The verification report has to be read; resending without reading it is the click-through to avoid."),
        ("How a mixed crew divides the work", "C", "both teams", "Positions from two teams must agree their calls in two minutes."),
    ],
    done=["COM-001, COM-004, COM-005, COM-009, COM-010 and COM-012 have been flown; the other commissioning cards have been read from their entry and exit states.",
          "Each team has worked at least one contingency card tonight.", "Everyone knows whether they are on console or observing on 22 March, and what each role must hand in."],
    long=["Drop block E and give its 20 minutes to blocks C and D.", "If a contingency consumes a block, stop the card where it is and debrief for three minutes; the card need not be finished.",
          "The briefing block stays at full length."],
    notes=["Optional practice slots this week: Grey on Wednesday, Garnet on Thursday (if confirmed)."],
)

def sim_week(n, ops, obs, start_bp, phase, date_next, extra_note):
    return dict(
        title=f"Simulation {n - 9}: team {ops} on console, team {obs} observing; failures injected",
        before=[f"Timetable slot of kind `sim` for team {ops.lower()}, 17:30 to 20:30, `eosat1`, breakpoint `{start_bp}`. Check at 17:00.",
                "Failures chosen from the menu in `schedule.yaml` and written on a card only the instructor sees; none in the first 25 minutes; at most one open at a time for the first hour.",
                f"Registry: team {ops} as operators, team {obs} as observers on the matching positions.", "Rubric sheets, one per position. Voice loop tested. A paper copy of every card in the room.",
                "A way to pause the simulator for the break (or a relief plan agreed with the Flight Director)."],
        rows=[
            (15, "talk", "Report-back, briefing, desks", f"Traffic-light results. Briefing in five minutes: the phase is {phase}, the session runs to 20:05, the instructor is the ground-station network and the mission manager and answers only in those roles.", f"{ops}: claim desks, voice check, Flight Director runs the first poll. {obs}: open the observer view of your position and the observation log."),
            (80, "hands-on", "On console, part 1", "Inject failures from the card. Mark the rubric by position. Answer as the ground network or mission manager only.", f"{ops} flies. {obs} observes and writes timed comments."),
            (10, "break", "Break", "Pause the simulator. Note the time on the wall.", "Operators leave the consoles; no discussion between the teams."),
            (50, "hands-on", "On console, part 2", "Continue. The last failure is injected no later than 19:45. At 20:00 ask the Flight Director for a handover note.", f"{ops} flies and closes with a handover note at 20:05. {obs} observes."),
            (20, "student-led", "Hot debrief", "Chair. Operators speak first (what we saw, what we did, what we would do again). Then one observer per position, one minute each: one thing done well, one to change. Reveal the failures injected.", "Speak for your position. Listeners add nothing that has already been said."),
            (5, "survey", "Traffic-light survey, export, homework", f"{ops}: decision log from the live session with the console log. {obs}: the observer critique report. Both due Thursday 23:59. {extra_note}", "Answer the survey. Export before you leave."),
        ],
        decisions=[
            ("Go or no-go at every pass and card", "C", "the Flight Director with every position", "Each position answers with a value."),
            ("What is wrong, and how sure are we", "C", "the position that sees it first, FDIR / Systems, the Flight Director", "Failures are not announced; symptoms appear in telemetry."),
            ("Act now or gather more information", "J", "the Flight Director", "Every failure on the menu has a cost for waiting and a cost for acting on the wrong cause."),
            ("Which card applies", "J", "the lead position", "Some symptoms fit two cards."),
            ("What to hand over", "C", "the Flight Director with every position", "The handover note must let another team continue without asking questions."),
            ("What to say in the critique", "J", "each observer", "The report needs evidence with times, and a recommendation the operators could act on."),
        ],
        done=[f"Team {ops} has flown the whole session and written a handover note.", f"Every member of team {obs} has an observation log with timed comments.",
              "The hot debrief has been held and the injected failures revealed.", "Logs are exported."],
        long=["The debrief is protected: stop the simulation at 20:05 whatever its state.", "If the simulator fails for more than 15 minutes, reload the last saved breakpoint and tell both teams the time lost; do not extend the evening.",
              "If the team is overwhelmed, hold the next failure; if it is idle for 15 minutes, bring one forward."],
        notes=[f"Hands-on time is 130 minutes for both teams: {ops} on console, {obs} in the observer view.", extra_note],
    )

S[10] = sim_week(10, "Garnet", "Grey", "card-LEOP-001", "LEOP, from first acquisition", "5 April",
                 "No class on 29 March (Easter break); the next class is on 5 April, when the teams swap. The week 12 mission-review brief opens with tonight's notice.")
S[11] = sim_week(11, "Grey", "Garnet", "card-COM-001", "commissioning, from the power subsystem checkout", "12 April",
                 "For 12 April each team prepares a 15-minute mission review; slides in Brightspace by Monday 12 April 12:00.")

S[12] = dict(
    title="Two mission reviews; course review; the Master of Systems Engineering; skills against the outcomes; the portfolio",
    before=["Both teams' slides loaded (due in Brightspace at 12:00 today). Timer visible.", "Rubric sheets for the mission review.",
            "Boards or large sheets for the course review: \"keep\", \"change\", \"add\", each split into design weeks, operations weeks, tools.",
            "Skills self-review sheets printed. Students bring their exported decision logs.", "MSE overview deck (15 minutes).", "No simulator tonight; the design tool and the mission-control archives are open read-only."],
    rows=[
        (10, "talk", "Report-back and order", "Traffic-light results from week 11 and across the term (one chart). Order of the evening.", "Sit by team."),
        (20, "student-led", "Mission review: Garnet", "Mark on the rubric. One question from the instructor, the rest from Grey.", "Garnet presents for 15 minutes: the simulation it ran, what worked well or badly as a team. 5 minutes of questions."),
        (20, "student-led", "Mission review: Grey", "As above, questions from Garnet.", "Grey presents for 15 minutes. 5 minutes of questions."),
        (25, "student-led", "Review of the course", "Mixed groups of 5 across both teams. Collect the sheets. Close by naming two things you will change next time because of what is on them.", "Write on the boards: what to keep, what to change, what to add, for the design weeks, the operations weeks and the tools. Then mark the three items you most agree with."),
        (5, "survey", "Traffic-light survey (last)", "As every week, plus one question on the survey itself.", "Answer."),
        (10, "break", "Break", "", ""),
        (20, "talk", "The Master of Systems Engineering", "15 minutes: the programme, its outcomes and the five levels, where this course sits in it. 5 minutes of questions.", "Listen; note which outcomes you think you worked on most."),
        (35, "hands-on", "Skills against the outcomes", "Circulate. Ask for the evidence behind any level 4 claimed.", "With your decision logs open: on the self-review sheet, place yourself on the level scale for each outcome row the course assessed, and name one piece of evidence from your logs for each. Compare with a partner for the last 10 minutes."),
        (25, "hands-on", "The portfolio", "10 minutes on the two briefs (GNG 3100: a review of all the decisions you submitted; SYS 5186: a critical, literature-informed review from a systems-engineering perspective) and the rubric. Then circulate.", "15 minutes: start the outline. GNG 3100: choose the decisions you will review and group them. SYS 5186: write your question and name three sources (the course textbooks count)."),
        (10, "talk", "Close", "Due date: Thursday 22 April 23:59 in Brightspace. What happens to accounts and exports after the course. Course evaluation. Thanks.", "Export anything you still need from the tools."),
    ],
    decisions=[
        ("What the team says about itself", "C", "each team", "The brief asks for what worked badly as well as what worked well, with evidence from logs and observer reports."),
        ("What the course should keep, change, add", "C", "mixed groups", "Three marks per person force a ranking."),
        ("Where I sit on each outcome row", "J", "each person", "Each level claimed needs a piece of evidence from the person's own logs."),
        ("Which decisions (GNG 3100) or which question (SYS 5186) the portfolio is built on", "J", "each person", "Started in class so that nobody leaves without an outline."),
    ],
    done=["Both teams have presented and been marked.", "The course-review sheets are collected.", "Every student has a filled self-review sheet and the start of a portfolio outline.", "Everyone knows the portfolio deadline."],
    long=["Cut the MSE overview to 10 minutes.", "If the reviews overrun, shorten the course review to 15 minutes; keep the skills and portfolio blocks whole.", "The close needs 5 minutes at least: the deadline must be said aloud."],
    notes=["Hands-on work is 60 minutes tonight; with the reviews and the course review, students lead 125 of the 180 minutes."],
)
