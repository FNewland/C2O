# Chapter 19 — Rehearsing the Mission: An Operations Walk-through of the Design

> **Recommended background.** ECSS-E-ST-70-11C Rev.1 (Space segment operability); ECSS-E-ST-70C (Ground systems and operations, §5.5–§5.6); ECSS-E-ST-70-41C (Telemetry and telecommand packet utilisation, PUS-C); NASA Systems Engineering Handbook, §2.3 and Appendix S (concept of operations) and §3.8–§3.9 (Phases E and F); GSFC-STD-1000 Rev. I, Rule 3.10 (flight operations preparations). Further reading (not open access): the mission-operations chapters of SMAD and *The New SMAD*. This chapter assumes the budgets of Chapters 8–12, the ground segment and operations timeline of Chapter 17 and the modes, FDIR rules and procedure structure of Chapter 18. Control-room practice, the full procedure catalogue and contingency operations are the subject of the companion volume on mission operations; this chapter uses operations only to test the design.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain why concurrent-design teams and space agencies rehearse operations during design, and what an operations walk-through finds that budget analysis does not
2. Prepare a tabletop walk-through of a whole mission: the timeline, the inject script, the roles of the sixteen CDF positions at the table, and the design evidence to bring
3. Structure the walk-through on the operations phases (pre-launch readiness, LEOP, commissioning, nominal operations, contingencies, end of life) with their entry and exit criteria
4. Read an operations card as a statement of what the design must provide: telemetry, commands, interlocks, autonomy and energy
5. Inject anomalies and decide, from the budgets, the mode table and the FDIR rules, whether the design copes
6. Turn the findings into changes to requirements, budgets, FDIR rules and the risk register, and trace them to the next review

---

## 19.1 Why rehearse operations during design

A budget shows that a design closes at one operating point. A mission is a sequence of operating points (separation, the first silent hour, the first pass, a cold eclipse with a full imaging plan, a weekend in safe mode, the last command), and a design that closes on average can still fail at one of them. The cheapest place to find out is at the CDF table, before anything has been built: the team walks through the mission in order, phase by phase, and at every step asks one question, *does the design support this operation?* This chapter shows how to run that walk-through, and runs it for EOSat-3U.

### 19.1.1 Operability is a design property

ECSS-E-ST-70-11C defines *operability* as a set of requirements on the space segment; it places none on the operators. Its general requirements are observability (every function and failure the ground must manage can be seen in telemetry), commandability (every function the ground must control can be commanded, and every command verified), compatibility with the space–ground links, safety and fault tolerance, flexibility, testability and deactivation at end of life (§4.2–§4.8). Its detailed clauses then fix the on-board autonomy the mission needs: levels E1 to E4 for executing operations (from real-time ground control up to goal-oriented re-planning on board, §5.7.3), D1 and D2 for keeping mission data through a ground outage (§5.7.4), and the on-board fault management of §5.7.5. Annex A lists the *mission constants* a project must set, among them the period for which the spacecraft must carry out nominal operations without ground contact, the time for which its safety is ensured, and the no-telecommand timeout that triggers on-board recovery.

Every one of those is a design decision with a mass, power, software and cost consequence, and none of them can be set by analysing one subsystem. They are set by asking what the mission will need on its worst day, and that is a question about operations. The NASA Systems Engineering Handbook makes the same point from the other side: the concept of operations is to be developed early, must cover every significant operational situation including the known off-nominal ones, and serves as a check for missing or conflicting requirements (§2.3; the annotated ConOps outline of Appendix S).

*[Source: ECSS-E-ST-70-11C Rev.1, §4.2–§4.8, §5.7.3–§5.7.5 and Annex A; NASA SEH Rev 2, §2.3, §2.5 and Appendix S]*

### 19.1.2 Operations rehearsal in agency practice

Agencies rehearse operations twice. In the design phases, operations engineers sit in the concurrent-design team: ESA's CDF has a Ground Systems and Operations station, whose engineer works out what is needed to support the spacecraft from the ground, chooses ground stations with the communications engineer, prices the operations with the cost analyst and trades operational complexity against cost with the systems engineer. Late in Phase D, the operations products are validated against the spacecraft: ECSS-E-ST-70C requires that the ground segment and the operations preparation be validated before launch; ESA's control centre runs simulation campaigns in which the flight-control team flies the launch and early-orbit phase against a spacecraft simulator while faults are injected without warning; and the Goddard GOLD Rules ask for end-to-end tests from spacecraft to control centre and for a rehearsal of every planned critical and contingency operation before flight.

The second kind of rehearsal (training the flight team on its procedures) belongs to the companion volume on mission operations. The first kind belongs here. A tabletop walk-through of the mission timeline needs no simulator, can be run as soon as there is a mode table and a set of budgets, and turns the operations questions into design findings while they are still cheap to fix.

*[Source: ESA, "Design Stations 1/2" (CDF disciplines: Ground Systems and Operations); ECSS-E-ST-70C §5.5–§5.6; ESA, "Is this the real launch, or is this just fantasy?", 2020; GSFC-STD-1000 Rev. I, Rule 3.10]*

### 19.1.3 What a walk-through finds

Experience with agency and university missions gives a consistent list (Table 19.1). Only the first two rows are operations findings in the narrow sense; the rest are design findings that the budgets did not reveal because each budget was computed at one operating point.

**Table 19.1** — What an operations walk-through finds, and where it should otherwise have been caught.

| Finding | Typical example | Where it should otherwise have been caught |
|---------|-----------------|--------------------------------------------|
| Unobservable state | A card step whose expected result is a parameter not in any housekeeping report | Telemetry definition (Chapter 18 §18.4.2) |
| Uncommandable or unverifiable action | A recovery that needs a command the dictionary does not have, or a rejection that gives no reason | Command dictionary; ECSS-E-ST-70-11C §5.5 |
| Energy at a transient operating point | The battery between separation and solar-wing deployment; an eclipse with a stuck load | Power budget (Chapter 9) |
| Geometry the budget averaged away | Antenna gain at low elevation; imaging targets inside the station's visibility circle | Link and data budgets (Chapter 11) |
| FDIR gap or wrong threshold | A rule that trips on a normal pass, or no rule for a hazard the FMECA lists | FDIR table (Chapter 18 §18.3.4), FMECA (Chapter 15) |
| Autonomy shorter than the longest gap | A no-uplink timer shorter than an unstaffed weekend | Mission constants (ECSS-E-ST-70-11C Annex A) |
| Staffing and ground-segment optimism | A 72-hour LEOP that needs three trained shifts; a single station | Operations timeline (Chapter 17 §17.4–§17.5) |

---

## 19.2 Preparing the walk-through

### 19.2.1 Timeline and inject script

The walk-through follows the mission timeline in order, because each phase starts from the state the previous one left: pre-launch readiness, launch and LEOP, commissioning, nominal operations, contingencies and end of life (§19.3). Time is compressed: the facilitator announces each jump ("T+45 min: the RF inhibit has expired; no station is in view"), and the team works only the events and the decisions. A first walk-through of a CubeSat takes half a day; a second, after the findings have been worked, takes less.

The facilitator prepares an *inject script* in advance: five to eight anomalies, each placed in the phase where it is hardest (a battery under-voltage during commissioning, before the team has seen a normal eclipse, is a harder problem than the same event in month six). Each inject is written as the observation the team would have (what the telemetry or the station shows) rather than as its cause, together with the design question it is meant to test and the evidence that should answer it (Table 19.13 gives the EOSat-3U script). The script is not shown to the team.

### 19.2.2 Roles at the table

The walk-through is run by the CDF team itself, each engineer playing the operations role closest to the position they hold in design (Table 19.2), plus a facilitator who holds the script, advances time and plays the spacecraft and the outside world. The facilitator should not be a member of the design team: an instructor, a reviewer or an engineer from another study. The operations role names are those of a flight-control team (they recur in the companion volume on mission operations); here they are only hats that tell each engineer which part of the timeline to watch.

