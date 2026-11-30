# O — Operations chapter (ruling 25) and the Ch 18 mono blocks (ruling 24), 27 Nov 2026

I did not run `build_oer.py`. Every English edit is mirrored in French. The French typography was normalised with a helper: NNBSP before ; ? ! » and after «; NBSP before : and between a number and its unit; NNBSP as the thousands separator. Heading structure was checked: Ch 19 has 35 headings in EN and 35 in FR, same levels and the same § numbers in the same order; Ch 18 has 27 in each. All tables have consistent column counts, and neither Ch 18 nor Ch 19 has a ``` block left.

## 1. New Chapter 19 — "Mission Operations Phases, Procedures and Contingency Cards"

File name unchanged: `chapters/19_operations_rehearsal.md` and `fr/chapters/19_operations_rehearsal.md`. FR title: « Phases des opérations de mission, procédures et fiches de contingence ».

| § | Content | Tables |
|---|---|---|
| LO, background | 6 objectives; open sources first | — |
| 19.1.1 | Phases from launch to disposal: objective, entry criteria, exit criteria and review (ORR/FRR/LRR, CRR/PLAR, ELR, close-out), staffing, duration | 19.1 |
| 19.1.2 | Pre-launch readiness: operations products. **The one paragraph on pre-flight procedure validation** (ECSS-E-ST-70C §5.5–5.6, GOLD Rule 3.10) | — |
| 19.1.3 | Console positions FD, EPS, AOCS, DH, TT&C, PAY, FDyn, LOG, mapped to the CDF positions; team-size combinations; call-out discipline | 19.2, 19.3 |
| 19.2.1–19.2.3 | Card format, mapped to the ECSS-E-ST-70-32C bodies; PUS-C services used; card inventory | 19.4, 19.5, 19.6 |
| 19.3 | LEOP: 30 min deployment / 45 min RF inhibits, silent first pass, exit criteria; catalogue; full card LEOP-01 | 19.7, 19.8 |
| 19.4 | Commissioning: dependency order, CRR; catalogue; full card COM-08 (FDIR enabling) | 19.9, 19.10 |
| 19.5 | Nominal ops: daily cycle (765/720 MB/day), metrics; catalogue; full card NOM-03 (≈ 11 W, ≈ 162 MB/pass) | 19.11, 19.12 |
| 19.6 | Anomaly method (detect → make safe → diagnose → recover → close out) and 6 principles; contingency vs emergency test; ground vs spacecraft discriminators; close-out to tracked change | 19.13, 19.14, 19.15 |
| 19.7 | CTG/EMG catalogue; full cards CTG-01, EMG-02, CTG-05, CTG-10, CTG-12, CTG-20; outlines of CTG-07, CTG-15, CTG-18, CTG-22, EMG-01, EMG-03, EMG-04, EMG-05 | 19.16–19.23 |
| 19.8 | End of life: no propulsion, so natural decay (≈ 5 yr, close to the FCC 5-year limit); passivation; catalogue; full card EOL-02 | 19.24, 19.25 |
| 19.9 | UniSat-1: 3-person allocation, 11 cards (AX.25-style link, so mission command names, not PUS); full card U-NOM-01 | 19.26, 19.27 |
| Summary, 10 problems, 15 refs | — | — |

**Removed:**
- fidelity levels;
- elements of a rehearsal and the simulation controller;
- scripted narration;
- the scenario-injection library;
- debrief.

The useful parts were kept but reframed: the role table became the console positions, the response record became the anomaly method and report, and the debrief "closing the loop" table became the close-out table 19.15.

**Nine old anomaly topics, and where each went:**

| Old topic | Now |
|---|---|
| Under-voltage | CTG-01, full |
| Communication loss | CTG-05 full + EMG-03 outline |
| Loss of fine pointing | CTG-09 (catalogue) + CTG-10 full |
| Unexpected safe mode | CTG-12, full |
| Thermal exceedance | CTG-18, outline |
| Ground fault | CTG-07 outline + Table 19.14 |
| Mass memory full | CTG-15, outline (reframed as a backlog, because the 128 GB store does not fill; uses the 48-day backlog of §12.3.3) |
| Command rejected | CTG-20, full |
| Handover | CTG-22 outline + NOM-12 |

**Families required by the brief:**

| Family | Cards |
|---|---|
| Load shed | CTG-01, CTG-02 |
| Link loss | CTG-05, CTG-06, EMG-03 |
| Wheel / attitude | CTG-10, CTG-11, EMG-04 |
| Safe mode | CTG-12, EMG-01 |
| Thermal | CTG-18, EMG-05 |
| Memory | CTG-14, CTG-15 |
| Command rejection | CTG-20 |
| Handover | CTG-22 |
| Total power failure | EMG-02 |

## 2. Card inventory and derivation from the source catalogue

Source: `sim/configs/eosat1/procedures/` (7 LEOP, 13 COM, 14 NOM, 30 CTG, 6 EMG). It was adapted to EOSat-3U's equipment (Ch 12 §12.5.2: UHF TC via AX100, S-band TM only, 4 RW, NST, 6 sun sensors, MTQ, single OBC, no propulsion, no GNSS, no cooler).

**Removed:**
- NOM-004/-013 and CTG-028 (propulsion);
- COM-010 (FPA cooler);
- the GPS paths of LEOP-006 and CTG-027;
- redundant-transponder / OBC switchovers (CTG-011, the CTG-003 transponder steps);
- CTG-018 (retired).

**Added:**
- EOL-01 to EOL-03;
- CTG-15 as a backlog card;
- CTG-22 handover;
- LEOP-07, the first S-band downlink.

Result: LEOP 7, COM 12, NOM 12, CTG 22, EMG 5, EOL 3 = **61** (UniSat-1: 11).

All cards are simulator-independent: they use no parameter hex IDs, no SIDs and no simulator commands. They use PUS-C TC[s,t] / TM[s,t] notation (Table 19.5).

## 3. Chapter 18 (ruling 24, row 18)

| Location | Change |
|---|---|
| §18.3.3 FDIR decision flow | ASCII block → **Figure 18.3**, new generated figure `assets/figures/fig_fdir_flow.py` (oer_style, Montserrat). The fail branch now goes to Safe (the old drawing sent "Fail" to Return-to-Nominal). Lead-in paragraph and caption added. EN/FR PNGs inspected. `measure_fonts.py`: smallest text 7.66 pt EN, 7.59 pt FR. 16 entries added to `i18n_fr_strings.py` as `PER_FIGURE["fig_fdir_flow"]`, appended at the end of the file |
| §18.4.3 NOM-SCI-001 | → **Table 18.2**, card NOM-02 in the Ch 19 card format (header + steps, PUS-C TCs). ID renamed NOM-SCI-001 → NOM-02 in §18.4.2 too. Lead-in explains time-tagged execution (TC[11,4]) |
| §18.5.2 anomaly workflow | Block → 5-step numbered list matching the Ch 19 method (§19.6.1). "Step 5" → "step 4" in the rule-of-thumb sentence |
| Summary rows | FDIR (Fig 18.3), Procedures (Table 18.2, Ch 19), Anomaly response (new steps) |

Renumbering:
- Ch 18 previously had Figs 18.1–18.2 and Table 18.1 only. The new items are Figure 18.3 and Table 18.2, so nothing after them needed renumbering.
- The only external references are to Table 18.1, which is unchanged.

## 4. Cross-reference edits (EN + FR)

| File | Edit |
|---|---|
| 00 front matter, Part III sentence | "rehearsal of a mission before launch" → phases of operations with procedure and contingency cards |
| 14, Problem 1(d) | Rehearsal → pre-launch operations readiness test (Ch 19 §19.1.2) |
| 17 §17.4.3 | "Chapter 19 rehearses exactly this" → "Card LEOP-01 of Chapter 19 (§19.3.2) plans exactly this" |
| 21, Mission Operations Engineer briefing (Part IV) | Intro line; LEOP → §19.3–§19.4; procedure inventory → Table 19.6; anomaly library → contingency cards (§19.6 method, §19.7 cards) |
| 18 | New references to §19.2.1, Table 19.5, §19.6, §19.6.1, §19.7.1, §19.7.5, Table 19.15 |
| 24 | No reference to Ch 19 or to the rehearsal exists in EN or FR. No change |
| `build_oer.py` BACK (only that text) | EN "…to the ground segment and the phases of operations with their contingency cards." / FR « …puis au segment sol, aux phases de l’exploitation et à leurs fiches de contingence. » |

## 5. Sources

Open and public-domain sources are cited first:
- ECSS-E-ST-70C, -70-11C Rev.1, -70-32C, -70-41C and ECSS-M-ST-10C Rev.1 §4.4 (facts only);
- GSFC-STD-1000 Rev. I, Rule 3.10;
- NASA SEH Rev 2 §3.8–3.9;
- NASA SST-SoA 2026 Ch 11 (fetched; it covers LEOP, commissioning and mission operations software);
- ESA "Liftoff!" (fetched: LEOP lasts 3–14 days, staffed 24 h/day);
- ESA "Is this the real launch…" (2020);
- IADC-02-01 Rev 4;
- 47 CFR 25 (FCC 22-74).

SMAD3, Squibb and New SMAD remain as further reading only.

## 6. For the author / lead

1. **fig_mode_state_machine** (not mine) still shows the old powers: Nominal 4.0 W, Imaging 8.0 W, Eclipse 3.5 W, Safe 2.0 W. Table 18.1 now gives 5.0 / 13.5 / 4.5 / 4.0 W. G's report did not list it.
2. **No magnetometer** appears in the EOSat-3U equipment list (Ch 12 §12.5.2), yet Safe and Detumble use magnetic control, which needs a field measurement. The cards avoid naming a magnetometer for EOSat-3U. A G / author decision is needed.
3. **Review names.** Ch 19 uses the ECSS Phase E/F reviews: ORR, FRR, LRR, CRR (NASA PLAR), ELR and mission close-out. Ch 1 Table 1.3 stops at FRR; Table 1.2 lists ORR, FRR, PLAR, DR and DRR. Harmonising them is optional.
4. **Illustrative card values** (author to confirm):
   - 6.5 V warning (the FDIR trip stays at 6.0 V);
   - SoC gates of 30/50/60/70/80 %;
   - 2 min AOS silence trigger;
   - 24 h before escalating to EMG-03.
   - The detumble threshold is left as "the detumble threshold"; no value is given.
5. **PUS-C subtypes** were used from my knowledge of ECSS-E-ST-70-41C; no copy of the standard was consulted. PUS-C has no standard "set on-board time" telecommand, so LEOP-05 says "set and correlate (ST[9])". A one-line check against the standard is suggested.
6. **EOSat-3U disposal.** The ≈ 5-year decay at 500 km is close to the FCC 5-year limit. This is flagged in §19.8 as a compliance item for the ELR.
7. **Source relicensing.** The author said he may relicense the simulator procedures for the CC BY book. The book cards are rewritten in new words and a new structure, so no source text is reproduced.
