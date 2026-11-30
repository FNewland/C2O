# Prose rewrite log: 19_operations_rehearsal.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Learning objectives
- BEFORE: Structure the walk-through on the operations phases — pre-launch readiness, LEOP, commissioning, nominal operations, contingencies, end of life — with their entry and exit criteria
- AFTER: Structure the walk-through on the operations phases (pre-launch readiness, LEOP, commissioning, nominal operations, contingencies, end of life) with their entry and exit criteria

### 19.1 Why rehearse operations during design
- BEFORE: A mission is a sequence of operating points — separation, the first silent hour, the first pass, a cold eclipse with a full imaging plan, a weekend in safe mode, the last command — and a design that closes on average can still fail at one of them.
- AFTER: A mission is a sequence of operating points (separation, the first silent hour, the first pass, a cold eclipse with a full imaging plan, a weekend in safe mode, the last command), and a design that closes on average can still fail at one of them.

### 19.1 Why rehearse operations during design > 19.1.1 Operability is a design property
- BEFORE: ECSS-E-ST-70-11C defines *operability* as a set of requirements on the space segment, not on the operators.
- AFTER: ECSS-E-ST-70-11C defines *operability* as a set of requirements on the space segment; it places none on the operators.

### 19.1 Why rehearse operations during design > 19.1.1 Operability is a design property
- BEFORE: Annex A lists the *mission constants* a project must set — among them the period for which the spacecraft must carry out nominal operations without ground contact, the time for which its safety is ensured, and the no-telecommand timeout that triggers on-board recovery.
- AFTER: Annex A lists the *mission constants* a project must set, among them the period for which the spacecraft must carry out nominal operations without ground contact, the time for which its safety is ensured, and the no-telecommand timeout that triggers on-board recovery.

### 19.1 Why rehearse operations during design > 19.1.1 Operability is a design property
- BEFORE: They are set by asking what the mission will need on its worst day — which is a question about operations.
- AFTER: They are set by asking what the mission will need on its worst day, and that is a question about operations.

### 19.1 Why rehearse operations during design > 19.1.2 Operations rehearsal in agency practice
- BEFORE: The second kind of rehearsal — training the flight team on its procedures — belongs to the companion volume on mission operations.
- AFTER: The second kind of rehearsal (training the flight team on its procedures) belongs to the companion volume on mission operations.

### 19.2 Preparing the walk-through > 19.2.1 Timeline and inject script
- BEFORE: Each inject is written as the observation the team would have — what the telemetry or the station shows — not as its cause, together with the design question it is meant to test and the evidence that should answer it (Table 19.13 gives the EOSat-3U script).
- AFTER: Each inject is written as the observation the team would have (what the telemetry or the station shows) rather than as its cause, together with the design question it is meant to test and the evidence that should answer it (Table 19.13 gives the EOSat-3U script).

### 19.2 Preparing the walk-through > 19.2.2 Roles at the table
- BEFORE: Small teams combine roles; two rules hold at any size. The flight director is not also the person who answers for a subsystem, and somebody — the logger — records every event, decision and finding as it happens.
- AFTER: Small teams combine roles, but at any size the flight director is not also the person who answers for a subsystem, and somebody (the logger) records every event, decision and finding as it happens.

### 19.2 Preparing the walk-through > 19.2.3 Evidence to bring
- BEFORE: A walk-through is only as good as the numbers on the table.
- AFTER: The walk-through relies on the numbers on the table.

### 19.2 Preparing the walk-through > 19.2.4 Running the table and recording findings
- BEFORE: Three answers are possible: yes, with the evidence that shows it; no, which is a finding; or *we do not know* — the evidence is not in the design file — which is also a finding, and often the most useful kind.
- AFTER: Three answers are possible: yes, with the evidence that shows it; no, which is a finding; or *we do not know* (the evidence is not in the design file), which is also a finding, and often the most useful kind.

### 19.3 The operations phases in brief
- BEFORE: Contingency operations are not a phase in the calendar sense: they can begin in any phase, which is why the walk-through places its injects across all of them.
- AFTER: Contingency operations are not a phase in the calendar sense: they can begin in any phase, so the walk-through places its injects across all of them.

