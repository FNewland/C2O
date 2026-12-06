# Chapter 13 — Preparing the Team: Validation, Training and Simulation Campaigns

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clauses 5.4 (mission operations data validation), 5.5 (operations teams build-up and training), 5.6 (operational validation) and 5.7 (operational configuration management); NASA Goddard GSFC-STD-1000 Rev. I ("GOLD Rules"), rules 1.08, 1.43, 3.05, 3.10, 3.11 and 3.14. This chapter builds on procedure validation in Chapter 7 §7.5, on the operational readiness review in Chapter 12 §12.3.2, and on the verification and validation of *Concurrent Spacecraft Design* Chapter 14. The design walk-through of that book's Chapter 19 rehearses operations to improve a design; this chapter prepares a team to fly one.

No member of a LEOP team has flown the spacecraft before. The spacecraft has never been in orbit, the procedures have never been executed against it there, and the team may never have worked together under pressure. Everything a team can know about its first pass it must learn beforehand, on the ground. This chapter describes the three preparations that make a team ready, as an operations activity rather than as a classroom exercise: the validation of the operations products against representative models of the spacecraft, the training and certification of each controller for a position, and the simulation campaign in which the whole team flies the mission, nominal and failed, before it is allowed to fly it for real. The evidence these preparations produce is what the operational readiness review examines.

## Learning objectives

By the end of this chapter, you will be able to:

1. Distinguish the validation of operations products, the training of people and the operational validation of the whole system, and name the evidence each produces
2. Design a position-based training and certification path for a small operations team, including currency and recertification
3. Plan a simulation campaign that exercises every LEOP, critical and contingency card at least once, and justify the number and kind of simulations
4. Explain the role of the simulation officer and the separation of truth from telemetry in a simulation
5. Turn simulation findings into tracked changes to procedures, plans, fault protection and training

---

## 13.1 Three kinds of readiness

ECSS-E-ST-70C separates the preparation of operations into activities that a small team tends to run together, and it is worth keeping them apart because each answers a different question (Table 13.1).

**Table 13.1** — The three preparations for operations, the question each answers, and its evidence. Clause numbers are those of ECSS-E-ST-70C.

| Preparation | Question | What is tested | Evidence | ECSS-E-ST-70C |
|---|---|---|---|---|
| Validation of operations products | Are the database, procedures, displays and flight dynamics products correct for this spacecraft? | The products, against representative models of the spacecraft | Validation records per product, tied to a configuration | 5.4 |
| Training and certification | Can each person do their job at their position? | People | Training plan; training records; certification per position | 5.5 |
| Operational validation | Do people, products and ground segment work together, in a realistic operational context? | The whole operations system | Simulation and rehearsal reports; open-item list | 5.6 |

*[Source: ECSS-E-ST-70C clauses 5.4.2, 5.5.2, 5.6.2]*

The order matters. Training on unvalidated procedures teaches people the wrong thing; running a simulation campaign with untrained people tests only whether they can learn under pressure. In practice the three overlap (early simulations find procedure errors, and procedures are validated partly by flying them in simulations), but each needs its own record.

---

## 13.2 Validating the operations products

### 13.2.1 What is validated, and against what

The operations products are everything the team flies with: the mission database (every telemetry parameter with its calibration and limits, every telecommand with its parameters and verification), the procedures and cards, the displays, the on-board control procedures and time-tagged sequences, the flight dynamics products, the planning rules, and the on-board fault-protection configuration that the ground must know about.

ECSS-E-ST-70C asks that these products be validated with test tools representative of the space segment design, and notes that the main test tool is an operational simulator. Validation against the flight spacecraft itself, during integration, is the strongest form: the agencies call these system validation tests, in which the operations team sends its own procedures from the control centre to the spacecraft on the ground.

*[Source: ECSS-E-ST-70C clause 5.4.2 b and its note]*

Chapter 7 §7.5 describes the levels of procedure validation, from desk check to rehearsal, and the validation record. This section adds the system view: the products must be validated *together*. A procedure that is correct against the database is still wrong if the display it names does not show the parameter it verifies, or if the planning rule that schedules it places it in eclipse.

### 13.2.2 End-to-end tests

