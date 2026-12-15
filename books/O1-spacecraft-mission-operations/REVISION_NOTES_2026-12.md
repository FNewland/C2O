# O1 Spacecraft Mission Operations: revision notes of 15 December 2026

These notes list changes proposed for O1 by the review of C2O against the GenCube research (findings file `research/15d_books_V1_V2_L1_L2_P1_P2_O1.md`, items O1-101 to O1-107) and by the owner's rulings of 15 December 2026. O1 is published. Nothing in `chapters/`, `fr/chapters/`, `cards/` or any PDF was changed by this pass. Each item names the English file and its French mirror, so that both can be changed together in Revision 1 or a later revision.

Passages are located by their text, because line numbers differ between copies. Regulatory statements below were read in the primary source on 15 December 2026 unless marked "to be confirmed"; the sources are recorded in `books/L1-space-law-licensing-export/SOURCES.md` §J and `books/L2-space-sustainability/SOURCES.md` entry 16.

## Summary

| ID | Type | Where (EN / FR) | Change | Effort |
|---|---|---|---|---|
| O1-101 | missing (notice) | `chapters/00_front_matter.md` / `fr/chapters/00_front_matter.md` | Add the shared legal notice | S |
| O1-102 | missing, minor | `chapters/19_emergencies_eol.md` §19.4.1 and Table 19.2 / `fr/chapters/19_emergencies_eol.md`; `cards/EOL-003.yaml` note (EN and FR keys) | Name decisions D6, D7, D8 and D14 beside D4, D5, D10, D11 and D19 | S |
| O1-103 | missing, minor | `chapters/10_ground_stations.md`, onboarding paragraph / `fr/chapters/10_ground_stations.md` | One sentence on Canadian earth station licensing | S |
| O1-104 | fine | `chapters/10_ground_stations.md` (IARU "usually takes six months") | None; keep the attribution to its source | — |
| O1-105 | finding to teach (pointer) | `chapters/02_flight_example.md` §2.5, power and propulsion paragraphs / `fr/chapters/02_flight_example.md` | One sentence each pointing to the supply-range findings | S |
| O1-106 | fine | `chapters/14_leop.md`; `cards/LEOP-001.yaml`; `chapters/19_emergencies_eol.md` | None | — |
| O1-107 | note | `chapters/01_design_to_operations.md` Table 1.5 | None now; place for a later third column | — |
| O1-108 | inconsistent with L1 (new here) | `chapters/19_emergencies_eol.md` §19.4.1 and Table 19.2 / French mirror | "From about April 2028" to L1's two candidate dates | S |
| O1-109 | note (ruling 5) | `chapters/02_flight_example.md`, `08_planning.md`, `16_routine_operations.md` / French mirrors | Battery stays "100 Wh"; optional pointer to the design-review finding | S |
| O1-110 | finding (configuration disagreement, ruling of 15 December on the OBC hot limit) | `cards/CTG-004.yaml`, `cards/EMG-006.yaml`; any limit table that copies `mcs/limits.yaml` 0x0406 / French mirrors | Align the OBC hot values with `tcs.yaml` (+50 °C warning, +60 °C limit) once the configuration is changed; none before | S |

Counts: three additions of substance (O1-101, O1-102, O1-103), one pointer (O1-105), one consistency item (O1-108), two notes (O1-107, O1-109), two items needing no change (O1-104, O1-106), one configuration finding recorded for the revision (O1-110).

## O1-101 — Shared legal notice in the front matter

**Why.** Ruling 2 of 15 December 2026: one shared notice in every volume's front matter. O1 has none in its front matter; §19.4.1 says only that a real operator "would confirm with ISED", and `cards/EOL-003.yaml` notes that regulatory content is to be re-verified. O1 carries regulatory content in Chapter 10 (station licensing, IARU coordination), Chapter 14 (the launch provider's RF silence rule) and Chapter 19 (licence conditions at end of life).

**Change.** Insert the notice in "How to use this book" (or the equivalent opening section), between the markers, so that a script can replace the wording if it is ever revised.

English, `chapters/00_front_matter.md`:

```
<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->
```

French, `fr/chapters/00_front_matter.md`:

