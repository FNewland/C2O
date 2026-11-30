# Book 2 — Spacecraft Mission Operations: source inventory and production plan

Agent B2, 27 Nov 2026. Inventory and planning only: no book or course text was converted or edited. The only new files are this plan and the card prototype in `prototype/`.
Standards assumed: those Book 1 was held to (`design/docs/oer/review_2026-11/BRIEF.md`, `DECISIONS.md`, `DECISIONS_2.md`, `DECISIONS_3.md`): CC BY 4.0; neutral brand; EN plus European French kept 1:1; references verified, with public-domain/open sources preferred (ruling 23); no table or figure reproduced or "adapted" from a non-CC source (ruling 4); no monospace blocks (ruling 24); PUS-C notation TC[s,t]/TM[s,t]; an AIA declaration.

Contents: 1 Inventory · 2 Cross-cutting findings and risks · 3 Running example (spacecraft decision) · 4 Series boundaries · 5 Book 2 outline · 6 Course alignment (ORBIT NORTH Moodle) · 7 Conversion and review plan · 8 Ops-card design specification · 9 Prototype · 10 Questions for the author

---

## 1. Inventory of operations sources

Size = lines of Markdown unless stated. Licence key: **Own** = the author's own text, which he can relicense CC BY. (`sim/` is GPL-3.0, but the author holds copyright in the text and can dual-license it; the Book 2 front matter should say that the procedures are reused from the GPL simulator under the author's own CC BY grant.) **3P** = third-party content inside.
Specificity key: **H** = full of simulator/course specifics (hex parameter IDs, function IDs, SIDs, UI tabs, keyboard shortcuts, course days, dry runs, debriefs); **M** = mixed; **L** = generic.

### 1.1 Book 1 material (overlap baseline)

| Source | Covers | Size | Lang | Maturity | Spec. | Notes for Book 2 |
|---|---|---|---|---|---|---|
| `oer/chapters/17_ground_segment.md` | Ground-segment architecture, MCS, FDS, contact geometry, data volume, CCSDS stack, ops timeline, LEOP timeline (30 min deploy / 45 min RF inhibit), sizing, UniSat-1 minimum ground segment | 379 | EN+FR | Reviewed (R2, M2, ruling 20) | L | Book 2 **cross-refers** to it and does not repeat it. Book 2 adds the operator's view: displays, scheduling, station operations. |
| `oer/chapters/18_operations_and_fdir.md` | ConOps, modes, FDIR hierarchy, procedure types, ECSS-E-ST-70-32C structure, NOM-SCI-001 example, anomaly levels and workflow, Kepler case | 334 | EN+FR | Reviewed (O, P3) | L | Its design-side FDIR and procedure-structure text is the base Book 2 builds on. Book 2 should cite it, not duplicate it. |
| `oer/chapters/19_operations_rehearsal.md` (in tree now) | **Identical to** `ops_book/staging/ch19_phases_cards_en.md` (checked with `diff`) | 727 | EN+FR | — | — | According to the author's latest ruling (memory: Book 1 Ch 19 becomes a full mission rehearsal as a design walk-through), this text leaves Book 1. The lead must check that Book 1 is rebuilt **without** it, so that the two books do not ship the same cards. |
| `ops_book/staging/ch19_phases_cards_en.md` + `fr/…_fr.md` | Phases (pre-launch → disposal), console positions, card format (Table 19.4 mapped to ECSS-E-ST-70-32C), PUS-C services used (Table 19.5), 61-card EOSat-3U set (7 LEOP, 12 COM, 12 NOM, 22 CTG, 5 EMG, 3 EOL): 9 full cards, catalogue tables, anomaly method (detect → make safe → diagnose → recover → close out), ground-vs-spacecraft, EOL, UniSat-1 three-person card set | 727 (13.6 k words EN; FR 101 KB) | EN+FR | **High**: written to ruling 25, reviewed by agent O, open-source referenced | L | The best-written method text in the repo. **Re-use**: §19.1 phases, §19.2 card format, §19.6 anomaly method, §19.8 EOL. **Do not re-use** its EOSat-3U card values in Book 2 (see §3). It gives the house wording for "make safe" and for the end state of one card being the precondition of the next. |
| `ops_book/staging/ch19_rehearsal_v1_en.md` + FR | Why agencies rehearse, structuring a rehearsal, role allocation, scripting phases, 9 anomaly scenarios, debrief, UniSat-1 rehearsal | 414 | EN+FR | Reviewed but superseded by ruling 25 | M | Source for one short Book 2 section on operations preparation: validation, training and rehearsal campaigns (§5, Ch 13). Scenario library → contingency cards. |

### 1.2 Course textbook and handouts (`design/docs/course/`)

