# D1 — Concurrent Spacecraft Design: revision notes, December 2026

D1 is published. Its chapters, its French chapters and its PDFs were not edited. This file lists what a
revision should change, from the review of 15 December 2026 against the GenCube research. Nothing here is in
the published text yet.

Paths: English `books/D1-concurrent-spacecraft-design/chapters/<file>`; French
`books/D1-concurrent-spacecraft-design/fr/chapters/<file>` (same file names). Every change below is made in both.
Line numbers are those of the review copy and may differ by a few lines; locate each passage by its text.
French line numbers are given only where the review checked them.

Status of the research values behind each item is given as: confirmed (read by text extraction from the named
document, which is a reason to open the primary document and weaker than a page read by eye), unconfirmed, or
settled by the owner. An item marked "check" changes no number until the primary document named has been read.

## 1. To add to the front matter

| Item | Change |
|---|---|
| Legal notice (owner ruling) | Insert the series legal notice in `00_front_matter.md`, English and French, between the markers `<!-- legal-notice:v1 -->` and `<!-- /legal-notice:v1 -->`, with the text held in `books/kit/DRAFTING_BRIEF.md` section 7. D1 has the most legal and export content of the design volumes (Chapter 2 §2.5 to §2.8, Chapter 3 §3.5 to §3.6, Chapter 7 on the ISED decision, Chapter 13 §13.4) and carries no notice; "No warranties are given" appears only in the licence summary of `24_back_matter.md`. |
| Second example | At most one sentence: a second, buildable example built with GenCube is planned. D1's own teaching examples stay. |

## 2. Revision list

