# Chapter 14 — Transition to Operations, In-Orbit Systems Engineering and End of Life

> **Recommended background.** ECSS-M-ST-10C Rev.1, §4.4 (the reviews of Phases D, E and F); NPR 7123.1D, Appendix G (entrance and success criteria for ORR, FRR, PLAR, DR and DRR); the JAXA *Hitomi Experience Report* (2016). This chapter is the systems engineer's side of O1, *Spacecraft Mission Operations*, Chapters 1, 12, 15 and 19, which describe the same events from the operations room. It uses the requirement baseline of Chapter 2, the configuration control of Chapter 6, the ΔV budget of Chapter 7, the review rules of Chapter 9 and the verification close-out of Chapter 13.

*EOSAT-1, Thursday 20 August 2026: launch.* The spacecraft leaves its dispenser, and on that day the systems engineering of the project changes character. Before launch the baseline could be changed by drawing, rebuilding or retesting; afterwards the hardware is fixed and the only things that can still change are the on-board software, its parameters, the ground products and the way the team flies. Many projects treat launch as the end of systems engineering and hand everything to operations. EOSAT-1's own history argues against that: the decision to give it a disposal burn was taken late, the reserve that protects the burn depends on how hard the atmosphere drags over two years, and the most damaging thing an operator can do to a spacecraft in orbit, as Hitomi showed, is to upload a parameter that nobody checked. This chapter covers what systems engineering must hand to operations, how it verifies the operations requirements before launch, how it runs the readiness reviews from ORR to CRR, how it keeps control of change once the spacecraft is flying, and how it plans, evidences and closes the end of the mission. It finds three problems in EOSAT-1's baseline on the way.

## Learning objectives

By the end of this chapter, you will be able to:

1. Specify the systems engineering content of the ORR, FRR, LRR, CRR, ELR and MCR, and of NASA's ORR, FRR, PLAR, DR and DRR.
2. Write operations requirements and plan their verification before launch.
3. Run in-flight change control for on-board software and parameters, and design the procedure that would have stopped the Hitomi loss.
4. Plan and evidence disposal compliance, including the propulsion reserves and their sensitivity, and close the project out.

---

## 14.1 What operations needs from systems engineering

O1 Chapter 1 describes the bridge from design to operations from the operator's side: the operations team inherits a spacecraft it did not design, and the quality of what it inherits sets how safely it can fly [O1]. From the systems engineer's side the bridge is a delivery of controlled items. Five of them matter most.

