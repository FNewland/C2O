# Chapter 12 — Phases of Operations and Operational Readiness

> **Recommended background.** ECSS-M-ST-10C Rev.1 (Project planning and implementation), §4.4 (project phases and reviews); ECSS-E-ST-70C (Ground systems and operations), clauses 5.5–5.9 and 7.5–7.7; NASA Systems Engineering Handbook, §3.8 (Phase E). This chapter builds on the general phase table of Chapter 1 (Table 1.1), the staffing profile of Chapter 4 (Table 4.5), the procedure families and card format of Chapter 7, and the reviews, FMECA and FDIR design of *Concurrent Spacecraft Design* (Chapters 15, 16 and 18). It opens Part III, whose chapters fly EOSAT-1 phase by phase.

Chapter 1 described the phases of operations in general terms. This chapter makes them precise for one spacecraft. For EOSAT-1 a phase is a period on the calendar, a value held in the on-board computer that changes what the spacecraft protects and what it permits, and a state of the team that changes who is on console and which cards are open. The chapter sets out the EOSAT-1 phase table with the objectives, entry and exit criteria, staffing and duration of each phase; describes the readiness reviews that open and close the phases, from the operational readiness review before launch to the end-of-life review; and shows how the 73 cards that Parts III and IV print were derived from the phases, from the spacecraft's modes and equipment, and from its failure analysis and fault protection.

## Learning objectives

By the end of this chapter, you will be able to:

1. State the objectives, entry and exit criteria, staffing and planning duration of each EOSAT-1 operations phase, and identify the card whose end state closes each phase
2. Explain why some on-board protections and permissions depend on the declared mission phase, and predict the effect of declaring a phase too early
3. Distinguish the readiness reviews of the ECSS and NASA lifecycles and list the evidence an operational readiness review must see
4. Derive the card set for a phase from its objectives, applying the rule that the end state of one card is the precondition of the next
5. Trace a failure mode from the FMECA through the on-board fault protection to the contingency card that recovers from it, and identify gaps in a card set

---

## 12.1 Phases as states

### 12.1.1 Two views of the same phase

The ground and the spacecraft each keep their own idea of the phase.

The ground's phase is a decision. The project declares that LEOP is over, or that commissioning is complete, at a review or a poll, on evidence. Its record is the operations log and the review minutes, and its effect is on the people: which consoles are staffed, which cards are in use, how long a shift lasts, which risks are accepted.

The spacecraft's phase is a number. EOSAT-1's on-board computer holds a mission-phase counter with seven values (Table 12.1). The first five are advanced by the spacecraft itself as it separates from the launcher and boots. The last two are set only by the ground, with a single telecommand, the mission-phase declaration, which the EOSAT-1 command database classes as critical. Nothing on board moves the counter past LEOP by itself.

**Table 12.1** — The EOSAT-1 mission-phase counter: values, how each is reached, and the card involved.

| Value | Name | Reached by | Card |
|---|---|---|---|
| 0 | Pre-separation | Power applied in the dispenser; only the separation timer circuit is live | — |
| 1 | Separation timer | Separation switch opens; the 30-minute timer starts | — |
| 2 | Initial power-on | Timer expires; the unswitchable lines (on-board computer and receiver) are powered | — |
| 3 | Boot-loader operations | The on-board computer is running the boot loader; only the beacon housekeeping report is produced | LEOP-001 (entry) |
| 4 | LEOP | Automatic, when the application software boots | LEOP-001 |
| 5 | Commissioning | Ground declaration, after the all-positions poll | LEOP-003 (last LEOP card) |
| 6 | Nominal | Ground declaration, after the commissioning closure poll | COM-013 (last commissioning card) |

*[Source: sim/configs/eosat1/subsystems/fdir.yaml (phase list); simulation.yaml phases.separation_timer_s = 1800 s; procedures LEOP-001, LEOP-003, COM-013]*

The two views must agree, and the cards make them agree. The LEOP-003 card ends with a poll of every position and, on an all-GO, sends the declaration of phase 5; the COM-013 card does the same for phase 6. The declaration is the last step of the phase's last card, so that the spacecraft's counter changes at the same moment as the ground's decision, and the log records both.

### 12.1.2 Why the spacecraft needs to know

A counter that the ground sets by hand might look like bookkeeping, but on EOSAT-1 the phase changes what the spacecraft does.

**Some protections are armed only in the nominal phase.** EOSAT-1's protection table holds 17 rules, at three levels of severity. Fifteen are hardware protections (battery state of charge and bus voltage, battery, computer, wheel and amplifier temperatures, the reboot count, the internal bus) and are armed from separation, because LEOP is precisely when a mishandled spacecraft flattens its battery. Two are armed only from phase 6:

