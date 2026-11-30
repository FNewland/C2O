# Chapter 19 — Mission Operations Phases, Procedures and Contingency Cards

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations); ECSS-E-ST-70-11C Rev.1 (Space segment operability); ECSS-E-ST-70-32C (Test and operations procedure language); ECSS-E-ST-70-41C (Telemetry and telecommand packet utilisation, PUS-C); NASA Systems Engineering Handbook, §3.8–§3.9 (Phases E and F); GSFC-STD-1000 Rev. I, Rule 3.10 (flight operations preparations). Further reading (not open access): the mission-operations chapters of SMAD and *The New SMAD*. This chapter assumes the ground segment and operations timeline of Chapter 17 and the modes, FDIR levels, procedure types and anomaly-escalation levels of Chapter 18. It follows the mission from launch to disposal, phase by phase, and gives the operations reference cards that carry each phase out.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the phases of mission operations — pre-launch readiness, LEOP, commissioning, nominal operations, contingency and emergency operations, end of life — with the objectives, entry and exit criteria, staffing and typical duration of each
2. Allocate the operations console positions for a team of any size and relate them to the engineering positions of the design team
3. Write an operations reference card with preconditions, required telemetry, verified steps, abort criteria and an end state
4. Assemble the LEOP, commissioning and nominal card sets for a small spacecraft from its modes, equipment and FDIR design
5. Apply the anomaly-handling method — detect, make safe, diagnose, recover, close out — and write contingency and emergency cards for the principal anomaly families
6. Plan the end-of-life passivation and disposal of a spacecraft without propulsion

---

## 19.1 The phases of mission operations

A spacecraft is operated by people, following written procedures, through a ground segment. None of the three has flown before launch, and each phase of the mission asks something different of them: LEOP is flown once, under time pressure, by a team that has never seen the real spacecraft; commissioning is methodical and slow; nominal operations are repetitive and must become cheap; contingencies arrive without warning; and end of life is the last chance to leave the orbit clean. This section sets out the phases; the rest of the chapter gives the procedures that carry them out.

### 19.1.1 From launch to disposal

Table 19.1 lists the operations phases with their entry and exit criteria, for the 3U Earth-observation running example, EOSat-3U (Chapter 18 Table 18.1). The phases correspond to ECSS Phase E (utilisation) and Phase F (disposal) and to NASA Phases E and F (Chapter 1 Table 1.2); each phase boundary is a review at which the project decides, on evidence, that the mission may go on.

**Table 19.1** — Operations phases of EOSat-3U: objectives, entry and exit criteria, staffing and typical duration.

| Phase | Objective | Entry criteria | Exit criteria (review) | Staffing | Typical duration |
|-------|-----------|----------------|------------------------|----------|------------------|
| **Pre-launch readiness** | Operations products complete and validated; team trained | Flight procedures drafted; mission database and ground segment delivered | Procedures validated against the spacecraft or a representative model; team certified; ground segment accepted (ORR, then FRR and LRR) | Core operations team, part time, rising to full time | 6–12 months before launch |
| **LEOP** | Establish contact, confirm the spacecraft survived launch, bring it to a stable, power-positive, Sun-pointing state | Separation (T+0) | Two-way link at operational rate; attitude stable; orbit determined; all units healthy (first post-launch status review) | 24/7, three shifts (Chapter 17 §17.4.1) | 0–72 h |
| **Commissioning** | Check out every unit, calibrate sensors, enable FDIR, verify payload performance | LEOP exit; spacecraft in Nominal (standby) | All units commissioned; payload performance measured against requirements; FDIR enabled (commissioning result review, CRR; NASA PLAR) | 16/7, two shifts | 1–4 weeks |
| **Nominal operations** | Deliver the mission data at the planned rate and cost | CRR passed | End of the planned mission, or end-of-mission decision (end-of-life review, ELR) | 8/5, or automated passes | Mission lifetime (3 years for EOSat-3U) |
| **Contingency and emergency operations** | Keep the spacecraft safe, diagnose and recover | An anomaly, in any phase | Spacecraft back in the state it left, or in an accepted degraded state; anomaly report raised (§19.6) | On call; escalates to the staffing of the severity level (Chapter 18 §18.5.1) | Hours to weeks |
| **End of life and disposal** | Passivate the spacecraft and end its emissions; leave the orbit to decay | ELR passed | Spacecraft passivated, transmitters off, authorities notified (mission close-out review) | 8/5 | 1–4 weeks |

Contingency and emergency operations are not a phase in the calendar sense: they overlay every other phase. A battery under-voltage in LEOP and the same under-voltage in month six are handled with the same card, but by a team that knows very different things about what "normal" looks like.

*[Source: ECSS-M-ST-10C Rev.1 §4.4 (Phases E and F and their reviews: ORR, FRR, LRR, CRR, ELR, mission close-out review); NASA SEH Rev 2 §3.8–§3.9; ESA, "Liftoff!" (ESOC: LEOP typically lasts three to fourteen days for an agency mission, staffed around the clock); Chapter 17 §17.4 for the CubeSat durations and staffing]*

### 19.1.2 Pre-launch operational readiness

Before launch the operations team produces and validates the products it will fly with: the flight operations plan (the ConOps of Chapter 18 made executable), the card sets of this chapter, the mission database (every telemetry parameter with its limits and every telecommand with its parameters and verification), the flight dynamics products and the schedule of passes for LEOP. ECSS-E-ST-70C requires that the ground segment and the operations preparation be validated before launch, and the Goddard GOLD Rules ask for end-to-end tests from the spacecraft to the control centre and for a rehearsal of every planned critical and contingency operation before flight.

Procedure validation is part of that work. Each card is executed at least once against the flight spacecraft during integration, or against a representative model of it, with the real ground segment, so that every telecommand is shown to be accepted and every expected result is shown to be observable in telemetry. Agencies add operations readiness tests in which the team flies the LEOP and contingency cards against a simulator while faults are injected without warning; a university team can do the same at a table, with one person playing the spacecraft from the power and data budgets. The findings are procedure, FDIR and staffing changes, closed before the operational readiness review (ORR). A card that has never been executed is a draft, not a procedure.

*[Source: ECSS-E-ST-70C §5.5–§5.6; GSFC-STD-1000 Rev. I, Rule 3.10 and Table 3.10; ESA, "Is this the real launch, or is this just fantasy?", 2020]*

### 19.1.3 Who flies the spacecraft: console positions

The flight-control team is organised in console positions, each with a defined authority and a defined set of telemetry that it watches. Table 19.2 gives the positions used on every card of this chapter and the engineering position of the design team (Chapter 1 Table 1.4; Part IV) that normally supplies the knowledge behind it — in a small project often the same person.

**Table 19.2** — Operations console positions used on the cards.

| Position | Responsibility | Authority | Watches | Design-team origin |
|----------|---------------|-----------|---------|--------------------|
| **FD — flight director** | Overall decision authority; coordinates the team; declares anomaly severity (Chapter 18 §18.5.1) | GO / NO-GO on every non-routine command | The whole picture; the clock | Mission Operations Engineer |
| **EPS — power and thermal** | Power generation, battery, load switching, heaters, temperatures | Load and heater commands within an approved card | Bus voltage, state of charge, array current, temperatures | Power Engineer; Thermal Engineer |
| **AOCS — attitude and orbit control** | Attitude modes, sensors, wheels, magnetorquers, pointing | AOCS commands within an approved card | Mode, rates, pointing error, wheel speeds | AOCS Engineer |
| **DH — data handling and FDIR** | On-board computer, software, memory, schedule, FDIR configuration, time | Software, memory and FDIR commands within an approved card | Reboot and command counters, FDIR log, memory errors, store fill | Software Engineer (OBDH) |
| **TT&C — communications and ground station** | Antenna scheduling, link acquisition, uplink and downlink configuration | Ground-station configuration; transmitter commands within a card | Carrier, Doppler, signal strength, frame lock, link margin | Communications Engineer; Ground Segment Engineer |
| **PAY — payload operator** | Plans and executes observations; manages the data budget | Payload commands within an approved card | Payload status and temperature; mass-memory fill | Payload Lead |
| **FDyn — flight dynamics** | Orbit determination, pass and eclipse prediction, conjunction alerts | Element-set updates | Orbit, eclipse times, pass geometry | Mission Analyst |
| **LOG — operations logger** | Records every event, readout, command and decision with time stamps; maintains the anomaly report (Chapter 18 §18.5.3) | None — deliberately | Everything | Any |

Telecommands are sent by the card's lead position, on the flight director's GO. Small teams combine positions, and some pairings work better than others because the positions watch related telemetry (Table 19.3). Two rules hold at every size: the flight director should not also be the person sending commands during an anomaly, and somebody must be logging.

**Table 19.3** — Combining console positions for teams of different sizes.

| People on shift | Allocation |
|-----------------|-----------|
| 2 | FD + LOG + FDyn; one operator for EPS, AOCS, DH, TT&C and PAY (automated routine passes only) |
| 3 | FD + LOG; spacecraft operator (EPS, AOCS, DH) + TT&C; PAY + FDyn |
| 4 | FD; EPS + DH; AOCS + PAY; TT&C + FDyn + LOG |
| 5 | FD; EPS + DH; AOCS + PAY; TT&C + FDyn; LOG |
| 7–8 | One person per position |

