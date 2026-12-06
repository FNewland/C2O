# EOSAT-1 acceptance review data pack from the thread's own evidence

**Acceptance review.** Product free of workmanship errors; acceptance data complete; delivery authorised.

| Quantity | Value |
|---|---|
| Baseline (configuration tag) | eosat1-thread-2026-12-05 |
| Date | 2026-12-05 |
| Phase for margins | D |
| Nearest NASA review | System acceptance review (G-11) |
| Tool | c2o_review_pack 0.1.0 |
| SHA-256 of the pack inputs | cf43c02d9e31b50ba342ebdb2e318151f8eb41e72ebcdfdd056120947750d8f0 |

D2 Worked Example 9B and Chapter 13 (Appendix D case D-7): the 30-line VCD sample of tool T1 at the AR, its evidence records, the PFM nonconformance log (teaching counts), measured mass and EOL power, and the stale-result list for the cached power-budget run.

## 1. The five questions every review asks

| Q | Question | Answer in this pack |
|---|---|---|
| Q1 | Is the baseline under review identified? | baseline eosat1-thread-2026-12-05; 9 input files, SHA-256 cf43c02d9e31 |
| Q2 | Do the requirements still hold? | not in this pack |
| Q3 | Do the budgets close with the margins this phase requires? | 3 budget evaluations, 2 below policy (mass/d1_table_8_4, power/esa_sre_pa_2011_097) |
| Q4 | What has been verified, and what remains? | 12 of 20 lines due by the AR closed; 8 open; 3 left to in-orbit verification |
| Q5 | What could still go wrong, and who owns it? | 7 risks (2 high, 5 medium); sum of scores 57 |

## 2. Gate criteria and recommended outcome

Criteria: Acceptance review criteria for the EOSAT-1 PFM (ECSS AR objectives as books/D2 Appendix E Table E.2 states them and D2 Worked Example 9B applies them; SpaceCDF configs/gate_exit_criteria.yaml phase_d_ar (AR-RR-01 to AR-RR-04) for the review-record items).

| Id | Criterion | Priority | Status | Evidence | Disposition |
|---|---|---|---|---|---|
| AR-01 | Are the RIDs and actions of the earlier reviews closed? | must | pass | none open | - |
| AR-02 | Has the flight model passed its acceptance tests? | must | pass | PFM protoflight campaign (V1); functional tests after environment | - |
| AR-03 | Are the nonconformances of the campaign closed or waived? | must | FAIL | 2 major NCR open (tally at the AR) | - |
| AR-04 | Are the VCD lines due by the AR closed? | must | partial | 12 of 20 lines due by the AR closed (60.0 %) | - |
| AR-05 | Is the evidence current against the baseline? | must | open | no results manifest in the pack | - |
| AR-06 | Does the measured mass close against the allocation? | should | FAIL | mass under d1_table_8_4: total 12.386 kg against 12.00 kg, margin -0.386 kg (-3.2 %); power under gsfc_std_1000_rev_i: capability 45.67 W, required 39.20 W, margin +6.47 W; (C - D)/C = 14.2 % against 5 %; power under esa_sre_pa_2011_097: capability 45.67 W, required 51.74 W, margin -6.07 W; (C - D)/C = 14.2 % | - |

**Recommended outcome: NO GO** (must-pass criteria 5: failed 1, partial 1, not assessed 1)

Failed must-pass criteria without a disposition in the change process: AR-03.

Actions for the board's list: AR-03, AR-04, AR-06.

Rule (D2 §9.2.2): NO GO when more than 1 must-pass criterion fails or when a failed one has no disposition (disposition required: yes); GO WITH ACTIONS when a must-pass criterion fails with a disposition or is partial; GO when all pass. The board decides; the pack recommends.

## 4. Budgets and margins at the AR (phase D)

| Budget | Margin policy | Estimate or capability | Allocation or requirement | Margin | Margin (%) | Notes | Status |
|---|---|---|---|---|---|---|---|
| mass | d1_table_8_4 | 12.386 kg | 12.00 kg | -0.386 kg | -3.2 % | allocation for zero margin 12.39 kg | FAIL |
| power | gsfc_std_1000_rev_i | 45.67 W | 39.20 W | +6.47 W | +16.5 % | (C - D)/C 14.2 %; policy minimum 5 % | pass |
| power | esa_sre_pa_2011_097 | 45.67 W | 51.74 W | -6.07 W | -11.7 % | (C - D)/C 14.2 % | FAIL |

Margins computed by tool T1 (c2o_se_trace) from the budget files under each named policy; this pack repeats no margin arithmetic.

