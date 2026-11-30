# Chapter 18 — Mission Operations and FDIR

> **Recommended background.** ECSS-E-ST-70-11C Rev.1 (Space segment operability); ECSS-E-ST-70-32C (Test and operations procedure language); ECSS-E-ST-70-41C (Packet utilisation standard); GSFC-STD-1000 Rev. I (GOLD Rules), Rule 1.17 (Safe Hold Mode); see also the NASA Fault Management Handbook (NASA-HDBK-1002, Draft 2, never approved). This chapter builds on the *concept* of a ConOps (mission phases, segments and the idea of operational modes) introduced in Chapter 4 §4.8, on the ground-segment architecture and operations timeline of Chapter 17, on the per-mode power budget of Chapter 8 Table 8.5 and Chapter 9, and on the FMECA and single-point-failure analysis of Chapter 15. It supplies the operational detail: the full mode table, the mode-transition logic, the FDIR architecture, procedures and anomaly response.

## Learning objectives

By the end of this chapter, you will be able to:

1. Structure a Concept of Operations document and specify operational modes with entry and exit conditions
2. Draw the mode-transition state machine for a spacecraft and check that safe mode is reachable from every state
3. Design an FDIR (fault detection, isolation and recovery) architecture with a hierarchy of autonomous responses
4. Write operational procedures for routine and contingency operations in the ECSS-E-ST-70-32C structure
5. Describe the anomaly-response process with escalation levels and document an anomaly

Vendor products named in this chapter are representative examples, and naming one does not endorse it.

---

## 18.1 The ConOps as an operations document

The ConOps connects the engineering design to the way the spacecraft will actually be flown: it describes *how* the system will be used as well as *what* it can do. Chapter 4 introduced it as a mission-definition artefact (the phases of the mission, the three segments and the notion that a spacecraft has modes) because those decisions shape the architecture. By the time the design reaches PDR the same document has acquired a second audience: the people who will fly the spacecraft. This chapter is written for them.

*[Source: ECSS-E-ST-70-11C Rev.1 (Space Segment Operability); NASA SEH Rev 2 Appendix S (ConOps annotated outline: §3.4 modes of operation, §5 support environment, §6 nominal and off-nominal scenarios, §7.2 organisational impacts). Further reading (not open access): IEEE 1362, since superseded by ISO/IEC/IEEE 29148]*

### 18.1.1 ConOps structure

A complete ConOps document covers:

1. **Mission overview**: objectives, stakeholders, success criteria (Chapter 4)
2. **System description**: space segment, ground segment, user segment (Chapter 8 §8.1, Chapter 17)
3. **Operational scenarios**: nominal operations, contingency operations
4. **Operational modes**: definition, transitions, constraints (§18.2)
5. **Resource management**: power, data and propellant budgets over time (Chapters 9, 11, 12)
6. **Communication plan**: contact schedule, data flow, latency requirements (Chapter 17 §17.2)
7. **Staffing plan**: personnel, shifts, training requirements (Chapter 17 §17.4)
8. **Maintenance and logistics**: software updates, ground-equipment maintenance

Items 3, 4 and 8 are the ones that only operations people write well, and they are the ones most often missing at PDR.

### 18.1.2 Autonomy: where the line falls

Every ConOps embodies a decision about how much the spacecraft does on its own. The decision is driven by contact time (a LEO CubeSat is out of view of a single station about 85 % of the time, Chapter 17 §17.2.3) and by staffing cost. The two reference points are:

- **Ground-driven:** the spacecraft executes a time-tagged command schedule uploaded each day; any deviation is handled by entering safe mode and waiting. Simple flight software, expensive operations, slow recovery.
- **On-board autonomy:** the spacecraft plans its own imaging from an uploaded target list, manages its own power and data, and recovers from most faults without the ground. Complex flight software, cheap operations, fast recovery.