LEOP needs three such shifts for 72 hours, which is why even a university mission briefly needs three times its routine team. Three habits of real control rooms apply at any size: every command is called before it is sent ("EPS to FD: request GO for payload power OFF, step 2 of CTG-01") and acknowledged ("FD: GO"); every telemetry readout is stated with its expected range ("bus voltage 7.8, expected 7.0 to 8.4, nominal"); and nobody acts outside a card without the flight director saying so.

---

## 19.2 The operations reference card

A procedure that is read under time pressure, at the end of a night shift, must fit on a page and be impossible to misread. The operations reference card is that page. It implements the procedure structure of Chapter 18 §18.4.2 and the bodies of an ECSS-E-ST-70-32C procedure (preconditions, main body, watchdog, confirmation) in a fixed layout.

### 19.2.1 Card format

Every card in this book has the fields of Table 19.4, in a header table, followed by a step table with four columns: step number, action, telecommand, and verification with the action to take if the verification fails. Table 18.2 of Chapter 18 is a complete example.

**Table 19.4** — Fields of an operations reference card and their ECSS-E-ST-70-32C counterparts.

| Field | Content | ECSS-E-ST-70-32C counterpart |
|-------|---------|------------------------------|
| **Card** | Identifier and title (e.g. CTG-01 — Battery under-voltage load shed) | Procedure identification |
| **Phase / category** | Operations phase; nominal, contingency or emergency (Chapter 18 §18.4.1) | — |
| **Positions** | Lead position, who sends the commands; supporting positions; who gives GO | — |
| **Objective** | What the card achieves, in one sentence | Goal |
| **Preconditions (GO)** | The state that must be verified before step 1; for a contingency card, the trigger | Preconditions body |
| **Required telemetry** | Parameters watched throughout, with expected values or limits | Parameters referenced by the watchdog body |
| **Abort / no-go** | Conditions that stop the card, and what to do then (usually another card) | Watchdog body |
| **End state / next card** | The verified state at the end, and the card that follows | Confirmation body |
| **Steps** | Action, telecommand, verification (expected telemetry) and the action if it is not seen | Main body |

Three rules make a card usable. Every step that sends a telecommand has a verification that can be seen in telemetry before the next step is sent. Every verification has a stated response if it fails — retry, wait, abort or go to another card. And the end state of one card is the precondition of the next, so that a card set is a chain with no gaps.

### 19.2.2 Telecommand notation

The cards name telecommands by their Packet Utilisation Standard service and subtype, TC[service, subtype], and telemetry reports likewise, TM[service, subtype] (ECSS-E-ST-70-41C, "PUS-C"); the mission-specific function or parameter follows in words. Table 19.5 lists the services the cards use. EOSat-3U carries its PUS telecommands in CCSDS space packets over the UHF uplink of its AX100 radio and sends its telemetry over the UHF beacon channel and the S-band downlink (Chapter 12 §12.5.2, Chapter 17 §17.3).

**Table 19.5** — PUS-C services used on the EOSat-3U cards.

| Service | Requests and reports used | Used for |
|---------|---------------------------|----------|
| ST[1] Request verification | TM[1,1] / TM[1,2] acceptance success / failure; TM[1,7] / TM[1,8] completion success / failure | Verifying every telecommand |
| ST[3] Housekeeping | TC[3,5] / TC[3,6] enable / disable periodic reports; TC[3,27] one-shot report; TM[3,25] housekeeping report | Health checks, configuring telemetry |
| ST[5] Event reporting | TM[5,1]–TM[5,4] informative to high-severity event reports; TC[5,5] / TC[5,6] enable / disable report generation | FDIR events, anomalies |
| ST[6] Memory management | TC[6,2] load; TC[6,5] dump; TC[6,9] check | Patches, memory diagnosis |
| ST[8] Function management | TC[8,1] perform a function | Mode changes, unit power, deployments |
| ST[9] Time management | TM[9,2] CUC time report | Time correlation |
| ST[11] Time-based scheduling | TC[11,1] / TC[11,2] enable / disable the schedule; TC[11,4] insert activities | Daily plan, imaging |
| ST[12] On-board monitoring | TC[12,1] / TC[12,2] enable / disable monitoring definitions; TC[12,15] / TC[12,16] enable / disable the monitoring function | FDIR configuration |
| ST[15] On-board storage and retrieval | TC[15,9] start retrieval by time range; TC[15,11] delete store content up to a given time | Science and event-log downlink |
| ST[17] Test | TC[17,1] are-you-alive connection test; TM[17,2] report | First contact, uplink checks |
| ST[19] Event-action | TC[19,4] / TC[19,5] enable / disable event-action definitions | FDIR responses |
| ST[20] On-board parameter management | TC[20,1] report parameter values; TC[20,3] set parameter values | Thresholds, heater set points, configuration |

### 19.2.3 The card set

The card set of a mission is derived from its modes, its equipment and its FDIR design. Table 19.6 gives the set for EOSat-3U. It was adapted from a procedure catalogue written for a larger Earth-observation simulator spacecraft (7 LEOP, 13 commissioning, 12 nominal, 27 contingency and 5 emergency procedures), by removing what EOSat-3U does not have — propulsion, GNSS, a cryocooler, redundant transponders and computers — and adding end-of-life cards. Identifiers are LEOP-, COM-, NOM-, CTG-, EMG- and EOL- followed by a number; the UniSat-1 cards of §19.9 carry a U- prefix.

**Table 19.6** — Operations reference cards of EOSat-3U by phase.

| Card set | Number of cards | Full cards in this book | Catalogue |
|----------|----------------|-------------------------|-----------|
| LEOP | 7 | LEOP-01 (Table 19.8) | Table 19.7 |
| Commissioning | 12 | COM-08 (Table 19.10) | Table 19.9 |
| Nominal | 12 | NOM-02 (Chapter 18 Table 18.2), NOM-03 (Table 19.12) | Table 19.11 |
| Contingency | 22 | CTG-01, CTG-05, CTG-10, CTG-12, CTG-20 (Tables 19.17 and 19.19–19.22); outlines in Table 19.23 | Table 19.16 |
| Emergency | 5 | EMG-02 (Table 19.18); outlines in Table 19.23 | Table 19.16 |
| End of life | 3 | EOL-02 (Table 19.25) | Table 19.24 |
| **Total** | **61** | | |

---

## 19.3 Launch and early orbit phase (LEOP)

### 19.3.1 Objectives, entry and exit criteria

LEOP begins at separation and ends when the spacecraft is stable, power-positive, Sun-pointing, in two-way contact at its operational rate and with a known orbit. It is the phase with the least information and the most time pressure: the team does not yet know the spacecraft's attitude, its exact orbit, or which of the objects released by the launcher it is.

The first hour is fixed by rules, not by the team (Chapter 17 §17.4.3). The deployment switches start the on-board timers at separation; nothing may deploy for 30 minutes and nothing may transmit for 45 minutes (CubeSat Design Specification and launch-provider requirements, Chapter 3 §3.5.2). The on-board sequence then deploys the UHF antenna at T+30 min and turns the beacon on at T+45 min. If the first pass over the station falls before T+45 min it will be silent, and the LEOP plan must say so in advance, so that a silent first pass is not mistaken for a failure. The solar wings are deployed by the on-board sequence once the battery and rates allow (T+6 to T+12 h in Chapter 17), the AOCS detumbles the spacecraft on magnetorquers and hands over to coarse Sun-pointing, and the S-band transmitter stays off until the team switches it on for the first time in LEOP-07.

Exit criteria for EOSat-3U: two-way UHF link and verified S-band downlink at 4 Mbit/s; Sun-pointing with body rates below the detumble threshold; positive energy balance over at least three orbits; on-board time correlated; orbit identified and determined; every unit healthy.

**Table 19.7** — LEOP card set of EOSat-3U.

| Card | Title | Lead | Objective | Entry → exit | Next |
|------|-------|------|-----------|--------------|------|
| LEOP-01 | First acquisition of signal and first command | TT&C | Receive the beacon; send and verify the first telecommand | Separated, beacon on → two-way UHF link | LEOP-02 |
| LEOP-02 | Initial health check | EPS | Read every housekeeping parameter against its limits; confirm antenna deployed | Two-way link → health confirmed, nothing changed | LEOP-03 |
| LEOP-03 | Solar-wing deployment verification | EPS | Confirm both wings deployed and generating | Wings stowed or deployed → generation confirmed | LEOP-04 |
| LEOP-04 | Detumble and Sun acquisition | AOCS | Observe the automatic detumble and handover to coarse Sun-pointing | Detumble → Sun-pointing, rates low | LEOP-05 |
| LEOP-05 | On-board time correlation | DH | Set on-board time and correlate it with ground time (ST[9]) | Clock unset → clock correlated | LEOP-06 |
| LEOP-06 | Object identification and orbit determination | FDyn | Identify EOSat-3U among the launch objects from Doppler; fit the first orbit | Launch elements → own orbit | LEOP-07 |
| LEOP-07 | S-band first downlink | TT&C | Switch on the S-band transmitter for the first time and verify the downlink at operational rate | UHF only → UHF + S-band verified | COM-01 |

### 19.3.2 The LEOP card set

Table 19.8 is the first card of the mission. It changes nothing on board; its only purpose is to prove that the team can hear the spacecraft and be heard by it, and to read the first housekeeping before anything is commanded.