- a sustained attitude error above 5° for seven minutes, which sends the attitude control to its Sun-safe mode;
- fewer than two reaction wheels enabled, which does the same.

Both conditions are the *expected* state of an uncommissioned spacecraft. During LEOP the spacecraft tumbles and then holds the Sun on magnetorquers alone, with its wheels disabled; during commissioning it is deliberately slewed. If the two rules were armed from the start they would fire within minutes of every boot, pull the attitude control back to Sun-pointing under the operator, and fire again the moment they cleared. As a design rule, a phase gate belongs only on a rule whose trigger condition *is* the normal state of an uncommissioned spacecraft; every other rule protects from the first second.

**Some permissions are granted only in the nominal phase.** The propulsion system refuses to arm before phase 6, whatever else is true. A burn during commissioning, before the attitude control, the propulsion health and the operators' procedures have been verified, is a risk no operations concept should take by accident.

*[Source: sim/configs/eosat1/subsystems/fdir.yaml (rules and min_phase notes); subsystems/prop.yaml (arm interlocks); Chapter 9 §9.5.3]*

**A reboot takes the counter back.** If the on-board computer resets, it restarts in the boot loader and the counter returns to 3; when the application software boots again it reads 4, even if it was 6 before the reset. The clock restarts from its epoch as well. A spacecraft that has rebooted in routine operations is therefore, as far as its own protections and permissions are concerned, back in LEOP: the two phase-gated attitude rules are disarmed and the propulsion will not arm. The recovery is not complete until the ground has re-enabled the housekeeping reports, re-set the clock and re-declared phase 6, so the software-upload card (NOM-006), whose last stage reboots the computer deliberately, ends with exactly those steps.

*[Source: smo_simulator engine phase state machine (reboot → boot-loader operations); procedure NOM-006 step 7 note]*

The consequence for operations is that the declaration of a phase is a configuration change with safety effects. Declaring phase 6 too early arms protections that the spacecraft cannot yet satisfy, and the attitude control may be thrown back to Sun-pointing by its own fault protection. Declaring it too late leaves the attitude protections unarmed through the first days of routine imaging and keeps the propulsion locked when a conjunction may need it. For both reasons the declaration is a card step behind a poll, and the commissioning closure card reads back the whole spacecraft state before sending it (Chapter 15).

### 12.1.3 The team's phase

On the ground, a phase change moves people. LEOP is staffed around the clock with every console filled; commissioning runs extended days with the consoles of the unit being checked out; routine operations run on a working day with combined positions and on-call cover outside it. Chapter 4 §4.5 sets out the staffing profile and its reasons. This chapter adds the rule that ties staffing to phase: **the staffing of the next phase is approved at the review that closes the current one**, together with the cards, the plan and the open items. A team moves from LEOP staffing to commissioning staffing on an instruction given at a decision point, instead of drifting from one to the other.

---

## 12.2 The EOSAT-1 phase table

### 12.2.1 The table

Table 12.2 is the phase table for EOSAT-1. It refines Table 1.1 for one spacecraft: each entry and exit criterion is something the team can see in telemetry or in a record, and each phase ends with a named card.

**Table 12.2** — EOSAT-1 operations phases: objectives, entry and exit criteria, staffing and planning duration. Consoles are named by the call-signs printed on the cards: FD (Flight Director), SYS (FDIR / Systems), EPS/TCS (Power & Thermal), FDYN (Flight Dynamics, AOCS), TT&C, PAY (Payload Operations), PROP (Propulsion). Durations are planning values, not configuration values.

