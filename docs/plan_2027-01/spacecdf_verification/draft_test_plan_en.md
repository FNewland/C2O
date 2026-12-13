# Test plan (draft): Northern Fire and Ice (walk)

> **DRAFT FOR THE TEAM TO REVIEW. SpaceCDF assembled and ordered this plan from the verification entries and the campaigns the team edited. The team decides: every section below needs a person to read it, correct it and sign it.**

- Study: Northern Fire and Ice (walk)
- Assembled: 2026-12-11 19:46 UTC

## 1. Purpose and scope

This plan says how the requirements of Northern Fire and Ice (walk) will be shown to be met: which campaigns, in which order, on which models, with which facilities and who is responsible. It covers 15 requirements and 24 verification entries in 16 campaigns.

Methods follow ECSS-E-ST-10-02C (test, analysis, review of design, inspection); levels run from unit to system and in orbit; stages are development, qualification, acceptance, pre-launch and in-orbit commissioning (books D2 §13.2, V1 §2.1).

## 2. Model philosophy

Protoflight: one flight model tested at qualification levels for acceptance durations, with engineering models or a flat-sat for the electrical and software tests.

Decided by Bea Testperson on 2026-12-11.

Reason: One flight model fits the budget; the flat-sat engineering model carries the software and FDIR tests.

## 3. Test flow

Order set by the team; an arrow means the next campaign needs the one before it. Tests run in the sequence of V1 §4.2: a functional test brackets each environmental test.

```mermaid
flowchart LR
  C1["VC-01 Flat-sat software integration, unit (development, EM)"]
  C2["VC-02 Analyses at subsystem level, closed at CDR"]
  C3["VC-03 Analyses at spacecraft level, closed at CDR"]
  C4["VC-04 Analyses at system / segment level, closed at CDR"]
  C5["VC-05 Review of design at system / segment level, CDR"]
  C6["VC-06 Functional test, unit (acceptance, PFM)"]
  C7["VC-07 Functional test, spacecraft (qualification, PFM)"]
  C8["VC-08 Flat-sat software integration, spacecraft (qualification, EM)"]
  C9["VC-09 Deployment, spacecraft (qualification, PFM)"]
  C10["VC-10 Vibration and shock, spacecraft (qualification, PFM)"]
  C11["VC-11 Thermal vacuum, spacecraft (qualification, PFM)"]
  C12["VC-12 RF compatibility and EMC, spacecraft (qualification, PFM)"]
  C13["VC-13 Inspection at spacecraft level (acceptance)"]
  C14["VC-14 End-to-end with the ground segment, system / segment (qualification, EM)"]
  C15["VC-15 Inspection at system / segment level (acceptance)"]
  C16["VC-16 In-orbit commissioning"]
  C1 --> C6
  C6 --> C7
  C1 --> C8
  C7 --> C9
  C9 --> C10
  C10 --> C11
  C11 --> C12
  C6 --> C13
  C8 --> C14
  C6 --> C15
  C6 --> C16
```

1. VC-01 Flat-sat software integration, unit (development, EM)
2. VC-02 Analyses at subsystem level, closed at CDR
3. VC-03 Analyses at spacecraft level, closed at CDR
4. VC-04 Analyses at system / segment level, closed at CDR
5. VC-05 Review of design at system / segment level, CDR
6. VC-06 Functional test, unit (acceptance, PFM)
7. VC-07 Functional test, spacecraft (qualification, PFM)
8. VC-08 Flat-sat software integration, spacecraft (qualification, EM)
9. VC-09 Deployment, spacecraft (qualification, PFM)
10. VC-10 Vibration and shock, spacecraft (qualification, PFM)
11. VC-11 Thermal vacuum, spacecraft (qualification, PFM)
12. VC-12 RF compatibility and EMC, spacecraft (qualification, PFM)
13. VC-13 Inspection at spacecraft level (acceptance)
14. VC-14 End-to-end with the ground segment, system / segment (qualification, EM)
15. VC-15 Inspection at system / segment level (acceptance)
16. VC-16 In-orbit commissioning

## 4. Campaigns