**Table 19.8** — Card LEOP-01, "First acquisition of signal and first command", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | LEOP-01 — First acquisition of signal and first command |
| **Phase / category** | LEOP — nominal |
| **Positions** | Lead: TT&C. Support: FDyn (pass prediction, Doppler), EPS (housekeeping), LOG. GO: FD |
| **Objective** | Receive and decode the UHF beacon, read the first housekeeping, and establish a verified two-way link |
| **Preconditions (GO)** | Separation time confirmed by the launch provider; launch element set loaded; pass predicted to start after T+45 min (an earlier pass is expected to be silent and is only listened to); station configured for UHF receive and transmit with a wide Doppler window; mission database loaded; all positions staffed |
| **Required telemetry** | Bus voltage 7.0–8.4 V; battery state of charge > 50 %; battery temperature 0 to +45 °C; OBC temperature −10 to +50 °C; AOCS mode = DETUMBLE with body rate decreasing; UHF antenna deployed flag = 1; reboot counter = 0 |
| **Abort / no-go** | Any parameter outside its limit: stop commanding on this pass and go to the matching contingency card (CTG-01 power, CTG-18 thermal); no beacon by the end of a pass that starts after T+45 min: CTG-05 on the next pass |
| **End state / next card** | Two-way UHF link verified; spacecraft unchanged (DETUMBLE, S-band off) — next card LEOP-02 |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Before AOS, point the station on the predicted pass and open the receiver over the full Doppler range | — | Station tracking; receiver ready at predicted AOS. If not: fix before AOS or hand to the backup station |
| 2 | At AOS, search for the UHF beacon | — | Carrier at the predicted frequency within the Doppler window; beacon frames decoded within 2 min. If not: keep listening to LOS; record the pass as silent |
| 3 | Read the beacon aloud against the required-telemetry limits | — | All values inside their limits. If not: abort (see above) |
| 4 | Send the first telecommand | TC[17,1] are-you-alive | TM[1,1] and TM[17,2] within 10 s; telecommand counter incremented. If not: re-check uplink frequency and Doppler pre-compensation and repeat once; then try on the next pass |
| 5 | Request a full housekeeping report | TC[3,27] one-shot report (all housekeeping structures) | TM[3,25] received; all parameters inside limits |
| 6 | Record AOS time, Doppler curve and signal strength for FDyn | — | Data passed to FDyn for LEOP-06 |
| 7 | FD declares first acquisition complete | — | Logged; GO for LEOP-02 on this or the next pass |

The other LEOP cards follow the same pattern. LEOP-02 reads every parameter but commands only one-shot reports. LEOP-03 and LEOP-04 *observe* on-board sequences rather than command them; their value lies in their abort criteria — a wing that has not deployed by the expected time, or a body rate that is not falling — each of which points to a contingency card. LEOP-06 deserves a word: a rideshare launch releases dozens of objects, and the first published element sets cannot say which is EOSat-3U. FDyn compares the Doppler curves recorded on the first passes with the predictions for each candidate object, and the team keeps tracking with the best-fitting set until the identification is confirmed (Chapter 17 §17.1.4).

---

## 19.4 Commissioning

### 19.4.1 Objectives, entry and exit criteria

Commissioning turns a spacecraft that has survived into one that is ready to work. Its order is fixed by dependencies: the power and thermal subsystems first, because everything else draws on them; then data handling and communications, because every later check is read through them; then the AOCS, sensors before actuators and calibration before fine pointing, because the payload's pointing depends on it; then FDIR, whose thresholds need the calibrated telemetry; and the payload last. A team that goes straight to the payload has skipped the steps on which the payload depends.

Entry criteria: LEOP exit criteria met; spacecraft in Nominal (standby) on coarse Sun-pointing. Exit criteria: every card of Table 19.9 executed with its end state verified; payload performance measured against the requirements of Chapter 5 §5.6.1 (GSD, bands, signal-to-noise); FDIR fully enabled; the commissioning report presented at the commissioning result review (CRR).

**Table 19.9** — Commissioning card set of EOSat-3U.

| Card | Title | Lead | Objective | Next |
|------|-------|------|-----------|------|
| COM-01 | EPS checkout | EPS | Verify array strings, battery charge and discharge, every switched line and its current | COM-02 |
| COM-02 | Thermal control verification | EPS | Verify heaters, thermistors and set points over several orbits, including eclipse | COM-03 |
| COM-03 | OBDH and mass-memory checkout | DH | Verify computer health, memory (EDAC counts), packet stores, schedule execution | COM-04 |
| COM-04 | TT&C link verification | TT&C | Characterise UHF and S-band margins against the link budget across elevations | COM-05 |
| COM-05 | AOCS sensor calibration | AOCS | Calibrate the magnetometer against the IGRF and the sun sensors, and verify the star-tracker solution against them | COM-06 |
| COM-06 | AOCS actuator checkout | AOCS | Verify each wheel's speed and torque response and each magnetorquer's polarity | COM-07 |
| COM-07 | AOCS mode transitions | AOCS | Verify coarse Sun-pointing → fine pointing → target tracking → back, and desaturation | COM-08 |
| COM-08 | FDIR configuration and enabling | DH | Load the flight thresholds and enable the Level 2–3 monitoring and event-action rules | COM-09 |
| COM-09 | Payload power-on and functional check | PAY | Switch the imager on, verify its housekeeping, standby and imaging modes | COM-10 |
| COM-10 | Payload calibration | PAY | Dark frames, flat fields and band co-registration | COM-11 |
| COM-11 | First light | PAY | Acquire and downlink the first scene; measure GSD and signal-to-noise | COM-12 |
| COM-12 | Commissioning closure and declaration of nominal operations | FD | Confirm all exit criteria; baseline the configuration; prepare the CRR | NOM-01 |

### 19.4.2 The commissioning card set

Table 19.10 shows the card that connects commissioning to the FDIR design of Chapter 18 §18.3. The Level 0 and Level 1 protections — the watchdog, the EPS over-current trips and the battery under-voltage trip to Safe — are active from separation, because the spacecraft must protect itself before anyone has heard from it. The Level 2 and Level 3 rules need thresholds that can be set properly only from commissioning telemetry: the array current expected in each attitude, the temperatures of a real eclipse, the wheel friction of these particular wheels.

**Table 19.10** — Card COM-08, "FDIR configuration and enabling", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | COM-08 — FDIR configuration and enabling |
| **Phase / category** | Commissioning — nominal |
| **Positions** | Lead: DH. Support: EPS, AOCS (threshold owners), LOG. GO: FD |
| **Objective** | Load the flight thresholds and enable the Level 2–3 on-board monitoring and event-action rules (Chapter 18 §18.3.4) |
| **Preconditions (GO)** | COM-01 to COM-07 complete; threshold table reviewed against commissioning trends and approved by the threshold owners; battery state of charge > 70 %; two consecutive passes available (enable on the first, verify on the second) |
| **Required telemetry** | FDIR log and event reports (TM[5,x]); monitoring and event-action status; bus voltage and state of charge; AOCS mode |
| **Abort / no-go** | A rule trips spuriously during normal operation: disable that definition (TC[12,2]), leave the others enabled, re-assess the threshold; any Safe-mode entry: CTG-12 |
| **End state / next card** | All Level 2–3 rules enabled; FDIR configuration version recorded for the CRR — next card COM-09 |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Read back the current threshold table | TC[20,1] report parameter values | TM[20,2] matches the launch configuration. If not: stop; DH to reconcile before loading |
| 2 | Load the approved flight thresholds | TC[20,3] set parameter values | TM[1,7]; read-back (TC[20,1]) equals the approved table |
| 3 | Enable the monitoring definitions | TC[12,1] enable definitions | Status reported enabled for every definition |
| 4 | Enable the event-action definitions that link monitoring events to responses | TC[19,4] enable definitions | Status reported enabled |
| 5 | Enable event-report generation | TC[5,5] enable report generation | Test event (if provided) reported as TM[5,1] |
| 6 | Enable the monitoring function | TC[12,15] enable the function | Monitoring function status = enabled |
| 7 | At the next pass, read the FDIR log for the intervening orbit, including one eclipse | TC[15,9] retrieve event store | No unexpected event reports; no rule tripped by a normal eclipse entry or exit. If one did: abort action above |
| 8 | Record the FDIR configuration version | — | Logged; GO for COM-09 |

---

## 19.5 Nominal operations

### 19.5.1 Objectives and the routine cycle

Nominal operations deliver the mission. For EOSat-3U they follow a daily cycle: PAY and FDyn plan the next day's imaging windows and passes; the plan is checked against the power, data and thermal constraints (no more imaging than the 765 MB/day downlink capacity can carry, against 720 MB/day generated — Chapter 11 §11.9); the time-tagged commands are uploaded on a pass (TC[11,4]); the spacecraft images autonomously from its schedule (card NOM-02, Chapter 18 Table 18.2); and the stored data are downlinked on the next passes (NOM-03). Each pass begins with NOM-01 and checks health before anything else.

The objective of this phase is not only to operate but to make operations cheap. Staffing falls from two shifts to one, or to automated passes with an operator on call (Chapter 17 §17.4.1), and that is only safe if the cards are good enough to be executed by the schedule and checked afterwards. The phase is judged by metrics reviewed monthly against the plan: data downlinked, observations completed, anomalies open, power and data margins, and the orbit (conjunction alerts and the decay predicted for disposal, Chapter 3 §3.6). A data return of 60 % of plan in the first months is common, and it is a design finding, not only an operations one.