ESA's PROBA-2 (launched in November 2009) is a well-documented demonstration of where the second option leads for a small satellite. It was built to demonstrate on-board autonomy: ESA describes it as able to look after itself on a day-to-day basis, with its navigation and manoeuvre computations performed on board. In place of a conventional flight-control team, a small team at ESA's Redu centre in Belgium runs it through a largely automated ground segment that supports unsupervised passes; in its first ten years it made more than 32 000 passes over the Redu and Svalbard stations. Investment in on-board autonomy pays back directly in operations cost. *[Source: ESA, "Proba-2 operations", 2009; ESA, "A decade probing the Sun", 2019]*

---

## 18.2 Operational modes

Every spacecraft has a defined set of operational modes. Each mode specifies which subsystems are active, the power consumption and the data rates, and also the conditions under which the spacecraft enters and leaves it.

### 18.2.1 Mode table for the 3U EO CubeSat

Table 18.1 is the canonical mode table for the 3U Earth-observation running example, **EOSat-3U**. The four power figures for Safe, Nominal, Imaging and Downlink are the same ones used in Chapter 4 Table 4.1 (the illustrative three-row version), in Chapter 8 Table 8.5 (the per-subsystem breakdown) and in the Chapter 9 array and battery sizing; the eclipse load is Chapter 8's 4.5 W. Chapter 12 §12.5.3 notes that the *equipment-based* downlink-mode load, ≈ 11 W, is above its 10 W allocation. This is an open budget item that the operations concept has to respect (no slews during a pass, heaters inhibited if needed) until the allocation or the design is changed.

**Table 18.1 — Operational modes of EOSat-3U (3U Earth-observation CubeSat, 500 km SSO)**

| Mode | Description | Power (W) | Data rate | Typical duration | Entry condition |
|------|------------|-----------|-----------|-----------------|----------------|
| **Safe** | Minimum functionality; survival only; sun-pointing by magnetic control; payload and wheels off | 4.0 | Beacon only | Until the ground intervenes | Autonomous fault detection (FDIR Level 3) or ground command |
| **Detumble** | Reduce angular rate after deployment with magnetorquers only | —, magnetorquers only | Housekeeping only (100 bit/s) | Minutes to hours | Post-separation; angular rate above threshold |
| **Nominal (standby)** | Sun-pointing; all subsystems powered and ready; wheel desaturation runs here | 5.0 | Housekeeping telemetry (1 kbit/s) | Between activities | After detumble; idle periods |
| **Imaging (science)** | Payload operating; fine pointing on wheels and star tracker | 13.5 | Science data to mass memory | Target-dependent (≈ 1 min per pass) | Scheduled; fine pointing achieved; battery state of charge above limit |
| **Downlink** | High-rate S-band transfer to ground | 10.0 | 1–4 Mbit/s (Chapter 11 §11.8.1) | During ground contact (≈ 6 min) | Station in view; link established |
| **Eclipse** | Reduced operations in shadow; heaters as required | 4.5 | Housekeeping only | ≈ 36 min per orbit (Chapter 7 §7.7) | Sun not in view |

EOSat-3U has no propulsion, so there is no manoeuvre mode; momentum desaturation with the magnetorquers (Chapter 10 §10.5) is a sub-state of Nominal. A mission with propulsion adds a **Manoeuvre** mode (housekeeping only, strict attitude constraints, typically 15–25 W for a larger bus) with its own entry conditions. The Detumble row gives no power figure; the Chapter 19 walk-through finds this gap and puts the load at about 3.9 W, the Safe equipment set (finding RF-01).

Two checks apply to every mode table:

- **Safe mode must be power-positive in the worst case.** With the 4.0 W safe-mode load the EOSat-3U array of Chapter 9 §9.2 still charges the battery in a tumbling attitude, though with little to spare; Chapter 9 §9.4.11 uses the same 4.0 W as the cold-case internal dissipation.
- **Eclipse must be survivable from any mode.** The battery sizing of Chapter 9 §9.3 uses the 4.5 W eclipse load; if the spacecraft is still in Downlink when it enters shadow, the 10 W load must be shed within the battery's margin.

### 18.2.2 Mode-transition state machine

