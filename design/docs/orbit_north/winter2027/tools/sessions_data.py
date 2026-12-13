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
    title="Introductions, Canada in space, set-up, the class chooses the mission need, alternatives, \"Create mission and start design\"",
    before=["Class list uploaded and accounts sent (runbook, before term).", "Room screen on design.c2o.live, signed in as instructor, on the start page (Start a design study, Create New Mission). In the registry, the class mission and a prepared set that puts everyone in Customer (runbook, weekly routine).",
            "Printed: the sheet of candidate mission needs (one per person; it has been on the course site since 4 January), the mission need worksheet (one per table), the set-up guide (one per table). Blank cards for needs the tables add, and two sticky dots per person.",
            "Tables of 4 or 5, mixed by background as far as the class list allows."],
    rows=[
        (10, "talk", "Welcome", "Land acknowledgement, who I am, the arc of the 12 weeks on one slide, how each Monday runs (a large block of work in the tools, a break, a notice at 20:45, homework due Thursday 23:59 in Brightspace). Explain the traffic-light survey.", "Listen; find the course site on a phone or laptop."),
        (20, "student-led", "Introductions", "Run the line-up: by background (mechanical, electrical, software, science, other), then by how much space experience. Form tables of 4 or 5 that mix the line.", "In pairs for 3 minutes each way: name, programme, one thing you want from the course. Introduce your partner to the table."),
        (20, "talk", "Canada in space", "15 minutes on past, present and emerging Canadian space activity (deck L01, shortened; the deck is shown in class and is not posted). End on the candidate needs of the sheet, one line each. 5 minutes of questions.", "Note one organisation you had not heard of; it becomes a stakeholder candidate later."),
        (25, "hands-on", "Set-up", "Circulate with a second helper if available. Fix accounts on the admin page. At minute 20, ask every table for a thumbs-up per person.", "Sign in to communiversity.studio, to c2o.live (set the second factor), and to Brightspace. Open design.c2o.live, enter your name, choose EN or FR in the bar, open the logbook on the right (Alt+L) and save a first entry in its Now box (\"I am signed in\"). Help your neighbour before raising a hand."),
        (5, "survey", "Traffic-light survey", "Green, amber or red on pace, clarity and set-up, with one line of comment. Paper slips or the Brightspace anonymous survey.", "Answer."),
        (10, "break", "Break", "Read the slips; fix any account still failing. Put the candidate needs on the wall, one sheet each, with room for dots.", ""),
        (8, "talk", "How we choose the need", "State the rule of the evening: the class chooses the need its mission answers, and I do not vote. Read the four steps from the sheet (raise, speak, vote, confirm). Say what the class must hold by 20:20: a need statement, the alternatives considered, a mission created.", "Have the sheet of candidate needs open; mark the two you find most worth a mission."),
        (22, "hands-on", "Choosing the need", "Step 1, raise (6 minutes): each table may add one need of its own on a card (who needs it, what they lack today, no solution named) and posts it beside the sheet's candidates. Step 2, speak (7 minutes): one voice per candidate that anyone wants to keep, 45 seconds each, answering \"who would notice if this did not exist?\". Step 3, vote (4 minutes): two dots per person, on two different needs. Step 4, confirm (5 minutes): for the two needs with most dots, one voice for and one against each, then a show of hands between the two. On a tie the table that proposed neither decides. Write the result, the count and the runner-up on the room screen.", "Add a need if your table has one. Speak for a need in 45 seconds if you want it kept. Place your two dots. Vote between the last two. Note on the worksheet the need the class chose and the one you would have chosen, with your reason."),
        (20, "hands-on", "The need, stated", "Circulate. Push every table from solutions back to needs. At minute 15 collect one need statement per table on the board and merge them into the class statement with the room.", "With the mission need worksheet, for the chosen need: write it in one sentence, list who needs it, the three needs that matter most, and the stakeholders (including one who could stop the mission). Each person notes the table's choices and reasons on the worksheet; they go into the logbook once the class mission exists (20:05)."),
        (18, "hands-on", "Alternatives", "Give each table one approach to defend: one small satellite; a constellation; an aircraft or drone campaign; ground sensors; buying commercial data. After the pitches run a vote by hands, then ask two people why they voted as they did. Record the class decision and its reasons on the room screen.", "8 minutes to build the case for the approach you were given, with its weakest point stated. 90 seconds per table to pitch. Vote. Note the decision and the alternative you would have chosen yourself on the worksheet."),
        (14, "hands-on", "Create mission and start design", "On the room screen, Create New Mission: enter the need statement and the stakeholders from the board (steps 1 and 2), the alternative the class chose (step 3), then the three choices of step 4: spacecraft type, orbit type, launch option. Take one proposal per choice from the tables assigned to it, ask for an objection, then enter it. Press \"Create Mission & Start Design\". Say that all three can be revised later (the owning role changes them; anyone else writes a proposal). Then Seats, Roles: Copy roles from the registry (everyone in Customer), and set the task list's week to 1. Save one entry in the Now box on the room screen: the need chosen, the candidates considered, the count of the vote, the reason given in the room.", "Tables 1 and 2 propose the spacecraft type, 3 and 4 the orbit type, 5 and 6 the launch option, each using the supporting material linked from the page. Then everyone opens the class mission (start page, Join Active Study) and checks that the seat bar shows Customer."),
        (8, "hands-on", "Export and homework", "On the room screen, once: Seats, Decision log, Mine, this week's dates, the AI-use line under each decision, Download PDF (the file comes named). Then the homework: readiness form, decision log, MCR slides (5 slides, 1 minute, individual), all in Brightspace by Thursday 14 January 23:59; the required videos for week 2 are listed first in its section.", "In the class mission, save three entries in the Now box: the need the class chose (and the one you would have chosen), the approach chosen (and the one you would have chosen), the three choices at Create mission with your view of each. Then Seats, Decision log, Download PDF; keep the file name it comes with."),
    ],
    decisions=[
        ("Which need the mission answers", "C", "the class", "Nothing is handed down: candidates are raised, spoken for, voted on with two dots each and confirmed between the last two. Each person records the choice and their own, with a reason."),
        ("The need statement and the three needs that matter most", "C", "each table, then the class", "No template text is offered. The worksheet asks who would notice if the mission did not exist, which rules out a sentence that only names a satellite."),
        ("Which alternative approach to pursue", "C", "the class", "Each table defends an approach it did not choose and must state its weakest point; the vote is followed by reasons from two voters."),
        ("Spacecraft type", "J", "tables 1 and 2, class confirms", "On the page this is one click. It becomes a decision because the table must say which need drives it and what would make the class revisit it."),
        ("Orbit type", "J", "tables 3 and 4, class confirms", "Same treatment: the proposal names the need served (revisit, latitude coverage, resolution) and the cost to another choice."),
        ("Launch option", "J", "tables 5 and 6, class confirms", "The proposal names what the option fixes for Structures and the schedule."),
        ("Signing in, choosing a language, opening the class mission as Customer", "T", "each person", "Clicking through. Left as it is; it is set-up."),
    ],
    done=["Every student can sign in to the course site, c2o.live and Brightspace (or is on the instructor's fix list with a time).",
          "The class has chosen its mission need in the room; the choice, the count and the runner-up are on the room screen and in the class mission's logbook.",
          "A need statement, a list of stakeholders and the alternatives considered are recorded, with reasons, in each student's logbook.",
          "The class mission exists in SpaceCDF with spacecraft type, orbit type and launch option chosen and nothing else.",
          "Every student has downloaded a decision log once (Seats, Decision log, Download PDF) holding the need, the approach and the three choices."],
    long=["Shorten the Canada talk to 10 minutes; the video V-DES-01 covers the rest.",
          "If set-up overruns, keep going through the break for those affected and start the choice of the need on time.",
          "If the choice of the need runs over, skip step 4 when one need has a clear lead in dots, and say so.",
          "If the alternatives run over, cut the pitches to 60 seconds and keep the vote.",
          "The create-mission step is the one that cannot move to next week. If 20:15 arrives without it, take the three proposals without discussion, press the button, and open week 2 by revisiting them."],
    notes=["The MCR brief and its video open with tonight's notice. Write the chosen need into the notice's marked line before 20:45.",
           "Collect the tables' need worksheets and the cards of added needs; they show who was quiet.",
           "Tool gap G1: a logbook entry saved before the class mission exists is not copied into the mission's decision log. That is why the choice is noted on the worksheet first and saved in the Now box after 20:05."],
)

