# Prose rewrite log: 18_operations_and_fdir.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Chapter 18 — Mission Operations and FDIR
- BEFORE: This chapter builds on the *concept* of a ConOps — mission phases, segments and the idea of operational modes — introduced in Chapter 4 §4.8, on the ground-segment architecture and operations timeline of Chapter 17, on the per-mode power budget of Chapter 8 Table 8.5 and Chapter 9, and on the FMECA and single-point-failure analysis of Chapter 15.
- AFTER: This chapter builds on the *concept* of a ConOps (mission phases, segments and the idea of operational modes) introduced in Chapter 4 §4.8, on the ground-segment architecture and operations timeline of Chapter 17, on the per-mode power budget of Chapter 8 Table 8.5 and Chapter 9, and on the FMECA and single-point-failure analysis of Chapter 15.

### Learning objectives
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements.
- AFTER: Vendor products named in this chapter are representative examples, and naming one does not endorse it.

### 18.1 The ConOps as an operations document
- BEFORE: The ConOps is the bridge between engineering design and operational reality. It describes *how* the system will be used, not just *what* it can do. Chapter 4 introduced it as a mission-definition artefact — the phases of the mission, the three segments and the notion that a spacecraft has modes — because those decisions shape the architecture.
- AFTER: The ConOps connects the engineering design to the way the spacecraft will actually be flown: it describes *how* the system will be used as well as *what* it can do. Chapter 4 introduced it as a mission-definition artefact (the phases of the mission, the three segments and the notion that a spacecraft has modes) because those decisions shape the architecture.

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Mission overview** — objectives, stakeholders, success criteria (Chapter 4)
- AFTER: **Mission overview**: objectives, stakeholders, success criteria (Chapter 4)

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **System description** — space segment, ground segment, user segment (Chapter 8 §8.1, Chapter 17)
- AFTER: **System description**: space segment, ground segment, user segment (Chapter 8 §8.1, Chapter 17)

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Operational scenarios** — nominal operations, contingency operations
- AFTER: **Operational scenarios**: nominal operations, contingency operations

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Operational modes** — definition, transitions, constraints (§18.2)
- AFTER: **Operational modes**: definition, transitions, constraints (§18.2)

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Resource management** — power, data and propellant budgets over time (Chapters 9, 11, 12)
- AFTER: **Resource management**: power, data and propellant budgets over time (Chapters 9, 11, 12)

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Communication plan** — contact schedule, data flow, latency requirements (Chapter 17 §17.2)
- AFTER: **Communication plan**: contact schedule, data flow, latency requirements (Chapter 17 §17.2)

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Staffing plan** — personnel, shifts, training requirements (Chapter 17 §17.4)
- AFTER: **Staffing plan**: personnel, shifts, training requirements (Chapter 17 §17.4)

### 18.1 The ConOps as an operations document > 18.1.1 ConOps structure
- BEFORE: **Maintenance and logistics** — software updates, ground-equipment maintenance
- AFTER: **Maintenance and logistics**: software updates, ground-equipment maintenance

### 18.1 The ConOps as an operations document > 18.1.2 Autonomy: where the line falls
- BEFORE: The decision is driven by contact time — a LEO CubeSat is out of view of a single station about 85 % of the time (Chapter 17 §17.2.3) — and by staffing cost.
- AFTER: The decision is driven by contact time (a LEO CubeSat is out of view of a single station about 85 % of the time, Chapter 17 §17.2.3) and by staffing cost.

### 18.1 The ConOps as an operations document > 18.1.2 Autonomy: where the line falls
- BEFORE: It was built to demonstrate on-board autonomy — ESA describes it as able to look after itself on a day-to-day basis, with its navigation and manoeuvre computations performed on board — and it is run not by a conventional flight-control team but by a small team at ESA's Redu centre in Belgium, through a largely automated ground segment that supports unsupervised passes; in its first ten years it made more than 32 000 passes over the Redu and Svalbard stations. The lesson is that investment in on-board autonomy pays back directly in operations cost.
- AFTER: It was built to demonstrate on-board autonomy: ESA describes it as able to look after itself on a day-to-day basis, with its navigation and manoeuvre computations performed on board. In place of a conventional flight-control team, a small team at ESA's Redu centre in Belgium runs it through a largely automated ground segment that supports unsupervised passes; in its first ten years it made more than 32 000 passes over the Redu and Svalbard stations. Investment in on-board autonomy pays back directly in operations cost.

### 18.2 Operational modes
- BEFORE: Each mode specifies which subsystems are active, the power consumption and the data rates — and, critically, the conditions under which the spacecraft enters and leaves it.
- AFTER: Each mode specifies which subsystems are active, the power consumption and the data rates, and also the conditions under which the spacecraft enters and leaves it.