### 4.1 VC-01 Flat-sat software integration, unit (development, EM)

| | |
|---|---|
| Objectives | OBD-SW-01: Plan executor unit tests |
| Requirements it closes | OBD-SW-01 |
| Stage / Level | development / unit |
| Model or item | EM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | OBD-SW-01: all pass |
| Responsible role | Comms & OBDH |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | - |
| Agreed by | - |
| Not yet agreed by | Comms & OBDH |

### 4.2 VC-02 Analyses at subsystem level, closed at CDR

| | |
|---|---|
| Objectives | EPS-BAT-01: Battery thermal analysis |
| Requirements it closes | EPS-BAT-01 |
| Stage / Level | development / subsystem |
| Model or item | - |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | EPS-BAT-01: 0 to 40 degC |
| Responsible role | Power |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | - |
| Agreed by | - |
| Not yet agreed by | Power |

### 4.3 VC-03 Analyses at spacecraft level, closed at CDR

| | |
|---|---|
| Objectives | SYS-PNT-02: Pointing budget from the ADCS simulation, worst case of the year<br>SYS-STR-01: Finite-element analysis of the first mode<br>SYS-THM-01: Thermal network, hot and cold cases |
| Requirements it closes | SYS-PNT-02, SYS-STR-01, SYS-THM-01 |
| Stage / Level | development / spacecraft |
| Model or item | - |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SYS-PNT-02: <= 1.0 deg, 3 sigma<br>SYS-STR-01: >= 100 Hz<br>SYS-THM-01: every unit within limits, 10 K margin |
| Responsible role | [TO BE WRITTEN BY THE TEAM] |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | - |
| Agreed by | - |
| Not yet agreed by | AOCS, Structures & config, Thermal |

### 4.4 VC-04 Analyses at system / segment level, closed at CDR

| | |
|---|---|
| Objectives | MIS-DAT-04: Data-flow analysis from acquisition to delivery<br>MIS-SCI-10: Pointing and timing budget<br>MIS-DIS-01: Lifetime analysis at solar minimum with the drag sail |
| Requirements it closes | MIS-DAT-04, MIS-DIS-01, MIS-SCI-10 |
| Stage / Level | development / system / segment |
| Model or item | - |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | MIS-DAT-04: <= 48 h<br>MIS-SCI-10: <= 120 m<br>MIS-DIS-01: >= 0.90 within 5 years |
| Responsible role | [TO BE WRITTEN BY THE TEAM] |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | - |
| Agreed by | - |
| Not yet agreed by | AOCS, Mission analysis & ops, Propulsion |

### 4.5 VC-05 Review of design at system / segment level, CDR

| | |
|---|---|
| Objectives | REG-SPC-04: Review of the filing plan |
| Requirements it closes | REG-SPC-04 |
| Stage / Level | development / system / segment |
| Model or item | - |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | REG-SPC-04: dates 12 months before launch |
| Responsible role | Comms & OBDH |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | - |
| Agreed by | - |
| Not yet agreed by | Comms & OBDH |

### 4.6 VC-06 Functional test, unit (acceptance, PFM)

| | |
|---|---|
| Objectives | ADC-PNT-01: Star tracker acceptance test |
| Requirements it closes | ADC-PNT-01 |
| Stage / Level | acceptance / unit |
| Model or item | PFM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | ADC-PNT-01: noise <= 10 arcsec |
| Responsible role | AOCS |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-01 Flat-sat software integration, unit (development, EM) |
| Agreed by | - |
| Not yet agreed by | AOCS |

### 4.7 VC-07 Functional test, spacecraft (qualification, PFM)

| | |
|---|---|
| Objectives | SYS-STR-01: Full functional test before and after each environmental test |
| Requirements it closes | SYS-STR-01 |
| Stage / Level | qualification / spacecraft |
| Model or item | PFM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SYS-STR-01: all functions pass |
| Responsible role | Systems |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-06 Functional test, unit (acceptance, PFM) |
| Agreed by | - |
| Not yet agreed by | Systems |

### 4.8 VC-08 Flat-sat software integration, spacecraft (qualification, EM)