### 19.4 Key operations cards: what the design must support
- BEFORE: This section gives four cards for EOSat-3U, chosen because each tests a different part of the design — the link and the beacon (LEOP-01), the attitude chain and the energy balance in the first hours (LEOP-04), the power subsystem and its load-shedding order (CTG-01), and the FDIR log and the safe-mode exit (CTG-12).
- AFTER: This section gives four cards for EOSat-3U, chosen because each tests a different part of the design: the link and the beacon (LEOP-01), the attitude chain and the energy balance in the first hours (LEOP-04), the power subsystem and its load-shedding order (CTG-01), and the FDIR log and the safe-mode exit (CTG-12).

### 19.4 Key operations cards: what the design must support > 19.4.1 Card format
- BEFORE: The numeric limits on the four cards of this section are illustrative EOSat-3U values derived from the budgets of this book, not flight values: a flight card takes its limits from the qualified equipment data and the mission database.
- AFTER: The numeric limits on the four cards of this section are illustrative EOSat-3U values derived from the budgets of this book and are not flight values: a flight card takes its limits from the qualified equipment data and the mission database.

### 19.4 Key operations cards: what the design must support > 19.4.1 Card format
- BEFORE: Three rules make a card usable, and each is also a design requirement.
- AFTER: The rules that make a card usable are also design requirements.

### 19.4 Key operations cards: what the design must support > 19.4.2 First acquisition of signal (LEOP-01)
- BEFORE: **What the design must provide.** A beacon that carries, in one frame, every parameter in the required-telemetry row, at a published format that volunteer stations can decode; a UHF receiver that is on from separation and needs no command to listen; an antenna-deployed flag that reads the deployment switch, not the command; a reboot counter; and an on-board sequence that deploys the antenna at T+30 min and starts the beacon at T+45 min without the ground.
- AFTER: **What the design must provide.** A beacon that carries, in one frame, every parameter in the required-telemetry row, at a published format that volunteer stations can decode; a UHF receiver that is on from separation and needs no command to listen; an antenna-deployed flag that reads the deployment switch rather than the command; a reboot counter; and an on-board sequence that deploys the antenna at T+30 min and starts the beacon at T+45 min without the ground.

### 19.4 Key operations cards: what the design must support > 19.4.3 Detumble and Sun acquisition (LEOP-04)
- BEFORE: **What the design must provide.** A magnetometer and a computer that can run B-dot and magnetic Sun-pointing without the star tracker, the wheels or the main computer — on EOSat-3U the MM200 and the A3200 (Chapter 12 §12.5.2); a backup field measurement, which the A3200's internal magnetometer provides at lower quality; a mode path from Detumble to coarse Sun-pointing that does not need units which are not yet commissioned (finding RF-06); telemetry of rates, field, drive and Sun vector; and an energy budget for the detumble period itself (finding RF-04).
- AFTER: **What the design must provide.** A magnetometer and a computer that can run B-dot and magnetic Sun-pointing without the star tracker, the wheels or the main computer, which on EOSat-3U are the MM200 and the A3200 (Chapter 12 §12.5.2); a backup field measurement, which the A3200's internal magnetometer provides at lower quality; a mode path from Detumble to coarse Sun-pointing that does not need units which are not yet commissioned (finding RF-06); telemetry of rates, field, drive and Sun vector; and an energy budget for the detumble period itself (finding RF-04).

### 19.4 Key operations cards: what the design must support > 19.4.4 Battery under-voltage (CTG-01)
- BEFORE: **What the design must provide.** Individually switchable lines for the payload, the transmitter and the star tracker, each with its current in telemetry; a low-power state of the OBC; a Safe mode whose load (3.9 W against a 4.0 W allocation) is below the worst-case generation in the Safe attitude; heater set points that can be changed by parameter; an event store that survives the trip; and a state-of-charge estimate, not only a bus voltage, because a 43 Wh pack falls slowly and a voltage threshold sees the problem late (finding RF-13).
- AFTER: **What the design must provide.** Individually switchable lines for the payload, the transmitter and the star tracker, each with its current in telemetry; a low-power state of the OBC; a Safe mode whose load (3.9 W against a 4.0 W allocation) is below the worst-case generation in the Safe attitude; heater set points that can be changed by parameter; an event store that survives the trip; and a state-of-charge estimate as well as a bus voltage, because a 43 Wh pack falls slowly and a voltage threshold sees the problem late (finding RF-13).

