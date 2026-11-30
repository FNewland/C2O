# Chapter 15 — Commissioning

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clauses 5.8.2.2 and 5.8.2.4 c (commissioning operations and the commissioning report) and 7.6 (Phase E1). This chapter starts from the exit state of LEOP (Chapter 14) and applies the card-chain method of Chapter 12 §12.4. It uses the calibration and limit concepts of Chapter 6, the trending of Chapter 11, and the in-orbit verification and FDIR design of *Concurrent Spacecraft Design* (Chapters 14 and 18). It prints the thirteen commissioning cards.

LEOP proves that the spacecraft survived, and commissioning proves that it works. At the end of LEOP EOSAT-1 holds the Sun on its magnetorquers, with its reaction wheels disabled, its star trackers and gyros off, its high-rate antenna stowed, its fault protection partly disarmed and its payload dark. At the end of commissioning it points its imager at the Earth on four wheels to a few hundredths of a degree, downlinks at 128 kbit/s, protects itself with every rule armed, and has delivered a calibrated image. Between the two, each unit is switched on, exercised and measured, one card at a time, in an order fixed by what depends on what. This chapter explains that order, the purpose and main decision of each of the thirteen cards, the baselines that commissioning hands to routine operations, and how commissioning is closed.

## Learning objectives

By the end of this chapter, you will be able to:

1. State the three outputs of commissioning (verified units, baselines and a flight configuration) and the evidence that closes the phase
2. Justify the commissioning order of EOSAT-1 from the dependencies between power, attitude actuators, sensors, link, data handling, fault protection and payload
3. Explain the purpose and principal decision of each commissioning card, including the irreversible and the deliberately disruptive steps
4. Compile the contents of a commissioning report and explain how its baselines are used in routine operations
5. Decide how to respond when commissioning finds a unit that does not meet its specification

---

## 15.1 What commissioning is for

### 15.1.1 Three outputs

Commissioning produces three things, and a team that aims only at the first misses the value of the others.

- **Verified units.** Every unit is switched on in orbit, exercised in each mode it will use, and shown to work. This is the in-orbit end of the verification programme of *Concurrent Spacecraft Design* Chapter 14: what was verified by test on the ground is checked again in the environment it was designed for.
- **Baselines.** Every check records what normal looks like for this spacecraft in orbit: the bus voltage under load, the temperature of each zone through a sunlit arc and an eclipse, the speed and current of each wheel, the link margin at each station and elevation, the dark signal of the detector. These values become the reference against which every later trend is read (Chapter 11 §11.3), and they replace the predictions that the operations products were built on.
- **A flight configuration.** The on-board fault protection is inventoried and tested, the limits in the mission control system are checked against measured values, the calibrations are confirmed against known states (Chapter 6 §6.2.3), the housekeeping configuration is set for routine operations, and the configuration is recorded with its version.

The phase closes when all three are complete, the commissioning report is written, and the commissioning closure card has polled every position and declared mission phase 6.

### 15.1.2 Why it is slow

Commissioning is deliberately slower than it could be. A spacecraft that has survived LEOP holds a safe state indefinitely, so there is no hurry, and the cost of a mistake is high: a payload that is switched on before the power system is understood, or a fault-protection rule that is armed before its threshold has been checked against real telemetry, can turn a working spacecraft into an anomaly. EOSAT-1's cards build in the time: the power checkout requires two full orbits of continuous telemetry after LEOP before it starts, the thermal verification a full sunlit-and-eclipse cycle, the link verification passes over more than one station, the payload calibration an overpass of a calibration site. Chapter 12 §12.2.3 gives the planning duration as two to four weeks.

---

## 15.2 The order of commissioning

### 15.2.1 Dependencies

The commissioning order follows the dependency rule of Chapter 12 §12.4.2: a unit is commissioned after everything it depends on and before everything that depends on it.

- **Power and thermal first.** Every other unit draws on them, and a power system that is not understood makes every later measurement ambiguous.
- **Attitude actuators, then sensors, then modes.** For EOSAT-1 the reaction wheels are enabled and tested before the gyros are calibrated, because the gyro calibration needs the body rates below 0.10 °/s, and the magnetorquer-only Sun hold that LEOP leaves hunts at 0.1–0.4 °/s. The wheels settle the spacecraft enough for the calibration. The mode transitions come after both, because they need calibrated sensors and working actuators.
- **Link and data handling.** The high-rate antenna is deployed and every rung of the rate ladder measured; the on-board computer is checked, including a deliberate excursion to its safe mode and back.
- **Fault protection.** The protection stack is inventoried and tested once the units it protects are known to work and their telemetry is calibrated.
- **Payload last.** It is switched on, cooled, used for first light, and calibrated, in that order.
- **Closure.** A consolidated read-back of the whole spacecraft and the declaration of the nominal phase.