An end-to-end test proves that the whole chain works: a telecommand composed at a console, uplinked through a station, executed by the spacecraft (or a flight-representative model), and answered with telemetry that reaches the console, the archive and the trending tools. NASA Goddard's design rules ask for system end-to-end testing in the final flight configuration, from the instrument's input through the spacecraft to the command and telemetry ground system, and for a demonstration before flight of software uploads from the control centre to the spacecraft for any software that might realistically change in flight.

*[Source: GSFC-STD-1000 Rev. I, rules 1.08 and 1.43]*

For a small mission the end-to-end test is often the first time that the station, the mission control system and the spacecraft meet. It finds the faults that no single test can: a frequency entered with the wrong offset, a database field whose byte order differs from the flight software's, a report that the archive drops because it was never declared. These are cheap to fix on the ground and very expensive in orbit.

### 13.2.3 Validation for EOSAT-1

The EOSAT-1 products are validated against the open simulator, which plays the role of the operational simulator: it runs the same database and flight-software command routing as the mission control system expects, and the cards are flown on it end to end. Chapter 7 §7.5.3 describes the automated checks and the flights.

A team using a simulator in this role must be honest about what it has validated. A procedure flown on a simulator is validated against the simulator's model of the spacecraft, and the model is only as good as the information put into it. Three things in particular cannot be validated on a software simulator alone:

- **The radio link.** The simulator models the link budget, but not the real station's pointing, the real Doppler or the real interference environment. Only an end-to-end test with the real station, and in the end the first pass, validates those.
- **Thermal and power behaviour over long periods.** The models are tuned to analysis. Commissioning (Chapter 15) measures the real values and replaces the predictions as the baseline.
- **Unit behaviour outside its data sheet.** A wheel's real friction, a tracker's real blinding, a cooler's real settling time are learned in orbit.

The simulator remains the right tool, provided that the team records, for each card, what it was validated against, and plans the first in-orbit execution of each card as the final step of its validation.

---

## 13.3 Training and certification

### 13.3.1 What the standard asks

ECSS-E-ST-70C asks that the operations teams be assigned and trained so that they are familiar with the mission; that the training be documented in an operations training plan; that it comprise theoretical and practical training including realistic simulations; and that training records be kept for each team member. It also asks that new team members, arriving after operations have begun, undergo formal training and operational exercises in a test environment before they work autonomously. Operational validation then demonstrates, among other things, that all operations and maintenance personnel are qualified.

*[Source: ECSS-E-ST-70C clauses 5.5.2 c–f, 5.6.2 a, 5.7.2 f]*

The standard does not prescribe a certification scheme. Agencies and operators define their own. The scheme below is one that a small team can run.

### 13.3.2 A position-based path

Training is organised by position, because a controller is certified to sit at a particular console rather than to "know the spacecraft" in general. Table 13.2 sets out a path in six stages for the seven EOSAT-1 consoles.

**Table 13.2** — A position-based training and certification path for an EOSAT-1 controller. Illustrative; each mission sets its own content and durations.

| Stage | Content | Method | Exit test |
|---|---|---|---|
| 1. Mission knowledge | Mission objectives, orbit and contacts, spacecraft modes, the subsystem of the position from the operator's view, the phase table | Reading (Chapters 2, 3 and 12), briefings by the design team | Written or oral check against the position's questions |
| 2. Tools | The mission control system displays, limits and alarms of the position; the command stack; the archive and trending tools; the voice loops | Hands-on sessions on the simulator | Find, plot and explain any parameter of the position within a set time |
| 3. Procedures | Every card the position leads or supports: read, walk through step by step, then fly on the simulator alone | Self-study, walk-throughs with a certified controller, part-task simulator runs | Fly each nominal card of the position without error; state the trigger of each contingency card |
| 4. Integrated simulations | Full-team simulations with injected failures (§13.4) | The simulation campaign | Satisfactory performance in a set number of simulations, judged by the Flight Director and the simulation officer |
| 5. Certification | Formal sign-off for the position | Review of the record by a certified controller of the position and the Flight Director | Certification entered in the training record |
| 6. Currency | Refresher simulations; recertification after changes or long absence | Scheduled simulations; change briefings | Participation record; re-test where the position's cards changed |

