# Chapter 8 — On-Board Autonomy: Monitoring, Event-Action and OBCPs

A small spacecraft in low Earth orbit is out of contact for most of each day. EOSAT-1's passes over its five stations last a few minutes; for the rest of the orbit, anything that must happen happens because the on-board software decided it should. Three mechanisms do the deciding. On-board monitoring (PUS service 12) watches parameters against limits and reports when one crosses. Event-action (service 19) binds an event to a command, so the spacecraft responds to its own reports. On-board control procedures (service 18) run sequences of commands with delays between them, started by the ground, by a rule or by the schedule. Together with the time-based schedule of Chapter 7 they make up the autonomy of a PUS-based spacecraft. This chapter treats them as software: how each is implemented, how they interact, how their timing is computed, and how a team shows that a set of rules and procedures does what it was written to do and nothing else. O1 Chapter 3 compares the same mechanisms from the operator's side; Chapter 9 builds the fault-management hierarchy on top of them.

## Learning outcomes

By the end of this chapter you will be able to:

1. Implement S12 parameter monitoring with absolute and delta checks, repetition counts and validity conditions.
2. Implement S19 event-action and analyse cascades and conflicts between rules.
3. Design an OBCP engine to ECSS-E-ST-70-01C and validate on-board procedures as software.
4. Choose between schedule, OBCP and event-action for an autonomous function, from the software side.

---

## 8.1 Autonomy levels and the OBSW

ECSS-E-ST-70-11C defines levels of on-board execution autonomy, from execution under real-time ground control (level E1), through execution of pre-planned operations stored on board (E2) and of adaptive, event-based operations (E3), to goal-oriented operations re-planned on board (E4) [ECSS-E-70-11]. The levels are a useful vocabulary for requirements. "The spacecraft shall be capable of E2 operations for 72 h" is verifiable, where "the spacecraft shall be autonomous" is not.

EOSAT-1 sits at E2 with parts of E3. Its schedule (S11, 256 entries) carries a day of pre-planned activities. Its 38 monitoring definitions, 30 event-action rules and four stored procedures respond to on-board events without the ground. It has no on-board planner. Table 8.1 maps the levels to the services that provide them.

**Table 8.1** — Execution autonomy on EOSAT-1.

| Level | What it needs from the OBSW | EOSAT-1 mechanism | Capacity |
|---|---|---|---|
| E1 | Command acceptance and execution, verification | S1, all services | — |
| E2 | Time-tagged commands, stored sequences | S11; S18 started from S11 | 256 activities; 16 OBCPs × 32 steps |
| E3 | Monitoring, event-driven responses, procedures | S12, S5, S19, S18 | 64 definitions (38 used); 32 rules (30 used, 29 enabled) |
| E4 | On-board planning | — | — |