*[Source: procedures COM-003 and COM-004 preconditions (rate gate 0.10 °/s; magnetorquer hold 0.1–0.4 °/s); procedure_index.yaml]*

### 15.2.2 The running order

Table 15.1 lists the commissioning cards in the order they are flown. As in LEOP, the flight order differs from the numerical order in two places: the wheels (COM-004) come before the sensor calibration (COM-003), for the reason above; and first light (COM-012) comes before calibration (COM-011), so that the whole imaging chain (capture, storage and downlink) is proven before effort is spent calibrating it.

**Table 15.1** — EOSAT-1 commissioning cards in flight order. Call-signs as printed on the cards: FD, SYS (FDIR / Systems), EPS/TCS (Power & Thermal), FDYN (Flight Dynamics, AOCS), TT&C, PAY (Payload Operations).

| Order | Card | Objective | Lead (support) | Leaves the spacecraft with |
|---|---|---|---|---|
| 1 | COM-001 | Power system checkout | EPS/TCS | No change; power baseline |
| 2 | COM-002 | Thermal control verification | EPS/TCS | Battery and computer heaters on, under thermostat control |
| 3 | COM-004 | Reaction wheel checkout | FDYN | Four wheels enabled; wheel-controlled nominal mode |
| 4 | COM-003 | Attitude sensor calibration | FDYN | Gyros calibrated; star tracker in the loop |
| 5 | COM-005 | Attitude mode transitions | FDYN | Nominal mode latched; transitions documented |
| 6 | COM-006 | Link verification | TT&C (EPS/TCS) | Antenna deployed; both transponders measured; routine rung |
| 7 | COM-007 | On-board computer checkout | SYS | Nominal mode re-verified; watchdog enabled |
| 8 | COM-008 | Fault-protection configuration | SYS (EPS/TCS) | No change; protection inventoried and tested |
| 9 | COM-009 | Payload power-on | PAY (EPS/TCS) | Payload in standby |
| 10 | COM-010 | Focal-plane cooler activation | PAY (EPS/TCS) | Cooler running; focal plane at set-point |
| 11 | COM-012 | First light | PAY (FDYN, TT&C) | First image downlinked; payload in standby |
| 12 | COM-011 | Payload calibration | PAY (FDYN) | Calibration products stored for the dump |
| 13 | COM-013 | Commissioning closure and nominal declaration | FDYN (EPS/TCS) | Phase 6; the routine state |

*[Source: card next_card and entry/exit fields; procedures/procedure_index.yaml]*

Four of the thirteen cards end in exactly the state they started from. They measure, test and restore: the power checkout, the fault-protection test, and, in effect, the computer checkout and the mode transitions. A card that tests something disruptive (a load-shed latch, a safe-mode excursion) and restores the entry state before it ends leaves the next card a known starting point.

---

## 15.3 Platform commissioning

### 15.3.1 Power system (COM-001)

The power checkout measures the bus voltage and its regulation, the battery voltage and state of charge, the arrays in sunlight at different Sun angles, the discharge through an eclipse and the recovery after it, the power budget against the prediction, and the bus's response to a load step.

Its main product is the power baseline. The simulator's closure analysis predicts an orbit-average generation of about 45–47 W against a nominal load of about 23 W; commissioning replaces the prediction with the measured value, and from then on the eclipse-exit calculation of Chapter 16 §16.3.5 uses the measured load and depth of discharge. A measured margin well below the prediction is a finding for the design team and a constraint for the planners, and it is better found now than in the first month of imaging.

The card starts only after two full orbits of continuous telemetry since LEOP and with the state of charge above 70 %. It ends with every line it touched restored.

*[Source: procedure COM-001; number log (Power profiles)]*

{{card COM-001}}

### 15.3.2 Thermal control (COM-002)

The thermal verification records every monitored zone through a full sunlit arc and a full eclipse, tests the battery and computer heater circuits, checks the thermostat settings, and confirms the interface to the focal-plane cooler before the payload is powered.