| | |
|---|---|
| Objectives | SEG-SS-02: Closed-loop slew on the flat-sat<br>OBD-SW-01: Stored plan for 48 h on the flat-sat |
| Requirements it closes | OBD-SW-01, SEG-SS-02 |
| Stage / Level | qualification / spacecraft |
| Model or item | EM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SEG-SS-02: settled in < 60 s<br>OBD-SW-01: no ground contact needed |
| Responsible role | [TO BE WRITTEN BY THE TEAM] |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-01 Flat-sat software integration, unit (development, EM) |
| Agreed by | - |
| Not yet agreed by | AOCS, Comms & OBDH |

### 4.9 VC-09 Deployment, spacecraft (qualification, PFM)

| | |
|---|---|
| Objectives | STR-ENV-01: Deployment of antennas and drag sail |
| Requirements it closes | STR-ENV-01 |
| Stage / Level | qualification / spacecraft |
| Model or item | PFM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | STR-ENV-01: all deploy |
| Responsible role | Structures & config |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-07 Functional test, spacecraft (qualification, PFM) |
| Agreed by | - |
| Not yet agreed by | Structures & config |

### 4.10 VC-10 Vibration and shock, spacecraft (qualification, PFM)

| | |
|---|---|
| Objectives | SYS-STR-01: Random vibration, 3 axes, protoflight level |
| Requirements it closes | SYS-STR-01 |
| Stage / Level | qualification / spacecraft |
| Model or item | PFM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SYS-STR-01: no shift > 5 % in the signature sweep |
| Responsible role | Structures & config |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-09 Deployment, spacecraft (qualification, PFM) |
| Agreed by | - |
| Not yet agreed by | Structures & config |

### 4.11 VC-11 Thermal vacuum, spacecraft (qualification, PFM)

| | |
|---|---|
| Objectives | SYS-THM-01: Thermal vacuum cycling, 4 cycles<br>EPS-BAT-01: Thermal vacuum, battery temperatures logged |
| Requirements it closes | EPS-BAT-01, SYS-THM-01 |
| Stage / Level | qualification / spacecraft |
| Model or item | PFM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SYS-THM-01: functional test passed at each plateau<br>EPS-BAT-01: 0 to 40 degC |
| Responsible role | [TO BE WRITTEN BY THE TEAM] |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-10 Vibration and shock, spacecraft (qualification, PFM) |
| Agreed by | Power, Thermal |

### 4.12 VC-12 RF compatibility and EMC, spacecraft (qualification, PFM)

| | |
|---|---|
| Objectives | SYS-RF-01: RF compatibility and emitted power test |
| Requirements it closes | SYS-RF-01 |
| Stage / Level | qualification / spacecraft |
| Model or item | PFM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SYS-RF-01: within the licence mask |
| Responsible role | Comms & OBDH |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-11 Thermal vacuum, spacecraft (qualification, PFM) |
| Agreed by | - |
| Not yet agreed by | Comms & OBDH |

### 4.13 VC-13 Inspection at spacecraft level (acceptance)

| | |
|---|---|
| Objectives | STR-ENV-01: Fit check in the deployer and mass properties |
| Requirements it closes | STR-ENV-01 |
| Stage / Level | acceptance / spacecraft |
| Model or item | - |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | STR-ENV-01: fits; mass <= 4 kg |
| Responsible role | Structures & config |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-06 Functional test, unit (acceptance, PFM) |
| Agreed by | - |
| Not yet agreed by | Structures & config |

### 4.14 VC-14 End-to-end with the ground segment, system / segment (qualification, EM)

| | |
|---|---|
| Objectives | MIS-DAT-04: End-to-end test through the ground station network |
| Requirements it closes | MIS-DAT-04 |
| Stage / Level | qualification / system / segment |
| Model or item | EM |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | MIS-DAT-04: products delivered in < 48 h |
| Responsible role | Comms & OBDH |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-08 Flat-sat software integration, spacecraft (qualification, EM) |
| Agreed by | - |
| Not yet agreed by | Comms & OBDH |

