# Appendix D — Product Assurance Document Templates

The templates in this appendix are written for this book and are free to reuse under the book's licence. Each one follows the content that the relevant ECSS standard asks for and cuts it to what a CubeSat team can keep up to date. The field lists follow the standards' document requirement definitions (DRDs) where those exist; the layout is original. A team using the templates should keep them as plain text files under version control next to the design, so that a change to the design and the change to its PA record appear in the same commit.

## D.1 Product assurance plan outline

For a team of five to ten people, the PA plan is six to twelve pages. It is delivered at the system requirements review (SRR) and updated at the preliminary and critical design reviews (PDR, CDR). Chapter 1 works this outline for EOSAT-1; Table D.1 gives the template.

**Table D.1** — Outline of a CubeSat product assurance plan.

| Section | Content | Standard behind it |
|---|---|---|
| 1 Scope and applicable documents | Mission, product tree, model philosophy, applicable standards with the tailoring matrix (Chapter 16) | ECSS-Q-ST-10C Rev.1 |
| 2 Organisation | PA manager, reporting line to the project manager with access to higher management, independence from engineering, roles when one person holds several (Chapter 1) | ECSS-Q-ST-10C Rev.1 cl. 5.1.1 |
| 3 PA activities by review | Table of deliverables against SRR, PDR, CDR, QR, AR, LRR | ECSS-Q-ST-10C Rev.1 |
| 4 Dependability | RBD, FMECA, HSIA, FTA scope and timing; critical-item criteria (Chapters 3–7) | ECSS-Q-ST-30C Rev.1, -30-02C, -40-12C |
| 5 Safety | Hazard analysis, inhibits, safety data package (Chapter 8) | ECSS-Q-ST-40C Rev.1, -40-02C |
| 6 EEE parts | Parts policy, DCL, derating rules, radiation assessment (Chapters 9–11) | ECSS-Q-ST-60C Rev.4, -60-13C Rev.2, -60-15C Rev.1, -30-11C Rev.2 |
| 7 Materials and processes | DML, DPL, DMPL, outgassing screening (Chapter 12) | ECSS-Q-ST-70C Rev.2, -70-02C |
| 8 Workmanship | Processes, certification matrix, inspection points (Chapter 13) | ECSS-Q-ST-70-61C, -70-26C Rev.1 |
| 9 Software PA | Categories, activities per category, coverage, configuration data (Chapter 14) | ECSS-Q-ST-80C Rev.2 |
| 10 Nonconformances, alerts, critical items | NRB membership, NCR format, CIL, alert handling (Chapter 15) | ECSS-Q-ST-10-09C Rev.1, -10-04C, Q-ST-10C Rev.1 cl. 5.2.9 |
| 11 Records | Logbooks, EIDP, retention of records, lessons field (Chapter 15) | ECSS-Q-ST-20C Rev.2 |
| 12 Off-the-shelf items | Evaluation dossier per bought unit (Chapter 15) | ECSS-Q-ST-20-10C |

## D.2 Nonconformance report

The fields below are the 39 fields of the ECSS-Q-ST-10-09C Rev.1 Annex A DRD, grouped and renamed for readability. A team that keeps NCRs as one file per report fills in each field and links the evidence.

```
NCR-<project>-<model>-<nnn>        Revision: <r>        Critical item: yes/no (CIL id)
Company / project:                 Page / attachments:
--- Item ---------------------------------------------------------------
NC item:                           Drawing / part no.:
Procedure no.:                     Supplier / purchase order:
Activity when found:               Model (EM / PFM):
--- Observation --------------------------------------------------------
Description (understandable by someone who was not there):
Initiator / date:                  Immediate actions (safety, marking, segregation):
--- Internal NRB -------------------------------------------------------
Minutes reference:                 Classification: major / minor (if in doubt: major)
Customer notified (majors, within 5 working days): date
Cause (human error / workmanship primary or secondary?):
Failure report reference:          Consequences (FMECA, CIL, DJF consulted):
Disposition: return to supplier / use as is / rework / repair (procedure) / scrap
Corrective action:                 Preventive action:
Verification of disposition and actions (evidence links):
PA signature:                      Engineering signature:
--- Customer NRB (majors) ----------------------------------------------
Disposition:                       Finally determined cause:
Actions:                           Request for waiver / deviation: ref.
Chair / members / signatures:
--- Close-out ----------------------------------------------------------
All actions done and verified: date, PA representative
Operational impact (limits, procedures, flight rules to update; O1 action ref.):
Lesson (one or two sentences, tagged by subsystem and process):
```

The last two fields are additions of this book (Chapter 15, §15.4 and §15.7).

## D.3 Declared lists: headers

The declared components list (DCL), declared materials list (DML), declared processes list (DPL) and declared mechanical parts list (DMPL) are defined by DRDs in ECSS-Q-ST-60C (DCL) and ECSS-Q-ST-70C (DML, DPL, DMPL), as ECSS-Q-ST-20-10C Annex C lists [ECSS-Q-ST-20-10C]. The headers of Table D.2 are the columns a CubeSat team needs; Chapters 9 and 12 fill them for EOSAT-1.