Each heater test begins by establishing the state of the heater line (on or off, and why) before anything is commanded. A test that toggles a heater without knowing its starting state may end with it off when it was needed on, and LEOP may have switched a heater line on for cause. The card ends by leaving both heater lines on with the heaters under thermostat control: the configuration for the rest of the mission, so that any later heater command finds its line already powered.

{{card COM-002}}

### 15.3.3 Reaction wheels (COM-004)

The wheel checkout enables the four wheels, commands the wheel-controlled nominal mode out of the LEOP Sun hold, records the baseline speeds, spins each wheel up and down in turn, checks the wheel temperatures, and tests a momentum dump.

Enabling the wheels is a change of control authority: from here the attitude is held by the wheels and the magnetorquers only unload them. The card therefore checks the body rates and the state of charge before it starts, and each wheel's test is verified before the next. The baselines it records (speed response, current at speed, temperature) are the values against which the wheel anomaly card (CTG-007) will later judge a wheel that is "drawing more current than usual". The dump test is the first proof that the magnetorquers can unload the wheels, which routine operations depend on (Chapter 16 §16.3.9).

{{card COM-004}}

### 15.3.4 Attitude sensor calibration (COM-003)

With the wheels holding the spacecraft steady, the sensor card brings the three gyros on line, brings a star tracker into the attitude determination loop, waits for the tracker to aid the estimator, records the gyro bias, commands the on-board bias calibration, watches the calibration arc, and confirms that the compensation took effect and that the attitude determination holds for several minutes afterwards.

The tracker is brought into the loop without a mode command: the estimator uses it as soon as it is valid, and commanding a mode change at the same time would confuse the verification. The calibration itself runs on board over a 300 s arc, and the card needs at least 20 minutes of pass remaining so that the whole sequence, including the final determination check, can be watched. The check after the calibration looks past "the command completed" to "the corrected rates are now close to zero when the spacecraft is still", which is what the calibration was for.

{{card COM-003}}

### 15.3.5 Mode transitions (COM-005)

The mode-transitions card is the in-orbit check of the attitude mode table. It commands each transition that the operations concept uses: nominal to fine pointing (through its readiness gate), fine pointing back to nominal, nominal to inertial and back, and the commanded momentum dump with its automatic return. It observes each automatic one: the coarse Sun mode as a hold rather than a destination, and the eclipse handover. It ends by documenting the transition matrix: which transitions were demonstrated, how long each took, and what each looked like in telemetry.

The card states the rule that governs all of EOSAT-1's attitude cards: the ground commands the commanded transitions, waits for and verifies the automatic ones, and never verifies the mode it has just left. It also latches the commanded mode at the start, so that the spacecraft's record of what the ground intends is set before the transitions begin. Several of the observation windows outlast a pass; the automatic transitions continue without the ground and are verified at the next contact.

{{card COM-005}}

### 15.3.6 Link verification (COM-006)

The link card measures the S-band link in every configuration it will be used in. It deploys the high-rate antenna; measures the primary transponder's received signal strength and margin against elevation; baselines each rung of the rate ladder; exercises the ground's rule for the high rung; switches to the redundant transponder, measures it and switches back; tests command throughput; repeats the measurements over a second station on later passes; compiles the link report; and returns the link to the routine rung with the downlink mode released.

The antenna deployment is irreversible and is the gate for the high rung: from this card on, any card that sets the downlink mode can use 128 kbit/s. The switch to the redundant transponder is deliberately disruptive, since the link is briefly lost, and it is done now, in a calm pass, so that the switch has been proven before an anomaly needs it. The baselines it produces are what the link sanity check of Chapter 16 §16.3.8 compares against: a margin reported in routine operations is judged against what this card measured at the same station, rung and elevation rather than against the prediction.

{{card COM-006}}

### 15.3.7 On-board computer (COM-007)

The computer checkout confirms the computer's mode, processor load, memory status, packet counters, services, autonomous housekeeping generation and watchdog, and then takes the computer from its nominal mode to its safe mode and back.

The excursion is the card's main decision. It is a deliberate fault-like transition, made in a calm pass with the whole spacecraft understood, to prove that the recovery path works and to record what the transition looks like in telemetry. The alternative is to discover how the computer behaves in its safe mode during a real anomaly, with less time and less information. The card ends by positively re-verifying the nominal mode.

{{card COM-007}}

### 15.3.8 Fault protection (COM-008)

Before the payload flies, the protection stack must be shown to be configured and alive. The fault-protection card enables and inventories the on-board monitoring service and its definitions, inventories the event-action table that binds monitoring events to recovery actions, reads the fault-protection summary telemetry, and runs a functional test of the commanded load-shed latch.