### 4.15 VC-15 Inspection at system / segment level (acceptance)

| | |
|---|---|
| Objectives | REG-SPC-04: Inspection of the four licences |
| Requirements it closes | REG-SPC-04 |
| Stage / Level | acceptance / system / segment |
| Model or item | - |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | REG-SPC-04: four licences granted |
| Responsible role | Team leader |
| Facilities and tools | [TO BE WRITTEN BY THE TEAM] |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-06 Functional test, unit (acceptance, PFM) |
| Agreed by | - |
| Not yet agreed by | Team leader |

### 4.16 VC-16 In-orbit commissioning

| | |
|---|---|
| Objectives | SYS-PNT-02: Point at a star field in commissioning and compare with the catalogue<br>SN-02: Communities confirm the products of their sites in the first break-up season<br>MIS-SCI-10: Register scenes to Landsat in commissioning |
| Requirements it closes | MIS-SCI-10, SN-02, SYS-PNT-02 |
| Stage / Level | in-orbit commissioning / in orbit |
| Model or item | flight |
| Set-up | [TO BE WRITTEN BY THE TEAM] |
| Success criteria | SYS-PNT-02: <= 1.0 deg, 3 sigma, over 10 targets<br>SN-02: 3 sites confirm<br>MIS-SCI-10: <= 120 m on 5 scenes |
| Responsible role | [TO BE WRITTEN BY THE TEAM] |
| Facilities and tools | mission control, star catalogue |
| Risks | [TO BE WRITTEN BY THE TEAM] |
| Needs first | VC-06 Functional test, unit (acceptance, PFM) |
| Agreed by | - |
| Not yet agreed by | Customer, Mission analysis & ops, Payload |

## 5. Requirements-to-test cross-reference

| Requirement | Method | Campaigns |
|---|---|---|
| SN-02 | Test | VC-16 In-orbit commissioning |
| MIS-DAT-04 | Analysis, Test | VC-04 Analyses at system / segment level, closed at CDR; VC-14 End-to-end with the ground segment, system / segment (qualification, EM) |
| MIS-DIS-01 | Analysis | VC-04 Analyses at system / segment level, closed at CDR |
| MIS-SCI-10 | Analysis, Test | VC-04 Analyses at system / segment level, closed at CDR; VC-16 In-orbit commissioning |
| REG-SPC-04 | Inspection, Review of design | VC-05 Review of design at system / segment level, CDR; VC-15 Inspection at system / segment level (acceptance) |
| SEG-SS-02 | Test | VC-08 Flat-sat software integration, spacecraft (qualification, EM) |
| SYS-PNT-02 | Analysis, Test | VC-03 Analyses at spacecraft level, closed at CDR; VC-16 In-orbit commissioning |
| SYS-RF-01 | Test | VC-12 RF compatibility and EMC, spacecraft (qualification, PFM) |
| SYS-STR-01 | Analysis, Test | VC-03 Analyses at spacecraft level, closed at CDR; VC-07 Functional test, spacecraft (qualification, PFM); VC-10 Vibration and shock, spacecraft (qualification, PFM) |
| SYS-THM-01 | Analysis, Test | VC-03 Analyses at spacecraft level, closed at CDR; VC-11 Thermal vacuum, spacecraft (qualification, PFM) |
| ADC-PNT-01 | Test | VC-06 Functional test, unit (acceptance, PFM) |
| EPS-BAT-01 | Analysis, Test | VC-02 Analyses at subsystem level, closed at CDR; VC-11 Thermal vacuum, spacecraft (qualification, PFM) |
| OBD-SW-01 | Test | VC-01 Flat-sat software integration, unit (development, EM); VC-08 Flat-sat software integration, spacecraft (qualification, EM) |
| STR-ENV-01 | Inspection, Test | VC-09 Deployment, spacecraft (qualification, PFM); VC-13 Inspection at spacecraft level (acceptance) |

## 6. Open verification gaps

SN-05: No verification yet: say how this will be checked, or record why it cannot be.

ADC-PNT-01: Verified only below the level where the requirement lives: add a check at its own level or say why the lower check is enough.