### 19.4 Key operations cards: what the design must support > 19.4.5 Safe-mode recovery (CTG-12)
- BEFORE: Its preconditions are the diagnosis: leaving Safe without knowing why the spacecraft entered it is the commonest way of entering it twice (Chapter 18 §18.4.3).
- AFTER: Its preconditions are the diagnosis, because a spacecraft that leaves Safe before the cause is known tends to go back into it (Chapter 18 §18.4.3).

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.1 Pre-launch readiness
- BEFORE: Three gaps appear before the spacecraft has left the ground. The mode table has no power for Detumble (Chapter 18 Table 18.1 gives "—, magnetorquers only"), although Detumble runs from separation until the Sun is acquired; its equipment set is that of Safe — computer, EPS, sun sensors, magnetometer, ADCS computer, magnetorquers at full drive, UHF receiver and heaters — so it draws about 3.9 W (RF-01).
- AFTER: The first gaps appear before the spacecraft has left the ground. The mode table has no power for Detumble (Chapter 18 Table 18.1 gives "—, magnetorquers only"), although Detumble runs from separation until the Sun is acquired; its equipment set is that of Safe (computer, EPS, sun sensors, magnetometer, ADCS computer, magnetorquers at full drive, UHF receiver and heaters), so it draws about 3.9 W (RF-01).

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.2 Launch and LEOP
- BEFORE: The design must therefore deploy the wings by the on-board sequence early — once the rates allow and no later than about T+3 h — or the stowed generation must be shown (RF-04).
- AFTER: The design must therefore deploy the wings by the on-board sequence early (once the rates allow and no later than about T+3 h), or the stowed generation must be shown (RF-04).

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.2 Launch and LEOP
- BEFORE: Everything that keeps the spacecraft alive until then — detumble, wing deployment, Sun acquisition, the under-voltage trip — must therefore be autonomous, and the LEOP plan should book passes on other stations and a volunteer network for the first 48 hours so that the first beacon is heard as early as possible (RF-05).
- AFTER: Everything that keeps the spacecraft alive until then (detumble, wing deployment, Sun acquisition, the under-voltage trip) must therefore be autonomous, and the LEOP plan should book passes on other stations and a volunteer network for the first 48 hours so that the first beacon is heard as early as possible (RF-05).

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.3 Commissioning
- BEFORE: Either the battery heater's set point is raised above 0 °C — which costs eclipse energy that the battery budget must carry — or the EPS must inhibit charging below 0 °C and the FDIR must have a rule for it (RF-07).
- AFTER: Either the battery heater's set point is raised above 0 °C, which costs eclipse energy that the battery budget must carry, or the EPS must inhibit charging below 0 °C and the FDIR must have a rule for it (RF-07).

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.4 Nominal operations
- BEFORE: Its energy cost is trivial — a six-minute pass in eclipse takes ≈ 0.1 Wh more than the allocation promised — but the walk-through shows three operational consequences.
- AFTER: Its energy cost is trivial (a six-minute pass in eclipse takes ≈ 0.1 Wh more than the allocation promised), but the walk-through shows three operational consequences.

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.4 Nominal operations
- BEFORE: The link budget of Chapter 11 §11.8.1, however, allows only 1 dB of pointing loss for a 5° mispoint — it assumes the patch faces the station.
- AFTER: The link budget of Chapter 11 §11.8.1, however, allows only 1 dB of pointing loss for a 5° mispoint; it assumes the patch faces the station.

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.4 Nominal operations
- BEFORE: The numbers are approximate — the vendor's measured pattern is needed — but the finding is not: the link budget and the operating rules assume different attitudes (RF-08).
- AFTER: The numbers are approximate, and the vendor's measured pattern is needed, but the finding stands: the link budget and the operating rules assume different attitudes (RF-08).

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.4 Nominal operations
- BEFORE: **Data.** The data budget closes with 6 % margin (Chapter 11 §11.9) — the amber open item.
- AFTER: **Data.** The data budget closes with 6 % margin (Chapter 11 §11.9), the amber open item.

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.4 Nominal operations
- BEFORE: The walk-through cannot decide between the options of Chapter 12 §12.5.3 — a second or higher-latitude station (six passes give 918 MB/day), a DVB-S2/LDPC transmitter, stronger compression or cloud rejection, a ConOps cap on imaging — but it adds a criterion: the chosen option must close at four passes and with the pass durations of the corrected link budget.
- AFTER: The walk-through cannot decide between the options of Chapter 12 §12.5.3 (a second or higher-latitude station, where six passes give 918 MB/day; a DVB-S2/LDPC transmitter; stronger compression or cloud rejection; a ConOps cap on imaging), but it adds a criterion: the chosen option must close at four passes and with the pass durations of the corrected link budget.