*[Source: procedure COM-008; monitoring/s12_definitions.yaml (41 definitions); monitoring/s19_rules.yaml (30 event-action rules)]*

The inventory is a comparison: what is on board against what the configuration baseline says should be on board. EOSAT-1's configuration holds 41 monitoring definitions and 30 event-action rules; Appendix B lists them. A missing or disabled rule found now is a configuration error; found after a fault, it is an anomaly report with a cause.

The functional test is chosen to be informative and reversible. A commanded load-shed stage latches, removing loads in the fixed order (first the payload, then the cooler, then the S-band transmitter), and commanding stage zero clears the latch without re-powering anything. The test confirms that each stage sheds what it should and reports what it should, and the card ends with the latch cleared and every line in its entry state. Clearing the latch and re-powering the loads are separate steps by design: a protection that re-powers loads by itself when the ground clears it would undo the protection before anyone has checked why it fired.

Two rules of the protection table stay disarmed until phase 6 is declared at the end of commissioning (Chapter 12 §12.1.2). The card notes them and leaves them disarmed; the declaration arms them.

{{card COM-008}}

---

## 15.4 Payload commissioning

### 15.4.1 Payload power-on (COM-009)

The payload is switched on for the first time in orbit: the line is energised, the payload commanded to standby, the power draw checked against the budget, the electronics health and the data interface verified, and the focal-plane temperature recorded before the cooler is started. The payload is then held in standby for thermal stabilisation.

The preconditions are power preconditions: the platform fully commissioned, the attitude holding in the nominal mode, the state of charge above 75 % and generation above 40 W. Standby adds about 2.4 W; the 15 W cooler follows on the next card. Taking power and data first and cooling second means that a payload fault found here is found with the minimum load on the bus.

*[Source: procedure COM-009; subsystems/eps.yaml payload_standby_power_w, fpa_cooler_power_w]*

{{card COM-009}}

### 15.4.2 Focal-plane cooler (COM-010)

The cooler brings the detector from its uncooled equilibrium to the operating set-point, −15 °C, and holds it there within a band of ±1.5 °C. The card records the starting temperature, starts the cooler, checks its power draw, watches the first five minutes of cool-down and then the settling, confirms that the set-point is reached and stable, and follows the temperature through an eclipse if one falls in the window. The payload reports itself ready when the focal plane is at the set-point; the cooler reaches it in about six and a half minutes from the uncooled state, then settles.

The cooler is the largest switchable load on EOSAT-1, and in routine operations it runs only to prepare for imaging and during it. This card leaves it running for first light, which follows immediately; a later command to standby switches it off again.

*[Source: procedure COM-010 and COM-011 preconditions (set-point and band; time to ready); subsystems/eps.yaml fpa_cooler_power_w]*

{{card COM-010}}

### 15.4.3 First light (COM-012)

First light is the milestone of commissioning, and the card treats it as a test of the whole imaging chain rather than as a photograph. It takes the attitude control to fine pointing and checks the total pointing error against the 0.05° capture gate; confirms the focal plane at its set-point and the payload ready; commands imaging mode and triggers the capture over a known site; confirms the image written to storage; returns the payload to standby; downlinks the product at the high rate over a large-data transfer; and assesses it.

Every link of the chain that routine imaging will depend on is exercised: pointing, thermal readiness, capture, storage, catalogue, the high-rate downlink and the checksum on the ground. The scene is chosen to be easy to assess: a site whose appearance is well known, such as the desert and dry-lake sites used internationally for calibration, among them Libya-4 and Railroad Valley Playa. The card ends with the high rate released, the payload in standby with the cooler off and the attitude control back in its nominal mode, so first light leaves no gate open.

*[Source: procedure COM-012; USGS EROS, Calibration/Validation Test Sites]*

{{card COM-012}}

### 15.4.4 Payload calibration (COM-011)

With the chain proven, the calibration card characterises the detector. It closes the shutter and captures a set of dark frames, which measure the detector's dark signal and fixed-pattern noise at the operating temperature; captures a set of flat-field frames with the on-board lamp; opens the shutter; and, over a calibration site, captures two images at different integration times, which check the detector's linearity and the registration between bands. It returns the payload to standby, restores the nominal integration time, and confirms the products are stored for a dump.

The card shows a pattern worth recognising: it changes several settings (shutter, lamp, integration time, mode), and its end state lists each one restored. A calibration card that leaves the shutter closed or the lamp on produces a very uniform first routine image.