| ID | Where | Published text (short) | What the research or a ruling says | Type | Change for the revision | Effort |
|---|---|---|---|---|---|---|
| D1-01 | `12_structures_propulsion_obdh.md` about lines 90 and 94 (FR line 94) | The stack connector "carries power + I²C + SPI + UART + GPIO" | Only a small core of pins is common between vendors; the rest differ. ISO 17981:2024 fixes 5 V, 3.3 V, ground and I²C (confirmed from the public preview; full text not read) | missing | Two sentences on the common core and on vendor differences; cite ISO 17981 as a standard to obtain. The GenCube neutral profile pins and the ISO 17981 common pins may be printed; no vendor pin table. LibreCube and OreSat may be named as open examples | S |
| D1-02 | `13_equipment_and_bom.md` about line 281 (FR 281) | "Physical connector type matches or an adapter is planned" | A matching connector does not show electrical fit (confirmed) | missing | Add pin-level, voltage-level and option-sheet checks to the row | S |
| D1-03, D1-07 | `02_canadian_ecosystem.md` about lines 286 and 288 (FR 286) | "IARU coordination; national amateur licence"; "moderate timeline (6–12 months)" | ISED service standard of 126 days; an amateur satellite still needs an ISED space station licence, a licensed control station and an ITU advance publication (confirmed) | outdated; missing | Correct the row and the timeline; cite the ISED procedure. Subject to the legal notice | S |
| D1-04 | `01_concurrent_design.md` about lines 395 and 400; `04_mission_needs_conops.md` 454; `05_requirements.md` 250 and 271; `12_structures_propulsion_obdh.md` 649 and 751 (FR `01` 400, `05` 250) | "many deployers limit a 1U to 1.33 kg"; "the 1.33 kg limit of the earlier CDS Rev 13" | In the documents read, 1.33 kg per U is the J-SSOD limit; other limits read are 2.5 kg and 2.40 kg per U. Whether CDS Rev 13 set 1.33 kg was not checked (unconfirmed) | check | Attribute the figure after reading CDS Rev 13 and the JAXA handbook JX-ESPC-101133. To be confirmed against those two documents before any change | S |
| D1-05, D1-06, D1-09 | `03_international_standards.md` about lines 199 and 390 (FR 203); `09_power_and_thermal.md` 488–489 | GEVS revision; "Required for altitudes > 500–600 km"; joint conductance "~0.5–2 W/K per path" | GEVS is at Rev B. ISED decision D15 requires propulsion above 600 km apogee (confirmed). Measured stack-joint conductances are 0.0125 to 0.05 W/K per corner path; handbook values are 0.26 W/K per small screw (confirmed) | outdated; missing; check | Update the GEVS revision; state the 600 km rule with its source; give the measured range beside the handbook range and say that a joint value is an assumption until measured. The series keeps EOSAT-1's 0.6 W/K and teaches the gap as a design-review finding owned by S2 | S |
| D1-08 | `14_verification_validation.md` about lines 104–112 | Table: thermal-vacuum range "Predicted ± 15 °C" qualification, "± 10 °C" acceptance and protoflight; vibration protoflight "MPE + 3 dB"; the paragraph below gives ECSS acceptance as 5 °C | The table and the paragraph disagree. The research read GEVS Table 2.2-2 as ±10 °C for qualification and protoflight and ±5 °C for acceptance, and a second research file read the margins differently (both confirmed only from text windows). One rideshare guide sets protoflight random vibration at the MPE for a containerised CubeSat (confirmed) | check; inconsistent within D1 | Re-read GEVS Rev B §2.6 and Table 2.2-2 and ECSS-E-ST-10-03C Rev.1; make the table and the paragraph agree; add the provider note. To be confirmed against those documents. Shock wording: do not claim similarity or analysis alone where the provider's guide excludes them; mark the sentence as to be checked against the guide | S |
| D1-11 | `13_equipment_and_bom.md` about line 212 | "High-accuracy star trackers (< 1 arcsec)"; alternative "Lower-accuracy models (> 5 arcsec)" | Canada's export control list entry 1-7.A.4 (Wassenaar 7A004) is understood to cover star trackers at 20 arcsec or better (confirmed from an archived January 2024 edition of the Guide). A 5 to 20 arcsec unit offered as the alternative would be inside that entry | outdated | Reword the row to separate the US Munitions List threshold from the Canadian and Wassenaar entry; give 20 arcsec with its source and edition. Subject to the legal notice; to be confirmed against the current Guide | S |
| D1-12 | `13_equipment_and_bom.md` about line 196 | Controlled Goods Program: "Handling US-origin ITAR items in Canadian facilities" | L1 reads the Controlled Goods schedule differently; the research could not settle which entries the schedule keeps (unconfirmed) | check | Align with L1 once L1's reading has been reviewed. No change until then | S |
| D1-13 | `13_equipment_and_bom.md` about line 336 | "All UniSat-1 components are classified EAR99 (no licence required)" | No legal or export-control office has reviewed the content (owner ruling) | missing | Soften to "as stated by the suppliers", and rely on the front-matter notice | S |
| D1-14 | `12_structures_propulsion_obdh.md` about lines 95–96 | "Stack spacing: typically 10–15 mm"; "340 mm / ~28 mm per board slot" | Pitch conventions in use are 15, 15.24 and 16 mm (confirmed as cited in the first-pass review). The two figures in the list do not agree with each other | check; inconsistent within D1 | State one pitch convention and derive the board count from it. To be confirmed against the vendor mechanical documents | S |
| D1-15 | `13_equipment_and_bom.md` about line 278 | Bus voltage "3.3 V, 5 V, or unregulated (6–8.4 V Li-ion)" | Three battery classes are on sale: about 6 to 8.4 V, 12 to 16.8 V and 24 to 33.6 V (confirmed) | missing | Add the other two classes and the rule that every unit on the battery rail is checked against the pack's whole range. EOSAT-1's thruster (12 to 28 V) and S-band transceiver (11 to 28 V) on its 24.0 to 33.6 V bus are the series' taught examples (D2-DR-21, D2-DR-22, D4-DR-17, D4-DR-18) | S |
| D1-16 | `13_equipment_and_bom.md` about line 225 | "Incoming inspection: verify against the purchase order and datasheet." | D4 now has a procedure | missing | Pointer to D4 §15.5.1 | S |
| D1-17 | `03_international_standards.md` about lines 295–296 (FR 299–300); `12_structures_propulsion_obdh.md` 35–36 (FR 35–36) | 6U "100 × 226.3 × 366.0"; 12U "226.3 × 226.3 × 366.0" | Settled by the owner on 15 December 2026: the 6U and 12U rail length is 366.0 mm (CubeSat Design Specification Rev 14.1). One dispenser provider calls 340.5 mm its standard 6U length and 365.9 mm its XL | fine | No change to the values. A revision may add one sentence that some dispensers offer a shorter standard 6U slot | S |
| D1-18 | `16_cost_and_reviews.md` §16.3 | Learning curve for constellations; 22-unit worked example | Consistent with the published record of repeat builders | fine | Optional pointer from §16.3 to D2 Chapter 17 (product lines). The fleet qualification route is not taught in the series (owner ruling) | S |
| D1-19 | `12_structures_propulsion_obdh.md` about line 643 | "2 switches (ISIS standard, on +X/−X rail faces)" | One vendor's default is two separation switches (confirmed) | fine | None required. A revision may note that the series inhibit chain for EOSAT-1 is three switches with one in the return (series baseline) | n/a |
| D1-20 | `03_international_standards.md` about line 282; `17_ground_segment.md` 286 and 295; `19_operations_rehearsal.md` 199 | 45 minutes before any RF; deployables at 30 minutes | CDS 2.4.4 and 2.4.5 (confirmed) | fine | None. D1 is consistent on this rule | n/a |

Counts: 20 identifiers in 16 rows; by the first type of each row, missing 5, outdated 3, check 4, fine 4;
plus the two front-matter items.

## 3. Values the owner settled on 15 December 2026, as they touch D1

- 6U and 12U rail length: 366.0 mm (CDS Rev 14.1). D1 already prints it (D1-17).
- J-SSOD 6U mass limit: 10.2 kg at 340.5 mm and 10.8 kg at 366.0 mm (JAXA JX-ESPC-101133 Rev E, clause 2.1.5).
  D1 has no occurrence of "6.8 kg", "J-SSOD" or "W6U", so nothing is to be replaced; the related 1.33 kg per U
  figure is item D1-04.
- Battery: the series keeps EOSAT-1's pack (100.8 Wh by S3's arithmetic) and teaches the 0.8 Wh excess over the
  100 Wh figure of the 6U specification as a design-review finding. D1 does not use the value.

## 4. Passages confirmed and not to be changed

D1's statements of the 45-minute and 30-minute rules, its 6U and 12U envelope dimensions and its description of
a two-switch vendor default agree with the documents read.

## 5. Limits

No D1 chapter was read in full for this list. All 24 English chapter files were searched for the terms listed in
the review file (`15a_books_D1_D2_D3_D4.md`, section 9), and the passages named above were read. French line
numbers were checked for nine items. The published PDFs were not opened.