| Phase | Objectives | Entry criteria | Exit criteria and closing card | Staffing | Planning duration |
|---|---|---|---|---|---|
| **Preparation** | Operations products produced and validated; team trained and certified; ground segment accepted | Mission database, procedures and simulator delivered (Chapter 1 §1.5) | Every card validated; simulation campaign complete; operational readiness review passed; flight and launch readiness reviews passed | Core team, rising to full staffing for the simulation campaign | 6–18 months before launch |
| **LEOP** | First contact; application software running; wings deployed; detumbled and holding the Sun; clock set; orbit confirmed | Separation confirmed by the launch provider; predicted passes from the launch elements loaded | Two-way link on the routine rung; application image running; power-positive Sun hold; clock referenced; GPS orbit consistent with prediction; all-positions GO — **LEOP-003** declares phase 5 | Round the clock, all seven consoles, flight dynamics specialist in the room, manufacturer support | 1–3 days |
| **Commissioning** | Every unit checked and baselined; attitude control brought to fine pointing; link and fault protection verified; payload cooled, first light, calibrated | Phase 5 declared; spacecraft in the Sun hold with wheels disabled and payload dark | Every card's exit state verified; consolidated read-back; commissioning report; all-positions GO — **COM-013** declares phase 6 | Extended days; FD, SYS and EPS/TCS plus the console of the unit under test | 2–4 weeks |
| **Routine operations** | Deliver imagery at the planned rate with the spacecraft healthy; keep the orbit; trend | Phase 6 declared; commissioning review passed | End-of-mission decision at the end-of-life review | Working day; positions combined; passes automated or unattended out of hours; on-call engineer | Mission lifetime |
| **Manoeuvre campaigns** (within routine) | Drag make-up or collision avoidance with the remaining velocity budget protected | Need identified by flight dynamics; propulsion healthy; burn authorised (NOM-004) | Post-burn orbit determined and passes re-predicted (NOM-013) | FD, FDYN, PROP, EPS/TCS, TT&C | Hours to days |
| **Contingency and emergency** (overlay) | Make safe, diagnose, recover | An anomaly in any phase | Spacecraft back in the state it left, or an accepted degraded state; anomaly report raised (Chapter 17) | Call-in; FD plus the affected consoles | Minutes to weeks |
| **End of life and disposal** | Lower the orbit, passivate, end emissions | End-of-life review passed | Disposal orbit confirmed; propulsion safed and inhibited; battery charging disabled; transmitters off (NOM-014; Chapter 19) | FD, PROP, FDYN, EPS/TCS, TT&C, SYS | Weeks |

*[Source: procedure entry and exit states (LEOP-001…COM-013, NOM-004, NOM-013, NOM-014); Chapter 4 Table 4.5; durations from sim/configs/eosat1/manual/09_leop.md §2 (LEOP) and this chapter §12.2.3]*

### 12.2.2 Reading the table

The following properties of Table 12.2 are deliberate.

**Each entry criterion is the previous exit criterion.** The commissioning phase begins in exactly the state LEOP leaves: Sun hold, wheels disabled, payload dark, clock set, phase 5. The same rule applies one level down, to cards (§12.4). A gap between one phase's exit and the next phase's entry is a gap in the procedures, and it will be found during the first pass of the new phase.

**Each exit criterion is observable.** "The attitude is stable" cannot be checked; "the attitude control has handed over automatically from detumbling to the Sun hold, body rates are below 0.5 °/s, and generation exceeds 40 W" can. The test for a criterion is whether two operators reading the same telemetry would agree on the answer.

**Each phase closes with a card step.** The decision to leave LEOP is made at a poll on the loop, recorded in the log and executed by the step that sends the phase declaration. A review meeting may follow to approve the next phase's plan and staffing, but the spacecraft's state changes at a card step, with every position on the loop.

### 12.2.3 What sets the durations

The durations in Table 12.2 are planning values. They are driven by four things, and a team planning its own LEOP or commissioning should estimate each one.

**Contacts.** LEOP and commissioning for EOSAT-1 are flown on two stations, Iqaluit and Troll. Over 48 hours from the mission epoch they give 40 passes, 20 a day, with a median gap of 84 minutes between contacts and a longest gap of 147 minutes. An eight-hour shift sees about 7 contacts. Routine operations on the five-station network see about 17 per shift.

**Autonomy and physics.** Some steps take the time the spacecraft takes. The separation timer holds the spacecraft quiet for 30 minutes. The attitude control's design notes give about three-quarters of an orbit to damp a separation tumble of 14 °/s with the magnetorquers. A GPS cold start may take up to 15 minutes. The focal-plane cooler needs about ten minutes to reach its set-point. None of these can be hurried by the ground.

**Observation windows.** Several commissioning checks need a full orbit of data: the thermal verification needs a complete sunlit and eclipse cycle, the power checkout needs two orbits of continuous telemetry after LEOP, and the link verification needs passes over more than one station. Payload calibration needs an overpass of a calibration site.

**Decisions.** Every phase boundary and many card steps wait for a poll, and the commissioning results wait for analysis between passes. On a small team the analysis is often the slowest part.

*[Source: scripts/D4_calc.py §B (contact statistics); simulation.yaml phases.separation_timer_s; subsystems/aocs.yaml magnetorquer notes; procedures LEOP-006, COM-001, COM-002, COM-006, COM-010, COM-011]*