**Table 19.11** — Nominal card set of EOSat-3U.

| Card | Title | Lead | Objective | Frequency |
|------|-------|------|-----------|-----------|
| NOM-01 | Pass start-up | TT&C | Acquire the UHF link, read health, decide the pass plan | Every pass |
| NOM-02 | Imaging session | PAY | Acquire a target strip (Chapter 18 Table 18.2) | Per scheduled target |
| NOM-03 | Data downlink | TT&C | Downlink stored data over S-band | Passes above 10° |
| NOM-04 | Routine health check and trend review | EPS | Compare a day of housekeeping with predictions; update trends | Daily |
| NOM-05 | Schedule upload | DH | Upload and verify the next day's time-tagged commands | Daily |
| NOM-06 | Momentum management | AOCS | Desaturate the wheels with the magnetorquers in Nominal | As required |
| NOM-07 | Time correlation | DH | Correct on-board time drift | Weekly |
| NOM-08 | Housekeeping configuration | DH | Change housekeeping rates or contents | As required |
| NOM-09 | Mass-memory management | PAY | Delete downlinked data; manage store allocation | Daily |
| NOM-10 | Eclipse-season planning | EPS | Adjust imaging and heater set points for long-eclipse or high-β seasons | Seasonal |
| NOM-11 | Software or parameter-table upload | DH | Load and verify a patch or a new table (TC[6,2], TC[20,3]) | As required |
| NOM-12 | Shift handover | FD | Transfer the state of the mission between shifts | Every shift change |

### 19.5.2 The nominal card set

Table 19.12 is the card executed most often in the life of the mission. Its numbers come from the closure table of Chapter 12 §12.5.3: in Downlink the spacecraft draws ≈ 11.2 W against a 10.0 W allocation (the open item that Chapter 12 leaves for the next design iteration), and a six-minute pass at 4 Mbit/s carries about $4 \times 10^6 \times 360 \times 0.9 / 8 \approx 162$ MB (Chapter 17 §17.2.2).

**Table 19.12** — Card NOM-03, "Data downlink", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | NOM-03 — Data downlink |
| **Phase / category** | Nominal operations — nominal |
| **Positions** | Lead: TT&C. Support: PAY (downlink plan), EPS (power), LOG. GO: FD (delegated to TT&C for routine passes) |
| **Objective** | Downlink the planned science and event data over S-band, highest priority first, and confirm what reached the ground |
| **Preconditions (GO)** | NOM-01 complete on this pass; predicted maximum elevation > 10° (link margin ≥ 3 dB, Chapter 11 §11.8.1); mode = Nominal; state of charge > 50 %; no imaging window during the pass; S-band station configured for 4 Mbit/s; downlink plan (time ranges in priority order) prepared by PAY |
| **Required telemetry** | S-band transmitter status and temperature; bus voltage, state of charge and load; at the station, frame lock, Eb/N0 and frame error rate; science-store fill |
| **Abort / no-go** | No frame lock 60 s after transmitter ON, or margin < 3 dB: transmitter OFF, continue on UHF, card CTG-07; state of charge < 40 %: transmitter OFF; transmitter temperature above its limit: transmitter OFF |
| **End state / next card** | Planned data on the ground and accounted for; transmitter OFF; mode = Nominal — next card NOM-09 (delete what has been confirmed) |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Switch the spacecraft to Downlink and the S-band transmitter on | TC[8,1] mode DOWNLINK (transmitter ON) | TM[1,7]; transmitter = ON; bus load ≈ 11 W; station frame lock within 30 s. If not: abort (see above) |
| 2 | Check link quality | — | Eb/N0 margin ≥ 3 dB; frame error rate within the budget |
| 3 | Start retrieval of the first time range in the plan | TC[15,9] retrieve by time range | Frames arriving at ≈ 4 Mbit/s; packet sequence counts continuous |
| 4 | Continue down the plan, range by range | TC[15,9] for each further range | Each range complete before the next is started |
| 5 | Watch power and temperature through the pass | — | State of charge and transmitter temperature within limits |
| 6 | Stop at LOS − 30 s | TC[8,1] mode NOMINAL (transmitter OFF) | Transmitter = OFF; bus load back to ≈ 5 W |
| 7 | On the ground, check completeness of each range | — | Every planned range complete, or the gaps listed for the next pass |
| 8 | Report the confirmed ranges to PAY | — | Logged; confirmed ranges passed to NOM-09 for deletion (TC[15,11]) on a later pass |

Data are deleted on board only after the ground has confirmed them, and on a later pass: the card that downlinks never deletes.

---

## 19.6 Handling anomalies

An anomaly is any departure from expected behaviour, of the spacecraft or of the ground. Most are small; a few threaten the mission; all are handled with the same method, which differs from case to case only in speed and in who must authorise each step (Chapter 18 §18.5.1).

### 19.6.1 The anomaly-handling method

The method has five steps (Table 19.13). The order matters more than anything else in it: the spacecraft is made safe *before* the cause is known, and it is recovered only *after* the cause is known.

**Table 19.13** — The anomaly-handling method.

| Step | Question | Actions | Who | Output |
|------|----------|---------|-----|--------|
| **1. Detect** | Is something wrong, and how badly? | Telemetry alarm, event report or operator observation; check it is real (not a database or display error); match it to a known card; assign a severity (Chapter 18 §18.5.1) | Any position; FD declares severity | Anomaly opened in the log |
| **2. Make safe** | Will the spacecraft survive until the next pass? | Execute the contingency or emergency card if one matches; confirm what FDIR has already done (load shed, Safe); otherwise put the spacecraft in the most conservative state that is power-positive and thermally safe | Card lead; FD gives GO | Spacecraft in a stable state; time bought |
| **3. Diagnose** | What happened, and why? | Gather the FDIR log, event history and trends; correlate with orbit position, eclipse, recent commands; rule out the ground (§19.6.3); form and test hypotheses one at a time; for an unknown anomaly, plan the recovery, if necessary through an anomaly review board | Subsystem positions; FD | Root cause, or a ranked list of candidates with the evidence |
| **4. Recover** | How do we get back, without making it worse? | Clear or inhibit the cause; restore loads and modes step by step, each verified in telemetry before the next; monitor for recurrence | Card lead; FD gives GO for each step | Spacecraft in the state before the anomaly, or an accepted degraded state |
| **5. Close out** | What must change so that it does not happen again, or is handled better? | Complete the anomaly report (Chapter 18 §18.5.3); turn each lesson into a tracked change (§19.6.4) | LOG; FD; owners of the changes | Anomaly closed; changes tracked |

Six principles go with the method, each learnt by some mission the hard way:

- **Survive first.** In step 2 the only question is whether the spacecraft will still be there at the next pass. Diagnosis can wait a day; a flat battery cannot.
- **Rule out the ground first.** A silent or garbled spacecraft is more often a ground fault than a spacecraft fault (§19.6.3).
- **Never command blind, and never command what cannot be verified.** Every telecommand is followed by a telemetry check before the next.
- **Recovery requires a diagnosis.** Leaving Safe without knowing why the spacecraft entered it is the most common way of entering it twice (Chapter 18 §18.4.3).
- **One change at a time.** Two simultaneous changes make the result impossible to interpret.
- **Respect the interlocks.** An on-board precondition that rejects a command is usually right; it is overridden only on the flight director's authority, with the reason logged.

### 19.6.2 Contingency or emergency?

Chapter 18 §18.4.1 distinguishes contingency procedures, for known anomaly types with time to decide, from emergency procedures, for events that threaten the spacecraft and need action in real time. In practice the test is the one of step 2: *if nothing is done on this pass, will the spacecraft still be safe at the next?* If yes, it is a contingency, handled at the pace of the severity level, usually by a card that the on-board FDIR has already partly executed. If no, it is an emergency: the flight director takes direct control, the team works the emergency card on the current pass, and the escalation goes to Red (Chapter 18 §18.5.1). An under-voltage that FDIR has caught and shed is a contingency (CTG-01); a battery still discharging in sunlight after everything has been shed is an emergency (EMG-02).

### 19.6.3 Ground or spacecraft?

A large fraction of apparent spacecraft anomalies are ground faults: a stale element set, a wrong Doppler sign, a mis-pointed antenna, a failed low-noise amplifier, a database error. Table 19.14 gives the discriminating observations. The ground is ruled out first because it is cheaper to check, because it can be checked without commanding the spacecraft, and because a ground fault misdiagnosed as a spacecraft fault leads to commands the spacecraft did not need.

**Table 19.14** — Discriminating a ground fault from a spacecraft fault.

| Observation | Points to the ground | Points to the spacecraft |
|-------------|----------------------|--------------------------|
| No carrier at all | Pointing, frequency, element-set age, receiver chain failure; another satellite also not received through the same chain | Beacon also not heard by other stations or the volunteer network |
| Carrier but no decoded frames | Wrong demodulator setting, Doppler not tracked, polarisation, cable or LNA loss | Frames fail at every station; reduced power seen everywhere |
| Signal several dB below prediction | Loss also seen on another satellite through the same chain; weather | Same loss at independent stations; attitude change or antenna fault on board |
| Telemetry value out of limits | Calibration curve or limit wrong in the database; display error | Value confirmed in raw telemetry and consistent with related parameters |
| Command not executed | Not radiated, wrong encoding, wrong uplink frequency (no TM[1,1] or TM[1,2] at all) | Rejected with a failure code (TM[1,2] or TM[1,8]) |

