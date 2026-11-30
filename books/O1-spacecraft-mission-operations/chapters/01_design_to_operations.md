# Chapter 1 — From Design to Operations

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clauses 4 and 5; ECSS-E-ST-70-11C Rev.1 (Space segment operability), clauses 4 and 5.7 and Annex A; NASA Systems Engineering Handbook, §3.8–§3.9 (Phases E and F). This chapter assumes the reader has closed a spacecraft design, ideally with the concurrent-design method of *Concurrent Spacecraft Design*, whose operations chapters (ground segment, operations and FDIR, and the operations walk-through of the design) it builds on. It sets out the operations lifecycle, the activities of the operations team, what operations needs from the design, how the spacecraft passes from the people who built it to the people who fly it, and why this book flies a different spacecraft from the one *Concurrent Spacecraft Design* designed.

A spacecraft design is finished when it passes its reviews. Its operation continues until the last command switches the transmitter off. Between the two lies a change of work, of people and of risk. The design team worked on paper and in models, checked its answers against requirements and could take a week to think. The operations team works in passes a few minutes long, with a vehicle that cannot be touched, and must decide with the information it has. This chapter follows the spacecraft across that boundary. It describes the phases of operations and the activities the operations team carries out in each, explains what "operable" means as a property of the design, lists what the design team must hand over and when, and introduces the two spacecraft of this series: EOSat-3U, the 3U design example of *Concurrent Spacecraft Design*, and EOSAT-1, the 6U Earth-observation CubeSat that this book flies.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the phases of spacecraft operations from pre-launch preparation to disposal, with the purpose, typical duration and staffing of each
2. List the operations engineering activities defined in ECSS-E-ST-70C and identify the product each one delivers
3. Explain operability as a design property and assess a design against the general operability requirements of ECSS-E-ST-70-11C
4. Compile a hand-over list of the documents, data, models and people that the design team must deliver to the operations team, and state when each is needed
5. Compare EOSat-3U and EOSAT-1 and explain what carries over from a design walk-through to the operation of a different spacecraft

---

## 1.1 Two kinds of work

The engineers who specify a spacecraft and the engineers who fly it are often the same people, especially on a small mission, but the work is different in kind.

Design work is analytical and reversible: a budget that does not close is re-run, a requirement is renegotiated, a flaw found at review costs a month, and every decision can be checked before it costs anything. Operations work is real-time and largely irreversible: an accepted telecommand is executed, a burn changes the orbit, a battery taken below its limit is damaged whether or not anyone meant it. Decisions are made against the end of the pass, by a team that sees the spacecraft only through the telemetry it sends.

Three consequences follow, and they run through the whole book.

- **Operations is done by teams.** No one person can watch every subsystem while also deciding and commanding, so the work is split into console positions with defined authority (Chapter 4), coordinated by voice (Chapter 5).
- **Operations runs on written procedures.** Thinking is moved out of the pass into procedures written and validated in advance (Chapter 7); at the console the team executes and verifies.
- **Operations depends on what the design made possible.** The team can see only what the spacecraft telemeters and do only what it accepts as a command (§1.4).

---

## 1.2 The operations lifecycle

A space project's lifecycle is divided into phases, each closed by a review. In the ECSS model, Phases 0 to D take the project from mission analysis to a flight-ready spacecraft, Phase E is utilisation (operations) and Phase F is disposal; the NASA lifecycle uses the same letters for its last two phases. *Concurrent Spacecraft Design* followed the project through the early phases. This book lives in Phases E and F, with one important exception: operations preparation starts long before launch.

*[Source: ECSS-M-ST-10C Rev.1, §4.4 (project phases and reviews); NASA SEH Rev 2, §3.8–§3.9; ECSS-E-ST-70C, clause 7 (ground segment and operations lifecycle)]*

### 1.2.1 The phases

Table 1.1 lists the phases of operations as this book uses them. They follow the agency pattern, scaled to a small spacecraft. Each phase has its own objectives, its own tempo and its own family of procedures; the last column gives the card families of EOSAT-1 that carry each phase out (the card families are introduced in Chapter 7).

**Table 1.1** — The phases of spacecraft operations as used in this book, with the EOSAT-1 card families that carry each one out.