For comparison, ESA describes LEOP at its operations centre as typically lasting three to fourteen days for an agency mission, staffed around the clock. Canada's RADARSAT Constellation Mission was launched on 12 June 2019 and declared operational in November 2019, about five months later, for three large spacecraft. A CubeSat has far fewer units to check out, but it does not skip any of the steps.

*[Source: ESA, "Liftoff!"; Doyon et al., SpaceOps 2023, paper 420]*

---

## 12.3 Readiness reviews

### 12.3.1 The review chain

A review is a decision taken on evidence, by people who did not produce the evidence, that the project may go on. The design reviews of *Concurrent Spacecraft Design* Chapter 16 decide whether a design may be built. The reviews of this chapter decide whether a team may fly.

ECSS describes the chain twice, once from the project's side and once from the ground segment and operations side. ECSS-M-ST-10C places the operational readiness review (ORR) at the end of Phase D, then the flight readiness review (FRR) before launch and the launch readiness review (LRR) immediately before it, the commissioning result review (CRR) at the end of commissioning, the end-of-life review (ELR) at the completion of the mission, and the mission close-out review at the end of disposal. ECSS-E-ST-70C adds the reviews that prepare the ground: a ground segment qualification review at the end of integration and verification of the ground segment, and a critical operations review that confirms the mission operations data are validated and the documentation ready for training and operational validation. It closes the commissioning phase with a flight qualification review and holds in-orbit operations reviews at intervals, for example yearly, during utilisation. NASA's lifecycle uses different names for similar gates: a post-launch assessment review after the early checkout and a critical event readiness review before events such as a deployment or an orbit insertion.

*[Source: ECSS-M-ST-10C Rev.1 §4.4; ECSS-E-ST-70C clauses 7.5.3, 7.6.3, 7.7.3; NASA SEH §3.8]*

Table 12.3 sets the chain out in the order a mission meets it, with the question each review answers and the EOSAT-1 card or record that carries the result.

**Table 12.3** — Readiness reviews in the operations lifecycle, in this book's words, with their EOSAT-1 equivalents.

| Review | When | Question it answers | Evidence it needs | EOSAT-1 equivalent |
|---|---|---|---|---|
| Ground segment qualification | End of ground segment integration and verification | Does the ground segment meet its requirements, so that operational validation can start? | Verification results; non-conformances | Simulator and MCS acceptance against the spacecraft database |
| Critical operations review | Before training and operational validation | Are the operations data (database, procedures, displays) validated and documented well enough to train on? | Procedure validation records; database checks | The automated card checks and the end-to-end card flights (Chapter 7 §7.5.3) |
| **Operational readiness (ORR)** | End of Phase D | Are the procedures validated, the team ready and the ground segment released for operations? | Simulation campaign results; training records; open items with owners (§12.3.2) | ORR checklist, Table 12.4 |
| Flight readiness (FRR) | Before launch | Are the flight and ground segments, with tracking and communications support, ready for launch? | ORR results; spacecraft status; network bookings | LEOP plan frozen, passes predicted from the launch elements |
| Launch readiness (LRR) | Immediately before launch | May the launch proceed? | Final status of every element | Final GO poll of the operations team |
| End of LEOP | Last LEOP pass | Is the spacecraft stable, power-positive, in contact and with a known orbit? | LEOP card exit states; first orbit solution | LEOP-003 poll and phase-5 declaration; LEOP report |
| Commissioning result (CRR) / flight qualification | End of commissioning | Is every unit commissioned and the payload performing, so routine operations can start? | Commissioning report; baselines; residual anomalies | COM-013 poll and phase-6 declaration; commissioning report |
| In-orbit operations reviews | Periodically in routine operations | Are the space and ground segments still performing? | Trends, anomaly statistics, data return | Quarterly or yearly reviews (Chapter 11) |
| End of life (ELR) | Completion of the mission | Is the useful mission over, and are the disposal procedures ready? | Remaining propellant and battery health; disposal plan | Go for NOM-014 (Chapter 19) |
| Mission close-out | End of disposal | Have all disposal activities been completed? | Disposal report; loss-of-signal confirmation | Disposal report filed |

### 12.3.2 The operational readiness review

The ORR is the most important review in operations, because it is the last point at which a gap can be closed without the spacecraft waiting for it. ECSS-E-ST-70C places it at the end of operational validation and asks it to confirm that the simulations and rehearsals are complete, that the procedures are validated, that the teams are ready, and that the ground segment may be used for in-orbit operations; it normally also stands as the final acceptance of the ground segment. ECSS-M-ST-10C adds that the review checks that the operational procedures match the flight system. Chapter 13 describes how the evidence is produced: validation, training and simulation campaigns.