Stage 3 is where the card format pays off. A controller who has flown every card of the position on the simulator has also checked every card: training and validation reinforce each other, and a trainee's question ("why do we wait 30 s here?") is often the first sign that a card is unclear.

### 13.3.3 What certification certifies

A certification is a statement that a named person can do named things at a named console. Writing the statement down makes it testable. Table 13.3 gives an example for the Power & Thermal console of EOSAT-1.

**Table 13.3** — Example certification criteria for the Power & Thermal console. Each line is demonstrated in a simulation or by oral examination.

| # | The controller can… |
|---|---|
| 1 | State the bus protection ladder in order (under-voltage flag and start of load shed at 28.4 V, EPS safe mode at 27.7 V, attitude control safe mode at 26.1 V) and what each step removes |
| 2 | Predict the state of charge at eclipse exit from the entry value, the load and the eclipse length (Chapter 16 §16.3.5), and recognise a prediction error larger than a few percent |
| 3 | Fly the power and thermal cards of commissioning (COM-001, COM-002) and of routine operations (NOM-010) without error |
| 4 | Recognise the triggers of the under-voltage, EPS safe mode, over-current, battery and array cards, and make the first call on the loop in the standard form (Chapter 5 §5.6) |
| 5 | Explain to the Flight Director, in one sentence, the power cost of a request from another position (a payload capture, a dump at the high rate, an iodine reservoir warm-up) |
| 6 | Hand over the console using the handover brief (Chapter 5 §5.8), including open anomalies and the next eclipse |

*[Source: simulation.yaml eps.bus_protection; procedure_index.yaml]*

Two features of the table generalise to every position. It tests decisions as well as actions (lines 2 and 5), because most errors at a console are errors of judgement rather than of keystrokes. It also includes the human interfaces (the loop call and the handover), because a controller who cannot pass information on is not ready, however much they know.

### 13.3.4 Currency and recertification

Skills fade: a controller certified before LEOP who next sees the manoeuvre card eight months later, during a conjunction, is no longer current on it. A team stays current by keeping to the following rules:

- **Refresh before rare critical events.** A manoeuvre campaign, a software upload or the end-of-life disposal is preceded by a simulation of it, with the people who will fly it.
- **Retrain on change.** When a card, a limit or a fault-protection rule changes, everyone who uses it is briefed and, for a significant change, flies the new version on the simulator before using it (Chapter 7 §7.6).
- **Train newcomers to the same standard.** A controller who joins in routine operations follows the same path, with integrated simulations scheduled for them, before working autonomously.

### 13.3.5 Small teams

A university team of five cannot train two controllers per console for seven consoles, but it can do the following instead.

- **Certify each person for several duties.** Each person is certified for two or three positions, and the LEOP rota is built so that every console is covered by at least two certified people across the shifts (Chapter 12, Table 12.4, line 4). The rules for combining positions in Chapter 4 §4.6 apply to certification as well: certify the combinations that will be flown.
- **Make the Flight Director a trained role.** The Flight Director on a small team is often the most senior engineer, and the temptation is to assume the role comes naturally, but polling, holding, listening without commanding, and keeping the clock in view are learned behaviours (Chapter 5 §5.7).
- **Keep a personal logbook during training.** Each trainee records decisions, questions and reflections after each simulation, for their own use. The logbook is kept apart from the operations log (Chapter 11 §11.5.4) and nobody else reads it, so the trainee can use it to note what they do not yet understand.

---

## 13.4 Simulation campaigns

### 13.4.1 Why agencies simulate

A simulation campaign is a series of real-time exercises in which the operations team flies the mission from its own control room, at its own consoles, with its own procedures, against a simulator that plays the spacecraft and the ground stations, while a separate team injects failures. It is the only preparation that tests people, products and ground segment together in a realistic context, which is what ECSS-E-ST-70C means by operational validation: simulations and rehearsals in which the operations teams execute nominal and contingency scenarios.

*[Source: ECSS-E-ST-70C clause 5.6.2 b]*

