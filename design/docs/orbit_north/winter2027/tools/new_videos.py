"""The new videos the winter 2027 calendar needs (read by build_schedule.py; videos_needed.md is
written from this list). Lengths in minutes. priority 1 = needed for the week to run as planned;
2 = the week runs without it if the handout is used in its place.

The videos were planned under working ids (NEW-…). The video pipeline (WP3) gave them its own ids
(V-CRS, V-SEAT, V-SCDF, V-OPS, V-CNSL) in video/new_video_ids.yaml, which is the one place that maps
the two. expanded() returns the pipeline id as ``id`` and keeps the working id as ``was``; the
schedule, the session plans, the notices and the course order cite pipeline ids only.
"""
from pathlib import Path

import yaml

ID_FILE = Path(__file__).resolve().parents[5] / "video" / "new_video_ids.yaml"


def pipeline_ids() -> dict[str, str]:
    """NEW-… working id -> V-… pipeline id, from WP3's file."""
    raw = yaml.safe_load(ID_FILE.read_text(encoding="utf-8")) or {}
    return {k: v["id"] for k, v in (raw.get("new_ids") or {}).items()}


def pid(working: str) -> str:
    """The pipeline id of a working id (a wildcard NEW-SEAT-* becomes V-SEAT-*)."""
    if working.endswith("*"):
        return {"NEW-SEAT-*": "V-SEAT-*", "NEW-CONSOLE-*": "V-CNSL-*"}[working]
    return pipeline_ids().get(working, working)

SEAT_POINTS = {
    "TL": ("Team leader", "team_leader", ["what the role owns: the mission element, the gate checklist, the next action per role", "running a 10-minute stand-up across subteams", "when to call a conflict to the whole table and when to let two roles settle it", "what the team leader shows at the PDR"]),
    "SYS": ("Systems", "systems_engineer", ["what the role owns: segments, budgets with margins, the requirement tree, interfaces", "the margin policy and who may spend margin", "reading the budget view when a subteam changes a number", "what Systems shows at the PDR"]),
    "MA": ("Mission analysis and operations", "mission_analyst", ["what the role owns: orbit, ground segment, operations concept", "the orbit trade: choosing which of options A to H to compare and why", "contact time and what it does to the data budget and to operations", "what the role hands to Power, Thermal, Comms and Propulsion"]),
    "PL": ("Payload", "payload_lead", ["what the role owns: the instrument and its data", "from a customer need to a payload requirement with a number", "data volume per day and who has to carry it", "what Payload asks of AOCS, Power, Thermal and Comms"]),
    "PWR": ("Power", "power_engineer", ["what the role owns: generation, storage, distribution", "power by mode, the eclipse case, depth of discharge", "where Power's inputs come from (every other role's loads) and what to do before they arrive", "the first sizing pass in the tool, with a second option to compare"]),
    "AOCS": ("Attitude and orbit control", "aocs_engineer", ["what the role owns: sensors, actuators, modes", "pointing needs from Payload and Comms turned into a budget", "detumble, Sun pointing and fine pointing as design cases", "what AOCS needs from Structures (inertia) and Power"]),
    "COM": ("Communications and on-board data handling", "comms_engineer", ["what the role owns: the links, the on-board computer, data storage", "the link budget, band choice and licensing consequences", "downlink volume against contact time", "housekeeping telemetry as a design decision"]),
    "TH": ("Thermal", "thermal_engineer", ["what the role owns: temperatures of every unit", "hot and cold cases and where their inputs come from", "unit limits: who gives them and where they are recorded", "a radiator or heater proposal as a change other roles must accept"]),
    "STR": ("Structures and configuration", "structures_engineer", ["what the role owns: the mass budget, the envelope, where things sit", "the CubeSat Design Specification limits", "centre of gravity, deployables and the launch option chosen in week 1", "asking other roles to give mass back"]),
    "PROP": ("Propulsion", "propulsion_engineer", ["what the role owns: delta-v, propellant, disposal", "when a small satellite needs propulsion at all", "the delta-v budget line by line", "what a firing costs Power and Thermal"]),
    "COST": ("Cost and risk", "cost_engineer", ["what the role owns: the cost model and the risk register", "writing a risk someone can act on", "severity and likelihood rated with the owning role", "what the PDR asks about cost and risk"]),
}
CONSOLE_POINTS = {
    "FD": ("Flight Director", "flight_director", ["the go/no-go poll and how to run it", "the pass plan and the clock", "deciding with incomplete information: what to ask, of whom", "handover notes"]),
    "EPS": ("Power and Thermal", "eps_tcs", ["the displays to keep open", "the parameters to call out at acquisition of signal", "the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-004, COM-001, COM-002, CTG-001, CTG-004)", "what an under-voltage looks like before the alarm"]),
    "FDYN": ("Flight Dynamics (AOCS)", "aocs", ["the displays to keep open", "rates, modes and the Sun-acquisition sequence", "the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-005, LEOP-003, COM-003 to COM-005, COM-013, CTG-007)", "what a wheel anomaly looks like in telemetry"]),
    "TTC": ("TT&C", "ttc", ["the displays to keep open", "acquisition of signal, lock, the rate ladder (BEACON, LOW, HIGH)", "the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-001, COM-006, CTG-019, CTG-003)", "no telemetry at pass start: ground or spacecraft"]),
    "PAY": ("Payload Operations", "payload_ops", ["the displays to keep open", "payload power-on, the cooler, first light", "the cards where this position has most to do (to confirm against each card and Book 2 appendix A: COM-009 to COM-012, CTG-006, CTG-015)", "what Payload does during LEOP when the instrument is off"]),
    "FDIR": ("FDIR / Systems", "fdir_systems", ["the displays to keep open", "events, the on-board computer, time, telecommand verification", "the cards where this position has most to do (to confirm against each card and Book 2 appendix A: LEOP-002, LEOP-006, LEOP-007, COM-007, COM-008, CTG-030)", "from alarm to anomaly ticket"]),
    "PROP": ("Propulsion", "propulsion", ["the displays to keep open", "what the position watches while the thruster is off", "supporting Flight Dynamics and Power during LEOP and commissioning", "CTG-028 and the conditions for a firing"]),
}