S[2] = dict(
    title="MCR presentations; everyone as customer; mission and segment levels; non-space segments together; simple trades",
    before=["Merged MCR deck built by the instructor from the Brightspace uploads (runbook, Friday before class): one file, 5 slides per person, in the running order, auto-advance every 12 seconds.",
            "Running order posted on the course site by Sunday evening and on the door.", "A visible countdown timer. A second laptop as spare.",
            "Roles for weeks 3 to 5 decided from the readiness forms. In SpaceCDF, Seats, Roles: assign the design roles, Save the current roles with Apply at 19:20, then Customer, Put everyone in. Set the task list's week to 2 (Week the class is on).",
            "A listening sheet per person (two columns: needs I also had; needs I did not have)."],
    rows=[
        (5, "talk", "Report-back and rules", "Traffic-light results from week 1 and what changes because of them. MCR rules: one minute, the slides advance by themselves, the next speaker waits at the front, no questions until the end.", "Find your place in the running order."),
        (30, "student-led", "MCR presentations", "Thirty minutes for about 15 speakers: one minute each and under a minute of changeover. Keep the timer. Mark each person on the marking guide (four rows, three levels, about 20 seconds of marking during the next changeover). Do not comment between speakers.", "Present your five slides in one minute. While others present, fill the listening sheet: needs you also had, needs you did not have."),
        (10, "student-led", "What we heard", "Ask for the needs heard most often and the ones only one or two people raised. Write both lists on the board. Name the stakeholders nobody mentioned.", "Call out from the listening sheet. Each table picks one stakeholder group to speak for in the next block."),
        (35, "hands-on", "Everyone as Customer", "Everyone holds the Customer role. Give each table a stakeholder group. At minute 18 show the list on the room screen and run the merge: duplicates combined, each need has an owner group. Enforce the limit of three must-have needs per table (the tool has the must-have flag and no limit, so the count is yours to keep).", "Task list: Write the needs of your stakeholder group (Requirements, level Stakeholder need). Enter the group's needs, each with a measure; three may be marked must-have. Then Merge and rank the needs as a class: read another table's needs and object to one. Save in the Now box what you ranked first and why."),
        (15, "hands-on", "Say how each need will be checked", "Still as Customer. On the room screen, once: open a need, its verification, the suggestion; accept it, change it or discard it; write the criterion from the measure. A must-have need also needs a check at acceptance or in orbit. Record the class decision D-4.2-METHODS when the list is complete.", "Task Say how each need will be checked: for each need of your group, open its verification and accept, change or discard the suggestion; write the pass criterion from the need's measure. Give every must-have need a path to acceptance or orbit."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "At 19:20 the saved role set applies by itself (or Seats, Roles, Prepared assignments, Apply now). Check on one student's screen that the seat bar shows the new role and the task list its first week 2 task.", ""),
        (10, "talk", "Roles, and the mission level", "Announce the subteams (2 to 4 people per role). On the room screen: the task list (Open this task, Done when, Record the decision), Show everything at its foot, and how a role proposes a change to a value another role owns (Seats, Proposals, Write a proposal; accept, reject or counter-propose with a reason).", "Sit with your subteam. Check your role in the seat bar; if it is missing, Seats, Roles, Join this role."),
        (30, "hands-on", "Mission and segment blocks, modes, requirements", "Group the subteams into four segment tables: space, ground, launch, users and operations. Circulate. At minute 20 put the block diagram on the room screen and ask each table what it added.", "At your segment table, from your task list: Say what the mission and each segment must do (Blocks, Functions); Name the modes of the mission (Mission analysis); Say what the payload must see (Payload, with the Customers); Turn needs into mission requirements, each with how it will be checked (Systems, team leader); Define the launch, user and operations segments; Define the ground segment together (Mission analysis, Comms). The ground, launch and user segments are defined now, by everyone at those tables together, and stay defined."),
        (22, "hands-on", "Simple trades", "Run the orbit trade with the whole room. Mission analysis drives on the room screen (task Trade the operational orbit; it opens once Payload and the Customers have confirmed their inputs under Analyses with This is ours or Accept the default): Evaluate Orbit Options, tick the options the tables nominated (two to eight of A to H), Compare these in a trade, enter the criteria and the weights set by show of hands in Decide, then Record the decision. Ask who disagrees with the result. If time allows, the ground-station trade the same way (Define the ground segment together).", "Nominate options and a criterion with a reason. After the result, save in the Now box whether you agree with the score and why; other roles may also run Run a simple trade study of your own."),
        (8, "hands-on", "Decision log and homework", "Homework: decision log; watch the introduction video for your subteam. Say which roles the others should watch by week 4.", "Task Check and download your decision log: Seats, Decision log, add the AI-use line, Download PDF."),
    ],
    decisions=[
        ("How to present the mission in one minute", "J", "each person", "Individual and prepared at home; five fixed headings stop it from becoming a tour of the tool."),
        ("Which needs are must-have (three per stakeholder group)", "C", "each table, challenged by another", "Entering needs is typing. The limit of three and the objection from another table turn it into a ranking that has to be defended."),
        ("The measure attached to each need", "J", "each table", "A need without a number is sent back by the instructor at the merge."),
        ("How each need will be checked (D-4.2-METHODS)", "J", "each table as Customer", "The tool offers a method; accepting it unread is the click to avoid. The criterion has to be written from the need's own measure, and a must-have need has to reach acceptance or orbit."),
        ("The blocks and modes of each non-space segment", "C", "the segment tables", "Defined once, together, because no subteam owns them afterwards."),
        ("Which orbit options to compare, and the criteria weights", "C", "the class", "Accepting the tool's default set would be a click. Each table must nominate a subset and a criterion, and the weights are set in the room. The trade holds only the ticked options, and the decision record lists the same ones."),
        ("Whether to accept the trade score", "J", "each person, in the log", "The log entry asks for agreement or disagreement with a reason."),
    ],
    done=["Every student has presented (or has a recorded slot for a late presentation).", "The customer needs are entered, merged and ranked, each with a measure and with how it will be checked.",
          "The mission and segment blocks, modes and top requirements exist; the ground, launch and user segments are defined.",
          "The orbit trade has been run on a chosen subset and its result recorded with the dissent.", "Every student knows their subteam for weeks 3 to 5."],
    long=["Presentations: the block holds about 15 speakers, and 20 with strict changeovers. Above that see the table of class sizes below.",
          "If the customer block runs over, skip the cross-table objection and do it in the first ten minutes of week 3.",
          "If the verification step runs over, each table finishes its must-have needs in class and the others before Thursday; the task stays open.",
          "The trades block absorbs the delay: run the orbit trade only, and leave the ground-station trade to Mission analysis in week 3.",
          "The segment block cannot be dropped: the non-space segments must be defined tonight."],
    notes=["The subteam list goes into tonight's notice.", "MCR marks are returned in Brightspace within a week."],
    card=("Student task card, week 2", [
        "Present your five slides in one minute. While others present, fill the listening sheet.",
        "As Customer, task Write the needs of your stakeholder group: enter its needs, each with a measure.",
        "Mark three needs as must-have. Read another table's list and object to one of theirs.",
        "Say how each need will be checked: accept, change or discard the suggestion, and write the criterion from the measure.",
        "After the break, sit with your subteam; your new role shows in the seat bar.",
        "At your segment table, follow your task list: blocks, modes, three requirements.",
        "For the orbit trade, nominate up to three options and one criterion, with a reason.",
        "Save every choice with its reason in the logbook's Now box as you go. Before you leave: Seats, Decision log, Download PDF.",
    ]),
)