**Table 19.2** — Roles at the table: the sixteen CDF positions (Chapter 1 Table 1.4) in the walk-through.

| CDF position | Role at the table | Watches and answers for |
|--------------|-------------------|-------------------------|
| Mission Operations | Flight director (FD) | The sequence of events; GO / NO-GO; whether each card can be executed as written |
| Systems Engineer | Design authority | Budgets kept live through the walk-through; rules on whether each finding is a design change |
| Project Manager | Chair | The clock; the findings log and the risk register; dispositions and owners |
| Mission Analyst | Flight dynamics (FDyn) | Pass times, eclipse times, pass geometry, orbit identification, decay |
| Payload Lead | Payload operator (PAY) | Imaging plan, data generated, store fill |
| Power Engineer | Power (EPS) | Battery state of charge orbit by orbit; loads in each mode; load shedding |
| Thermal Engineer | Thermal (with EPS) | Temperatures at each step; heater set points; limits on charging and operating |
| AOCS Engineer | Attitude (AOCS) | Detumble, Sun acquisition, slews, pointing, wheel momentum |
| Communications Engineer | Spacecraft TT&C | Link margins against elevation; uplink and downlink configuration |
| Ground Segment Engineer | Ground station (GS) | Station availability, scheduling, backup networks |
| Software Engineer | Data handling and FDIR (DH) | Modes, telemetry and command dictionary, FDIR rules, on-board schedule, time |
| Structures Engineer | Mechanisms | Antenna and solar-wing deployment: sequence, loads, verification in telemetry |
| Propulsion Engineer | Disposal (with FDyn); or logger on a mission without propulsion | Disposal strategy; passivation of stored energy |
| Cost Engineer | Cost of each fix | Staffing, extra stations, design changes |
| Compliance Engineer | Licences and rules | RF inhibits, licence conditions, debris mitigation and passivation |
| User Representative | Customer | Effect of each finding on data products and latency |
| *(not a design position)* | Facilitator | The script; simulated time; the spacecraft's responses |

Small teams combine roles, but at any size the flight director is not also the person who answers for a subsystem, and somebody (the logger) records every event, decision and finding as it happens.

### 19.2.3 Evidence to bring

The walk-through relies on the numbers on the table. Every position brings its part of the current design file, at the revision being reviewed, so that each question can be answered with a number rather than an opinion. Table 19.3 lists the evidence for EOSat-3U, with the values this chapter uses.

**Table 19.3** — Evidence on the table for the EOSat-3U walk-through.

| Evidence | Source | Values used in this chapter |
|----------|--------|-----------------------------|
| Mode table (allocations) | Chapter 18 Table 18.1; Chapter 8 Table 8.5 | Safe 4.0 W, Nominal 5.0 W, Imaging 13.5 W, Downlink 10.0 W, Eclipse 4.5 W; Detumble not given |
| Mode table (equipment) | Chapter 12 §12.5.3 | 3.9 / 4.9 / 13.2 / 11.2 / 4.4 W; orbit average 5.97 W against 6.01 W allocated |
| Orbit and eclipse | Chapter 7 §7.7; Chapter 8 §8.4.4 | 500 km SSO; 94.6 min period; 58.8 min sunlight, 35.8 min eclipse |
| Array and battery | Chapter 12 §12.5.2–§12.5.3; Chapter 9 §9.3 | Two 18 W wings (36 W BOL); BP4 43 Wh, 2.75 Wh and 6.4 % depth of discharge per eclipse; FDIR trip at 6.0 V |
| Link budget | Chapter 11 §11.8.1 | S-band 1 W, 6 dBi patch, 7.4 dB margin at 4 Mbit/s at 10° elevation; UHF telecommand on the AX100 |
| Data budget and storage | Chapter 11 §11.9; Chapter 12 §12.3.3 | 720 MB/day generated, 765 MB/day downlinked (6 %); 153 MB per pass; 32 GB OBC store and 128 GB imager store |
| FDIR table | Chapter 18 §18.3.4 | Eight FDIR rules, including the 6.0 V under-voltage trip, the 48 h no-uplink timer and the 6 000 rpm wheel limit |
| Ground segment and timeline | Chapter 17 §17.2.3, §17.4 | One station (52° N in the Chapter 17 example), 3–5 passes/day of ≈ 6 min; LEOP 24/7 for 72 h; wing deployment at T+6 to T+12 h |
| Open items | Chapter 12 §12.5.3 | Downlink power red (−1.2 W); data budget amber (6 %); mass amber (19.3 %) |

### 19.2.4 Running the table and recording findings

At each step the flight director states the operation ("first pass, T+50 min: the station is listening for the beacon"), the positions say what their part of the spacecraft and ground segment is doing, and the design authority asks the question of §19.1: does the design support it? Three answers are possible: yes, with the evidence that shows it; no, which is a finding; or *we do not know* (the evidence is not in the design file), which is also a finding, and often the most useful kind. Injects are read by the facilitator at the planned points; the team responds with the cards and rules it has, and the facilitator plays the spacecraft's response from the budgets.

The logger records each finding in the form of Table 19.4. A finding is a statement about the design, not about the team: "the battery is empty before the wings deploy" is a finding; "the power engineer forgot the stowed case" is not.

**Table 19.4** — The finding record.

| Field | Content |
|-------|---------|
| **ID** | RF-nn, in the order found |
| **Phase / inject** | Where in the timeline it was found |
| **Finding** | What the design does not support, or what the design file does not show |
| **Evidence** | The number, table or rule that shows it |
| **Feeds** | Requirement, budget, FDIR rule, ConOps or risk register (Table 19.15) |
| **Owner and review** | The position that closes it, and the review at which closure is checked |

---

## 19.3 The operations phases in brief

The walk-through needs a skeleton, and the operations phases provide it. Table 19.5 gives them for EOSat-3U in condensed form; each boundary is a review at which the project decides, on evidence, that the mission may go on. The phases correspond to ECSS Phase E (utilisation) and Phase F (disposal) and to NASA Phases E and F (Chapter 1 Table 1.2). Contingency operations are not a phase in the calendar sense: they can begin in any phase, so the walk-through places its injects across all of them.

**Table 19.5** — Operations phases of EOSat-3U.

| Phase | Objectives | Entry and exit | Duration | Review at exit |
| --- | --- | --- | --- | --- |
| **Pre-launch readiness** | Operations products complete and validated; team trained; ground segment accepted | **In:** Flight procedures drafted; mission database and ground segment delivered<br>**Out:** Procedures validated against the spacecraft or a representative model; team certified | 6–12 months before launch | ORR, then FRR and LRR |
| **Launch and LEOP** | Contact; survival confirmed; stable, power-positive, Sun-pointing; orbit known | **In:** Separation (T+0)<br>**Out:** Two-way link at operational rate; Sun-pointing with low rates; positive energy over three orbits; orbit determined | 0–72 h, 24/7 | First post-launch status review |
| **Commissioning** | Every unit checked out; sensors calibrated; FDIR enabled; payload performance measured | **In:** LEOP exit<br>**Out:** All units commissioned; payload measured against Chapter 5 §5.6.1; FDIR enabled | 1–4 weeks, two shifts | Commissioning result review (CRR; NASA PLAR) |
| **Nominal operations** | Mission data at the planned rate and cost | **In:** CRR passed<br>**Out:** End of planned mission or end-of-mission decision | 3 years, one shift or automated passes | End-of-life review (ELR) |
| **Contingency operations** | Keep the spacecraft safe; diagnose; recover | **In:** An anomaly, in any phase<br>**Out:** Spacecraft back in its previous state or an accepted degraded state | Hours to weeks; on call | Anomaly review board where needed |
| **End of life and disposal** | Passivate; end emissions; leave the orbit to decay | **In:** ELR passed<br>**Out:** Passivated, silent, authorities notified | 1–4 weeks | Mission close-out review |