### 18.2 Operational modes > 18.2.1 Mode table for the 3U EO CubeSat
- BEFORE: Chapter 12 §12.5.3 notes that the *equipment-based* downlink-mode load, ≈ 11 W, is above its 10 W allocation — an open budget item that the operations concept has to respect (no slews during a pass, heaters inhibited if needed) until the allocation or the design is changed.
- AFTER: Chapter 12 §12.5.3 notes that the *equipment-based* downlink-mode load, ≈ 11 W, is above its 10 W allocation. This is an open budget item that the operations concept has to respect (no slews during a pass, heaters inhibited if needed) until the allocation or the design is changed.

### 18.2 Operational modes > 18.2.2 Mode-transition state machine
- BEFORE: A fault during Downlink does not return to Nominal and then fall to Safe — it goes straight to Safe, because the intermediate transition could be the thing that is broken.
- AFTER: A fault during Downlink goes straight to Safe without passing through Nominal, because the intermediate transition could be the thing that is broken.

### 18.3 FDIR architecture
- BEFORE: FDIR — fault detection, isolation and recovery — is the spacecraft's autonomous ability to detect failures, determine which component failed and take corrective action, all without ground intervention.
- AFTER: FDIR (fault detection, isolation and recovery) is the spacecraft's autonomous ability to detect failures, determine which component failed and take corrective action, all without ground intervention.

### 18.3 FDIR architecture > 18.3.2 FDIR hierarchy
- BEFORE: Each level detects a class of fault, responds within a characteristic latency, and — if its response does not clear the fault — hands the problem up to the next level. The ground is the top level, which is why every autonomous action must be visible in telemetry and reversible by command.
- AFTER: Each level detects a class of fault, responds within a characteristic latency, and hands the problem up to the next level if its response does not clear the fault. The ground is the top level, so every autonomous action must be visible in telemetry and reversible by command.

### 18.3 FDIR architecture > 18.3.3 FDIR decision flow
- BEFORE: The branch that matters is "cannot isolate".
- AFTER: The "cannot isolate" branch needs the most care.

### 18.3 FDIR architecture > 18.3.4 Common CubeSat FDIR rules
- BEFORE: The UniSat-1 register's R-03 (custom OBC in the radiation environment) is mitigated by exactly the first and sixth rows of this table.
- AFTER: The UniSat-1 register's R-03 (custom OBC in the radiation environment) is mitigated by the first and sixth rows of this table.