| Phase | Purpose | Typical duration (small LEO spacecraft) | Staffing | EOSAT-1 card families | Chapter |
|---|---|---|---|---|---|
| **Pre-launch preparation** | Produce and validate the operations products; build and train the team; validate the ground segment | 6–18 months before launch | Core team, part-time rising to full-time | All (validation) | 12, 13 |
| **Launch and early orbit phase (LEOP)** | First contact; confirm survival; boot the flight software; stabilise attitude; reach a power-positive, Sun-pointing state; determine the orbit | Hours to a few days | Around the clock | LEOP | 14 |
| **Commissioning** | Check out every unit; calibrate sensors; configure fault protection; bring the payload to first light; declare the spacecraft operational | One to several weeks | Extended shifts | COM | 15 |
| **Routine operations** | Deliver the mission's data at the planned rate and cost, with the spacecraft healthy | Mission lifetime | One shift or automated passes | NOM | 16 |
| **Contingency and emergency operations** | Keep the spacecraft safe, diagnose and recover | Minutes to weeks, in any phase | On call, escalating with severity | CTG, EMG | 17–19 |
| **End of life and disposal** | Remove the spacecraft from the orbit or leave it to decay; passivate; end emissions | Weeks of burns or checks, then natural decay | Reduced | NOM (disposal card), EOL | 19 |

Contingency operations have no place of their own in the calendar. They overlay every other phase: an under-voltage during LEOP and the same under-voltage in the second year of routine operations are handled with the same card, by a team that knows very different things about what normal looks like.

The durations in Table 1.1 are for a small spacecraft in low Earth orbit (LEO). An agency mission takes longer and staffs more heavily: the European Space Agency (ESA) describes LEOP at its operations centre as typically lasting three to fourteen days with the control room staffed around the clock, followed by in-flight commissioning lasting weeks to months before routine operations begin. A CubeSat compresses this because it has fewer units to check out, but it does not skip any of it.

*[Source: ESA, "Liftoff!" (LEOP duration and staffing at ESOC; commissioning and routine phase)]*

<!-- FIG: Horizontal timeline (not to scale) of the operations lifecycle: pre-launch preparation (operations products, validation, training, ORR) -> launch -> LEOP -> commissioning (ending in the declaration of routine operations) -> routine operations (years) -> end of life and disposal. A hatched band labelled "contingency and emergency operations" runs beneath the whole timeline from launch to disposal. Above the timeline, the ECSS project phases D, E, F are marked; below it, the EOSAT-1 card families (LEOP, COM, NOM, CTG/EMG, disposal). Review milestones as diamonds: ORR, FRR, LRR, end of LEOP review, commissioning review, end-of-life review. House style. -->

![Figure 1.1](figures/out/fig_b2_01_1_ops_lifecycle.png)

**Figure 1.1** — The operations lifecycle. Preparation starts in Phase D, long before launch; LEOP and commissioning are short and intense; routine operations last for the mission lifetime; contingency operations can start at any time; disposal closes Phase F. Each boundary is a review.

### 1.2.2 Each boundary is a decision

The boundary between two phases is a decision, taken on evidence, that spacecraft and team are ready for what comes next: procedures validated and team trained before launch; spacecraft stable, power-positive and in contact at its operational rate at the end of LEOP; every unit working and the payload meeting its requirements at the end of commissioning. Chapter 12 tabulates the criteria.

EOSAT-1 makes the decision visible. Its mission-phase counter advances by itself as far as LEOP and never beyond; commissioning and routine operations are declared by the ground with the mission-phase command, one of only five telecommands in the database classed as critical. The phase gates on-board behaviour: propulsion cannot be armed, and the system-level fault-propagation rules stay disarmed, until the routine phase is declared (Chapter 2).

*[Source: sim/configs/eosat1/manual/00_mission_overview.md §6.0; subsystems/prop.yaml interlocks (min_phase); commands/tc_catalog.yaml (criticality)]*

### 1.2.3 Why each phase feels different

The phases differ in what the team knows and what it can afford. LEOP is flown once, under time pressure, by a team that has never seen the real spacecraft, following a short sequence of cards with GO/NO-GO decisions between them. Commissioning is methodical: each unit is switched on, compared with its ground-test results and calibrated, and the team learns what normal looks like, which becomes the baseline for judging every later anomaly. Routine operations are repetitive and must become cheap; the work shifts from doing to planning, automating and trending (Chapters 8 and 11). Contingencies arrive without warning, and the first job is to make the spacecraft safe (Chapter 17). End of life is the last chance to leave the orbit clean (Chapter 19).

---

## 1.3 What the operations team does

ECSS-E-ST-70C divides the ground segment and operations domain into two engineering disciplines. Ground segment engineering defines, builds, verifies and maintains the ground systems: stations, the mission control system, flight dynamics, planning, archiving and the networks between them. Operations engineering prepares and executes the operations themselves. The two are separate process chains with many links between them, and both contribute to the requirements for the spacecraft and to the review of its design.