*[Source: ECSS-M-ST-10C Rev.1 §4.4 (Phases E and F and their reviews); NASA SEH Rev 2 §3.8–§3.9; ESA, "Liftoff!" (an agency LEOP lasts three to fourteen days, staffed around the clock); Chapter 17 §17.4 for the CubeSat durations and staffing]*

---

## 19.4 Key operations cards: what the design must support

An operations card is the page an operator follows under time pressure. Read by a designer, it is something else: a list of what the spacecraft must make observable, commandable and safe for the card to work. This section gives four cards for EOSat-3U, chosen because each tests a different part of the design: the link and the beacon (LEOP-01), the attitude chain and the energy balance in the first hours (LEOP-04), the power subsystem and its load-shedding order (CTG-01), and the FDIR log and the safe-mode exit (CTG-12). Each card is followed by the design provisions it depends on. Chapter 18 Table 18.2 gives a fifth, the imaging card NOM-02. Cards named on these pages but not printed (for example NOM-01, CTG-05, CTG-18, EMG-02) belong to the full procedure catalogue of the companion volume on mission operations.

### 19.4.1 Card format

Every card has a header table with the fields of Table 19.6 and a step table with four columns: step, action, telecommand, and verification with the action to take if the verification fails. The fields implement the procedure structure of Chapter 18 §18.4.2 and the preconditions, main, watchdog and confirmation bodies of an ECSS-E-ST-70-32C procedure. Telecommands are named by their Packet Utilisation Standard service and subtype (ECSS-E-ST-70-41C): TC[3,27] one-shot housekeeping report and TM[3,25] the report; TM[1,1], TM[1,2], TM[1,7] and TM[1,8] acceptance and completion success and failure; TC[8,1] perform a function (mode changes, unit power); TC[11,1] and TC[11,4] enable the schedule and insert activities; TC[12,2] and TC[19,5] disable a monitoring or event-action definition; TC[15,9] retrieve stored data by time range; TC[17,1] the are-you-alive test; TC[20,1] and TC[20,3] report and set parameters. EOSat-3U carries them in CCSDS space packets on the UHF uplink of its AX100 radio (Chapter 12 §12.5.2; Chapter 17 §17.3). The numeric limits on the four cards of this section are illustrative EOSat-3U values derived from the budgets of this book and are not flight values: a flight card takes its limits from the qualified equipment data and the mission database.

**Table 19.6** — Fields of an operations card.

| Field | Content | ECSS-E-ST-70-32C counterpart |
|-------|---------|------------------------------|
| **Card** | Identifier and title | Procedure identification |
| **Phase / category** | Operations phase; nominal, contingency or emergency (Chapter 18 §18.4.1) | — |
| **Positions** | Lead position, who sends the commands; supporting positions; who gives GO | — |
| **Objective** | What the card achieves, in one sentence | Goal |
| **Preconditions** | The state verified before step 1; for a contingency card, the trigger | Preconditions body |
| **Required telemetry** | Parameters watched throughout, with expected values or limits | Parameters of the watchdog body |
| **Abort / no-go** | Conditions that stop the card, and what to do then | Watchdog body |
| **End state / next card** | The verified state at the end, and the card that follows | Confirmation body |
| **Steps** | Action, telecommand, verification and the action if it is not seen | Main body |

The rules that make a card usable are also design requirements. Every commanded step has a verification visible in telemetry before the next step: the spacecraft must report it. Every verification has a response if it fails: the spacecraft must say why. And the end state of one card is the precondition of the next: the mode logic must have no gaps.

### 19.4.2 First acquisition of signal (LEOP-01)

LEOP-01 (Table 19.7) is the first card of the mission. It changes nothing on board; it proves that the team can hear the spacecraft and be heard by it, and reads the first housekeeping before anything is commanded.

**Table 19.7** — Card LEOP-01, "First acquisition of signal and first command", for EOSat-3U.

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
| 6 | Record AOS time, Doppler curve and signal strength for FDyn | — | Data passed to FDyn for orbit determination and object identification |
| 7 | FD declares first acquisition complete | — | Logged; GO for LEOP-02 on this or the next pass |

**What the design must provide.** A beacon that carries, in one frame, every parameter in the required-telemetry row, at a published format that volunteer stations can decode; a UHF receiver that is on from separation and needs no command to listen; an antenna-deployed flag that reads the deployment switch rather than the command; a reboot counter; and an on-board sequence that deploys the antenna at T+30 min and starts the beacon at T+45 min without the ground. Every item is a line in the telemetry definition or the flight software requirements, and every one must exist before LEOP-01 can be written.

### 19.4.3 Detumble and Sun acquisition (LEOP-04)

LEOP-04 (Table 19.8) observes an on-board sequence rather than commanding one: the ADCS computer runs B-dot detumbling on the magnetometer and magnetorquers from separation, then hands over to magnetic Sun-pointing on the sun sensors. Its value lies in its abort criteria, and in what it reveals about the attitude chain.

**Table 19.8** — Card LEOP-04, "Detumble and Sun acquisition", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | LEOP-04 — Detumble and Sun acquisition |
| **Phase / category** | LEOP — nominal (observation of an autonomous sequence) |
| **Positions** | Lead: AOCS. Support: EPS (array current, state of charge), FDyn (predicted field and Sun vector), DH, LOG. GO: FD |
| **Objective** | Confirm that the autonomous detumble has reduced the body rates below the detumble threshold and that the spacecraft has acquired the Sun on magnetic control, with the array generating |
| **Preconditions (GO)** | LEOP-01 to LEOP-03 complete (two-way link; both wings deployed and generating); AOCS mode = DETUMBLE since separation; magnetometer and ADCS-computer housekeeping valid; FDyn prediction of the geomagnetic field magnitude along the orbit (IGRF) available |
| **Required telemetry** | Body rates and their trend; magnetometer field vector and magnitude; magnetorquer drive levels; sun-sensor Sun vector; AOCS mode; array current; bus voltage and state of charge |
| **Abort / no-go** | Rates not falling after two orbits, or rising: suspect a polarity or gain error — FD GO to switch the magnetorquers off (TC[8,1]) and convene an AOCS review (EMG-04). State of charge < 30 %: CTG-01. Field magnitude inconsistent with the IGRF prediction by more than about 10 %: suspect the magnetometer; see step 2 |
| **End state / next card** | AOCS mode = SUN-POINTING (coarse, magnetic); body rates below threshold; array current consistent with Sun-pointing; energy balance positive over one orbit — next card LEOP-05 (time correlation) |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Read the AOCS housekeeping and the rate history since separation | TC[3,27] one-shot AOCS report; TC[15,9] retrieve stored housekeeping | Mode = DETUMBLE; rates decreasing orbit on orbit. If rising: abort |
| 2 | Compare the measured field magnitude with the IGRF prediction along the orbit | — | Agreement within about 10 %. If not: select the ADCS computer's internal magnetometer as backup (TC[20,3]), FD GO |
| 3 | Check magnetorquer drive against the field rate (B-dot) | — | Drive opposes the measured field change on each axis. If not: abort (polarity) |
| 4 | Wait for the automatic transition when the rates fall below the threshold | — | Mode → SUN-ACQUISITION → SUN-POINTING; sun-sensor Sun vector converging on the array normal |
| 5 | Verify generation in Sun-pointing | — | Array current rising towards the predicted Sun-pointing value; state of charge rising in sunlight |
| 6 | If the rates are below threshold but no transition has occurred after one orbit | TC[8,1] AOCS mode SUN-POINTING | Mode = SUN-POINTING. If rejected: CTG-20 |
| 7 | Verify the energy balance over one full orbit, including the eclipse | — | End-of-eclipse state of charge higher than on the previous orbit |
| 8 | Record the detumble time and the rate history for AOCS commissioning | — | Logged; GO for LEOP-05 |

**What the design must provide.** A magnetometer and a computer that can run B-dot and magnetic Sun-pointing without the star tracker, the wheels or the main computer, which on EOSat-3U are the MM200 and the A3200 (Chapter 12 §12.5.2); a backup field measurement, which the A3200's internal magnetometer provides at lower quality; a mode path from Detumble to coarse Sun-pointing that does not need units which are not yet commissioned (finding RF-06); telemetry of rates, field, drive and Sun vector; and an energy budget for the detumble period itself (finding RF-04).