VIDEOS = [
    dict(id="NEW-ONBOARD", week=1, when="before class 1", minutes=4, priority=2, audience="all students, before the first class",
         title="Getting set up: communiversity.studio, c2o.live and Brightspace",
         purpose="So that set-up in class 1 fits in 25 minutes.",
         points=["the three places and what each is for: course site (Moodle), tools (c2o.live), submissions and grades (Brightspace)", "first sign-in to c2o.live with the account you were sent; setting the second factor", "choosing your language in each place", "where the weekly notice appears and when (Mondays 20:45)", "nothing graded is ever uploaded to the course site"]),
    dict(id="NEW-MCR", week=1, when="homework of week 1", minutes=5, priority=1, audience="all students",
         title="Our Mission Concept Review: five slides, one minute",
         purpose="Explains what an MCR is in a real programme, and what this course's light version asks of each person.",
         points=["what a Mission Concept Review decides in a real programme (NASA usage; ECSS uses the same letters for another review)", "our version: each person presents their own understanding of the mission the class chose", "the five slides: purpose of the mission; who needs it; the key needs; the key stakeholders; how it might be put together at very high level", "one minute in total, strict timer, one merged class deck, slides advance on their own every 12 seconds", "what the marking guide looks for; how to submit the PDF in Brightspace by Thursday 23:59; the AI-use note"]),
    dict(id="NEW-EXPORT-01", week=1, when="homework of week 1", minutes=3, priority=1, audience="all students",
         title="Exporting your decision log",
         purpose="The decision log is submitted every week; this shows the export once, slowly.",
         points=["the logbook is yours: it records what you decided, in which role, and why", "export this week's entries (logbook, Export, this week, PDF or print-ready page)", "check the export: your name, the mission, the dates, every decision has a reason", "name the file ON27_W01_DL_Familyname_Givenname.pdf and upload it to Brightspace", "export at the end of every class; do not leave it to Thursday night"]),
    dict(id="NEW-SEAT-*", expand="seat"),
    dict(id="NEW-PDR", week=3, when="homework of week 3", minutes=6, priority=1, audience="all students",
         title="The Preliminary Design Review in this course",
         purpose="Describes the week 6 PDR: who presents what, how it is graded, what the report contains.",
         points=["what a PDR decides: is the preliminary design complete and consistent enough to go to detailed design", "our PDR on 22 February: top level first (need, concept, requirements, budgets, risks), then each subteam in turn, with board questions", "the timing per subteam and the rule of one speaker per slide", "the report: one team document with a named section per subteam, built from the tool's review package", "the rubric rows and the levels; the individual reflection due the same Thursday"]),
    dict(id="NEW-EXPORT-02", week=4, when="homework of week 4", minutes=5, priority=1, audience="all students",
         title="Exporting content from SpaceCDF for the PDR",
         purpose="Shows every export the PDR report and deck draw on, and what each contains.",
         points=["the review package and what is inside it", "budgets, the requirement tree, the block diagrams and trade tables as figures", "the decision records with their reasons", "what the tool does not export and has to be written by the subteam", "naming and where each export goes in the report template"]),
    dict(id="NEW-OPS-INTRO", week=6, when="homework of week 6", minutes=6, priority=1, audience="all students",
         title="Introduction to operations: from the design to the control room",
         purpose="Opens the second half of the course.",
         points=["EOSAT-1, the spacecraft the class will fly, and how it relates to the class design", "mission phases: LEOP, commissioning, routine operations", "what a pass is and why everything is planned around it", "procedure cards and why operators follow them", "what weeks 7 to 11 will ask of you"]),
    dict(id="NEW-OPS-TOOLS", week=6, when="homework of week 6", minutes=7, priority=1, audience="all students",
         title="A tour of the operations tools",
         purpose="So that week 7's tool walkthrough starts from recognition.",
         points=["the mission control system: displays, alarms, the command stack, the procedures tab", "the mission planner and the pass plan", "the wall display and the voice loop", "the operations logbook and its export", "the simulator runs only in timetabled slots; where to see your next slot"]),
    dict(id="NEW-OPS-TEAMS", week=7, when="homework of week 7", minutes=5, priority=1, audience="all students",
         title="Seven positions, two teams, and the observer",
         purpose="Explains how Garnet and Grey work, what sharing a position means, and what an observer does.",
         points=["the seven positions and what each watches", "several operators on one position: who commands, who reads, who logs", "the observer on a position: sees what the operator sees, cannot command, attaches timed comments", "what a useful observation looks like (time, what happened, what the operator did, effect)", "the observation log export and where it is submitted"]),
    dict(id="NEW-CONSOLE-*", expand="console"),
    dict(id="NEW-SIM-BRIEF", week=9, when="homework of week 9", minutes=5, priority=1, audience="all students",
         title="Simulation day: how the session runs",
         purpose="Sets expectations for weeks 10 and 11 for operators and observers.",
         points=["the timeline of the evening: briefing, three hours on console, hot debrief", "the instructor injects failures; nobody is told which or when", "what operators are assessed on (the four rubric rows)", "what observers produce: the observation log during, the critique report by Thursday", "what to bring, when to arrive, what to export before leaving"]),
    dict(id="NEW-PORTFOLIO", week=11, when="homework of week 11", minutes=5, priority=2, audience="all students",
         title="The individual reflective portfolio",
         purpose="Explains the two portfolio briefs before the week 12 discussion.",
         points=["GNG 3100: a review of all the decisions you submitted over the course", "SYS 5186: a critical, literature-informed review of the mission design and the operations training from a systems-engineering perspective; the course textbooks count as literature", "choosing evidence from your decision logs and linking it to a rubric row", "the levels expected for each course code", "the AI-use note; due Thursday 22 April 23:59 in Brightspace"]),
]


