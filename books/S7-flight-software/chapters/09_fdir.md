# Chapter 9 — FDIR in Software

Fault detection, isolation and recovery (FDIR; NASA usage calls the discipline fault management) is the part of the on-board software that has to work on the worst day of the mission. Every other function can assume a healthy spacecraft; FDIR assumes a sick one and must still decide, with partial and possibly wrong information, what to switch off, what to switch over and when to call for help. This chapter treats FDIR as a software product: where its rules come from, how they are structured into a hierarchy, how safe mode is built and tested, how fast the chain reacts and how often it reacts to nothing. The operator's view of the same machinery is in O1, *Spacecraft Mission Operations* (Chapter 17), and the system-level fault-management design in D1, *Concurrent Spacecraft Design* (Chapter 18); this chapter sits between them and covers the code.

EOSAT-1 is a good teaching case because its FDIR is spread over several mechanisms that grew at different times: the PUS-C monitoring and event-action services (S12 and S19, Chapter 8), a legacy table of threshold rules evaluated every cycle, a fault-propagation model with recovery procedures, an on-board control procedure (OBCP) for safe-mode entry, and two watchdogs. Reading those mechanisms side by side, as a reviewer would, turns up three findings that the chapter presents as design-review items.

## Learning outcomes

By the end of this chapter you will be able to:

1. Derive FDIR rules from a system FMECA and a software FMECA, giving each a detection, an isolation and a recovery.
2. Design an FDIR hierarchy, its watchdogs and the safe-mode chain so that safe mode can always be reached.
3. Compute detection-to-safe latencies and false-alarm rates from the monitoring parameters (sample period, repetition count, noise margin).
4. Gate FDIR rules by mission phase without disarming hardware protection.

---

## 9.1 FDIR as a software function

An on-board fault-management function has three jobs. It **detects** that something is outside its expected behaviour, it **isolates** the fault to a unit or function that can be switched off, switched over or reconfigured, and it **recovers** a state from which the mission can continue or, failing that, a state in which the spacecraft survives until the ground can act. ECSS-E-ST-70-11C Rev.1 treats the last of these as an operability requirement: the space segment must be able to reach a safe configuration after an on-board failure without the ground, and the level of on-board failure-management autonomy is one of the mission's declared characteristics [ECSS-E-70-11]. NASA's fault-management handbook, which was never approved and survives as a 2012 draft, uses the same three-part decomposition and adds prevention and prognosis to it [NASA-FM-HB].

*[Source: ECSS-E-ST-70-11C Rev.1, space segment operability; NASA-HDBK-1002 Draft 2 (unapproved draft, cited for vocabulary only)]*

FDIR software differs from the rest of the OBSW in the following respects.

The first is that it acts on the spacecraft without a human in the loop. A housekeeping bug loses data; an FDIR bug can switch off the transmitter, demote the attitude mode during a manoeuvre or cycle the computer. For this reason EOSAT-1's FDIR and safe-mode chain is classified ECSS-Q-ST-80C category B in this volume, one step above the rest of the application software (extension E-4, Chapter 2).

The second is that it runs when the software around it is least trustworthy. The conditions that trip FDIR (an under-voltage, an over-temperature, a processor overload, a memory error) are also conditions in which other software may be misbehaving. Safe-mode code that depends on the same task, the same queue or the same configuration table as the function that failed inherits that failure.

The third is that most of the time it does nothing. A rule that fires once in three years must still be correct on that day, and the only evidence of correctness before launch is test and analysis. FDIR therefore needs a verification approach that exercises paths the nominal mission never takes (§9.4.2 and Chapter 15).

### 9.1.1 The EOSAT-1 mechanisms

Table 9.1 lists the mechanisms in the EOSAT-1 configuration that detect or respond to faults. They are the starting point for everything that follows; the chapter reads them as the implementer of the flight software would, to see what each one does, when it runs and how the pieces combine.

**Table 9.1** — Fault-management mechanisms of EOSAT-1 and where they are defined.

| Mechanism | Definition | Evaluated | What it can do |
|---|---|---|---|
| S12 on-board monitoring | `monitoring/s12_definitions.yaml`: 38 definitions, all absolute (the software also offers delta checks), optional repetition count and validity condition | every on-board cycle (1 Hz) | report TM(12,12) and raise an S5 event |
| S19 event-action | `monitoring/s19_rules.yaml`: 30 rules, 29 enabled | on every S5 event or S12 transition | dispatch one S8 function with optional argument bytes |
| Threshold rules | `subsystems/fdir.yaml`: 17 rules with level 1 to 3, optional persistence and phase gate | every on-board cycle | call a named action (EPS, AOCS or OBC safe, payload off, heater, wheel disable, emergency flag) |
| Fault-propagation model | `fdir/fault_propagation.yaml`: cascades, load-shed stages, recovery escalation | every cycle; cascades armed only in phase 6 | run recovery procedures from `fdir/procedures/` with escalation delays |
| OBCP 2 `safe_mode_entry` | `obcp/02_safe_mode_entry.yaml`: five timed S8 steps | when activated by TC(18,3) | EPS SAFE, payload off, cooler off, AOCS COARSE_SUN |
| Software watchdog | `subsystems/obdh.yaml`: 30 ticks | every cycle, application image only | reset the OBC to the boot loader |
| Independent watchdog | FPGA, extension E-1/E-5: 60 s | continuously | reset to boot loader, switch OBC unit |
| Subsystem logic | EPS bus-voltage load shed, heater thermostats, transponder command-loss timer | in the subsystem models | shed loads, hold temperatures, swap transponder |

*[Source: sim/configs/eosat1/ files named in the table; manual/08_fdir.md §1–§10; extension E-1 and E-5 of this volume]*

The table already shows the pattern a reviewer looks for: several mechanisms can act on the same unit (the payload line can be switched off by S19 rules 1001, 3001 and 6001, by the threshold rule on battery over-temperature, by the fault-propagation cascades and by OBCP 2), and the documented safe-mode sequence of the FDIR manual is spread over several pieces of code. Section 9.4 follows that thread.

---

## 9.2 From FMECA to rules

FDIR rules should not be invented at the keyboard. Each one answers a failure mode that an analysis has identified, and each must be traceable back to it so that a reviewer can ask the two questions that matter: is every critical failure mode covered, and does every rule correspond to a real failure mode?

### 9.2.1 The system FMECA

ECSS-Q-ST-30-02C defines the failure modes, effects and criticality analysis that the rest of the dependability work rests on [ECSS-Q-30-02]. For each item and each of its failure modes the analysis records the local effect, the effect at the next level and at the end item, the means of detection, the compensating provisions and a severity. In the criticality variant each mode also gets a probability level, and the product of severity and probability ranks the modes so that the design effort goes to the worst ones first. The method is described in D4, *Product Assurance and Reliability*; here only the columns that feed FDIR matter.

