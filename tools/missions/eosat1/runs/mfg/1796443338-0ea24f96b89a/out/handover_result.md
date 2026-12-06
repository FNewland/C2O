# EOSAT-1 PFM hand-over from manufacture to AIT close-out and the acceptance review

## End item data package (EIDP) index

| No. | EIDP item | Status | Reference |
|---|---|---|---|
| 1 | Delivery review board minutes | missing |  |
| 2 | Customer acceptance certificate (if not in the minutes) | missing |  |
| 3 | Cover page | supplied | EIDP-EO1-PFM cover |
| 4 | Table of contents | supplied | EIDP-EO1-PFM contents |
| 5 | Change record | supplied | EIDP-EO1-PFM change record |
| 6 | Certificate of conformity | supplied | CoC-EO1-PFM-001 |
| 7 | NCR list and copies of major NCRs | generated | generated: 2 NCRs (0 open) |
| 8 | As-built configuration list | generated | generated: 50 rows, 2 discrepancies |
| 9 | Summary and status of requests for deviation and waiver | generated | generated: 1 RFWs (1 approved) |
| 10 | Logbook | supplied | LOG-EO1-PFM (337 powered hours, V1 C8.16) |
| 11 | Product definition documents for higher-level integration, test and operation | supplied | EOSAT-1 user manual (sim/configs/eosat1/manual) and FSW 1.0.0 |
| 12 | Packing, handling, storage, transport, safety and cleanliness procedures | supplied | V1 Ch. 6 handling, storage and transport procedures |
| 13 | Test reports, or their list and location | supplied | V1 Ch. 9-13 test reports (ait_kit TRPT series) |
| 14 | Delivered ground support equipment and its EIDPs | missing |  |
| 15 | EIDPs or logbooks of units from lower-tier suppliers | supplied | supplier EIDPs of EO1-1210, 1230, 1310, 1410, 1420, 1510, 1710, 1810 |
| 16 | Loose and not-installed items | supplied | RBF pin (flown removed), separation-switch covers |
| 17 | Other useful data (for example cleanliness certification) | missing |  |
| 18 | Mandatory inspection point reports | generated | generated: 7 MIPs in 2 travellers |

## Integration status for AIT

| CI | PN | Rev. | Serial no. | Ready | Reasons |
|---|---|---|---|---|---|
| 1000-PFM | EO1-1000 | - | EO1-1000-PFM-001 | yes |  |
| 1100-PFM | EO1-1100 | - |  | yes |  |
| 1110-PFM | EO1-1110-001 | A | EO1-1110-001-PFM-001 | yes |  |
| 1120-PFM | EO1-1120 | - |  | yes |  |
| 1140-PFM | EO1-1140 | A | EO1-1140-PFM-001 | yes |  |
| 1200-PFM | EO1-1200 | - |  | yes |  |
| 1210-PFM | EO1-1210-001 | A | EO1-1210-001-PFM-001,EO1-1210-001-PFM-002 | yes |  |
| 1230-PFM | EO1-1230-001 | A | EO1-1230-001-PFM-001 | yes |  |
| 1300-PFM | EO1-1300 | - |  | yes |  |
| 1310-PFM | EO1-1310-001 | B | EO1-1310-001-PFM-001 | yes |  |
| 1330-PFM | EO1-1330-001 | 1.0.0 | FSW-1.0.0-build-0412 | yes |  |
| 1400-PFM | EO1-1400 | - |  | yes |  |
| 1410-PFM | EO1-1410-001 | A | EO1-1410-001-PFM-001,EO1-1410-001-PFM-002,EO1-1410-001-PFM-003,EO1-1410-001-PFM-004 | yes |  |
| 1420-PFM | EO1-1420-001 | A | EO1-1420-001-PFM-001,EO1-1420-001-PFM-002 | yes |  |
| 1430-PFM | EO1-1430-001 | A | EO1-1430-001-PFM-001 | yes |  |
| 1450-PFM | EO1-1450-001 | A | EO1-1450-001-PFM-001,EO1-1450-001-PFM-002,EO1-1450-001-PFM-003 | yes |  |
| 1470-PFM | EO1-1470-001 | A | EO1-1470-001-PFM-001,EO1-1470-001-PFM-002,EO1-1470-001-PFM-003,EO1-1470-001-PFM-004,EO1-1470-001-PFM-005,EO1-1470-001-PFM-006 | yes |  |
| 1500-PFM | EO1-1500 | - |  | yes |  |
| 1510-PFM | EO1-1510-001 | A | EO1-1510-001-PFM-001 | yes |  |
| 1530-PFM | EO1-1530-001 | A | EO1-1530-001-PFM-001 | yes |  |
| 1600-PFM | EO1-1600 | - |  | yes |  |
| 1190-PFM | EO1-1190 | A | EO1-1190-PFM-001 | yes |  |
| 1800-PFM | EO1-1800 | - |  | yes |  |
| 1810-PFM | EO1-1810-001 | A | EO1-1810-001-PFM-001 | yes |  |
| 1700-PFM | EO1-1700 | - |  | yes |  |
| 1710-PFM | EO1-1710-001 | A | EO1-1710-001-PFM-001 | yes |  |

## Verification evidence for se_trace

| ID | Requirement | Result | Note |
|---|---|---|---|
| EV-MFG-0001 | SR-MASS-001 | fail | measured 12.030 kg vs max 11.622 kg |
| EV-MFG-0002 | SR-RED-001 | pass | 2 discrepancies, 0 uncovered; open NCRs: none |
| EV-MFG-0003 | PA-05 | pass | 10/10 steps closed, 4 MIP, 0 violations |

## Checks

- **pass** configuration items ready to integrate: 26 CIs ready
- **pass** ABCL discrepancies covered: 0 uncovered