### 19.6.4 Closing out an anomaly

An anomaly is closed when its report is complete and every lesson has become a tracked change with an owner and a date (Table 19.15). The same table applies to the findings of the pre-launch readiness tests of §19.1.2.

**Table 19.15** — From anomaly lesson to tracked change.

| Lesson | Becomes | Goes to |
|--------|---------|---------|
| A card was wrong, missing or unclear | Card revision | Operations (§19.2; Chapter 18 §18.4) |
| FDIR gap or wrong threshold | FDIR rule or threshold change | Flight software and the FMECA (Chapter 15; Chapter 18 §18.3) |
| Role or authority ambiguity | Staffing-plan revision | ConOps (Chapter 18 §18.1) |
| Design weakness | Requirement change, waiver, or a design change for the next spacecraft | Requirements and the risk register (Chapters 5 and 15); the next review (Chapter 16) |

---

## 19.7 Contingency and emergency cards

### 19.7.1 The catalogue

Table 19.16 is the contingency and emergency catalogue of EOSat-3U. Each card names its trigger — what the operator sees — and its first action, which is the "make safe" step of §19.6.1. Six cards are given in full in §19.7.2–§19.7.5, and eight more are outlined in Table 19.23.

**Table 19.16** — Contingency (CTG) and emergency (EMG) cards of EOSat-3U.

| Card | Title | Lead | Trigger | First action |
|------|-------|------|---------|--------------|
| CTG-01 | Battery under-voltage load shed | EPS | Bus voltage < 6.5 V or state of charge < 30 %, or FDIR under-voltage event | Shed loads by priority (Table 19.17) |
| CTG-02 | Power-negative trend | EPS | End-of-eclipse state of charge falling orbit on orbit | Reduce imaging and downlink duty; find the cause |
| CTG-03 | Solar-array degradation or string loss | EPS | Array current below prediction for the attitude by > 30 % | Check attitude; re-plan the power budget |
| CTG-04 | Over-current trip | EPS | Switched line tripped by the EPS | Leave the line off; read the trip log |
| CTG-05 | No telemetry at pass start | TT&C | No beacon 2 min after AOS on a pass > 10° | Rule out the ground (Table 19.19) |
| CTG-06 | Repeated link loss | TT&C | Link drops on consecutive passes, or transmitter fault flag | Revert to UHF; inhibit S-band |
| CTG-07 | Degraded link: ground or spacecraft? | TT&C | Carrier present, frames failing, or signal below prediction | Ground checks (Table 19.14) |
| CTG-08 | Ground-station equipment failure | TT&C | Station fault flags; another satellite not received | Move passes to another station or network |
| CTG-09 | Loss of fine pointing | AOCS | Star-tracker "no solution" or pointing error > 0.1° | Abort imaging; coarse pointing |
| CTG-10 | Reaction-wheel anomaly | AOCS | Wheel speed > 6 000 rpm, friction rise or no response | Abort imaging; switch the wheel off (Table 19.20) |
| CTG-11 | AOCS mode drop | AOCS | AOCS mode not as commanded | Hold the fallback mode; read AOCS log |
| CTG-12 | Unexpected safe-mode entry and safe-mode recovery | FD | Mode = SAFE without a ground command | Confirm Safe is stable (Table 19.21) |
| CTG-13 | Computer reset or reboot cluster | DH | Reboot counter incremented | Read the reset cause; check the SAA timing |
| CTG-14 | Memory errors | DH | EDAC uncorrectable errors > 10 per hour | Scrub; isolate the segment |
| CTG-15 | Mass-memory backlog | PAY | Science-store backlog > 2 days of downlink capacity | Cut imaging; prioritise the downlink |
| CTG-16 | Corrupted image or file | PAY | Checksum failure on the ground | Re-downlink the range; check the store |
| CTG-17 | Data-bus failure | DH | Units on one bus not responding | Reset the bus; isolate the unit |
| CTG-18 | Thermal exceedance | EPS | Temperature outside its operating limit | Remove the heat source or add heat |
| CTG-19 | Payload anomaly | PAY | Payload status or housekeeping out of limits | Payload to standby, then OFF |
| CTG-20 | Telecommand rejected | DH | TM[1,2] or TM[1,8], or counter incremented with state unchanged | Stop; read the failure code (Table 19.22) |
| CTG-21 | On-board time error | DH | Time-correlation residual above tolerance | Re-correlate; check the schedule |
| CTG-22 | Shift handover with an open anomaly | FD | End of shift during an open anomaly | Structured handover (Table 19.23) |
| EMG-01 | Emergency safe mode | FD | Two or more critical limits violated at once | Command Safe; survival configuration |
| EMG-02 | Total power failure | EPS | Beacon lost after an under-voltage, or restart after EPS shutdown | Listen; recover in Safe (Table 19.18) |
| EMG-03 | Loss of communication | TT&C | No contact for > 24 h after CTG-05 | Campaign over all stations; wait for the no-uplink timer |
| EMG-04 | Loss of attitude | AOCS | Body rate above the detumble threshold | Detumble on magnetorquers |
| EMG-05 | Battery thermal runaway | EPS | Battery temperature rising fast, or > 45 °C and rising | Stop charging; shed all loads |

### 19.7.2 Power: load shed and total power failure

Power anomalies are the most common cause of loss of a small spacecraft, and the most time-critical, because the battery of EOSat-3U carries it through a 36-minute eclipse with little to spare if the loads are not shed. CTG-01 (Table 19.17) sheds loads in a fixed priority order, from the largest and least essential to the smallest and most essential; the order and the powers come from the mode table of Chapter 12 §12.5.3.

**Table 19.17** — Card CTG-01, "Battery under-voltage load shed", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | CTG-01 — Battery under-voltage load shed |
| **Phase / category** | Any phase — contingency (severity Orange; Red below 6.0 V) |
| **Positions** | Lead: EPS. Support: AOCS, PAY, DH, LOG. GO: FD |
| **Objective** | Restore a positive energy balance by shedding loads in priority order, and hold the spacecraft power-positive until the cause is known |
| **Preconditions (trigger)** | Bus voltage < 6.5 V, or state of charge < 30 %, or an FDIR under-voltage event report (the on-board trip at 6.0 V sheds the loads and enters Safe autonomously) |
| **Required telemetry** | Bus voltage; state of charge; array current against the prediction for the attitude; load current; battery temperature; mode; FDIR log |
| **Abort / no-go** | Bus voltage < 6.0 V with loads already shed, or state of charge still falling in sunlight: go to EMG-02. Battery temperature < 0 °C: do not charge; CTG-18 |
| **End state / next card** | Spacecraft in Safe (or Nominal with payload and transmitter off), power-positive over three orbits, cause identified — next card CTG-12 to restore operations |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirm the condition and read what FDIR has already done | TC[3,27] one-shot EPS report; TC[15,9] retrieve event store | Values confirmed in raw telemetry; FDIR actions listed. If the alarm is false (database limit): close as a ground anomaly |
| 2 | Priority 1: payload OFF | TC[8,1] payload power OFF | Payload = OFF; load falls by up to 7.0 W |
| 3 | Priority 2: S-band transmitter OFF | TC[8,1] transmitter OFF | Transmitter = OFF; load falls by ≈ 5 W |
| 4 | Priority 3: computer to low-power processing | TC[8,1] OBC low-power | OBC load from 2.3 W to ≈ 1.0 W |
| 5 | Priority 4: command Safe (star tracker and wheels off, magnetic Sun-pointing) | TC[8,1] mode SAFE | Mode = SAFE; total load ≈ 3.9 W (allocation 4.0 W) |
| 6 | Heaters to survival set points | TC[20,3] heater set points | Set points read back; battery above 0 °C |
| 7 | Monitor over the next orbits | — | State of charge rising through each sunlit phase; end-of-eclipse state of charge higher each orbit |
| 8 | Diagnose (§19.6.1): array current trend against attitude history; unexpected load; battery temperature; eclipse season (Chapter 7 §7.1.2) | TC[3,27] as needed | Cause identified, or candidates ranked with evidence |
| 9 | Hand over to the recovery card | — | GO for CTG-12 when the state of charge is > 60 % and the cause is known |

**Table 19.18** — Card EMG-02, "Total power failure", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | EMG-02 — Total power failure |
| **Phase / category** | Any phase — emergency (severity Red) |
| **Positions** | Lead: EPS. Support: DH, AOCS, TT&C, LOG. FD in direct control |
| **Objective** | Recover a spacecraft whose battery has been depleted and whose EPS has disconnected the loads, without discharging it again |
| **Preconditions (trigger)** | Beacon lost after an under-voltage trend, or beacon resumes showing a restart (reboot counter incremented, on-board time invalid, state of charge < 10 %) |
| **Required telemetry** | Bus voltage; state of charge; battery temperature; array current; mode; reboot counter; time validity |
| **Abort / no-go** | Do not switch on any load until the end-of-eclipse state of charge has risen on three successive orbits; do not charge with the battery below 0 °C |
| **End state / next card** | Safe, power-positive, battery above 0 °C, on-board time restored, cause known — next card CTG-12 |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Listen on every pass, including passes that end in eclipse | — | Beacon resumes once the EPS restarts on array power in sunlight. If silent for 24 h: EMG-03 in parallel |
| 2 | On the first beacon, read it; command nothing that adds load | TC[3,27] one-shot report | Mode = SAFE (the state after every reset); load at the Safe value |
| 3 | Check the battery temperature before charging is allowed | — | Battery ≥ 0 °C; battery heater on thermostat. If not: wait for the heater; CTG-18 |
| 4 | Watch the first eclipses | — | Beacon present after each eclipse; end-of-eclipse state of charge > 20 % |
| 5 | Hold Safe for at least three orbits | — | State of charge rising orbit on orbit |
| 6 | Restore on-board time | Card LEOP-05 (time correlation) | Time valid; schedule still disabled |
| 7 | Diagnose before any load is restored (CTG-01, step 8) | TC[15,9] retrieve event store (if it survived) | Cause identified |
| 8 | Hand over to the recovery card | — | GO for CTG-12 |