### 19.4.4 Battery under-voltage (CTG-01)

CTG-01 (Table 19.9) sheds loads in a fixed priority order, from the largest and least essential to the smallest and most essential; the order and the powers come from the mode table of Chapter 12 §12.5.3. The on-board under-voltage trip (Chapter 18 §18.3.4) does the same autonomously at 6.0 V; the card is what the ground does when it sees the trend first, or after the trip.

**Table 19.9** — Card CTG-01, "Battery under-voltage load shed", for EOSat-3U.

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
| 8 | Diagnose before recovering: array current trend against attitude history; unexpected load; battery temperature; eclipse season (Chapter 7 §7.1.2) | TC[3,27] as needed | Cause identified, or candidates ranked with evidence |
| 9 | Hand over to the recovery card | — | GO for CTG-12 when the state of charge is > 60 % and the cause is known |

**What the design must provide.** Individually switchable lines for the payload, the transmitter and the star tracker, each with its current in telemetry; a low-power state of the OBC; a Safe mode whose load (3.9 W against a 4.0 W allocation) is below the worst-case generation in the Safe attitude; heater set points that can be changed by parameter; an event store that survives the trip; and a state-of-charge estimate as well as a bus voltage, because a 43 Wh pack falls slowly and a voltage threshold sees the problem late (finding RF-13).

### 19.4.5 Safe-mode recovery (CTG-12)

Every autonomous Safe entry ends with CTG-12 (Table 19.10), and so do CTG-01 and the total-power-failure card. Its preconditions are the diagnosis, because a spacecraft that leaves Safe before the cause is known tends to go back into it (Chapter 18 §18.4.3).

**Table 19.10** — Card CTG-12, "Unexpected safe-mode entry and safe-mode recovery", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | CTG-12 — Unexpected safe-mode entry and safe-mode recovery |
| **Phase / category** | Any phase — contingency (severity Orange) |
| **Positions** | Lead: DH (FDIR log), then the owner of the cause. Support: EPS, AOCS, LOG. GO: FD |
| **Objective** | Find out why the spacecraft entered Safe, clear or inhibit the cause, and return it to Nominal by ground command |
| **Preconditions (trigger)** | Mode = SAFE without a ground command; for the exit part (step 6), all of: cause identified; cause cleared or inhibited; state of charge > 80 %; a following pass available to verify |
| **Required telemetry** | Mode; reboot counter; FDIR log and event reports; bus voltage and state of charge; body rates; temperatures; EDAC counts |
| **Abort / no-go** | Safe not stable (state of charge falling in sunlight, rates rising): emergency cards EMG-01 or EMG-02. A second Safe entry after recovery: stop, return to step 2 with the new evidence |
| **End state / next card** | Mode = Nominal; schedule re-enabled; anomaly report open until close-out — next card NOM-01 at the next pass |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirm Safe is stable | TC[3,27] one-shot report | Power-positive; Sun-pointing; rates low; temperatures in range. If not: abort |
| 2 | Retrieve the FDIR log and event history | TC[15,9] retrieve event store (TC[6,5] dump if the store is unreadable) | Triggering event(s) identified |
| 3 | Correlate the trigger with orbit position (South Atlantic Anomaly, Chapter 7 §7.6.2), eclipse transitions, the commands sent before entry, reboot and EDAC counts | — | Hypothesis consistent with all the evidence |
| 4 | Clear the cause, or inhibit the rule if it is a false trip (FD authority) | TC[12,2] or TC[19,5] if inhibiting | Inhibit status read back; reason logged |
| 5 | Check the exit preconditions | — | All met. If not: wait (charge) or return to step 2 |
| 6 | Command the exit from Safe | TC[8,1] mode NOMINAL | Mode = NOMINAL; AOCS coarse → fine; load ≈ 5 W |
| 7 | Re-enable the schedule and re-upload the plan if it was cleared | TC[11,1]; TC[11,4] | Schedule enabled; next activities listed |
| 8 | Monitor for recurrence over the next orbits (several South Atlantic Anomaly passes if relevant) | — | No recurrence; anomaly report updated |

**What the design must provide.** An FDIR log in non-volatile memory that records the trigger, the time and the actions of every autonomous response (Chapter 18 §18.3.5); a reboot counter and EDAC counters; monitoring and event-action definitions that can be inhibited one at a time from the ground; a Safe mode that can be held for longer than the longest gap between staffed passes (finding RF-12); and a schedule that survives Safe or can be re-loaded in one pass.

---

## 19.5 Walking the timeline: pre-launch to nominal operations

The walk-through of EOSat-3U is given here step by step, with the numbers the positions put on the table. The findings it produces are numbered RF-01 to RF-20 and collected in Table 19.14.

### 19.5.1 Pre-launch readiness

The walk starts with the products the operations team needs before launch and asks whether the design file can supply them. The first gaps appear before the spacecraft has left the ground. The mode table has no power for Detumble (Chapter 18 Table 18.1 gives "—, magnetorquers only"), although Detumble runs from separation until the Sun is acquired; its equipment set is that of Safe (computer, EPS, sun sensors, magnetometer, ADCS computer, magnetorquers at full drive, UHF receiver and heaters), so it draws about 3.9 W (RF-01). The link budget of Chapter 11 covers the S-band downlink but there is no UHF budget for EOSat-3U's telecommand uplink and beacon, although LEOP-01 depends on both (RF-02). And a 72-hour LEOP at 24/7 needs three shifts; with the three-person allocation of a small team that is nine trained people for three days, against an operations line costed at about 0.5 FTE (Chapter 17 §17.5), so LEOP staffing must be borrowed from the design team and trained before the ORR (RF-03).

### 19.5.2 Launch and LEOP

**Separation to first contact.** The CubeSat Design Specification and the launch provider fix the first hour: no deployment for 30 minutes and no transmission for 45 (Chapter 17 §17.4.3). The facilitator then asks the Power Engineer how the battery fares until the wings are deployed. The equipment list gives no generation with the HaWK wings stowed, so the walk-through assumes none until the supplier says otherwise. Table 19.11 shows the consequence of the Chapter 17 timeline, which deploys the wings at T+6 to T+12 h.

**Table 19.11** — Battery energy from separation to solar-wing deployment at the Detumble load (≈ 3.9 W, from a full pack, 0.95 discharge efficiency, no generation while stowed).

| Wings deployed at | Energy drawn (Wh) | Depth of discharge, BP4 43 Wh | Depth of discharge, 22 Wh two-cell pack |
|-------------------|-------------------|-------------------------------|------------------------------------------|
| T+1 h | 4.1 | 10 % | 19 % |
| T+3 h | 12.3 | 29 % | 56 % |
| T+6 h | 24.6 | 57 % | empty at T+5.4 h |
| T+12 h | 49.3 | empty at T+10.5 h | empty |

The selected 43 Wh pack survives a T+6 h deployment at more than half depth of discharge; a T+12 h deployment, which the Chapter 17 timeline allows, empties it. The 22 Wh two-cell pack that Chapter 12 §12.5.3 lists as a mass reserve does not survive even T+6 h. The design must therefore deploy the wings by the on-board sequence early (once the rates allow and no later than about T+3 h), or the stowed generation must be shown (RF-04). That is a requirement on the deployment sequence, an input to the Structures Engineer on deployment loads at the residual rate, and an argument in the mass trade (§19.8.1).

**The first pass.** From a station at 52° N, a Sun-synchronous spacecraft is seen on three to five orbits a day (Chapter 17 §17.2.3), and those orbits fall in two groups about twelve hours apart, around the morning and evening crossings of the station's latitude. Depending on where separation falls, the first pass may come before T+45 min, when the beacon is still off (LEOP-01 plans for it), or not for many hours. Everything that keeps the spacecraft alive until then (detumble, wing deployment, Sun acquisition, the under-voltage trip) must therefore be autonomous, and the LEOP plan should book passes on other stations and a volunteer network for the first 48 hours so that the first beacon is heard as early as possible (RF-05).