```
<!-- legal-notice:v1 -->
Avis. Ce document est fourni à des fins de formation. Ses énoncés sur le droit, les licences, le spectre, le contrôle des exportations et les autres questions réglementaires présentent la compréhension de l'auteur à la date de rédaction. Ils ne constituent pas un avis juridique, leur exactitude et leur actualité ne sont pas garanties, et aucun service juridique ou de contrôle des exportations ne les a examinés. Avant d'agir sur la base de l'un d'eux, lisez le texte en vigueur de la loi ou de la procédure et vérifiez auprès de l'autorité compétente.
<!-- /legal-notice:v1 -->
```

The owner approved this wording on 15 December 2026. O1 has a French edition, so the English edition carries the English paragraph and the French edition the French one.

## O1-102 — The collision decisions that bear on operations

**Why.** §19.4.1 and Table 19.2 cite Decisions D4, D5, D10, D11 and D19 of ISED's SMSE-009-26. Four more bear on the operations team. As read in the decision on 15 December 2026: D6 requires an applicant to show, per satellite and over its operational life, a collision probability below 0.001 with objects larger than 10 cm and below 0.01 with smaller debris; D7 requires the assumptions, method and tool of that assessment to be documented; D8 requires a description of the conjunction-assessment and avoidance procedures through operations and de-orbit, with thresholds for action; D14 requires satellites above the altitudes of crewed missions to show that they can perform avoidance manoeuvres. The decision sets no manoeuvre timing. L1 Table 12.2 restates all the decisions as requirements, and L2 Table 4.1 now carries them.

**Change, English.** After the sentence on Decisions D4 and D5 in §19.4.1, add:

> Four further decisions are met in the licence application and then lived by the operations team: the collision probability shown for the satellite over its operational life (D6, D7), the conjunction-assessment and avoidance procedure with its thresholds for action (D8), and, for a satellite above the altitudes of crewed missions, the demonstrated ability to manoeuvre (D14). The collision-avoidance card and its threshold (Chapter 9) are the operational form of D8. L1, *Space Law, Licensing and Export Control*, Table 12.2 lists every decision.

Extend the source line to "Decisions D4 to D8, D10, D11, D14, D19 and Annex".

Add one row to Table 19.2:

> | Conjunction assessment and avoidance procedure, with thresholds for action | ISED SMSE-009-26 D8, D14 | Operational life and de-orbit | Procedure and threshold on file; avoidance manoeuvres flown and reported to the SSA provider | Collision-avoidance card (Chapter 9); NOM-014 |

The card identifier in the last column is to be filled in from the card catalogue (Appendix A) when the row is added.

**Change, French.** The same sentence, source line and row in `fr/chapters/19_emergencies_eol.md`. Suggested French for the sentence:

> Quatre autres décisions sont traitées dans la demande de licence, puis appliquées par l'équipe d'exploitation : la probabilité de collision démontrée pour le satellite sur sa durée de vie opérationnelle (D6, D7), la procédure d'évaluation des rapprochements et d'évitement avec ses seuils d'intervention (D8) et, pour un satellite évoluant au-dessus des altitudes des missions habitées, la capacité démontrée de manœuvrer (D14). La carte d'évitement de collision et son seuil (chapitre 9) sont la forme opérationnelle de D8. Le tableau 12.2 du volume L1, *Space Law, Licensing and Export Control*, énumère toutes les décisions.

**Card.** `cards/EOL-003.yaml`, the note that lists the decisions (`en:` and `fr:` keys): add "D8" beside "D4–D5". No step changes.

## O1-103 — Canadian earth station licensing

**Why.** The onboarding paragraph of Chapter 10 says that "the regulator must have licensed the station". For a Canadian station the procedure and its clock can be stated. CPC-2-6-01, Issue 6 (September 2023), as read on 15 December 2026: an earth station that performs telemetry, telecommand and control is licensed before it operates, even when it uses amateur radio service bands (§4.1); the service standards are 77 calendar days for the spectrum licence and 49 calendar days for a site approval (§10); an application goes in no earlier than two years before the station enters service (§6.2.2).

**Change, English.** After the sentence ending "and the end-to-end data path must be tested", or at the end of the paragraph, add:

> In Canada an earth station that commands or receives telemetry from a satellite is licensed by ISED before it operates, even in an amateur band; ISED's service standards are 77 calendar days for the licence and 49 for a site approval, and L1, *Space Law, Licensing and Export Control*, §5.3.4 gives the procedure.

**Change, French.** `fr/chapters/10_ground_stations.md`, same place:

> Au Canada, une station terrienne qui commande un satellite ou en reçoit la télémesure doit être autorisée par ISDE avant d'être exploitée, même dans une bande du service d'amateur ; les normes de service d'ISDE sont de 77 jours civils pour la licence et de 49 jours pour l'approbation du site, et le volume L1, *Space Law, Licensing and Export Control*, §5.3.4, décrit la procédure.

Whether the two periods run one after the other or together is to be confirmed with ISED; the sentence does not depend on it.

## O1-104 — IARU coordination time

No change. The "usually takes six months" statement is attributed to its source in the text. The IARU states no total time; its panel meets every two to three weeks (L1 §6.2.3).

## O1-105 — Supply ranges of the thruster and the S-band transceiver against the bus

**Why.** Rulings of 15 December 2026 (ruling 1) and of the earlier review brief (ruling 2): the thruster's 12 to 28 V input range and the S-band transceiver's 11 to 28 V supply range, each against EOSAT-1's 24.0 to 33.6 V unregulated bus, are taught as design-review findings with no design fix. O1 §2.5 states the bus range and the thruster's operating point and is where an operator first meets both units.

**Change, English.** In `chapters/02_flight_example.md`:

- after the sentence "The bus is unregulated: it follows the battery, capped at 33.4 V.", add: "Two units, the thruster and the S-band transceiver, are specified by their makers for supply ranges that end at 28 V, below the top of this bus; the design volumes teach the mismatch as a design-review finding, and it changes nothing in the procedures of this book.";
- no change to the propulsion paragraph.

The finding identifiers were assigned by the other change passes of 15 December 2026 and were read in each volume's findings register on that day:

| Unit | Stated supply range | Owning findings | Also recorded as |
|---|---|---|---|
| Iodine thruster (`prop` line) | 12 to 28 V | S5-DR-20 (S5, *Orbit Determination, Control and Propulsion*); S3-DR-28 (S3, *Spacecraft Power Systems*) | D2-DR-21; D4-DR-17 |
| S-band transceiver (`ttc_tx` line) | 11 to 28 V | S8-DR-24 (S8, *Spacecraft Communications*); S3-DR-29 (S3) | D2-DR-22; D4-DR-18 |

S3 §8.4.4 holds the worked check for both units (the bus is above 28.0 V at every state of charge above 41.7 %). O1's chapters cite no finding number of another volume, so the sentence above stays as written. If the owner wants the pointer to be exact, end it with "(S3, *Spacecraft Power Systems*, §8.4.4, findings S3-DR-28 and S3-DR-29)", and in French « (S3, §8.4.4, constats S3-DR-28 et S3-DR-29) ».

**Change, French.** `fr/chapters/02_flight_example.md`, same place:

> Deux équipements, le propulseur et l'émetteur-récepteur en bande S, sont spécifiés par leurs fabricants pour des plages d'alimentation qui s'arrêtent à 28 V, en dessous du maximum de ce bus ; les volumes de conception traitent cet écart comme un constat de revue de conception, et il ne change rien aux procédures de ce livre.

## O1-106 — First beacon and the wording of the disposal condition

No change. Chapter 14 and card LEOP-001 give the beacon at about 31 minutes against the 45-minute rule, and §19.4.1 sets "controlled re-entry" (condition of licence, section 15) against "de-orbit" (Decision D10). Both agree with the sources, and the second settles a point the research had left open. One inconsistency between volumes is recorded for the series editor and not for O1: V2 gives the first beacon as 31.67 minutes, V1 as "about 31 minutes" and L1 as "at 30 minutes".

## O1-107 — Table 1.5 and the second worked example

No change now. Table 1.5 sets EOSat-3U (22 Wh, two cells in series, 6.0 to 8.4 V) beside EOSAT-1. A second, buildable example built with GenCube is planned (ruling 8); its battery class is the same as EOSat-3U's, and Table 1.5 is the natural place for a third column in a later edition.