### 19.5 Walking the timeline: pre-launch to nominal operations > 19.5.4 Nominal operations
- BEFORE: From Friday 17:00 to Monday 09:00 the spacecraft is unattended for 64 hours — longer than the 48 h no-uplink timer of Chapter 18 §18.3.4, so unless an automated pass uplinks a command over the weekend, the timer resets the radio every weekend; and longer than a one-day on-board schedule.
- AFTER: From Friday 17:00 to Monday 09:00 the spacecraft is unattended for 64 hours. That is longer than the 48 h no-uplink timer of Chapter 18 §18.3.4, so unless an automated pass uplinks a command over the weekend, the timer resets the radio every weekend; it is also longer than a one-day on-board schedule.

### 19.6 Contingencies: injecting anomalies > 19.6.1 The inject script
- BEFORE: The purpose is not to train the team's anomaly handling — that is the companion volume on mission operations's subject — but to find out whether the design gives the team what it needs: telemetry that shows the cause, commands that can act on it, autonomy that holds until the next pass, and energy that lasts.
- AFTER: The purpose is to find out whether the design gives the team what it needs: telemetry that shows the cause, commands that can act on it, autonomy that holds until the next pass, and energy that lasts. Training the team's anomaly handling is the subject of the companion volume on mission operations.

### 19.6 Contingencies: injecting anomalies > 19.6.2 Power, attitude and safe-mode injects
- BEFORE: **Battery under-voltage in eclipse.** The Power Engineer's first answer is that the inject is hard to reach: with a 43 Wh pack an eclipse costs 6.4 %, and even the worst single-orbit fault the team can think of — the imager left on through an eclipse — takes $13.5 \times 0.597/0.95 = 8.5$ Wh, 20 %. An 18 % state of charge can therefore only come from a power-negative trend over many orbits: a string loss, a heater stuck on, an attitude that starves the array, a cold battery delivering less capacity. That is the finding. The FDIR table has only the 6.0 V trip, which sees the end of such a trend, not its beginning; a Level 2 rule on the end-of-eclipse state of charge falling over three successive orbits would catch it days earlier (RF-13). The inject also bears on the mass trade: with the 22 Wh reserve pack the same stuck-imager eclipse takes 39 % — survivable, but no longer a non-event.
- AFTER: **Battery under-voltage in eclipse.** The Power Engineer's first answer is that the inject is hard to reach: with a 43 Wh pack an eclipse costs 6.4 %, and even the worst single-orbit fault the team can think of (the imager left on through an eclipse) takes $13.5 \times 0.597/0.95 = 8.5$ Wh, 20 %. An 18 % state of charge can therefore only come from a power-negative trend over many orbits (a string loss, a heater stuck on, an attitude that starves the array, a cold battery delivering less capacity), and that trend is the finding. The FDIR table has only the 6.0 V trip, which sees the end of such a trend rather than its beginning; a Level 2 rule on the end-of-eclipse state of charge falling over three successive orbits would catch it days earlier (RF-13). The inject also bears on the mass trade: with the 22 Wh reserve pack the same stuck-imager eclipse takes 39 %, which is survivable but no longer a non-event.

### 19.6 Contingencies: injecting anomalies > 19.6.2 Power, attitude and safe-mode injects
- BEFORE: **Unexpected safe-mode entry before a weekend.** Safe draws 3.9 W against a 4.0 W allocation — the thinnest margin of any mode — and an eclipse in Safe takes 2.5 Wh, 5.7 % of the pack; Sun-pointing on magnetic control is power-positive, so Safe holds through the weekend (Chapter 18 Problem 3 asks whether it also holds while tumbling).
- AFTER: **Unexpected safe-mode entry before a weekend.** Safe draws 3.9 W against a 4.0 W allocation (the thinnest margin of any mode), and an eclipse in Safe takes 2.5 Wh, 5.7 % of the pack; Sun-pointing on magnetic control is power-positive, so Safe holds through the weekend (Chapter 18 Problem 3 asks whether it also holds while tumbling).