**Detumble and Sun acquisition.** The AOCS Engineer estimates the detumble from a tip-off rate of 10°/s: $H = I\omega = 0.035 \times 0.175 \approx 6.1 \times 10^{-3}$ N m s; with 0.2 A m² rods in a field of about 30 µT, of which B-dot uses on average perhaps a third, the effective torque is about 2 µN m and the rates are removed in about an hour, within one or two orbits. The design file contains no such estimate, and should (RF-06). The walk-through also finds a gap in the mode logic: Chapter 18 Figure 18.1 hands over from Detumble to Nominal, but Nominal points with the star tracker and the wheels, neither of which is commissioned in LEOP. The LEOP path must be Detumble → coarse magnetic Sun-pointing (the Safe attitude law on the A3200) → Nominal only after the star tracker and wheels have been checked out in commissioning, which is how card LEOP-04 is written (RF-06).

### 19.5.3 Commissioning

Commissioning follows the order of its dependencies: power and thermal first, then data handling and communications, then the AOCS (sensors before actuators, calibration before fine pointing), then FDIR, whose thresholds need calibrated telemetry, and the payload last. At the thermal step the Thermal Engineer reads Chapter 9 §9.4.11: the battery is predicted to reach −8 °C in the worst eclipse, and the recommended survival heater has its thermostat at −5 °C. But a Li-ion cell must not be charged below 0 °C (Chapter 9 §9.3), and at eclipse exit the array starts charging at once. Either the battery heater's set point is raised above 0 °C, which costs eclipse energy that the battery budget must carry, or the EPS must inhibit charging below 0 °C and the FDIR must have a rule for it (RF-07). The finding is a design one, and it constrains one of the options for the downlink-power item (§19.5.4).

At the TT&C step, card COM-04 would characterise the S-band margin across elevations in flight. The walk-through does it on paper and finds RF-08, described with the nominal day below. At the FDIR step (card COM-08 in the full catalogue), the Level 2–3 thresholds are set from commissioning telemetry; the walk-through asks which thresholds come from allocations and which from equipment values, and finds the conflict of RF-10.

### 19.5.4 Nominal operations

The daily cycle of EOSat-3U is: plan the next day's imaging and passes; check the plan against power, data and thermal constraints; upload it as time-tagged commands on a pass; let the spacecraft slew in Nominal, image for about a minute per window (card NOM-02, Chapter 18 Table 18.2) and return to Nominal; and downlink on the next passes. Four imaging windows a day generate 720 MB (180 MB each, Chapter 11 §11.9); a six-minute pass at 4 Mbit/s carries $4 \times 10^6 \times 360 \times 0.85/8 = 153$ MB; five passes carry 765 MB.

**Power.** The orbit-average demand, 5.97 W against 6.01 W allocated, is covered by the array with 37 % margin (Chapter 12 §12.5.3), and an eclipse costs 2.75 Wh, 6.4 % of the pack. Two checks fail. The first is the open downlink item: the spacecraft draws ≈ 11.2 W in Downlink against a 10.0 W allocation. Its energy cost is trivial (a six-minute pass in eclipse takes ≈ 0.1 Wh more than the allocation promised), but the walk-through shows three operational consequences. Card NOM-03's verification "bus load ≈ 10 W", written from the allocation, fails on every pass; any load or over-current monitor set from the allocation trips on every pass; and the option of inhibiting heaters during the pass conflicts with RF-07 when the pass falls in eclipse, which is when the battery is coldest (RF-10). The second is wheel desaturation: it runs in Nominal, but the Nominal allocation does not count the magnetorquers, which add up to 1.47 W while they drive (6.4 W against 5.0 W). Desaturation should be scheduled in sunlight, away from passes and imaging, and either counted in the allocation or limited in duty (RF-11).

**Link and pass geometry.** The operating rules of Chapter 12 §12.5.3 say there are no slews during a pass, because the 6 dBi patch is wide enough for nadir pointing. The link budget of Chapter 11 §11.8.1, however, allows only 1 dB of pointing loss for a 5° mispoint; it assumes the patch faces the station. With the spacecraft nadir-pointing, a station at 10° elevation is 66° off the patch boresight. Table 19.12 applies a common parabolic approximation of the main lobe, $L(\theta) \approx 12\,(\theta/\theta_{3\text{dB}})^2$ dB with $\theta_{3\text{dB}} = 80°$, to the Chapter 11 budget, replacing its 1 dB pointing allowance and adding the range gain at each elevation.

**Table 19.12** — S-band downlink margin at 4 Mbit/s against elevation for a nadir-pointing 6 dBi patch (approximate pattern; Chapter 11 §11.8.1 budget otherwise unchanged).

| Elevation | Slant range (km) | Angle off boresight | Pattern loss (dB) | Margin (dB) |
|-----------|------------------|---------------------|-------------------|-------------|
| 10° | 1695 | 66.0° | 8.2 | 0.2 |
| 15° | 1408 | 63.6° | 7.6 | 2.4 |
| 20° | 1193 | 60.6° | 6.9 | 4.6 |
| 30° | 910 | 53.4° | 5.4 | 8.5 |
| 50° | 637 | 36.6° | 2.5 | 14.4 |
| 90° | 500 | 0° | 0 | 19.0 |

The 3 dB requirement is met only above about 16° elevation; on an overhead pass that is about 5.8 min of usable contact instead of 7.4 min above 10°, and lower passes lose proportionally more. The numbers are approximate, and the vendor's measured pattern is needed, but the finding stands: the link budget and the operating rules assume different attitudes (RF-08). The options are to track the station with the wheels during the pass (which revisits the no-slew rule and the Downlink power), to raise the station mask to the elevation where the margin is 3 dB and re-run the data budget, to step the data rate down at low elevation, or to choose an antenna with a broader pattern.

**Data.** The data budget closes with 6 % margin (Chapter 11 §11.9), the amber open item. The walk-through shows how thin it is. It assumes five usable passes a day, the top of the three to five that Chapter 17 §17.2.3 gives for a station at 52° N; with four passes the capacity is 612 MB/day, 15 % short. It assumes six-minute passes; if RF-08 shortens the average usable pass to 4.5 min, five passes carry 574 MB/day. And it assumes that imaging never takes pass time; but targets in Canada lie inside the station's visibility circle, and since Imaging and Downlink are exclusive (Chapter 12 §12.5.3), one target a day imaged during a pass costs about 90 s of downlink, 38 MB, leaving 727 MB/day against 720 MB (1 %) (RF-09). The amber item is amber only at the most favourable operating point; at a realistic one it is red. The walk-through cannot decide between the options of Chapter 12 §12.5.3 (a second or higher-latitude station, where six passes give 918 MB/day; a DVB-S2/LDPC transmitter; stronger compression or cloud rejection; a ConOps cap on imaging), but it adds a criterion: the chosen option must close at four passes and with the pass durations of the corrected link budget.

**Autonomy.** Routine passes are automated and staffed eight hours a day, five days a week. From Friday 17:00 to Monday 09:00 the spacecraft is unattended for 64 hours. That is longer than the 48 h no-uplink timer of Chapter 18 §18.3.4, so unless an automated pass uplinks a command over the weekend, the timer resets the radio every weekend; it is also longer than a one-day on-board schedule. The storage sizing of Chapter 12 §12.3.3 already assumes a three-day outage. The mission constants of ECSS-E-ST-70-11C Annex A should be set together: a no-telecommand timeout longer than the longest planned gap (at least 72 h), an on-board schedule that holds at least 72 h of activities, and a Safe mode that can be held for longer than that (RF-12).

---

## 19.6 Contingencies: injecting anomalies

### 19.6.1 The inject script