*[Source: ECSS-E-ST-70C, clauses 4.1–4.4]*

### 1.3.1 Eight operations activities

The standard breaks operations engineering into eight processes. Table 1.2 restates them in this book's words, with the main product of each and the chapter where the book treats it.

**Table 1.2** — The operations engineering processes of ECSS-E-ST-70C, described in this book's words.

| Process | What it does | Main products | Chapter |
|---|---|---|---|
| **Requirements analysis and concept development** | Analyses the mission (launch, orbits, stations, constraints), writes the concept of operations, identifies the operability requirements on the spacecraft and the on-board services it must provide, and defines the operational interfaces with outside parties | Mission analysis report; mission operations concept; operability requirements; on-board services definition; operational interface agreements | 1, 3 |
| **Mission operations data production** | Turns the spacecraft user manual and design data into the material the team flies with: the mission operations plan, the procedures, and the monitoring and control database | Mission operations plan; flight procedures; populated databases (telemetry, telecommands, displays, on-board procedures, plans) | 6, 7 |
| **Mission operations data validation** | Checks the procedures and databases against a representative model of the spacecraft and, where possible, the spacecraft itself | Validated procedures and databases | 7 |
| **Operations team build-up and training** | Recruits, trains and certifies the people | Trained, certified team | 13 |
| **Operational validation** | Demonstrates in realistic scenarios that the ground segment, the data and the team work together: simulations and rehearsals, station readiness tests, data-flow tests | Validation reports; readiness for the operational readiness review | 12, 13 |
| **Operational configuration management** | Keeps the operational products (procedures, databases, on-board software images, plans) under change control for the life of the mission | Controlled baselines; change records | 7, 11 |
| **Operations execution** | Flies the mission: LEOP, commissioning and routine operations, with planning, monitoring, archiving, reporting and anomaly handling | Executed plans; telemetry archive; reports; anomaly reports | 8–11, 14–18 |
| **Space segment disposal operations** | Removes the spacecraft from service and makes it safe | Disposal report | 19 |

Six of the eight processes begin, and largely run, before launch: most of an operations team's effort, and most of the decisions that make operations go well, come early. Operational validation also needs an operational simulator, something that behaves like the spacecraft; for the readers of this book, that is the open EOSAT-1 simulator (Appendix C).

*[Source: ECSS-E-ST-70C, clause 5.1 and clauses 5.2–5.9 (process descriptions, inputs and outputs)]*

### 1.3.2 Who does it

The same standard lists the people typically involved in operations teams: operations managers; spacecraft operators (operations engineers, spacecraft analysts, spacecraft controllers); payload operators; mission planners; flight dynamics engineers; ground systems operators; mission exploitation staff, who turn data into products for users; and ground systems maintenance engineers. A university mission has the same functions with far fewer people, and most people hold several roles. Chapter 4 maps the roles onto the seven console positions of the EOSAT-1 operations centre and shows how teams of three, five and seven people combine them.

*[Source: ECSS-E-ST-70C, clause 4.2]*

### 1.3.3 The documents that carry the work

Four documents defined in the annexes of ECSS-E-ST-70C recur throughout this book. The **mission operations concept** says how the mission will be operated: phases, scenarios, automation, staffing. The **space segment user manual**, written by the spacecraft supplier, describes the spacecraft as the operator needs to know it: design summary, autonomy, modes and transitions, budgets, timelines, failure analysis and subsystem procedures; EOSAT-1's is a suite of subsystem manuals. The **mission operations plan** turns the user manual into what the team will actually do: organisation and decision rules, sequences of events for critical phases, and the procedures, which the standard requires the operations team to build by expanding the supplier's procedures with the ground-segment side (who, from which console, with which authority). The **operations anomaly report** records every anomaly from detection to closure (Chapter 11).

*[Source: ECSS-E-ST-70C, clause 5.3.2 and Annexes C, E, G and H]*

---

## 1.4 Operability: what operations needs from design

A spacecraft is operable if the ground can see what it needs to see, do what it needs to do and recover from what it needs to recover from, with the people and stations it has. Operability is a property of the spacecraft, and most of it is fixed at design time. ECSS-E-ST-70-11C Rev.1 makes this explicit by writing operability as requirements on the space segment.

*[Source: ECSS-E-ST-70-11C Rev.1, clauses 4.2–4.8]*

### 1.4.1 The general requirements