*[Source: ECSS-E-ST-70C clauses 5.6.2 and 7.5.3 g–h; ECSS-M-ST-10C Rev.1 §4.4]*

Table 12.4 turns those requirements into a checklist for a small mission. Every line must be answered with a record rather than an opinion.

**Table 12.4** — An ORR checklist for a small mission, with the record that answers each line.

| # | Question | Record that answers it |
|---|---|---|
| 1 | Is every card validated against the current spacecraft database and simulator, and is its validation status tied to a configuration? | Validation record per card (Chapter 7 §7.5.4) |
| 2 | Has every LEOP and commissioning card been flown end to end, in order, on the simulator with the real ground segment? | Simulation logs |
| 3 | Has every contingency and emergency card been exercised at least once, and every critical operation at least once in a LEOP simulation? | Simulation campaign matrix (Chapter 13 §13.4) |
| 4 | Is every console position covered by at least two certified people for the LEOP rota, and are the training records complete? | Training records; LEOP rota |
| 5 | Has an end-to-end data flow been demonstrated from the spacecraft (or its flight-representative model) through the stations to the archive? | End-to-end test report |
| 6 | Are the station bookings for LEOP confirmed, with backup stations, and are the first passes predicted from the launch elements? | Network schedule; pass predictions |
| 7 | Are the on-board fault-protection configuration and the limits in the mission control system the ones that will fly? | Configuration baseline |
| 8 | Is every open item from simulations, tests and earlier reviews either closed or accepted with an owner and a date? | Open-item list |
| 9 | Are the authority matrix, the voice loops and the escalation chain for LEOP documented and rehearsed? | GO/NO-GO matrix (Chapter 4 §4.4); simulation logs |
| 10 | Is there a written plan for the first pass, including what a silent pass means and when it is expected? | LEOP plan (Chapter 14) |

Line 10 is the one most often forgotten by small teams, and Chapter 14 explains why it matters for EOSAT-1: the S-band transmitter is off at separation, so the first scheduled pass is silent until the first telecommand is accepted. A team that has not written that down will spend its first pass diagnosing a fault that does not exist.

### 12.3.3 Flight and launch readiness from the operations side

By the FRR, the operations products are frozen. Changes after it go through the urgent-change process of Chapter 7 §7.6.4. The operations team brings three things to the FRR: the ORR results with their closed open items; the LEOP plan, with the pass predictions from the launch provider's elements and the expected time of first contact; and the network bookings with their backups.

The LRR is short. Its operations content is a poll of the operations team's readiness, taken by the Flight Director in the same form as any other GO/NO-GO poll (Chapter 5 §5.5).

### 12.3.4 Reviews in orbit

After launch, the reviews move from meeting rooms to the voice loop. The end of LEOP and the end of commissioning are each decided at a poll that is the penultimate step of a card, and executed by its last step. A short written report follows each: ECSS-E-ST-70C asks for an engineering assessment report after LEOP and other critical operations, and a commissioning report at the end of in-orbit commissioning. The report records what was done, what was found, what was changed and what remains open.

*[Source: ECSS-E-ST-70C clauses 5.8.2.4 b and c]*

The commissioning review, under whatever name a project uses, is the last formal gate before routine operations, and it is the one at which the commissioning baselines (Chapter 15) become the reference for all later trending (Chapter 11). Periodic in-orbit reviews then look at the mission as a whole: performance against plan, open anomalies, trends, and whether the operations concept still fits the spacecraft. The end-of-life review decides that the useful mission is over and that the disposal can begin; it is covered in Chapter 19.

### 12.3.5 Reviews for a small team

A university CubeSat team cannot assemble independent boards for ten reviews, but it should not skip them either. The following adaptations keep the substance:

- **Combine, do not omit.** The ground segment qualification, the critical operations review and the ORR can be one meeting with three agenda items. The FRR and LRR can be one poll.
- **Bring in one outsider.** A reviewer from another team, a faculty member or an industry mentor who did not write the procedures will find what the authors cannot.
- **Answer with records.** The checklist of Table 12.4 is the same for a three-person team as for an agency. Only the size of each record changes; every record must still exist.

Lessons from the previous phase are reviewed at each of these gates (Chapter 11 §11.7.3), so that a finding from LEOP is in the commissioning plan before commissioning begins.

---

## 12.4 Deriving the card set

### 12.4.1 Three sources

A card set is derived from three sources, each of which yields a different family, rather than written by listing everything the spacecraft can do.