Table 19.13 is the facilitator's script for EOSat-3U. Each inject is read as an observation, at the point of the timeline shown; the team responds with the cards and FDIR rules it has, and the facilitator plays the spacecraft from the budgets. The purpose is to find out whether the design gives the team what it needs: telemetry that shows the cause, commands that can act on it, autonomy that holds until the next pass, and energy that lasts. Training the team's anomaly handling is the subject of the companion volume on mission operations.

**Table 19.13** — Inject script for the EOSat-3U walk-through.

| Inject | When | What the facilitator says | Design question | Evidence |
|--------|------|---------------------------|-----------------|----------|
| Battery under-voltage in eclipse | Commissioning, first week | "Mid-eclipse: bus 6.2 V, state of charge 18 %, battery 5 °C" | Can a 43 Wh pack reach this, and what detects it first? | Mode table; battery; FDIR rules |
| Missed first pass | LEOP, T+50 min | "AOS: no carrier" | Is a silent pass expected, and what keeps the spacecraft safe until the next? | LEOP timeline; pass predictions; on-board sequence |
| Reaction-wheel failure | Nominal, month 4 | "Wheel 3 current at maximum, speed falling, pointing error growing" | Can the mission continue, and on what? | Wheel count; pointing budget |
| Unexpected safe-mode entry | Nominal, Friday 18:00 | "Beacon shows SAFE; reboot counter +3 in 10 min" | Does Safe hold until Monday? Can the cause be found? | Safe load; FDIR log; autonomy constants |
| Imager left on | Nominal | "Payload ON for a full orbit after a schedule error; payload temperature rising" | Does anything stop it before damage? | FDIR table; thermal case |
| Mass memory full | Nominal, after a station outage | "Payload operator: store at 97 %" | Can the store fill, and what fills first? | Storage sizing; data budget |
| Command rejected | Recovery from Safe | "Safe-exit command: counter incremented, mode unchanged, TM[1,8]" | Does the spacecraft say why? | Command dictionary; interlocks |
| Ground-station outage | Nominal | "Station antenna drive failed; repair in 5 days" | Who else can command and receive the spacecraft? | Ground segment; protocol; data budget |

### 19.6.2 Power, attitude and safe-mode injects

**Battery under-voltage in eclipse.** The Power Engineer's first answer is that the inject is hard to reach: with a 43 Wh pack an eclipse costs 6.4 %, and even the worst single-orbit fault the team can think of (the imager left on through an eclipse) takes $13.5 \times 0.597/0.95 = 8.5$ Wh, 20 %. An 18 % state of charge can therefore only come from a power-negative trend over many orbits (a string loss, a heater stuck on, an attitude that starves the array, a cold battery delivering less capacity), and that trend is the finding. The FDIR table has only the 6.0 V trip, which sees the end of such a trend rather than its beginning; a Level 2 rule on the end-of-eclipse state of charge falling over three successive orbits would catch it days earlier (RF-13). The inject also bears on the mass trade: with the 22 Wh reserve pack the same stuck-imager eclipse takes 39 %, which is survivable but no longer a non-event.

**Reaction-wheel failure.** EOSat-3U carries four wheels so that it can lose one and keep fine pointing on the other three (Chapter 10 §10.3.2; card CTG-10 in the full catalogue). The inject is survivable as designed: the wheel is switched off, the three-wheel configuration is selected by parameter, the remaining wheels are desaturated and imaging resumes. With the three-wheel mass reserve of Chapter 12 §12.5.3, the same inject ends fine pointing and therefore the imaging mission; the walk-through rejects that reserve unless the project accepts a single-fault mission loss (RF-14).

**Unexpected safe-mode entry before a weekend.** Safe draws 3.9 W against a 4.0 W allocation (the thinnest margin of any mode), and an eclipse in Safe takes 2.5 Wh, 5.7 % of the pack; Sun-pointing on magnetic control is power-positive, so Safe holds through the weekend (Chapter 18 Problem 3 asks whether it also holds while tumbling). The recovery, CTG-12, depends on an FDIR log that survives the three reboots and can be retrieved in one pass. The finding is that the safe-mode margin should be tracked as a technical performance measure, since any added Safe load erases it, and that the 48 h timer will also fire during the weekend (RF-12, RF-15).

**Imager left on.** The imager draws 7.0 W; left on for a full orbit after a schedule error it adds about 11 Wh and heats the payload far beyond the one-minute duty that the thermal case assumed; the single-node hot case of Chapter 9 §9.4.11 already reaches +96 °C, a screening value that calls for a multi-node model. The FDIR table of Chapter 18 §18.3.4 has an over-temperature rule for the battery but none for the payload. A rule that switches the payload off on its own temperature, or after a maximum on-time, is cheap and removes the hazard (RF-16).

### 19.6.3 Link, data and command injects

**Missed first pass.** The inject has two answers, and the team must find both. If the pass started before T+45 min, silence is expected and LEOP-01 already says so. If it started after T+45 min, the team rules out the ground first (pointing, frequency, Doppler, element set, receive chain) and then waits for the next pass, which may be hours away (§19.5.2). Either way, the design question is what protects the spacecraft in the meantime, and the answer is entirely autonomous: the deployment sequence, detumble, Sun acquisition and the under-voltage trip. The walk-through confirms RF-04 and RF-05.

**Mass memory full.** The Payload Lead's answer is that the store cannot fill: the requirement is 4.3 GB (Chapter 12 §12.3.3), the OBC holds 32 GB and the imager 128 GB, and at 720 MB/day it would take about 44 days without any downlink to fill the OBC store. The inject therefore turns into a different question: *what happens to the data while it waits?* After a three-day outage the backlog takes 48 days to clear at the 6 % margin, so imagery reaches the user weeks late; and a full store, if it ever happens, must have a defined policy (stop imaging, or overwrite the oldest data) rather than an undefined one (RF-17). The binding constraint is the amber data budget; the storage is ample.

**Command rejected.** The safe-exit command is rejected at completion. The card (CTG-20 in the full catalogue) classifies the rejection (not received, rejected at acceptance, or failed in execution) and then needs the reason: a state-of-charge interlock, an FDIR inhibit still active, a wrong mode. If the TM[1,8] failure report does not say which interlock refused the command, the team cannot recover without guessing. ECSS-E-ST-70-11C §5.5.4 requires telecommand verification, failures included, to be complete and unambiguous; for that, each interlock in the flight software must have its own failure code in the command dictionary (RF-18).

**Ground-station outage.** With one station, an outage stops both commanding and data. EOSat-3U uses CCSDS framing (Chapter 17 §17.3), so any compliant station can support it, but only if a contract or agreement exists before the outage; commercial ground-segment-as-a-service networks sell such passes by the minute (NASA SST-SoA, Chapter 11, §11.4.2). A five-day outage adds 3.6 GB of backlog, which takes 80 days to clear at the nominal margin. The finding, a backup network agreed before launch, coincides with one of the options for the amber data budget and is therefore the walk-through's preferred option (RF-19).

---

## 19.7 End of life and disposal

EOSat-3U has no propulsion, so disposal is natural decay: at 500 km its post-mission lifetime is about five years (Chapter 3, Problem 6), close to the five-year limits of the FCC and, for Canadian-licensed satellites in LEO, of ISED (SMSE-009-26, Decision D10), which makes the predicted decay a compliance item for the end-of-life review with the solar activity of the day (Chapter 3 §3.6). The walk-through then follows the passivation sequence: payload off and schedule disabled; FDIR responses that could switch loads back on disabled; wheels spun down; S-band transmitter inhibited; battery charging disabled and the battery discharged as far as the EPS allows; final housekeeping archived; and the UHF transmitter disabled last, because nothing can be verified after it. Can the P31u and the BP4 disconnect the battery permanently? The design file does not say; many COTS CubeSat power systems cannot, and if so the residual stored-energy risk must be stated in the debris-mitigation plan now rather than discovered at end of life. And does every transmitter have a permanent, ground-commanded inhibit, as the radio licence requires (Chapter 2 §2.7)? Both are entered as RF-20.

---

## 19.8 From findings to design changes