## O1-108 — Date from which the updated ISED conditions apply

**Why.** §19.4.1 and the de-orbit row of Table 19.2 say "from about April 2028". Decision D19 applies the updated conditions to satellites launched two years after the decision's publication. The decision's header is dated April 2026 and its page was modified on 23 June 2026, so L1 §12.2.4 carries two candidate dates, 1 April 2028 and 23 June 2028, and L2 now does the same. Which date ISED treats as publication is to be confirmed with ISED.

**Change.** English and French: replace "from about April 2028" by "from April or June 2028, depending on which date counts as the decision's publication (L1 §12.2.4)" in both places ("à partir d'avril ou de juin 2028, selon la date retenue comme date de publication de la décision (L1, §12.2.4)").

## O1-109 — Battery energy (ruling 5)

Ruling 5 keeps the battery as it is: 100.8 Wh by the arithmetic of S3, against the 100 Wh figure of the 6U CubeSat Design Specification, taught as a design-review finding in V1, V2, D4 and S3. O1 states "100 Wh" in Chapters 1, 2, 8 and 16, which is the rounded figure and needs no correction for operations. If the owner wants the volumes to read alike, add to the power paragraph of §2.5 (English and French): "S3 computes 100.8 Wh from the cell data; the small excess over the 100 Wh figure of the 6U specification is a design-review finding in the design volumes." Optional.

## O1-110 — OBC hot limit: the configuration files disagree

**Ruling.** On 15 December 2026 the owner ruled that `sim/configs/eosat1/subsystems/tcs.yaml` owns the OBC hot limit: +50 °C warning and +60 °C limit (`event_thresholds.temperature_warning.obc: [-10.0, 50.0]`, `temperature_alarm.obc: [-20.0, 60.0]`).

**Finding.** The other files that carry the limit hold these values on the branch of 15 December 2026:

| File | Entry | Hot values | Against `tcs.yaml` |
|---|---|---|---|
| `subsystems/tcs.yaml` | `event_thresholds`, `obc` | warning +50 °C, alarm +60 °C | owner |
| `monitoring/s12_definitions.yaml` | 0x0406, "TCS OBC Overtemp" | high +60 °C, ALARM | agrees |
| `monitoring/s19_rules.yaml` | rule 3003, on the S12 high crossing | OBC to SAFE at +60 °C | agrees |
| `mcs/limits.yaml` | 0x0406 | yellow +60 °C, red +70 °C | 10 K high on both |
| `subsystems/fdir.yaml` | `obdh.temp > 65` | safe mode above 65 °C | 5 K above the limit |

Nothing under `sim/` was changed. The same finding is S2-DR-21 in `books/S2-spacecraft-thermal-control/chapters/96_appendix_f_design_review_register.md`, which narrows S2-DR-01 and S2-DR-14.

**In O1.** The cards do not agree with one another on the hot side. `COM-002`, `NOM-009` and `LEOP-002` give the nominal band as −10 to +50 °C and `NOM-008` gives −20 to +60 °C, which match `tcs.yaml`. `CTG-004` acts at "OBC > 60 °C" (matches) and at "OBC > 55 °C" (in no configuration file). `EMG-006` uses "OBC > 55 °C" and "OBC > 70 °C"; the second is the red-high of `mcs/limits.yaml`. Only the cards were searched for this note; chapter tables that copy the limits of 0x0406 were not checked.

**Change for the revision.** After the configuration is brought into line, set the cards' hot thresholds from `tcs.yaml` (+50 °C warning, +60 °C limit) and replace the 55 °C and 70 °C figures, in English and French. Until then no change: the cards describe the simulator as it runs.

## Not found in O1

- The J-SSOD 6U mass limit (ruling 12) and the 366.0 mm rail length do not appear in the O1 chapters searched.
- The inhibit chain of ruling 3 (three switches, one in the return) is not described in O1; Chapter 14 covers the timers only.

## Limits of this pass

The O1 chapters were searched by topic and the passages above read in context; Chapters 3 to 9, 11, 13 and 15 to 18 and most cards were not read in full. The French sentences are drafts in international French for the translator to check against the terminology of the published French edition (for example "ISDE", "station terrienne", "constat de revue de conception").