The standard opens with seven general requirements. Table 1.3 states each in this book's words, gives an EOSAT-1 provision that meets it and describes what an operator faces when a spacecraft lacks it.

**Table 1.3** — The general operability requirements of ECSS-E-ST-70-11C Rev.1, in this book's words, with EOSAT-1 examples.

| Requirement | Meaning | EOSAT-1 provision | Without it |
|---|---|---|---|
| **Observability** | The ground can see the spacecraft's status, configuration and performance in enough detail and soon enough for every routine and foreseen contingency operation, including diagnosis | Eleven housekeeping report structures, an event service, on-board monitoring reports, a telemetered time reference status, and command counters | The team sees a symptom but cannot tell which of three causes produced it |
| **Commandability** | The ground can achieve the mission objectives in every specified circumstance, including through redundant units | 220 telecommands; cold-redundant computer, transponder and power distribution paths, each switchable by command | A healthy spare unit that cannot be selected is no spare |
| **Compatibility** | Operations neither depend on nor overload the space-to-ground links; the links have the capacity for every nominal and contingency case | A three-rung telemetry rate ladder; a routine rate that carries real-time housekeeping at under a tenth of its capacity; a separate beacon radio | Every pass is a choice between seeing the spacecraft and getting the data down |
| **Safety and fault tolerance** | No command sent at the wrong time can lose the mission; recovery is possible after any single failure; fault protection overcomes or clearly reports every foreseen failure | Two-step arming for propulsion; mission-phase interlocks; on-board monitoring with autonomous responses; safe mode | One mistyped command ends the mission |
| **Flexibility** | Prime and redundant units behave alike; the ground can choose which unit is prime; autonomy thresholds can be changed by command | On-board monitoring limits and event-action rules can be added, changed, enabled and disabled from the ground | A threshold set too tight before launch causes a safe mode every orbit, and only a software patch can change it |
| **Testability** | Functions can be tested on the ground and checked in flight, including redundant units | Connection test, diagnostic reads of any catalogued parameter, redundant-unit switch-overs by command | A redundant unit is first used on the day it is needed |
| **Deactivation** | The spacecraft can be made permanently safe and silent at the end of the mission | Disposal card ending with propellant depleted, propulsion inhibited, the battery charge path disabled and every transmitter off | The spacecraft keeps transmitting, or keeps stored energy that can fragment it |

*[Source: ECSS-E-ST-70-11C Rev.1, clauses 4.2–4.8; EOSAT-1 provisions from sim/configs/eosat1/telemetry/hk_structures.yaml, commands/tc_catalog.yaml, subsystems/ttc.yaml, subsystems/prop.yaml, monitoring/, manual/00_mission_overview.md §4.3]*

### 1.4.2 Mission constants: the numbers operations must give the design

The detailed clauses of the same standard contain placeholders, called mission constants, that each project must fill in, and several can only be set by asking how the spacecraft will be operated: the period of nominal operations without ground contact, the interval for which safety is ensured without ground action, the time without a received telecommand after which the spacecraft starts its own recovery, the minimum safe-mode telemetry rate, and the accuracy of the correlation between on-board and ground time. Each has a design consequence, and none can be set by one subsystem engineer. On EOSAT-1 the no-telecommand timeout is 24 hours: after a day without an accepted command the spacecraft switches to the other transponder by itself, and keeps switching every 24 hours until a command gets through, so a weekend without commanding is not harmless. Safe mode keeps the 16 kbit/s routine telemetry rate, and the clock, which drifts about one second a day, is corrected by ground command or held by the GPS receiver (Chapter 3).

*[Source: ECSS-E-ST-70-11C Rev.1, clause 5.4 and Annex A; EOSAT-1: manual/05_ttc.md §2.1 and monitoring/s19_rules.yaml (command-loss timer), subsystems/ttc.yaml (default, safe and beacon rungs), subsystems/obdh.yaml (clock drift)]*

### 1.4.3 Autonomy: how much the spacecraft does by itself

The standard also defines levels of on-board autonomy, which fix the division of labour between spacecraft and ground. For executing operations there are four: **E1**, real-time ground control with limited on-board capability for safety; **E2**, pre-planned operations from an on-board schedule; **E3**, adaptive operations through event-triggered actions and on-board control procedures; and **E4**, goal-oriented re-planning on board. For data there are two: **D1**, storage of essential data such as events through a ground outage, and **D2**, storage of all mission data. EOSAT-1 has a schedule, event-action rules and on-board procedures, so it can be flown at E3, and it stores all its telemetry and images, which is D2. Which level is used is an operations choice: LEOP and commissioning are flown largely at E1, routine passes mostly from the schedule (Chapter 8). Chapter 3 explains the three on-board mechanisms.