The mode table says what each mode is; the state machine of Figure 18.1 says how the spacecraft moves between them. Three properties are required of it: every state must have a path to Safe; Safe must have a path back to Nominal that *requires a ground command*; and no transition may depend on a resource (power, attitude knowledge) that the destination mode does not itself maintain.

![EOSat-3U mode-transition state machine](../assets/figures/fig_mode_state_machine.png)

**Figure 18.1** — Mode-transition state machine of EOSat-3U. Detumble is entered at separation and hands over to Nominal once the angular rate is below threshold; Imaging and Downlink are excursions from Nominal entered on schedule or on station contact and returning on completion; Eclipse is entered from Nominal, Imaging or Downlink when the Sun leaves the field of view and returns to Nominal when it reappears. A fault in any state leads to Safe mode, which is left only by ground command (or, if the rate limit is exceeded, by re-entering Detumble).

Reading Figure 18.1: Detumble is entered once at separation and again from Safe if the rate limit is exceeded; Nominal is the hub; Imaging and Downlink are excursions from Nominal that return on completion or on loss of their entry condition; Safe is reachable from every state by a fault and is left only by ground command. A fault during Downlink goes straight to Safe without passing through Nominal, because the intermediate transition could be the thing that is broken. The direct Detumble → Nominal hand-over is tested in the Chapter 19 walk-through and does not hold in LEOP, because Nominal needs the star tracker and the wheels, which are not yet commissioned (finding RF-06).

---

## 18.3 FDIR architecture

FDIR (fault detection, isolation and recovery) is the spacecraft's autonomous ability to detect failures, determine which component failed and take corrective action, all without ground intervention.

*[Source: ECSS-E-ST-70-11C Rev.1 §5.7.5 (on-board fault management); GSFC-STD-1000 Rev. I, Rule 1.17 (Safe Hold Mode); see also NASA-HDBK-1002 (Draft 2, not approved)]*
*[URL: https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000]*

### 18.3.1 Why FDIR is critical for CubeSats

- **Limited ground contact:** LEO CubeSats are out of view ≈ 85 % of the time
- **No crewed intervention:** unlike the ISS, there is nobody on board to fix anything
- **Thermal constraints:** a safe mode must hold thermal limits within minutes (Chapter 9 §9.4.11: the EOSat-3U cold case drops 6.9 °C in one 36-minute eclipse)
- **Power constraints:** the battery can discharge completely in one eclipse without load shedding

### 18.3.2 FDIR hierarchy

FDIR is layered (Figure 18.2). Each level detects a class of fault, responds within a characteristic latency, and hands the problem up to the next level if its response does not clear the fault. The ground is the top level, so every autonomous action must be visible in telemetry and reversible by command.

| Level | Detection | Response | Latency | Example |
|-------|-----------|----------|---------|---------|
| **0 — Hardware** | Built-in watchdog | Component reset | Milliseconds | Processor watchdog timer |
| **1 — Unit** | Unit-level monitoring | Unit reconfiguration | Seconds | EPS over-current trip |
| **2 — Subsystem** | Subsystem health check | Subsystem fallback mode | Seconds to minutes | Switch to backup star tracker |
| **3 — System** | System-level anomaly detection | Mode change (enter Safe) | Minutes | Transition to safe mode |
| **4 — Ground** | Human-in-the-loop diagnosis | Ground-command recovery | Hours to days | Anomaly investigation and patch |

![FDIR hierarchy from hardware watchdog to ground](../assets/figures/fig_fdir_hierarchy.png)

**Figure 18.2** — The FDIR hierarchy as a layered pyramid. Each layer, from the Level 0 hardware watchdog at the base to the Level 4 ground at the apex, has its own detection means, response and characteristic latency; a fault that a layer cannot clear escalates upward, and the ground can override any autonomous action because every one is visible in telemetry and reversible by command.

### 18.3.3 FDIR decision flow

Figure 18.3 shows what the spacecraft does once a fault has been detected. The left branch is *fail operational*: the fault is isolated to one unit, which is switched off or replaced by its backup or by a fallback mode, and the mission continues. The right branch is *fail safe*: if the fault cannot be isolated, or the reconfiguration does not clear it, the spacecraft enters Safe mode and waits for the ground.

