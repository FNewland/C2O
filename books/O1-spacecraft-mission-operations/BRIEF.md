# Book 2 production brief: *Spacecraft Mission Operations*

Author: Franz Newland (sole human author). Licence: CC BY 4.0. Languages: English first, European French to follow, heading for heading. Target: ready for the author's Winter 2027 ORBIT NORTH course. Publication date to match Book 1: January 2027. Draft chapters for Part II and the cards are needed first.

The plan is in `INVENTORY_AND_PLAN.md`. The author ruled on its §10 questions on 28 Nov 2026 and accepted every recommendation.

## Author rulings (28 Nov 2026)

1. **Flight example: EOSAT-1 (6U),** the spacecraft the open simulator and the course fly. EOSat-3U from Book 1 appears only in the Ch 1 bridge and in problem sets.
2. **Card IDs:** the simulator's three-digit IDs (LEOP-001, COM-xxx, NOM-xxx, CTG-xxx, EMG-xxx), matching the slides and videos.
3. **Card format:** a two-page spread is the default, as specified in plan §8 and `prototype/card_proto.html`. Short procedures get half-page quick cards. A card never splits across pages except as a spread.
4. **Positions:** the simulator's seven consoles are canonical. The other roles in the slides and appendix (9–11) are described as combined or support duties mapped onto those seven. There is one canonical position table, in Ch 4.
5. **The operations centre and its tools:** describe them generically, with the open simulator and MCS suite as the running example. Real centres (ESOC, CSA, NASA, commercial operators) appear only from public sources.
6. **Illustrations:** the author's own uOttawa-IBM Cyber Range photos ("I took them") may illustrate a real operations room. Screenshots of the open simulator and MCS (the author's own software) may be used.
7. **Training:** keep a short Ch 13 on operations validation, training and certification, and simulation campaigns as an operations activity. How to run a simulation exercise stays in the course.
8. **Length:** about 450 printed pages. The full telemetry and FDIR reference (App B) is published online. Part II is about 55 k words.
9. **Baseline:** the book's numbers are tied to the simulator configuration frozen at the C2O commit recorded in `NUMBER_LOG.md`. Every number in the text comes from that configuration or is computed from it.
10. **Bilingual:** yes, French after the English is stable.
11. **Authorship:** Franz Newland is the sole human author. The book carries the same AI statement as Book 1 (AIA logo; the AI is a tool, not an author) and invites contributors to future editions.

## Writing rules (carried over from Book 1)

**Voice and spelling**
- British/Canadian spelling. Present tense. Clear and direct, with no hype. Short paragraphs. Define every acronym at first use in each chapter.
- The book is about operations, not about using the simulator. Simulator UI, tab names and keyboard shortcuts appear only in App C. No hex parameter IDs, function IDs or SIDs in the text: use parameter and command names.
- No course logistics: no days, dry runs, observer scripts or instructor menus.

**Chapter structure.** Every chapter has:
- a one-paragraph opening;
- learning objectives (4–6, measurable verbs);
- sections;
- a summary;
- 6–10 problems;
- references.

**Standards notation.** PUS-C is written TC[s,st] / TM[s,st], as in Book 1.

**Copyright**
- Tables and figures from all-rights-reserved sources (ECSS, CCSDS, SMAD, any textbook) are never copied as they are. State the facts in the book's own words and build our own tables.
- Quotes are under 15 words.
- Prefer open and public-domain sources (NASA, ESA public pages, CCSDS blue books by number and title, FAA advisory circulars, the CubeSat Design Specification).

**References**
- Every reference must exist and say what the text claims. Earlier drafts contained invented citations: "CCSDS 660.0-G-3 PUS green book" is wrong (660 is XTCE), and an ESA "Operations Manual for Mission Control" could not be found. Do not carry these forward.
- If you cannot verify a source, do not cite it.

**Format**
- Markdown, the same dialect as Book 1 (`design/docs/oer/chapters/*.md`): `**Table N.M** — caption` above tables, `**Figure N.M** — caption` below figures, `$…$` maths.
- Use book-font tables or figures, never code blocks, for anything that is not real code.

**Series boundaries**
- Cross-refer to sibling volumes by title only:
  - *Concurrent Spacecraft Design* (Book 1);
  - *Signals from Space* (the RF chain);
  - *Space Situational Awareness Analysis*.
- Keep RF at operations level, conjunctions at the level of the operator's response, and subsystems from the operator's view: what you monitor, what you command, what goes wrong.

**Process**
- One owner per file. Do not run another agent's build.
- Each agent writes `review/<ID>.md`: a findings table, the numbers it used with their config source, and questions for the author.

## Directory layout

```
design/docs/ops_book/
  BRIEF.md  INVENTORY_AND_PLAN.md  NUMBER_LOG.md  ops_edit_spec.md
  chapters/NN_slug.md         English chapters (00 = front matter)
  fr/chapters/                French (later)
  cards/<ID>.yaml             one file per card (schema in cards/SCHEMA.md)
  figures/                    figure scripts, using C2O/design/docs/assets/figures/oer_style.py
  build_ops.py                fork of design/docs/oer/build_oer.py with the card renderer
  review/                     agent reports
```

## Chapter numbering (plan §5)

| Part | Chapters |
|---|---|
| Part I | 1 From design to operations · 2 The flight example: EOSAT-1 and its ground segment · 3 Packets, services and the life of a telecommand |
| Part II | 4 The operations centre: layout, positions and authority · 5 Voice loops, console discipline and shift handover · 6 The mission control system · 7 Procedures and procedure-execution tools · 8 Planning and scheduling · 9 Flight dynamics operations · 10 Ground stations and networks · 11 Archives, trending, reporting and anomaly tracking |
| Part III | 12 Phases of operations and operational readiness · 13 Preparing the team · 14 LEOP · 15 Commissioning · 16 Routine operations |
| Part IV | 17 Handling anomalies · 18 Contingency cards · 19 Emergencies, end of life and disposal |
| Part V | App A card catalogue · B TM/FDIR reference (online) · C flying the cards on the open simulator · D glossary EN/FR |