*[Source: ECSS-E-ST-70-11C Rev.1, clause 5.7.3 (Table 5-1) and clause 5.7.4 (Table 5-2); sim/configs/eosat1/mcs/pus_services.yaml]*

### 1.4.4 Operability is checked by walking through operations

How does a design team know whether its spacecraft is operable? The most effective check is to walk through the mission, phase by phase, asking at every step whether the design supports the operation: can the operator see this, command that, survive the other. *Concurrent Spacecraft Design* runs such a walk-through for EOSat-3U in its rehearsal chapter and records twenty findings, among them a detumble mode with no power figure, a battery that empties before the arrays deploy if deployment is late, a no-uplink timer shorter than a weekend, and failure reports that do not say which interlock refused a command. Each finding is a gap in operability, found before anything was built.

The operations team inherits the findings that were not closed. Part of the hand-over, described next, is to make sure the team knows which ones those are.

---

## 1.5 The hand-over from the design team

At some point the spacecraft stops being the design team's product and becomes the operations team's responsibility. On an agency mission this is a formal transfer between organisations; on a university mission it may be the same five people changing hats. Either way, the operations team needs a defined set of items, and it needs them early enough to build its products from them.

### 1.5.1 What must be handed over

ECSS-E-ST-70C asks the project to list, in a dedicated requirements document, the items and services the operations team will receive from the spacecraft side. Table 1.4 restates that list in this book's words and gives the EOSAT-1 equivalent of each item. Its last column says when the item is needed; most of the dates are earlier than design teams expect.

**Table 1.4** — What the design team hands over to the operations team, with the EOSAT-1 equivalents.

| Item | Why operations needs it | EOSAT-1 equivalent | Needed by |
|---|---|---|---|
| **Spacecraft user manual** | The basis of every procedure, display and limit | The user manual suite: mission overview; power, attitude, thermal, data handling, radio and payload manuals; orbit operations; FDIR; LEOP; time and clocks | Start of procedure writing (Phase C/D) |
| **Detailed design documents** | Answers to the questions the manual does not anticipate, during anomalies | Subsystem configuration files and design notes | Phase D, and kept current |
| **Monitoring and control database** | Every telemetry parameter with its calibration and limits, every telecommand with its arguments and verification | 220 telecommands; 49 ground limit entries; parameter and event catalogues | First ground-segment tests (Phase D) |
| **Validated spacecraft procedures** | The supplier's procedures, already run during integration and test, are the seed of the flight procedures | 73 operations procedures in six families, flown against the simulator | Procedure validation (Phase D) |
| **Representative telemetry and telecommand samples** | Testing the ground software before the spacecraft is available | Recorded telemetry from simulator runs | Ground-segment integration |
| **Radio compatibility test equipment and access to the spacecraft** | Proving that the ground stations and the spacecraft talk to each other | A software radio-frequency simulation of the link | Before the operational readiness review |
| **Operational simulator and models** | Validating procedures and training the team | The open EOSAT-1 spacecraft simulator | Training and validation (Phase D) |
| **On-board software and its documentation** | Understanding behaviour, preparing patches, managing memory | On-board services reference; on-board control procedure guide | Phase D, and every software release |

*[Source: ECSS-E-ST-70C, clause 5.2.2.3 (requirement on the customer-furnished items and services document) and clause 5.3.1 (inputs to mission operations data production, including the space segment user manual and database); NASA SoA 2026, Chapter 11, §11.7 (end-to-end communications and compatibility testing); EOSAT-1 counts from sim/configs/eosat1/commands/tc_catalog.yaml, mcs/limits.yaml, procedures/procedure_index.yaml]*

The standard adds a requirement that matters more than any single item: before the supplier delivers the database and the procedures in the user manual, it must verify them against representative models of the spacecraft. Until they have been run against such a model, the database holds unverified values and each procedure is still a draft.

*[Source: ECSS-E-ST-70C, clause 5.3.2 (verification of customer-furnished inputs against representative models)]*

### 1.5.2 What is easy to forget