def expanded() -> list[dict]:
    out = []
    for v in VIDEOS:
        if v.get("expand") == "seat":
            for k, (name, seat, pts) in SEAT_POINTS.items():
                out.append(dict(id=f"NEW-SEAT-{k}", week=2, when="homework of week 2 (your own subteam); the others by week 4", minutes=5,
                                priority=1 if k not in ("PROP", "COST") else 2, audience=f"students assigned to {name}; everyone by week 4",
                                title=f"Your subteam: {name}", seat=seat,
                                purpose=f"Introduces the {name} role before the subteam weeks.",
                                points=pts + ["your first three tasks in week 3 and where they are in the tool", "who you will need to talk to in the first hour"]))
        elif v.get("expand") == "console":
            for k, (name, pos, pts) in CONSOLE_POINTS.items():
                out.append(dict(id=f"NEW-CONSOLE-{k}", week=8, when="homework of week 8 (your own position)", minutes=6, priority=1,
                                audience=f"operators and observers of {name} in both teams", title=f"At the console: {name}", position=pos,
                                purpose=f"Shows the {name} console in use during LEOP and commissioning.",
                                points=pts + ["what to say on the loop and when", "what the observer of this position should watch for"]))
        else:
            out.append(dict(v))
    ids = pipeline_ids()
    for v in out:
        v["was"], v["id"] = v["id"], ids[v["id"]]
    assert len(out) == len(ids) == len({v["id"] for v in out}), "new_videos.py and video/new_video_ids.yaml disagree"
    return out