### 19.7.3 Communication: no telemetry and link loss

A silent pass is the commonest alarm in CubeSat operations and, more often than not, a ground problem. CTG-05 (Table 19.19) therefore spends its first steps on the ground, and its only telecommand is one that cannot change the spacecraft's state. If the spacecraft stays silent the card escalates to EMG-03 (Table 19.23), which relies on the on-board 48-hour no-uplink timer of Chapter 18 §18.3.4 to reset the radio and return to the beacon.

**Table 19.19** — Card CTG-05, "No telemetry at pass start", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | CTG-05 — No telemetry at pass start |
| **Phase / category** | Any phase — contingency (severity Yellow; Orange after three silent passes) |
| **Positions** | Lead: TT&C. Support: FDyn, LOG. GO: FD |
| **Objective** | Find out whether a silent pass is a ground or a spacecraft problem, and re-establish contact if possible |
| **Preconditions (trigger)** | No UHF beacon 2 min after predicted AOS on a pass with maximum elevation > 10° |
| **Required telemetry** | At the station: antenna pointing, receiver lock, spectrum at the beacon frequency; element-set epoch |
| **Abort / no-go** | Send no command other than TC[17,1]; never command a state change blind |
| **End state / next card** | Contact re-established (next card NOM-01), or the anomaly escalated (CTG-07 if a carrier is seen; EMG-03 after 24 h without contact) |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Check the station: pointing, tracking, frequency and Doppler, receiver chain | — | Station nominal. If not: fix; CTG-08 |
| 2 | Check the element set: epoch less than two days old; correct object (LEOP-06) | — | Prediction confirmed by FDyn; if the element set is stale, update and re-predict |
| 3 | Check the receive chain on another satellite in view, if any | — | Other satellite received; chain proven |
| 4 | Send one connection test (the UHF receiver is always on) | TC[17,1] are-you-alive | TM[17,2] or any beacon frame. If received: spacecraft alive, go to NOM-01 and find why the beacon was off |
| 5 | If a carrier is seen but nothing decodes | — | Go to CTG-07 |
| 6 | Ask other stations and the volunteer network for beacon reports since the last contact | — | Reports collected; time of last beacon established |
| 7 | Log the pass and plan the next one | — | After three silent passes: severity Orange; after 24 h: EMG-03 |

### 19.7.4 Attitude: wheel anomaly and loss of fine pointing

EOSat-3U carries four reaction wheels so that it can lose one and keep fine pointing on the other three (Chapter 10 §10.3.2); CTG-10 (Table 19.20) is the card that uses that redundancy. A second wheel failure leaves no fine pointing, and the mission then continues in a degraded mode, if at all — the Kepler response of Chapter 18 §18.5.4 is the model. The companion card CTG-09 (loss of the star-tracker solution) follows the same pattern: abort imaging, fall back to coarse pointing on the sun sensors, desaturate, then attempt reacquisition.

**Table 19.20** — Card CTG-10, "Reaction-wheel anomaly", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | CTG-10 — Reaction-wheel anomaly |
| **Phase / category** | Commissioning or nominal operations — contingency (severity Yellow; Orange if pointing is lost) |
| **Positions** | Lead: AOCS. Support: PAY, EPS, LOG. GO: FD |
| **Objective** | Remove a faulty wheel from the control loop and continue fine pointing on the other three |
| **Preconditions (trigger)** | Wheel speed > 6 000 rpm (Chapter 18 §18.3.4); or wheel current inconsistent with commanded torque (friction rise); or wheel not responding; with or without a growing pointing error |
| **Required telemetry** | Speed, current and temperature of each wheel; pointing error; AOCS mode; total momentum |
| **Abort / no-go** | Pointing cannot be held on three wheels, or a second wheel shows the same signature: command Safe (CTG-12) and convene an engineering review |
| **End state / next card** | Three-wheel fine pointing verified over one orbit; risk register updated for the loss of wheel redundancy — next card NOM-02 when imaging resumes |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Identify the wheel and the signature; compare with the last 24 h trend | TC[3,27] one-shot AOCS report | One wheel identified. If all wheels high: momentum build-up, not a wheel fault — NOM-06 |
| 2 | If imaging, stop it | TC[8,1] payload mode STANDBY | Payload = STANDBY |
| 3 | Switch the faulty wheel off | TC[8,1] wheel *n* OFF | Wheel current = 0; speed decaying |
| 4 | Select the three-wheel control configuration | TC[20,3] AOCS wheel configuration | Configuration read back; AOCS mode = FINE |
| 5 | Desaturate the remaining wheels with the magnetorquers | Card NOM-06 | Total momentum below the desaturation limit |
| 6 | Verify fine pointing over one orbit | — | Pointing error < 0.1° throughout, including eclipse |
| 7 | Plan a later diagnostic of the faulty wheel (spin test at low speed) | — | Engineering decision recorded |

### 19.7.5 Safe mode, command rejection and the remaining cards

CTG-12 (Table 19.21) is the card the mission will use most often after NOM-01 to NOM-03: every autonomous Safe entry ends with it, and so do CTG-01 and EMG-02. Its preconditions are the diagnosis.

**Table 19.21** — Card CTG-12, "Unexpected safe-mode entry and safe-mode recovery", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | CTG-12 — Unexpected safe-mode entry and safe-mode recovery |
| **Phase / category** | Any phase — contingency (severity Orange) |
| **Positions** | Lead: DH (FDIR log), then the owner of the cause. Support: EPS, AOCS, LOG. GO: FD |
| **Objective** | Find out why the spacecraft entered Safe, clear or inhibit the cause, and return it to Nominal by ground command |
| **Preconditions (trigger)** | Mode = SAFE without a ground command; for the exit part (step 6), all of: cause identified; cause cleared or inhibited; state of charge > 80 %; a following pass available to verify |
| **Required telemetry** | Mode; reboot counter; FDIR log and event reports; bus voltage and state of charge; body rates; temperatures; EDAC counts |
| **Abort / no-go** | Safe not stable (state of charge falling in sunlight, rates rising): EMG-01 or EMG-02. A second Safe entry after recovery: stop, return to step 2 with the new evidence |
| **End state / next card** | Mode = Nominal; schedule re-enabled; anomaly report open until close-out — next card NOM-01 at the next pass |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirm Safe is stable | TC[3,27] one-shot report | Power-positive; Sun-pointing; rates low; temperatures in range. If not: abort |
| 2 | Retrieve the FDIR log and event history | TC[15,9] retrieve event store (TC[6,5] dump if the store is unreadable) | Triggering event(s) identified |
| 3 | Correlate the trigger with orbit position (South Atlantic Anomaly, Chapter 7 §7.6.2), eclipse transitions, the commands sent before entry, reboot and EDAC counts | — | Hypothesis consistent with all the evidence |
| 4 | Clear the cause, or inhibit the rule if it is a false trip (FD authority) | TC[12,2] or TC[19,5] if inhibiting | Inhibit status read back; reason logged |
| 5 | Check the exit preconditions | — | All met. If not: wait (charge) or return to step 2 |
| 6 | Command the exit from Safe | TC[8,1] mode NOMINAL | Mode = NOMINAL; AOCS coarse → fine; load ≈ 5 W |
| 7 | Re-enable the schedule and re-upload the plan if it was cleared | TC[11,1]; NOM-05 | Schedule enabled; next activities listed |
| 8 | Monitor for recurrence over the next orbits (several South Atlantic Anomaly passes if relevant) | — | No recurrence; anomaly report updated |

A telecommand that is rejected (Table 19.22) is the spacecraft protecting itself or the ground making a mistake, and the card's job is to find out which before anything is sent again. If the failure report does not say *why* a command was rejected, that is itself a finding for the flight software.