S[3] = dict(
    title="Space-segment subteams, part 1: requirements and their verification, first sizing, first budget, the licences",
    before=["Room laid out by subteam, with Systems and the team leader at a central table.", "The room screen shows the mission budget view (Systems signs in there).",
            "Task list set to week 3 (Week the class is on); one role's first task checked on the room screen. The level follows the week (System / element).", "MCR feedback summary ready (three things done well across the class, three to work on)."],
    rows=[
        (10, "talk", "Report-back and MCR feedback", "Traffic-light results. The MCR summary. Tonight's aim: each subteam ends with requirements that say how they will be verified, a first sizing with two options, and its numbers in the budget.", "Sit by subteam."),
        (12, "talk", "Working in a role", "On the room screen, as Power: Read what your subsystem must do; Put your own numbers in (mass and power on the block, then This is ours under Analyses); Size it, then compare a second option (the analysis says what it is for, what it reads and what it produces, and runs once its inputs are confirmed; Compare a second option); Write a proposal for a value another role owns; the logbook's Now box.", "Follow on your own screen; open your first task."),
        (55, "hands-on", "Subteam block 1", "Circulate with one question per subteam: \"which number are you waiting for, and from whom?\" Send people to ask in person. Systems and the team leader watch the budget and the open proposals.", "Your task list, in order: Read what your subsystem must do (write the two requirements that are missing); Put your own numbers in; Choose the architecture of your subsystem; Size it, then compare a second option. Save each choice in the Now box. Where you need a number from another role, Write a proposal or go and ask."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Look at the budget roll-up; pick the two largest surprises for the stand-up.", ""),
        (12, "student-led", "Stand-up", "Keep time: 60 seconds per subteam. Write the \"we need\" items on the board with the name of the role that owes them.", "One speaker per subteam: one number we produced, one number we need and from whom."),
        (20, "hands-on", "Define verification for your requirements", "On the room screen, as Systems: the verification matrix and its gaps. Ask one subteam aloud why a test and why at that level. Systems watches the roll-up of the system requirements.", "Task Define verification for your requirements: for each requirement of your subsystem, the method, the level, the stage and the pass criterion from its measure. A requirement that cannot be verified as written is rewritten or marked so, with the reason."),
        (43, "hands-on", "Subteam block 2", "Circulate. Look for subteams that accepted every suggestion; ask what they rejected and why. Sit with the team leader at the Comms and Payload tables for their licensing tasks. Help Systems run the first roll-up at minute 30.", "Answer what other roles sent you (Seats, Proposals: Accept, Reject or Counter-propose, each with a reason). Compare your two options and choose. Update your numbers. Comms, with the team leader and Mission analysis, takes 15 minutes on Spectrum licence and ISED (Licensing tab; decision D-1.2-SPECTRUM). Payload, with the team leader, takes 15 minutes on Remote sensing licence (decision D-1.2-RSSSA). Each obligation found becomes a requirement of type regulatory."),
        (13, "hands-on", "Roll-up, decision log and homework", "Systems shows the roll-up on the room screen (Share out the mass and power limits; Budget): where the design is over, and by how much. No fixing tonight. Homework: decision log; subsystem videos, first half; the PDR description video. The PDR brief opens with tonight's notice.", "Note which overrun touches your subsystem. Seats, Decision log, Download PDF."),
    ],
    decisions=[
        ("The two requirements missing from your subsystem", "J", "each subteam", "Accepting suggested requirements is a click. The task asks for two the tool did not suggest, each traced to a need."),
        ("Which of two sizing options to carry", "J", "each subteam", "The analysis holds a second option beside the first and runs only once its inputs are confirmed by their owners, so the subteam has to find its inputs first. An accepted default is logged as a decision and an open assumption."),
        ("The numbers you need from other roles", "C", "pairs of subteams", "A value owned by another role is proposed to that role or asked for in person; it cannot be typed over."),
        ("Accept, reject or counter a proposal", "C", "the owning role and the proposer", "Every answer needs a reason; Counter-propose is offered beside Accept and Reject."),
        ("How each requirement of the subsystem will be verified", "J", "each subteam", "A suggestion accepted unread shows in the matrix as a test with no criterion. The subteam writes the criterion from the requirement's measure and chooses the level."),
        ("Which licences the mission needs, and when to apply (D-1.2-SPECTRUM, D-1.2-RSSSA)", "C", "Comms and Payload with the team leader", "The Licensing tab derives the filings from the design; the roles decide what the design must change to make them possible, and write each obligation as a requirement."),
        ("Whether the first roll-up is acceptable", "C", "Systems, the team leader, the class", "Shown to everyone, deliberately left unresolved until week 5."),
    ],
    done=["Each subteam has at least two requirements of its own, a first sizing with two options compared, and its mass and power numbers in the budget.",
          "Every requirement written tonight says how it will be verified, or has a recorded reason; the spectrum and remote-sensing licences have been looked at and their obligations written as requirements.",
          "Every proposal received tonight has an answer with a reason.", "The first roll-up has been seen by everyone."],
    long=["Cut the demonstration to 8 minutes and point to the help of each task (Alt+H).", "If block 1 runs over, shorten the stand-up to 30 seconds per subteam; do not drop it.",
          "If the verification block runs over, each subteam finishes the requirements it wrote itself and leaves the suggested ones for week 4's coverage review.",
          "A subteam that has not reached the budget by 20:00 enters rough numbers marked as estimates and refines them in the open lab or in week 4."],
    notes=["Graduate students in each subteam take the coordination of interfaces for their subsystem (outcome LO G2); say so when you circulate."],
    card=("Student task card, week 3", [
        "Open your role's task list. The tasks are in order; do them in order.",
        "Requirements: read the ones on your subsystem, then write two that are missing. Each traces to a need.",
        "Size it, then compare a second option: confirm your inputs (This is ours), Run, then Compare a second option.",
        "Put your own numbers in: mass and power on your blocks. An estimate stays an estimate until you say This is ours.",
        "Define verification for your requirements: method, level, stage, and a pass criterion written from the measure.",
        "When you need a number that another role owns, Write a proposal (Seats, Proposals) or go and ask.",
        "Answer every proposal sent to you: Accept, Reject or Counter-propose, with a reason.",
        "Save each choice in the Now box as you make it. Before you leave: Seats, Decision log, Download PDF.",
    ]),
)

S[4] = dict(
    title="Space-segment subteams, part 2: every part of the subsystem looked at; debris, launch, registration and export",
    before=["Task list set to week 4. The paper coverage checklist is a spare: the tool's coverage list (task Look at every part of your subsystem) holds the same states.", "Pairings for the peer walk-through on the board: Power with Thermal; AOCS with Structures; Comms and data handling with Payload; Mission analysis with Propulsion; Systems with Cost and risk; the team leader roams.",
            "Budget roll-up from week 3 on the room screen."],
    rows=[
        (10, "talk", "Report-back and budget status", "Traffic-light results. Systems gives the budget status in two minutes. Tonight's aim: by 20:10 every element of every subsystem has been opened and is sized, decided, or marked open with an owner, and each shows how many of its requirements have their verification defined.", "Sit by subteam; open Look at every part of your subsystem."),
        (55, "hands-on", "Subteam block: coverage", "Circulate; the team leader's task Collect the coverage of every subteam shows the counts. Where a subteam is clicking through elements, stop it at one and ask what would change if that element were twice as heavy or drew twice the power. Sit with Propulsion and Mission analysis for the first minutes of the debris task.", "Work down the task list: Choose equipment (at least two candidates compared), then Look at every part of your subsystem. In its coverage list set each element to sized, decided or open; an open element needs an owner and a date; the column Verification defined shows what is still missing. Propulsion and Mission analysis take Debris mitigation and the 5-year rule (decision D-2.3-DEBRIS). The team leader, with Structures, takes Launch and registration, and with Systems the task Controlled goods and export screening (decision D-4.1-EXPORT). Save each choice in the Now box."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "", ""),
        (30, "hands-on", "Peer walk-through", "Keep time: 15 minutes each way. Check that the reviewers' points arrive as proposals at the subsystem level (Seats, Proposals).", "Walk your paired subteam through your subsystem in the tool, element by element. As reviewer, send two proposals to the owning role (Seats, Proposals, Write a proposal): one on an interface you think is unsettled, one on a number you do not believe."),
        (10, "hands-on", "Regulatory requirements and their verification", "On the room screen, the requirements of type regulatory and the gaps beside them. Ask which obligation would stop the launch if it were missed.", "Team leader, Comms, Payload and Propulsion: task Give each regulatory requirement its verification (review of the filing plan, analysis, inspection of the licences). Every other role: close two gaps in the verification of your own requirements."),
        (40, "hands-on", "Subteam block: respond", "Circulate. Help Systems refresh the roll-up at minute 25.", "Answer what other roles sent you (Accept, Reject or Counter-propose). Finish the coverage list. Settle the interfaces with your neighbours; Tell the other roles what you need from them. Set power by mode. Comms and data handling: the housekeeping telemetry. Update your numbers."),
        (10, "student-led", "Coverage report", "Tally on the board: per subteam, elements done and elements open.", "One speaker per subteam: how many elements done, how many open, and the open one that worries you most."),
        (10, "hands-on", "Decision log and homework", "Homework: decision log; the remaining subsystem videos; how to export content. Next week the subteams come back together.", "Seats, Decision log, Download PDF. The coverage list stays in the tool; nothing to photograph."),
    ],
    decisions=[
        ("Size, decide or leave open each element", "J", "each subteam", "Opening every element could be a click-through. The coverage list needs one of three states per element, and an open element needs an owner and a date."),
        ("Equipment choice from the catalogue", "J", "each subteam", "At least two candidates compared, with the reason for the one chosen."),
        ("Power by mode", "C", "each subteam with Power", "Each subteam owns its loads; Power owns the total. Neither can finish alone."),
        ("The two proposals sent to another subsystem", "C", "paired subteams", "The reviewer must name an interface and a number, which requires having understood the other subsystem."),
        ("The answer to each proposal", "J", "the owning subteam", "Accept, reject or counter-propose, with a reason; recorded at the subsystem level."),
        ("How the spacecraft is disposed of within five years (D-2.3-DEBRIS)", "C", "Propulsion and Mission analysis", "The lifetime analysis is run for the orbit chosen; if it fails, the orbit or the disposal device has to change, and another role pays for it."),
        ("Whether anything on board is a controlled good (D-4.1-EXPORT)", "C", "the team leader and Systems with Payload, Comms and Propulsion", "Each role answers for its own equipment; the screening is recorded with the reason, and the point at which professional advice is needed is named."),
    ],
    done=["Every element of every subsystem is sized, decided, or marked open with an owner and a date.", "Debris mitigation, launch and registration, and export screening have each been worked by their roles; every regulatory requirement has its verification.", "Each subteam has sent two proposals and answered those sent to it.",
          "The budget is refreshed.", "The coverage tally is on the board (and in the team leader's coverage view)."],
    long=["Shorten the peer walk-through to 10 minutes each way.", "If the regulatory block is squeezed, the four roles keep their 10 minutes and the other roles go straight to answering proposals.", "A subteam behind on coverage skips equipment comparison for minor elements and marks them open.",
          "The coverage report can be done on the board without speakers."],
    notes=["The tally of open elements is the starting list for week 5.",
           "Tool gap G2: there is no screen to raise an issue at a level, so reviewers send proposals to the owning role."],
)

S[5] = dict(
    title="Whole team: resolve conflicts across subsystems; build the test plan; prepare the PDR",
    before=["Conflict board on the wall or a shared screen (columns: the shared number or interface; owner; affected roles; options; resolution; agreed by).",
            "Task list set to week 5. Systems and the team leader have read, before class, the list Unsettled between subsystems (task Bring the conflicts between subsystems to the table): budget overruns, open proposals, values changed after they were confirmed.",
            "Five conflict tables labelled; markers.", "PDR running order drafted."],
    rows=[
        (10, "talk", "Report-back and the conflict board", "Traffic-light results. How tonight works: harvest the conflicts, settle them at mixed tables, build the test plan together, then prepare the PDR.", "Sit by subteam for the harvest."),
        (15, "hands-on", "Conflict harvest", "Systems and the team leader show the list Unsettled between subsystems on the room screen. Group the posted conflicts into about five and give each a table.", "Each subteam posts up to three conflicts on the board from that list and its open proposals: the number or interface, who owns it, who is affected."),
        (40, "hands-on", "Conflict tables", "Two rounds of 20 minutes. Each table has the owner of the number, every affected role, and one person from an unaffected role as chair. Circulate; refuse a resolution that has no stated cost to someone.", "At your table (task Agree the shared numbers): state each option and what it costs each role. Agree a resolution. The proposer writes it as a proposal (Seats, Proposals) and the owning role accepts it with the reason; save in the Now box who agreed. For round two, move to a second conflict."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "", ""),
        (15, "student-led", "Resolutions and the PDR gate", "The team leader chairs. On the room screen, task Run the PDR checklist and assign what fails (V&V, Review Gates, PDR): read what it still asks for. Two of its lines must pass: no verification gap that stops the PDR, and the model philosophy recorded.", "Each table reads its resolution in 45 seconds. Unresolved conflicts get an owner and a date before the PDR."),
        (30, "hands-on", "Build the test plan and close the gaps", "Systems drives on the room screen (task Build the test plan and close the gaps): propose the groupings of the verification entries into campaigns. The class records the model philosophy with its reason (decision D-4.2-TESTS). Then show the matrix filtered to its gaps and assign each gap to a role by name.", "Read each campaign your role is part of, correct it and agree it in the tool. Then task Close the verification gaps before the PDR: complete the entry, or record a waiver with its risk (decision D-4.2-WAIVERS)."),
        (40, "hands-on", "PDR preparation", "Circulate with the rubric. Ask each subteam which of its decisions it would least like to be asked about; that one goes in the slides.", "Subteams: draft the PDR slides and the report section from the tool's exports (task Export what the PDR needs: Export, Design Reviews, PDR review data pack, ZIP; the Trade-off report; the verification matrix and the draft test plan for the annex). Team leader and Systems: the top-level section, with the model philosophy, the test flow and the gaps still open, and the running order. Decide who speaks."),
        (15, "talk", "PDR logistics, export and homework", "The PDR is on Monday 22 February. No class on 15 February (reading week). Merged deck in Brightspace by Monday 22 February 12:00. Homework: decision log; all conflicts resolved; PDR presentation and report. The reflection template opens with tonight's notice.", "Seats, Decision log, Download PDF. Agree when the subteam meets before the PDR."),
    ],
    decisions=[
        ("Which conflicts matter most", "C", "subteams, then Systems and the team leader", "Limited to three per subteam, so each has to choose."),
        ("The resolution of each conflict", "C", "the owner of the number with every affected role", "A resolution is refused unless it states what it costs and to whom. It is entered by the owner, with the names of those who agreed."),
        ("Who gives margin back", "C", "Systems with the subteams", "Mass and power overruns cannot be settled by one role."),
        ("The model philosophy, and which checks share a campaign (D-4.2-TESTS)", "C", "Systems with every role in a campaign", "The tool proposes groupings; each campaign has to be read and agreed by every role in it, and the philosophy needs a reason."),
        ("Close a verification gap or waive it (D-4.2-WAIVERS)", "J", "the role that owns the requirement", "A waiver needs its risk written down; a gap left alone stops the PDR line."),
        ("What goes in the PDR and who presents it", "J", "each subteam", "The subteam must include the decision it would least like to be asked about."),
        ("Whether the design is ready for the PDR gate", "C", "the team leader with the class", "The gate checklist is read out; each failing item gets an owner."),
    ],
    done=["Every posted conflict has a resolution accepted in the tool, or an owner and a date before 22 February; Unsettled between subsystems shows what remains.", "The PDR gate checklist has been run and each failing item has an owner.", "The model philosophy is recorded, every verification entry sits in a campaign agreed by its roles, and each remaining gap has a named role.",
          "Each subteam has a draft of its slides and report section, and knows its speakers and its time."],
    long=["One round of conflict tables in place of two, taking the five largest conflicts.", "If the test plan block runs over, record the model philosophy and assign the gaps in class; the campaigns are agreed in the tool before the PDR.", "PDR preparation moves to the reading-week open lab (Wednesday 17 February) and to the subteams' own time.",
          "The logistics block stays at full length: the merged-deck deadline and the running order must be heard by everyone."],
    notes=["Tonight's notice says there is no class next Monday.",
           "Tool gap G8: the paper conflict board duplicates the tool's list Unsettled between subsystems; it is kept as a spare."],
)

S[6] = dict(
    title="Preliminary Design Review: top level and each subsystem; graded presentation",
    before=["Merged PDR deck loaded (due in Brightspace at 12:00 today). Timer visible.", "The design frozen at 17:30: the PDR snapshot of the class mission (runbook, PDR snapshot command, prepared on the Sunday with the time 17:30); the room screen opens the snapshot, read-only, for board questions.",
            "Board assignments on the door: each subteam is the review board for one other subteam (a rotation, so nobody reviews the subteam that reviews it).",
            "Board sheets printed. Rubric sheets for the instructor, one per subteam.", "If a guest reviewer is coming, a seat at the front and a copy of the rubric."],
    rows=[
        (8, "talk", "Report-back and rules", "Traffic-light results from week 5. Rules: times are strict; one speaker per slide; the assigned board asks first, then anyone.", "Sit by subteam; take your board sheet."),
        (20, "student-led", "Top level", "Mark on the rubric. Ask one question about the need, one about margins and one about how a must-have need will be verified.", "Team leader and Systems present for 15 minutes: the need, the concept, the requirements, the budgets with margins, the top risks, the licences the mission needs, the model philosophy with the test flow and the verification gaps still open, the conflicts resolved. 5 minutes of questions."),
        (50, "student-led", "Subsystems 1 to 5", "Mark on the rubric. Keep time: 7 minutes and 3 of questions each.", "Mission analysis, Payload, Power, AOCS, Comms and data handling present in turn. The assigned board asks the first question and writes down actions."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "", ""),
        (40, "student-led", "Subsystems 6 to 9", "As before.", "Thermal, Structures, Propulsion, Cost and risk present in turn, 7 minutes and 3 of questions each."),
        (12, "hands-on", "Board caucus", "Circulate; ask each board for the evidence behind its actions.", "Each board agrees two actions for the subteam it reviewed and enters them in the tool as issues at that subsystem's level."),
        (25, "hands-on", "Answer the actions", "Circulate. Tell the team leader and Systems which top-level points to answer in the report.", "Each subteam answers the actions raised on it: fix now, or record the plan and the owner. Update the report section."),
        (10, "talk", "Reflection, what comes next, homework", "Due Thursday 25 February 23:59: the PDR report (one team document) and the individual reflection, which also asks for feedback on the design tool and the course so far. Watch the introduction to operations videos. Next week operations training starts.", "Download the decision log for your own records (Seats, Decision log, Download PDF; it is evidence for the portfolio)."),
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
    before=["Timetable: the class slot of kind `sim`, 17:30 to 20:30, configuration `eosat1`, start point `crs-com-07-commissioned`, other breakpoint `crs-leop-01-first-pass`; then the two practice slots (Grey 20:35 to 21:45, Garnet 21:50 to 23:00). Check at 17:00 that the simulator is up.",
            "Teams Garnet and Grey and the positions decided from the PDR subteams and the reflections; entered on the admin page (Roles) as a prepared set, applied at 18:35. The class panel open on the instructor's laptop (mission control's seat page, or the instructor console's Crew view).",
            "Voice loop tested. Wall display on the room screen.", "Printed: LEOP-001 card, first-pass log template, the positions sheet.",
            "PDR results summary (three strengths, three things operations will test)."],
    rows=[
        (30, "talk", "Report-back, PDR summary, the mission we fly", "Freeze the simulator at 17:30. Traffic-light results and the PDR summary (10 minutes). Then EOSAT-1 and how it relates to the class design (what is the same, what differs and why); the phases LEOP, commissioning and routine; what a pass is and why nothing can be sent or seen outside one; why operators follow cards.", "Note one decision from your design that you expect to meet again in operations."),
        (35, "hands-on", "Tool hunt", "Load `crs-com-07-commissioned` and switch the pass override on; say that this is a training aid for the hunt and that every later pass is real. Hand out the list of eight things to find (a telemetry value, an alarm limit, the next pass time, the command stack, a procedure card, the wall, the logbook, the voice loop). Circulate.", "In pairs, signed in to the tools: find each item in mission control, the planner or the wall, and write where it is. The planner and the wall show the next two real contacts. Swap who drives halfway."),
        (15, "hands-on", "Teams, positions, observers", "Apply the prepared set on the admin page (Roles). Each position has one or more operators and, from the other team, one or more observers. In the class panel, Who may send at each position: One command key (default) or Every operator. Voice check by position.", "Sit with your team at your position. Mission control's top bar shows your team, position and role. Operators agree who takes the command key (Take the command key; the others Ask for the key), who reads and who logs. Observers open Comment. Say your position on the loop."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Class panel: Breakpoints of this slot, Load `crs-leop-01-first-pass` (the pass override goes off with it); freeze.", ""),
        (15, "talk", "LEOP-001, read through", "The simulator stays frozen, five minutes before acquisition of signal. Read the card aloud with the class: entry state, each step, the expected telemetry, the exit state. Practise one go/no-go poll with the Garnet Flight Director.", "Follow on the card; mark the steps that belong to your position."),
        (20, "hands-on", "First pass: Garnet on console", "Class panel: Garnet on console (all positions). Resume at real speed at 19:20. Acquisition of signal comes at 19:25 and the pass ends at 19:38, finished or not. Coach on the loop only when the team is stuck for more than a minute. No failures tonight.", "Garnet flies LEOP-001: TT&C sends the connection test and the beacon housekeeping request; FDIR / Systems confirms the boot loader and commands the boot on the Flight Director's go; TT&C enables housekeeping. Power and Thermal reads the battery, Flight Dynamics the tumble rates; Payload and Propulsion find their parameters and report them in the poll. Grey observes at the matching position: Comment, one of the five tags (P procedure, C communication, D decision, T teamwork, A anomaly), what happened, what the operator did, the effect, Save comment."),
        (15, "hands-on", "Notes and comments", "Once the Flight Director calls it, run at ten times real speed so the wall shows how long the wait for the next contact is. Then freeze.", "Garnet: notes for the first-pass log while the pass is fresh. Grey: finish the timed comments."),
        (20, "hands-on", "First pass: Grey on console", "Reload `crs-leop-01-first-pass` at 19:55 from the class panel; switch to Grey on console; real speed. Acquisition of signal at 20:00, end of pass at 20:13.", "Grey flies LEOP-001. Garnet observes and comments."),
        (15, "hands-on", "First-pass log and homework", "Homework: the first-pass log, due Thursday 4 March 23:59; the required videos for week 8. Tonight the simulator stays up for practice: Grey 20:35 to 21:45, Garnet 21:50 to 23:00, from the first pass and, if wanted, the second.", "Finish the notes for your first-pass log. Operators: My console log in the top bar, print to PDF for your notes. Observers: Observation log, print or PDF, in the comment panel."),
    ],
    decisions=[
        ("Go or no-go for the pass", "C", "the Flight Director with every position", "Each position answers from its own display, with the value it is looking at."),
        ("When to send the boot command", "J", "TT&C and FDIR / Systems, on the Flight Director's go", "The card gives the condition; the operators must judge that it is met from live telemetry, inside a pass of 13 minutes."),
        ("Who commands, who reads, who logs at a shared position", "C", "the operators of each position", "Agreed before the pass and noted in the first-pass log."),
        ("What is worth a timed comment", "J", "each observer", "The observer writes what happened and its effect, with the time."),
        ("Finding things in the tools", "T", "pairs", "Clicking around by design; it is orientation."),
    ],
    done=["Everyone knows their team, position, and who observes whom.", "Both teams have flown LEOP-001 once on a real pass and observed it once.",
          "Everyone has notes for the first-pass log and has printed a console log or an observation log."],
    long=["Cut the mission talk to 12 minutes; the videos cover the rest.", "If Garnet's pass ends with the card unfinished, say so and move on: the pass ending is part of what tonight teaches. Grey still flies the full pass.",
          "If the simulator fails to start, run the tool hunt against recorded telemetry and move the first pass to the start of week 8; the first-pass log is then due with week 8's homework."],
    notes=["The portfolio briefs open with this week's material.", "Observers' comments stay private to the observer and the instructor until the instructor uses Release to Garnet (or Grey) in the class panel after the session.",
           "What the first pass shows without being told: nothing comes down before acquisition of signal; the first command keys the transmitter; the pass ends whether the card is finished or not.",
           "The registry agent loads the slot's start point once and the simulator then runs, so the freeze at 17:30 and the reloads are done by hand from the class panel (runbook, Simulator evenings)."],
)

S[8] = dict(
    title="LEOP walkthrough with both teams; known contingencies (1)",
    before=["Timetable: the class slot of kind `sim`, 17:30 to 20:30, `eosat1`, start point `crs-leop-01-first-pass`; other breakpoints `crs-leop-03-wings`, `crs-leop-04-sun-acq`, `crs-leop-02-second-pass`, `crs-leop-05-time-orbit`. Practice slots: Grey 20:35 to 21:45, Garnet 21:50 to 23:00.",
            "Failure scenarios ready: `ttc_no_tm_at_aos` (card CTG-019) and `eps_undervoltage` (card CTG-001).", "Printed LEOP cards in flight order and the two contingency cards.",
            "Feedback on the first-pass logs (class-level, two minutes).", "Class panel open: the slot's breakpoints are listed under Breakpoints of this slot (from the slot's Other breakpoints on the admin page)."],
    rows=[
        (10, "talk", "Report-back and plan", "Freeze the simulator at 17:30. Traffic-light results. First-pass log feedback. Tonight: LEOP on real passes, one card or one tight pair of cards per contact, the teams alternating by block, then two known contingencies. Between passes the simulator runs at ten times real speed once the Flight Director calls \"ready for AOS\". Two alarms are expected in LEOP and are not faults: the battery temperature before the heaters are commissioned, and the GPS limits before LEOP-006.", "Sit at your position."),
        (25, "hands-on", "Block A: Garnet flies LEOP-001", "Class panel: Garnet on console; Load `crs-leop-01-first-pass` at 17:40. Contact 17:45 to 17:58. Coach only on request from the Flight Director. If time remains, read LEOP-002 from its entry and exit states in two minutes.", "Garnet: first acquisition and the boot. Grey observes with timed comments."),
        (30, "hands-on", "Block B: Grey flies LEOP-004 and LEOP-007", "Class panel: Grey on console; Load `crs-leop-03-wings` at 18:05. A sunlit contact, 18:10 to 18:23.", "Grey: solar array verification and sequential power-on. Garnet observes."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Class panel: Load `crs-leop-04-sun-acq`; freeze; Garnet on console.", ""),
        (35, "hands-on", "Block C: Garnet flies LEOP-005, then LEOP-006 and LEOP-003", "Resume at 18:50. First contact 18:55 to 19:09; ten times real speed in the gap on the Flight Director's call; second contact 19:20 to 19:31.", "Garnet: monitor the Sun acquisition on the first contact; set the clock, check the orbit and declare the end of LEOP on the second. Grey observes, and notes how the team uses the gap between the passes."),
        (30, "hands-on", "Contingency 1: Grey, no telemetry at pass start", "Class panel: Grey on console; Load `crs-leop-02-second-pass` at 19:25, then start `ttc_no_tm_at_aos` from the instructor console. Say only that the pass has started (19:30). Leave the pass override off. When the team concludes that the switch to the redundant unit can only happen on board, at the command-loss timer, run the simulator at 1000 times real speed for about 90 seconds (24 hours) and freeze five minutes before the next acquisition of signal.", "Grey works card CTG-019: is the fault on the ground or on the spacecraft? Then, on the redundant unit, the initial health check (LEOP-002). Garnet observes."),
        (25, "hands-on", "Contingency 2: Garnet, under-voltage", "Class panel: Garnet on console; Load `crs-leop-04-sun-acq` at 19:55 and start `eps_undervoltage` (it fires as the pass opens, at 20:00). Say nothing. Contact 20:00 to 20:14.", "Garnet works card CTG-001: shed loads now, or confirm the cause first? Grey observes."),
        (10, "hands-on", "Exports and homework", "Homework: decision log (operations), observation log, the required videos for week 9. Release tonight's comments to each team in the class panel if you have read them. Practice tonight: Grey 20:35 to 21:45, Garnet 21:50 to 23:00.", "My console log, print to PDF as ON27_W08_DL_Familyname_Givenname.pdf (the page shows the name). Observation log, print or PDF, as ON27_W08_OBS_Familyname_Givenname.pdf. Note the two decisions you will write up."),
    ],
    decisions=[
        ("Go or no-go at each card", "C", "the Flight Director with every position", "Each position answers with the value it read."),
        ("Is the spacecraft healthy enough to power on the next load", "C", "Power and Thermal, FDIR / Systems, Flight Director", "The card gives limits; the telemetry is live and moves."),
        ("What to prepare in the gap between two passes", "C", "the Flight Director with every position", "The gap is 11 minutes of class time at most; a team that waits arrives at the next pass unprepared."),
        ("Ground or spacecraft (CTG-019)", "C", "TT&C with the Flight Director and FDIR / Systems", "No hint is given; the team must prove the ground station healthy before blaming the spacecraft."),
        ("Shed loads now or confirm the cause first (CTG-001)", "J", "Power and Thermal, on the Flight Director's decision", "A real trade between time and information, on a pass of 14 minutes."),
        ("When to declare the end of LEOP", "C", "the Flight Director with every position", "Exit criteria read from the card and checked position by position."),
        ("Stepping through a card when nothing is wrong", "T", "the operators", "It can become reading aloud. The operator states the expected value before sending each command, and the observer notes whether it matched."),
    ],
    done=["LEOP-001, LEOP-004, LEOP-007, LEOP-005, LEOP-006 and LEOP-003 have been flown once by one of the teams and observed by the other; LEOP-002 has been flown inside the first contingency.", "Each team has worked one contingency card.",
          "Everyone has printed a console log and an observation log."],
    long=["Block C behind schedule: load `crs-leop-05-time-orbit` (Sun acquired) and talk LEOP-005 through from the wall display.", "If only one contingency fits, run CTG-019 with a mixed crew: in the class panel set Flight Director and TT&C to Grey, the other positions to Garnet.",
          "Do not shorten the export block."],
    notes=["Practice slots tonight, after class: Grey from the first pass, Garnet from the second pass. The Wednesday and Thursday slots are optional extras, if confirmed.",
           "A scenario is started from the instructor console after the start point is loaded (the timetable cannot arm one per block)."],
)

S[9] = dict(
    title="Commissioning walkthrough with both teams; known contingencies (2)",
    before=["Timetable: the class slot of kind `sim`, 17:30 to 20:30, `eosat1`, start point `crs-com-01-eps`; other breakpoints `crs-com-02-wheels`, `crs-com-03-modes`, `crs-com-04-payload`, `crs-com-05-first-light`, `crs-com-06-closure`. Practice slots: Garnet 20:35 to 21:45, Grey 21:50 to 23:00, both from `crs-rout-01-day-start`.",
            "Failure scenarios ready: `rw_bearing` (card CTG-007), `fpa_overtemp` (card CTG-004). A telecommand rejection is produced by hand for CTG-030.",
            "Printed commissioning cards in flight order and the three contingency cards.", "Clocks changed on 14 March: check the timetable slot shows 17:30 local.", "On the admin page, the slot's Console plan by position holds block E's mixed crew (Flight Director, TT&C and Payload Operations: Grey; the rest: Garnet). Blocks A to D override it from the class panel.",
            "COM-009: on real passes the unpowered detector reads about −15 °C, outside the range printed on the card. Decide before class whether to tell Garnet or to leave it as an observer moment (OPEN_QUESTIONS, Q22)."],
    rows=[
        (10, "talk", "Report-back and plan", "Freeze the simulator at 17:30. Traffic-light results. Tonight: commissioning on real passes. Eight cards are flown, the others are read from their entry and exit states. Grey starts on console.", "Sit at your position."),
        (30, "hands-on", "Block A: Grey flies COM-001 and COM-002", "Class panel: Grey on console; Load `crs-com-01-eps` at 17:40. A sunlit contact, 17:45 to 17:56 (two stations in turn).", "Grey: the power and thermal checkout. Garnet observes with timed comments."),
        (30, "hands-on", "Block B: Garnet flies COM-004, then COM-003", "Class panel: Garnet on console; Load `crs-com-02-wheels` at 18:10. Contacts 18:15 to 18:24 and 18:29 to 18:35.", "Garnet: the actuator checkout, then the sensor checkout. Grey observes."),
        (5, "survey", "Traffic-light survey", "As every week.", "Answer."),
        (10, "break", "Break", "Class panel: Load `crs-com-03-modes`; freeze; Grey on console.", ""),
        (30, "hands-on", "Block C: Grey flies COM-005, with a wheel anomaly", "Resume at 18:55 and start `rw_bearing` (it fires three minutes after the start and degrades over five). Say nothing. Contacts 19:00 to 19:09, then ten times real speed, then 19:21 to 19:37.", "Grey: the mode transitions, then card CTG-007 when the wheel misbehaves. Garnet observes."),
        (30, "hands-on", "Block D: Garnet flies COM-009 and COM-010, with an over-temperature", "Class panel: Garnet on console; Load `crs-com-04-payload` at 19:25 and start `fpa_overtemp`. Contacts 19:30 to 19:36 and 19:41 to 19:49.", "Garnet: payload power-on and cooler activation, then card CTG-004. Grey observes."),
        (20, "hands-on", "Block E: mixed crew flies COM-012", "Class panel: Load `crs-com-05-first-light` at 19:55, then As the timetable says (the prepared mixed crew: Flight Director, TT&C and Payload from Grey; the other positions from Garnet). Contact 20:00 to 20:15. Reject one telecommand by hand.", "First light, with card CTG-030 when the command is rejected. Those not on console observe."),
        (15, "talk", "Simulation briefing, export and homework", "On 22 March Garnet is on console for the whole session and Grey observes; on 5 April they swap. No class on 29 March. Both evenings fly a routine day of operations from the first contact of the morning: pass start-up, a downlink, an imaging session, an orbit-maintenance arc with the iodine thruster, the post-burn checks and a handover. Expect the unexpected: the instructor plays the station network and the mission manager. Hand out the simulation brief and the observer critique brief. Tonight's practice slots give each team a first look at the routine day, with no failure: Garnet 20:35 to 21:45, Grey 21:50 to 23:00. Homework: decision log, observation log, the required video and chapter for week 10.", "My console log as ON27_W09_DL_…, Observation log as ON27_W09_OBS_…, both printed to PDF."),
    ],
    decisions=[
        ("Is the subsystem commissioned", "C", "the lead position with the Flight Director", "Each card ends with a declaration that someone has to make and justify from telemetry."),
        ("Continue the mode transitions or stop (CTG-007)", "C", "Flight Dynamics, FDIR / Systems, Flight Director", "The anomaly arrives without warning in the middle of a card."),
        ("Switch the cooler off or wait (CTG-004)", "J", "Payload and Power and Thermal", "The temperature trend has to be read against the limit and the time left in the pass."),
        ("Resend, investigate or abandon a rejected command (CTG-030)", "J", "FDIR / Systems and the commanding position", "The verification report has to be read; resending without reading it is the click-through to avoid."),
        ("How a mixed crew divides the work", "C", "both teams", "Positions from two teams must agree their calls in two minutes."),
    ],
    done=["COM-001, COM-002, COM-004, COM-003, COM-005, COM-009, COM-010 and COM-012 have been flown; COM-006, COM-007, COM-008, COM-011 and COM-013 have been read from their entry and exit states.",
          "Each team has worked at least one contingency card tonight.", "Everyone knows whether they are on console or observing on 22 March, and what each role must hand in."],
    long=["Drop block E and give its 20 minutes to blocks C and D.", "If a contingency consumes a block, stop the card where it is and debrief for three minutes; the card need not be finished.",
          "`crs-com-06-closure` (before COM-013) is the fall-back start point if a block has to be skipped.", "The briefing block stays at full length."],
    notes=["Hands-on time is 140 minutes tonight.", "Practice slots tonight, after class: both teams fly the start of the routine day once, with no failure, so that neither meets it for the first time in its simulation.",
           "The Wednesday and Thursday slots this week are optional extras, if confirmed."],
)

ROUTINE_EN = ("A routine day of operations from the first contact of the morning: pass start-up, a downlink, an imaging session, an orbit-maintenance arc "
              "with the iodine thruster, the post-burn checks and a handover. Expect the unexpected: the instructor plays the station network and the mission manager.")


def sim_week(n, ops, obs, extra_note):
    return dict(
        title=f"Simulation {n - 9}: a routine operations day; team {ops} on console, team {obs} observing",
        before=[f"Timetable: the class slot of kind `sim`, On console {ops}, Observing {obs}, 17:30 to 20:30, `eosat1`, start point `crs-rout-01-day-start`; other breakpoints `crs-rout-02-midday` and `crs-rout-03-afternoon`. Practice slots: {obs} 20:35 to 21:45 from the day start, {ops} 21:50 to 23:00 from its own end state of the class. Check at 17:00.",
                "Before class, from the private pick list (it is not in this repository): which scenario to start, and when. The slot's scenario field on the admin page stays empty; start the scenario from the instructor console after the reload at 17:45.",
                f"The class panel shows {ops} on console at every position and each {obs} member as observer of the matching position.", "Rubric sheets, one per position. Voice loop tested.",
                "Printed for the room: NOM-001, NOM-002, NOM-003, NOM-004, NOM-007, NOM-009, NOM-011, NOM-012, NOM-013, and every contingency and emergency card, so that the printed set says nothing about the evening.",
                "Class panel open for Pause for the break and the observers' comments as they arrive."],
        rows=[
            (15, "talk", "Report-back, briefing, desks", f"Freeze the simulator at 17:30. Traffic-light results. Briefing in five minutes: {ROUTINE_EN} The session runs to 20:05. The first command of a pass keys the transmitter, so a command sent before the pass start-up is refused and nothing says so.", f"{ops}: check the top bar (team, position, operator), agree the command key per position, voice check, the Flight Director runs the first poll. {obs}: the top bar says observer; open Comment."),
            (80, "hands-on", "On console, part 1", "Reload `crs-rout-01-day-start` at 17:45 (ten minutes before the first contact), then start the evening's scenario from the instructor console. Real speed from five minutes before each contact to five minutes after; ten times real speed in the gaps, on the Flight Director's call; real speed while an anomaly is open. Nothing is injected in the first 25 minutes. Mark the rubric by position. Answer as the station network or the mission manager only.", f"{ops} flies the first three contacts of the day (about 17:50, 18:20 and 18:40): pass start-up and health check, the housekeeping store, an image downlink at the high rate; the imaging session; the upload of the orbit-maintenance arc. {obs} observes and writes timed comments with a tag (P, C, D, T, A), noting the first sign of anything unexpected, when the team named it and when it acted."),
            (10, "break", "Break", "Class panel: Pause for the break (commands are refused, the simulator is frozen, nobody loses their desk); Resume after the break at the end.", "Operators leave the consoles; no discussion between the teams."),
            (50, "hands-on", "On console, part 2", "Continue with the next two contacts (about 19:18 and 19:40). Nothing new is injected after 19:45. At 20:00 ask the Flight Director for the handover note.", f"{ops} watches the arc, runs the post-burn checks and the second downlink, and closes with a handover note for the next shift at 20:05 (NOM-012). {obs} observes."),
            (20, "student-led", "Hot debrief", f"Freeze. Chair. Operators speak first (what we saw, what we did, what we would do again). Then one observer per position, one minute each: one thing done well, one to change. Say what was injected tonight, and nothing about the other evening. Then, in the class panel, Release to {ops} for the comments, so the operators read them under Observer comments.", "Speak for your position. Listeners add nothing that has already been said."),
            (5, "survey", "Traffic-light survey, export, homework", f"{ops}: decision log from the live session (My console log, printed to PDF, ON27_W{n:02d}_DL_…). {obs}: the observer critique report with the observation log attached (Observation log, print or PDF, ON27_W{n:02d}_OBS_…). Both due Thursday 23:59. {extra_note}", "Answer the survey. Print your log to PDF before you leave."),
        ],
        decisions=[
            ("Go or no-go at every pass and card", "C", "the Flight Director with every position", "Each position answers with a value."),
            ("How to spend each gap between passes", "C", "the Flight Director with every position", "The day has more work than contact time: what is prepared in a gap decides what fits in the next pass."),
            ("What is wrong, and how sure are we", "C", "the position that sees it first, FDIR / Systems, the Flight Director", "Nothing is announced; symptoms appear in telemetry."),
            ("Act now or gather more information", "J", "the Flight Director", "Waiting has a cost and so does acting on the wrong cause."),
            ("Which card applies", "J", "the lead position", "Some symptoms fit two cards."),
            ("Keep the plan of the day or change it", "C", "the Flight Director with the positions concerned", "The imaging session and the arc compete for power, pointing and contact time; a replan is announced with a time."),
            ("What to hand over", "C", "the Flight Director with every position", "The handover note must let another team continue without asking questions."),
            ("What to say in the critique", "J", "each observer", "The report needs evidence with times, and a recommendation the operators could act on."),
        ],
        done=[f"Team {ops} has flown the routine day to the handover note.", f"Every member of team {obs} has an observation log with timed comments.",
              "The hot debrief has been held.", "Console logs and observation logs are printed to PDF."],
        long=["The debrief is protected: stop the simulation at 20:05 whatever its state.",
              "A team badly behind at the break starts part 2 from `crs-rout-02-midday` (the first two contacts done) or `crs-rout-03-afternoon` (the arc flown). A reload clears what was injected: restart the scenario after the reload if the team had not yet worked it.",
              "If the simulator fails, reload the newest automatic snapshot or the nearest course breakpoint and tell both teams the time lost; do not extend the evening.",
              "If the team is overwhelmed, hold what is next; if it clears its contingency before the break, use a reserve from the private pick list."],
        notes=[f"Hands-on time is 130 minutes for both teams: {ops} on console, {obs} in the observer view.", extra_note,
               "Which contingency runs tonight is the instructor's choice and is kept on the server. It is not written in the schedule, in this plan or in the notice, and the debrief speaks of tonight's only.",
               f"Practice after class: {obs} 20:35 to 21:45 from the start of the day, with no failure; {ops} 21:50 to 23:00 from its own end state (choose the saved state of the class slot on the admin page; the import does not carry it yet)."],
    )


S[10] = sim_week(10, "Garnet", "Grey",
                 "No class on 29 March (Easter break); the next class is on 5 April, when the teams swap. The week 12 mission-review brief opens with tonight's notice.")
S[11] = sim_week(11, "Grey", "Garnet",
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


# ---------------------------------------------------------------------------------------------
# Class size. The class may hold 10 to 40 students. Each hands-on block says how it runs at 10, 20
# and 40: several students per role or position, or several roles or positions per student.
# (block, at 10, at 20, at 40). build_sessions.py checks that every hands-on block has a line.
# ---------------------------------------------------------------------------------------------
SCALE_RULES = {
    "design": ("Design roles. There are eleven roles (the nine-seat set plus Propulsion and Cost and risk). At 10 students each person holds one role and five people hold a second one "
               "(pair Team leader with Cost and risk, Systems alone, Mission analysis with Propulsion, Power with Thermal, Structures with one of the remaining roles, as the readiness forms suggest); "
               "the tool lets one person hold several roles and shows each role's task list in turn. At 20 students, two per role, with Systems and the Team leader single or paired as the class prefers. "
               "At 40 students, three or four per role; inside a role one person drives the tool, one keeps the logbook and the proposals, and the others check numbers and talk to the neighbouring roles; they rotate each week."),
    "ops": ("Operations positions. Two teams, seven positions each. At 10 students a team has five people: the Flight Director and FDIR / Systems hold one position each, and three people hold two "
            "(Power and Thermal with Propulsion, Flight Dynamics with Payload, TT&C alone if a sixth person is present); each observer watches two positions of the other team. "
            "At 20 students a team has ten: three positions have two operators (Flight Dynamics, TT&C, FDIR / Systems) and each observer has one position. "
            "At 40 students a team has twenty: about three operators per position (one holds the command key, one reads the telemetry aloud, one keeps the log; they rotate at each pass), and observers work in pairs with one log each."),
}
SCALE = {
    1: [("Set-up", "One helper is enough; pairs help each other.", "Tables of 4 or 5; one thumbs-up round per table.", "A second helper at the admin page; tables of 5; a queue card on the table of anyone still failing so help goes there first."),
        ("Choosing the need", "One group: skip the cards, speak in turn, vote by hands.", "Four or five tables; dots on the wall; one voice per need.", "Eight tables; at most one added need per two tables; voices limited to 30 seconds; dots on the wall while the next voice speaks."),
        ("The need, stated", "Two tables of 5; both statements go on the board.", "Four or five tables; merge on the board.", "Eight tables; pair the tables and bring four statements to the board."),
        ("Alternatives", "Two tables take two approaches each; the instructor argues the fifth.", "Five tables, one approach each.", "Eight tables: the three approaches most likely to win are each argued by two tables, one for and one against."),
        ("Create mission and start design", "The whole class proposes each of the three choices in turn.", "Two tables per choice.", "Two or three tables per choice; one speaker per choice."),
        ("Export and homework", "As written.", "As written.", "As written; neighbours check each other's file name.")],
    2: [("MCR presentations", "10 minutes of speaking and 5 of changeovers; give the 15 minutes saved to \"What we heard\" and the Customer block.", "20 speakers fit in 30 minutes only with the next speaker standing ready; no comments between.", "Two rooms of 20 with a second marker and two copies of the deck; without a second marker, run 40 minutes in one room at 45 seconds a changeover and take the 10 minutes from the Customer block."),
        ("Everyone as Customer", "Three stakeholder groups of 3 or 4.", "Five groups of 4.", "Eight groups of 5; the merge takes the top two needs of each group first."),
        ("Say how each need will be checked", "Each person takes two or three needs.", "Pairs, one need at a time.", "Groups split their needs between pairs; one pair per group is asked to read a criterion aloud."),
        ("Mission and segment blocks, modes, requirements", "Two tables: space with launch, ground with users and operations.", "Four segment tables.", "Four segment tables of 10, each split into two halves that swap work at minute 15."),
        ("Simple trades", "Everyone nominates.", "One nomination per subteam.", "One nomination per segment table; votes on weights by hands."),
        ("Decision log and homework", "As written.", "As written.", "As written.")],
    3: [("Subteam block 1", "Roles as in the design rule; a person with two roles finishes the first role's requirements before opening the second.", "Two per role: one drives, one keeps the logbook.", "Three or four per role: add a number-checker and a runner to the neighbouring roles."),
        ("Define verification for your requirements", "Each person takes the requirements of their first role, then of the second.", "Pairs split the list.", "Each role splits its requirements between two pairs and swaps to check."),
        ("Subteam block 2", "The team leader sits with Comms, then with Payload, in turn.", "As written.", "One person per role is named for proposals so that answers do not wait; licensing is done by two people of the role while the others continue."),
        ("Roll-up, decision log and homework", "As written.", "As written.", "As written.")],
    4: [("Subteam block: coverage", "A person with two roles covers the larger subsystem first; small subsystems share a table.", "Two per role.", "Three or four per role: split the elements between pairs."),
        ("Peer walk-through", "Three pairings in place of five; each person reviews once.", "The five pairings as written.", "The five pairings; inside each, two reviewers per subsystem half."),
        ("Regulatory requirements and their verification", "The four roles are four or five people; everyone else closes gaps.", "As written.", "Two people per role take the regulatory requirements; the others close gaps."),
        ("Subteam block: respond", "As written.", "As written.", "As written; one named person per role answers proposals."),
        ("Decision log and homework", "As written.", "As written.", "As written.")],
    5: [("Conflict harvest", "Two conflicts per subteam; three tables.", "Three per subteam; five tables.", "Three per subteam; seven tables."),
        ("Conflict tables", "Three tables of 3 or 4: the owner, one affected role, a chair.", "Five tables of 4.", "Seven tables of 5 or 6; unaffected roles chair and keep the record."),
        ("Build the test plan and close the gaps", "The whole class reads each campaign together.", "Each campaign is read by one person per role in it.", "Campaigns are read in parallel by the roles in them; Systems takes agreement campaign by campaign on the room screen."),
        ("PDR preparation", "Each person drafts one or two subsystem sections.", "Two per subsystem: slides and report.", "Three or four per subsystem: slides, report section, annex exports, rehearsal of the speaker.")],
    6: [("Board caucus", "Each board is one or two people.", "Boards of two.", "Boards of three or four; one writes the actions in the tool."),
        ("Answer the actions", "As written.", "As written.", "As written; subteams split the two actions.")],
    7: [("Tool hunt", "Pairs; five pairs.", "Pairs; ten pairs.", "Groups of three on two screens; a second helper circulates."),
        ("Teams, positions, observers", "Five per team, three people with two positions; observers watch two positions.", "Ten per team, three positions doubled.", "Twenty per team, about three operators per position; agree key, reader and logger."),
        ("First pass: Garnet on console", "As the operations rule.", "As the operations rule.", "As the operations rule; the reader calls each value aloud so that all three follow."),
        ("Notes and comments", "As written.", "As written.", "As written."),
        ("First pass: Grey on console", "As for Garnet.", "As for Garnet.", "As for Garnet."),
        ("First-pass log and homework", "As written.", "As written.", "As written.")],
    8: [("Block A", "As the operations rule; a person with two positions keeps both displays open.", "As the operations rule.", "Operators of a position rotate key, reader and logger at each block."),
        ("Block B", "As block A.", "As block A.", "As block A."),
        ("Block C", "As block A.", "As block A.", "As block A; the gap between passes is used to rotate."),
        ("Contingency 1", "As block A.", "As block A.", "The position that leads the card keeps three operators; other positions send one person each to the Flight Director's table as a tiger team."),
        ("Contingency 2", "As block A.", "As block A.", "As contingency 1."),
        ("Exports and homework", "As written.", "As written.", "As written.")],
    9: [("Block A", "As the operations rule.", "As the operations rule.", "Operators of a position rotate key, reader and logger at each block."),
        ("Block B", "As block A.", "As block A.", "As block A."),
        ("Block C", "As block A.", "As block A.", "As block A."),
        ("Block D", "As block A.", "As block A.", "As block A."),
        ("Block E", "The mixed crew is seven people, one per position; the other three observe.", "One operator per position from the team named; the others observe.", "Two operators per position from the team named; the others observe in pairs.")],
    10: [("On console, part 1", "Five operators, three with two positions; five observers with two positions each. The Flight Director holds no second position.", "Ten operators; ten observers, one per operator where possible.", "Twenty operators, about three per position with key, reader and logger; twenty observers in pairs, one log each. The mark is by position."),
         ("On console, part 2", "As part 1.", "As part 1.", "As part 1; operators of a position may change who holds the key at the break only.")],
    12: [("Skills against the outcomes", "Pairs.", "Pairs.", "Pairs; the instructor samples ten sheets."),
         ("The portfolio", "As written.", "As written.", "As written; graduate students sit together for the last ten minutes.")],
}
SCALE[11] = SCALE[10]
for _n in S:
    S[_n]["scale"] = SCALE[_n]
    S[_n]["scale_rule"] = SCALE_RULES["design" if _n <= 6 else "ops"] if _n != 12 else None