- **The phases** yield the LEOP and commissioning cards: each phase objective is broken into the state changes that achieve it, and each state change becomes a card.
- **The design's modes, equipment and routine activities** yield the nominal cards: each activity the operations concept repeats becomes a card, and each unit and each commanded mode transition is exercised at least once in commissioning.
- **The failure analysis and the on-board fault protection** yield the contingency and emergency cards: each credible failure with a ground response becomes a card, and so does each on-board protective action, because the spacecraft makes itself safe but needs the ground to recover.

Table 12.5 shows the result for EOSAT-1.

**Table 12.5** — The EOSAT-1 card set by family, the source each family is derived from, and the chapter that prints it.

| Family | Cards | Derived from | Printed in |
|---|---|---|---|
| LEOP | 7 | The LEOP objectives, as state changes from separation to a declared commissioning phase | Chapter 14 |
| COM | 13 | One card per unit or function to be checked out, ordered by dependency, ending in the phase-6 declaration | Chapter 15 |
| NOM | 14 | The routine activities of the operations concept, plus manoeuvres and the disposal burns | Chapter 16 (NOM-014 in Chapter 19) |
| CTG | 30 (27 active) | The FMECA and the on-board fault-protection actions; the ground segment's own failures | Chapter 18 |
| EMG | 6 | The failures where waiting is itself a risk | Chapter 19 |
| EOL | 3 | Written for this book and added to the simulator's set: passivation, end of emissions and close-out after the disposal burns | Chapter 19 |

*[Source: sim/configs/eosat1/procedures/procedure_index.yaml; cards CTG-018, CTG-022, CTG-026 (retired) and EOL-001…EOL-003]*

### 12.4.2 From phases to cards

The method for a phase has four steps.

1. **Write the phase's entry and exit states** in observable terms (Table 12.2).
2. **List the state changes** that take the spacecraft from one to the other: each line powered, each mode entered, each reference set, each measurement that must be taken before something else may be done.
3. **Order them by dependency.** A change that needs another's result comes after it. Where two changes are independent, put the one that removes the greater risk first.
4. **Cut the list into cards** so that each card has one objective, fits the contacts available, and leaves the spacecraft in a state that is safe to stop in. The end state of each card is written as the entry state of the next.

Applied to EOSAT-1's LEOP, the method gives the seven cards and the order in which they are flown (Figure 12.1). The flight order differs from the numerical order. The cards were numbered when they were first written; the flight order was fixed later, by the dependency rule: each card powers only what the rest of the phase needs, the wings are deployed before anything else draws power, and the clock is set in one card only. The numbers were kept, because course material, videos and simulator files cite them, and every card now states its entry state and names its successor.

