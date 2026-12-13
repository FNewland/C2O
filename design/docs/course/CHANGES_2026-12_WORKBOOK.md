# Course workbook: changes for winter 2027 (11 December 2026)

The course workbook keeps its files and its two PDFs (`learner_workbook_expanded.md`,
`orbit_north_week3_workbook.md`, their French twins in `fr/`; `pdf/en/SpaceCDF_Workbook.pdf`,
`pdf/fr/SpaceCDF_Workbook_FR.pdf`), so links to them still work. Its content now follows the
twelve Monday sessions of ORBIT NORTH, winter 2027 (`docs/plan_2027-01/ARCHITECTURE.md` §1), the
session plans of the course pack (`docs/orbit_north/winter2027/sessions/`) and SpaceCDF and mission
control as built on this date. The owner's decisions of 11 December are followed: the class chooses
the mission need in week 1 from example missions, and weeks 10 and 11 fly routine operations with
one contingency each.

## What changed

**Order.** Weeks 1 to 6 (design, in `learner_workbook_expanded.md`) and weeks 7 to 12 (operations
and reviews, in `orbit_north_week3_workbook.md`, which the build appends). Each week opens with a page:
in class, what to think about and decide, homework, the worksheets of the week. A table of the twelve
weeks with the homework follows the note to the learner.

**Numbering.** Worksheets are numbered by week: `LW-<week>.<n>` (design, 27 worksheets) and
`WB-<week>-<name>` (operations). `design/configs/worksheets/renumber_winter2027.yaml` maps every
November id and part to its new place; `design/scripts/apply_worksheet_renumbering.py` applies it
to files that name worksheet parts (the video storyboards). Decision ids (`D-x.y-NAME`) did not
change: the number in an id is the November worksheet, and the catalogue's `part` gives the new
one.

**Removed.** Click-by-click steps that SpaceCDF's task list and help now carry (November Parts
"SpaceCDF Tool Entry", "SpaceCDF Requirements Generation", "SpaceCDF Coverage Check", "SpaceCDF
Verification", "SpaceCDF Comparison", "SpaceCDF Tool Exploration", "SpaceCDF Compliance Checks");
anything that told students what the tool had already decided for them (ranked alternatives, the
"top three candidates" of the orbit trade, wizard defaults); Worksheet 1.1 Part A (the 17 processes
mapped to the tool); the November Worksheet 5.3 (mission simulation day) and Worksheet 5.4 Parts B,
E and F (now the operations sheets of weeks 10 to 12); the closing "Final Review and Presentations"
session text of the 2026 intensive; in the operations part, the graded day-2 quiz sheet and the paper
course evaluation.

**Kept and re-homed.** Every calculation and reasoning worksheet of November, by week and role: the
stakeholder matrix, problem statement and objectives (1.1), the space or non-space trade (1.2),
Canada and the rules that apply (1.5), MoE/MoP/TPM (2.1), requirements (2.2), functions and the
ConOps outline (2.3), orbital mechanics, debris and cascade (2.4), ground segment and contact time
(2.5), power and thermal, AOCS, link budget, structure and propulsion (3.2 to 3.5), standards (3.6),
cost (3.7), equipment, BOM, make or buy, export control (4.1), power by mode and interfaces (4.2),
operations concepts (4.4), mass budget and budget health (5.1), risk and FMECA (5.2), verification
(5.3), PDR readiness and presentation (5.4), lifecycle phases (6.1).

**New.**

| Week | Worksheet | Asks for |
|---|---|---|
| 1 | 1.1 Part A | the example missions discussed, who needs each, the one the class chose and the one you would have chosen |
| 1 | 1.2 Parts A, C | the approach your table defends, its weakest point; the class decision and the reasons given |
| 1 | 1.3 | the three create-mission choices (spacecraft type, orbit type, launch option): the need behind each, what it fixes, what would reopen it; what is left for later |
| 1 | 1.4 | the five MCR slides and the one minute |
| 2 | 2.1 Parts A, B | the MCR listening sheet; your stakeholder group's needs with measures, the three must-haves, the objection |
| 2 | 2.2 Part E | your mission requirements: coverage of needs, values still open with owner, verification method chosen |
| 2 | 2.3 Part F | the non-space segments defined together |
| 2 | 2.4 Part B | the orbit trade on the options your table nominated, criteria and weights set in the room, agreement with the score |
| 2 | 2.6 | a trade of your own, starting empty |
| 3 | 3.1 | working in your role: two missing requirements, the numbers you need and from whom, defaults accepted, two options, proposals sent and answered, the first roll-up |
| 3 | 3.2 D, 3.3 E, 3.4 D | your hand result against the analysis once its inputs are confirmed |
| 4 | 4.1 Part A | each element sized, decided or open, and why |
| 4 | 4.3 | the peer walk-through, as reviewer and as owner; the coverage report |
| 5 | 5.1 Parts A, D | the conflicts your subteam posted; a resolution with its cost to each role |
| 5 | 5.4 Part B | the decision you would least like to be asked about at the PDR |
| 6 | 6.1 | questions you expect, the board's two actions, the answers to the actions on your subteam |
| 7 to 12 | week pages | what happens, what to decide and the homework of each operations week |
| 10, 11 | WB-10-PLAN | how your crew shares the position, what you watch, what you say first; observing; the hot debrief |
| 12 | WB-12-FR, WB-12-SA, WB-12-PORT | the 15-minute mission review, the operations self-assessment, the portfolio outline (GNG 3100 decisions; SYS 5186 question and sources) |

**Operations part.** The 2026 team names become Garnet and Grey; the owner column of the
confirm-each-step tables and the briefing items name the seven mission-control positions (Flight
Director, Power & Thermal, Flight Dynamics, TT&C, Payload Operations, FDIR / Systems, Propulsion);
days become weeks and blocks; the paper observer axes become a short plan for observing, since
comments are saved in mission control (Comment, five tags) and exported as the observation log;
the console log is named (My console log). CTG-003 moved into Appendix WB-A. The propulsion card
already described the iodine thruster; no EOSAT-1 statement in the workbook still describes the
green-monopropellant module.

**In-tool worksheets.** `design/configs/worksheets/learner_workbook.yaml` and
`sim/configs/eosat1/worksheets/ops_week3.yaml` were regenerated from these files. The design map
(`worksheet_map.yaml`) was rewritten against the screens the week's guide tasks open, so the Now tab
offers the worksheet of the task in hand; the ops map follows the workbook order. The where-maps
were rekeyed (`moved_from`, `replaces`), and both screen-audit tables regenerated.

## Rebuild

```bash
python3 design/scripts/gen_worksheets.py && python3 design/scripts/gen_ws_audit.py
(cd sim && python3 tools/gen_worksheets.py && python3 tools/gen_worksheets.py --audit)
python3 design/docs/build_course_books.py --lang en --only workbook
python3 design/docs/build_course_books.py --lang fr --only workbook
(cd sim && PYTHONPATH=packages/smo-common/src python3 -m smo_common.downloads sizes)
```

## Still to do

- The course pack's next revision (required and optional content per week, the undergraduate and
  graduate split, the simulator until 23:00) will change the week pages' homework lines and may add
  an "optional" mark to worksheets; the workbook does not mark anything optional yet.
- Week 9 flies CTG-004 and CTG-030, which have no confirm-each-step page in Appendix WB-A yet.
- `design/docs/course/learner/worksheet_*.md` are the May 2026 per-worksheet sources of an excluded
  PDF and were not changed.