*[Source: ECSS-Q-ST-30-02C, FMEA/FMECA requirements]*

Four FMECA columns turn into the four parts of an FDIR rule:

- the **failure mode** names the fault the rule is about;
- the **observable symptom** (the "failure detection method" column) becomes the detection: which parameter, which limit, how many samples;
- the **effect at the next level** tells the designer what isolation is needed: which unit to switch off or over so that the effect does not propagate;
- the **compensating provision** becomes the recovery action and, if the action cannot fully restore the function, the escalation to the next level.

Table 9.2 shows the transformation for three EOSAT-1 failure modes. The rules on the right exist in the configuration; the left-hand columns reconstruct the FMECA rows they answer.

**Table 9.2** — From FMECA rows to EOSAT-1 FDIR rules.

| Failure mode | Symptom used for detection | Isolation | Recovery and escalation | EOSAT-1 implementation |
|---|---|---|---|---|
| Battery discharged faster than planned (load stuck on, array degraded) | bus voltage 0x0105 below 27.7 V | shed non-essential loads | EPS SAFE; then the SoC ladder 30/20/10 %; ground decides restoration | S12 ALARM monitor; threshold rule `eps.bus_voltage < 27.7 → safe_mode_eps`; load-shed stages |
| Reaction wheel bearing overheats | wheel temperature 0x0218–0x021B above 65 °C | disable that wheel | three-wheel control; at fewer than two wheels, AOCS COARSE_SUN | threshold rules `disable_rw1..4`; `aocs.wheels_enabled < 2 → safe_mode_aocs` (phase-gated) |
| Receiver chain deaf (no commands reach the OBC) | no accepted telecommand for 24 h, 0x053D ≥ 86 400 s | the selected transponder | switch to the other transponder, repeated every 24 h | S5 event 0x0514 → S19 ea 4003 `TTC_SWITCH_OTHER` |

*[Source: subsystems/fdir.yaml; monitoring/s12_definitions.yaml; monitoring/s19_rules.yaml; manual/08_fdir.md §4]*

The third row repays attention. A deaf receiver cannot be detected by any limit check on a parameter the spacecraft measures directly, because the symptom is an absence. The designers detect it as elapsed time since the last accepted telecommand, which the OBC does observe. Until November 2026 the same rule triggered on link margin and bit error rate, parameters that only the ground receiver can compute (`visibility: ground_derived` in the parameter database), so it could never fire on board [manual/08_fdir.md §4.5]. The FMECA "detection method" column must name an observable that exists on the side of the link where the rule runs.

### 9.2.2 The software FMECA

A system FMECA treats the OBC as a box with failure modes such as "no output" or "wrong output". It does not ask what the software can do wrong while the hardware is healthy. That is the job of the software FMECA (SFMECA), described in ECSS-Q-HB-80-03A Rev.1 as one of the software dependability analyses [ECSS-Q-HB-80-03]. The handbook applies the FMEA idea to software items at the level of the architecture or the detailed design: for each component, list how its outputs can be wrong (missing, late, early, wrong value, wrong sequence, spurious), trace the effect through the software and into the system, and decide how the design prevents, detects or tolerates it.

*[Source: ECSS-Q-HB-80-03A Rev.1, software dependability and safety]*

An SFMECA pays off for FDIR software in particular. FDIR code is table-driven, so many of its failure modes are configuration errors: a rule pointing at the wrong function, a missing argument, a limit on the wrong side. And FDIR code acts, so a wrong output has a direct physical effect. Worked example 9.3 applies the method to the S19 dispatcher of EOSAT-1, where the configuration's own comments record a remarkable history of exactly these failure modes.

### 9.2.3 What a rule must specify

Before any rule is coded it should be written as a record with at least the fields below. The list follows the S12/S19 structure of ECSS-E-ST-70-41C [ECSS-PUS] and adds the fields that the analysis of §9.7 needs.

