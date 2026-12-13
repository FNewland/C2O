# O1 Spacecraft Mission Operations: Revision 1 (iodine thruster), for review

Revision of 11 December 2026. It revises the published edition, *Open Educational Resource edition 1.0,
January 2027*, built on 30 November 2026 and sent to eCampusOntario (EN e-book 844 pp, FR e-book 932 pp). The
published PDFs in `design/docs/pdf/` are unchanged; students and the public site still get them.

The revision is built from the current sources with `python3 books/kit/build_revision.py O1`:

| File | Pages | Size |
|---|---|---|
| `Spacecraft_Mission_Operations_REVISION1.pdf` (EN) | 850 | 26.7 MB |
| `Spacecraft_Mission_Operations_REVISION1_FR.pdf` (FR) | 934 | 28.0 MB |

Every page except the covers carries "Revision 1 for review · 11 December 2026" at the foot, left-hand running heads add "Revision 1 for review", the title and credits pages say what the copy is, and the cover has a band with the
same words and the edition it revises. Page numbers below are the folios printed at the foot of each page
(they equal the PDF page numbers). When you leave a note on the drafts page, the page is saved with the
edition you were reading ("EN 348", "FR 390").

## 1. Why there is a revision

EOSAT-1's propulsion changed after the book was published: the LMP-103S-class green monopropellant module
(0.4 kg, 0.33 N, about 71 m/s) was replaced by an NPT30-I2-class iodine gridded-ion thruster (0.378 kg of
solid iodine, 0.80 mN at 60 W, specific impulse 1165 s, about 354 m/s on the full load). The design note is
`docs/compliance/EOSAT1_IODINE_BASELINE.md`; the simulator procedures were revised in commit 578debc.

The book's sources were changed in one commit, 4ea2825 (4 December 2026), with the policy "minimal edits to
the published book": only passages that state EOSAT-1's propulsion as fact were changed, EN and FR
together. General teaching about propellant budgets, burns and passivation stays. A second pass on
11 December 2026 fixed what a search of the first revision PDFs still found: Table 1.5's mass row, §17.3.2's
tank-pressure monitoring and the monitoring, limit and parameter counts that went with it, and two card
spreads that ran onto a third page. The full log is in `CHANGES.md` (entries of 2026-12-04 and 2026-12-11).
Nothing else in the book's text changed since the published build (commit 77a9368); the other commits since
then only removed review scratch files.

## 2. Chapter by chapter