### 19.6 Contingencies: injecting anomalies > 19.6.2 Power, attitude and safe-mode injects
- BEFORE: **Imager left on.** The imager draws 7.0 W; left on for a full orbit after a schedule error it adds about 11 Wh and heats the payload far beyond the one-minute duty that the thermal case assumed — the single-node hot case of Chapter 9 §9.4.11 already reaches +96 °C, a screening value that calls for a multi-node model.
- AFTER: **Imager left on.** The imager draws 7.0 W; left on for a full orbit after a schedule error it adds about 11 Wh and heats the payload far beyond the one-minute duty that the thermal case assumed; the single-node hot case of Chapter 9 §9.4.11 already reaches +96 °C, a screening value that calls for a multi-node model.

### 19.6 Contingencies: injecting anomalies > 19.6.3 Link, data and command injects
- BEFORE: If it started after T+45 min, the team rules out the ground first — pointing, frequency, Doppler, element set, receive chain — and then waits for the next pass, which may be hours away (§19.5.2).
- AFTER: If it started after T+45 min, the team rules out the ground first (pointing, frequency, Doppler, element set, receive chain) and then waits for the next pass, which may be hours away (§19.5.2).

### 19.6 Contingencies: injecting anomalies > 19.6.3 Link, data and command injects
- BEFORE: The inject therefore turns into a different question — *what happens to the data while it waits?* After a three-day outage the backlog takes 48 days to clear at the 6 % margin, so imagery reaches the user weeks late; and a full store, if it ever happens, must have a defined policy (stop imaging, or overwrite the oldest data) rather than an undefined one (RF-17). The real constraint is the amber data budget, not the storage.
- AFTER: The inject therefore turns into a different question: *what happens to the data while it waits?* After a three-day outage the backlog takes 48 days to clear at the 6 % margin, so imagery reaches the user weeks late; and a full store, if it ever happens, must have a defined policy (stop imaging, or overwrite the oldest data) rather than an undefined one (RF-17). The binding constraint is the amber data budget; the storage is ample.

### 19.6 Contingencies: injecting anomalies > 19.6.3 Link, data and command injects
- BEFORE: The card (CTG-20 in the full catalogue) classifies the rejection — not received, rejected at acceptance, or failed in execution — and then needs the reason: a state-of-charge interlock, an FDIR inhibit still active, a wrong mode.
- AFTER: The card (CTG-20 in the full catalogue) classifies the rejection (not received, rejected at acceptance, or failed in execution) and then needs the reason: a state-of-charge interlock, an FDIR inhibit still active, a wrong mode.

### 19.6 Contingencies: injecting anomalies > 19.6.3 Link, data and command injects
- BEFORE: The finding — a backup network agreed before launch — coincides with one of the options for the amber data budget, which makes it the walk-through's preferred option (RF-19).
- AFTER: The finding, a backup network agreed before launch, coincides with one of the options for the amber data budget and is therefore the walk-through's preferred option (RF-19).

### 19.7 End of life and disposal
- BEFORE: Two design questions arise.
- AFTER: (removed)

### 19.7 End of life and disposal
- BEFORE: The design file does not say; many COTS CubeSat power systems cannot, and if so the residual stored-energy risk must be stated in the debris-mitigation plan now, not discovered at end of life.
- AFTER: The design file does not say; many COTS CubeSat power systems cannot, and if so the residual stored-energy risk must be stated in the debris-mitigation plan now rather than discovered at end of life.

### 19.8 From findings to design changes > 19.8.2 Closing the loop
- BEFORE: A walk-through whose findings are not tracked to closure has rehearsed the wrong thing; run again after the next design session, it should find fewer, and different, problems.
- AFTER: Findings that are not tracked to closure leave the design as it was. Run again after the next design session, the walk-through should find fewer, and different, problems.

### 19.9 Returning to UniSat-1: a three-person rehearsal
- BEFORE: The finding that matters most for a student mission is the last: the data shortfall is a design finding that the walk-through turns into an operating rule — halve the sampling or switch on averaging before the backlog grows — and into a requirement on the flight software to provide that mode before launch.
- AFTER: For a student mission the most important finding is the last: the data shortfall is a design finding, and the walk-through turns it into an operating rule (halve the sampling or switch on averaging before the backlog grows) and into a requirement on the flight software to provide that mode before launch.

### Problems
- BEFORE: **Write an inject.** Write an inject for EOSat-3U in the format of Table 19.13 — "the star tracker loses its solution during the slew before an imaging window" — with the design question, the evidence, and the expected finding.
- AFTER: **Write an inject.** Write an inject for EOSat-3U in the format of Table 19.13 ("the star tracker loses its solution during the slew before an imaging window"), with the design question, the evidence, and the expected finding.