Agencies spend heavily on it. ESA's operations centre describes campaigns of dozens of real-time scenarios before each launch or critical operation, and its engineers speak of sometimes 15 simulations before a real launch. The campaign has two purposes that are easy to confuse. The first is to train the team for the failures that might happen: ESA's head of mission operations has said that "95% of what we exercise will never be applied", and that the value of the trained team shows when the rare crisis comes. The second is to test the plan itself. A former NASA Flight Director, describing shuttle simulations, puts it that the question is whether the plan is a good one, as well as how the team responds to failure. A simulation that ends with "we recovered, but the card was wrong" has done its job.

*[Source: ESA, "Is this the real launch, or is this just fantasy?", 26 November 2020; W. Hale, NASA blog, 16 February 2010]*

### 13.4.2 Kinds of simulation

Simulations differ in what they cover and in how hard they are. NASA Goddard's design rules list the kinds that a flight operations team should take part in before launch, with minimum numbers by mission class. Table 13.4 restates them in this book's words for the lowest mission class, which is the one a university CubeSat resembles most.

**Table 13.4** — Kinds of pre-launch simulation, after GSFC-STD-1000 Rev. I Table 3.10, with the minimum stated there for the lowest mission class (Class D) and the EOSAT-1 cards each would exercise.

| Kind | What it covers | Minimum for Class D | EOSAT-1 cards exercised |
|---|---|---|---|
| End-to-end test | The full command and telemetry chain from control centre to spacecraft | 3 | LEOP-001 (first command), NOM-001, NOM-003 |
| Day in the life | A full day of routine operations, one spacecraft-focused and one instrument-focused | 1 of each | NOM-001 to NOM-012 |
| LEOP | Separation to the end of LEOP, in real time | 2 | LEOP-001 to LEOP-007 |
| Critical operations | Each planned critical operation (for example a deployment, the first burn) | Each at least once | LEOP-004, COM-010, NOM-006, NOM-013 |
| Contingency operations | Each contingency or critical operation under failure | Each at least once | The CTG and EMG cards, grouped into scenarios |
| Flight system operation | Hours of operating the flight system with the spacecraft during integration | 200 hours | Any |

*[Source: GSFC-STD-1000 Rev. I, rule 3.10 and Table 3.10; the higher classes require more of each, and two simulations of each critical and contingency operation, one of them in LEOP]*

The same rules recommend a long, uninterrupted, failure-free test of the integrated flight software and ground system, using flight-like day-in-the-life scenarios: 36 hours as a minimum for the lowest class. Its purpose is different from a simulation's: it proves that the system runs for a day and a half without a fault that nobody injected.

*[Source: GSFC-STD-1000 Rev. I, rule 3.11]*

### 13.4.3 The simulation team

A simulation needs two teams. The operations team sits at its consoles and sees only telemetry, exactly as in flight. The simulation team (at ESA, a small group of simulation officers; at NASA, a simulation supervisor and the simulation team) sits apart, sees the truth, and decides what goes wrong and when. Chapter 4 §4.2.6 describes the room.

The separation of truth from telemetry is the heart of the method. The simulation officer knows that the battery cell has failed; the Power & Thermal controller sees a battery voltage that is a little low for the state of charge, and must work out the rest. A simulation in which the operations team can see the injected fault, or guess it from the simulation officer's behaviour, trains nothing.

Public accounts of agency practice describe the simulation officer's craft consistently:

- **Failures test the team but leave it a way out.** For SMART-1, ESA described about ten simulations before launch, attended by the whole operations team, in which simple failures were handled with the contingency procedures and harder ones escalated to a joint decision of the Flight Operations Director and the Mission Director. NASA's simulation supervisors looked for combinations of problems that pushed the team to the edge of failure, but avoided scenarios with no way out.
- **Some injects teach priorities.** One shuttle ascent simulation packed 47 malfunctions into ten minutes, to teach the team to separate the problems that would kill them now from those that could wait.
- **People and the ground fail too.** The Sentinel-2C simulations in 2024, for a team of over 40, included corrupted data, lost ground stations, absent staff, instrument and transmission failures, debris alerts needing collision-avoidance readiness, and a simulated fire that forced the team out of the control room.
- **Injects stay within safety.** NASA banned simulated medical emergencies in its control centre after a note telling a controller "you are having a heart attack" led a colleague to call the emergency services.