![FDIR decision flow from fault detection to return to nominal](../assets/figures/fig_fdir_flow.png)

**Figure 18.3** — FDIR decision flow. A fault detected by on-board monitoring is either isolated and recovered on board (Levels 1–2) or, if it cannot be isolated or the recovery fails, sends the spacecraft to Safe mode (Level 3). The return from Safe to Nominal is made only by ground command, after the ground has read the FDIR log and cleared or inhibited the cause (Level 4; contingency card CTG-12 of Chapter 19 §19.4.5).

The "cannot isolate" branch needs the most care. A spacecraft that cannot tell *which* unit has failed must not guess; it goes to Safe and lets the ground diagnose with the full telemetry history. The Hitomi loss of Chapter 15 §15.4.7 is the canonical example of an autonomous system acting on a wrong isolation.

### 18.3.4 Common CubeSat FDIR rules

| Fault | Detection method | Threshold | Response |
|-------|-----------------|-----------|----------|
| Processor lock-up | Watchdog timer | No heartbeat for 60 s | Hardware reset (Level 0) |
| Battery under-voltage | EPS voltage monitor | $V_{\text{bat}} <$ 6.0 V | Load shedding; enter Safe |
| Battery over-temperature | Temperature sensor | $T_{\text{bat}} >$ 45 °C | Disable charging; reduce loads |
| Attitude loss | No attitude solution for 5 min | AOCS health-flag timeout | Enter Detumble |
| Communication loss | No uplink for 48 h | Timer-based | Reset TT&C; revert to beacon mode |
| Memory corruption | EDAC error count | > 10 uncorrectable errors/h | Memory scrub; reboot from backup image |
| Solar-array current anomaly | Current sensor | $I_{\text{SA}} <$ expected − 30 % | Check attitude; enter Nominal (standby) |
| Reaction-wheel over-speed | Wheel-speed monitor | $\omega >$ 6 000 rpm | Reduce momentum; desaturate (Chapter 10 §10.5) |

Each rule should trace to a row of the FMECA (Chapter 15 §15.4): the FMECA says what can fail and how it would be detected; the FDIR rule says what the spacecraft does about it. The UniSat-1 register's R-03 (custom OBC in the radiation environment) is mitigated by the first and sixth rows of this table.

### 18.3.5 Key design principles

1. **Safe mode must always work.** It is the last resort; it must be tested exhaustively, including from every other mode and in eclipse.
2. **Fail operational, then fail safe.** Try to continue the mission before giving up.
3. **No single fault should cause mission loss.** Cross-reference with the single-point-failure list of Chapter 15 §15.4.4.
4. **Ground override.** Every autonomous action must be commandable, and *inhibitable*, from the ground.
5. **Logging.** Record every fault event in non-volatile memory for post-analysis; an FDIR action that leaves no trace cannot be diagnosed.

---

## 18.4 Operational procedures

*[Source: ECSS-E-ST-70-32C (Test and Operations Procedure Language); ECSS-E-ST-70-01C (On-board control procedures)]*

### 18.4.1 Procedure types

| Type | Purpose | Execution | Example |
|------|---------|-----------|---------|
| **Nominal** | Routine scheduled operations | Automated (timeline) or manual | Science observation sequence |
| **Contingency** | Response to known anomaly types | Semi-automated; operator decision | Safe-mode recovery |
| **Emergency** | Response to critical unexpected events | Manual; real-time decision | Communication-loss recovery |
| **Maintenance** | Periodic calibration or updates | Scheduled manual | Magnetometer calibration |

### 18.4.2 Procedure structure (mapped to ECSS-E-ST-70-32C)

ECSS-E-ST-70-32C (§5.1 and Annex A) builds a procedure from an optional preconditions body, a main body of steps, an optional watchdog body that handles contingencies and an optional confirmation body that checks the goal was met. A written operations procedure expands these into seven parts:

1. **Identifier**: unique procedure number (e.g. NOM-02)
2. **Purpose**: what the procedure accomplishes
3. **Preconditions**: system state required before starting
4. **Steps**: ordered list of actions, verifications and decisions
5. **Expected results**: what should happen at each step
6. **Recovery actions**: what to do if the expected results are not observed
7. **Post-conditions**: system state after successful completion

Items 5 and 6 carry the discipline: every step states what *should* be seen and what to do if it is not, and a procedure without expected results gives the operator nothing to check against.

### 18.4.3 Example: science observation procedure for EOSat-3U

Table 18.2 writes the seven parts of §18.4.2 as an operations reference card, in the card format of Chapter 19 (§19.4.1). Telecommands are given in the request notation of the Packet Utilisation Standard, TC[service, subtype] (ECSS-E-ST-70-41C; the services used are listed in Chapter 19 §19.4.1). In routine operations steps 2–8 are not sent live: they are loaded at the previous pass as time-tagged commands (TC[11,4]), and the card is then the specification of what the on-board schedule does and what the operator checks on the next pass. Its numeric limits (state of charge, pointing error, timings) are illustrative EOSat-3U values derived from the budgets of this book and are not flight values.

**Table 18.2** — Operations reference card NOM-02, "Imaging session (Earth-observation target acquisition)", for EOSat-3U.

| Field | Content |
|-------|---------|
| **Card** | NOM-02 — Imaging session (Earth-observation target acquisition) |
| **Phase / category** | Nominal operations — nominal procedure |
| **Positions** | Lead: payload operator (PAY). Support: AOCS, EPS/thermal (EPS), flight director (FD) for GO |
| **Objective** | Acquire the scheduled target strip with the imager and store it in mass memory |
| **Preconditions (GO)** | Mode = Nominal; slew to the target attitude completed in Nominal before the window (Chapter 12 §12.5.3); battery state of charge (SoC) > 60 %; target window opens within 10 min; free science storage ≥ the predicted image volume; no ground pass overlapping the window |
| **Required telemetry** | AOCS mode and pointing error (< 0.1°); battery SoC (> 60 %) and bus voltage (7.0–8.4 V); payload power status, temperature (within the operating range) and frame counter; mass-memory fill |
| **Abort / no-go** | Fine pointing not reached after one retry; payload fails to power on after three attempts; SoC falls below 50 % during the session; any FDIR event — then payload to standby and OFF, remain in Nominal, raise an anomaly report (§18.5.3) |
| **End state / next card** | Mode = Nominal, payload OFF, imagery stored and catalogued for the next downlink — next card NOM-03 (data downlink) |

| Step | Action | Telecommand | Verification (expected telemetry) / if not met |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirm the AOCS is in fine pointing | — (periodic AOCS housekeeping, ST[3]) | AOCS mode = FINE, pointing error < 0.1°. If not: wait 60 s and check again; if still not achieved, abort and remain in Nominal |
| 2 | Switch the payload on | TC[8,1] payload power ON | TM[1,7] completion; payload power = ON within 5 s. If not: repeat once; after three failures abort and log an anomaly |
| 3 | Wait for payload thermal stabilisation (90 s) | — | Payload temperature within its operating range |
| 4 | Set the payload to imaging mode | TC[8,1] payload mode IMAGING | Payload status = IMAGING; frame counter incrementing |
| 5 | Wait for the target (ground-predicted start time) | — | Imaging starts at the predicted time ± 5 s |
| 6 | Collect imagery for the scheduled duration (≈ 1 min) | — | Frame counter and mass-memory fill rising at the predicted rate |
| 7 | Set the payload to standby | TC[8,1] payload mode STANDBY | Payload status = STANDBY |
| 8 | Switch the payload off (if no further target on this orbit) | TC[8,1] payload power OFF | Payload power = OFF; bus load back to the Nominal value (≈ 5 W) |

A contingency procedure, such as safe-mode recovery (card CTG-12 of Chapter 19 §19.4.5), has the same shape, but its preconditions are the *diagnosis*: "FDIR log read out and cause identified; cause cleared or inhibited; battery SoC > 80 %". Recovering without a diagnosis is the most common reason for a second entry into safe mode.

---

## 18.5 Anomaly response process

