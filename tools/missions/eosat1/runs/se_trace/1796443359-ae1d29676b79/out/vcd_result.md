# EOSAT-1 verification control document at the acceptance review, with tool evidence

| Quantity | Value |
|---|---|
| VCD lines | 30 |
| By level | MR 3, SR 17, SSR 3, IR 4, OR 3 |
| Lines using each method | A 16, T 17, I 4, R 3, D 7; more than one method 17 |
| Planned closure by stage | SRR 0, PDR 0, CDR 8, QR 2, AR 10, ORR 7, CRR 3 |
| Due by AR | 20 |
| Closed by AR | 12 (60.0 %) |
| Closed with a request for deviation | - |
| Closed with a request for waiver | - |
| Closed with an operating constraint | SR-PWR-002 |
| Still open and due by AR | SR-MASS-001, SR-EOL-001, SR-THM-001, SR-WDG-001, SR-CLK-001, SR-ITU-001, SR-CDS-001, SR-DRAG-001 |
| Left to in-orbit verification | MR-001, SR-AOCS-001, SR-PL-001 |
| Without a planned closure stage | - |

| Requirement identifier | Requirement text | Traceability | Level / stage | Methods | Verification plan | Compliance documents | Compliance (yes/no/partial) | Close-out (open/closed) | Reason |
|---|---|---|---|---|---|---|---|---|---|
| MR-001 |  |  | mission / CRR | T,D |  | EM band test at QR; first light and calibration COM-011/012 |  | open | in-orbit verification at the CRR |
| MR-002 |  |  | mission / CDR | A |  | orbit.yaml, mission.yaml; launch-provider orbit | yes | closed | verified |
| MR-003 |  |  | mission / CDR | A,R |  | prop.yaml 2-yr dV budget; eps.yaml 3-yr EOL case | yes | closed | verified |
| SR-MASS-001 |  |  | system / AR | I |  | EV-MFG-0001 |  | open | a nonconformance is open |
| SR-PWR-001 |  |  | system / AR | A,T |  | power_budget.py worst beta; array illumination test at AR | yes | closed | verified |
| SR-PWR-002 |  |  | system / CDR | A,R |  | imaging duty <= 77.9 % rule in the flight operations manual | partial | closed | closed by an operating constraint |
| SR-LNK-001 |  |  | system / AR | A,T |  | link_budget_ladder.py; RF compatibility test with a station | yes | closed | verified |
| SR-DAT-001 |  |  | system / ORR | A,D |  | end-to-end data-flow test, image dump at 128 kbit/s | yes | closed | verified |
| SR-DV-001 |  |  | system / CDR | A |  | rocket equation, capability 354.3 vs 65.76 m/s | yes | closed | verified |
| SR-EOL-001 |  |  | system / CDR | A |  | dvbud disposal: 5.19 yr |  | open | a nonconformance is open |
| SR-RED-001 |  |  | system / AR | R,I |  | EV-MFG-0002 | yes | closed | verified |
| SR-AOCS-001 |  |  | system / CRR | A,T |  | AOCS simulation (CDR); sensor tests (QR); COM-003/005 in orbit |  | open | in-orbit verification at the CRR |
| SR-PL-001 |  |  | system / CRR | A,T |  | payload.yaml geometry 33.4 m; EM optical test; first light |  | open | in-orbit verification at the CRR |
| SR-THM-001 |  |  | system / AR | A,T |  | tcs.yaml network; PFM thermal-vacuum; S2 findings open |  | open | a nonconformance is open |
| SR-LCH-001 |  |  | system / AR | T |  | PFM random vibration at protoflight level 8.19 grms (V1) | yes | closed | verified |
| SR-RAD-001 |  |  | system / CDR | A |  | dose-depth analysis with 2.5 mm Al (D3) | yes | closed | verified |
| SR-WDG-001 |  |  | subsystem / AR | I,T |  | obdh.yaml 30 s; manual states 10 s (S6/S7) |  | open | a nonconformance is open |
| SR-CLK-001 |  |  | subsystem / AR | A,T |  | obdh.yaml 12 ppm; manual states < 1 ms/day (S6/S7) |  | open | a nonconformance is open |
| SR-FDIR-001 |  |  | system / ORR | T,D |  | 17 protection rules exercised on FlatSat and simulator | yes | closed | verified |
| SR-ITU-001 |  |  | system / CDR | A |  | S-band PFD vs ITU RR Article 21 (L1, S8 finding) |  | open | a nonconformance is open |
| SR-CDS-001 |  |  | system / AR | I,T |  | first transmission vs CDS 45-min rule (V2, V1 finding) |  | open | a nonconformance is open |
| SR-DRAG-001 |  |  | system / CDR | A |  | drag area 0.07 m2 below 0.0827 m2 ram face (S5 finding) |  | open | a nonconformance is open |
| SR-PROP-001 |  |  | subsystem / ORR | T,D |  | arm interlocks: PFM functional test; simulator demonstration | yes | closed | verified |
| IR-EPS-001 |  |  | interface / QR | T |  | EV-AIT-TR-AIT-EPS-001B-EX-01 | yes | closed | verified |
| IR-PL-001 |  |  | interface / QR | T |  | EM imager on FlatSat: 5.0 V rail, 5.5 / 2.4 W | yes | closed | verified |
| IR-TTC-001 |  |  | interface / AR | T |  | PFM RF test, 2025.0 / 2200.0 MHz | yes | closed | verified |
| IR-GS-001 |  |  | interface / ORR | A |  | station acceptance data, G/T 18.5-22.0 dB/K | yes | closed | verified |
| OR-001 |  |  | operations / ORR | T,D |  | separation-timer test (AR); LEOP simulation (ORR) | yes | closed | verified |
| OR-002 |  |  | operations / ORR | T,D |  | command-loss switch: FlatSat test; simulator run 24 h | yes | closed | verified |
| OR-003 |  |  | operations / ORR | D |  | 73 cards flown on the simulator; static audit, 0 findings | yes | closed | verified |

## Checks

- **pass** Evidence consistent with the VCD status: none