The processing of the calibration data happens on the ground, between passes, and its results (the dark-signal map, the flat field, the radiometric coefficients) go into the ground processing chain and become part of the payload baseline.

{{card COM-011}}

---

## 15.5 Closing commissioning

### 15.5.1 The closure card (COM-013)

The closure card does not commission anything. It reads back the whole spacecraft (attitude, platform and payload) and compares each value with the exit state declared by the card that set it. When every read-back matches, the Flight Director polls every position, and on an all-GO the card sends the declaration of phase 6.

The declaration is the single commanded transition that turns EOSAT-1 into an operational spacecraft. It unlocks the derived nominal spacecraft mode, arms the two phase-gated fault-protection rules, and permits the propulsion to arm (Chapter 12 §12.1.2). The consolidated read-back exists because of those effects: a rule armed against a spacecraft that does not satisfy it will fire, and the read-back is the last check that the spacecraft is in the state the rules expect. The card then holds and hands over to the first routine pass (NOM-001).

{{card COM-013}}

### 15.5.2 The commissioning report

ECSS-E-ST-70C asks for a commissioning report at the end of in-orbit commissioning, and the review that closes the phase is held on it: the commissioning result review in ECSS-M-ST-10C, the flight qualification review in ECSS-E-ST-70C. For a small mission the report is short, but it must contain the items of Table 15.2.

*[Source: ECSS-E-ST-70C clause 5.8.2.4 c and Table 7-5; ECSS-M-ST-10C Rev.1 §4.4]*

**Table 15.2** — Contents of a commissioning report.

| Section | Content | Used later by |
|---|---|---|
| Summary | Phase dates; cards executed; overall result; declaration of phase 6 | The commissioning review |
| Per unit | Each check: the card, the date, the result, the measured values, comparison with prediction and ground test | Anomaly investigation; the design team |
| Baselines | Reference values with their conditions (Sun angle, temperature, mode, station, elevation) | Trending (Chapter 11); the link sanity check and power calculations (Chapter 16) |
| Calibrations | Changes to calibration curves and payload coefficients | The mission database (Chapter 6); ground processing |
| Configuration | Fault-protection inventory and version; limit changes; housekeeping configuration; software versions | Configuration control (Chapter 7 §7.6) |
| Deviations | Units outside specification; accepted degradations; workarounds | Planning constraints; procedure changes |
| Open items | Anomalies not closed, with owners and dates | The anomaly board (Chapter 11 §11.6) |
| Lessons | What the commissioning plan got wrong; changes for the next mission | Lessons learned (Chapter 11 §11.7) |

The baselines are the report's most durable product. They must be recorded with their conditions, because a value without its conditions cannot be compared later: a wheel current at an unknown speed, an array current at an unknown Sun angle, a margin at an unknown elevation. Chapter 11 §11.3.3 explains why trends are read against baselines and not against limits.

### 15.5.3 When commissioning finds a problem

Commissioning exists to find problems, and it usually finds some. A unit that does not meet its specification leaves the team four options, which the commissioning review decides between.

- **Accept the unit as it is.** If the deviation does not affect the mission, record it, adjust the baseline and the limits, and go on.
- **Accept a degraded configuration.** EOSAT-1's design permits fine pointing on three wheels: any three of the four in the pyramid can still control all three axes, and on the simulator three-wheel fine pointing holds about 0.019° against about 0.021° on four. What is lost is the redundancy and the ability to manage wheel speeds in the spare direction, so short-term jitter is worse. The attitude control flags the mode as degraded and still permits imaging in it, so three wheels leave a working spacecraft.
- **Work around it.** Change a procedure, a plan rule or a limit so that operations avoid the problem, for example by scheduling captures away from a tracker blinding window.
- **Repeat or defer.** Repeat the check after a change, or defer the unit's commissioning and declare the spacecraft operational without it, if the mission can start without it.

*[Source: subsystems/aocs.yaml (three-wheel fine-pointing note)]*

Whatever the decision, it is recorded in the report and in the anomaly system, and it flows into the cards. A deviation accepted at commissioning and not reflected in the procedures will surprise the routine team.

---

## 15.6 Contingencies during commissioning

The commissioning cards exercise units for the first time, and each has failure modes that send the team to a contingency card (Chapter 18). Table 15.3 lists the most likely.

**Table 15.3** — Likely commissioning failures and the card that responds.