Four things are often missing from a hand-over. **The open items**: every design closes with known limitations, waivers and unresolved findings, and each is a constraint on operations or a contingency waiting to happen; an amber budget item becomes a flight rule, an accepted walk-through finding becomes a card. **The rationale**: a procedure says what to do, the design says why, and an operator who knows why the battery heater set point is 5 °C recognises a stuck heater sooner. **The as-built configuration**: units are replaced and software updated during integration, so the team needs the spacecraft as built and the software as flown, both of which may differ from the design baseline. **The currency of the documentation**: documents drift. A user manual written at the critical design review may describe a downlink rate, a ground-station network and a battery capacity that all change before launch: a rate is added in a software update, stations are added to the network, a battery is resized after qualification. Each statement was correct when written. A team that flies from the older document will plan dumps at a rate that no longer exists and budget energy the spacecraft does not have. The configuration from which a book, a card or a display is built must therefore be recorded, as this book does in its number log, and for the same reason operational configuration management (Table 1.2) is a process in its own right.

*[Source: ECSS-E-ST-70C, clause 5.3.2 (the space segment user manual as an input to operations data production); the number log (the baseline record this book uses)]*

### 1.5.3 People as well as documents

The most valuable thing a design team hands over is knowledge that is not written down. Small missions make the designers the operators: the power engineer of the design team sits the power console in LEOP, bringing depth in the subsystem but often little experience of a console under time pressure, and a tendency to trust the model over the telemetry. Agencies use a dedicated operations team that joins early, reviews the design for operability, writes the procedures and trains on the simulator, with the designers in a backroom support role. Either way the transfer must be planned. The rehearsal chapter of *Concurrent Spacecraft Design* gives each of its sixteen design positions the operations role closest to it; Chapter 4 of this book takes the operations side of that mapping.

---

## 1.6 From EOSat-3U to EOSAT-1

*Concurrent Spacecraft Design* designs a spacecraft: EOSat-3U, a 3U Earth-observation CubeSat for agricultural monitoring. Its last operations chapter rehearses that design by walking through its mission on paper, using a handful of operations cards to ask what the design must provide. This book flies a spacecraft: EOSAT-1, a 6U Earth-observation CubeSat for ocean-current monitoring along the Canadian coastlines. This section explains why the example changes and what the reader brings across.

### 1.6.1 Why a different spacecraft

There are two reasons.

**EOSAT-1 can be flown.** Its open simulator and mission control system run the same procedures, database and on-board services as the spacecraft described here; every card in Parts III and IV is one of the simulator's seventy-three procedures, and a reader can fly a card, inject the fault it was written for and check its verification column. EOSat-3U exists only as a design.

**EOSAT-1 has the features an operations book needs.** A design example is kept simple so that its budgets close by hand; an operations example needs enough equipment to go wrong in instructive ways. EOSAT-1 has propulsion with arming interlocks and a disposal burn, a GPS receiver and disciplined clock, a cryocooled focal plane, cold-redundant computers, transponders and power paths, on-board control procedures, a separate beacon radio and a three-rung rate ladder. EOSat-3U has none of these by design.

### 1.6.2 The two spacecraft compared

Table 1.5 compares the two spacecraft. Numbers for EOSat-3U are those of *Concurrent Spacecraft Design*; numbers for EOSAT-1 are those of the simulator configuration recorded in this book's number log.

**Table 1.5** — EOSat-3U (the design example of *Concurrent Spacecraft Design*) and EOSAT-1 (the flight example of this book).

| Item | EOSat-3U | EOSAT-1 |
|---|---|---|
| Purpose | Agricultural monitoring; design example | Ocean-current and coastal monitoring; flight example |
| Form factor and mass | 3U; 3.68 kg current best estimate, 5.30 kg with margins (6.0 kg allocation) | 6U; 12.0 kg dry, 12.4 kg with 0.4 kg of propellant |
| Orbit | 500 km sun-synchronous, 10:30 local time of ascending node | 513 km mean altitude, 97.39° sun-synchronous, ascending node at about 10:00 local time |
| Period and eclipse | 94.6 min; eclipse about 36 min | 94.5 min; eclipse 33–35 min on every orbit |
| Battery and bus | 22 Wh, two cells in series (6.0–8.4 V) | 100 Wh, eight cells in series (24.0–33.6 V, 28.8 V nominal) |
| Power by mode | Safe 4.0 W, nominal 5.0 W, imaging 13.5 W, downlink 10.0 W | Orbit-average load 19.8 W quiescent, 22.9 W nominal, 26.5 W nominal with imaging (end of life, worst season) |
| Propulsion | None; natural decay in about five years | Green monopropellant module, 0.33 N; about 71 m/s ideal velocity change at beginning of life |
| Radio | S-band downlink 1–4 Mbit/s; ultra-high-frequency (UHF) telecommand receiver | S-band: telemetry 1, 16 or 128 kbit/s, telecommand 4 kbit/s; separate UHF beacon transmitter |
| Ground stations | One university station | Five polar stations; about 51 passes a day |
| Redundancy | Four reaction wheels (a three-wheel mass-saving option was rejected in the walk-through) | Cold-redundant computer, transponder and power distribution; four wheels for three axes |
| Operations cards | Four printed in the rehearsal chapter, two-digit identifiers (for example LEOP-01, CTG-01) | 73 procedures, three-digit identifiers (LEOP-001 … EOL-003) |
| Use in this book | Comparison and problem sets | Every chapter and every card |