*[Source: ESA, "SMART-1 simulation campaign", 13 August 2003; ESA, "Sentinel-2C operators complete final rehearsals", 3 September 2024; W. Hale, NASA blog, 16 February 2010]*

The campaign usually ends with a dress rehearsal that is as close to the real event as possible. For Sentinel-2C the operations centre rehearsed the full countdown and launch with the launch team at the launch site, receiving live signals from the satellite through its umbilical connection.

### 13.4.4 Designing a campaign

A campaign is designed backwards from the operational readiness review. The ORR wants to know that every LEOP card has been flown in order, that every critical operation and every contingency card has been exercised, and that every console is covered by certified people (Table 12.4, lines 2–4). The campaign is the plan that produces that evidence.

The campaign is shaped by the following principles.

1. **Build a coverage matrix.** List the cards down one side and the planned simulations across the top, and mark which simulation exercises which card. A card with no mark is not covered. Contingency cards are grouped into scenarios by phase: a silent first pass belongs in a LEOP simulation; a wheel failure belongs in commissioning or routine operations.
2. **Progress from nominal to failed.** The first simulation of each phase is nominal, so that the team learns the sequence and the procedures are checked. Single failures follow, then combinations, then a dress rehearsal.
3. **Include the ground and the people.** A station that does not track, a stale orbit prediction, a mission control server that restarts, a controller who goes home ill: these are as likely in a real LEOP as a spacecraft failure, and the card set covers several of them.
4. **Leave time to fix.** A campaign that ends the week before the ORR leaves its findings open at the review. The last simulation should be at least a few weeks before the ORR, so that procedure changes can be made, validated and briefed.

Table 13.5 sketches a campaign for EOSAT-1 that meets the minima of Table 13.4.

**Table 13.5** — An illustrative simulation campaign for EOSAT-1. Each simulation is a real-time exercise of one or more shifts.

| # | Simulation | Phase | Main cards | Example injects |
|---|---|---|---|---|
| 1 | LEOP, nominal | LEOP | LEOP-001 to LEOP-003 in flight order | None |
| 2 | LEOP with failures | LEOP | LEOP cards; CTG-019, CTG-021, CTG-001 | Silent first pass from a stale prediction; application boot failure; slow detumble draining the battery |
| 3 | Commissioning, nominal | Commissioning | COM-001 to COM-013 (compressed) | None |
| 4 | Commissioning with failures | Commissioning | COM cards; CTG-007, CTG-008, CTG-004 | Wheel over-temperature in the spin-up test; tracker blinded during calibration; cooler not reaching set-point |
| 5 | Day in the life, spacecraft | Routine | NOM-001, NOM-007, NOM-008, NOM-009, NOM-010, NOM-012 | Station outage; handover during an open anomaly |
| 6 | Day in the life, instrument | Routine | NOM-002, NOM-003, NOM-011 | Store fill; corrupted product (CTG-015) |
| 7 | Manoeuvre | Routine | NOM-004, NOM-013; CTG-028 | Burn abort on attitude error; under-performance |
| 8 | Contingency marathon | Any | CTG and EMG cards not yet covered | Cascades: under-voltage leading to a safe mode; reboot during a dump |
| 9 | LEOP dress rehearsal | LEOP | All LEOP cards; NOM-012 at shift change | At the simulation officer's discretion |

### 13.4.5 From findings to changes

Every simulation produces findings: a card step that could not be verified, a display that did not show what the card needed, a decision that took too long, a handover that lost information. Each finding is logged with an owner and becomes one of four kinds of change (Chapter 11 §11.7):

- a **procedure** change, validated and briefed before the next simulation that uses the card;
- a **fault-protection or limit** change, agreed with the design team;
- a **plan or staffing** change, such as a longer pass allocation or a different rota;
- a **training** change, such as a refresher on a card or a position.

A short debrief after each simulation, while memories are fresh, captures the findings. The debrief reconstructs what happened from the record (the log, the command history, the alarm history, the loop recordings) before anyone discusses why. The campaign report, listing every finding and its disposition, is the main evidence at the ORR.

### 13.4.6 The limits of simulation