| During | Failure | Card |
|---|---|---|
| COM-004 | A wheel does not follow its speed command, sticks or overheats | CTG-007 |
| COM-003 | The star tracker does not track, or a gyro misbehaves | CTG-008; CTG-029; CTG-025 |
| COM-005 | The attitude control drops to its safe mode during a transition | CTG-002 |
| COM-006 | The link degrades on a rung or on the redundant transponder | CTG-014; CTG-003 |
| COM-007 | The computer does not return from its safe mode, or resets | CTG-010; CTG-021 |
| COM-008 | A load-shed stage does not clear, or a rule fires during the test | CTG-023; CTG-001 |
| COM-009 to COM-011 | The payload reports a fault, the cooler does not reach its set-point, or the focal plane overheats | CTG-006; CTG-004 |
| Any | A telecommand is refused | CTG-030 |

*[Source: procedure_index.yaml]*

A refused telecommand deserves special mention in commissioning, because many commands are being sent for the first time in orbit. EOSAT-1 refuses a command with a failure report that names the reason (a gate not met, an interlock, a parameter out of range), and the telecommand-rejection card (CTG-030) starts by reading that reason. Most refusals in commissioning are the spacecraft protecting itself correctly from a command sent out of order, and the right response is to find which precondition was missed rather than to send the command again.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Purpose | Verified units, baselines and a flight configuration; closed by the commissioning report and the phase-6 declaration |
| Pace | Deliberately slow: observation windows of whole orbits, several stations, calibration overpasses; two to four weeks for EOSAT-1 |
| Order | Power and thermal; wheels, then sensor calibration, then modes; link; computer; fault protection; payload (power, cooler, first light, calibration); closure |
| Out-of-number order | COM-004 before COM-003 (the calibration needs the wheels' steadiness); COM-012 before COM-011 (prove the chain before calibrating it) |
| Disruptive steps | Redundant transponder switch, computer safe-mode excursion, load-shed latch test: done in calm passes so the paths are proven before they are needed |
| Irreversible steps | Antenna deployment (gates the high rung) |
| Payload | Power and data first, cooler second; first light tests the whole chain; calibration restores every setting it changed |
| Closure | Consolidated read-back against each card's exit state; poll; phase 6 arms the remaining protections and permits propulsion |
| Problems | Accept, accept degraded, work around, or repeat and defer; record the decision and change the cards |

---

## Problems

1. **Order.** A team proposes to fly COM-003 before COM-004 "to calibrate the gyros while the spacecraft is quiet in the Sun hold". Using the preconditions of the two cards, explain why the proposal fails, and what the gyro calibration's verification would show if it were tried.

2. **Disruptive tests.** For the transponder switch in COM-006 and the safe-mode excursion in COM-007, state (a) what could go wrong, (b) why the test is still worth doing in commissioning, and (c) what you would require of the pass in which it is done.

3. **Baselines.** Write the baseline record for one EOSAT-1 reaction wheel after COM-004 as it should appear in the commissioning report: the quantities, the conditions under which each was measured, and why each condition matters for later trending.

4. **First light before calibration.** Give two reasons for flying first light before the payload calibration, and one argument for the opposite order. Which would you choose for a payload whose detector is known to have a high and variable dark signal?

5. **Load-shed latch.** Explain why commanding stage zero clears EOSAT-1's load-shed latch without re-powering the loads. Write the two steps of a recovery card that re-powers the payload after a latched shed, with the verification of each.

6. **The closure read-back.** COM-013's read-back finds the attitude control in the nominal mode but with the commanded mode not latched. What is the risk in declaring phase 6 anyway? Which earlier card should have latched it, and what would you do?

7. **Degraded acceptance.** During COM-004 wheel 3 shows a friction torque twice that of the others but follows its commands. List the information you would put before the commissioning review, the options of §15.5.3, and the procedure and limit changes each option implies.

8. **Report.** Draft the "Deviations" and "Open items" sections of a commissioning report for a spacecraft whose first-light image was good but whose second transponder showed a link margin 6 dB below the first at every elevation.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.8.2.2, 5.8.2.4 and 7.6 (Table 7-5). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 6 March 2009, §4.4. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
3. U.S. Geological Survey, Earth Resources Observation and Science (EROS) Center, "Calibration/Validation Test Sites" (web page). [https://www.usgs.gov/centers/eros/calibrationvalidation-test-sites](https://www.usgs.gov/centers/eros/calibrationvalidation-test-sites)
4. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 14 and 18.