### 19.8.1 The EOSat-3U findings

Table 19.14 collects the findings of the walk-through. "Feeds" uses the destinations of Table 19.15: Req (requirement), Bud (budget), FDIR (FDIR rule), ConOps, Risk (risk register).

**Table 19.14** — Findings of the EOSat-3U operations walk-through.

| ID | Phase / inject | Finding | Evidence | Feeds | Owner |
|----|----------------|---------|----------|-------|-------|
| RF-01 | Pre-launch | No Detumble power in the mode table; ≈ 3.9 W (Safe equipment set) | Chapter 18 Table 18.1 | Bud | Power |
| RF-02 | Pre-launch | No UHF uplink and beacon budget for EOSat-3U | Chapter 11 covers S-band only | Bud, Req | Comms |
| RF-03 | Pre-launch | LEOP needs about nine trained people for 72 h; operations costed at ≈ 0.5 FTE | Chapter 17 §17.4–§17.5 | ConOps, Risk | Mission Ops, PM |
| RF-04 | LEOP | Battery reaches 57 % depth of discharge if the wings deploy at T+6 h and is empty before T+12 h; a 22 Wh pack is empty at T+5.4 h | Table 19.11 | Req, Bud, Risk | Power, Structures |
| RF-05 | LEOP / missed first pass | First contact may be hours after separation; everything until then must be autonomous; extra stations needed for LEOP | Chapter 17 §17.2.3 | ConOps, Req | Ground, Mission Ops |
| RF-06 | LEOP | No detumble-time estimate; mode logic hands Detumble to Nominal, which needs uncommissioned units | Chapter 18 Figure 18.1 | Req, FDIR | AOCS, Software |
| RF-07 | Commissioning | Battery survival thermostat (−5 °C) below the 0 °C charge limit; charging starts cold at eclipse exit | Chapter 9 §9.3, §9.4.11 | Req, FDIR, Bud | Thermal, Power |
| RF-08 | Nominal | Link budget assumes the patch faces the station; nadir pointing gives ≈ 0 dB at 10°, 3 dB only above ≈ 16° | Table 19.12 | Bud, Req | Comms |
| RF-09 | Nominal | Data budget closes only at five passes of 6 min with no imaging during passes; 612 MB/day at four passes, 727 MB/day with one target per day inside a pass | Chapter 11 §11.9; Chapter 17 §17.2.3 | Bud, Risk | Comms, Payload, Mission Analyst |
| RF-10 | Nominal | Downlink at 11.2 W fails the card verification and any monitor set from the 10 W allocation; heater inhibit conflicts with RF-07 in eclipse | Chapter 12 §12.5.3 | Bud, FDIR | Systems, Power, Thermal |
| RF-11 | Nominal | Desaturation adds up to 1.47 W in Nominal, not in the allocation | Chapter 12 §12.5.2 | Bud, ConOps | AOCS, Power |
| RF-12 | Nominal / safe mode | 48 h no-uplink timer shorter than the 64 h weekend and the 72 h outage of the storage sizing; schedule horizon not set | Chapter 18 §18.3.4; Chapter 12 §12.3.3 | FDIR, Req | Software, Mission Ops |
| RF-13 | Under-voltage | Only a 6.0 V trip; no state-of-charge trend rule; a 43 Wh pack makes under-voltage a multi-orbit trend | Chapter 18 §18.3.4 | FDIR | Power, Software |
| RF-14 | Wheel failure | Survivable on four wheels; the three-wheel mass reserve would end the imaging mission | Chapter 10 §10.3.2 | Risk | AOCS, Systems |
| RF-15 | Safe mode | Safe margin 0.1 W; FDIR log must survive reboots and be retrievable in one pass | Chapter 12 §12.5.3 | Bud, Req | Power, Software |
| RF-16 | Imager left on | No payload over-temperature or maximum on-time rule | Chapter 18 §18.3.4 | FDIR | Thermal, Software |
| RF-17 | Mass memory | Store cannot fill (4.3 GB needed, 32 + 128 GB fitted); latency of 48 days after an outage; no full-store policy | Chapter 12 §12.3.3 | Req, ConOps | Payload, User Rep |
| RF-18 | Command rejected | Failure reports must name the interlock | ECSS-E-ST-70-11C §5.5.4 | Req | Software |
| RF-19 | Station outage | Single station is a single point of failure for commanding and data | Chapter 17 §17.5 | Risk, ConOps | Ground, Cost |
| RF-20 | End of life | Battery disconnection and permanent transmitter inhibit not shown; decay ≈ 5 years | Chapter 3 §3.6 | Risk, Req | Compliance, Power |

**What the walk-through says about the open items.** It exposes all three of the items that Chapter 12 §12.5.3 leaves open, and it changes how they should be traded.

- **Downlink power (red).** The budget calls it a broken contract with no physical consequence. The walk-through finds the consequences: a card verification that fails on every pass, a monitor threshold that would trip, and a heater-inhibit option that is unsafe in eclipse passes (RF-10, RF-07). Of the four options it leaves two: re-baseline the downlink allocation to ≈ 11.2 W with the Thermal Engineer's agreement, or let the transmitter read the imager store directly. If RF-08 is resolved by tracking the station, the wheels add to the Downlink load and the re-baseline becomes the natural choice.
- **Data budget (amber).** At the operating point of the budget it is amber; at four passes, with the pass geometry of Table 19.12 or with Canadian targets imaged during passes, it is red (RF-08, RF-09, RF-17). The walk-through recommends recording it as red until the antenna pattern is known, and favours the backup-station option because it also closes RF-19.
- **Mass (amber).** Of the three reserves that would restore a green mass margin, the walk-through rejects the three-wheel option (RF-14) and constrains the two-cell battery, which survives LEOP only if the wings deploy within about three hours (RF-04) and halves the contingency energy margin (RF-13). It leaves the miniature star tracker as the preferred reserve, subject to the pointing-budget check of Chapter 10 §10.4.

### 19.8.2 Closing the loop

A finding is closed when it has become a tracked change with an owner and a date, and when the review that checks it is named (Table 19.15).

**Table 19.15** — From finding to design change.

| Finding type | Becomes | Goes to | Checked at |
|--------------|---------|---------|-----------|
| Requirement missing or wrong | New or changed requirement with its verification method | Requirements (Chapter 5); verification matrix (Chapter 14) | Next design review (Chapter 16) |
| Budget gap or wrong operating point | Budget line, allocation or margin change | Budgets (Chapters 8–12) | Next design session; next review |
| FDIR gap or wrong threshold | New FDIR rule or changed threshold, traced to the FMECA | FDIR table (Chapter 18 §18.3.4); FMECA (Chapter 15 §15.4) | CDR; then COM-08 in commissioning |
| Operations constraint | ConOps rule, staffing change or card revision | ConOps (Chapter 18 §18.1); card set | ORR |
| Residual risk | Risk-register entry with likelihood, consequence and mitigation | Risk register (Chapter 15 §15.2) | Every review |

For EOSat-3U three findings enter the risk register on the 5 × 5 scale of Chapter 15 §15.2 until they are closed: battery depletion before wing deployment (RF-04: likelihood 2, consequence 5, score 10, high), data latency and backlog with a single station (RF-09, RF-19: 4 × 3 = 12, high) and residual stored energy at end of life (RF-20: 3 × 2 = 6, medium). Fourteen findings change a requirement or an FDIR rule for the next iteration and nine change a budget; several do both. Findings that are not tracked to closure leave the design as it was. Run again after the next design session, the walk-through should find fewer, and different, problems.

---

## 19.9 Returning to UniSat-1: a three-person rehearsal

UniSat-1 is designed and operated by three students. At the table one is facilitator, one is flight director and logger, and one answers for the spacecraft, the ground station and the payload; the facilitator role can be taken by a student from another team. The walk-through is short because the spacecraft is: three modes, a beacon-only Safe that is power-positive in any attitude, four FDIR rules and one UHF station (Chapter 18 §18.6; Chapter 17 §17.6). There is no wing to deploy and no AOCS to commission, so LEOP ends with the first beacon and commissioning with plausible magnetometer readings on the second day. Table 19.16 gives the injects worth running.