## 5. Verification control document at the AR

| Quantity | Value |
|---|---|
| Lines in the VCD | 30 |
| Lines due by the AR | 20 |
| Of those, closed | 12 |
| Due and still open | 8: SR-MASS-001, SR-EOL-001, SR-THM-001, SR-WDG-001, SR-CLK-001, SR-ITU-001, SR-CDS-001, SR-DRAG-001 |
| Left to in-orbit verification | 3: MR-001, SR-AOCS-001, SR-PL-001 |
| Closed with a deviation or waiver | - |
| Closed by an operating constraint | SR-PWR-002 |

| Review | Planned closures (cumulative) | Achieved closures (cumulative) |
|---|---|---|
| SRR | 0 | 0 |
| PDR | 0 | 0 |
| CDR | 8 | 5 |
| QR | 10 | 7 |
| AR | 20 | 12 |
| ORR | 27 | - |
| CRR | 30 | - |

| Id | Method | Level / stage | Status | Compliance | Documents |
|---|---|---|---|---|---|
| MR-001 | T,D | mission / CRR | open-iov | - | EM band test at QR; first light and calibration COM-011/012 |
| MR-002 | A | mission / CDR | closed | yes | orbit.yaml, mission.yaml; launch-provider orbit |
| MR-003 | A,R | mission / CDR | closed | yes | prop.yaml 2-yr dV budget; eps.yaml 3-yr EOL case |
| SR-MASS-001 | I | system / AR | open-ncr | no | EV-MFG-0001 (inspection, PFM weighing 2026-04-08; dry mass against the 12.00 kg allocation less the 0.378 kg iodine load (11.622 kg): FAIL); EV-MFG-0001 |
| SR-PWR-001 | A,T | system / AR | closed | yes | power_budget.py worst beta; array illumination test at AR |
| SR-PWR-002 | A,R | system / CDR | closed-ops | partial | imaging duty <= 77.9 % rule in the flight operations manual |
| SR-LNK-001 | A,T | system / AR | closed | yes | link_budget_ladder.py; RF compatibility test with a station |
| SR-DAT-001 | A,D | system / ORR | closed | yes | end-to-end data-flow test, image dump at 128 kbit/s |
| SR-DV-001 | A | system / CDR | closed | yes | rocket equation, capability 354.3 vs 65.76 m/s |
| SR-EOL-001 | A | system / CDR | open-ncr | - | dvbud disposal: 5.19 yr |
| SR-RED-001 | R,I | system / AR | closed | yes | EV-MFG-0002 (inspection, ABCL eosat1-AR: cold-redundant OBC pair, two S-band transceivers and power path installed; PCA: pass); EV-MFG-0002 |
| SR-AOCS-001 | A,T | system / CRR | open-iov | - | AOCS simulation (CDR); sensor tests (QR); COM-003/005 in orbit |
| SR-PL-001 | A,T | system / CRR | open-iov | - | payload.yaml geometry 33.4 m; EM optical test; first light |
| SR-THM-001 | A,T | system / AR | open-ncr | - | tcs.yaml network; PFM thermal-vacuum; S2 findings open |
| SR-LCH-001 | T | system / AR | closed | yes | PFM random vibration at protoflight level 8.19 grms (V1) |
| SR-RAD-001 | A | system / CDR | closed | yes | dose-depth analysis with 2.5 mm Al (D3) |
| SR-WDG-001 | I,T | subsystem / AR | open-ncr | - | obdh.yaml 30 s; manual states 10 s (S6/S7) |
| SR-CLK-001 | A,T | subsystem / AR | open-ncr | - | obdh.yaml 12 ppm; manual states < 1 ms/day (S6/S7) |
| SR-FDIR-001 | T,D | system / ORR | closed | yes | 17 protection rules exercised on FlatSat and simulator |
| SR-ITU-001 | A | system / CDR | open-ncr | - | S-band PFD vs ITU RR Article 21 (L1, S8 finding) |
| SR-CDS-001 | I,T | system / AR | open-ncr | - | first transmission vs CDS 45-min rule (V2, V1 finding) |
| SR-DRAG-001 | A | system / CDR | open-ncr | - | drag area 0.07 m2 below 0.0827 m2 ram face (S5 finding) |
| SR-PROP-001 | T,D | subsystem / ORR | closed | yes | arm interlocks: PFM functional test; simulator demonstration |
| IR-EPS-001 | T | interface / QR | closed | yes | EV-AIT-TR-AIT-EPS-001B-EX-01 (test, TR-AIT-EPS-001B-EX, run RUN-EXAMPLE-001, steps 1.1, 1.2, 1.3, 1.5, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 7.9: pass); EV-AIT-TR-AIT-EPS-001B-EX-01 |
| IR-PL-001 | T | interface / QR | closed | yes | EM imager on FlatSat: 5.0 V rail, 5.5 / 2.4 W |
| IR-TTC-001 | T | interface / AR | closed | yes | PFM RF test, 2025.0 / 2200.0 MHz |
| IR-GS-001 | A | interface / ORR | closed | yes | station acceptance data, G/T 18.5-22.0 dB/K |
| OR-001 | T,D | operations / ORR | closed | yes | separation-timer test (AR); LEOP simulation (ORR) |
| OR-002 | T,D | operations / ORR | closed | yes | command-loss switch: FlatSat test; simulator run 24 h |
| OR-003 | D | operations / ORR | closed | yes | 73 cards flown on the simulator; static audit, 0 findings |