*[Source: ECSS-E-ST-70C §5.8.2.3 (anomaly review board) and Annex H (operations anomaly report); see also NASA-HDBK-1002 (Draft 2, not approved)]*

### 18.5.1 Anomaly escalation levels

| Level | Severity | Response time | Authority | Example |
|-------|----------|--------------|-----------|---------|
| **Green** | Informational | Next working day | Operations engineer | Minor parameter outside expected range |
| **Yellow** | Warning | Within 4 hours | Lead operator | Subsystem performance degraded |
| **Orange** | Serious | Within 1 hour | Flight director | Mode change required; mission impact |
| **Red** | Critical | Immediate | Project manager + flight director | Mission-threatening; safe mode entered |

### 18.5.2 Anomaly response workflow

The response to an anomaly follows five steps, whatever the severity; the severity of §18.5.1 sets only how fast each step must be done and who must authorise it. The full anomaly-handling practice, with the catalogue of contingency cards, is the subject of the companion volume on mission operations; Chapter 19 §19.6 uses these steps to test the design against injected anomalies.

1. **Detect**: a telemetry alarm, an on-board event report or an operator observation. Assess at once: is this a known anomaly type with a contingency or emergency card (Chapter 19 §19.4 gives two for EOSat-3U; the full catalogue is in the companion volume on mission operations)? Assign a severity level (§18.5.1).
2. **Make safe**: put and keep the spacecraft in a state that survives until the next pass: execute the matching card if there is one, or confirm that FDIR has already done so (load shedding, Safe mode); send nothing that cannot be verified.
3. **Diagnose**: gather additional telemetry (FDIR log, event history, trends), correlate events with orbit position and recent commands, rule out the ground, and form a hypothesis; for an unknown anomaly, plan the response, if necessary through an anomaly review board.
4. **Recover**: execute the recovery commands one step at a time, verifying each in telemetry before the next, and confirm that the spacecraft has returned to the expected state.
5. **Close out**: record the anomaly, root cause, response and lessons learned in the anomaly report (§18.5.3), and turn each lesson into a tracked change to a procedure, an FDIR rule, the ConOps or a requirement (Chapter 19 Table 19.15).

Agency practice adds rules of thumb: *rule out the ground first* (a silent spacecraft is more often a mis-pointed antenna or a wrong frequency than a dead transmitter), and *do not send a command you cannot verify* (every uplink in step 4 is followed by a telemetry check before the next).

### 18.5.3 Anomaly report fields

| Field | Description |
|-------|------------|
| **Anomaly ID** | Unique identifier (e.g. ANO-2026-042) |
| **Date/time (UTC)** | When the anomaly was detected |
| **Severity** | Green / Yellow / Orange / Red |
| **Affected subsystem** | EPS, AOCS, TT&C, payload, … |
| **Observation** | What was observed (telemetry values, trends) |
| **Diagnosis** | Root-cause analysis |
| **Action taken** | Commands sent, procedures executed |
| **Result** | System state after the response |
| **Status** | Open / resolved / under investigation |
| **Lessons learned** | Preventive measures for the future |

### 18.5.4 Real mission example: Kepler reaction-wheel failure

NASA's Kepler space telescope lost reaction wheel 2 in July 2012, followed by wheel 4 in May 2013. The anomaly response:

1. **Detection:** elevated friction torque in the wheel-2 housekeeping telemetry
2. **Assessment:** known degradation signature; monitoring intensified
3. **Failure:** wheel 2 ceased operation; the mission continued on three wheels
4. **Second failure:** wheel 4 failed ten months later, leaving two wheels, which is insufficient for fine pointing
5. **Recovery:** the engineering team developed the "K2" mission concept using solar radiation pressure as a "virtual third wheel"
6. **Result:** K2 observed from 2014 until the spacecraft ran out of fuel on 30 October 2018; Kepler and K2 together are credited with more than 2 600 confirmed exoplanet discoveries

Creative operational workarounds can save missions. FDIR should be designed for graceful degradation rather than a choice between safe mode and nothing; this is the operational counterpart of the 3-of-4 wheel reliability argument in Chapter 15 §15.4.6.