| Ch. | What changed | EN p. | FR p. |
|---|---|---|---|
| 1 | Table 1.3, Deactivation row: disposal card ends with the propulsion safed and inhibited (was "propellant depleted") | 32 | 35 |
| 1 | Table 1.4 (§1.5), monitoring and control database row: 48 ground limit entries (was 49) | 37–38 | 40–41 |
| 1 | Table 1.5, Form factor and mass row (12.378 kg with 0.378 kg of iodine) and Propulsion row (iodine gridded-ion thruster, 0.80 mN, about 354 m/s on the full iodine load) | 42 | 46 |
| 1 | Table 1.6 (§1.6.3), disposal-card row: same wording as Table 1.3 | 45 | 49 |
| 2 | Table 2.1, Form factor and mass (0.378 kg iodine, 12.378 kg) and Propulsion rows | 54 | 58 |
| 2 | §2.5.1 What it is: rewritten for the iodine thruster (solid iodine in a heated reservoir, RF discharge, neutralisers, 1165 s, about 460 disposal arcs) | 66 | 71 |
| 2 | §2.5.2 What you monitor and command: reservoir temperature bands, beam current, grid voltage; arming sequence with a 12-minute warm-up and the 85/95 °C thermostat | 66 | 72 |
| 2 | §2.5.3 What goes wrong: iodine loss, failed neutraliser, grid short, failed ignition, overheated reservoir | 67 | 73 |
| 2 | Table 2.7 (§2.6.1), heater row: iodine reservoir, 20 W, 85/95 °C | 68 | 74 |
| 2 | Summary table, Propulsion row | 89 | 99 |
| 2 | Problem 4, now "Arc interlocks" | 90 | 101 |
| 3 | §3.4, service 12 paragraph and source line: 38 monitoring definitions, 29 WARNING and 9 ALARM (was 41, 30, 11) | 111 | 123–124 |
| 3 | §3.7.4 On-board control procedures: the manoeuvre OBCP waits 840 s and hands the heater to its thermostat | 127 | 141 |
| 4 | Table 4.2, Propulsion console row; §4.3.4 Seeing versus commanding (the reservoir heater is a thermal circuit) | 150, 158 | 169, 178 |
| 4 | §4.4, on-board autonomy: 38 monitoring definitions | 165 | 185 |
| 5 | Table 5.1, EPS/TCS loop row, and the paragraph on Propulsion's two loops (§5.2.3) | 188 | 211 |
| 6 | §6.1 (459 telemetry parameters, 48 ground limit bands, 38 monitoring definitions) and §6.6 (38 definitions, 48 ground limit bands); were 458, 49 and 41 | 224, 244–245 | 253, 275 |
| 6 | §6.8.4 Critical commands and two-step commanding: arming interlocks; note under Figure 6.7 | 258 | 291 |
| 6 | Figure 6.7 regenerated (two-step burn sequence) | 260 | 294 |
| 8 | Table 8.3, Orbit manoeuvre row: 2700 s (2400–3600 s), reservoir warm-up then a 20 min arc | 314 | 353 |
| 8 | Table 8.4, Manoeuvre-day row (one 20 min arc per orbit): 39.6 W, +5.5 W margin, and one new sentence after the table | 316 | 355 |
| 8 | §8.3.6 Attitude, momentum and propellant: 0.378 kg of iodine, about 354 m/s, firing hours and firings bind first | 318 | 358 |
| 9 | §9.5.1 EOSAT-1's propulsion: thruster data, rocket equation gives about 354 m/s against 65.8 m/s needed; firing time, firings and daylight power are the limits | 348 | 390 |
| 9 | §9.5.2 From need to burn: steps 1, 2 and 5 (4.3 h of firing per m/s; reservoir warm-up; ignition) | 349 | 391 |
| 9 | §9.5.3 Interlocks and aborts: reservoir 80–110 °C, 19 g of iodine, neutraliser, aborts; a warm-up, ignition and arc take 33 of about 61 sunlit minutes | 350 | 392 |
| 9 | §9.6.5 Sizing an avoidance manoeuvre: 0.05 m/s is a 13-minute arc | 356 | 400 |
| 9 | Summary rows (Manoeuvres, EOSAT-1 CAM) and Problem 5 (iodine load 0.30 kg) | 358, 359 | 401, 403 |
| 11 | Table 11.2 (§11.3.3), trending row: iodine estimate and reservoir temperature after each arc | 397 | 442 |
| 12 | Table 12.2, End of life row: propulsion safed and inhibited | 420 | 470 |
| 13 | Table 13.3 (§13.3.3), competence 5: an iodine reservoir warm-up | 450 | 504 |
| 16 | §16.3.4 and Table 16.3, phasing firing times: 7.6, 3.8 and 2.5 min at 0.80 mN | 582–583 | 645–646 |
| 16 | §16.4.4 Manoeuvre planning (NOM-004): reservoir warm-up and battery margin | 608 | 671 |
| 16 | §16.4.13 Manoeuvre execution (NOM-013): warm-up, thermostat, arming checklist | 641 | 705 |
| 16 | §16.4.14 End-of-life disposal (NOM-014): reserve of 40 m/s, 170 h of firing and 500 firings | 646 | 710 |
| 15 | §15.3, COM-008 inventory and its source line: 38 monitoring definitions | 542 | 602 |
| 16 | Problem 4, Phasing (thrust 0.80 mN, Isp 1165 s, 12.378 kg) | 649 | 713 |
| 17 | §17.3.2 On-board monitoring: 38 definitions; the thruster example now describes the reservoir band (−20 to 105 °C) and alarm (110 °C) watched by rule 8002, the iodine, specific-impulse and velocity-change monitors, and the iodine loss found on the ground; "arc aborts on attitude error and on a reservoir out of band"; source line | 665–667 | 733–734 |
| 17 | Table 17.5 (§17.3.3), propulsion event-action rows: arc abort; reservoir over 110 °C turns the heater off; iodine loss sets the inhibit | 667 | 735 |
| 17 | Summary, fault management row: 38 monitors | 693 | 763 |
| 18 | §18.7 Payload and propulsion: CTG-028 paragraph | 743 | 815 |
| 19 | §19.3 End of life, the decision: reserve of 40 m/s, 170 h and 500 firings | 770 | 844 |
| 19 | Table 19.2 (§19.4.3), passivation row: propulsion safed and inhibited, solid iodine left unheated | 776 | 850 |
| 19 | §19.5.2, retitled "The disposal arcs"; Table 19.3 (35.6 m/s as about 460 arcs over 30 days, 1800 s watchdog); the 360 km option now fits the budget | 778–779 | 853–854 |
| 19 | Figure 19.2 regenerated (perigee over the 30-day campaign) | 781 | 856 |
| 19 | §19.6 Passivation, Table 19.4: iodine left as a solid, pressurant row removed, arming row | 782 | 857 |
| 19 | §19.8 Reporting and close-out: iodine left on board, state of the reservoir | 785 | 861 |
| 19 | §19.9 The end-of-life cards: NOM-014 description; Figure 19.3 regenerated (card chain) | 786, 788 | 862, 864 |
| 19 | Summary rows | 799 | 877 |