## 6. Risk register at the AR

Scoring scheme: D1 5 x 5 risk matrix (score = likelihood x consequence, four bands).

| Id | Risk | L | C | Score | Band | Cell in ecss_m_st_80c_example | Status | Mitigation or disposition |
|---|---|---|---|---|---|---|---|---|
| R-02 | Drag above design case -> drag make-up uses dV margin -> disposal reserve eroded | 3 | 4 | 12 | high | C4 medium (unacceptable) | open | S5 ruling on drag area (D2-DR-11); 38 m/s reserve rule in prop.yaml |
| R-07 | On-board parameter changed without verification -> wrong control response -> loss of spacecraft (Hitomi pattern) | 2 | 5 | 10 | high | B5 medium (unacceptable) | open | in-flight change procedure (D2 Chapter 14), verified at the ORR |
| R-03 | Low solar activity -> slower decay after disposal -> residual life > 5 yr | 3 | 3 | 9 | medium | C3 low (acceptable) | open | - |
| R-05 | Single-string magnetometer, gyros, propulsion -> unit failure -> loss of capability | 2 | 4 | 8 | medium | B4 low (acceptable) | open | - |
| R-01 | Phase B mass growth -> wet mass exceeds launch allocation -> no launch slot without deviation | 2 | 3 | 6 | medium | B3 low (acceptable) | open | request for deviation on SR-MASS-001 and a mission-specific allocation (X-02); RFD-001 |
| R-04 | Imager at TRL 5 at PDR -> EM test failure -> CDR slip | 2 | 3 | 6 | medium | B3 low (acceptable) | open | EM thermal-vacuum and imaging test before CDR |
| R-06 | Operator commands continuous imaging at worst beta -> battery drained -> safe mode, lost data | 2 | 3 | 6 | medium | B3 low (acceptable) | open | imaging duty rule in the flight operations manual (SR-PWR-002) |

Counts by band: critical 0, high 2, medium 5, low 0. Sum of scores 57. Unacceptable under the scheme: 2.

## 7. Open items at the AR

| Type | Listed | Open | Open, major | Open items |
|---|---|---|---|---|
| RFD | 1 | 1 | 1 | RFD-001 |

**NCR tally (QR)**

| Quantity | Value |
|---|---|
| Raised | 27 |
| Withdrawn | 0 |
| Rejected | 0 |
| Valid | 27 |
| Major | 5 |
| Minor | 22 |
| Open at the QR | 11 (3 major) |
| Open at the AR | 6 (2 major) |

## 10. Inputs

| File | SHA-256 |
|---|---|
| budget_mass.yaml | 5c138f3a1fe92a52 |
| budget_power_arc.yaml | 462e63fcb408d450 |
| evidence_ait.yaml | 64d14e54b9eb3e36 |
| evidence_mfg.yaml | 9d6dbcf8a7ed1e5f |
| gates_ar.yaml | 7528daa1791519f3 |
| items_ar.yaml | 54769b9c1a23d7f2 |
| pack_ar.yaml | e3fb7f08cac0421e |
| risks_x09.yaml | d35dab6c50bce7d2 |
| vcd_ar.yaml | 07bce621f9178ed0 |

**Assumed data sets**

- risk register: [ASSUMPTION D2 X-09, E10-1] teaching register of the volume
- open items: items_ar.yaml: [ASSUMPTION D2 E9-3] NCR counts of the PFM campaign

**Findings while building the pack**

- evidence EV-MFG-0003 names unknown requirement PA-05

## Checks

- **FAIL** board outcome: NO GO: must-pass failed 1, partial 1, not assessed 1