*[Source: Howell et al., "The K2 Mission: Characterization and Early Results", PASP, 2014; NASA, Kepler mission retirement, 2018]*

---

## 18.6 Returning to UniSat-1: modes and FDIR for a 1U demonstrator

UniSat-1 has passive magnetic attitude control, no wheels, no star tracker, a UHF beacon and a single payload, so most of Table 18.1 does not apply. Its mode set is three states:

| Mode | Description | Power | Entry condition |
|------|------------|-------|----------------|
| **Safe (beacon)** | OBC and beacon only; payload off | Minimum, power-positive in any attitude (Chapter 9 §9.5) | Any FDIR trigger; also the state after every reset |
| **Nominal** | Payload sampling at the science rate; housekeeping stored | Nominal load of Chapter 9 §9.5 | Ground command, after beacon health confirmed |
| **Downlink** | UHF transmitter at full rate during a pass | Transmit load | Station in view; scheduled by uplinked pass list |

There is no Detumble (the permanent magnet and hysteresis rods do that passively over days) and no Imaging (the magnetometer runs continuously in Nominal). The FDIR rules reduce to four: the watchdog reset, the battery under-voltage trip to Safe, the 48-hour no-uplink timer, and the EDAC scrub on the custom OBC; the watchdog reset and the EDAC scrub are the mitigations recorded against risk R-03 in Chapter 15 §15.5. The safe-mode recovery procedure is one page long, and because Safe is power-positive and thermally benign, the spacecraft can sit in it for weeks: UniSat-1 can afford a student operations team because its FDIR leaves nothing that has to be done in a hurry.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| ConOps | Defines *how* the system is operated: modes, transitions, schedules, staffing; the concept is in Chapter 4, the operational detail here |
| Operational modes | EOSat-3U (Table 18.1): Safe 4 W, Nominal 5 W, Imaging 13.5 W, Downlink 10 W, Eclipse 4.5 W; Safe must be power-positive, Eclipse survivable from any mode |
| Mode transitions | Defined by entry/exit conditions; Safe reachable from every mode and left only by ground command |
| FDIR | Five levels: hardware → unit → subsystem → system → ground; Safe is the last resort; "cannot isolate" goes to Safe, never guesses (Figure 18.3) |
| Procedures | Nominal, contingency, emergency, maintenance; written as operations reference cards (Table 18.2; Chapter 19 §19.4); every step has an expected result and a recovery action |
| Anomaly response | Detect → make safe → diagnose → recover → close out (tested against the design in Chapter 19 §19.6); rule out the ground first |
| Design principles | Safe mode must always work; fail operational before fail safe; ground override always; log everything |

---

## Problems

1. **Mode table.** Construct the operational-mode table for a 6U CubeSat with a cold-gas propulsion system and an X-band downlink: at least six modes with power, data rate, typical duration and entry condition. Identify which mode has the highest power and check, using the battery-sizing method of Chapter 9 §9.3, whether the spacecraft could survive entering eclipse in that mode.

2. **State machine.** Draw the mode-transition state machine for the spacecraft of Problem 1. Verify the three properties of §18.2.2 (Safe reachable from every state, Safe exited only by ground command, no transition dependent on a resource the destination does not maintain) and identify one transition in Figure 18.1 (§18.2.2) that would violate the third property if Eclipse were implemented as a full mode with its own attitude control.

3. **Safe-mode power closure.** EOSat-3U enters Safe in a tumbling attitude. Using the solar-array area of Chapter 9 §9.2 and assuming the orbit-average projected area of a tumbling 3U is 40 % of its maximum, compute the orbit-average generated power at end of life and compare it with the 4.0 W safe-mode load plus the 4.5 W eclipse load for 36 minutes per orbit. Is Safe power-positive? If not, which safe-mode load would you remove first?

4. **FDIR rule set.** Write five FDIR rules for the UniSat-1 mission (fault, detection method, threshold, response) in the format of §18.3.4, assigning each to a level of the hierarchy of §18.3.2. For each rule, cite the FMECA row or risk-register entry of Chapter 15 it responds to, and state how the ground can inhibit it.