Appendix B (telemetry, monitoring and FDIR) is published online and is not in the PDF. Its files
`online/appendix_b_tm_fdir.md` and `online/appendix_b_tm_fdir_fr.md` were regenerated for the iodine
parameters and need to be re-posted with the revision.

## 3. Card by card

The seven cards come from the simulator procedures and were checked against `commands/tc_catalog.yaml` and
`telemetry/parameters.yaml` (0 unknown telecommands or parameters, against 10 before the edits).

| Card | What changed | EN p. | FR p. |
|---|---|---|---|
| NOM-004 Manoeuvre planning | `prop.tank_pressure` (retired) replaced by `prop.tank_temp`; iodine and velocity red lines from `mcs/limits.yaml`; heater at T−15 min and `HEATER_AUTO_MODE` at T−3 min; CAM as a 26 min arc; reserve 40 m/s, 170 h, 500 firings | 610–611 | 674–675 |
| NOM-013 Manoeuvre execution | Warm-up at T−15 min; `HEATER_AUTO_MODE(circuit=2)` after the 80 °C point; neutraliser precondition; IGNITION state; 0.80 mN thrust, 0.48 mN red line; beam and reservoir abort criteria; heater off after every arc. Wording tightened on 11 December so the spread fits two facing pages | 644–645 | 708–709 |
| NOM-014 End-of-life disposal burns | Rewritten from simulator revision 2.0: about 460 arcs of 0.078 m/s over about 30 days; `PROP_SET_LIMITS` defaults (1800 s watchdog); `PROP_ISO_OPEN` removed; the depletion step replaced by an iodine record; title kept. Steps 4 and 6 tightened on 11 December so the French spread fits two pages | 790–791 | 866–867 |
| CTG-028 Propulsion anomaly | Rewritten: `PROP_ISO_CLOSE`, `prop.latch_*` and `prop.tank_pressure` removed; make-safe is heater off and `PROP_NEUT_SELECT`; trigger list from the simulator's entry criteria | 746 | 818 |
| EOL-001 Passivation | Iodine residue, no pressurant | 792–793 | 868–869 |
| EOL-003 Close-out | Iodine left on board in the final report | 796–797 | 872–873 |
| LEOP-004 Solar wing deployment | One off-nominal note: the iodine reservoir heater (was the catalyst-bed heater) is already off in LEOP | 484–485 | 542–543 |

## 4. Scripts and figures rerun for the revision

`scripts/number_log.py` (mass and propulsion rows on the iodine keys, heater and firing powers, 48 limit
entries; `NUMBER_LOG.md`, `numbers.json`), `scripts/D3_calc.py` and `scripts/D4_calc.py` (354.3 m/s,
15 472 s per m/s, 774 s for a 0.05 m/s CAM, phasing 455 / 227 / 152 s), `scripts/gen_appendix_b.py` (EN, FR).
Figures 6.7, 19.2 and 19.3 regenerated in EN and FR. Nothing was rerun for this build: the revision PDFs
were made from the committed outputs.

