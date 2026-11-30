# Author decisions — 27 Nov 2026, third round (binding)

Read BRIEF.md, DECISIONS.md and DECISIONS_2.md first; their rules still apply (EN + FR mirrored in European French, minimal targeted edits, re-read a file immediately before each edit, never run build_oer.py, report in review_2026-11/<ID>.md). Clone: /home/claude/fnewland/c2o.

## Ruling 24 — no computer-font blocks
Seventeen ``` code blocks render in DejaVu Sans Mono (list below). The author wants almost none of them in that font: each must become a proper Markdown table (book font), a numbered/indented list, or a generated figure in the house style (matplotlib, Montserrat, via design/docs/assets/figures/fig_<name>.py + i18n_fr_strings.py + make_all.py; smallest printed text ≥ 6.5 pt at 4.42 in print width, check with review_2026-11/measure_fonts.py), with a caption numbered in the chapter's sequence (renumber following figures/tables and all cross-references, EN + FR). Keep monospace only for literal code/command strings, if any. Duplicates (e.g. the §16.2.1 WBS text block repeats Figure 16.2) are deleted with a pointer to the existing figure.

| Ch | Block (first line) | Suggested form |
|---|---|---|
| 06 | three function trees (§6.2 EO, Astrocast IoT, §6.5 worked example) | generated tree figures or indented tables (ID, function, level) |
| 08 | interface-requirement listing (IR-PWR-001 …) | table (ID, requirement, interface, verification) |
| 11 | "Required data rate?" band-selection logic | decision table or flowchart figure |
| 13 | "For each subsystem or component" make/buy logic; BOM level structure; ITAR/EAR classification logic; procurement workflow | decision tables / numbered lists / table |
| 14 | ATIR(D) assignment logic | decision table |
| 16 | §16.2.1 WBS text tree | delete (Figure 16.2 shows it) or a compact table if the text needs it |
| 17 | ASCII protocol-layer table; TM / TC / AOS / Space Packet header layouts | real tables; header layouts as field tables (field, bits, value/meaning) |
| 18 | FDIR decision flow; NOM-SCI-001 procedure; anomaly response workflow | flowchart figure; procedure in the ops-card table format of ruling 25; numbered list |

## Ruling 25 — Chapter 19 is about the phases of mission operations, with ops reference cards and contingency cards
The book is not about simulations. Chapter 19 ("Rehearsing the Mission: Operations Simulation") must be rewritten as a chapter on **the phases of mission operations and their procedures**: pre-launch operational readiness, LEOP, commissioning, nominal operations, contingency and emergency operations, end of life / disposal — each with objectives, entry/exit criteria, staffing/positions and typical duration — and the **operations reference cards** (procedure cards) that carry them out, restored from the original course textbook's procedure catalogue (which drew on the EOSAT-1 simulator procedures: 7 LEOP, 13 commissioning, 12 nominal, 27 contingency, 5 emergency; sources in sim/configs/eosat1/procedures/** with an index procedure_index.yaml, FR in sim/configs/eosat1/i18n/fr/procedures/**; the author wrote these and may relicense them for the CC BY book). The anomaly section must be about **how best to handle anomaly situations**: the anomaly-handling method (detect → make safe → diagnose → recover → close out/lessons), and **contingency cards** that detail the response — not a set of simulation scenarios. The existing nine anomaly topics (battery under-voltage, communication loss, loss of fine pointing, unexpected safe mode, thermal exceedance, ground fault masquerading as spacecraft fault, mass memory full, command rejected, handover during an anomaly) become contingency/emergency cards or method guidance. Simulation-specific material (fidelity levels, scripting a rehearsal, simulation controller, debrief of a simulation) is removed; at most one short paragraph notes that procedures are validated before flight (ECSS-E-ST-70C operations validation) with a cross-reference.
- Cards are written for the book's running examples **EOSat-3U** (3U EO, no propulsion, UHF TC + S-band TM per agent G's equipment list in ch 12) and **UniSat-1**, simulator-independent (no EOSAT-1 parameter hex IDs, no simulator commands); use PUS-C service/subtype notation where a telecommand is named (ECSS-E-ST-70-41C), consistent with Ch 17–18.
- Card format (a book-font table): ID and title; phase/category; position lead and supporting positions; objective; preconditions (go criteria); required telemetry (parameter, expected value/limit); steps (action / telecommand / verification); abort or no-go criteria; end state and next card. Keep full cards for the important ones and a catalogue table for the rest.
- Keep consistency with Ch 17 (ground segment, LEOP timeline with the 30 min deployment / 45 min RF inhibit), Ch 18 (modes, FDIR levels, procedure types, mode power table) and Ch 16 (reviews: ORR, FRR, LRR, CRR/commissioning review, EOM review).
- Retitle the chapter (EN e.g. "Mission Operations Phases, Procedures and Contingency Cards"; FR equivalent); fix every cross-reference to Chapter 19 sections in other chapters, front matter ("How to use this book"), Part IV briefings, Ch 24, and the back-cover text in build_oer.py (BACK dict: "a full mission rehearsal" → operations phases and contingency cards) — lead will review build_oer.py edits.
- Learning objectives, summary, problems and references rewritten to match; references open/public-domain first (ruling 23).

## Ownership
| Agent | Owns |
|---|---|
| O — operations chapter | ch 19 (EN + FR, full rewrite), the three ch 18 blocks (ruling 24 row 18) and any ch 18 text needed for consistency, all cross-references to Ch 19, the BACK text in build_oer.py |
| M1 — mono blocks | ch 06, 08, 11, 13 blocks (+ new figures/captions/renumbering in those chapters) |
| M2 — mono blocks | ch 14, 16, 17 blocks (+ captions/renumbering in those chapters) |