A simulation campaign trains the team on the simulator, and the risk is that the team learns the simulator rather than the spacecraft: its timing, its quirks, the kind of failure its injection menu offers. To reduce the risk, the simulation team varies its injects and their timing, so that no scenario can be recognised from its first symptom. The simulator is checked against the spacecraft's integration test data wherever possible, and its known differences are written down and briefed. The team is also reminded, in the briefing before LEOP, that the real spacecraft will do at least one thing that no simulation did. No campaign can show the team everything; its purpose is to make a team that can handle what it has not seen.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Three preparations | Validate the products (ECSS-E-ST-70C 5.4), train and certify the people (5.5), validate the whole system operationally (5.6); keep a record for each |
| Product validation | Against representative models, ideally the flight spacecraft; end-to-end tests in flight configuration; record what each card was validated against; the first in-orbit execution completes validation |
| Training | Position-based path: knowledge, tools, procedures, integrated simulations, certification, currency |
| Certification | A written statement of what a person can do at a console, testing decisions and human interfaces as well as actions |
| Simulation campaigns | Train the team and test the plan; nominal, LEOP, day-in-the-life, critical and contingency simulations; minima in GSFC-STD-1000 Table 3.10 |
| Simulation team | Sees the truth; the operations team sees only telemetry; injects test the team, teach priorities, include the ground and people, and stay within safety |
| Findings | Each becomes a procedure, protection, plan or training change with an owner; the campaign report is the main ORR evidence |

---

## Problems

1. **Three preparations.** For each of the following, say whether it is product validation, training or operational validation, and what record it produces: (a) flying NOM-003 on the simulator to check that every verification is visible on the payload display; (b) a new Payload controller flying NOM-003 alone; (c) the whole team flying a day in the life with a station outage injected.

2. **What the simulator cannot validate.** List three steps of the EOSAT-1 LEOP cards (Chapter 14) whose validation cannot be completed on the simulator, and say how and when each will be validated.

3. **Certification criteria.** Write a certification table in the style of Table 13.3 for the TT&C console, with five or six lines. Include at least one line that tests a decision and one that tests a human interface.

4. **Rota.** A team of six people must staff the seven EOSAT-1 consoles round the clock for a three-day LEOP in three eight-hour shifts, using the combinations of Chapter 4 §4.6. Propose a certification plan (who is certified for which consoles) and a rota that keeps every console covered by a certified person on every shift. What is the weakest point of your plan?

5. **Coverage matrix.** Build the coverage matrix for Table 13.5 for the seven LEOP cards and the contingency cards CTG-001, CTG-003, CTG-019, CTG-021 and EMG-003. Which cards are exercised only once? Propose one change to the campaign that exercises each at least twice without adding a simulation.

6. **Inject design.** Design one inject for Simulation 4 that tests the separation of truth from telemetry: describe what the simulation officer does, what the operations team first sees, which card they should reach, and the decision you want to observe.

7. **Campaign timing.** Launch is in 20 weeks, the ORR in 12. Each simulation needs a day to prepare, a day to run and two days to process findings, and the simulation team can run at most one simulation a week. Schedule the nine simulations of Table 13.5 and decide which to drop or merge if the simulator is delivered four weeks late.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.4.2, 5.5.2, 5.6.2 and 5.7.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000, Rev. I), NASA, 19 August 2025, rules 1.08, 1.43, 3.05, 3.10 (Table 3.10), 3.11 and 3.14. US government work. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
3. ESA, "Is this the real launch, or is this just fantasy?" (web article), European Space Agency, 26 November 2020. [https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy](https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy)
4. ESA, "SMART-1 simulation campaign" (web article), European Space Agency, 13 August 2003. [https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign](https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign)
5. ESA, "Sentinel-2C operators complete final rehearsals" (web article), European Space Agency, 3 September 2024. [https://www.esa.int/Enabling_Support/Operations/Sentinel-2C_operators_complete_final_rehearsals](https://www.esa.int/Enabling_Support/Operations/Sentinel-2C_operators_complete_final_rehearsals)
6. Hale, W., post on simulations and the simulation supervisor, *Wayne Hale's Blog*, NASA Blogs, 16 February 2010. [https://blogs.nasa.gov/waynehalesblog/2010/02/16/post_1266353065166](https://blogs.nasa.gov/waynehalesblog/2010/02/16/post_1266353065166)
7. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 14 and 19.