*[Source: EOSat-3U: *Concurrent Spacecraft Design*, Chapter 8 (mass and mode power budgets), Chapter 9 (battery), Chapter 11 §11.8.1 (downlink), Chapter 12 (propulsion note), Chapter 18 Table 18.1 (modes) and Chapter 19 (walk-through findings). EOSAT-1: number log, groups Orbit, Ground stations, Contacts, Mass and propulsion, Battery and bus, Power profiles, TM rate ladder and link, Procedures]*

Scale changes the character of operations. EOSat-3U's 22 Wh battery leaves little margin, so almost every contingency is a power contingency that develops within an orbit or two. EOSAT-1 carries more than four times the energy, with an orbit-average margin of about 22 W in its nominal configuration at the worst season, so most contingencies leave time to diagnose. And where EOSat-3U's single station gives a few passes a day, EOSAT-1's network gives a pass on average every half hour, so the team works to a regular cycle of passes through the day.

### 1.6.3 What carries over

Most of the method carries over to EOSAT-1, and very few of the numbers do.

**The method carries over.** The phases and their entry and exit criteria, the card format (preconditions, required telemetry, verified steps, abort criteria, end state; Chapter 7), the fault-management levels and the anomaly method (detect, make safe, diagnose, recover, close out; Chapter 17) are the same for both spacecraft. So is the habit of reading a card as a statement of what the design must provide: the reader who asked of EOSat-3U "does the design support this?" now asks of EOSAT-1 "what is the spacecraft telling me, and what will it accept?"

**The findings carry over as questions.** Most of the twenty EOSat-3U walk-through findings are questions every operations team must ask of its own spacecraft. Table 1.6 takes six and shows how EOSAT-1 answers.

**Table 1.6** — Six EOSat-3U walk-through findings and how EOSAT-1 answers the same question.

| EOSat-3U finding (*Concurrent Spacecraft Design*, Chapter 19) | The question it asks | EOSAT-1's answer |
|---|---|---|
| No detumble power in the mode table | Is every mode in the power budget? | Every attitude mode has a billed power, from 1 W (off) to 15 W (fine pointing); detumble draws 4 W |
| Battery empty before the wings deploy if deployment is late | Does the spacecraft survive LEOP in its stowed configuration? | Body-mounted cells give 0.198 m² stowed against 0.438 m² deployed; the wings are deployed by ground command in LEOP once attitude is stable |
| No-uplink timer shorter than a weekend | Does the command-loss response fit the staffing plan? | The command-loss timer is 24 hours; a weekend without commanding switches transponders, and the plan must allow for it |
| Failure reports must name the interlock | Can the operator tell why a command was refused? | Every failure report carries a failure code and a text reason, and raises an event (Chapter 3) |
| Single station is a single point of failure | What happens when the station is down? | Five stations in both polar regions; the longest gap between contacts is about 79 min |
| Battery disconnection and transmitter inhibit not shown at end of life | Can the spacecraft be made silent and safe? | The disposal card (NOM-014) ends with propellant depleted, propulsion inhibited, the battery charge path disabled and every transmitter off, with loss of signal confirmed on two passes |

*[Source: *Concurrent Spacecraft Design*, Chapter 19, Table 19.14 (findings RF-01, RF-04, RF-12, RF-18, RF-19, RF-20); EOSAT-1: number log (AOCS mode powers, solar cell area, gaps between contacts), manual/01_eps.md §2.1, manual/05_ttc.md §2.1, sim/docs/PUS_SERVICE_REFERENCE.md (failure notice), procedures/procedure_index.yaml (NOM-014)]*

**The numbers do not carry over.** A reader who remembers EOSat-3U's bus at 7.8 V or its four-watt safe mode will misread every EOSAT-1 power display. Card identifiers change too: the EOSat-3U cards use two digits (CTG-01) and the EOSAT-1 cards three (CTG-001), and the same identifier does not mean the same card. When this book refers to a card it always means the EOSAT-1 card with that three-digit identifier.