## 5. Please check

A search of the text of both revision PDFs finds no leftover of the monopropellant baseline in a passage
about EOSAT-1. The leftovers found in the first build (Table 1.5's mass row, §17.3.2's tank-pressure
monitoring, and NOM-013 and the French NOM-014 running onto a third page) are fixed in this build; every card
spread fits on two facing pages again. `scripts/check_card_names.py` finds every telecommand and parameter
named on the 73 cards in the simulator catalogues, and every step telecommand in the card's procedure.

1. Left as they are on purpose: the IADC passivation guideline quoted in §19.4 ("deplete residual propellant and
   pressurant", EN p. 773, FR p. 848) is the guideline's general text; "burn" remains the general word for a
   manoeuvre and appears in command names such as `PROP_SET_BURN`; Chapter 9 still teaches the rocket
   equation with propellant as the general term.
2. To fit two pages, the NOM-013 heater caution now says only that manual ON passes the 110 °C abort limit and
   not to warm up early; the iodine melting point (113.7 °C) and the reason (a warm reservoir leaks iodine
   vapour) are no longer on the card. The card's 110 °C red line, Chapter 2 §2.5.2 (red band to 110 °C) and
   §17.3.2 (the melting point) keep the limit; the vapour reason is now only in the simulator procedure.
3. Left for the simulator owner (from `CHANGES.md`): the number log now gives the worst-beta nominal load
   as 22.8 W while Chapters 1, 2, 8, 16 and 17 keep 22.9 W; Appendix B reproduces the old descriptions of
   `eps.pl_prop` and `tcs.htr_duty_thruster` from `telemetry/parameters.yaml`.

Searches with no hits in either revision PDF: `PROP_ISO_OPEN`, `PROP_ISO_CLOSE`, `tank_pressure`, tank
pressure (pression du réservoir), catalyst (catalyseur), LMP-103S, ADN, 0.33 N, 0.4 kg, 12.4 kg, 41 monitoring
definitions, 70.7 m/s, 71 m/s, 67 m/s, 38 m/s.

## 6. If the revision is accepted

The published names are rebuilt from the same sources and the files below are sent to eCampusOntario
again, replacing the copies sent after the 30 November 2026 build:

| File (in `design/docs/pdf/`) | Made by |
|---|---|
| `Spacecraft_Mission_Operations.pdf` (EN e-book) | `python3 books/O1-spacecraft-mission-operations/build_ops.py` |
| `Spacecraft_Mission_Operations_FR.pdf` (FR e-book) | `build_ops.py --lang fr` |
| `Spacecraft_Mission_Operations_print.pdf` (EN print interior) | `build_ops.py --print` |
| `Spacecraft_Mission_Operations_FR_print.pdf` (FR print interior) | `build_ops.py --lang fr --print` |
| `Spacecraft_Mission_Operations_cover_mixam_hardcover_<w>x9.21_wrap0.8.pdf` (EN case wrap) | `books/kit/cover/make_series_cover.py O1 en --pdf <EN print> --printer mixam --format hardcover` |
| `Spacecraft_Mission_Operations_FR_cover_mixam_hardcover_<w>x9.21_wrap0.8.pdf` (FR case wrap) | the same with `fr` |

The e-books grow by 6 and 2 pages (EN 844 to 850, FR 932 to 934), so the print interiors and the spine width
of both case wraps will probably change, and the wrap file names with them. Also to do on acceptance:
re-post the online Appendix B (EN, FR); refresh the sizes in `sim/packages/smo-common/src/smo_common/downloads.yaml`
(`python3 -m smo_common.downloads sizes`); add a CHANGES.md line and decide whether the edition line becomes
"edition 1.1"; and remove the `revision:` block from `books/series.yaml` so the drafts library stops listing it.
Whether a revised edition keeps the four ISBNs or needs new ones is a question for ISBN Canada (a corrected
reprint usually keeps them; a new edition does not).