1. **The operational baseline.** ECSS-M-ST-40C defines baselines as the configurations approved at reviews (Chapter 6); the operational baseline, approved at the ORR, is the as-built baseline plus everything the ground needs to fly it: the spacecraft database of telecommands and telemetry, on-board parameter tables, on-board control procedures, monitoring limits, the flight operations manual and the cards [ECSS-M-ST-40].
2. **The operations requirements, verified.** The requirements that say what the spacecraft and ground must let operators do (Chapter 2, OR-xxx), closed by demonstration before ORR (Chapter 13).
3. **The constraints the design left behind.** Every requirement closed by an operating rule (SR-PWR-002's 77.9 % imaging duty), every waiver carried into orbit (Chapter 13 §13.5.4), every margin that is thin (the ΔV budget). Each must appear in the operations products as a constraint with a reason.
4. **The models.** The simulator, the power and thermal models, the orbit and lifetime models, with their validation status. Operations will rerun them in anomalies and in planning; they need to know where each model was validated and where it was not.
5. **The open risk.** The risk register (Chapter 10) does not stop at launch. R-02 (ΔV reserve eroded by drag), R-03 (disposal lifetime under low solar activity), R-06 (continuous imaging) and R-07 (unverified parameter change) are all Phase E risks, and each needs an owner in the operations team.

ECSS-M-ST-10C Rev.1 assigns the reviews that check this delivery: the operational readiness review at the end of Phase D, the flight and launch readiness reviews immediately before launch, the commissioning result review in Phase E, the end-of-life review at the end of the mission and the mission close-out review after disposal [ECSS-M-ST-10]. NPR 7123.1D gives NASA's set: operational readiness review, flight readiness review, post-launch assessment review (PLAR), critical event readiness reviews, post-flight assessment review, decommissioning review (DR) and disposal readiness review (DRR), with entrance and success criteria for each in its Appendix G [NPR-7123]. Appendix E of this book cross-references the two.

*[Source: ECSS-M-ST-10C Rev.1 §4.4.3; NPR 7123.1D Appendix G; O1 Chapters 1 and 12]*

The systems engineer's role across these reviews is constant: to show that what is being handed over, or decided, rests on controlled evidence. The operations team answers "can we fly it?"; systems engineering answers "is what you are flying the thing we verified, and do you know its limits?"

---

## 14.2 Operations requirements and their verification

### 14.2.1 Writing them early

Operations requirements are the requirements most often written too late. A team in Phase B writes power, mass and pointing requirements because the budgets force it to, and leaves "the spacecraft shall be operable" to Phase D, when the hardware that would have made it operable is already built. Chapter 2 §2.2.2 argues for writing them before PDR. Here we look at what they must contain to be verifiable.

An operations requirement states a capability the operators or the on-board autonomy must have, in terms that a demonstration can close. EOSAT-1's seed set has three (X-04):

- **OR-001**: after separation the spacecraft shall remain radio-silent and unpowered apart from the separation-timer circuit for 1800 s (`simulation.yaml phases.separation_timer_s`).
- **OR-002**: after 24 h with no accepted telecommand the spacecraft shall switch autonomously to the other transponder, and again every further 24 h (`ttc.yaml cmd_loss_switch_timeout_s` = 86 400 s).
- **OR-003**: every operations card shall be validated on the simulator against the current configuration before the ORR (`procedure_index.yaml`, 73 procedures).

A complete set for a spacecraft like EOSAT-1 adds requirements of four other kinds. **Observability**: every parameter an operations card verifies is in a housekeeping structure or can be fetched on demand, the rule the procedure auditor checks (Chapter 13 §13.5.3). **Commandability**: every function the cards need has a telecommand, and every hazardous telecommand is classed and protected (§14.4.2). **Autonomy bounds**: what the spacecraft does by itself, after how long, and what the ground must do to undo it (OR-002 is one). **Disposal**: what the spacecraft must be able to do at end of life, which for EOSAT-1 means lowering its perigee, depleting its propellant, stopping its wheels, opening its charge path and silencing its transmitters (§14.5).

### 14.2.2 Verifying them before launch

Operations requirements close by demonstration, often backed by test, and the demonstrations run on two facilities: the FlatSat or the protoflight model for the on-board half, and the simulator with the real ground segment for the ground half. Chapter 13 closed OR-001 to OR-003 in its worked example 13C: the timers match, the 73 cards were flown, and the static audit reports 0 findings. That example carries over to the ORR in the ways below.

First, an operations requirement that passes its own test can still contradict a parent requirement. OR-001's 1800 s meets OR-001 and falls 900 s short of the CubeSat Design Specification's 45-minute rule, a finding the series baseline gives to V2 and V1 [EOSAT1_SERIES_BASELINE]. The ORR must see both lines together.

Second, a demonstration on a simulator verifies the procedure against the simulator. Its value as evidence for the real spacecraft depends on the simulator's fidelity to the flight software and hardware, which is itself a verification item: the ORR should see a record of how the simulator was checked against the flight configuration (O1 Chapter 13 describes the campaign). For EOSAT-1 the simulator is configured from the same YAML files that define the spacecraft in this book, so a change to the configuration reaches both at once, and the consistency gates of Chapter 6 check that the files agree with each other.

---

## 14.3 Readiness reviews from the SE side

### 14.3.1 The chain

Figure 14.1 shows EOSAT-1's reviews from the acceptance review to the mission close-out, with the item each one hands on.

![Figure 14.1](figures/out/fig_d2_14_1_handover.png)

**Figure 14.1** — EOSAT-1 hand-over timeline: the reviews from AR to CRR in 2026 and from the end-of-life decision to the mission close-out in 2028, with the latest date for the ISED notice of decommissioning.

*[Source: analysis/ch14_operations_eol.py (14A); milestone dates X-07; figures/scripts/fig_d2_14_1_handover.py]*

**Table 14.1** — Intervals between EOSAT-1's late-lifecycle reviews (X-07 dates).

| From | To | Days | Months |
|---|---|---|---|
| AR (2026-05-11) | ORR (2026-06-22) | 42 | 1.4 |
| ORR | FRR (2026-07-27) | 35 | 1.1 |
| FRR | LRR (2026-08-18) | 22 | 0.7 |
| LRR | T0 (2026-08-20) | 2 | 0.1 |
| T0 | CRR (2026-09-17) | 28 | 0.9 |
| CRR | ELR (2028-08-21) | 704 | 23.1 |
| ELR | MCR (2028-10-16) | 56 | 1.8 |

*[Source: analysis/ch14_operations_eol.py (14A); the script asserts that T0 equals orbit.yaml `t0_epoch`]*

Launch is 59 days after the ORR, and the ELR comes 2.00 years after launch, at the end of the two-year active phase for which `prop.yaml` sizes the ΔV budget. The interval from ORR to launch is the window in which an open item from the ORR can still be closed without the spacecraft waiting; the 28 days from launch to CRR sit inside O1's planning range of one to three days of LEOP followed by two to four weeks of commissioning [O1], although Chapter 9 shows that the worst case of that range (31 days) overruns the CRR date and records the scheduling of the CRR as finding D2-DR-09.

### 14.3.2 Worked example 14A: the ORR evidence package

**Inputs.** O1's ORR checklist (O1 Table 12.4, ten lines, each answered by a record), the VCD of Chapter 13, the procedure index, the static auditor, and the configuration baseline at the ORR tag.

**Method.** For each checklist line, identify the controlled record that answers it and the requirement or VCD line it closes; then add the lines a systems engineer needs that an operations checklist does not ask for.

**Result.** Table 14.2.

**Table 14.2** — EOSAT-1 ORR evidence: O1's checklist lines with the systems engineering record behind each, and three lines added from the SE side.

| # | Question (after O1 Table 12.4) | Record | SE trace |
|---|---|---|---|
| 1 | Every card validated against the current database and simulator | Validation record per card; static audit, 73 scanned, 0 findings | OR-003 |
| 2 | Every LEOP and commissioning card flown end to end, in order | Simulation logs (7 LEOP, 13 commissioning) | OR-001, MR-001 path |
| 3 | Every contingency and emergency card exercised once | Simulation campaign matrix (30 contingency, 6 emergency) | SR-FDIR-001 |
| 4 | Two certified people per LEOP console | Training records | Operations plan |
| 5 | End-to-end data flow demonstrated | End-to-end test report | SR-DAT-001, IR-GS-001 |
| 6 | Station bookings and first-pass predictions | Network schedule | IR-GS-001 |
| 7 | Flight fault-protection configuration and MCS limits are the ones that will fly | Configuration baseline at the ORR tag; diff against AR tag | Operational baseline (Chapter 6) |
| 8 | Every open item closed or accepted with owner and date | Open-item list | VCD lines open at AR (Chapter 13 §13.5.4) |
| 9 | Authority matrix, voice loops and escalation rehearsed | GO/NO-GO matrix; simulation logs | Operations plan |
| 10 | Written first-pass plan, including the silent first pass | LEOP plan | OR-001 |
| 11 | Every operating constraint left by verification is in the operations products | Constraint list with source line (SR-PWR-002 duty ≤ 77.9 %; waived lines) | VCD "closed by operating rule" lines |
| 12 | Every Phase E risk has an operations owner and a trigger | Risk register at ORR | R-02, R-03, R-06, R-07 |
| 13 | Every on-board parameter and software load that operations may change has a change procedure | Parameter and software change procedure (§14.4.2) | R-07; finding D2-DR-18 |

*[Source: O1 Table 12.4; analysis/ch13_verification.py (13C) for the procedure counts and audit; X-09 for the risks]*

**Check.** The family counts in lines 2 and 3 (7 + 13 + 30 + 6) plus the 17 nominal cards give the 73 procedures of the index. Lines 11 to 13 are the systems engineer's additions: they ask whether the design's leftovers reached the operators. On EOSAT-1, line 13 fails at the ORR as the configuration stands (§14.4.2).

### 14.3.3 FRR, LRR and the operational freeze

By the FRR the operational baseline is frozen. ECSS-M-ST-10C Rev.1 has the FRR verify that the flight and ground segments, including the support functions, are ready for launch, and the LRR declare readiness for launch immediately before it [ECSS-M-ST-10]. From the systems engineering side the FRR asks two questions beyond the ORR: has anything changed since the ORR tag (each change after ORR is listed, with its impact analysis and its CCB decision), and are the ORR's open items closed? The LRR, two days before launch for EOSAT-1, is a poll of readiness; its SE content is a statement that the configuration is the FRR's.

### 14.3.4 The commissioning result review

The CRR closes the in-orbit verification lines of the VCD. For EOSAT-1 that means three lines of the Chapter 13 sample (MR-001 bands, SR-AOCS-001 pointing, SR-PL-001 ground sample distance) and every commissioning baseline that later trending will use. O1's COM-013 card ends with a poll of all positions and the declaration of mission phase 6, and the commissioning report records what was found [O1]. The systems engineer brings the VCD with its in-orbit lines closed or dispositioned, the list of anomalies found during commissioning with their requirement impact (§14.4.1), and an updated risk register. NASA's PLAR plays the same part after the early checkout [NPR-7123].

---

## 14.4 Systems engineering in Phase E

### 14.4.1 Anomalies as requirements feedback

O1 Chapter 17 sets out how an operations team handles an anomaly: detect, safe the spacecraft, diagnose, recover, and record [O1]. Systems engineering has a further job with each anomaly: deciding whether it says something about the requirements or the design. Three outcomes are possible, and the anomaly report should state which applies.

1. **The spacecraft met its requirement and the anomaly was operational.** A card was wrong, a limit was badly set, a plan exceeded a constraint. The fix is in the operations products, under the operations change process.
2. **The spacecraft did not meet a requirement.** The VCD line was closed on evidence that turns out not to hold in orbit. The line is reopened, the evidence that closed it is reviewed (was the analysis model wrong, did the test configuration differ from flight?), and the outcome is either an in-flight fix, an operating constraint with a waiver, or an accepted loss of performance.
3. **The requirement was wrong or missing.** The spacecraft did what it was asked and what it was asked was not enough. This is the most valuable outcome for the next mission and the one most often lost. The lessons archive of O1 Chapter 11 is where it goes, and Chapter 16 of this book shows what happens when such lessons are not carried forward.

A simple example from EOSAT-1's own configuration history illustrates the third case. The drag area in the configuration, 0.07 m², is smaller than the spacecraft's ram face of 0.0827 m² [EOSAT1_SERIES_BASELINE]. In flight, the measured decay rate would show a ballistic coefficient lower than the 77.9 kg/m² of the analysis. The anomaly report would then reopen the drag make-up line of the ΔV budget and the lifetime line of SR-EOL-001 together, because both rest on the same number. S5 owns the corrected value; the systems engineering point is that the trace from one configuration key to every requirement it supports (Chapter 2 §2.4.3) is what makes the reopening quick.

### 14.4.2 In-flight changes: software and parameters, and the Hitomi lesson

In orbit, a configuration change is a telecommand. EOSAT-1's command catalogue holds 220 telecommands. Five are classed critical (the two-step propulsion burn commands, the on-board computer reboot and unit switch, and the mission-phase declaration) and fifteen caution; one is classed normal and the remaining 199 carry no class. Among the unclassed commands are the ones that write on-board memory and parameters: `MEM_LOAD` (memory load, PUS service 6), `SET_PARAM` (parameter set, service 20) and the four attitude-control torque-gain loads (`AOCS_SET_TORQUE_GAIN_X`, `_Y`, `_Z` and `_ALL`). Only `OBCP_LOAD`, which loads an on-board control procedure, carries a caution class.

*[Source: analysis/ch16_lessons.py (16C, telecommand audit); sim/configs/eosat1/commands/tc_catalog.yaml]*

This is the pattern of the Hitomi loss. JAXA's X-ray astronomy satellite was launched on 17 February 2016 and lost on 26 March 2016. Its investigation report describes a chain in which the attitude system came to believe the spacecraft was rotating when it was not, tried to correct a rotation that did not exist, and then, in its safe-hold response, fired thrusters with control parameters that had been changed after a modification of the spacecraft's configuration. The parameters were wrong; they had not been checked on a simulator before upload; and the thruster firing spun the spacecraft up until parts of it broke away. The report adds that the change had been made outside a planned process with clear ownership [HITOMI].

*[Source: JAXA, Hitomi Experience Report, 24 May 2016]*

On EOSAT-1, a torque-gain load that inverts a sign or misplaces a decimal point could drive the reaction wheels into saturation or the spacecraft into a tumble, and the command that does it carries less protection in the database than a payload image deletion, which is classed caution. D2 records this as finding **D2-DR-18** (Appendix G):

- **Finding.** Telecommands that change on-board control parameters or memory (`MEM_LOAD`, `SET_PARAM`, the four `AOCS_SET_TORQUE_GAIN_*` commands) carry no criticality class in `tc_catalog.yaml`, while 5 commands are critical and 15 caution. The command database therefore gives these loads no two-step confirmation or authority check in the mission control system.
- **Analysis.** Hitomi's loss followed an unverified control-parameter change; R-07 of the risk register (likelihood 2, consequence 5, score 10) already names the hazard; the database does not implement the mitigation.
- **Options.** (a) Class the six commands critical, so that the mission control system applies the same two-step confirmation and Flight Director authority as for a burn, and add a card for parameter changes; (b) class them caution and rely on the change procedure below for the verification; (c) leave the database unchanged and accept the risk with a documented rationale. D2 recommends (a) with the procedure below; the decision belongs to S7 (*Flight Software*), which owns the command database, and O1, which owns the cards.

### 14.4.3 Worked example 14C: an in-flight parameter change procedure

**Inputs.** The Hitomi findings as summarised above; the EOSAT-1 parameter-writing telecommands; the simulator, configured from the same files as the spacecraft; Chapter 6's change control process.

**Method.** For each Hitomi finding, write the step of a change procedure that would have blocked it, and name the record that shows the step was done.

**Result.** Table 14.3.

**Table 14.3** — An in-flight parameter change procedure for EOSAT-1, step by step, each step traced to the Hitomi finding it answers.

| Step | Action | Record | Hitomi finding answered |
|---|---|---|---|
| 1 | Raise an in-flight change request: parameter, old value, new value, reason, requirement affected | Change request in the configuration system | Change made outside a planned process |
| 2 | Impact analysis by the owner of the function (AOCS for torque gains), with the requirement and VCD lines it touches | Impact analysis attached to the request | Effect of the change on safe-mode behaviour not assessed |
| 3 | Generate the upload from the controlled configuration by script, never by hand | Generated load file with its hash | Parameter set produced with an error |
| 4 | Run the load on the simulator in every mode that uses the parameter, including safe mode and the transitions into it | Simulator run log against the configuration tag | No simulator check before upload |
| 5 | Independent check of steps 3 and 4 by a second engineer | Signature on the request | No independent verification |
| 6 | CCB decision (for EOSAT-1, the Flight Director and the systems engineer) | CCB minute | No clear ownership |
| 7 | Upload as a critical command, with a dump-and-compare of the memory area after the load | Command log; dump comparison | Configuration on board not confirmed |
| 8 | Monitor the function for a defined period with a rollback card ready | Trend plot; rollback card | No prepared recovery |
| 9 | Update the operational baseline and the number log | New configuration tag | Ground and flight baselines diverge |

*[Source: HITOMI (findings summarised in §14.4.2); Chapter 6 change control; EOSAT-1 command catalogue]*

**Check.** Each of the four findings recorded for HITOMI in this volume's sources (unverified parameter change, no simulator check, unplanned operations change, process ownership) is answered by at least one step: steps 3 to 5, step 4, steps 1 and 2, and step 6 respectively. Step 7 uses facilities EOSAT-1 already has: the memory-dump command `MEM_DUMP` and the torque-gain dump command `AOCS_DUMP_TORQUE_GAINS` exist in the catalogue.

Software uploads follow the same procedure with two additions that O1's software-upload card (NOM-006) already carries: the deliberate reboot at the end of the upload returns the mission-phase counter to the boot-loader value, so the card re-enables housekeeping, re-sets the clock and re-declares phase 6 [O1]. Both additions illustrate a general rule of in-flight configuration control: every change has side effects on state that a ground-only review can miss, and the simulator run of step 4 is where they show.

---

## 14.5 Phase F: disposal, passivation, close-out

### 14.5.1 Disposal requirements and their trace

EOSAT-1's disposal requirement is SR-EOL-001: residual orbital lifetime after disposal under five years at solar minimum. Its parents are external. (The regulatory statements that follow are subject to the Notice at the front of this book.) O1 Chapter 19 sets out the obligations a Canadian-licensed spacecraft like EOSAT-1 would face: ISED's decision SMSE-009-26 requires de-orbit as soon as practicable and within five years of the end of operational life, with at least 90 % probability of successful disposal, for satellites launched from about April 2028; the standard conditions of licence require notice to ISED at least six months before decommissioning and a final debris-mitigation report within 60 days after it; the IADC guidelines set the 25-year ceiling and the passivation rules; and the Radio Regulations require that emissions can be stopped by telecommand [O1]. EOSAT-1, launched in 2026, may fall outside the updated ISED conditions; it is planned against the five-year limit all the same, as O1 explains, and L2 (*Space Sustainability*) owns the compliance analysis in depth.

The disposal design that answers SR-EOL-001 is recorded in `prop.yaml`: lower the perigee from 513 km to 390 km with retrograde thrust centred on the apogee, an impulsive velocity change of 34.32 m/s. EOSAT-1's iodine thruster delivers it as about 459 arcs of 20 minutes, one per orbit over 30.1 days, which costs 35.60 m/s because each arc spreads the thrust over 76° of the orbit (arc efficiency 0.964; S5 Chapter 9). The orbit reached is the same and leaves a residual lifetime of 1.5 years at mean solar activity and 4.2 years at solar minimum. From mid-mission the propulsion budget keeps in reserve 40 m/s, 170 h of rated firing time and 500 starts, none of which may be spent on drag make-up. With the former monopropellant module the same orbit took six burns of 5.72 m/s and a 38 m/s reserve.

### 14.5.2 Worked example 14B: the end-of-life review and the disposal reserves

**Inputs.** From `prop.yaml`: dry mass 12.0 kg, iodine 0.378 kg (19 g unusable), specific impulse 1165 s, thrust 0.80 mN; the active-phase ΔV lines as flown in arcs (drag make-up 15.11 m/s over two years at the design density, eccentricity control 1.62, SMA/LTAN biasing 3.00, collision avoidance 0.60 in six events, commissioning and calibration 1.00 m/s); the disposal line 35.60 m/s; the reserve rule of 40 m/s, 170 h and 500 starts. Life: 1500 h rated, and 848 starts, the count a life test of 1272 cycles would qualify at a factor of 1.5 (S5-DR-16). Orbit: circular at 513 km, 15.24 revolutions per day, $\mu$ = 398 600.4418 km³/s², $R_E$ = 6378.137 km. Timing of consumption over the two years [ASSUMPTION: calibration in month 1, biasing in month 2, drag and eccentricity control linear, collision avoidance evenly spread].

**Method.** First, re-derive the disposal velocity change by the vis-viva equation. A retrograde impulse $\Delta V$ applied on a circular orbit of radius $r_1$ leaves the spacecraft at the apogee of an ellipse with perigee radius $r_p$:

$$\Delta V = \sqrt{\frac{\mu}{r_1}} - \sqrt{\mu\left(\frac{2}{r_1} - \frac{2}{r_1 + r_p}\right)}$$

Second, find the perigee after each sixth of the campaign (about five days, 5.72 m/s of impulsive-equivalent ΔV) by inverting the same relation: after a cumulative impulse $k\,\Delta V_b$ the speed at $r_1$ is $v = \sqrt{\mu/r_1} - k\,\Delta V_b$, the semi-major axis follows from the energy equation $a = (2/r_1 - v^2/\mu)^{-1}$, and the perigee radius is $r_p = 2a - r_1$. Third, count the consumption of each reserve over the active phase. One arc gives $\Delta v_{arc} = F t/m_0 = 0.0776$ m/s, so starts are ΔV divided by 0.0776 m/s (collision avoidance counts one start per event), and firing hours are $m_0 \Delta V / F$. Then solve, for each reserve $R$, for the drag multiplier $k_d$ at which it is just met at the ELR:

$$C_R - \left(U_{R,active} + (k_d - 1)\,U_{R,drag}\right) = R$$

where $C_R$ is the capability (354.3 m/s, 1500 h or 848 starts) and $U_R$ the use.

**Result.** Table 14.4.

**Table 14.4** — EOSAT-1's reserves at the end-of-life review.

| Quantity | Value |
|---|---|
| Disposal ΔV, vis-viva, 513 km circular to 513 × 390 km | 34.32 m/s impulsive; 35.60 m/s as arcs |
| Disposal campaign | 459 arcs over 30.1 days |
| Perigee after each sixth of the campaign | 492.3, 471.7, 451.2, 430.7, 410.3, 390.0 km |
| Perigee sensitivity, 123 km over the disposal ΔV | 3.58 km per m/s |
| ΔV: capability; remaining at the ELR; margin over 40 m/s | 354.3; 333.0; +293.0 m/s |
| Firing time: rating; remaining at the ELR; reserve | 1500; 1408; 170 h |
| Starts: available; used by the active phase; remaining at the ELR | 848; 273; 575 |
| Starts: margin over the 500-start reserve at the ELR | +75 |
| Starts remaining at the ELR with drag at 1.5 × design | 477 |
| Drag multiplier at which each reserve is just met (ΔV / hours / starts) | 20.4 / 20.1 / 1.38 |
| Reserve over the disposal campaign, ΔV / starts | 12.4 % / 8.9 % |
| Iodine left after every deterministic line: rocket equation; with the simulator's losses and the residual | 316 g; 203 g |

*[Source: analysis/ch14_operations_eol.py (14B, 14C); NUMBERS.md]*

![Figure 14.2](figures/out/fig_d2_14_2_dv_reserve.png)

**Figure 14.2** — EOSAT-1's thruster starts remaining over the two-year active phase against the 500-start disposal reserve and the 459 arcs of the campaign, for the design drag and for drag at 1.5 times the design case.

*[Source: analysis/ch14_results.json; figures/scripts/fig_d2_14_2_dv_reserve.py]*

**Check.** The vis-viva result, 34.32 m/s, reproduces the impulsive disposal line of `prop.yaml`, and divided by the arc efficiency it gives the 35.60 m/s of the budget. The perigees after each sixth equal those of the former module's six-burn plan in O1 Table 19.3 (492, 471, 451, 431, 410, 390 km) within 1 km, as they must, since the impulsive-equivalent steps are the same. As an independent check on the perigee sensitivity, for a small retrograde impulse on a circular orbit the perigee falls by approximately $\Delta r_p \approx 4 r_1 \Delta V / v_1$, which gives 3.62 km per m/s at 513 km against the finite-difference 3.58 km per m/s. The campaign length follows from the arc count at one arc per orbit: 459/15.24 = 30.1 days. The start count of the active phase can be done by hand: 195 for drag make-up, 21 for eccentricity, 39 for biasing, 13 for commissioning and 6 for collision avoidance, 273 in all.

**Reading the result.** At the design drag, EOSAT-1 reaches its ELR with 575 starts, 75 above the reserve, and every reserve rule holds. The ELR has to read the result in the ways below.

First, of the three reserves only the starts can be broken by plausible drag. ΔV and firing time survive twenty times the design drag; the start reserve is reached at 1.38 times. Drag make-up is the only line that scales with solar activity, and the design case is F10.7 ≈ 150 (1.136 times the CIRA-72 mean density); nothing in the analysis bounds the real two-year average from above. The drag area is an open finding as well (Chapter 13, SR-DRAG-001): the ram face is 0.0827 m², 18 % larger than the 0.07 m² used, and with it the spare starts fall from 75 to 39 (Chapter 10, D2-DR-11). With the former module the binding reserve was ΔV, met at the ELR up to 1.51 times design drag (1.44 with the blowdown-integrated capability).

Second, the start reserve as written does not cover the campaign with its own dispersion margin: 500 starts against 459 arcs is 8.9 %, below the 10 % the ΔV reserve carries, and 1.1 × 459 = 505 (S5-DR-15). If an arc aborts and must be repeated, or the perigee target has to be lowered to restore the lifetime margin, the reserve has 41 starts to give.

Third, iodine does not limit the ELR. The rocket equation leaves 316 g after every deterministic line; the simulator's model, which loses iodine on every start and while the reservoir cools (213 mg per arc in all), leaves 203 g beyond the 19 g residual (S5 Chapter 10).

D2 records the first point as finding **D2-DR-16** (Appendix G):

- **Finding.** The 500-start disposal reserve is met at the ELR only while the two-year average drag stays below 1.38 times the design case, and the 848 starts it is counted against rest on a life test not yet run (S5-DR-16). With the former module the finding read: the 38 m/s ΔV reserve is met only below 1.51 times design drag (1.44 with the blowdown capability).
- **Options.** (a) Make the start reserve a monitored trigger: when the starts counted in telemetry (`prop.burn_count`, 0x0B12) plus the planned use reach 848 − 500, drag make-up stops and the orbit is allowed to decay towards the disposal altitude, with the payload mission shortened; (b) cut starts per metre per second by flying longer arcs, up to the 21.5-minute power limit, at the cost of the power margin; (c) raise the qualified count with a longer life test; (d) accept the risk as R-02 with the trigger of (a). D2 recommends (a), which costs no hardware and turns the start budget into an operations rule with a number; S5 owns the start and life values behind it.

### 14.5.3 Is the disposal compliant?

SR-EOL-001 closed at CDR on the decay analysis (Chapter 13 §13.6.3). The ELR reopens it with flight data: the measured decay rate over two years fixes the ballistic coefficient and the effective density far better than any pre-launch model, and flight dynamics recomputes the post-disposal lifetime with it. Three numbers frame the decision. The residual lifetime of 4.2 years at solar minimum is 16 % below the five-year limit. The NRLMSIS 2.1 cross-check from the 390 km perigee with a sustained F10.7 of 70 gives 7.2 years, 2.2 years over the limit, an upper bound because no solar minimum lasts that long. A lower perigee target meets five years even under that bound: 360 km, 42.81 m/s impulsive or 44.41 m/s as arcs, 2.90 years at solar minimum [EOSAT1-IODINE §4]. With the former module it did not fit in the propellant [O1]; with the iodine thruster it fits, at the price of about 113 more arcs and 7.5 more days of campaign, which the start reserve of 500 does not cover. The disposal report must state the method and the solar-activity assumption behind the lifetime it claims, which O1's EOL-003 card asks flight dynamics to provide. Chapter 13 carried the lifetime risk as R-03; at the ELR its likelihood is reassessed against the observed solar activity, and the risk is either retired or accepted by the board in writing.

### 14.5.4 Passivation and the end of emissions

O1 Chapter 19 lists EOSAT-1's stores of energy and how each is made safe: propellant burned to depletion and no venting path for the pressurant, for the former monopropellant module; with the iodine thruster, the reservoir heater and the power processing unit switched off and the remaining iodine left solid in its matrix (no pressure vessel and no pressurant; the arming interlock refuses below the 19 g residual), propulsion disarmed and inhibited, on-board automation and autonomy disabled, wheels spun down, battery charge regulator opened so the battery discharges and stays discharged, and the transmitters switched off in an order that lets each step be verified [O1]. From the systems engineering side each line of that table is a requirement verified twice: by review of design and demonstration before launch (the cards NOM-014, EOL-001 and EOL-002 are flown on the simulator, as every card is), and by telemetry in orbit as the steps are executed. The residues are design facts, and the place to record them is the disposal plan and the final report, with the design lesson (a battery disconnect) sent to the next project's requirement set.

### 14.5.5 The end-of-life review and the notice to the regulator

The ELR decides whether the useful mission is over and whether disposal may begin. For EOSAT-1 the review is placed at 21 August 2028, the end of the two-year active phase [EXTENSION X-07]. If decommissioning (the last emission) follows four weeks later, on 18 September 2028 [ASSUMPTION: the 30.1-day campaign and passivation within 35 days], the standard condition of licence that requires notice to ISED at least six months before decommissioning sets the latest notice date at 25 March 2028, 149 days before the ELR. The final debris-mitigation report is then due within 60 days, by 24 November 2028, and the mission close-out review on 16 October 2028 falls 39 days before that deadline, so the report must be filed in time for the MCR to see it.

*[Source: analysis/ch14_operations_eol.py (14A); notice and report periods as summarised in O1 Chapter 19, Table 19.2]*

The notice therefore commits the project to its disposal date five months before the review that is supposed to decide it. O1's table already places the notice as a precondition of the first end-of-life card; the schedule of X-07 does not reflect it. D2 records this as finding **D2-DR-17** (Appendix G):

- **Finding.** In the X-07 schedule the ELR (2028-08-21) falls 149 days after the latest date for the six-month ISED notice of decommissioning (2028-03-25), so the regulator is notified of a decision the project has not yet reviewed.
- **Options.** (a) Split the end-of-life review in two, after NASA's pattern of a decommissioning review followed by a disposal readiness review [NPR-7123]: an ELR (decision to end the mission and send the notice) by early March 2028, and a short disposal readiness review in August 2028 that confirms the start count, the neutralisers, the battery and the cards before NOM-014; (b) keep one ELR in August and send the notice in March as a planned intent, accepting that a later decision to extend the mission would need a revised notice; (c) move the whole ELR to March and shorten the active phase to about 19 months. D2 recommends (a); it costs one extra meeting and keeps the decision and the notice in the right order.

### 14.5.6 Mission close-out

The MCR closes the project. ECSS-M-ST-10C Rev.1 places it after disposal, to verify that the disposal activities are complete [ECSS-M-ST-10]. Its systems engineering content is a final status of everything the project controlled: the VCD with every line closed, waived or recorded as unverified, the risk register closed or with each residual risk handed to a named owner, the configuration and operations archive with its final tag, and the lessons for the next mission. O1 adds the long tail: re-entry comes 1.5 to 4.2 years after the burn, after the team has dispersed, and the MCR must name who will review the decay prediction each year and notify ISED and the registry after re-entry [O1]. An MCR that closes the archive without naming that person leaves the last licence obligation unowned.

---

## 14.6 EOSAT-1 from ORR to MCR

Table 14.5 collects EOSAT-1's late-lifecycle reviews with the systems engineering content of each, as this chapter has developed them.

**Table 14.5** — EOSAT-1's reviews from ORR to MCR: date, decision, the SE evidence and the open items D2 has found.

| Review | Date | Decision | SE evidence | Open items from this chapter |
|---|---|---|---|---|
| ORR | 2026-06-22 | Ground segment and team ready; operational baseline approved | Table 14.2; VCD with ORR lines closed; operational baseline tag | D2-DR-18 (parameter-writing commands unclassed); SR-CDS-001 (V2, V1) |
| FRR | 2026-07-27 | Flight and ground ready for launch | Changes since ORR with CCB decisions; ORR items closed | — |
| LRR | 2026-08-18 | Launch may proceed | Configuration unchanged since FRR | — |
| CRR | 2026-09-17 | Routine operations may start | In-orbit VCD lines closed; commissioning baselines; anomalies dispositioned; risk register | SR-DRAG-001 reassessed from measured decay |
| ELR (split as D2-DR-17 option a) | by 2028-03 and 2028-08 | End the mission; send the notice; then go for disposal | Starts, firing hours and ΔV remaining against 500 starts, 170 h and 40 m/s; lifetime from flight data; battery and neutraliser health; end-of-life cards validated | D2-DR-16 (start reserve against drag) |
| MCR | 2028-10-16 | Project closed | Disposal report; final VCD and risk status; archive; owner of the long tail | Notice of re-entry owner |

*[Source: this chapter; dates X-07]*

The table is short because most of the work is done before the review dates. Each review takes a decision on records that already exist: the ORR on validation records, the CRR on the commissioning report, the ELR on flight data and the start count and ΔV figure that the spacecraft reports in its own telemetry, the MCR on a filed report. Where a record was missing, this chapter has turned it into a finding.

---

## Summary

- Systems engineering hands operations five things: the operational baseline, the verified operations requirements, the constraints the design left behind, the models with their validation status, and the open Phase E risks with owners.
- Operations requirements close by demonstration on the FlatSat and the simulator. EOSAT-1's three seed requirements pass; OR-001 meets its own 1800 s and leaves the CDS 45-minute parent open (V2, V1).
- The ORR evidence package for EOSAT-1 answers O1's ten checklist lines with records and adds three from the SE side: operating constraints, Phase E risk owners and a parameter change procedure. Launch follows the ORR by 59 days and the ELR follows launch by 2.00 years.
- EOSAT-1's command database leaves the six parameter- and memory-writing commands unclassed (D2-DR-18), the Hitomi pattern; a nine-step in-flight change procedure answers each Hitomi finding.
- At the ELR, EOSAT-1 holds 575 thruster starts at design drag, 75 over its 500-start reserve; that reserve is just met at 1.38 times design drag, while ΔV and firing time hold beyond 20 times (D2-DR-16). The vis-viva disposal ΔV is 34.32 m/s, flown as 459 arcs over 30.1 days to a 390.0 km perigee.
- The six-month ISED notice falls 149 days before the scheduled ELR (D2-DR-17); splitting the review, as NASA splits its decommissioning and disposal readiness reviews, restores the order of decision and notice.

---

## Problems

**14.1** Write ORR criteria for EOSAT-1's ground segment alone (stations, mission control system, archive, flight dynamics), each answered by a record. *(Answer: open; at least the station G/T 18.5–22.0 dB/K by acceptance data, the MCS database against the spacecraft database, end-to-end data flow, and first-pass predictions.)*

**14.2** Write an operations requirement for EOSAT-1's safe mode that a demonstration on the simulator can close: what the spacecraft must do, within what time, and what the ground must see. *(Answer: open; it must name the trigger, the time to reach Sun-safe attitude, the power-positive condition and the telemetry that confirms it.)*

**14.3** At month 18, flight dynamics reports that EOSAT-1 has used 200 thruster starts since launch and expects to use 35 more before the ELR. Against 848 available starts, does the 500-start reserve hold at the ELR? How many starts could still be spent on drag make-up if the reserve is to be kept exactly? *(Answer: 848 − 200 − 35 = 613 at the ELR, so the rule holds with 113 to spare; all 35 planned starts may be spent and 113 more, about 8.8 m/s of drag make-up at 0.0776 m/s per arc.)*

**14.4** At the ELR one of the three star trackers has failed and the payload is degraded but working. Write the ELR decision record: the options (continue, end), the evidence for each, and the effect of continuing on the start reserve if drag make-up continues at 7.56 m/s per year (97 starts per year). How long could the mission continue at design drag before the reserve is reached? *(Answer: 75 starts over the reserve at 97 starts per year gives 0.77 years.)*

**14.5** Write a nine-step in-flight software change checklist for a new on-board software image, using Table 14.3 as a model, and state the extra steps a software image needs that a parameter change does not. *(Answer: open; the extra steps include the boot-loader fallback, the mission-phase and clock re-establishment after reboot, and regression tests of every card that the image affects.)*

**14.6** Outline the MCR report for EOSAT-1, with one line of evidence for each section. Who owns the re-entry notice, and when should the decay prediction be reviewed? *(Answer: open; at least yearly until re-entry, 1.5 to 4.2 years after the disposal campaign.)*

**14.7** Build an ISED/IADC compliance matrix for EOSAT-1's disposal: obligation, source, evidence, verification method and EOSAT-1 status, using O1 Table 19.2. Where does the matrix show a dependency on the solar-activity assumption? *(Answer: the five-year de-orbit line; 4.2 years at solar minimum by the exponential model, 7.2 years under the sustained F10.7 = 70 bound.)*

**14.8** Using the vis-viva relation, find the retrograde ΔV that lowers the perigee from 513 km to 405 km, the ΔV to budget if it is flown as 20-minute arcs with an efficiency of 0.964, and the perigee after the first sixth of the 390 km campaign (5.72 m/s impulsive-equivalent). *(Answer: 30.1 m/s; 31.2 m/s; 492.3 km.)*

---

## References

- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009.
- [ECSS-M-ST-40] ECSS, *Space project management — Configuration and information management*, ECSS-M-ST-40C Rev.1, 6 March 2009.
- [EOSAT1_SERIES_BASELINE] Editor's register of series-wide EOSAT-1 decisions, books/kit/EOSAT1_SERIES_BASELINE.md, 1 December 2026.
- [HITOMI] JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, 24 May 2016.
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D, effective 5 July 2023.
- [O1] Newland, F., *Spacecraft Mission Operations*, volume O1 of the open space book series, CC BY 4.0, Chapters 1, 11, 12, 13, 15, 17 and 19.