**Table 19.16** — Injects for the UniSat-1 walk-through.

| Inject | Design question | Expected finding |
|--------|-----------------|------------------|
| Missed first pass | Is anything needed before the first contact? | No: the beacon-only Safe needs nothing from the ground; the volunteer network should be booked |
| Battery under-voltage | Is Safe power-positive in every attitude? | Yes with the body-mounted array (Chapter 9 §9.5); check the cold battery (risk R-05) |
| Reset cluster in the South Atlantic Anomaly | Does the custom OBC log the cause? | Watchdog and EDAC counters must be in the beacon (risk R-03) |
| Command rejected | Do the custom OBC's interlocks say why? | Failure codes needed; the interlocks are the least-tested software |
| A week of passes | Does the data budget close? | No: 0.61 MB/day downlinked against 1.13 MB/day generated (Chapter 11 §11.8.2); the averaging mode is needed from the start (risk R-02) |

For a student mission the most important finding is the last: the data shortfall is a design finding, and the walk-through turns it into an operating rule (halve the sampling or switch on averaging before the backlog grows) and into a requirement on the flight software to provide that mode before launch.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Why rehearse during design | Operability (ECSS-E-ST-70-11C) is a design property; budgets close at one operating point, missions pass through many; the walk-through finds transient energy cases, geometry averaged away, FDIR gaps and autonomy shorter than the longest gap |
| Preparation | Timeline in compressed time; inject script written as observations; the sixteen CDF positions in operations roles plus an independent facilitator; the current design file on the table |
| Structure | Pre-launch readiness → LEOP → commissioning → nominal operations → contingencies → end of life, each phase ending at a review |
| Cards | Read by a designer, a card lists what the spacecraft must make observable, commandable and safe; four EOSat-3U cards: LEOP-01, LEOP-04, CTG-01, CTG-12 |
| EOSat-3U findings | 20 findings; the battery before wing deployment, the S-band pattern at low elevation and the autonomy constants are the largest |
| Open items | Downlink power: re-baseline or bypass the OBC; data budget: red at realistic pass counts and geometry, backup station preferred; mass: miniature tracker preferred, three wheels rejected |
| Closing the loop | Every finding becomes a requirement, budget, FDIR, ConOps or risk change with an owner and a review |
| Companion volume | Control-room practice, the full procedure catalogue and contingency operations are treated in the companion volume on mission operations |

---

## Problems

1. **Plan a walk-through.** For a 6U CubeSat with cold-gas propulsion and an X-band downlink in a 550 km Sun-synchronous orbit, write the walk-through plan: the phase sequence with entry and exit criteria (Table 19.5 format), the evidence each position brings (Table 19.3 format), and the role of the Propulsion Engineer at the table. Add the phases or events that propulsion introduces.

2. **The stowed battery.** Recompute Table 19.11 for EOSat-3U with the solar wings deployed at T+2 h and a stowed-wing generation of 2 W in sunlight. Find the latest deployment time that keeps the depth of discharge of the 22 Wh two-cell pack below 30 %, and write the requirement on the deployment sequence as a "shall" statement with its verification method.

3. **Pass geometry.** Using the pattern approximation of §19.5.4, find the elevation at which the EOSat-3U downlink margin is 3 dB at 2 Mbit/s. Using the pass-duration formula of Chapter 17 §17.2.1, compare the daily capacity at 2 Mbit/s with a 10° mask and at 4 Mbit/s with the mask set at the 3 dB elevation, for five overhead passes a day.

4. **A deployment card.** Write card LEOP-03 (solar-wing deployment verification) in the format of Table 19.6, and list the design provisions it depends on: switches, telemetry, the on-board sequence and its timer, and the abort criterion that points to a contingency card.

5. **Write an inject.** Write an inject for EOSat-3U in the format of Table 19.13 ("the star tracker loses its solution during the slew before an imaging window"), with the design question, the evidence, and the expected finding. Use Chapter 10 for the sensor suite and Chapter 18 §18.3.4 for the rules.

6. **The weekend.** EOSat-3U enters Safe at 18:00 on a Friday and the next staffed pass is Monday at 09:00. Using the Safe load of Chapter 18 Table 18.1, the 43 Wh battery and the 48 h no-uplink timer, describe what the spacecraft does over the weekend, and set the three ECSS-E-ST-70-11C mission constants of §19.5.4 to values that make the weekend acceptable.

7. **From finding to requirement.** For RF-07, RF-12 and RF-18 write the requirement each becomes, with its identifier, rationale and verification method (ATIR(D), Chapter 14), and state at which review of Chapter 1 Table 1.3 each is checked.

8. **The mass trade.** Rank the three mass reserves of Chapter 12 §12.5.3 using the injects of §19.6. Which inject would you add to the script to test the miniature-star-tracker option, and what evidence would close it?

9. **Close-out.** Three findings are made at a walk-through: (a) step 4 of CTG-12 expects a telemetry point that is only in the extended housekeeping report; (b) the flight director and the AOCS position both believed the other would decide on a desaturation; (c) in a tumbling attitude after a reset the orbit-average array power came out below the 4 W Safe load. Classify each with Table 19.15, write the change it becomes with an owner, and identify the review at which each is checked.

10. **UniSat-1.** Run the battery under-voltage and missed-first-pass injects of Table 19.16 against the UniSat-1 design of Chapters 9, 17 and 18. Record the findings in the format of Table 19.4, and decide whether either changes a requirement.

---

## References

1. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 October 2025, §4.2–§4.8 (general operability requirements), §5.5 (telecommanding), §5.7.3–§5.7.5 (on-board autonomy levels and fault management) and Annex A (mission constants). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 2008, §5.5–§5.6. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (Phases E and F and their reviews). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
6. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §2.3 and §2.5 (early ConOps; life-cycle cost locked in early in design), §3.8–§3.9 (Phases E and F) and Appendix S (Concept of Operations annotated outline). US government work. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
7. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, the "GOLD Rules"), NASA GSFC, approved 19 August 2025, Rule 3.10 (Flight Operations Preparations and Team Development, Table 3.10). US government work. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
8. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11 "Ground Data Systems and Mission Operations", NASA Ames Research Center, 2026 edition. US government work. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
9. ESA, "Design Stations 1/2" (web page on the disciplines of the Concurrent Design Facility, including Ground Systems and Operations), European Space Agency. [https://www.esa.int/Enabling_Support/Space_Engineering_Technology/CDF/Design_Stations_1_2](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/CDF/Design_Stations_1_2)
10. ESA, "Liftoff!" (web page on the launch and early orbit phase at ESOC), European Space Agency. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
11. ESA, "Is this the real launch, or is this just fantasy?" (web article on ESOC simulation campaigns), European Space Agency, 2020. [https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy](https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy)
12. IADC, *IADC-02-01 Rev. 4 — IADC Space Debris Mitigation Guidelines*, 2025 (reproduced as UN document A/AC.105/C.1/2025/CRP.9), passivation and post-mission disposal. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
13. FCC, *47 CFR Part 25 — Satellite Communications* (including the five-year post-mission disposal rule adopted in FCC 22-74). US government work. [https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25)
14. Wertz, J. R. & Larson, W. J. (eds.), *Space Mission Analysis and Design*, 3rd ed., Microcosm Press / Kluwer Academic, 1999, Chapter 14 (Mission Operations). Further reading (not open access).
15. Squibb, G. F., Boden, D. G. & Larson, W. J. (eds.), *Cost-Effective Space Mission Operations*, 2nd ed., McGraw-Hill, 2006. Further reading (not open access).
16. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, Chapter 29 (Mission Operations). Further reading (not open access).
17. ISED Canada, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* (SMSE-009-26), Innovation, Science and Economic Development Canada, April 2026, Decision D10 (post-mission disposal in LEO within five years). [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486)