1. **Identifier and trace**: the FMECA or SFMECA row it answers.
2. **Observable**: parameter identifier, units, sample period and the task that samples it.
3. **Check**: absolute limits or delta, which side acts (EOSAT-1's `limit: high|low|any`), repetition count, validity condition.
4. **Action**: the function and its arguments, including what happens if the target unit is unpowered or the action fails.
5. **Release**: what clears the rule and whether its action is undone automatically (EOSAT-1's `on_clear`) or by the ground.
6. **Phase gate**: the lowest mission phase in which the rule is armed, with the reason.
7. **Reporting**: the S5 event and the TM the ground needs to reconstruct what happened.
8. **Verification**: the test case that injects the fault and the expected response time.

---

## 9.3 The hierarchy on EOSAT-1

### 9.3.1 Unit, subsystem, system, ground

FDIR is organised in levels so that a fault is handled as close to its source as possible and escalates only when the lower level cannot contain it. EOSAT-1's FDIR manual defines four levels, which Figure 9.1 maps onto the mechanisms of Table 9.1.

![Figure 9.1](figures/out/fig_s7_09_1_hierarchy.png)

**Figure 9.1** — EOSAT-1 FDIR hierarchy. Each level has a response-time class and an owner; escalation runs upward when a level cannot contain the fault, and the return to nominal operations is always commanded from the ground.

*[Source: manual/08_fdir.md §2.1 (levels and response times); mechanisms from Table 9.1]*

The response-time classes are design targets that the software must meet. Level 0 (below 1 s) is hardware: a power distribution over-current trip, EDAC correction in the memory controller. Level 1 (1 to 10 s) is subsystem software, such as the battery heater thermostat and the EPS bus-voltage load shed, which opens lines one by one at 28.4, 27.8, 27.2, 26.5 and 26.1 V. Level 2 (10 to 60 s) is the OBC's FDIR application: S12, S19, the threshold rules and safe mode. Level 3 is the flight control team, minutes to hours away.

Two design rules follow from the hierarchy. A higher level must not undo what a lower level did for a good reason: EOSAT-1's FDIR manual states that FDIR never re-powers a heater line that load shedding or the ground has switched off, which keeps the system level from fighting the subsystem level over the same line [manual/08_fdir.md §4.4]. And recovery to nominal lies outside FDIR: the spacecraft makes itself safe, and the ground decides when it is healthy again. This "minimum intervention" principle is written into the manual's design philosophy and keeps the on-board logic from oscillating between safe and nominal on a marginal parameter.

### 9.3.2 Watchdogs: software and independent

A watchdog is a timer that resets the processor unless software restarts ("kicks") it before it expires. It detects one class of fault very well: the software has stopped making progress, through a hang, an infinite loop, a deadlock or a crash. EOSAT-1 has two.

The **software-serviced watchdog** is configured as `watchdog_period_ticks: 30` in `obdh.yaml`, which at the 1 Hz on-board cycle is 30 s. The FDIR manual's configuration table cites the same value, while the OBDH manual (§2.2 and §3.4) says 10 s; configs are authoritative, the series baseline adopts 30 s, and the manual discrepancy is recorded as a documentation finding (NUMBERS H5a, series baseline). On expiry the OBC resets into the boot loader, which auto-boots the application after 10 s unless `OBC_BOOT_INHIBIT` is set. The OBDH manual states that after three consecutive watchdog resets the OBC stays in the boot loader (rule OBDH-02).

The **independent watchdog** is the FPGA function of extension E-1, with a 60 s timeout chosen longer than the software watchdog so that the two never race (E-5). Its value is that it does not depend on the processor's own timer unit, its clock or its reset logic. Chapter 12 designs it.

Where the kick comes from decides what the watchdog detects. If a dedicated low-priority task kicks the watchdog, a hang of any higher-priority task starves it and the watchdog fires; if the kick is in a timer interrupt, the watchdog only detects a dead processor. A useful pattern is a kick that requires evidence of progress from every rate group: each rate group sets a flag at the end of its cycle, and the kicking task kicks only if all flags are set, then clears them. On EOSAT-1's task set (extension E-3, Chapter 3) the slowest periodic group runs every 10 s, so with a 30 s timeout every group must miss at least two consecutive cycles before the watchdog can fire. Chapter 3 §3.7 analyses the schedule side of this choice.

---

## 9.4 Safe mode as software

### 9.4.1 The safe-mode sequence

EOSAT-1's FDIR manual defines safe mode as an eight-step sequence executed autonomously when a critical rule triggers: OBC mode SAFE; AOCS to COARSE_SUN; payload off; shed non-essential loads; essential heaters on; S-band held at the LOW rung; receiver kept powered; safe-mode event generated [manual/08_fdir.md §3]. The resulting state is power-positive, thermally safe and commandable, and the spacecraft can stay in it indefinitely.

From the software side, a safe-mode sequence has requirements of its own:

- it must be reachable from every mode, including from a partially completed safe-mode entry;
- each step must be idempotent, so that re-entering safe mode from safe mode does no harm;
- each step must tolerate the failure of the previous one (the OBCP 2 comments explain that the AOCS step is deliberately last because it is power-gated on the wheel line and fails if the wheels are unpowered, after all the EPS steps have completed);
- it must not depend on the software that may have caused the entry: no dependence on the payload task, the S11 schedule or the file system;
- it must leave a record (the S5 event, a reason code, the triggering parameter value) in non-volatile memory that survives a reboot. EOSAT-1's FDIR event log keeps the last 100 events in non-volatile memory for this purpose [manual/08_fdir.md §11].

#### Design-review finding S7-DR-22: no single on-board path executes the documented safe-mode sequence

Reading the configuration against the manual's eight steps shows that the sequence exists in four partial implementations, none of which is the whole:

1. The **threshold rules** of `fdir.yaml` call one action each: `safe_mode_eps` sets the EPS mode, `safe_mode_aocs` commands COARSE_SUN, `safe_mode_obc` sets the OBC mode. A bus under-voltage below 27.7 V therefore puts the EPS in SAFE in the same cycle, but nothing in that rule commands the AOCS or the payload.
2. The **fault-propagation procedure** `fdir/procedures/safe_mode_entry.yaml` sequences payload off, AOCS COARSE_SUN, a heater duty limit and load-shed stage 1, but the cascade model is armed only in mission phase 6, so it does nothing during LEOP and commissioning.
3. **OBCP 2** sequences EPS SAFE, payload mode off, payload line off, FPA cooler off and AOCS COARSE_SUN, but it runs only when activated by TC(18,3), and no S19 rule can activate it: every S19 rule names an S8 function identifier as its action (script census: 0 of 30 rules start an OBCP), and the configuration offers no event-action route to service 18.
4. The **subsystem logic** (bus-voltage load shed, heater thermostats) performs parts of steps 4 and 5 independently.

Steps 6 and 7 (hold the LOW rung, keep the receiver powered) are properties of the TT&C configuration that need no action, and step 8 is spread across the events the individual mechanisms raise.

*[Source: subsystems/fdir.yaml; fdir/fault_propagation.yaml and fdir/procedures/safe_mode_entry.yaml; obcp/02_safe_mode_entry.yaml; monitoring/s19_rules.yaml; obcp.py; analysis/ch09_fdir_latency.py]*

The consequence is that the state reached after an autonomous safing depends on which rule fired and in which phase, and no test of "safe mode" can be written against a single entry point. The options for the design review are:

- **(a) One safe-mode function.** Implement the manual's sequence once, as a function owned by the FDIR application, and make every level-2 rule call it with a reason code. The threshold rules, the cascade procedure and OBCP 2 become callers. This is the conventional flight design and gives one thing to verify.
- **(b) Event-action to OBCP.** Extend S19 so that an action can be any telecommand, including TC(18,3) for OBCP 2. ECSS-E-ST-70-41C allows the action of an event-action definition to be a telecommand packet [ECSS-PUS], so this is a tailoring change rather than a departure from the standard. It keeps the sequence editable from the ground, at the price of making safe mode depend on the OBCP engine (category B software in its own right, then).
- **(c) Document and keep.** Leave the mechanisms as they are and document, per triggering rule and phase, the resulting state. Cheapest now, most expensive in test effort and operator training.

This volume recommends (a) for flight and notes that (b) is the smallest change to the simulator. Problem 9.4 asks for the test matrix that (c) would need.

### 9.4.2 Testing safe mode from every mode

Safe mode is a state machine in its own right, and its test must cover every transition into it. A practical test matrix has one row per starting state (each OBC mode, each AOCS mode, payload imaging or idle, propulsion firing or idle, each mission phase) and one column per trigger (each level-2 rule, a ground command, a watchdog reset that lands in the boot loader). Each cell checks that the final state matches the definition and that the elapsed time is inside the response-time class.

The full matrix grows quickly: with EOSAT-1's five AOCS modes, three OBC modes, two payload states, two propulsion states and seven mission phases there are 420 starting states before triggers are counted. Two techniques keep it tractable. Equivalence classes collapse starting states that the safe-mode code cannot distinguish (if the sequence never reads the propulsion state, propulsion firing and idle form one class for every step except the burn-abort rule, which is tested separately). Pairwise or combinatorial selection then covers every pair of factor values with a few dozen cases, an approach Chapter 15 develops. The simulator supports both: its failure-injection catalogue and scenario engine can set the spacecraft into a chosen state and inject the trigger, and the test suite under `sim/tests/` already contains integration tests of the safe-mode deadlocks found in 2026, which are good regression cases.

Two transitions deserve explicit cases because they are where real missions have been lost. The first is safe-mode entry during a commanded configuration change: the SOHO investigation found that a sequence of modified, insufficiently reviewed command procedures left the spacecraft in a configuration in which the subsequent emergency sun reacquisition could not succeed, and that the operations team then made decisions without full knowledge of that configuration [SOHO]. The second is safe-mode entry triggered by a sensor that is itself faulty: the ExoMars Schiaparelli lander's software accepted a short saturation of its inertial measurement unit as a valid measurement, estimated an altitude below ground and executed the landing sequence as if it had landed [SCHIAPARELLI]. Both are tests of the isolation step: is the fault really where the rule assumes it is?

*[Source: SOHO Mission Interruption Joint NASA/ESA Investigation Board Final Report (1998); ESA, "Schiaparelli landing investigation completed" (2017)]*

---

## 9.5 Fault propagation models

A fault-propagation model describes how a primary fault produces secondary symptoms in other subsystems, and what the on-board software should do at each step. EOSAT-1's `fdir/fault_propagation.yaml` holds such a model: each cascade names a primary parameter, a condition and threshold, a persistence time and a list of delayed actions on other subsystems. The `eps_undervoltage` cascade, for example, triggers on bus voltage below 25.9 V held for 3 s and then, after 1, 2 and 5 s, puts the heaters in standby, powers off the payload and puts the AOCS in safe mode. A separate `recovery_escalation` block gives each recovery three levels with 30, 60 and 120 s escalation delays (for EPS: load-shed stages 1, 2 and 3).

*[Source: fdir/fault_propagation.yaml]*

The model serves two purposes in the software. At run time it lets the FDIR application recognise that a symptom is secondary: an AOCS degradation that follows an EPS under-voltage by five seconds is the cascade, and isolating the AOCS would be a wrong isolation. At design time it is an analysis artefact: walking the cascade graph shows which symptoms co-occur, which helps set the order of rules and avoid two rules fighting over the same unit.

The model also carries a lesson about gating. The cascade model is armed only once the spacecraft is commissioned (phase 6), because during LEOP the reaction wheels are legitimately disabled and one cascade (`aocs_wheel_failure_dual`) would otherwise declare a double wheel failure on the first cycle and remove AOCS power, a deadlock the operator could not command away [engine comment, `_tick_fdir_advanced`]. That is a correct gate for that cascade, but it applies to the whole model, including `eps_undervoltage`, which is hardware protection. Section 9.6 discusses why a per-rule gate is the better design.

---

## 9.6 Phase gating and its traps

Many FDIR rules are only meaningful in some phases of the mission. A large attitude error is an anomaly once the spacecraft is pointing for its payload, and the expected state while it detumbles after separation. Reaction wheels with zero speed are a failure in nominal operations and the normal state before AOCS commissioning. A rule armed too early fires on the expected state of an uncommissioned spacecraft; a rule armed too late leaves the spacecraft unprotected in the phase in which it is most vulnerable.

EOSAT-1's threshold rules carry an optional `min_phase` field. The configuration's comments and the FDIR manual (§10.1) state the policy precisely: a rule receives a phase gate only if its trigger condition is the expected state of an uncommissioned spacecraft. Two rules qualify, both gated at phase 6: `aocs.wheels_enabled < 2` and `aocs.att_error > 5°` with 420 s persistence. Every rule that protects hardware (battery state of charge and bus voltage; battery, OBC, wheel and amplifier temperatures; reboot count; CAN bus status) stays armed in every phase, because LEOP is when a mishandled spacecraft flattens its battery.

*[Source: subsystems/fdir.yaml comments; manual/08_fdir.md §10.1]*

Three traps are worth stating as design rules.

**Gate individual rules.** A blanket `phase >= 6` on the whole FDIR table switches off battery protection for the entire early mission. EOSAT-1's legacy rules avoid this; its fault-propagation model, as noted in §9.5, does not, because the gate there is applied to the model as a whole.

**Disarm a gated rule completely.** When a rule falls below its phase gate (for example because an OBC reboot returns the spacecraft to the boot-loader phase), any latch the rule holds must be released and its persistence accumulator reset. Otherwise a contingency latched before the reboot can pin the spacecraft mode to SAFE with no live cause. EOSAT-1's engine implements exactly this (`_tick_fdir`: a disarmed rule drops its latch and zeroes its persistence counter).

**Do not let a gated rule re-trigger the instant it clears.** The pre-gate version of the wheel rule latched on the first cycle, demoted the AOCS mode and re-triggered immediately when cleared, so no procedure could recover it. When a rule's trigger condition is a state the recovery itself produces, the rule needs either a gate, a persistence time or a release condition that the recovery does not satisfy.

The phase itself must be a protected value. If a single telecommand or a corrupted parameter can advance the declared phase, it can arm or disarm a set of rules at once. EOSAT-1 refuses application phases while the OBC is in the boot loader (`SYS_SET_MISSION_PHASE` in the restricted command set, manual/04_obdh.md §3.2); a flight design would also make the phase a critical command with arm-and-execute (Chapter 11 §11.3.3 describes the pattern).

---

## 9.7 Latency and false alarms

Every monitoring rule trades speed against false alarms. A rule that acts on the first out-of-limit sample reacts within one sample period but also acts on every noise spike, every telemetry glitch and every transient the designers did not foresee. A rule that waits for several consecutive samples rejects transients but responds later. The two quantities can be computed, and should be, for every level-2 rule.

### 9.7.1 Detection latency

Let the monitored parameter be sampled every $T$ seconds and let the rule require $R$ consecutive out-of-limit samples (the S12 repetition count). If the true value crosses the limit at a random instant, the first out-of-limit sample comes between $0$ and $T$ later, and $R-1$ further samples are then needed. The detection latency $t_d$ therefore lies in

$$
(R-1)\,T < t_d \le R\,T
$$

with mean $(R - \tfrac{1}{2})\,T$ when the crossing phase is uniform. The total latency to the safe configuration adds the time from detection to the last recovery action:

$$
t_{\mathrm{safe}} = t_d + t_{\mathrm{dispatch}} + \sum_{k} \Delta_k
$$

where $t_{\mathrm{dispatch}}$ is the delay before the first action executes and $\Delta_k$ are the delays between successive actions of the recovery sequence.

### 9.7.2 False alarms

Suppose that, with the system healthy, each sample independently exceeds the limit with probability $p$ (noise, quantisation, a transient). A false trigger occurs when $R$ consecutive samples exceed. In a long sequence of $N$ samples, a run of exceedances starts at a given sample when that sample exceeds and the previous one does not; the run triggers the rule if it lasts at least $R$ samples. The expected number of false triggers is therefore

$$
n_{\mathrm{FA}} = N\,(1-p)\,p^{R}
$$

For a limit at a margin $m$ from the healthy value and Gaussian measurement noise of standard deviation $\sigma$, the per-sample exceedance probability is

$$
p = Q\!\left(\frac{m}{\sigma}\right) = \frac{1}{2}\,\mathrm{erfc}\!\left(\frac{m}{\sigma\sqrt{2}}\right)
$$

The two equations show the levers. The repetition count works exponentially on $p$, so each additional sample divides the false-alarm rate by $1/p$ (a factor of 50 at $p = 0.02$) at the cost of one more sample period of latency. The margin works through the Gaussian tail, so moving the limit away from the healthy value is very effective but costs protection, since the limit is then closer to damage.

The independence assumption fails for slowly varying noise (a thermal drift, a solar-array current that follows the sun angle), where exceedances cluster. For those, the delta check or the validity condition of S12 is the better tool: EOSAT-1's solar-array yield monitors are checked only while the string is lit, and with a repetition count of 30 at 1 Hz they ride through slews and the shadow boundary [manual/08_fdir.md §4.1, EPS-05].


### 9.7.3 Worked example 9.1: detection-to-safe latency for a bus under-voltage

**Inputs.**

- On-board cycle $T = 1.0$ s (`mission.yaml` `network.sim_tick_hz = 1.0`); S12 and S19 are evaluated every cycle (manual/08_fdir.md §1).
- S12 ALARM monitor on 0x0105 `eps.bus_voltage`, low limit 27.7 V, no repetition field, so $R = 1$ (`s12_definitions.yaml`; default 1).
- Threshold rule `eps.bus_voltage < 27.7 → safe_mode_eps`, level 2, evaluated in the same cycle (`fdir.yaml`, engine `_tick_fdir`).
- OBCP 2 step delays 0, 1, 1, 1, 1 s (`obcp/02_safe_mode_entry.yaml`); the OBCP engine decrements a step's wait before executing it, so a procedure activated in one cycle runs its first step in the next (`obcp.py`, `tick`).

**Method.** Apply §9.7.1 with $R = 1$, then add the OBCP dispatch and step delays for the case in which OBCP 2 is started on board in the detection cycle.

**Result.**

- Detection latency: between 0 and 1.0 s, mean 0.5 s.
- EPS in SAFE (threshold rule): within 1.0 s of the crossing.
- If OBCP 2 is started in the detection cycle: first step at $1.0 + 1.0 = 2.0$ s, last step (AOCS COARSE_SUN) at $2.0 + 0 + 1 + 1 + 1 + 1 = 6.0$ s after the crossing, worst case.
- If OBCP 2 is left to the ground, as the current configuration requires (S7-DR-22), the wait is up to the next contact: at worst 78.5 min with the five-station routine network and 146.7 min with the Iqaluit and Troll pair used in LEOP and commissioning (longest gap without any station in view, `analysis/ch10_contacts.py`). Figure 9.2 shows the sequence on a time line.

![Figure 9.2](figures/out/fig_s7_09_2_safe.png)

**Figure 9.2** — Timeline from a bus under-voltage crossing to the safe configuration, worst case at a 1 Hz cycle. The threshold rule puts the EPS in SAFE in the detection cycle; the five OBCP 2 steps follow only if the procedure is started on board, which no S19 rule can do today.

*[Source: analysis/ch09_fdir_latency.json]*

**Sanity check.** A Monte Carlo draw of 20 000 uniformly distributed crossing phases gives a mean detection latency of 0.502 s and a maximum of 1.0 s, against the closed-form 0.5 s and 1.0 s. The 6.0 s total sits inside the manual's 10 to 60 s class for level 2, as it should: the class is a ceiling, and a rule that reacts faster is acceptable provided its false-alarm rate is acceptable too, which is the next question.

**The false-alarm side.** With $R = 1$ the rule triggers on any single sample below 27.7 V. If the bus-voltage measurement noise were 0.05 V (1σ, an assumption for illustration: the configuration does not state the telemetry noise), a healthy bus sitting 0.10 V above the limit would exceed it on 2.28 % of samples (the script gives $p = 0.0228$), and the rule would trigger many times a day. At a 0.15 V margin $p$ falls to 0.00135, and at 0.20 V to $3.17 \times 10^{-5}$. EOSAT-1's limit is safe in practice because the bus does not sit near 27.7 V in healthy operation: the load-shed ladder starts at 28.4 V, so by the time the bus is within a few tenths of a volt of 27.7 V the spacecraft is already in trouble. That is a property of where the limit sits relative to the healthy operating range, and it should be recorded as the rationale for $R = 1$ in the rule's record (§9.2.3, field 3).

### 9.7.4 Choosing a repetition count

For a rule whose healthy operating point does sit close to its limit, the count must be chosen. With $p = 0.02$ per sample at 1 Hz, $n_{\mathrm{FA}}$ per day is 1690 for $R = 1$, 33.9 for $R = 2$, 0.677 for $R = 3$, 0.0135 for $R = 4$ and $2.71 \times 10^{-4}$ for $R = 5$. The smallest count giving fewer than one false trigger per year is $R = 5$, with a worst detection latency of 5.0 s. A Monte Carlo run of $10^{8}$ Bernoulli samples gives 0.666 triggers per day for $R = 3$ against the closed-form 0.677, a difference of 1.6 %, inside the 3.6 % statistical uncertainty of the 771 triggers counted. Figure 9.3 plots latency and false-trigger rate against the repetition count.

![Figure 9.3](figures/out/fig_s7_09_3_latency.png)

**Figure 9.3** — False triggers per day (left axis, logarithmic) and worst detection latency (right axis) against the repetition count $R$ for 1 Hz sampling. With a per-sample exceedance probability of 0.02, $R = 5$ is the smallest count giving fewer than one false trigger per year; at $p = 0.00135$ (a 3σ margin) $R = 2$ already does.

*[Source: closed form of §9.7.2; analysis/ch09_fdir_latency.py]*

The right count is the smallest one that meets the false-alarm requirement, provided the resulting latency is shorter than the time the fault takes to cause damage. For a bus under-voltage the damage time is the time to discharge from the limit to the battery's minimum safe voltage, which S3, *Spacecraft Power Systems*, computes; for a wheel over-temperature it is minutes; for a processor overload that threatens the watchdog it is the 30 s watchdog period itself.

---

## 9.8 Watchdog recovery

### 9.8.1 Worked example 9.2: watchdog recovery timeline

**Inputs.**

- Software watchdog timeout $T_{wd} = 30$ s (`obdh.yaml` 30 ticks at 1 Hz; H5a).
- Boot-loader auto-boot delay $T_{ab} = 10$ s after a reset (`obdh_basic.py`, `_reboot`; manual/04_obdh.md §3.1).
- Documented rule: after three consecutive watchdog resets the OBC stays in the boot loader (manual/04_obdh.md §2.2, §3.4; FDIR rule OBDH-02).
- Fault: the application hangs immediately after every boot (worst case, for example a corrupted configuration table read at initialisation). The hang occurs just after a kick, so the full timeout runs.

**Method.** Each cycle of the fault costs one watchdog period plus, except for the last, one auto-boot delay. For $N$ resets before the lock-up,

$$
t_{\mathrm{lock}} = N\,T_{wd} + (N-1)\,T_{ab}
$$

A second route traces the same state machine in 1 s steps (`analysis/ch09_fdir_latency.py`, function `trace`).

**Result.** With $N = 3$: resets at 30, 70 and 110 s, boots at 40 and 80 s, and the OBC is locked in the boot loader 110 s after the first hang, beaconing SID 11 from APID 2 until the ground intervenes. The discrete trace gives the same 110 s.

**Sanity check.** In the limiting case $T_{ab} \to 0$ the lock-up time tends to $3\,T_{wd} = 90$ s, three bare watchdog periods; the auto-boot adds exactly two delays of 10 s.

#### Design-review finding S7-DR-04: the three-reset rule is not implemented

The simulator's OBDH model does not implement OBDH-02. After every reset it schedules the application boot 10 s later unless `OBC_BOOT_INHIBIT` is set, and keeps no count of consecutive watchdog resets (`obdh_basic.py`, `_reboot`). The nearest protection is the threshold rule `obdh.reboot_count > 4 → spacecraft_emergency` in `fdir.yaml`, which counts all reboots since deployment, commanded ones included, and only raises the emergency flag. For the hang of worked example 9.2 the model therefore cycles indefinitely, reaching the fifth reboot at $5 \times 30 + 4 \times 10 = 190$ s (trace and closed form agree) and continuing after that.

For flight, a consecutive-reset counter must live in memory that survives a reset (a register in the FPGA, or a protected RAM word that the boot loader checks); it must be cleared only by evidence of a healthy application, for example after a period of uninterrupted running; and the boot loader, which is category B code, must read it before deciding to auto-boot. The options are **(a)** implement OBDH-02 as documented, with the counter in the independent FPGA watchdog (Chapter 12 §12.6.6 designs it with a reset counter); **(b)** replace the lock-up by the image fallback of extension E-7, so that the second consecutive failure boots the other image and only the failure of both locks the boot loader (Chapter 11 §11.4); **(c)** correct the manual to describe the model. This volume recommends (a) together with (b): a lock-up is the right final state, but a fallback image recovers the common case of a bad upload without waiting for a pass.

#### Design-review finding S7-DR-03: the software watchdog is held in SAFE mode

In the OBDH model the watchdog counts only while the OBC mode is NOMINAL; in SAFE and EMERGENCY its timer is held at zero (`obdh_basic.py`, watchdog block, "Safe / maintenance: watchdog held"). The OBDH manual states that EMERGENCY holds the watchdog (§3, mode table) but says nothing of SAFE. Holding the watchdog in SAFE removes hang detection in the mode the spacecraft enters when something has already gone wrong, and in which it may stay for days. A software hang in SAFE would then be detected only by the independent FPGA watchdog of E-1, which the simulator does not model.

The options are **(a)** keep the software watchdog armed in every mode of the application image and hold it only in an explicitly commanded maintenance state with a time limit; **(b)** keep the current behaviour and rely on the FPGA watchdog, which requires E-1 to be adopted; **(c)** keep the current behaviour and document it as a training simplification. This volume recommends (a), with the hold reserved for ground-commanded EMERGENCY.

### 9.8.2 What the ground must see

After any FDIR action the ground has to reconstruct, at the next pass, what happened and in what order. GSFC's GOLD rules collect design rules for flight systems that include the safe-hold design and the telemetry needed to diagnose it [GOLD]; the general principle, independent of any rule number, is that every autonomous action must leave evidence that survives the conditions that caused it. For EOSAT-1 that evidence is:

- the S5 events in the event store (store 2, linear, 2000 packets) and the 100-event FDIR log in non-volatile memory;
- TM(12,12) transition reports with the parameter value and the limit crossed;
- S1 reports of the actions dispatched by S19 and OBCP steps, tagged with their source;
- the reboot cause (`last_reboot_cause`), the reboot counter 0x030A and `boot_state` 0x0A15 in the beacon;
- the time of each event in on-board time, with the caveat of Chapter 7 that the OBC clock restarts at the epoch after a boot-loader reset and must be correlated before events on either side of a reset can be ordered.

Problem 9.6 asks for the minimum set.

---

## 9.9 Worked example 9.3: software FMECA of the S19 dispatcher

**Inputs.** The S19 event-action service as configured in `monitoring/s19_rules.yaml` (30 rules) and implemented in the simulator's monitoring loader and engine; the comments that record each rule's history; the method of ECSS-Q-HB-80-03A Rev.1 [ECSS-Q-HB-80-03].

**Method.** Treat the dispatcher as one software item with one function: when an S5 event or S12 transition occurs, dispatch the configured action of every enabled matching rule. List the ways each output can be wrong, find the effect at system level, and record the existing provision and a proposed one. The configuration's comments are used as field evidence: a script searches each rule block for the keywords that record a correction (`analysis/ch09_fdir_latency.py`, census).

**Result: census.** Of the 30 rules, 29 are enabled; 10 trigger on an S5 event and 20 on an S12 parameter transition; 5 are restricted to the high limit and none to the low limit; 18 carry argument bytes. Twenty-two of the 30 rule blocks carry a comment recording at least one correction. By keyword, 14 record that the action function was changed (most because it pointed at the wrong S8 function), 9 that an argument byte was missing, 7 a trigger on the wrong event or on an observable the spacecraft cannot measure, and 5 that the rule fired on both limits of a monitor; a rule can appear under more than one heading.

**Result: failure modes.** Table 9.3 turns the census into SFMECA rows.

**Table 9.3** — Software FMECA of the S19 dispatcher (extract).

| Failure mode | Cause in the configuration or code | System effect | Existing provision | Proposed provision |
|---|---|---|---|---|
| Wrong action dispatched | action given as a bare S8 function number; numbering shared by all subsystems (ea 4001 once mapped to func 55, `OBC_BOOT_APP`, which auto-booted the OBC out of the boot loader) | spurious or harmful command, possibly in the boot loader | comments, later corrections | refer to actions by mnemonic resolved against the TC catalogue at load time; reject a rule whose mnemonic is not in the allowed set for its trigger |
| Action dispatched without its argument | `action_data` missing; handler refuses ("needs a 1-byte level") | rule reports success at S19 level, nothing happens | handler rejects | schema check at load: every function with mandatory arguments must have them; test that each rule's action completes |
| Trigger in the wrong namespace | event identifiers and parameter identifiers share the integer space; rule 1001 is named "bus under-voltage" but triggers on 0x0102 BATTERY_SOC_CRITICAL (defect #70) | rule fires on a different condition from the one its name and documentation claim | comment | explicit `kind: event|param` is already present; add a name check against the event catalogue and fail on mismatch |
| Trigger on an unobservable parameter | rule armed on a `ground_derived` parameter (link margin, BER) | rule can never fire; protection absent with no indication | corrected November 2026 | load-time check of the parameter's visibility attribute |
| Fires on the wrong side of a band | S12 monitor has two limits; rule attached without `limit:` | over-temperature action on a cold unit (OBC put in SAFE at every cold soak) | `limit: high` on five rules | require `limit:` for every rule on a two-sided monitor |
| Cascade loop | an action raises an event that triggers a rule whose action raises the first event | oscillation, command flood | none in the dispatcher | cycle search on the trigger-action graph at load (Chapter 8, WE8.3) and a per-cycle dispatch limit |
| Action on an unpowered unit | target subsystem off | command rejected; may be reported as an FDIR failure | power gate in the dispatch path | report the refusal as a distinct event so the ground can tell "not needed" from "failed" |

*[Source: monitoring/s19_rules.yaml (rule comments); manual/08_fdir.md §4, §7; analysis/ch09_fdir_latency.py; method per ECSS-Q-HB-80-03A Rev.1]*

**Sanity check.** Every failure mode in the table has occurred at least once in the history recorded in the configuration, and every proposed provision is a load-time or test-time check that would have caught it before flight. The SFMECA is therefore grounded in field evidence. In this history most FDIR defects are configuration defects, and configuration can be checked mechanically.

The census also says something about process. A rule table edited by hand, with identifiers as integers and no schema, accumulated 22 corrected rules out of 30. Chapter 6 §6.7 argues for generating such tables from the single database source; this example supplies the evidence.

---

## Summary

| Topic | Key point |
|---|---|
| Role | FDIR detects, isolates and recovers without the ground; it runs when the rest of the software is least trustworthy; EOSAT-1 classifies it category B (E-4) |
| Rules from analysis | Each rule answers an FMECA or SFMECA row; the detection must use an observable available on board; a rule record has eight fields from trace to verification |
| Hierarchy | Unit (< 1 s), subsystem (1–10 s), system (10–60 s), ground; higher levels do not undo lower ones; recovery to nominal is a ground decision |
| Watchdogs | Software 30 s (config; the manual's 10 s is a documented mismatch), independent FPGA 60 s (E-5); the kick should prove progress of every rate group |
| Safe mode | Must be reachable from every mode, idempotent, tolerant of step failures, independent of the failed software. S7-DR-22: the documented sequence exists in four partial implementations and no S19 rule can start OBCP 2 |
| Latency | $(R-1)T < t_d \le RT$; bus under-voltage: EPS SAFE within 1.0 s, full OBCP 2 sequence within 6.0 s if started on board, up to 78.5 min (routine) or 146.7 min (LEOP) if left to the ground |
| False alarms | $n_{FA} = N(1-p)p^R$; at $p = 0.02$ and 1 Hz, $R = 5$ gives fewer than one per year at 5.0 s latency |
| Phase gating | Gate individual rules whose trigger is the expected uncommissioned state; never gate hardware protection; a disarmed rule drops its latch and persistence count |
| Watchdog recovery | Documented lock-up after three resets at 110 s; S7-DR-04: the model does not implement it (fifth reboot at 190 s, then continues); S7-DR-03: the model holds the watchdog in SAFE |
| SFMECA | 22 of EOSAT-1's 30 S19 rules record at least one correction; every failure mode found can be caught by a load-time check |

---

## Problems

1. **Rules from FMECA rows.** Write complete rule records (the eight fields of §9.2.3) for these failure modes of EOSAT-1: (a) star tracker 1 returns frozen quaternions with its validity flag still set; (b) the iodine reservoir thermistor (0x0409, mirrored to 0x0B04) fails high; (c) the OBC flash returns uncorrectable EDAC errors on reads of the configuration store. For each, state the observable, the check and the action, and say whether the rule should be phase-gated.

2. **Repetition count.** A temperature monitor sampled at 1 Hz has a per-sample false exceedance probability of 0.02 when healthy. (a) What is the smallest repetition count that gives fewer than one false trigger per year? (b) What is the worst detection latency at that count? (c) Repeat (a) for a sample period of 4 s.

3. **Margin instead of count.** For the bus-voltage rule of WE9.1 with measurement noise 0.05 V (1σ) and $R = 1$, what margin between the healthy bus voltage and the limit gives fewer than one false trigger per year? Compare with keeping a 0.10 V margin and raising $R$.

4. **Safe-mode test matrix.** For option (c) of S7-DR-22, list the factors and levels of a safe-mode test matrix for EOSAT-1 and compute the number of full-factorial starting states. How many cases does a pairwise selection need at minimum, and why?

5. **Phase gating.** Explain why the wheel-count rule is phase-gated while the battery state-of-charge rule is not (manual/08_fdir.md §10.1). Then find a rule in `fdir/fault_propagation.yaml` that should not be inside the phase-6 gate of the cascade model and state what protection is missing during LEOP.

6. **Evidence for the ground.** EOSAT-1 has a pass after a 79 min gap and finds the spacecraft in SAFE. List the minimum telemetry and stored data the ground needs to establish which rule fired, in which order the actions ran and whether any action failed. Which item becomes ambiguous if an OBC reset occurred during the gap, and why (Chapter 7)?

7. **Wrong isolation.** Design a plausibility check that would have stopped Schiaparelli's altitude estimate from being accepted after a short IMU saturation: state the signals compared, the condition and the action, and estimate the extra latency your check adds if it requires three consecutive consistent samples at 10 Hz.

8. **Watchdog lock-up.** With the documented three-reset rule, a 30 s watchdog and a 10 s auto-boot, (a) how long after the first hang is the OBC locked in the boot loader? (b) With the E-7 image fallback (boot the other image after the second consecutive failure, lock only if it also fails twice), what is the time to lock-up if both images hang? (c) What is it if only image A hangs?

9. **Detection-to-safe with persistence.** The threshold rule on attitude error requires the condition to hold for 420 s at 1 Hz. If an attitude excursion begins at a random phase of the cycle, what are the minimum and maximum times from the start of the excursion to the COARSE_SUN command? Why is this rule armed only in phase 6?

10. **Cascade loop.** Construct a pair of S19 rules for EOSAT-1 that would form a loop (each action raising the other rule's trigger), and describe a load-time check and a run-time limit that would each prevent it.

## Answers

- **1.** Outline. (a) Observable: quaternion unchanged to the last bit over $N$ consecutive samples while the gyro rate exceeds its noise; check: frozen-output test with $N$ chosen so that a true constant attitude cannot pass it at the measured rate; isolation: star tracker 1; recovery: mark it invalid and switch to tracker 2 or gyro propagation; report an event. (b) Observable: reservoir temperature above the 110 °C limit with the heater off, or rising faster than the 20 W heater can drive a 200 J/K node (0.1 K/s, `tcs.yaml`); check: range plus rate-of-change against the thermal model and the heater state; isolation: the thermistor alone, since the reservoir cannot be judged from this sensor; recovery: flag the sensor invalid, inhibit arming (the arm interlock reads this temperature), report. (c) Observable: EDAC uncorrectable-error count on configuration-store reads; check: count above zero in a read cycle; isolation: the flash page; recovery: load the redundant copy of the configuration, mark the page bad, report. Each record also names the phase gate (none for all three) and the ground follow-up.
- **2.** (a) $R = 5$ ($n_{FA} = 86\,400 \times 0.98 \times 0.02^5 = 2.71 \times 10^{-4}$ per day, about 0.099 per year; $R = 4$ gives 0.0135 per day, 4.95 per year). (b) 5.0 s. (c) With 21 600 samples per day, $R = 4$ gives $21\,600 \times 0.98 \times 0.02^4 = 3.39 \times 10^{-3}$ per day, 1.24 per year, so $R = 5$ is still needed (0.025 per year); worst latency 20 s.
- **3.** Fewer than one per year needs $N(1-p)p < 1$ with $N = 3.156 \times 10^7$ samples per year, so $p < 3.17 \times 10^{-8}$, which is $m/\sigma > 5.41$, a margin of at least 0.27 V. With the 0.10 V margin ($p = 0.0228$), $R = 5$ gives $3.156 \times 10^7 \times 0.977 \times 0.0228^5 = 0.19$ per year.
- **4.** Full factorial over 5 AOCS modes × 3 OBC modes × 2 payload states × 2 propulsion states × 7 phases = 420 starting states. A pairwise design needs at least $7 \times 5 = 35$ cases, the product of the two largest factor sizes.
- **5.** The wheel rule's trigger, fewer than two wheels enabled, is the normal state before commissioning, so an ungated rule would fire on the first cycle and remove AOCS power (§9.6). Low state of charge is never a normal state, so the battery rule must stay armed from separation. In the cascade model, `eps_undervoltage` and `eps_low_soc` belong to the same class as the battery rule: with the whole model gated to phase 6, nothing in it sheds load on an undervoltage or a low state of charge during LEOP, and only the threshold rules and the S12/S19 chain protect the battery then.
- **6.** At minimum: the S5 event log (rule identifier, trigger value, time) from the event store; the S1 reports of every autonomous action, or the action log where actions bypass S1 (S7-DR-21); the HK store covering the gap at the period of SID 1 and SID 2; the OBC mode, reboot count and `boot_state`; the FDIR enable flags and phase. Stored data must reach back before the trigger, which the 2.17 h HK store covers for a 79 min gap. GOLD-style rules require that the cause of a safing be reconstructable from telemetry alone.
- **7.** Three consecutive samples at 10 Hz: 0.2 to 0.3 s extra latency.
- **8.** (a) 110 s. (b) Two failures of A (30 + 10 + 30 s), then the boot loader selects B after its 10 s CRC check, then two failures of B: $4 \times 30 + 3 \times 10 = 150$ s. (c) A fails twice and B runs: B is running at $2 \times 30 + 2 \times 10 = 80$ s and the spacecraft stays operational on B.
- **9.** At a 1 Hz cycle with persistence counted in whole cycles, between 420 s and 421 s after the start of the excursion, plus the cycle in which the action executes.
- **10.** Example: rule A triggers on the OBC-temperature event and switches the payload heater line on to protect the imager; rule B triggers on a heater-line current event and switches the line off and back on to reset it, which raises the temperature event again. A load-time check builds the trigger-action graph (WE8.3) and rejects any cycle. A run-time limit bounds the cascade depth per cycle (for example two levels) and disables a rule that fires more than $k$ times in $T$ s, with an event.

---

## References

- [ECSS-E-70-11] ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), 15 October 2025. https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/
- [ECSS-PUS] ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), 15 April 2016. https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/
- [ECSS-Q-30-02] ECSS, *Failure modes, effects (and criticality) analysis (FMEA/FMECA)* (ECSS-Q-ST-30-02C), 6 March 2009. https://ecss.nl/standard/ecss-q-st-30-02c-failure-modes-effects-and-criticality-analysis-fmeafmeca/
- [ECSS-Q-HB-80-03] ECSS, *Software dependability and safety* (ECSS-Q-HB-80-03A Rev.1), 20 November 2017. https://ecss.nl/hbstms/20347/
- [GOLD] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I), 19 August 2025. https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000
- [NASA-FM-HB] NASA, *NASA Fault Management Handbook* (NASA-HDBK-1002, Draft 2), 2012, never approved. https://www.nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf
- [SOHO] ESA/NASA, *SOHO Mission Interruption Joint NASA/ESA Investigation Board Final Report*, 1998. https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html
- [SCHIAPARELLI] ESA, "Schiaparelli landing investigation completed", 24 May 2017. https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Exploration/ExoMars/Schiaparelli_landing_investigation_completed
- EOSAT-1 configuration and manuals: `sim/configs/eosat1/` (subsystems/fdir.yaml, subsystems/obdh.yaml, monitoring/, obcp/, fdir/, manual/04_obdh.md, manual/08_fdir.md); simulator source `smo_simulator/engine.py`, `obcp.py`, `models/obdh_basic.py`.
- Within the series: D1, *Concurrent Spacecraft Design*, Chapter 18; O1, *Spacecraft Mission Operations*, Chapter 17; D4, *Product Assurance and Reliability*; S3, *Spacecraft Power Systems*.
