# Preliminary Design Review: brief, report template and rubric

**What.** The whole class presents its preliminary design: the top level, then each subsystem. Then one team report.

**When.** In class on {{class:6}}. The merged deck is due in Brightspace on {{due:HW06-PDRDECK}} (folder "W06 PDR presentation"). The report is due on {{due:HW06-PDRREP}}. Your individual reflection is due at the same time and has its own template.

**Weight.** {{weight:A4}}, in three parts.

| Part | Who | Share of the course grade |
|---|---|---|
| Presentation | Marked per subteam; the top-level section is marked for the team leader and Systems roles | 10 % |
| Report | One team document; each subteam is marked on its own section and on the whole | 10 % |
| Individual reflection (design process, design tool, course so far) | Individual | 5 % |

{{grad:A4}}

## What a PDR decides

A Preliminary Design Review asks whether the design is complete and consistent enough to move to detailed design: the requirements are settled, each subsystem has a design that meets them with margin, the interfaces are known, the main risks have owners, and every requirement says how it will be verified. A review board asks questions and leaves actions.

## The presentation

| Part | Who | Time |
|---|---|---|
| Top level: the need, the concept, the requirements, the budgets with margins, the top risks, the licences the mission needs, the model philosophy, the test flow and the verification gaps still open, the conflicts resolved | Team leader and Systems | 15 minutes, then 5 of questions |
| Each subsystem: what it must do, the design chosen and one alternative rejected, its budget lines and margins, its interfaces, how its requirements will be verified, its open points | Each subteam in turn | 7 minutes, then 3 of questions |

- One merged deck for the class. The team leader role uploads it.
- One speaker per slide. Every member of a subteam speaks or answers a question.
- Include the decision you would least like to be asked about.
- Each subteam is also the review board for one other subteam: it asks the first question and leaves two actions, entered in the tool.
- You may present in English or French.

## The report

One document for the class, built from the review package exported from SpaceCDF (see the video on exporting content). Suggested length: 4 pages for the top level, 2 to 3 pages per subsystem, plus the exported tables as an annex.

### Report template

**1. The mission (team leader, Systems).** The need and who has it. The concept and the alternatives rejected. The mission and segment architecture, with the non-space segments. The top-level requirements. The mass, power, data and link budgets with margins. The top five risks. The licences and regulatory steps the mission needs (spectrum, remote sensing, debris mitigation, export control) and where professional advice would be required. The conflicts between subsystems and how each was resolved.

- 1.1 Verification: the verification matrix in summary (how many requirements at each level, by which methods), the model philosophy and its reason, the campaigns in order, and the draft test plan as the team corrected it. Say which gaps are still open, who owns each, and which are waived with what risk. Every must-have need and mission requirement shows its path to acceptance or to a check in orbit.

**2. to 10. One section per subsystem (the subteam, named).**

- 2.1 What the subsystem must do: the requirements on it, including the ones the subteam wrote.
- 2.2 The design: the elements, the equipment chosen, one alternative considered and why it was rejected.
- 2.3 The numbers: sizing results, budget lines, margins, and the assumptions behind them.
- 2.4 Interfaces: what the subsystem needs from others and gives to others.
- 2.5 How each requirement will be verified (method, level, stage, criterion), and the campaigns the subteam is part of.
- 2.6 Open points and risks, each with an owner.
- 2.7 The review board's two actions and the answer to each.

**11. Annex.** The exported review package (requirement tree, budgets, decision records, risk register), the verification matrix (CSV or PDF) and the test plan as corrected by the team.

**12. AI use.** One note for the team (see below).

## Rubric

The presentation and the report are marked on seven programme rubric rows; the reflection is marked on row 6.2, which is printed in its template. The table gives the share of the course grade each row carries inside this assessment.

{{rows:A4}}

Two lines of the tool's PDR checklist must pass before the review: no requirement is left with a verification gap that stops the PDR, and the model philosophy is recorded as a team decision.

For row 1.3, this is what each level looks like in the tool and in the report.

| Level | What the PDR pack shows |
|---|---|
| 1 | Methods named on some requirements; no levels or stages; no plan. |
| 2 | Every requirement has an entry; tests lack criteria; checks sit at one level only; no campaigns. |
| 3 (expected of GNG 3100) | Every requirement complete; criteria written from the measures; the roll-up reaches each requirement's level; must-have needs reach acceptance or orbit; campaigns proposed, edited and agreed; the model philosophy recorded with a reason. |
| 4 (expected of SYS 5186) | The plan argues its choices: analyses with the tests that validate them, protoflight risks named, regulatory requirements closed at the right stage, waivers with their risk, order problems resolved, the draft corrected by the team. |

{{rubric:1.2,1.3,3.1,3.2,3.4,2.4,4.4}}

Course outcomes assessed: LO 2, LO 3, LO 4, LO 5, and for SYS 5186 also LO G1 and LO G2.

{{ai}}