### 18.3 FDIR architecture > 18.3.5 Key design principles
- BEFORE: **Ground override.** Every autonomous action must be commandable — and *inhibitable* — from the ground.
- AFTER: **Ground override.** Every autonomous action must be commandable, and *inhibitable*, from the ground.

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Identifier** — unique procedure number (e.g.
- AFTER: **Identifier**: unique procedure number (e.g.

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Purpose** — what the procedure accomplishes
- AFTER: **Purpose**: what the procedure accomplishes

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Preconditions** — system state required before starting
- AFTER: **Preconditions**: system state required before starting

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Steps** — ordered list of actions, verifications and decisions
- AFTER: **Steps**: ordered list of actions, verifications and decisions

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Expected results** — what should happen at each step
- AFTER: **Expected results**: what should happen at each step

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Recovery actions** — what to do if the expected results are not observed
- AFTER: **Recovery actions**: what to do if the expected results are not observed

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: **Post-conditions** — system state after successful completion
- AFTER: **Post-conditions**: system state after successful completion

### 18.4 Operational procedures > 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)
- BEFORE: The discipline is in items 5 and 6: every step states what *should* be seen and what to do if it is not. A procedure without expected results is a wish list.
- AFTER: Items 5 and 6 carry the discipline: every step states what *should* be seen and what to do if it is not, and a procedure without expected results gives the operator nothing to check against.

### 18.4 Operational procedures > 18.4.3 Example: science observation procedure for EOSat-3U
- BEFORE: Its numeric limits (state of charge, pointing error, timings) are illustrative EOSat-3U values derived from the budgets of this book, not flight values.
- AFTER: Its numeric limits (state of charge, pointing error, timings) are illustrative EOSat-3U values derived from the budgets of this book and are not flight values.

### 18.4 Operational procedures > 18.4.3 Example: science observation procedure for EOSat-3U
- BEFORE: A contingency procedure — safe-mode recovery, say (card CTG-12 of Chapter 19 §19.4.5) — has the same shape but its preconditions are the *diagnosis*:
- AFTER: A contingency procedure, such as safe-mode recovery (card CTG-12 of Chapter 19 §19.4.5), has the same shape, but its preconditions are the *diagnosis*:

### 18.4 Operational procedures > 18.4.3 Example: science observation procedure for EOSat-3U
- BEFORE: Recovery without a diagnosis is the most common way to enter safe mode twice.
- AFTER: Recovering without a diagnosis is the most common reason for a second entry into safe mode.

### 18.5 Anomaly response process > 18.5.2 Anomaly response workflow
- BEFORE: **Detect** — a telemetry alarm, an on-board event report or an operator observation.
- AFTER: **Detect**: a telemetry alarm, an on-board event report or an operator observation.

### 18.5 Anomaly response process > 18.5.2 Anomaly response workflow
- BEFORE: **Make safe** — put and keep the spacecraft in a state that survives until the next pass: execute the matching card if there is one, or confirm that FDIR has already done so (load shedding, Safe mode); send nothing that cannot be verified.
- AFTER: **Make safe**: put and keep the spacecraft in a state that survives until the next pass: execute the matching card if there is one, or confirm that FDIR has already done so (load shedding, Safe mode); send nothing that cannot be verified.

### 18.5 Anomaly response process > 18.5.2 Anomaly response workflow
- BEFORE: **Diagnose** — gather additional telemetry (FDIR log, event history, trends), correlate events with orbit position and recent commands, rule out the ground, and form a hypothesis; for an unknown anomaly, plan the response, if necessary through an anomaly review board.
- AFTER: **Diagnose**: gather additional telemetry (FDIR log, event history, trends), correlate events with orbit position and recent commands, rule out the ground, and form a hypothesis; for an unknown anomaly, plan the response, if necessary through an anomaly review board.

### 18.5 Anomaly response process > 18.5.2 Anomaly response workflow
- BEFORE: **Recover** — execute the recovery commands one step at a time, verifying each in telemetry before the next, and confirm that the spacecraft has returned to the expected state.
- AFTER: **Recover**: execute the recovery commands one step at a time, verifying each in telemetry before the next, and confirm that the spacecraft has returned to the expected state.

### 18.5 Anomaly response process > 18.5.2 Anomaly response workflow
- BEFORE: **Close out** — record the anomaly, root cause, response and lessons learned in the anomaly report (§18.5.3), and turn each lesson into a tracked change to a procedure, an FDIR rule, the ConOps or a requirement (Chapter 19 Table 19.15).
- AFTER: **Close out**: record the anomaly, root cause, response and lessons learned in the anomaly report (§18.5.3), and turn each lesson into a tracked change to a procedure, an FDIR rule, the ConOps or a requirement (Chapter 19 Table 19.15).

### 18.5 Anomaly response process > 18.5.2 Anomaly response workflow
- BEFORE: Two rules of thumb from agency practice:
- AFTER: Agency practice adds rules of thumb:

### 18.5 Anomaly response process > 18.5.4 Real mission example: Kepler reaction-wheel failure
- BEFORE: **Second failure:** wheel 4 failed ten months later; two wheels remaining — insufficient for fine pointing
- AFTER: **Second failure:** wheel 4 failed ten months later, leaving two wheels, which is insufficient for fine pointing

### 18.5 Anomaly response process > 18.5.4 Real mission example: Kepler reaction-wheel failure
- BEFORE: *Lesson: creative operational workarounds can save missions. FDIR should be designed with graceful degradation, not just "safe mode or nothing" — which is the operational counterpart of the 3-of-4 wheel reliability argument in Chapter 15 §15.4.6.*
- AFTER: Creative operational workarounds can save missions. FDIR should be designed for graceful degradation rather than a choice between safe mode and nothing; this is the operational counterpart of the 3-of-4 wheel reliability argument in Chapter 15 §15.4.6.

### 18.6 Returning to UniSat-1: modes and FDIR for a 1U demonstrator
- BEFORE: UniSat-1 has passive magnetic attitude control, no wheels, no star tracker, a UHF beacon and a single payload — so most of Table 18.1 does not apply.
- AFTER: UniSat-1 has passive magnetic attitude control, no wheels, no star tracker, a UHF beacon and a single payload, so most of Table 18.1 does not apply.

### 18.6 Returning to UniSat-1: modes and FDIR for a 1U demonstrator
- BEFORE: The FDIR rules reduce to four: the watchdog reset, the battery under-voltage trip to Safe, the 48-hour no-uplink timer, and the EDAC scrub on the custom OBC — the last two being the mitigations recorded against risk R-03 in Chapter 15 §15.5.
- AFTER: The FDIR rules reduce to four: the watchdog reset, the battery under-voltage trip to Safe, the 48-hour no-uplink timer, and the EDAC scrub on the custom OBC; the last two are the mitigations recorded against risk R-03 in Chapter 15 §15.5.

### 18.6 Returning to UniSat-1: modes and FDIR for a 1U demonstrator
- BEFORE: UniSat-1 can afford a student operations team precisely because its FDIR has nothing to do in a hurry.
- AFTER: UniSat-1 can afford a student operations team because its FDIR leaves nothing that has to be done in a hurry.

### Problems
- BEFORE: Verify the three properties of §18.2.2 — Safe reachable from every state, Safe exited only by ground command, no transition dependent on a resource the destination does not maintain — and identify one transition in Figure 18.1 (§18.2.2) that would violate the third property if Eclipse were implemented as a full mode with its own attitude control.
- AFTER: Verify the three properties of §18.2.2 (Safe reachable from every state, Safe exited only by ground command, no transition dependent on a resource the destination does not maintain) and identify one transition in Figure 18.1 (§18.2.2) that would violate the third property if Eclipse were implemented as a full mode with its own attitude control.