<!-- FIG: Card chain diagram for LEOP and commissioning. Two rows of boxes connected by arrows labelled with the hand-over state. Row 1 (LEOP): LEOP-001 First acquisition and boot -> LEOP-002 Initial health check -> LEOP-004 Solar array deployment -> LEOP-007 Sequential power-on -> LEOP-005 Sun acquisition -> LEOP-006 Time synchronisation -> LEOP-003 Orbit determination [diamond: poll, phase 5]. Row 2 (commissioning): COM-001 EPS -> COM-002 TCS -> COM-004 Wheels -> COM-003 Sensor calibration -> COM-005 Mode transitions -> COM-006 Link -> COM-007 OBDH -> COM-008 FDIR -> COM-009 Payload on -> COM-010 Cooler -> COM-012 First light -> COM-011 Calibration -> COM-013 Closure [diamond: poll, phase 6] -> NOM-001. Arrow labels give the key state carried forward (e.g. "application image, LOW rung", "wings deployed", "DETUMBLE", "Sun hold", "clock set", "phase 5"). Cards whose number is out of sequence are drawn with a heavier border. Source: next_card fields of cards/*.yaml; procedure_index.yaml. House style. -->

![Figure 12.1](figures/out/fig_b2_12_1_card_chains.png)

**Figure 12.1** — The LEOP and commissioning card chains for EOSAT-1, in flight order. Each arrow carries the state one card hands to the next; the diamonds are the polls at which the ground declares the next mission phase.

The LEOP chain shows the dependency rule at work. The health check observes before anything is switched on. The wings are deployed next, before anything else draws power. Only then are the loads that the rest of LEOP needs powered (heaters if their zones need heat, the attitude control electronics, the magnetometer, magnetorquers and GPS receiver) and detumbling commanded. The Sun acquisition card commands nothing: it observes the automatic handover. The clock is set from the ground only once the application software is running, and disciplined to GPS once the receiver has a fix. The orbit is confirmed last, from the GPS solution, and the phase declared. Chapter 14 explains each link.

### 12.4.3 Every unit, every mode, every activity

Commissioning has its own completeness rule: **every unit is switched on, and every commanded mode transition is commanded, at least once before the payload flies on it.** EOSAT-1's commissioning cards check out power, thermal control, the reaction wheels, the attitude sensors, the mode transitions, the link (both transponders and every rung of the rate ladder), the on-board computer, the fault protection, the payload, the cooler, first light and calibration. The mode-transitions card (COM-005) is the explicit check of the mode table: it commands each transition the operations concept uses and observes each automatic one.

Routine operations have a different rule: **every activity the operations concept repeats has a card**, so that the thousandth execution is the same as the first. For EOSAT-1 that means pass start-up, imaging, downlink, the rate change, housekeeping configuration, health checks, eclipse transitions, clock synchronisation, momentum management, software upload, shift handover, the two halves of a manoeuvre, and disposal (Chapter 16).

### 12.4.4 From the FMECA and the fault protection to contingency cards

The failure analysis of the design (*Concurrent Spacecraft Design* Chapter 15) lists failure modes with their effects and criticality. The fault-protection design (*Concurrent Spacecraft Design* Chapter 18 §18.3) decides which of them the spacecraft handles on board and how. Operations takes both and asks, for each failure mode:

1. **Does the spacecraft detect it on board?** If so, what does it do, and in what state does it leave itself? That state is the trigger of a recovery card.
2. **If not, how does the ground detect it?** A limit in the mission control system, a trend, a missing report, a refused command. That symptom is the trigger of a contingency card.
3. **Can the ground wait to diagnose?** If yes, the card is a contingency card. If waiting is itself a risk, the card is an emergency card and the Flight Director may act without the usual poll (Chapter 7 §7.1.2).

Table 12.6 traces a few EOSAT-1 failure modes through this logic. The full mapping of on-board rules to cards is in Appendix B.

**Table 12.6** — From failure mode to card: examples for EOSAT-1.

| Failure mode | Detected by | On-board response | State left | Card |
|---|---|---|---|---|
| Battery discharging faster than planned | Bus voltage falls to 28.4 V | Load shed begins, payload first | Payload off; loads shed in fixed order | CTG-001, CTG-023 |
| Deep discharge | Bus voltage falls to 27.7 V | EPS safe mode | EPS safe; non-essential loads off | CTG-005 |
| Wheel overheating or failed | Wheel temperature above 65 °C; fewer than two wheels enabled (phase 6) | Wheel disabled; attitude control to Sun-safe | Sun hold on remaining actuators | CTG-007, CTG-002 |
| No telecommand accepted for 24 hours | On-board command-loss timer | Switch to the other transponder | Redundant transponder selected | CTG-003, EMG-004 |
| On-board computer reset | Reboot | Boot loader; beacon report only | Phase-3-like state, application not running | CTG-021, EMG-003 |
| Silent pass | Ground: no lock at predicted acquisition | None (the spacecraft may be healthy) | Unknown | CTG-019 (ground first, then spacecraft) |

*[Source: sim/configs/eosat1/subsystems/fdir.yaml; simulation.yaml eps.bus_protection; subsystems/ttc.yaml cmd_loss_switch_timeout_s; procedure_index.yaml]*

Two features of the table recur through the whole contingency set. First, the spacecraft's response and the ground's recovery are different cards on different timescales: the spacecraft acts in seconds and the ground recovers at the next pass, after diagnosis. Second, the last row has no on-board response at all. Some of the most common anomalies are on the ground, such as a station that did not track or a stale prediction, and the card set must cover the ground segment's failure modes as well as the spacecraft's.

### 12.4.5 Checking the set

A derived card set is checked in four ways before the ORR.

- **Chain check.** Every card names its successor, and every card's entry state matches its predecessor's end state. A contingency card names the card that returns the spacecraft to routine operations.
- **Coverage check.** Every on-board protective action has a recovery card; every commanded mode transition appears in commissioning; every routine activity in the operations concept has a nominal card.
- **Phase check.** Every card states the phases in which it may be used. A card that needs the propulsion armed cannot be used before phase 6; a card that assumes the wheels are enabled cannot be used in LEOP.
- **Validation check.** Every card has been executed against the simulator and the real ground segment, and its validation record is tied to the current configuration (Chapter 7 §7.5).

The successor check is the one most often failed. A procedure written as a manual entry, describing how to do one thing, rarely says what comes next, and a set built from such entries has chains with gaps that only show when the phase is walked from end to end. The end of life is a typical gap: a disposal procedure exists, but the passivation and the checks after it do not. EOSAT-1's set closes it with the end-of-life cards of Chapter 19, which follow the disposal burns (NOM-014).

---

## Summary

| Topic | Key takeaway |
|---|---|
| Two views of a phase | The ground declares phases at polls and reviews; EOSAT-1 holds a phase counter that advances by itself only up to LEOP; phases 5 and 6 are declared by one critical telecommand at the end of LEOP-003 and COM-013 |
| Phase-dependent behaviour | Hardware protections are armed from separation; two attitude rules and the propulsion arm permission wait for phase 6, because their triggers are the normal state of an uncommissioned spacecraft |
| Phase table | Entry criteria equal the previous exit criteria; exit criteria are observable; each phase closes with a card step behind a poll |
| Durations | Set by contacts (20 a day on two stations, about 51 on five), on-board physics, observation windows and decisions; planning values only |
| Reviews | ORR, FRR, LRR before launch; end of LEOP, commissioning result, periodic in-orbit reviews, end of life and close-out after it; the ORR is the last cheap chance to close a gap |
| Card derivation | Phases give LEOP and COM cards; modes, units and routine activities give COM and NOM cards; the FMECA and fault protection give CTG and EMG cards |
| Checking | Chain, coverage, phase and validation checks before the ORR |

---

## Problems

1. **Phase gates.** EOSAT-1 arms its "attitude error above 5° for seven minutes" rule only in phase 6. (a) Describe what would happen during LEOP-005 if the rule were armed from separation. (b) Propose one other rule from the list in §12.1.2 that could reasonably be phase-gated, or argue that none should be.

2. **Early declaration.** During commissioning a team declares phase 6 immediately after COM-005, intending to finish the remaining cards "in routine operations". List three consequences, on board and on the ground, of that decision, and state which line of Table 12.4 or which check of §12.4.5 should have prevented it.

3. **Exit criteria.** Rewrite each of the following as an observable exit criterion with a parameter and a threshold: (a) "the spacecraft is power-positive"; (b) "the clock is set"; (c) "the payload works"; (d) "the link is verified".

4. **Contact arithmetic.** Using the two-station figures of §12.2.3, estimate the number of contacts available in the first 24 hours of LEOP and the longest time the spacecraft will be out of contact. If LEOP-001 to LEOP-007 each need one contact and LEOP-005 needs a further two to observe the detumble, what is the earliest the phase-5 declaration can be sent? State your assumptions.

5. **ORR evidence.** You are the outside reviewer at a CubeSat team's ORR. The team says, "All our procedures were reviewed by the whole team." Using Table 12.4 and Chapter 7 §7.5, write three questions that test whether that statement amounts to validation.

6. **Card chain.** A partner spacecraft has no GPS receiver and determines its orbit from two-line elements published after launch. Rewrite the last two links of the LEOP chain of Figure 12.1 for that spacecraft, giving each card's objective, entry state and end state.

7. **FMECA to card.** A failure mode in the FMECA reads: "Battery heater stuck on; battery temperature rises over several orbits; effect: accelerated degradation." Using the three questions of §12.4.4 and the battery temperature rules of the EOSAT-1 protection table (heater set to automatic below 1 °C, heater off above 42 °C, payload off above 50 °C), decide whether this needs a contingency or an emergency card, write its trigger, and name the state the spacecraft is in when the card starts.

8. **Derivation exercise.** EOSat-3U (*Concurrent Spacecraft Design*) has no propulsion, no GPS receiver, no cooled detector and no redundant transponder or computer. Starting from Table 12.5 and the card lists in Appendix A, derive EOSat-3U's card set: list each EOSAT-1 card you remove, each you keep, and each you must add or rewrite, with a one-line reason for each decision.

---

## References

1. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 6 March 2009, §4.4 (project phases and reviews). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.6.2, 5.8.2.4 and 7.5–7.7. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §3.8 (Project Phase E: Operations and Sustainment). US government work. [https://www.nasa.gov/reference/3-8-project-phase-e-operations-and-sustainment/](https://www.nasa.gov/reference/3-8-project-phase-e-operations-and-sustainment/)
4. ESA, "Liftoff!" (web page on the launch and early orbit phase at ESOC), European Space Agency. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
5. Doyon, M., Abbasi, V., Saad, K. and Côté, S., "Operational Highlights from Canada's Flagship RADARSAT Constellation Mission (RCM)", *SpaceOps 2023*, Dubai, paper ID 420, 2023. [https://publications.spaceops.org/2023/download_by_id.php?id=0420](https://publications.spaceops.org/2023/download_by_id.php?id=0420)
6. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 15, 16 and 18.