### 1.6.4 Where EOSat-3U appears in this book

EOSat-3U appears again only in problem sets, which ask the reader to take an EOSAT-1 product (a card, a pass plan, a monitoring rule) and derive the EOSat-3U equivalent. That is the reverse of the design walk-through, and it tests whether the reader understands why each line of an EOSAT-1 card is there.

Throughout the book, subsystems appear from the operator's view: what is monitored, what is commanded, and what goes wrong. The radio-frequency chain is treated at the level an operator needs; its physics belongs to *Signals from Space*. Conjunctions appear as an operator's response; their analysis belongs to *Space Situational Awareness Analysis*. The front matter explains how the parts of the book fit together.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Two kinds of work | Design is analytical and reversible; operations is real-time, team-based, procedure-driven and largely irreversible |
| Lifecycle | Pre-launch preparation, LEOP, commissioning, routine operations and disposal, with contingency operations possible in any phase; each boundary is a decision on evidence |
| Operations activities | ECSS-E-ST-70C defines eight operations engineering processes; six of them happen before launch |
| Operability | A property of the spacecraft: observability, commandability, compatibility, safety and fault tolerance, flexibility, testability, deactivation; mission constants and autonomy levels are operations decisions with design consequences |
| Hand-over | User manual, design documents, database, validated procedures, data samples, compatibility testing, simulator, on-board software; plus open items, rationale, as-built configuration, current documentation and people |
| EOSat-3U to EOSAT-1 | The design example becomes a flown example with an open simulator and the equipment an operations book needs; the method and the questions carry over, the numbers and card identifiers do not |

---

## Problems

1. **Phase boundaries.** For each boundary in Table 1.1 (launch, end of LEOP, end of commissioning, start of disposal), write three measurable exit criteria for EOSAT-1, using only quantities that can be read in telemetry or computed from the orbit. For each criterion, name the person who decides whether it is met.

2. **Where the effort goes.** List the eight processes of Table 1.2 against a timeline running from the start of Phase C to one year after launch. Shade the periods in which each process is active. Which processes are still active a year after launch, and why?

3. **Operability audit.** Take the EOSat-3U mode table of *Concurrent Spacecraft Design* (Chapter 18) and assess the design against each row of Table 1.3. For each requirement, state one provision EOSat-3U has, one it lacks, and the operational consequence of the gap.

4. **Mission constants.** Propose values for EOSat-3U of the no-telecommand timeout, the period of nominal operations without ground contact, and the interval for which safety is ensured without ground action. Justify each from the staffing plan (one station, weekday passes only) and from the 22 Wh battery and 4.0 W safe-mode load. Compare your no-telecommand timeout with EOSAT-1's 24 hours and explain the difference.

5. **Autonomy level.** EOSAT-1 can be flown at E1, E2 or E3. For each of the following, state the level you would use and why: (a) the first pass after separation; (b) a routine imaging and downlink orbit; (c) a recovery from safe mode; (d) the disposal burns.

6. **Hand-over list.** You are the operations lead for a 3U university mission whose design team will graduate six months after launch. Write the hand-over list of Table 1.4 for your mission, add the four items of §1.5.2, and give a date relative to launch for each. Which item would you insist on first, and why?

7. **Documentation drift.** A card written from a user manual issued a year before launch commands the downlink to "the high rate" before a data dump. Since then the flight software has added a third rate and changed what "high" means. List the checks in the hand-over and configuration-management process that should have caught the mismatch, and describe what the operator would see on the first pass if none did.

8. **From EOSAT-1 back to EOSat-3U.** Using Table 1.5, list the EOSAT-1 card families and, for each, decide which cards EOSat-3U would not need (because it lacks the equipment) and which it would need in a different form. Estimate the size of the EOSat-3U card set and compare it with the four cards of the design walk-through.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 4, 5 and 7 and Annexes C, E, G and H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 October 2025, clauses 4.2–4.8, 5.4 and 5.7 and Annex A. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (project phases and reviews). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
4. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §3.8 (Phase E: Operations and Sustainment) and §3.9 (Phase F: Closeout). US government work. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
5. ESA, "Liftoff!" (web page on the launch and early orbit phase at ESOC), European Space Agency. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
6. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11 "Ground Data Systems and Mission Operations", NASA Ames Research Center, 2026 edition, §11.7 (end-to-end communications and compatibility testing). US government work. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
7. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 8, 9, 11, 12, 17, 18 and 19.