**Table 19.22** — Card CTG-20, "Telecommand rejected", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | CTG-20 — Telecommand rejected |
| **Phase / category** | Any phase — contingency (severity Yellow) |
| **Positions** | Lead: DH. Support: the position that sent the command, LOG. GO: FD |
| **Objective** | Find why a telecommand was not executed and execute it correctly, without overriding a protection that is right |
| **Preconditions (trigger)** | TM[1,2] (acceptance failure) or TM[1,8] (completion failure); or command counter incremented with the expected state change not seen |
| **Required telemetry** | Failure code in the TM[1,2] / TM[1,8] report; on-board command counters; mode; the parameters of any interlock (state of charge, FDIR inhibit flags) |
| **Abort / no-go** | Do not repeat the same command more than once without a new reason; do not override an interlock without FD authority |
| **End state / next card** | Command executed and verified, or the reason documented and the database or card corrected — return to the card that sent it |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Stop sending; read the failure report and the counters | — | Failure code read |
| 2 | Classify: (a) not received — no TM[1,x] and counters unchanged; (b) rejected at acceptance — wrong encoding, identifier or parameter, or not allowed in this mode; (c) failed in execution — precondition or interlock not met | — | Class assigned. (a): uplink chain, CTG-05 |
| 3 | Prove clean commanding | TC[17,1] are-you-alive | TM[1,1] and TM[17,2] |
| 4 | Correct the cause: fix the database or parameter (b); satisfy the precondition — wait for charge, clear the inhibit by its own command, change mode first (c) | As required | Precondition verified in telemetry |
| 5 | Re-send the corrected command | The original telecommand | TM[1,7] and the expected state change |
| 6 | If an override is genuinely needed, obtain FD authority and log the reason before sending | — | Logged |

The remaining anomaly topics are outlined in Table 19.23 in the same make-safe / diagnose / recover structure; written out, each becomes a card in the format of Table 19.4.

**Table 19.23** — Outlines of further contingency and emergency cards.

| Card | Trigger | Make safe | Diagnose | Recover / end state |
|------|---------|-----------|----------|---------------------|
| CTG-07 Degraded link: ground or spacecraft? | Carrier and frames present but frames failing; or signal several dB below prediction | Continue on UHF; transmitter OFF if no data get through | Table 19.14: compare with another satellite through the same chain and with another station; is the loss within the 7.4 dB link margin at 4 Mbit/s (Chapter 11 §11.8.1)? | Ground fixed between passes; if the loss persists across stations, review the spacecraft antenna and attitude |
| CTG-15 Mass-memory backlog | Science backlog > 2 days of downlink capacity | Cut the imaging plan to what the next passes can carry | Missed passes, station outage, or imaging above plan? With a 6 % data margin a three-day outage takes about 48 days to clear (Chapter 12 §12.3.3) | Prioritise the downlink; buy passes on another network; re-plan imaging until the backlog clears; feed the outage case back to the data budget |
| CTG-18 Thermal exceedance | A temperature outside its operating limit (e.g. payload hot during imaging, battery near 45 °C) | Remove the heat source (payload OFF) or add heat (heater ON); change attitude if a radiator faces the Sun | Hot or cold case exceeded? High-β season not in the thermal model (Chapter 9 §9.4)? Duty cycle above the assumed value? | Reduce duty cycle; move imaging to cooler orbit phases; update the thermal model and the operating constraints |
| CTG-22 Shift handover with an open anomaly | End of shift during an open anomaly | Do not hand over in the middle of a commanding sequence; finish the step | — | Structured handover: mode, open anomalies and severity, actions in progress and owners, next pass and its plan, decisions pending; the incoming shift reads it back; the log is the handover document |
| EMG-01 Emergency safe mode | Two or more critical limits violated at once, or Safe itself unstable | Command Safe; heaters to survival; all non-essential loads OFF | After stabilisation only, as CTG-12 | Hold at least three orbits; restore loads one per orbit as the state of charge allows; then CTG-12 |
| EMG-03 Loss of communication | No contact for > 24 h after CTG-05 | Nothing can be commanded; the spacecraft's own FDIR is the only protection | Every station and the volunteer network listening; element set re-checked; ground chain proven on other satellites | The 48 h no-uplink timer resets the radio and restores the beacon (Chapter 18 §18.3.4); plan the uplink for the first pass after it; FD decides when to escalate and when to declare the spacecraft lost |
| EMG-04 Loss of attitude | Body rate above the detumble threshold | Confirm FDIR has entered Detumble; payload and transmitter OFF | AOCS log: wheel fault, sensor fault, wrong command, or a collision? | Detumble on magnetorquers; then LEOP-04 to Sun-pointing; then CTG-11 or CTG-10 for the cause |
| EMG-05 Battery thermal runaway | Battery temperature rising fast, or > 45 °C and rising | Stop charging; shed every load the EPS allows; battery heater OFF | Is the temperature real (cross-check with neighbouring sensors)? Charge current and cell voltages | If the temperature falls, treat as CTG-18 and re-commission charging with the EPS supplier's advice; if not, protect the rest of the spacecraft and the orbit (EOL-02) |

---

## 19.8 End of life and disposal

The mission ends by decision — at the end of the planned lifetime, or earlier if a failure makes the remaining mission not worth its cost — taken at the end-of-life review (ELR). End of life then has two objectives: leave the spacecraft unable to explode or interfere, and leave the orbit to decay. ISO 24113 and the IADC guidelines (Chapter 3 §3.6) require the depletion or safing of every stored-energy source; the radio licence (Chapter 2 §2.7) requires that the spacecraft stop transmitting when its authorisation ends.

EOSat-3U has no propulsion, so its disposal is natural decay: at 500 km its post-mission lifetime is about five years (Chapter 3, Problem 6), close to the FCC five-year limit, which makes the predicted decay a compliance item to be reviewed at the ELR with the solar activity of the day. Its end-of-life cards therefore concentrate on passivation (Table 19.24). A spacecraft with propulsion adds a disposal manoeuvre — perigee lowering and propellant depletion — before passivation.

**Table 19.24** — End-of-life card set of EOSat-3U.

| Card | Title | Lead | Objective | Next |
|------|-------|------|-----------|------|
| EOL-01 | End-of-mission decision and final data campaign | FD | Present the ELR case; downlink every stored product and the full FDIR log | EOL-02 |
| EOL-02 | Passivation and end of emissions | EPS | Make every stored-energy source safe and end all transmissions | EOL-03 |
| EOL-03 | Notifications and close-out | FD | Notify the licensing authority, the national registry and the space-surveillance network; archive the data; final report (mission close-out review) | — |

**Table 19.25** — Card EOL-02, "Passivation and end of emissions", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | EOL-02 — Passivation and end of emissions |
| **Phase / category** | End of life — nominal |
| **Positions** | Lead: EPS. Support: AOCS, DH, TT&C, LOG. GO: FD (each step) |
| **Objective** | Deplete or safe every stored-energy source and permanently end all transmissions |
| **Preconditions (GO)** | ELR passed; EOL-01 complete (all data on the ground and confirmed); authorities informed of the date; passes booked for the commands and for two listening passes after them |
| **Required telemetry** | Mode; unit power states; wheel speeds; battery voltage, state of charge and charge current; transmitter status |
| **Abort / no-go** | Any step not verified: repeat it before the next; the RF-off command (step 7) is sent only when every earlier step is verified, because nothing can be checked after it |
| **End state / next card** | Spacecraft passivated and silent; any residual stored energy recorded — next card EOL-03 |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Switch the payload off and disable the schedule | TC[8,1] payload OFF; TC[11,2] disable schedule | Payload = OFF; schedule disabled |
| 2 | Disable the FDIR responses that could switch loads back on | TC[19,5]; TC[12,16] | Event-action and monitoring disabled |
| 3 | Spin the wheels down and switch them off (stored kinetic energy) | TC[8,1] wheels OFF | Wheel speeds → 0 |
| 4 | Inhibit the S-band transmitter permanently | TC[8,1] transmitter OFF and inhibit | Transmitter = OFF, inhibit set |
| 5 | Disable battery charging and discharge the battery as far as the EPS allows | TC[8,1] charge disable | Charge current = 0; state of charge falling. If the EPS cannot disconnect the battery, record the residual for EOL-03 |
| 6 | Read and archive the final housekeeping | TC[3,27] | Final state recorded |
| 7 | Disable the UHF transmitter (final command) | TC[8,1] UHF transmitter OFF and inhibit | No beacon on the two following passes |

Many COTS CubeSat power systems cannot disconnect the battery permanently; if so, step 5 leaves a residual stored-energy risk that must be stated in the debris-mitigation plan at design time, not discovered at end of life (Chapter 3, Problem 7).

---

## 19.9 Returning to UniSat-1: a card set for a three-person team

UniSat-1 (Chapter 18 §18.6) is operated by three students, which Table 19.3 allocates as flight director + logger; spacecraft and ground-station operator (EPS, DH, TT&C — the spacecraft has no active AOCS); and payload operator + flight dynamics. It has three modes, a beacon-only Safe that is power-positive in any attitude, four FDIR rules and a single UHF station (Chapter 17 §17.6), so its card set is small (Table 19.26). Its link uses AX.25-style framing rather than CCSDS and PUS (Chapter 17 §17.6), so its cards name the mission's own commands.

**Table 19.26** — Card set of UniSat-1.