*[Source: ECSS-E-ST-70-11C Rev.1 (execution autonomy levels); mcs/pus_services.yaml; monitoring/s12_definitions.yaml; monitoring/s19_rules.yaml; obcp/*.yaml]*

From the software's side, the three E3 mechanisms form one data flow (Figure 8.1). Each processing cycle, the subsystem models (in flight, the device drivers and control loops) update the parameter pool. S12 checks the pool against its definitions and reports transitions as TM[12,12] and as events. Every event, from S12 or from anywhere else, is offered to S19, whose matching rules issue S8 function commands. Those commands may start an OBCP, which then issues further commands over the following cycles.

![Figure 8.1](figures/out/fig_s7_08_1_chain.png)

**Figure 8.1** — One on-board processing cycle as a data flow: parameter sample, S12 check, S5 event, S19 rule, S8 action, with the battery-critical example of WE8.1.

*[Source: smo_simulator/engine.py `_tick_once`, `_tick_s12_monitoring`, `_emit_event`; service_dispatch.py `check_monitoring`, `trigger_event_action`; analysis/ch08_autonomy.py (WE8.1)]*

---

## 8.2 S12 on-board monitoring

### 8.2.1 Check types and transitions

PUS-C service 12 defines parameter monitoring definitions, each naming a monitored parameter, a check type with its limits, a repetition number and an optional validity parameter, and the requests to add, delete, enable, disable and report them. The standard provides limit checks (a value between a low and a high limit), expected-value checks (a masked value equal to an expected value) and delta checks (the change between successive samples within limits), and a check-transition report TM[12,12] each time a definition changes its checking status [ECSS-PUS].

EOSAT-1's software implements limit checks (`check_type: 0`, absolute) and delta checks (`check_type: 1`). Its 38 definitions cover all subsystems, from battery state of charge to the iodine reservoir temperature, and all of them are limit checks. The one delta check the table used to hold, a tank-pressure rate check on 0x0B01, was removed with the monopropellant module in December 2026; an iodine loss is now followed by the ground in the trend of the iodine estimate (0x0B02) against the firing log. The dispatcher's `check_monitoring` walks the definitions each cycle. For each enabled definition it:

1. skips the definition, and clears its delta baseline and repetition count, if the parameter's source unit is unpowered;
2. skips it the same way if its validity condition is false;
3. computes the checked value: the parameter itself, or for a delta check the change since the last sample (the first sample after a restart has no baseline and cannot violate);
4. compares it with the limits; if outside, increments the repetition count and reports a violation once the count reaches the definition's repetition number; if inside, resets the count.

The engine turns the stream of violations into transitions. A definition that enters violation produces one TM[12,12] and one S5 event with identifier $\mathrm{0x9000}\,|\,\mathrm{param}$; one that returns to nominal produces a TM[12,12] and an event $\mathrm{0xA000}\,|\,\mathrm{mon}$; a definition that stays in violation produces nothing further. That edge-triggering is essential. A level-triggered monitor would raise an event, and fire every S19 rule bound to it, every second for as long as the condition held.

The first step, suppression of monitors whose source is unpowered, prevents a class of false alarm that every spacecraft team meets: switch off a unit and every monitor on its telemetry trips, because the parameters fall to zero. It also creates a gap. A monitor whose source is off cannot detect anything, including a failure that switched the source off. Chapter 9 places power-line monitors on the EPS side for that case.

### 8.2.2 Repetition and validity

**Repetition.** A noisy parameter near a limit crosses it occasionally on single samples. The repetition number $N$ requires the out-of-limit state to persist on $N$ consecutive checks before it is reported. If each sample exceeds the limit independently with probability $p$, a run of $N$ exceedances starts at a given sample with probability $(1-p)\,p^{N}$ (the preceding sample in limits, the next $N$ out), so the expected number of false reports per day at sampling rate $f_s$ is

$$\Lambda_{FA} = 86\,400\, f_s\,(1-p)\,p^{N} ,$$

and the detection of a real, persistent violation is delayed by $N-1$ samples. Table 8.2 evaluates the trade at EOSAT-1's 1 Hz check rate.

**Table 8.2** — False reports per day and added detection latency against repetition number, for independent per-sample exceedance probability $p$ at 1 Hz.

| $N$ | Added latency (s) | $p = 0.02$ | $p = 0.05$ |
|---|---|---|---|
| 1 | 0 | 1693.4 | 4104 |
| 2 | 1 | 33.87 | 205.2 |
| 3 | 2 | 0.677 | 10.26 |
| 4 | 3 | 0.0135 | 0.513 |
| 5 | 4 | $2.71 \times 10^{-4}$ | 0.0257 |

*[Source: analysis/ch08_autonomy.py (`rep`)]*

At $p = 0.02$, a repetition of 5 gives 0.099 false reports per year for 4 s of latency, the smallest $N$ below one per year. The formula assumes independent samples. Real sensor noise is correlated over seconds, which makes runs longer and the false-alarm rate higher than the table, so a team should measure $p$ and the correlation time on the engineering model and size $N$ from the measured run-length distribution.

EOSAT-1 uses repetition 1 for 36 of its 38 definitions and 30 for the two solar-array string monitors. Thirty seconds at 1 Hz rides through attitude slews and the shadow edge, where a string's yield falls for reasons that are not failures; the cost, 29 s of added latency, is irrelevant for a degradation that only the ground will act on.

**Validity.** A validity condition makes a definition meaningful only in a stated context. EOSAT-1's validity has the PUS-C form: a validity parameter, a mask and an expected value; the definition is checked only while (parameter AND mask) equals the expected value, and is otherwise unchecked, neither violated nor nominal. The solar-array string monitors (EPS-05) show why it exists. They used to watch the raw string currents with a 0.1 A low limit and no validity condition. Every eclipse drove both currents below the limit, the monitors tripped, and two S19 rules switched things off at every eclipse entry. They now watch the string yield, measured current as a percentage of what a healthy string would deliver at the same geometry, with a low limit of 70 %, and they are valid only while parameter 0x014E reports the string lit (bit 0 for string A, bit 1 for B). Eclipse leaves them unchecked. The rules were then removed: a degraded string is reported to the ground, which decides what to do (`s19_rules.yaml` header).

*[Source: monitoring/s12_definitions.yaml (EPS solar-array definitions and header); s19_rules.yaml header (2026-11-03 notes)]*

A monitoring table is software and is reviewed like software. A check of EOSAT-1's 38 definitions turns up two small points besides the range finding of Chapter 6 (S7-DR-13). The two battery-temperature monitors on 0x0102, "Overtemp" with limits −5 °C to 45 °C and "Undertemp" with −5 °C to 50 °C, both trip below −5 °C, so a cold battery produces two violations, and the second definition's high limit of 50 °C never trips before the first one's 45 °C. And the momentum-envelope monitor on 0x02BA has a low limit of −1 % on a quantity that cannot be negative. Neither is wrong in effect; both are the kind of drift that accumulates when definitions are edited one at a time.

---

## 8.3 S19 event-action

### 8.3.1 Triggers in two namespaces

An event-action definition binds an event to an action, a telecommand the spacecraft sends to itself when the event occurs. EOSAT-1's rules bind to one S8 function each, with argument octets (`action_data`), and are loaded at boot from `monitoring/s19_rules.yaml`. Each rule's trigger names a namespace (`kind: event`, an S5 event identifier; or `kind: param`, a parameter monitored by S12, firing on that parameter's limit violation) and, for parameter triggers, optionally which limit arms it (`limit: high` or `low`).

The namespace exists because of a defect. Event identifiers and parameter identifiers both occupy 0x0000–0x0FFF, and the rule file once carried a bare `event_type` field that the dispatcher matched against both. Seventeen of the 26 rules of the time fired on two unrelated conditions: an event and a parameter violation that happened to share twelve bits (defect #70). The fix made the namespace mandatory and the matching require both the identifier and the kind (`trigger_event_action`). The one-sided arming came later for a similar reason: rule 3003, which safes the OBC on overtemperature, used to fire on the monitor's low limit as well, so every cold soak put the computer in safe mode. Five rules are now armed on their high limit only (3001, 3002, 3003, 4002, 6002).

Both defects are instances of one design error: identifying a condition by something that is not unique to it. A worked example shows that the error is still present in a third form.

### 8.3.2 Worked example WE8.1: the battery-critical chain

**Inputs.** The simulator engine with the EOSAT-1 configuration, application running, payload line on and payload in mode 1; the S12 definitions on battery state of charge 0x0101 (warning below 20 %, alarm below 10 %, repetition 1, `s12_definitions.yaml`); the EPS model's BATTERY_SOC_CRITICAL event 0x0102, raised when SoC crosses 10 % downwards (`eps_basic.py`); the rules on event 0x0102: 1001 EPS_POWER_OFF(payload line 3), 1002 EPS_FPA_COOLER(off), 1003 EPS_PAYLOAD_MODE(off) and 8006 PROP_ABORT (`s19_rules.yaml`).

**Method.** Set the state of charge to 10.5 % and lower it by 0.2 percentage points per 1 s cycle, recording in each cycle the events, the TM[12,12] reports and the S19 rules that fire (`analysis/ch08_autonomy.py`, which wraps the engine's event, telemetry and rule-dispatch functions to log them).

**Result.** SoC reads 10.3, 10.1, 9.9, 9.7 and 9.5 % in cycles 1 to 5. In cycle 3, the first below 10 %, the engine emits the S12 alarm transition (TM[12,12] and event 0x9101) and the EPS model's event 0x0102, and all four rules fire in the same cycle, in table order 1001, 1002, 1003, 8006. The latency from the first sample below the threshold to the actions is zero cycles. The payload power line is off at the end of the run.

**Checks.** The order matches the code reading of `engine._tick_once`: subsystem models tick (the EPS model queues 0x0102), S12 monitoring runs, then model events are drained through `_emit_event`, which offers each event to S19 synchronously, so the rules run before the cycle ends. The simulator's own test of rule 1001 (`test_s19_obc_overtemp_safe_mode.py`) checks the same action from an injected event.

The latency of the chain is bounded by the sampling: SoC is sampled once a second, so the actions follow the real crossing by up to 1 s, and nothing faster than the cycle can be had without a faster monitor. The four actions also run in the order they appear in the file, with no stated priority. Here the order is harmless; in general it is a property of a configuration file that nobody reviews as an execution sequence. A flight rule language should either state that rules on one trigger are unordered and design them to commute, or give each rule an explicit priority.

### 8.3.3 Cascades, loops and rule conflicts

A rule whose action raises an event can trigger another rule. A chain of rules can, in principle, loop: rule A's action raises event X, which triggers rule B, whose action raises the event that triggers A. In the simulator an action is dispatched synchronously from inside the event emission (`_s19_dispatch` calls the S8 handler directly), so a loop would recurse within one cycle until the stack overflowed. Nothing in the dispatcher bounds the depth.

The analysis that shows a rule set is loop-free is a graph search. Nodes are rules; there is an edge from rule A to rule B if A's action can raise B's trigger. The action-to-event table comes from the subsystem code, function by function. For EOSAT-1 it is short, because few actions raise events that are themselves triggers: OBC_SET_MODE(SAFE) puts the spacecraft in safe mode, which raises SAFE_MODE_ENTRY 0x0F0A (`engine._check_safe_mode_events`), and EPS_SET_MODE can raise EPS_SAFE_MODE_ENTRY 0x0111. Applied to the 30 rules, that gives the result of worked example WE8.3.

**WE8.3 inputs.** The 30 rules of `s19_rules.yaml` (29 enabled; 10 with event triggers, 20 with parameter triggers); the 38 S12 definitions; the action-to-event table above, from reading the simulator source.

**Method.** Build the trigger–rule–action graph, add rule-to-rule edges, search for cycles by depth-first search, list triggers shared by several rules, and list parameter-triggered rules whose parameter is monitored by more than one S12 definition.

**Result.** Two rule-to-rule edges: 3003 → 8005 and 5004 → 8005. Both safe the OBC (on overtemperature and on CPU overload), and safe mode triggers 8005, which disarms the propulsion. No cycle. One shared trigger: event 0x0102 drives four rules (WE8.1). No rule can reach a reboot or a unit switch (functions 52, 53), which the dispatcher would in any case block while the computer is in the boot loader (functions 52, 53, 55 and 56). Two parameter-triggered rules are bound to parameters with more than one monitoring definition:

- **Rule 3001** (FPA overtemperature → payload line off), armed on the high limit of parameter 0x0408. Two definitions monitor 0x0408: a warning with high limit 14 °C and an alarm with high limit 17.5 °C. Both report their violations as event 0x9408, because the event identifier is built from the parameter, so the rule fires on the warning at 14 °C. Its name and its place beside the alarm definition suggest it was meant for 17.5 °C.
- **Rule 8002** (abort the arc when the iodine reservoir leaves its band), armed on any limit of 0x0B04. Two definitions monitor 0x0B04: a warning band of −20 to 105 °C and an alarm band of −30 to 110 °C. The warning reaches the rule first, so an arc is aborted at 105 °C, 5 K before the 110 °C at which the thruster model aborts on its own and rule 8003 switches the reservoir heater off. That matches the rule's description, "out of band". Until December 2026 the rule was bound to tank pressure (0x0B01) with three definitions, one of them a rate check, and aborted on a high-side warning or a rate excursion though its description named low pressure only. The propulsion change removed that case; the binding of a rule to a parameter rather than to a definition remains.

**Check.** The graph is drawn in Figure 8.2 from the same data. The count of rules, triggers and actions agrees with NUMBERS.md (30 rules) and O1 (29 enabled).

![Figure 8.2](figures/out/fig_s7_08_2_rulegraph.png)

**Figure 8.2** — Trigger–action graph of the 30 EOSAT-1 rules. Rules bound to a parameter with several monitors are marked; the arcs show the two rule-to-rule edges, both ending at 8005.

*[Source: monitoring/s19_rules.yaml; monitoring/s12_definitions.yaml; analysis/ch08_autonomy.py (WE8.3); figures/scripts/fig_s7_08_2_rulegraph.py]*

The multiple-monitor binding is the defect #70 error in a third form: a parameter identifier stands in for a monitoring definition. In PUS-C, a check transition belongs to a definition, and the event that reports it should identify the definition. The repair is to give each definition its own event identifier (or to let the S19 trigger name a monitoring identifier and a transition), and then to rebind 3001 to the alarm definition and 8002 to whichever reservoir definition Flight Operations intends. This is design-review finding S7-DR-20.

The rule set also raises design questions. Rule 4001 raises the transmitter power on an uplink dropout, while rules 3002 and 4002 switch the power amplifier off on overtemperature; a dropout during a thermal excursion would have one rule asking for more power from an amplifier another rule has just switched off. Nothing breaks (the power command to an amplifier that is off is refused), but the pair should be reviewed together, and a rule language with inhibition between rules (an active overtemperature inhibits power increases) would express the intent. Rules 2004 and 8001 share the attitude-error trigger 0x0217; 2004, which would put AOCS in sun-safe mode, is disabled, and 8001 aborts a burn. Enabling 2004 would make the two fire together, which is probably right during a burn and probably not outside one.

Finally, the dispatch path. A rule's action goes straight to the S8 handler (`_s19_dispatch` → `_handle_s8`). It passes none of the acceptance gates of Chapter 6: no power gate, no bus gate, no boot-loader subset beyond the four blocked functions, and it produces no S1 reports. A refused action is logged on board and is otherwise invisible to the ground. An action is a telecommand the spacecraft sends to itself, and it should be accepted, verified and reported like any other, with a source identifier saying which rule sent it. This, with the unbounded recursion, is S7-DR-21.

---

## 8.4 OBCPs

### 8.4.1 ECSS-E-ST-70-01C: engine and language concepts

ECSS-E-ST-70-01C defines on-board control procedures: procedures stored and executed on board, written in a language, executed by an OBCP engine, and controlled from the ground through service 18 [ECSS-OBCP]. It separates the engine, which is flight software qualified once, from the procedures, which are data loaded and changed during the mission, and it asks that procedures be developed, validated and configuration-controlled with the rigour of software. A procedure has a life cycle on board (loaded, started, possibly suspended and resumed, completed or aborted), and the engine reports each transition to the ground. The languages it contemplates go well beyond lists of commands: they include waiting on conditions, branching on telemetry, loops, arguments and calls to other procedures.

The split is the reason OBCPs exist. A sequence implemented in flight code needs a software patch to change; the same sequence as an OBCP is a table load through TC[18,1], validated on the ground and uplinked in a pass, with the engine unchanged.

### 8.4.2 EOSAT-1's linear timed OBCPs

EOSAT-1's engine (`obcp.py`) implements the simplest useful form: a procedure is an ordered list of up to 32 steps, each a relative delay in seconds and a complete telecommand packet that the spacecraft sends to itself when the delay expires. Sixteen procedures fit in the store. Four are loaded at boot from `configs/eosat1/obcp/`: pass preparation (1), safe-mode entry (2), payload checkout (3) and orbit manoeuvre (4). The ground loads a procedure with TC[18,1], deletes it with TC[18,2], starts it with TC[18,3] (with a one-octet parameter), stops it with TC[18,4] and asks for a status report with TC[18,8]; the engine raises OBCP_STARTED (0x0700), OBCP_COMPLETED (0x0701), OBCP_ABORTED (0x0702) and OBCP_STEP_FAILED (0x0703). Step telecommands are built with APID 0x1AC, so their verification reports are distinguishable from those of ground commands.

The interpreter runs once per processing cycle. For each running procedure it subtracts the cycle length from the remaining wait; while the wait is not positive, it queues the current step's telecommand, advances to the next step and adds that step's delay to the wait. The queued telecommands are then dispatched outside the engine's lock. A delay is measured from the procedure's activation, cumulatively, so the step times are the running sums of the delays, quantised to the cycle. And a first step with zero delay runs at the first cycle after activation, together with any following step whose cumulative time falls in the same cycle; in the safe-mode procedure, whose first two delays are 0 and 1 s, the first two steps run in the same cycle.

Each step is checked before dispatch with the engine's acceptance pre-check (service, subtype, minimum length). If that check fails, the engine raises OBCP_STEP_FAILED and aborts the procedure. If it passes, the step goes to `engine._dispatch_tc`, the full path of Chapter 6, and the interpreter moves on. Worked example WE8.2 asks what happens when a step passes the pre-check and is then refused.

### 8.4.3 Worked example WE8.2: OBCP timing and step outcomes

**Inputs.** `obcp/04_orbit_manoeuvre.yaml`: nine steps with delays 0, 2, 840, 120, 10, 10, 1320, 5 and 2 s (prop line on; iodine reservoir heater on; heater to its 85/95 °C thermostat; PROP_SET_BURN 0.078 m/s prograde; PROP_ARM; PROP_EXECUTE; PROP_DISARM; heater off; prop line off); `obcp/02_safe_mode_entry.yaml`: five steps with delays 0, 1, 1, 1 and 1 s (EPS SAFE; payload mode off; payload line off; cooler line off; AOCS to COARSE_SUN); the propulsion arm window of 300 s; the arc duration, 60 s of ignition plus 0.078 m/s at 0.80 mN on 12.378 kg, 1207 s of firing (`prop.yaml`).

**Method.** (a) Closed form: the step times are the cumulative sums of the delays. (b) Second route: the simulator engine runs OBCP 4 as shipped, from a default state, for 2348 cycles, and OBCP 2 with the AOCS wheel power line off, logging every S1 report and OBCP event.

**Result (a).** OBCP 4 steps at 0, 2, 842, 962, 972, 982, 2302, 2307 and 2309 s; total 2309 s, 38.5 min. PROP_ARM follows PROP_SET_BURN by 10 s, inside the 300 s window. PROP_DISARM follows PROP_EXECUTE by 1320 s, leaving 53 s of margin over the 1267 s arc. OBCP 2 completes in 4 s.

**Result (b).** In the engine, OBCP 4's steps ran at cycles 1, 2, 842, 962, 972, 982, 2302, 2307 and 2309, the closed-form times except the first, which waits for the first cycle. PROP_ARM was refused at execution with TM[1,8] code 0x0B04 (AOCS not in a burn-capable mode, in the default state of the run) and event PROP_ARM_REJECTED. PROP_EXECUTE, ten seconds later, was refused with code 0x0B11 (not armed). The procedure carried on, switched the heater and the propulsion line off, and raised OBCP_COMPLETED. OBCP_STEP_FAILED was not raised. OBCP 2 ran its first four steps, the AOCS step was refused at acceptance with TM[1,2] code 0x0004 (wheel line off), and the procedure raised OBCP_COMPLETED, again without OBCP_STEP_FAILED.

**Checks.** The engine's step times equal the closed form for every step after the first. The arc Δv decoded from the step's data (0x3D9FBE77 as a 32-bit float) is 0.078 m/s, as the comment says.

The timing part of the example is the expected one. The outcome part is not. Both procedure files say, in their comments, that a refused step raises OBCP_STEP_FAILED: OBCP 4's "if any interlock fails PROP_ARM is refused with a distinct code and the OBCP raises OBCP_STEP_FAILED", and OBCP 2's "if the wheels are unpowered the step fails (OBCP_STEP_FAILED event)". In the engine, a step's outcome after the pre-check is not returned to the interpreter, so the procedure continues and reports success. For OBCP 4 the propulsion interlocks still prevented an unarmed firing, and the clean-up steps ran because the procedure is linear. The ground, reading OBCP_COMPLETED, would believe the burn sequence had run; only the S1 failures and PROP_ARM_REJECTED in the event log say otherwise. For a procedure whose later steps depend on an earlier one having worked (power a unit, wait for it, configure it), continuing after a refusal sends commands into a state the procedure did not expect.

This is finding S7-DR-19. The options are, from least to most work: (a) return the `DispatchResult` of each step to the interpreter and treat a refusal at acceptance or execution as a step failure, raising OBCP_STEP_FAILED and aborting; (b) as (a), but let each step declare whether a failure aborts the procedure or is tolerated, so that clean-up steps still run after an abort; (c) add an abort branch to the procedure format, a list of steps the engine runs when a step fails, which is what ECSS-E-ST-70-01C languages provide through exception handling. For OBCP 4, option (b) or (c) is needed: an aborted arc sequence must still switch the reservoir heater and the propulsion line off, because a hot reservoir keeps losing iodine vapour. Figure 8.3 gives the states of the OBCP engine.

![Figure 8.3](figures/out/fig_s7_08_3_obcp.png)

**Figure 8.3** — The EOSAT-1 OBCP engine as a state machine, with the step path: the acceptance pre-check can fail a step and abort the procedure; refusals later in the dispatch path are not returned to the interpreter.

*[Source: smo_simulator/obcp.py; obcp/02_safe_mode_entry.yaml, 04_orbit_manoeuvre.yaml; analysis/ch08_autonomy.py (WE8.2)]*

### 8.4.4 Validating an OBCP

An OBCP is a program, and validating it is software verification on a small scale. A practical scheme for EOSAT-1's procedures has four layers.

1. **Static checks**, run whenever a procedure file changes: every step names a catalogued service, subtype and function; its arguments encode to the bytes in the file (the engine's loader already refuses a step whose hand-written `data_hex` contradicts its named arguments); no step is in a service that the boot loader would refuse if the procedure can run there; the total duration and the gaps between dependent steps meet their requirements (arm within 300 s of set-burn, disarm after the longest burn).
2. **Nominal run** in the simulator from the states in which the procedure is meant to start, with every S1 report checked: every step must end in TM[1,7].
3. **Interlock runs**, one per refusal the procedure's steps can meet (each propulsion arm code from 0x0B01 to 0x0B0B for OBCP 4, among them 0x0B01 for a reservoir still below its 80 °C arm temperature), checking that the procedure detects the refusal and leaves the spacecraft safe. With the engine as it is, these runs would all fail (S7-DR-19).
4. **Interaction runs** with the event-action rules and the schedule active: a procedure that switches a unit off can trigger a monitor and a rule (OBCP 2 turns the payload off, which could trip a payload monitor if its power-suppression failed), and a procedure started from S11 runs on top of whatever the schedule does next.

The same four layers apply to the S19 rule set and the S12 definitions, which are also data that behave like code. Chapter 15 takes them into the volume's verification plan.

---

## 8.5 Mode management

The three autonomy mechanisms overlap, and choosing between them for a given function is a design decision with software consequences. Table 8.3 compares them from the implementer's side.

**Table 8.3** — Choosing an autonomy mechanism on EOSAT-1.

| Property | S11 schedule | S18 OBCP | S19 event-action |
|---|---|---|---|
| Trigger | On-board time | Start command (ground, S11, S19) | Event or S12 transition |
| Latency from trigger | 0–1 s plus cycle; clock error (Ch. 7) | First step at first cycle | Same cycle (WE8.1) |
| State between steps | None | Step index and wait | None |
| Sequencing | By tag; insertion order in a burst | By cumulative delay | Rule-table order for a shared trigger |
| Outcome checking | None per activity | Pre-check only (S7-DR-19) | None; refusals logged on board (S7-DR-21) |
| Change in flight | Upload a new schedule | Load a procedure (TC[18,1]) | Add, enable, disable rules (S19) |
| Typical use | Planned activities at known times | Sequences of dependent steps | Immediate protective responses |

A sound pattern, and the one EOSAT-1's configuration follows for safe mode, combines them: an S19 rule detects the condition and starts an OBCP, and the OBCP carries out the sequence, so the response is immediate and the sequence is in one reviewable, testable, reloadable place.

Mode management sits on top. EOSAT-1's spacecraft modes (nominal, safe, emergency in `obdh.yaml`; AOCS modes in `aocs_mode_codes.yaml`; EPS and payload modes) are changed by S8 functions, and each change raises an event. The software rules for a mode manager are three. Every transition has one owner: a single function performs it, whoever requested it (ground command, rule, procedure). Every transition is reported, with the old mode, the new mode and the requester. And the commanded mode is kept separately from the actual mode, so that a temporary demotion (a slew, a safe-mode excursion) can hand back to the mode the ground asked for when the cause clears. EOSAT-1's AOCS does this with `aocs.commanded_mode` (0x0297) and `aocs.mode_demoted` (0x0298): the safe-mode procedure commands COARSE_SUN, which is not an operational mode and therefore does not overwrite the commanded mode, so the spacecraft can return to it without a ground command.

---

## 8.6 Design-review findings from this chapter

Table 8.4 lists the findings of this chapter under their volume identifiers; Appendix F places them in the register with the other chapters' findings.

**Table 8.4** — Design-review findings, Chapter 8.

| ID | Finding | Evidence | Options |
|---|---|---|---|
| S7-DR-19 | OBCP step outcome after the pre-check is not returned to the interpreter: refused steps do not raise OBCP_STEP_FAILED and the procedure reports completion; the procedure comments claim otherwise | WE8.2 (OBCP 2, OBCP 4) | Return each step's outcome; per-step abort policy; abort branch for clean-up |
| S7-DR-20 | S19 parameter triggers bind to a parameter, not to a monitoring definition: 3001 fires on the FPA warning (14 °C), 8002 on either of two reservoir-temperature monitors (the 105 °C warning first) | WE8.3 | One event identifier per S12 definition; trigger on definition and transition; rebind 3001, 8002 |
| S7-DR-21 | S19 actions bypass acceptance and S1 reporting, and run synchronously with no depth bound; rules sharing a trigger run in file order | §8.3.2–8.3.3 | Dispatch actions through the acceptance path with a source identifier; bound the depth; state rule ordering or priority |

---

## Summary

EOSAT-1's autonomy is the combination of S12 monitoring, S19 event-action and S18 procedures, on top of the S11 schedule. S12 checks 38 definitions every second, with repetition numbers that trade false-alarm rate against latency ($\Lambda_{FA} = 86\,400\,f_s(1-p)p^N$; at $p = 0.02$, $N = 5$ gives 0.099 false reports per year for 4 s of latency) and validity conditions that confine a check to the context where it means something. Its transitions become events, and S19's 30 rules turn events into commands within the same cycle: the battery-critical chain switches the payload off in the cycle that sees the state of charge fall below 10 %. The rule graph has no cycles, but two rules are bound to parameters monitored by several definitions, and one of them, 3001, fires on a condition other than the one it names. The OBCP engine runs linear timed procedures correctly in time and does not notice when a step is refused, so a burn sequence whose arm command fails reports completion. All three findings concern configuration files of rules and procedures, which run unsupervised on board and need the reviews and tests given to code.

---

## Problems

**8.1** A temperature sensor sampled at 1 Hz exceeds its limit on 5 % of samples because of noise, independently. Choose the smallest repetition number that gives fewer than one false report per month, and state the added latency.

**8.2** Write an S12 definition, with a validity condition, for the payload focal-plane temperature that is checked only while the payload is powered and the cooler is running. Name the parameters and the mask you would use.

**8.3** Add a "wait until parameter P is within limits, with a timeout T" step to the EOSAT-1 OBCP format. What additional validation does a procedure using it need?

**8.4** A burn is in progress. Which EOSAT-1 rules can abort it, on which triggers? Which of them can abort it on a condition its description does not name?

**8.5** Write OBCP 5 for a payload dark calibration: payload line on, wait 30 s, payload to standby, wait 120 s for the cooler, close the shutter, start the dark calibration, wait 300 s, stop it, open the shutter. Give the step delays and the total duration.

**8.6** When is an event-action rule unsafe? Give two criteria and an EOSAT-1 example of each.

**8.7** Using the WE8.3 graph, suppose a new rule is added: on SAFE_MODE_ENTRY (0x0F0A), command OBC_SET_MODE(SAFE). Does the graph acquire a cycle? What would happen at run time in the simulator?

**8.8** The battery-critical chain of WE8.1 is triggered by a state of charge falling at 0.2 % per second, sampled at 1 Hz. What is the largest amount by which the SoC can be below 10 % when the rules act?

---

## Answers

**8.1** $\Lambda_{FA} = 86\,400 \times 0.95 \times 0.05^N$ per day must be below 1/30.44 per day: $N = 5$ gives 0.0257 per day (0.78 per month), $N = 4$ gives 0.513 per day. Choose $N = 5$; added latency 4 s.

**8.2** For example: parameter 0x0408 (FPA temperature), limits −25.5 °C to 17.5 °C, validity parameter a status word with bit 0 = payload line on and bit 1 = cooler on, mask 0x03, expected value 0x03. (EOSAT-1 uses validity parameter 0x0426 with mask 0x1 for its FPA definitions.)

**8.3** Every wait step needs a timeout branch (what the procedure does if the condition never comes true), a test in which the condition is met, one in which it times out, and a check that P is sampled at least once within T.

**8.4** 8001 (attitude error 0x0217), 8002 (reservoir temperature 0x0B04, either monitor and either side), 8004 (iodine-loss event 0x080B, through PROP_INHIBIT_SET, which aborts a firing arc), 8006 (SoC critical 0x0102); and 8005 disarms the propulsion on safe-mode entry, which also aborts an arc (reached from 3003 and 5004). 8003 switches the reservoir heater off on event 0x0807; by then the thruster has aborted on its own 110 °C limit. 8002 aborts on the 105 °C warning, which its description ("out of band") covers; the case of a rule aborting on a condition it did not name went with the tank-pressure monitors.

**8.5** Six steps with delays 0, 30, 120, 1, 300 and 1 s (line on; standby; shutter closed; calibration start; calibration stop; shutter open), each wait placed before the step that depends on it; total 452 s.

**8.6** (i) It acts on a condition that can be caused by the action of another rule or by its own action (a loop or a cascade): e.g. a hypothetical rule that safes the OBC on SAFE_MODE_ENTRY. (ii) It is bound to an identifier shared by conditions it was not written for: rule 3001 on parameter 0x0408, which fires on the 14 °C warning though its name suggests the 17.5 °C alarm.

**8.7** Yes: OBC_SET_MODE(SAFE) raises 0x0F0A only on the transition into safe mode, so the second dispatch finds the mode already SAFE and raises nothing; the loop ends after one repetition. The graph built from the action table shows a self-loop, and the review would rightly refuse the rule.

**8.8** 0.2 percentage points: the SoC is sampled each second and falls by 0.2 points per second, so it can be up to 0.2 points below 10 % at the sample that detects the crossing, and the rules act in that cycle.

---

## References

- [ECSS-PUS] ECSS, *Telemetry and telecommand packet utilization*, ECSS-E-ST-70-41C, 15 April 2016.
- [ECSS-OBCP] ECSS, *Spacecraft on-board control procedures*, ECSS-E-ST-70-01C, 16 April 2010.
- [ECSS-E-70-11] ECSS, *Space segment operability*, ECSS-E-ST-70-11C Rev.1, 15 October 2025.
- sim/docs/OBCP_GUIDE.md, for the on-disk OBCP format of the simulator.
- *Spacecraft Mission Operations* (O1), Chapter 3 §3.7, for the operator's comparison of the autonomy mechanisms.