5. **Isolation versus safe mode.** A 3U spacecraft carries two redundant magnetometers whose readings disagree by 30 %. Design the Level-2 isolation logic that decides which one to trust, state what third source of information it needs, and specify the condition under which it must give up and go to Safe instead. Relate your answer to the Hitomi sequence of Chapter 15 §15.4.7.

6. **Contingency procedure.** Write a safe-mode recovery procedure for EOSat-3U in the seven-part structure of §18.4.2, with at least eight steps, each with an expected result and a recovery action. The preconditions must include a diagnosis step; the post-conditions must leave the spacecraft in Nominal with the fault inhibited or cleared.

7. **Anomaly report.** The EOSat-3U OBC reboot counter increments three times in ten minutes while the spacecraft is over the South Atlantic, after which FDIR enters Safe. Complete the anomaly report of §18.5.3 for this event, assign a severity level from §18.5.1 with justification, and propose the two telemetry channels that would most quickly discriminate a single-event upset from a software fault.

8. **Autonomy trade.** Estimate the operations cost over three years for the 3U mission under the ground-driven and on-board-autonomy options of §18.1.2 (use 95 kCAD per FTE-year and the staffing profiles of Chapter 17 §17.4.1), and estimate the additional flight-software cost of the autonomous option using the software line of Chapter 16 §16.2.1. At what mission duration does autonomy pay for itself?

9. **Weekend safe mode.** The spacecraft enters Safe on a Friday evening; the next staffed contact is Monday morning (≈ 60 hours, ≈ 38 orbits). Using Table 18.1 and the battery of Chapter 9 §9.3, decide whether EOSat-3U survives without intervention, then repeat for the case where Safe fails to shed the payload heater (an extra 1.5 W). State what the FDIR must guarantee for a mission with no weekend staffing to be acceptable.

---

## References

1. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 2025. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
2. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
3. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, the "GOLD Rules"), NASA GSFC, approved 19 August 2025, Rule 1.17. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000) See also (draft, not approved): NASA, *NASA Fault Management Handbook* (NASA-HDBK-1002, Draft 2), 2012. [https://www.nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf](https://www.nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf)
6. IEEE, *IEEE Guide for Information Technology — System Definition — Concept of Operations (ConOps) Document* (IEEE Std 1362-1998; superseded by ISO/IEC/IEEE 29148), IEEE, 1998. Further reading (not open access).
7. ESA, "Proba-2 operations" (web article), European Space Agency, 2009. [https://www.esa.int/Enabling_Support/Operations/Proba-2_operations2](https://www.esa.int/Enabling_Support/Operations/Proba-2_operations2)
8. Howell, S. B. et al., "The K2 Mission: Characterization and Early Results", *Publications of the Astronomical Society of the Pacific*, 126(938), pp. 398–408, 2014. [https://doi.org/10.1086/676406](https://doi.org/10.1086/676406)
9. ESA, "A decade probing the Sun" (web article), European Space Agency, 2019. [https://www.esa.int/Space_Safety/A_decade_probing_the_Sun](https://www.esa.int/Space_Safety/A_decade_probing_the_Sun)
10. NASA, "NASA Retires Kepler Space Telescope, Passes Planet-Hunting Torch" (news release), NASA, 2018. [https://www.nasa.gov/news-release/nasa-retires-kepler-space-telescope-passes-planet-hunting-torch](https://www.nasa.gov/news-release/nasa-retires-kepler-space-telescope-passes-planet-hunting-torch)
11. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 2008, §5.8.2.3 and Annex H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
12. ISO/IEC/IEEE, *Systems and software engineering — Life cycle processes — Requirements engineering* (ISO/IEC/IEEE 29148:2018), ISO, 2018. Further reading (not open access).
13. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, Appendix S (Concept of Operations Annotated Outline). [https://www.nasa.gov/reference/appendix-s-concept-of-operations-annotated-outline/](https://www.nasa.gov/reference/appendix-s-concept-of-operations-annotated-outline/)