| Card | Title | Lead | Objective |
|------|-------|------|-----------|
| U-LEOP-01 | First beacon and first command | Spacecraft operator | Decode the beacon after the 45 min RF inhibit; ping; read health |
| U-LEOP-02 | Health and antenna check | Spacecraft operator | Confirm the monopole deployed and every parameter in limits |
| U-COM-01 | Magnetometer checkout | Payload operator | Verify plausible field values against the IGRF along the orbit (commissioning complete on day 2) |
| U-COM-02 | Passive stabilisation check | Payload operator | Confirm from the magnetometer signature that the rates are falling over the first days |
| U-NOM-01 | Pass | Spacecraft operator | Health check, data downlink, pass-list upload (Table 19.27) |
| U-NOM-02 | Sampling-rate change | Payload operator | Halve the on-board sampling or switch on averaging (risk R-02, Chapter 15 §15.5) |
| U-CTG-01 | Under-voltage and Safe | Spacecraft operator | Confirm the trip to Safe; recover after diagnosis |
| U-CTG-02 | Silent beacon | Spacecraft operator | Rule out the ground; wait for the 48 h no-uplink timer |
| U-CTG-03 | Reset or memory errors | Spacecraft operator | Read the reset cause and EDAC counts on the custom OBC (risk R-03) |
| U-CTG-04 | Command rejected | Spacecraft operator | Classify the rejection; the custom OBC's interlocks are its least-tested software |
| U-EOL-01 | Passivation and end of emissions | Flight director | Disable charging as far as possible; beacon off; notify |

**Table 19.27** — Card U-NOM-01, "Pass", for UniSat-1.

| Field | Content |
|-------|---------|
| **Card** | U-NOM-01 — Pass |
| **Phase / category** | Nominal operations — nominal |
| **Positions** | Lead: spacecraft operator. Support: payload operator (data plan), flight director (GO, log) |
| **Objective** | Check health, downlink the oldest stored data, and upload the next pass list, which also resets the 48 h no-uplink timer |
| **Preconditions (GO)** | Pass predicted from a current element set; maximum elevation > 10° (≈ 5 min of usable contact at 400 km, Chapter 11 §11.8.2); Yagi tracking configured for 437 MHz with Doppler |
| **Required telemetry** | Battery voltage and temperature; mode; reboot counter; flash fill (4 MB ≈ 3.5 days of data, Chapter 12 §12.6) |
| **Abort / no-go** | Any parameter out of limits: no downlink, go to the matching U-CTG card; no beacon: U-CTG-02 |
| **End state / next card** | Up to ≈ 153 kB on the ground; pass list uploaded; mode = Nominal — next card U-NOM-01 at the next pass |

| Step | Action | Command | Verification / if not met |
|------|--------|---------|---------------------------|
| 1 | At AOS, decode the beacon and read health | — | Values in limits; mode = Nominal |
| 2 | Ping | PING | Acknowledgement within 5 s. If not: repeat once; then U-CTG-02 |
| 3 | Start the downlink of the oldest data | DOWNLINK START | Frames arriving; volume counter rising |
| 4 | Upload the pass list for the next 48 h | PASSLIST UPLOAD | Acknowledged; no-uplink timer reset in telemetry |
| 5 | Stop the downlink 30 s before LOS | DOWNLINK STOP | Mode = Nominal |
| 6 | After LOS, record the volume received; request volunteer-network frames for the pass | — | Backlog updated; if the backlog grows for three days, U-NOM-02 |

The data shortfall of Chapter 11 (0.61 MB/day downlinked against 1.13 MB/day generated) makes the backlog check of step 6 the most important line on the card, and U-NOM-02 the card the team will need first. With one operator holding three positions, the cards must be good enough to be followed exactly, because there is nobody to catch an improvisation.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Phases | Pre-launch readiness → LEOP → commissioning → nominal operations → end of life, with contingency and emergency operations overlaying all of them; each boundary is a review (ORR, FRR, LRR, CRR, ELR, close-out) |
| Readiness | Every card is validated against the spacecraft or a representative model before flight; a card never executed is a draft |
| Positions | FD, EPS, AOCS, DH, TT&C, PAY, FDyn, LOG; combined for small teams; the FD does not also send commands during an anomaly |
| Cards | Header (objective, preconditions, telemetry, abort, end state) plus steps (action, telecommand in PUS-C notation, verification, if not met); the end state of one card is the precondition of the next |
| Card sets | EOSat-3U: 7 LEOP, 12 commissioning, 12 nominal, 22 contingency, 5 emergency, 3 end-of-life cards |
| LEOP | Fixed by the 30 min deployment and 45 min RF inhibits; plan the silent first pass; observe on-board sequences before commanding |
| Commissioning | Power and thermal → data and communications → AOCS → FDIR → payload |
| Anomalies | Detect → make safe → diagnose → recover → close out; survive first, rule out the ground, never command blind, recovery requires a diagnosis |
| End of life | Passivate every stored-energy source and end emissions; without propulsion, disposal is natural decay (≈ 5 years for EOSat-3U at 500 km) |

---

## Problems

1. **Phase table.** Write the operations phase table (Table 19.1 format) for a 6U CubeSat with cold-gas propulsion and an X-band downlink in a 550 km Sun-synchronous orbit. Add the phases or activities that propulsion introduces, state the entry and exit criteria of each, and name the review at each boundary.

2. **The silent first pass.** For EOSat-3U, the first pass over a station at 45° N begins at T+38 min and lasts 7 min. Rewrite card LEOP-01 so that it handles this pass correctly: what the team does during it, what it records, and which preconditions change for the second pass. Use the LEOP timeline of Chapter 17 §17.4.3.

3. **A commissioning card.** Write card COM-05 (AOCS sensor calibration) in full in the format of Table 19.4, for the magnetometer, the six sun sensors and the star tracker of Chapter 12 §12.5.2. State the telemetry, the expected agreement between the sensors and the abort criteria.

4. **Load-shed arithmetic.** Using the mode table of Chapter 12 §12.5.3, compute the spacecraft load after each step of CTG-01 (Table 19.17), starting from Imaging. Then compute the energy drawn from the battery during a 36-minute eclipse at the load after each step, and state after which step the eclipse could be survived with the 22 Wh battery of Chapter 9 §9.3 at its depth-of-discharge limit.

5. **A propulsion contingency card.** Write a contingency card, in full, for a 6U mission with cold-gas propulsion whose thruster fails to produce the commanded ΔV during a collision-avoidance manoeuvre. Name the FDIR level of Chapter 18 §18.3.2 that should act first, the flight-dynamics function of Chapter 17 §17.1.4 the card depends on, and the abort criteria.

6. **Weekend safe mode.** EOSat-3U enters Safe at 18:00 on a Friday; the next staffed pass is Monday at 09:00. Using the Safe load of Chapter 18 Table 18.1 and the battery of Chapter 9 §9.3, decide whether CTG-12 can wait until Monday, and write the on-call rule (which alarms wake whom) that makes an unstaffed weekend acceptable.

7. **Close-out.** Three anomalies are closed in the first month: (a) step 4 of CTG-12 expects a telemetry point that is only in the extended housekeeping report; (b) the flight director and the AOCS operator both believed the other would decide on a desaturation; (c) in a tumbling attitude after a reset the orbit-average array power came out below the 4 W Safe load. Classify each with Table 19.15, write the change it becomes with an owner, and identify the review of Chapter 1 Table 1.3 at which each would have been caught on the next mission.

8. **Ground or spacecraft?** On a pass the station receives a carrier and frames, but every frame fails its check and the signal is 6 dB below prediction. Using Table 19.14 and the link budget of Chapter 11 §11.8.1, write the decision sequence of card CTG-07 as a numbered list, and state what observation would move the diagnosis from the ground to the spacecraft.

9. **UniSat-1 staffing.** UniSat-1's three operators are available only on weekdays from 09:00 to 17:00. Using the pass geometry of Chapter 17 §17.6, estimate how many passes per week the team can staff, the data it can downlink, and the backlog growth per week; then decide when card U-NOM-02 must be executed.

10. **Passivation.** For UniSat-1 at 400 km, estimate the post-mission lifetime with the method of Chapter 7 §7.3.3 (Chapter 3, Problem 6 gives ≈ 9 months for a 3U at the same altitude), then write card U-EOL-01 in full. List every stored-energy source on the spacecraft, the command that safes each, and the residual risk if the power system cannot disconnect the battery.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 2008, §5.5–§5.6. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 2025. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (Phases E and F and their reviews). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
6. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, the "GOLD Rules"), NASA GSFC, approved 19 August 2025, Rule 3.10 (Flight Operations Preparations and Team Development, Table 3.10). US government work. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
7. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §3.8 (Phase E: Operations and Sustainment) and §3.9 (Phase F: Closeout). US government work. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
8. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11 "Ground Data Systems and Mission Operations", NASA Ames Research Center, 2026 edition. US government work. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
9. ESA, "Liftoff!" (web page on the launch and early orbit phase at ESOC), European Space Agency. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
10. ESA, "Is this the real launch, or is this just fantasy?" (web article on ESOC simulation campaigns), European Space Agency, 2020. [https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy](https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy)
11. IADC, *IADC-02-01 Rev. 4 — IADC Space Debris Mitigation Guidelines*, 2025 (reproduced as UN document A/AC.105/C.1/2025/CRP.9), passivation and post-mission disposal. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
12. FCC, *47 CFR Part 25 — Satellite Communications* (including the five-year post-mission disposal rule adopted in FCC 22-74). US government work. [https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25)
13. Wertz, J. R. & Larson, W. J. (eds.), *Space Mission Analysis and Design*, 3rd ed., Microcosm Press / Kluwer Academic, 1999, Chapter 14 (Mission Operations). Further reading (not open access).
14. Squibb, G. F., Boden, D. G. & Larson, W. J. (eds.), *Cost-Effective Space Mission Operations*, 2nd ed., McGraw-Hill, 2006. Further reading (not open access).
15. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, Chapter 29 (Mission Operations). Further reading (not open access).