**Table D.2** — Column headers for the declared lists.

| List | Columns |
|---|---|
| DCL | Item no.; part type and family; manufacturer and part number; quality level (EEE-INST-002 level or ECSS class); package; where used (unit, board, reference designator); quantity; radiation data (TID, SEL, SEU, source); derating status; procurement and screening; lot or date code; status (approved, under evaluation, waiver) |
| DML | Item no.; material and trade name; manufacturer; use and location; mass or area; outgassing data (TML, CVCM, WVR, source and record id); other properties needed (flammability, galvanic couple, UV); approval status |
| DPL | Item no.; process name; standard or specification; who performs it (in-house, supplier); certification of operators; qualification status (standard, qualified for the project, to be qualified); where used |
| DMPL | Item no.; part (fastener, insert, bearing, spring); specification; material and finish; where used; lubricant; status |

## D.4 Critical-item sheet

One sheet per critical item, following the CIL fields of ECSS-Q-ST-10-04C Annex B [ECSS-Q-ST-10-04C].

```
CI id:                       Item (unit / part / material / process):
Nature of criticality:       (SPF / catastrophic / CN >= 6 / limited life / derating not met /
                              not qualified / radiation sensitive / long lead / ...)
Associated risk(s):          risk register id(s)
Criticality level:           per the project's CI classification
Control actions:             design change / test / inspection / analysis / operations constraint
Planned close-out review:    PDR / CDR / QR / AR
Status:                      open / closed (close-out document ref.)
Retention rationale (if no design change):
  - why redundancy or redesign is not reasonable
  - evidence for the item's reliability (heritage, screening, test)
  - operations response if it fails
  - accepted by (name, review, date)
```

## D.5 Off-the-shelf item evaluation dossier

A one-page summary per bought unit, adapted from the OTS item data summary of ECSS-Q-ST-20-10C Annex B [ECSS-Q-ST-20-10C].

```
Item and supplier:               Reference part named in the configuration:
Qualification status:            Q (qualified) / I (in progress) / TBQ (to be qualified)
Heritage claimed (missions, orbit, duration):
Gaps against EOSAT-1 (one line each, with closure):
  environment (thermal range, vibration, radiation):
  life (hours, cycles):
  workmanship standard and part grades:
  interfaces (electrical, data, mechanical):
As-ordered configuration:
  option sheet (issue, date) and each option chosen:
  firmware version as delivered / as flown:
  vendor ICD revision the options refer to:
Electrical fit to the bus:
  stated supply range against the bus range (min-max, incl. over-voltage flag): inside / outside
  bus role and address on each shared bus:
  pull-ups fitted (bus, value):            terminations fitted (bus, value):
  mounting holes to 0 V: direct / R-C (values) / open   as ordered:      as measured:
  inhibit or kill-switch options ordered (section 8.3.3):
Radiation statement (figure, document, revision), local dose and margin (section 11.4):
Materials: outgassing statement (standard, limits), coating type, bake limit,
  finish and plating declaration (no cadmium, zinc plating, mercury or pure tin):
Data completeness by group (electrical / data / mechanical / thermal): complete / partial / missing,
  and the vendor document that holds what is missing (and whether it is under non-disclosure):
Export classification as stated by the supplier (regime, entry, date of statement):
Incoming inspection record (section 15.5.1): date, result, logbook reference
Delta qualification planned:
Data required at delivery (name in the purchase order):
  certificate of conformity; NCR list and major NCRs; waivers; as-built list;
  logbook; test reports; user manual and operating software; handling procedures
CIL entry if a gap is accepted:
```

The fields from "As-ordered configuration" to "Incoming inspection record" were added in December 2026. They hold what catches stack-level hazards at delivery: an option that differs from the order, a supply range that does not contain the bus (D4-DR-17, D4-DR-18), a duplicated termination or address, an undefined ground tie. The export classification is recorded as the supplier states it, with the date; the project's own determination is made with its institution's export office and is outside this template (see the Notice at the front of this book).

## D.6 Software problem report

```
SPR-<product>-<nnn>     Category of product (A-D):     Severity (major/minor):
Software version:       Table / OBCP versions:         Platform (simulator / flatsat / flight):
Observed behaviour:
Expected behaviour (requirement id):
How detected (review / test case / validation scenario / operations):
Root cause (code / configuration data / requirement / tool):
Correction (commit or table change ref.):
Regression tests run (ids, results):
Closure evidence:              Closed by (PA):            Lesson:
```

## References

- [ECSS-Q-ST-10-04C] ECSS, *Space product assurance — Critical-item control*, ECSS-Q-ST-10-04C, 31 July 2008.
- [ECSS-Q-ST-10-09C-R1] ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018.
- [ECSS-Q-ST-10C-R1] ECSS, *Space product assurance — Product assurance management*, ECSS-Q-ST-10C Rev.1, 15 March 2016.
- [ECSS-Q-ST-20-10C] ECSS, *Space product assurance — Off-the-shelf items utilization in space systems*, ECSS-Q-ST-20-10C, 8 October 2010.