| Source | Covers | Size | Lang | Maturity | Spec. | Notes |
|---|---|---|---|---|---|---|
| `orbit_north_week3.md` "Part 2 — CubeSat Operations", Ch 5–16 | Ch 5 ops overview, 9 positions, passes/shifts/voice loop, room layout, EOSAT-1 in 600 words; Ch 6 positions in depth; Ch 7 MCS, tab sets, MPS, procedure panel, FDIR panel, PUS primer, S8 function IDs, keyboard shortcuts; Ch 8 pass ops; Ch 9 voice loop, NOM-001/CTG-003/NOM-012 walkthroughs, dry runs, voice-loop master class; Ch 10 LEOP; Ch 11 commissioning; Ch 12 contingency mindset and decision tree; Ch 13 operator calculations (pass timing, eclipse-exit SoC, pointing RSS, delayed-TM gap, link margin, desat scheduling); Ch 14 ~57 quick-reference cards (procedure-card HTML divs, colour-keyed); Ch 15 TM/FDIR/monitoring reference (46 S12 rules, 32 S19 rules, escalation ladder, command list); Ch 16 nine position case studies | 10 010 (90.8 k words) | EN; FR `fr/orbit_north_week3.md` 10 214 | Mature as **courseware**; reconciled against the simulator (Oct 2026 renumbering) | **H** (799 hex IDs; dry runs/debriefs 22×; §7.9 shortcuts; "Day 3" framing; editor's notes about paper artefacts) | **Main source** for Parts II–IV. Its value is the operational knowledge. The prose must be rewritten: much of it is console instructions. Ch 13 and Ch 16 convert with little change (Ch 16 case studies are invented narratives and must be labelled as illustrative). |
| `orbit_north_week3_workbook.md` | Mission facts, position sheets, pass-arithmetic exercises, quiz banks, anomaly ticket forms, observer worksheets, handover forms | 1 752; FR 1 763 | EN+FR | Courseware | H | End-of-chapter problems; the anomaly-report and handover forms become figure-forms in Ch 12 and Ch 17 (book font, not monospace). |
| `facilitator_book_expanded.md` Appendix B "Operations-Position Reference" (lines 10204–10500) | Per-position briefing (FD, SPACON, AOCS, EPS, Thermal, TT&C, Payload, FDS, Propulsion, GS, MM); positions vs the 7 MCS consoles; staleness rule | ~300 | EN+FR | Good | M | Ch 4 (positions). Its "design roles vs operations roles" box bridges to Book 1 Ch 21. |
| `facilitator_book_expanded.md.pre-reorient` Sessions 5.1–5.4 (8476–9746) and `facilitator/session_5_*.md` (1 192), `learner/worksheet_5_*.md` (895) | Ground segment, ops concepts (the ancestors of Book 1 Ch 17–18), mission simulation day, final review | ~1 270 + 2 087 | EN (FR for the expanded book only) | Superseded by Book 1 Ch 17–19 | M | **Low value**: already mined for Book 1. Use only to recover the PROBA-2 example and exercise ideas. Do not convert. |
| `instructor_book.md` | 5.10 scenario catalogue (4 breakpoints, 36 anomaly scenarios, multi-anomaly rules); Mission Simulation Day walkthrough; LEOP/commissioning anomaly menus; Ch 18 anomaly cue cards (cue, first indicator, recovery card, pass criterion, 5 debrief questions) | 981; FR 980 | EN+FR | Courseware | **H** (scenario files, line indices) | The "first indicator" fields of the cue cards are the best symptom descriptions in the repo, so mine them for the **Trigger** rows of contingency cards. Instructor and debrief material stays in the course. |
| `3_WEEK_SYLLABUS*`, `COURSE_PLAN*`, `back_cover.md` | Course logistics | 69–564 | EN+FR | — | H | Not for the book. |

### 1.3 ORBIT NORTH course design (`design/docs/orbit_north/`)

| Source | Covers | Size | Lang | Spec. | Notes |
|---|---|---|---|---|---|
| `week3/training_day1.md`, `training_day2.md` | Training-day plans: positions, voice loop drills, MCS orientation | 233 / 187 (+FR) | EN+FR | H | Exercise ideas only. |
| `week3/student_tool_reference.md` | MCS, planner and procedure panel for students | 280 (+FR) | EN+FR | **H** | Appendix D (using the simulator) only. |
| `week3/student_procedure_quickref.md` | Procedure quick reference | 198 (+FR) | EN+FR | H | Cross-check against the card catalogue. |
| `week3/sim_leop_instructor.md`, `sim_commissioning_instructor.md`, `breakpoint_spec.md` | Instructor scripts and breakpoints | 221 / 204 / 225 (+FR) | EN+FR | H | Course only. |
| `week3/peer_review_worksheets.md` | Observer critique worksheets | 223 (+FR) | EN+FR | H | Optional appendix on operations debriefing and lessons learned (method only). |
| `WEEK3_ULTRAPLAN.md`, `OUTCOMES_MAP_*`, syllabi, recruitment | Course design | 116–499 | EN+FR | H | Course only. Outcomes map → Book 2 learning objectives. |

### 1.4 Simulator documentation (`sim/docs/`, GPL repo, author's text)

| Source | Covers | Size | Lang | Maturity | Spec. | Notes |
|---|---|---|---|---|---|---|
| `OPERATIONS_GUIDE.md` | Quick start, MCS, TM monitoring, commanding, planner, anomaly response procedures, common scenarios, trends/history, reports, troubleshooting, training scenarios, LEOP & commissioning sequence | 1 804 (+FR) | EN+FR | Good, current | **H** | Ch 6, 8, 11 (tool concepts) and Appendix D. |
| `PUS_SERVICE_REFERENCE.md` | Every implemented PUS service (1–3, 5, 6, 8, 9, 11–13, 15, 17–20), MCS dialog, error handling, command sequences | 1 310 (+FR) | EN+FR | Good | M–H | Ch 3. Separate the generic ECSS-E-ST-70-41C facts (cite the standard, our own wording) from EOSAT-1 subservice choices. |
| `PROCEDURE_SCHEMA.md` | Canonical procedure schema, adapters, `tlm_check` vocabulary, linking 64 manual procedures | 189 | EN | Engineering doc | H | Ch 7 (how procedure execution tools model a procedure). Concepts only. |
| `OBCP_GUIDE.md` | S18 on-board control procedures: format, semantics, examples, limitations | 194 (+FR) | EN+FR | Good | M | Ch 3/7 (on-board vs ground procedures, S11 vs S18). |
| `INSTRUCTOR_GUIDE.md` | Instructor console, scenarios, breakpoints, failure injection, reproducibility, debrief | 707 (+FR) | EN+FR | Good | H | Ch 13 (training) at most one section; otherwise course. |
| `LINK_BUDGET_AND_RATES.md` | BEACON/LOW/HIGH ladder, link budget, G/T | 750 (+FR) | EN+FR | Good | M | **Ops level only** (which rate when, and why); the RF detail goes to *Signals from Space*. |
| `PARAMETER_MAP.md` | Parameter IDs | 571 | EN | Data | H | Appendix B data only (no hex IDs in the text). |
| `ops_research/*` (FD, TT&C, AOCS, EPS/TCS, OBDH/FDIR, payload requirements) | Position requirements: scope and authority, equipment, commands/TM, procedures, training scenarios, MCS display needs, planner needs, alarm escalation, command verification gates, GO/NO-GO, shift handover, dual-station coordination | 6 009 | EN only | Research notes, marked "For Simulation Use Only"; TT&C **partly superseded** (rates) | M–H | Strong material for Part II (MOC tools from each position's needs) and Ch 5 (FD §11–15). Needs fact-checking and current-config reconciliation. |
| `sim_fidelity/*`, `gap_analysis/*`, `review_2026-07`, `plan_2026-08*`, `design_2026-08`, `web_2026-10` | Development records | — | EN | — | H | Not book material. |
| `EOSAT1_Spacecraft_User_Manual.docx` (747 paras, Issue 2.0, Apr 2026), `EOSAT1_Commissioning_Procedures.docx/.html`, `EOSAT1_Commissioning_Pass_Plan.html`, `EOSAT1_Failure_Modes_Catalog.html/.pdf`, `EOSAT1_SMO_Design_Document_Web.html`, `design_document.html` (inspected, not converted) | User manual; LEOP/commissioning procedures in phases 0–6; a 9-pass commissioning plan over Troll and Iqaluit; failure-mode catalogue with cascading chains | 22–564 KB | EN | **Stale** (April 2026: older than the rate ladder, the time architecture, the SAFE-tier rename and the procedure renumbering) | H | Use **only** the failure-mode catalogue's cascading-chain idea (Ch 16) and the pass-plan format (Ch 8, regenerated from the current planner). Do not cite the numbers in these files. |
| `source_material/` | CERISE boom-strike case study docx, debris-impact scenario and recovery-procedure drafts, architecture brief, curriculum `.skill` files | — | EN | Inputs | — | **3P risk**: check where the CERISE text comes from before using it. The 1996 CERISE collision itself is public record and can be told in our own words from public sources. |

### 1.5 Simulator configuration and manuals (`sim/configs/eosat1/`)

| Source | Covers | Size | Lang | Maturity | Spec. | Notes |
|---|---|---|---|---|---|---|
| `procedures/**` + `procedure_index.yaml` | **70 procedures**: LEOP 7, COM 13, NOM 14, CTG 30 (CTG-018 retired → 29 active), EMG 6. Each has objective, prerequisites (checkboxes), required telemetry table, required commands table, steps with TC/Verify/GO-NO-GO, revision history with author rulings | 11 401 + index | EN; FR 70 `.md` + `.i18n` JSON | **High**: machine-gated (procedure gates and command-service tests), flown by the author (Aug 2026 LEOP findings) | **H** (hex IDs, func IDs, SIDs, voltages for a 28 V-class bus) | **Primary source for every Book 2 card.** Conversion means reformatting into the card spec (§8), replacing hex IDs with parameter names, and keeping mnemonics as identifiers. Four FR files have a different heading structure from EN (`thermal_exceedance`, `emergency_safe_mode`, `obc_reboot`, `software_upload`), so the FR and EN content must be reconciled before conversion. |
| `manual/00–12`, `commissioning_sequence_walkthrough.md` | Mission overview, per-subsystem operations manuals (EPS, AOCS, TCS, OBDH, TT&C, payload), orbit ops, FDIR, LEOP, commissioning/contingency, desk procedures, RF simulation, time and clocks; command reference (3 707) | ~11 300 | EN; FR for all except `09_command_reference` | Good, current | M–H | Subsystem-from-the-operator chapters (Ch 2, Ch 15 sections) and Appendix B. `12_time_and_clocks` → Ch 3 (CUC, time correlation). |
| `mcs/role_analysis/*` (7 consoles) | Per-console needs analysis | 1 378 | EN | Good | H | Ch 4 and Ch 6. |
| `mcs/positions.yaml`, `gonogo_matrix.yaml`, `alarm_procedures.yaml`, `limits.yaml`, `displays.yaml`, `voice/voice_loops.yaml`, `planning/*.yaml`, `orbit.yaml`, `mission.yaml`, `monitoring/`, `fdir/` | Authoritative data: 7 consoles, GO/NO-GO matrix, voice loops, ground stations (Iqaluit, Troll, Svalbard), orbit (513 km, 97.39°, LTAN ~10:00) | — | — | Authoritative | — | **Single source of truth for numbers.** Every number in Book 2 is checked against these files (as Book 1 did with datasheets). |

### 1.6 Ops-centre tools research and other material

| Source | Covers | Size | Notes |
|---|---|---|---|
| `docs/plan_2026-11/R2_ops_tools.md` | Survey of open MCS/ops tools (Yamcs, OpenC3 COSMOS, SCOS-2000, Open MCT, …) with sources; what SMO keeps and why | 345 | **Ch 6–8 and 11**: gives a vendor-neutral account of real MOC tool classes. Facts marked "unverified" in it must be verified. |
| `docs/plan_2026-11/Simulator instructor station design.md` (also a claude.ai project doc) | Instructor-station research: SIMSAT/SIMULUS, SimSup, cross-domain instructor features, debrief evidence; sourced | 105 | Ch 13 (training and simulation campaigns). |
| Pictorial mission control displays: claude.ai project doc (not readable from this session); summary in `docs/plan_2026-11/SCREEN_REVIEW.md` and `shared/ui-viz/README.md` | Display design principles: picture first, number on demand, no decorative readouts | 372 | **Ch 6** (TM display design). The project doc has to be exported into the repo before the Ch 6 agent can use it. |
| `docs/plan_2026-11/LOGBOOK_SPEC.md`, `INSTRUCTOR_CONSOLE_DESIGN.md`, `R4_failures.md`, `WORKSHEET_SCREEN_AUDIT_OPS.md` | Logbook/operations log, instructor console, failure taxonomy, ops worksheet–screen audit | 321 / 302 / 235 / 1 049 | Ch 11 (logs, anomaly tracking), Ch 16 (failure taxonomy). |
| `video/storyboards/V-OPS-01…13`, `V-CON-04…06`, `V-PLN-01` | Video scripts (CC0) per card and topic | YAML | Cross-reference from chapters; check scripts and cards agree. |
| `video/lexicon/acronyms.yaml`, `en.yaml`, `fr.yaml` | Bilingual acronym and terminology lexicon | — | Book 2 glossary and FR terminology (it already fixes the EN/FR pairs). |
| `sim/defects/**` | Defect and review records | — | Not book material; useful for "lessons learned" sidebars only. |

### 1.7 Overlap and duplication map

- **Positions:** week3 Ch 5.4/Ch 6, facilitator App B, `role_analysis/*`, `ops_research/*` §1–2, staged Ch 19 §19.1.3 and Book 1 Ch 21 all describe the same seats. The position *counts and names disagree*: "nine control-room positions" with ten roles listed in week3 Ch 6 (§6.1–6.10); eleven roles in App B (adds Propulsion); seven consoles in `positions.yaml`; deck L11 says "nine people, seven consoles"; staged Ch 19 uses FD, TT&C, EPS, AOCS, DH, PAY, FDyn, LOG; Book 1 has 16 *design* positions. Book 2 needs one canonical table (§5 Ch 4).
- **Procedures:** the same 70 procedures appear four times, with drift: as simulator files, as week3 Ch 14 cards (57, older layout), as instructor-book cue cards and as student quickref. The simulator files are canonical.
- **PUS:** `PUS_SERVICE_REFERENCE`, week3 §7.6–7.7, Book 1 Ch 17 §17.3, staged Table 19.5 and `09_command_reference`.
- **Anomaly method:** week3 Ch 12, Book 1 Ch 18 §18.5, staged Ch 19 §19.6, OPERATIONS_GUIDE "Anomaly Response". Staged §19.6 is the best-written of the four.
- **LEOP timeline:** Book 1 Ch 17 §17.4.3, week3 Ch 10, `manual/09_leop`, OPERATIONS_GUIDE "LEOP & Commissioning Sequence". These are for **two different spacecraft** (EOSat-3U and EOSAT-1).

---

## 2. Cross-cutting findings and risks

| # | Finding | Evidence | Action in Book 2 |
|---|---|---|---|
| R1 | **Wrong or suspect references in week3** | `CCSDS 660.0-G-3 — PUS green book`: CCSDS 660.x is XTCE (660.2-G-2 is the XTCE element description; [ccsds.org](https://public.ccsds.org/Pubs/660x2g2.pdf)); CCSDS publishes no PUS green book. `CCSDS 520.0-G-4 — Mission Operations Reference Model`: series 520.0-G is the MO *Services Concept* (G-3); identifier and title look conflated. "ESA *Operations Manual for Mission Control*": no public document of this title found; treat as **invented**. "NASA APPEL voice-procedure materials": too vague to cite. | Reference agents verify every item (as Book 1's REF-1…4 did) and replace with open/public-domain sources. |
| R2 | **Stale numbers** | week3 §7 still uses 500 km and a "retired 450 km" rate sizing (line 6747), against 513 km in config; ops_research TT&C is superseded on rates; EOSAT1 docx/html are from April 2026. Book 1/staged Ch 19 gives the original catalogue as "7/13/12/27/5"; the simulator has 7/13/14/30/6 (29 active CTG). | Every number re-derived from `sim/configs/eosat1/*.yaml`, with a number log like Book 1's `XREF_NOTES.md`. |
| R3 | **Simulator/course specificity** | 799 hex IDs in week3; UI tabs, shortcuts, "Pass Override", "Day 3", editor's notes on paper artefacts | Hex IDs, function IDs, SIDs and UI references are removed from the body text. Parameter names and command mnemonics stay as EOSAT-1 identifiers (they make sense to any reader). All simulator how-to goes into Appendix D. |
| R4 | **Paywalled derivation** | week3 Ch 13 calculations and Ch 6 position text were AI-drafted from general knowledge. Likely shadow sources: SMAD/New SMAD (passes, link margin), Wertz ADCS (desat), Squibb/Boden/Larson *Cost-Effective Space Mission Operations*, Sellers. | Paywall pass per ruling 23. Preferred open sources: NASA SP-2016-6105, NASA *State of the Art of Small Spacecraft Technology* (ground data systems & ops chapter), NASA *Basics of Space Flight* (JPL), NASA LLIS lessons learned, CCSDS blue/green books (facts only), ECSS-E-ST-70C / 70-11C / 70-32C / 70-41C (facts only, own wording), ESA open papers (SpaceOps proceedings where open access), FAA AC 120-51E CRM and AC 120-71B SOPs (US government works). |
| R5 | **Third-party content** | `source_material/CERISE…docx`; possible screenshots of third-party tools in research docs | Use none of it as-is; retell public facts in our own words. Tool screenshots: only own SMO screenshots (GPL code, author's images). |
| R6 | **Invented case studies** | week3 Ch 16 (parasitic load, cooler, BER, …) are fictional EOSAT-1 narratives | Keep them, but label each "illustrative case". Pair each with one real, sourced case (Kepler, Hubble gyro, PROBA-2, CERISE, etc.). |
| R7 | **EN/FR drift in procedures** | 4 procedure files differ in heading structure | Reconcile before conversion (French i18n tooling exists: `design/docs/i18n/BRIEF_MULTIFILE.md`). |
| R8 | **Duplicate content across the two books** | Book 1 Ch 19 in the tree = staged phases/cards text | The lead confirms the Book 1 Ch 19 rewrite before Book 2 copy-editing starts. |
| R9 | **Glyph gap** (affects Book 1 too) | Crimson Text has no `≈`, `☐`, `✓`, `■`; WeasyPrint silently falls back to DejaVu | The card CSS avoids them (boxes drawn in CSS, icons in SVG). For Book 1: grep for `≈` and render it in Montserrat or replace it with "about". |

---

## 3. Running example: which spacecraft Book 2 flies

**Recommendation: EOSAT-1 (6U Earth-observation CubeSat, 12.0 kg dry, 513 km / 97.39° SSO, LTAN ~10:00, stations Iqaluit, Troll and Svalbard, BEACON/LOW/HIGH TM ladder) is the single flight example of Book 2.** EOSat-3U and UniSat-1 appear only as cross-references.

Reasons:
1. It is the author's standing ruling: EOSAT-1 is the flight example for operations and the simulator (memory, `areas/northern-fire-and-ice-example.md`).
2. **A card set that already exists and has been flown.** The 70 EOSAT-1 procedures already exist in EN and FR, are machine-gated, and were flown by the author in Aug 2026. Re-deriving them for EOSat-3U (as staged Ch 19 did, 61 cards) would mean writing and checking procedures for a spacecraft nobody can fly.
3. **A way to verify the cards that Book 1 lacked.** Every Book 2 card can be executed on the open GPL simulator and MCS. That makes the cards testable: a reviewer agent can fly each card and confirm its verification column.
4. **Alignment with the course.** The course (decks L10–L13, videos V-OPS-01…13, assessments weeks 9–12) flies EOSAT-1, and the deck uses the simulator's three-digit IDs (§6).
5. EOSAT-1 has the features an operations book needs that EOSat-3U lacks by design: propulsion and manoeuvres, GPS, a cryocooled FPA, redundancy switch-overs, S18 OBCPs and a three-tier link. These give the full spread of contingencies.

How the Book 1 examples relate:
- **Ch 1 bridge** "From EOSat-3U to EOSAT-1": a one-page comparison table. EOSat-3U is the design you closed in Book 1; EOSAT-1 is a 6U sister with a larger bus, flown here because it has an open simulator. The staged 61-card EOSat-3U catalogue becomes a worked problem set: derive EOSat-3U's card set from EOSAT-1's by removing what it does not carry. That reuses the staged text's derivation logic.
- **UniSat-1** keeps one section, "Minimum operations for a three-person team", from staged §19.9.
- Note from memory: the design example for SpaceCDF and the course videos is now **Northern Fire and Ice**, while Book 1 uses EOSat-3U. Book 2 is not affected, because EOSAT-1 stays the flight example. The series should still decide whether Book 1's later editions migrate to Northern Fire and Ice (question Q1).

---

## 4. Series boundaries (what Book 2 leaves to sibling volumes)

Book 2 is volume 2 of a planned series of open space books: (1) *Concurrent Spacecraft Design*, (2) *Mission Operations*, *Signals from Space* (RF chain; separate SatGroundSegment project), a *Space Situational Awareness* volume (Orrery project), and possible future volumes on power, ADCS and OBC/data handling. Book 2 treats every subsystem **from the operator's view**: what you monitor, what you command, what goes wrong.

| Topic | Book 2 covers (ops level) | Left to |
|---|---|---|
| Mission design, budgets, FDIR *design*, ConOps writing, ground-segment sizing, CCSDS frame and packet fields | Short recap with cross-references only | **Book 1** (Ch 8–13, 17, 18) |
| RF chain: antennas, LNAs, modulation and coding theory, link-budget derivation, Doppler physics, SDR receivers, G/T | Which rate or mode to use when; reading link margin, RSSI and BER on a display; station configuration and Doppler pre-compensation as operator actions; ground-vs-spacecraft link triage | ***Signals from Space*** |
| Orbit determination theory, conjunction assessment maths, catalogue maintenance, space-domain awareness | Using TLEs and OD products; pass prediction; conjunction screening response (CDM received → assess → decide → plan avoidance or accept); the collision-avoidance decision process and who decides | ***SSA volume*** (Orrery) |
| Battery chemistry, array physics, EPS design | SoC/energy-balance monitoring, load shed, eclipse seasons, battery thermal limits | Future **power** volume |
| Attitude dynamics, estimation and control law design | Mode transitions, pointing checks, wheel momentum management, desat scheduling, sensor/actuator contingencies | Future **ADCS** volume |
| OBC architecture, flight software, file systems, EDAC design | Reboots, watchdogs, memory scrub/patch (S6), OBCP use (S18), time correlation (S9), storage management (S15) | Future **OBC/data handling** volume |
| Simulators as software (model fidelity, SMP2) | Simulation campaigns as an *operations preparation* activity (one section) | Not in the series (simulator docs) |

The ops-card format (§8) is specified as a **series-wide component**, so that a future power or ADCS volume can print subsystem cards in the same layout and with the same IDs.

---

## 5. Book 2 outline

Working title: *Spacecraft Mission Operations — An Open Textbook on Flying a Small Satellite* (FR: *Exploitation des missions spatiales*). The source column refers to §1. **New** = must be written fresh. Word estimates are EN body text without cards.

**Front matter** (ISBN block, CC BY, AIA, series page, how to use the book, card-reading key: prototype page 1). ~3 k words.

### Part I — Foundations

| Ch | Title | Sections | Sources | Est. words |
|---|---|---|---|---|
| 1 | From design to operations | Ops lifecycle and the ECSS-E-ST-70 operations activities; operability; the hand-over from the design team; the bridge from EOSat-3U to EOSAT-1 | week3 §5.1–5.3; staged §19.1; Book 1 Ch 18.1 (cross-ref); **New** bridge | 5 k |
| 2 | The flight example: EOSAT-1 and its ground segment | Spacecraft from the operator's view (subsystem by subsystem: what is monitored, commanded, at risk); modes and mode transitions; orbit and passes; stations; TM rate ladder at ops level | week3 §5.7; `manual/00–07`; `mission.yaml`, `orbit.yaml`; LINK_BUDGET_AND_RATES (ops level) | 8 k |
| 3 | Packets, services and the life of a telecommand | PUS-C for operators (services 1, 3, 5, 6, 8, 9, 11, 12, 15, 17, 18, 19, 20); verification stages; time (CUC, correlation); on-board vs ground automation (S11, S18) | PUS_SERVICE_REFERENCE; OBCP_GUIDE; `manual/12`; week3 §7.6–7.7; V-CON-05/06 | 8 k |

### Part II — The mission operations centre and its tools (expanded per author scope update)

| Ch | Title | Sections | Sources | Est. words |
|---|---|---|---|---|
| 4 | The operations centre: layout, positions and authority | MOC layouts (main control room, support rooms, backroom engineering); one canonical position table (role, console, owns, never does); authority and GO/NO-GO matrix; staffing by phase; small-team mappings (3, 5, 9 people) | week3 Ch 5.4–5.6, Ch 6; facilitator App B; `role_analysis/*`; `positions.yaml`, `gonogo_matrix.yaml`; ops_research §1–2; staged §19.1.3 | 9 k |
| 5 | Voice loops, console discipline and shift handover | Loop structure and naming; addressing pattern; call types; GO/NO-GO polls and holds; anomaly call-outs; crew resource management; shift handover and the operations log | week3 Ch 9.1–9.2, 9.5, 9.9; ops_research FD §11–15; `voice_loops.yaml`; workbook drills; FAA AC 120-51E (PD) | 7 k |
| 6 | The mission control system: telemetry, limits, alarms and commanding | TM processing chain; parameter database; displays (alphanumeric, pictorial, synoptic, plots); display design principles; limits, staleness, alarms and acknowledgement; command stacks, verification, two-key commands; overview of open MCS tools | week3 Ch 7.1–7.2, 7.5, 7.8; OPERATIONS_GUIDE (MCS, TM, commanding); pictorial-displays report, SCREEN_REVIEW, `shared/ui-viz`; `displays.yaml`, `limits.yaml`, `staleness.yaml`; R2_ops_tools | 10 k |
| 7 | Procedures and procedure-execution tools | ECSS-E-ST-70-32C procedure bodies; procedure languages and automation levels; the procedure runner (step, verify, branch, hold); procedure validation (ECSS-E-ST-70C); configuration control and revision; the ops-card format | PROCEDURE_SCHEMA; week3 §7.4; staged §19.2; Book 1 §18.4 (cross-ref); `procedure_index.yaml`; **New** validation section | 7 k |
| 8 | Planning and scheduling | Long-, medium- and short-term planning; pass plans; activity types and resource modelling (power, data, thermal); time-tagged and OBCP commanding; plan validation and uplink; the daily cycle | week3 Ch 7.3, Ch 8; OPERATIONS_GUIDE planner; `planning/*.yaml`; ops_research planner sections; V-PLN-01; pass-plan format regenerated | 8 k |
| 9 | Flight dynamics operations | Orbit products (TLE, OD, ephemeris); pass and eclipse prediction; attitude products; manoeuvre planning and execution at ops level; **conjunction screening response** (cross-ref SSA volume) | week3 §6.8, §9.6, Ch 13.2–13.3; LEOP-003; ops_research AOCS; `orbit.yaml`; **New** conjunction section | 7 k |
| 10 | Ground stations and networks | Station scheduling and booking; station configuration per pass; multi-station and network operations (commercial, volunteer); the ground-vs-spacecraft triage; RF at ops level (cross-ref *Signals from Space*) | week3 §6.9; ops_research TT&C; `ground_stations.yaml`, `rfsim.yaml`; `manual/11` (ops level); staged §19.6.3 | 6 k |
| 11 | Archives, trending, reporting and anomaly tracking | TM archive and retrieval (S15, delayed TM); trend analysis and long-term health; daily/weekly reports; the operations log and logbooks; anomaly reports, tickets and review boards; lessons learned | OPERATIONS_GUIDE trends/reports; LOGBOOK_SPEC; workbook ticket forms; Book 1 §18.5.3 (cross-ref); R4_failures | 6 k |

### Part III — Operations phases and their cards

| Ch | Title | Sections | Sources | Est. words + cards |
|---|---|---|---|---|
| 12 | Phases of operations and operational readiness | Phase table (objectives, entry/exit criteria, staffing, duration); ORR/FRR/LRR; the card set and how it is derived | staged §19.1–19.2; Book 1 Ch 16 reviews (cross-ref) | 5 k |
| 13 | Preparing the team: validation, training and simulation campaigns | Operations validation; training and certification of controllers; simulation campaigns (as an ops activity, short) | staged rehearsal_v1 (condensed); instructor-station research; INSTRUCTOR_GUIDE (concepts) | 4 k (author decision Q3) |
| 14 | LEOP | Separation to Sun-pointing; first pass (silent-pass rule); running order; red lines; 7 cards | week3 Ch 10; `procedures/leop/*`; `manual/09_leop`; V-OPS-02, 04–09 | 5 k + 7 cards |
| 15 | Commissioning | Unit-by-unit check-out, calibration, payload first light, commissioning review; 13 cards | week3 Ch 11; `procedures/commissioning/*`; `commissioning_sequence_walkthrough`; V-OPS-12/13 | 5 k + 13 cards |
| 16 | Routine operations | The daily cycle; operator calculations (pass timing, eclipse-exit SoC, pointing RSS, delayed-TM gap, link sanity, desat scheduling); 14 cards | week3 Ch 8, Ch 13; `procedures/nominal/*` | 8 k + 14 cards |

### Part IV — Anomalies, contingencies and emergencies

| Ch | Title | Sections | Sources | Est. words + cards |
|---|---|---|---|---|
| 17 | Handling anomalies | Method (detect → make safe → diagnose → recover → close out); FDIR from the operator's view (S12/S19, the escalation ladder); contingency vs emergency; ground vs spacecraft; cascading failures; decision-making under pressure; illustrative and real cases | staged §19.6; week3 Ch 12, Ch 16; Book 1 §18.3/18.5 (cross-ref); Failure Modes Catalog (chains); instructor cue-card "first indicators" | 9 k |
| 18 | Contingency cards | 29 active CTG cards, grouped by subsystem; full spreads for the most important (~12), quick cards for the rest | `procedures/contingency/*`; week3 Ch 14.4 | 3 k + 29 cards |
| 19 | Emergencies, end of life and disposal | 6 EMG cards; EOL passivation and disposal (Canadian licence conditions, ISO 24113 at ops level); **New** EOL cards (3) | `procedures/emergency/*`; staged §19.8; **New** EOL cards | 5 k + 9 cards |

### Part V — Reference

| App | Title | Sources | Est. |
|---|---|---|---|
| A | Card catalogue and cross-index (ID, title, family, lead, trigger, next card, simulator file, video) | `procedure_index.yaml`; video course order | 8 pp |
| B | Telemetry, monitoring and FDIR reference (S12 rules, S19 event-actions, escalation ladder), generated from config | week3 Ch 15; `monitoring/`, `fdir/` | 15 pp |
| C | Flying the cards on the open simulator and MCS (the **only** place for UI, tabs and shortcuts) | OPERATIONS_GUIDE quick start; student_tool_reference | 10 pp |
| D | Glossary and acronyms (EN/FR) | `video/lexicon/*` | 8 pp |
| — | Back matter (references, AIA acknowledgement, index) | as Book 1 | — |

**What to drop:** course logistics, day-by-day plans, dry runs, observer and debrief scripts, instructor injection menus and breakpoints (they stay in the course); hex parameter IDs, function IDs and SIDs in the text; UI keyboard shortcuts outside App C; editor's notes about paper artefacts; the superseded Sessions 5.x; stale April 2026 docx/html numbers; the staged EOSat-3U card values (kept only as a problem set).
**What to write new:** the Ch 1 bridge; the Ch 6 survey of open MCS tool classes; the Ch 7 procedure-validation section; the Ch 9 conjunction-response section; the Ch 10 network-operations section; the Ch 19 EOL cards; real, sourced case studies; learning objectives, summaries and problems for every chapter.
**Estimated length:** about 140–150 k words of body text plus 72 cards. At Book 1's density (152 k words → 716 pp) that is about 560–620 pp. Card pages: about 24 spreads (48 pp) plus about 48 quick cards at two per page (24 pp), so about 72 pp of cards. To reach a more practical ~450 pp, trim Part II to ~55 k words and push App B into an online appendix (question Q4).

---

## 6. Course alignment (ORBIT NORTH Moodle, `design/moodle/`). Plan only, no edits

| Course item | Book 2 chapter to cite | What the expanded MOC/tools content would add | ID / name match |
|---|---|---|---|
| Deck **L10** "From design to operations: ground segment and MCS" (79 lines; week 3 day 1) | Ch 1, 2, 3, 6 | The deck covers packets, services and the life of a TC. Missing: TM display design, limits/staleness/alarms, the open-tool landscape (Ch 6), station scheduling (Ch 10) | Uses LEOP-001/002/003, COM-001, NOM-001: three-digit simulator IDs, **match** the Book 2 IDs if the recommendation below is adopted |
| Deck **L11** "Control room: positions, voice loop, anomaly response" (day 2) | Ch 4, 5, 17 | Missing: room layouts, the GO/NO-GO authority matrix, shift handover structure, the anomaly-report lifecycle (Ch 11) | "Nine people, seven consoles" with 10 roles listed: **must match** Book 2's canonical position table (Ch 4). Book 2 should adopt the console names of `positions.yaml` and the role names used in L11. |
| Deck **L12** "Simulation briefing: LEOP and commissioning" (day 3) | Ch 14, 15 (cards); Ch 12 | Missing: entry/exit criteria per phase as a table, commissioning review | LEOP-001…007, COM-001/005/009/011: **match** |
| Deck **L13** "Nominal operations and contingency" (day 4) | Ch 16, 17, 18 | Missing: operator calculations (Ch 16), the anomaly method as a named sequence | CTG-001 under-voltage and CTG-019 no-TM at pass: **match** the simulator. The staged EOSat-3U IDs (CTG-01, CTG-05) do **not**. |
| `W3DOCS:tools`: Student tool reference | App C; Ch 6–8 | Book chapters give the "why" behind the tool reference | n/a |
| `W3DOCS:training`: Training days 1–2 | Ch 4, 5, 13 | Voice-loop drills could cite Ch 5 | n/a |
| `W3DOCS:sim`: procedure quickref + peer-review worksheets | Ch 14–18, App A | The quickref should become a subset of Book 2 quick cards (same layout) | Must be regenerated from the same card sources |
| Videos **V-OPS-01…13** (card walkthroughs: NOM-001, LEOP-001…007, alarm to ticket, under-voltage, no TM at AOS, Sun→nadir, first light) | Each video cited from its card's footer (App A index) | — | Titles use LEOP-001 etc.: **match** |
| **V-CON-04** FDIR, **V-CON-05** packets/services/HK, **V-CON-06** life of a TC, **V-PLN-01** plan a pass | Ch 17, 3, 3, 8 | — | — |
| Assessment wk 9 "console readiness quiz" | Ch 3–7, 14–18 | Question bank could draw on Book 2 problems | — |
| Assessment wk 10–11 "operator shift" (pass plans, procedure log, anomaly tickets, logbooks) | Ch 8, 11, 17 | Ch 11 gives an anomaly-ticket standard the rubric can cite | — |
| Assessment wk 10–11/12 "observer critique report" | Ch 13 (debrief method) | — | — |
| Assessment wk 12 "final mission review" | Ch 1 (design→ops) | Ch 1 bridge supports "what operations showed about design decisions" | — |
| Manifest `oer("chapters 18 and 19")` references (days 2–4) | — | These now point to Book 1 chapters that are being rewritten | **Re-point to Book 2** chapters when Book 2 is published (course edit later; not done here). |

**Card numbering recommendation:** Book 2 uses the simulator's IDs exactly (LEOP-001…007, COM-001…013, NOM-001…014, CTG-001…030 with CTG-018 shown as retired, EMG-001…006; new EOL-001…003). The decks, videos and handouts then match without change, and every card maps 1:1 to its simulator file. The prototype's two-digit IDs (LEOP-01, CTG-01) come from the staged EOSat-3U cards and are there **only** to show the layout.

---

## 7. Conversion and review plan (mirrors Book 1's process)

Directory: `design/docs/ops_book/` → `chapters/NN_*.md`, `fr/chapters/`, `cards/` (one YAML or Markdown file per card, rendered by the build into the card HTML of §8), `build_ops.py` (fork of `build_oer.py` with the card CSS), `review/` (reports).

| Phase | Work | Agents | Effort (agent-sessions) |
|---|---|---|---|
| 0 Preparation | Author rulings on §10 questions; freeze simulator config as the "Book 2 baseline" (commit hash); export the pictorial-displays and instructor-station project docs into the repo; reconcile the 4 EN/FR procedure files; write `ops_edit_spec.md` (like `oer_edit_spec.md`) and the number log | Lead + 1 | 2 |
| 1 Card pipeline | Card schema (YAML: header fields, GO list, TLM, abort, steps, branches, end/next) + converter from `procedures/*.md`; `build_ops.py` card renderer; FR strings from the FR procedure files | 1 tooling agent | 3 |
| 2 Draft by part | Part I (Ch 1–3), Part II-a (Ch 4–6), Part II-b (Ch 7–11), Part III (Ch 12–16), Part IV (Ch 17–19), Part V | 6 text agents | 6 × 2 = 12 |
| 3 Cards | Convert 70 + 3 EOL; decide spread vs quick card; each card **flown on the simulator** (scripted runner or by hand) and its verification column checked | 2 card agents + 1 fly-test agent | 6 |
| 4 Facts and numbers | Every number against the frozen config; cross-chapter knock-on list | 1 (like E/G) | 2 |
| 5 References | Verify every citation (title, number, URL, section); replace invented/paywalled; open/PD first (R1, R4) | 2 (like REF-1…4) | 3 |
| 6 Copyright and paywall | Ruling 4 audit of tables/figures; ruling 23 paywall reword; plagiarism scan against open sources (CCSDS, ECSS wording, NASA) | 2 (like C, P1–P3) | 3 |
| 7 Figures | MOC layout, TM chain, procedure lifecycle, planning cycle, pass geometry, anomaly method, FDIR ladder, phase timeline; matplotlib in house style + i18n strings; smallest text ≥ 6.5 pt; own SMO screenshots (EN and FR UI) | 2 (like FIG-A/B) | 4 |
| 8 French | European French, 1:1 headings; identifiers stay English; lexicon from `video/lexicon/fr.yaml`; card FR from FR procedures | 2 | 4 |
| 9 Integration and build | Cross-references, numbering, index, ISBN block, AIA, cover (cream ground-track variant), print/ebook PDFs EN+FR; visual QA of every card page (no splits) | Lead | 3 |
| 10 Proof and author review | Proofread pass and author questions | 2 + author | 2 |

**Total ≈ 48 agent-sessions** (Book 1 used about 26 review reports on an existing text; Book 2 is mostly a rewrite), plus about 3–5 days of author review spread over the phases. Critical path: 0 → 1 → 3 (cards) in parallel with 2 → 4/5/6 → 8 → 9.
Rules carried over from Book 1: minimal edits once a chapter is in review; EN changes mirrored in FR; one owner per file; never run the build except the lead; each agent writes `review/<ID>.md` (findings table + author questions).

---

## 8. Ops-card design specification (series-wide component)

### 8.1 Purpose and principles
A card is read under time pressure, sometimes at the end of a night shift, often photocopied in black and white and clipped to a console. So:
1. One card is either **one page**, a **two-page spread that opens flat**, or a **half-page quick card**. A card never splits anywhere else.
2. **Colour is never the only cue.** Every family has a text tag, a shape icon and a band style, and is legible in greyscale (verified: `prototype/card_proto_p2_grey.png`, `_p6_grey.png`).
3. Read order equals use order: **brief** (what, when, who, limits, abort) before **do** (steps), then **close** (end state, next card, sign-off).
4. One step, one verification. Every step that sends a TC has a verification visible in telemetry, with a timeout, and an IF NOT response.
5. The end state of one card is the precondition of the next: the "Next card" box is mandatory, and contingency cards name their recovery card.
6. Book typography: **Crimson Text** for content (readable at 8.3–8.6 pt), **Montserrat** for labels, IDs, telemetry values and TC tokens (and for glyphs Crimson lacks). Page **6.14 × 9.21 in**, cream `#fffce9`, ink `#1a1a1a`, rule `#b9b29a`, tint `#f4eed2`. No monospace (ruling 24).
7. Reusable across the series: the schema carries `spacecraft` and `series_volume` fields, and the families can be extended (e.g. a power volume's EPS-only cards keep the same layout).

### 8.2 Formats and page-break rules

| Format | Use | Layout | Break rule |
|---|---|---|---|
| **Spread** (default full card) | Any card with a full step table (most LEOP/COM, key NOM, key CTG/EMG) | **Left page, brief side:** header band, objective, trigger (CTG/EMG), GO preconditions, required telemetry, background (≤ 80 words), ABORT box, console-notes lines. **Right page, do side:** continuation band (ID, title, "side 2 of 2"), step table, end state + next card, sign-off, footer | `break-before: left` on the card, `break-before: right` on the do side. If the steps overflow the right page (rare), the step table continues with a repeated header row and the continuation band, and the close block moves with the last two step rows. A blank recto before a spread is allowed and carries no running head. |
| **One page** | Short cards (≤ 5 steps, ≤ 4 TLM rows, no background) | Brief and do on one page | `break-before: page`; whole card `break-inside: avoid`; if it does not fit, promote it to a spread (never shrink fonts below the spec) |
| **Quick card** (half page) | Outline contingency/emergency cards, handover, simple checks | Slim band + five-row table: Trigger · Make safe · Diagnose (or Hand over) · Recover · End state; sign-off | Fixed height 3.72 in; two per page, separated by a dashed cut line; `break-inside: avoid` |

Inside every card: header band, abort box, trigger, GO list, telemetry table and close block are `break-inside: avoid`; step rows `break-inside: avoid`; the step-table `thead` repeats.

### 8.3 Fields (left to right, top to bottom)

| Block | Fields | Notes |
|---|---|---|
| Header band | ID (Montserrat ExtraBold 17 pt, family colour, with shape icon) · family tag (e.g. "LEOP · NOMINAL", "CONTINGENCY · ORANGE") · revision and date · spacecraft · title (Montserrat SemiBold 11 pt) · meta row: Lead · Support · GO authority (or "FD direct" for EMG) · Phase/When · Estimated duration | Severity (Yellow/Orange/Red) is written in the tag for CTG and EMG cards, in words |
| Objective | One sentence, italic | |
| Trigger (CTG/EMG only) | Boxed in the family colour: "any one of …", plus the severity escalation rule | Replaces "entry point" |
| GO preconditions | Check-box list, two columns | A box you cannot tick is a NO-GO |
| Required telemetry | Table: parameter · GO limit / watch for · red line (or a compact 4-column variant for short lists) | Parameter **names**, never hex IDs. Values in Montserrat 6.8–7 pt |
| ABORT / HOLD | Black frame, hatched left stripe, octagon icon; ABORT and HOLD keywords; boxed go-to card IDs | "Applies at every step" |
| Steps | Columns: # · Who · Action / telecommand · Expected verification · check box. TC token as a boxed chip `TC[8,1]` + function in words (EOSAT-1 mnemonic allowed as identifier). Italic **IF NOT** line in the verification cell | Widths ≈ 13 pt / 28 pt / 47 % / rest / 11 pt |
| Hold points | Full-width tinted row with a black **HOLD** pill: who polls whom, and what GO is for | |
| Branch rows | Indented full-width rows: **IF** condition → action or boxed card ID | |
| Close | End state (left) · Next card (right, big arrow + ID + title) | Mandatory |
| Sign-off | Four rules: Lead · Flight Director · Pass/station (or anomaly no.) · times UTC | |
| Footer | Spacecraft card set · ID · revision · side x of y | Later: video ID and simulator file reference |

### 8.4 Families and visual conventions

| Family | Colour (Book 1 palette) | Icon | Band style (greyscale cue) |
|---|---|---|---|
| LEOP | `#1f4e79` deep blue | triangle up | tinted band, 3.2 pt top rule |
| COM | `#6a1b9a` purple | diamond | tinted band, top rule |
| NOM | `#2e7d32` green | circle | tinted band, top rule |
| CTG | `#c55a11` burnt orange | warning triangle with "!" | **thick 7 pt left bar + light hatched band** |
| EMG | `#9b1c1c` deep red | octagon with "!" | **near-black band, white text** |
| EOL | `#5f5f5f` grey | triangle down | tinted band, top rule |

Icons are inline SVG (no font glyph dependence). Boxed card IDs (`go-to`) are Montserrat Bold on tint with a 0.7 pt frame. Screen/EPUB: same HTML, centred 6.14 in column on cream (`@media screen`). The half-page cut line is dashed. Minimum printed text is 5.8 pt for label caps and 6.2 pt for TC tokens, so the card text is ≥ 6.2 pt except uppercase micro-labels. Figures in Book 1 follow the ≥ 6.5 pt rule, so the lead may want the micro-labels raised to 6.2 pt.

### 8.5 Source mapping (simulator procedure → card)
`Objective` → Objective; `Prerequisites` → GO list (TT&C link etc.); `Required Telemetry` → TLM table (names only); `Required Commands` → the TC chips in the steps (the commands table is dropped); `Procedure Steps` (TC/Verify/Note/GO-NO-GO) → step rows, hold rows and branch rows; `Off-nominal` / "IF" text → IF NOT lines, branch rows or the ABORT box; revision notes → revision field (the history goes to App A).

---

## 9. Prototype

Files in `design/docs/ops_book/prototype/`:
- `card_proto.html`: standalone HTML+CSS, Book 1 fonts from `../../assets/fonts`, Book 1 colours.
- `card_proto.pdf`: WeasyPrint 70.0, 6.14 × 9.21 in, 6 pages.
- `card_proto_p1.png` … `card_proto_p6.png` (110 dpi), plus `card_proto_p2_grey.png` and `card_proto_p6_grey.png` greyscale checks.

Pages: (1) "How to read an operations reference card", with the family key and reading rules; (2–3) **CTG-01 Battery under-voltage load shed**, a contingency spread (brief side and do side); (4–5) **LEOP-01 First acquisition of signal and first command**, a nominal spread; (6) two half-page quick cards, **CTG-22** shift handover with an open anomaly and **EMG-03** loss of communication. Content is adapted from the staged EOSat-3U cards (values as of 27 Nov 2026; re-check against Book 1 Ch 12 before any reuse), with "check the spacecraft first" added to CTG-01 from the author's simulator ruling P3.
Iterations: v1 overflowed one page per card at the book's table density, so the spread format was adopted. Further fixes: compact telemetry variant, HOLD-row text shortened, go-to chips kept unbroken, runhead fixed for quick cards, ✓ glyph replaced by a CSS box, console-notes lines added on the brief side, key page fitted to one page.
Known limits: the prototype is hand-written HTML, while production cards should be generated from card YAML. The two-digit IDs are EOSat-3U staging IDs, not the Book 2 IDs.

---

## 10. Questions for the author

| # | Question |
|---|---|
| Q1 | Running example confirmed as **EOSAT-1 (6U)** with EOSat-3U/UniSat-1 as cross-references only? Should the series later move Book 1 to Northern Fire and Ice (now the SpaceCDF/video design example)? |
| Q2 | Adopt the simulator's three-digit card IDs (LEOP-001 …) in Book 2, to match decks and videos? |
| Q3 | Keep a short Ch 13 on validation, training and simulation campaigns (an operations-preparation activity), or leave all simulation material to the course? |
| Q4 | Length target: full (~600 pp) or trimmed (~450 pp, App B online only)? |
| Q5 | Canonical position set for Book 2: the 7 consoles of `positions.yaml` with the 10–11 roles of L11/App B? (Counts currently disagree across sources.) |
| Q6 | May EOSAT-1 command mnemonics and parameter names appear on cards as identifiers (they are GPL-simulator names, relicensed CC BY by you)? Recommended: yes; no hex IDs. |
| Q7 | Spread as the default full-card format (as prototyped), with half-page quick cards for outlines? |
| Q8 | Before production, freeze a simulator config baseline (commit hash) that the book's numbers are tied to? |
