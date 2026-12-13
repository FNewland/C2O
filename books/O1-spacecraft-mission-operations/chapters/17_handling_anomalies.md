# Chapter 17 — Handling Anomalies

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clause 5.8.2.3 (anomaly review board) and Annex H (operations anomaly report); ECSS-E-ST-70-41C (Telemetry and telecommand packet utilization), services 5, 12 and 19. This chapter builds on the fault-management design of *Concurrent Spacecraft Design* Chapter 18 (§18.3, "FDIR architecture", and §18.5, "Anomaly response process"), which it does not repeat. Within this book it uses EOSAT-1's safe mode and fault-management levels (Chapter 2 §2.9), the on-board monitoring and event-action services (Chapter 3), the anomaly call-out (Chapter 5 §5.6), limits, alarms and the alarm-to-card link (Chapter 6 §6.6–6.7), the ground-or-spacecraft triage of a silent pass (Chapter 10 §10.5) and the anomaly ticket and review board (Chapter 11 §11.6).

Sooner or later the spacecraft does something nobody planned. A voltage falls faster than the prediction, a pass starts silent, a wheel stops, a command is refused. How the team responds in the first minutes decides whether the event becomes an entry in the anomaly log or the end of the mission. This chapter sets out the method every anomaly is handled with, whatever its size: detect, make safe, diagnose, recover, close out. It then looks at fault detection, isolation and recovery (FDIR) from the operator's side of the console, at the line between a contingency and an emergency, at the question of whether the fault is on the ground or in orbit, at failures that cascade, and at the way people decide under time pressure. It ends with three illustrative cases on EOSAT-1 and four real cases from public investigation reports. The contingency cards themselves are printed in Chapter 18 and the emergency cards in Chapter 19.

## Learning objectives

By the end of this chapter, you will be able to:

1. Apply the five-step anomaly method to an EOSAT-1 telemetry anomaly and state the output of each step
2. Explain what each level of EOSAT-1's fault management does, and identify from telemetry and events what the on-board autonomy has already done
3. Distinguish a contingency from an emergency using the time to the next contact and the time to damage
4. Discriminate a ground-segment fault from a spacecraft fault using independent evidence, including the ultra-high-frequency (UHF) beacon
5. Trace a cascading failure back to its first event and separate the primary fault from its consequences
6. Recognise the decision traps of time pressure and apply the team practices that counter them

---

## 17.1 What an anomaly is

An **anomaly** is any departure from expected behaviour, of the spacecraft or of the ground segment. The definition is deliberately wide. A battery temperature two degrees above its trend, a station that fails to lock, a telecommand refused with a failure code and a spacecraft that enters safe mode on its own are all anomalies. What they have in common is surprise: the team is no longer where its plan said it would be.

A **failure** is narrower: a unit or function that no longer does its job. Most anomalies are not failures. Many turn out to be a wrong limit, a stale prediction, a display that shows an old value, or the spacecraft doing exactly what its designers intended in a situation the operations team had not foreseen. Treating every anomaly as if it were a failure leads to commands the spacecraft did not need; treating a failure as "just an anomaly" leads to the opposite mistake.

### 17.1.1 Contingency and emergency

The two terms describe the response rather than the event.

- A **contingency** is an anomaly with a planned response that assumes the spacecraft is safe for now. There is time to confirm, to diagnose and to poll the room before acting. Contingency cards (CTG) carry those responses.
- An **emergency** is an anomaly in which waiting is itself a risk: if the team does nothing on this pass, the spacecraft may not be safe at the next. The Flight Director (FD) takes direct control, the emergency card (EMG) is worked at once, and the usual GO/NO-GO poll is replaced by the FD's direct order, logged with its reason (Chapter 4 §4.4.5).

The same event can be either, depending on the state of the spacecraft and the time available. Section 17.4 gives the test.

### 17.1.2 Three places a fault can live

An anomaly has one of three origins, and the method treats all three the same way.

1. **The spacecraft.** A unit fails, degrades or behaves outside its model: a wheel bearing wears, a solar string opens, a memory cell flips.
2. **The ground segment.** A station antenna stops tracking, a prediction is stale, a database calibration is wrong, a network link drops. The spacecraft is healthy, but the ground sees a fault.
3. **Operations.** The team sends a command it did not mean to, uploads a wrong value, follows a procedure that no longer matches the on-board software, or misreads a display. Public investigation reports return to this category again and again; two of the four real cases in §17.9 belong to it.

The third category is uncomfortable, and it is the reason the method insists on reviewing the last commands sent before anything else is assumed.

### 17.1.3 Severity

Every anomaly gets a severity as soon as it is confirmed. This book uses the four-colour scale of *Concurrent Spacecraft Design* Chapter 18 §18.5.1, so that design team and operations team speak the same language. Table 17.1 gives the scale as EOSAT-1's team uses it; its last column names the card family that goes with each level. Contingency and emergency cards print their severity in words in the card band.

**Table 17.1** — Anomaly severity on EOSAT-1: what each level means, who declares it and what the team does.

| Severity | Meaning for EOSAT-1 | Response time | Declared by | Typical response |
|---|---|---|---|---|
| **Green** | Informational: a parameter outside its expected range but inside its limits; no action by the spacecraft | Next working day | Console holder, logged | Anomaly ticket; trend review (Chapter 11) |
| **Yellow** | A degraded function or a yellow limit; the spacecraft may have acted locally (a load shed, a unit switched) | Within the current or next pass | FD | Contingency card at yellow; no new activities until understood |
| **Orange** | A mode change by the spacecraft (safe mode) or a loss of redundancy; mission impact | Now, within the pass | FD | Contingency card at orange; Mission Manager informed |
| **Red** | The spacecraft's survival is in question before the next contact | Immediate | FD | Emergency card, FD direct control; call-in of the emergency team |

*[Source: *Concurrent Spacecraft Design*, Chapter 18 §18.5.1 (scale and authorities), adapted to EOSAT-1; card severity field: cards/SCHEMA.md]*

Severity measures consequences rather than the size of the telemetry excursion. A wheel temperature 3 °C over its yellow limit on a spacecraft with three healthy wheels left is yellow; an unexplained 0.3 V drop in bus voltage in the middle of an eclipse, with the battery already at a third of its charge, may be orange.

---

## 17.2 The method

Every anomaly is handled with the same five steps (Table 17.2). The steps do not change with the severity; only the pace and the authority do. The order matters more than anything else in the method: the spacecraft is made safe *before* the cause is known, and it is recovered only *after* the cause is known.

**Table 17.2** — The five-step anomaly method.

| Step | Question | What the team does | Who | Output |
|---|---|---|---|---|
| **1. Detect** | Is something wrong, and how badly? | Confirm the indication is real; match it to a card; call it out; give it a severity | Any console; FD declares the severity | Anomaly opened in the operations log |
| **2. Make safe** | Will the spacecraft survive until the next contact? | Find out what the on-board autonomy has already done; work the matching card, or put the spacecraft in its most conservative state | Card lead; FD gives GO | A stable state; time bought |
| **3. Diagnose** | What happened, and why? | Rebuild the timeline; rule out the ground; test one hypothesis at a time | Owning consoles; backroom; FD | Root cause, or ranked candidates with evidence |
| **4. Recover** | How do we get back without making it worse? | Remove or inhibit the cause; restore step by step, each verified | Card lead; FD gives GO for each step | Pre-anomaly state, or an accepted degraded state |
| **5. Close out** | What changes so that it does not happen again? | Complete the anomaly report; turn each lesson into a tracked change | FD; owners of the changes | Ticket closed; changes tracked |

*[Source: *Concurrent Spacecraft Design*, Chapter 18 §18.5.2 (the five steps); ECSS-E-ST-70C, clause 5.8.2.3 and Annex H (anomaly reporting and review)]*

<!-- FIG: Flow diagram of the five-step method as a horizontal chain of five boxes (Detect → Make safe → Diagnose → Recover → Close out). Under each box, its question in italics. A feedback arrow from Diagnose back to Make safe labelled "new evidence: the state is not safe". A feedback arrow from Recover back to Diagnose labelled "recurrence or unexpected result". A bracket over Detect + Make safe labelled "minutes: in the pass"; over Diagnose + Recover "hours to days: between passes, with the backroom"; over Close out "days to weeks: review board (Chapter 11)". A side box under Make safe: "On-board autonomy may already have done this — find out first". House style. Source: Table 17.2. -->

![Figure 17.1](figures/out/fig_b2_17_1_anomaly_method.png)

**Figure 17.1** — The anomaly method. Detection and making safe happen in the pass; diagnosis and recovery usually happen between passes; close-out happens after the event. New evidence can send the team back a step at any time.

### 17.2.1 Detect

Detection starts with an alarm, an event report, a pattern on a plot, or an operator's sense that something is not right. The first job is to **confirm** the indication before reacting to it.

- **Is the value real?** A parameter can be stale (the report that carries it has stopped), invalid (its validity condition is false), wrongly calibrated, or decoded from a corrupted frame. Chapter 6 §6.6 explains how the mission control system (MCS) marks staleness and validity. A single sample out of limits, with every related parameter normal, is more often a telemetry problem than a spacecraft problem.
- **Do related parameters agree?** A real under-voltage shows in the bus voltage, the battery voltage, the battery current and the state of charge (SoC) together. A real temperature rise shows in the neighbouring sensors and in the heater duty.
- **What does the trend say?** The trend gives the urgency. A value that crossed a limit and is flat is a different problem from one that crossed it and is still moving.

Once the indication is confirmed, the operator makes the anomaly call-out on the Flight Director loop in the fixed form of Chapter 5 §5.6: position, parameter, value and unit, limit, trend. The MCS offers the card most likely to apply (Chapter 6 §6.7.7), but the link is only a starting point for the diagnosis, and the operator checks that the card's trigger box is met before naming it. The FD assigns a severity (Table 17.1), and the anomaly is opened in the log with its time of detection. The log entry is written at the time rather than reconstructed after the pass.

### 17.2.2 Make safe

The only question in step 2 is whether the spacecraft will still be there, healthy and commandable, at the next contact. Diagnosis can wait a day; a flat battery cannot.

**Find out what the spacecraft has already done.** On EOSAT-1, as on most modern spacecraft, the on-board fault management usually acts before the ground has even seen the alarm (§17.3). The Systems console reports the on-board state first: which monitors tripped, which event-action rules fired, which lines were shed, whether the mode changed. The first make-safe step is often to confirm that the autonomy did the right thing and to leave it alone. A card that skips this check commands loads off that the spacecraft has already shed, and the commands are refused because the power lines are already open. The EOSAT-1 cards check before they act.

**Know the time budget.** EOSAT-1's five-station network gives a median gap between contacts of about 33 minutes and a longest gap of about 79 minutes; each eclipse lasts 33 to 35 minutes, with no eclipse-free season. Those two numbers set the horizon of every make-safe decision. A battery holding 100 Wh, carrying the nominal orbit-average load of 22.9 W, uses about 13 Wh, or 13 % of its capacity, over a 35-minute eclipse; a spacecraft that has lost its arrays, or that sits in an attitude where they see no Sun, uses that every 35 minutes for as long as the condition lasts.

*[Source: number log (Contacts: median and maximum gap; Orbit: eclipse duration; Battery: capacity; Power profiles: nominal load at worst beta). The 13 Wh is derived: 22.9 W × 35 min.]*

**Choose the most conservative safe state.** If a card matches, it defines the safe state. If none does, the team falls back to the state the spacecraft's own safe mode would choose (Chapter 2 §2.9.4): attitude control in COARSE_SUN so that the arrays face the Sun, payload and cooler off, non-essential loads shed, essential heaters on thermostat, telemetry on the routine low rate. A spacecraft in that state is power-positive and thermally safe in any season, which buys the team the time it needs for step 3.

**Send nothing that cannot be verified.** Every make-safe command is followed by a telemetry check before the next. A command sent blind, to "see if it helps", changes the state of a spacecraft that the team does not yet understand.

### 17.2.3 Diagnose

With the spacecraft safe, the team works out what happened. Diagnosis is usually done between passes, by the owning console and its backroom engineers, and it follows four habits.

**Rebuild the timeline.** Put every event on one time axis: the commands sent, the on-board events and event-actions, the mode changes, the orbit events (eclipse entry and exit, station acquisition and loss), and the telemetry excursions. EOSAT-1 keeps its on-board event log through a reboot, and its packet stores hold the housekeeping recorded between contacts (Chapter 11 §11.2). The most useful diagnostic question in operations is: *what was the last thing we did, and what was the last thing the spacecraft did on its own?*

**Rule out the ground.** A ground fault can look like a spacecraft fault, and it can be checked without sending anything to the spacecraft. Section 17.5 gives the discriminators.

**Separate the first fault from its consequences.** An under-voltage that shed the transmitter line, which made the next pass silent, is one fault with three symptoms. The first alarm the team saw is not necessarily the first event (§17.6).

**Test one hypothesis at a time.** Form a ranked list of candidate causes, each with the evidence for and against it. Test the leading candidate with the least intrusive action that would discriminate it, preferably a telemetry request rather than a reconfiguration. Two changes made together produce a result that cannot be interpreted.

For an anomaly that no card describes, the diagnosis and the recovery plan go to an anomaly review board (Chapter 11 §11.6.4), and any new procedure written for the recovery is validated before it is flown, however short the path (Chapter 7 §7.6.4).

### 17.2.4 Recover

Recovery takes the spacecraft back to where it was before the anomaly, or to a degraded state the project has accepted. It follows three rules.

1. **Recovery requires a diagnosis.** Leaving safe mode without knowing why the spacecraft entered it is the commonest way of entering it twice. On EOSAT-1, fault management acts only to make the spacecraft safe; returning to nominal operations is always a ground decision (Chapter 2 §2.9.4).
2. **One change at a time, each verified.** Loads are restored in the reverse of the order in which they were shed, one per step, with the telemetry checked before the next. Recovery from safe mode is authorised one restore step at a time (Chapter 4 §4.4.3).
3. **Watch for recurrence.** The first orbit after a recovery, and especially the first eclipse, is part of the recovery. The card's end state includes the monitoring period.

Recovery may also mean living with the failure. A spacecraft that has lost one of its four wheels flies on three (CTG-007); one that has lost a star tracker flies on the other (CTG-008); a battery with a failed cell flies with a smaller energy budget (CTG-013). The accepted degraded state becomes the new baseline for limits, plans and trends.

### 17.2.5 Close out

An anomaly is closed when its report is complete and every lesson has become a tracked change with an owner and a date (Table 17.3). The ticket, its life cycle and the review board are the subject of Chapter 11 §11.6; here close-out is treated as a step of the method in its own right rather than as paperwork after it.

**Table 17.3** — From anomaly lesson to tracked change.

| Lesson | Becomes | Owned by |
|---|---|---|
| A card was wrong, missing or unclear | A card revision, validated before release (Chapter 7 §7.5–7.6) | Operations |
| An on-board threshold or rule was wrong, or missing | A change to the monitoring or event-action configuration | Flight software and the failure analysis of the design |
| A limit, calibration or display was wrong | A database change (Chapter 6 §6.3) | Operations database owner |
| A role or authority was unclear | A change to the position table or the GO/NO-GO matrix (Chapter 4) | Flight Director |
| A design weakness was found | A requirement change or waiver, or a change for the next spacecraft | Project; the design team of the next mission |

### 17.2.6 Six principles

The method comes with a set of principles, each learnt by some mission the hard way.

- **Survive first.** In step 2 the only question is whether the spacecraft will still be there at the next contact.
- **Rule out the ground first.** It is cheaper to check, it needs no command, and a ground fault diagnosed as a spacecraft fault leads to commands the spacecraft did not need.
- **Never command what you cannot verify.** Every telecommand is followed by a telemetry check before the next.
- **Recovery requires a diagnosis.** Leave safe mode only when you know why you entered it.
- **One change at a time.** Otherwise the result cannot be read.
- **Respect the interlocks.** An on-board precondition that refuses a command is usually right. It is overridden only on the FD's authority, with the reason logged.

---

## 17.3 Fault management from the operator's view

*Concurrent Spacecraft Design* Chapter 18 §18.3 describes FDIR as the designer sees it: a hierarchy of detection and response, from a hardware watchdog to the ground. The operator sees the same hierarchy from the other end. At the console the question is "what has the spacecraft just done, why, and what does it expect me to do next?".

### 17.3.1 Four levels, seen from the ground

EOSAT-1's fault management works at four levels of increasing scope and decreasing speed (Chapter 2 §2.9.5). Table 17.4 shows what the operator sees of each.

**Table 17.4** — EOSAT-1's fault-management levels as the operator sees them.

| Level | Scope and speed | Example on EOSAT-1 | What the ground sees | What the ground does |
|---|---|---|---|---|
| 0 — Unit | Hardware, under a second | A power line trips on over-current in 50 ms | The line's trip flag and its state in power housekeeping; an event | Confirms the trip, leaves the line off, works CTG-012 |
| 1 — Subsystem | Subsystem software, seconds | A heater thermostat; the attitude subsystem's own transition from rate damping to Sun pointing | Mode and heater states change in housekeeping | Usually nothing: this is the design working |
| 2 — System | The computer's fault-management application, tens of seconds | On-board monitoring trips; an event-action rule fires; load shed; safe-mode entry | Monitoring reports, events, mode word, load-shed stage, FDIR alert level | Reads what fired, confirms it, works the linked card |
| 3 — Ground | The flight control team, minutes to hours | Every card in this book | — | Diagnoses, recovers, changes the rules if they were wrong |

*[Source: sim/configs/eosat1/manual/08_fdir.md §2.1 (levels and response times); simulation.yaml eps.overcurrent.trip_time_s (50 ms)]*

Two consequences follow. First, by the time the ground sees an alarm at level 2, the spacecraft has usually already acted, often during a gap in contact. Second, the ground's knowledge of what happened comes almost entirely from what the spacecraft chose to record and report. An autonomous action that leaves no trace in the events or the stored housekeeping cannot be diagnosed (*Concurrent Spacecraft Design* Chapter 18 §18.3.5).

### 17.3.2 On-board monitoring

The on-board monitoring service (service 12 of the Packet Utilisation Standard, PUS) checks parameters against limits on every processing cycle, between contacts as well as during them. EOSAT-1 carries 38 monitoring definitions. Most are absolute bands with a warning level and an alarm level: battery state of charge, bus voltage, battery temperature, wheel speeds, attitude error, star tracker status, gyro bias, payload and focal-plane temperatures, power-amplifier temperature, computer load, reboot count, memory errors, storage fill. The thruster shows how two levels on one parameter share the work. The iodine reservoir temperature has a warning band of −20 to 105 °C and an alarm limit of 110 °C, a few kelvin below the 113.7 °C at which iodine melts, and an event-action rule watches both and aborts the arc. The other propulsion monitors watch the iodine remaining (warning below 40 g), the specific-impulse estimate (below 900 s, the sign of low thrust) and the velocity change left (below 40 m/s, the disposal reserve). An iodine loss has no monitor of its own. The ground finds it by comparing the iodine trend with the firing log.

When a monitored parameter crosses a limit, the spacecraft sends a monitoring report and an event report. The ground's own limits on the same parameter may sit at the same value or deliberately ahead of it (Chapter 6 §6.6.2).

Two things about on-board monitoring matter at the console.

- **A monitor can drive an action.** An event-action rule can be armed by a monitor rather than by an event. Disabling a monitor, for a test or because it is noisy, therefore disables without notice any autonomy that hangs off it. On EOSAT-1 the rules for wheel over-speed, star tracker blinding, momentum saturation, the over-temperatures of the battery, computer, power amplifier and focal plane, repeated reboots, memory errors, computer overload, a full payload store, image checksum errors, and the arc aborts on attitude error and on a reservoir out of band all hang off monitors.
- **Persistence filters transients.** A definition can require the condition to persist for a number of checks before it reports. A parameter that crosses its limit for less than that will not trigger a response, which is why a short excursion seen on the ground may have no matching on-board event.

*[Source: sim/configs/eosat1/monitoring/s12_definitions.yaml (38 definitions; check types; propulsion: reservoir band and over-temperature on 0x0B04, iodine, specific impulse, velocity change); monitoring/s19_rules.yaml header (trigger kinds) and rules 8001–8002; manual/08_fdir.md §11]*

### 17.3.3 Event-action rules

The event-action service (PUS service 19) links an on-board condition, an event or a monitor violation, to one on-board function that the spacecraft executes with no operator in the loop. EOSAT-1 defines 30 rules, of which 29 are enabled at the book's baseline. Table 17.5 groups them by what they protect.

**Table 17.5** — EOSAT-1's event-action rules by purpose (configuration at the book's baseline).

| Protects | Trigger, in words | Autonomous action |
|---|---|---|
| Battery energy | State of charge critical (below 10 %) (three rules) | Payload line off; payload power mode off; focal-plane cooler off |
| Attitude | Momentum envelope saturated | Start a wheel desaturation |
| Attitude | Star tracker 1 or 2 blind | Switch to the other tracker |
| Attitude | Any wheel over-speed (four rules) | Disable that wheel |
| Attitude | Attitude error high | Safe mode — **rule disabled** at the baseline |
| Thermal | Focal-plane over-temperature | Payload line off; payload to standby |
| Thermal | Battery over-temperature | S-band power amplifier off |
| Thermal | Computer over-temperature | Computer to safe mode |
| Radio | Uplink lock lost and regained within 60 s | Raise transmitter power |
| Radio | No telecommand accepted for 24 h | Switch to the other transponder (and again every 24 h) |
| Radio | Power-amplifier over-temperature | Power amplifier off |
| Computer | Reboot; repeated reboots; memory errors; computer overload | Computer diagnostic report; switch to the redundant data bus; scrub memory; computer to safe mode |
| Payload data | Storage full; checksum errors | Payload line off, which stops imaging; an image-catalogue report so that the products can be verified |
| Propulsion | Attitude error or reservoir temperature out of limits during an arc; battery critical | Abort the arc |
| Propulsion | Reservoir over 110 °C | Reservoir heater off |
| Propulsion | Iodine loss detected | Set the propulsion inhibit |
| Propulsion | Safe-mode entry | Disarm propulsion |

*[Source: sim/configs/eosat1/monitoring/s19_rules.yaml (30 rules, enabled flags, triggers, action functions); subsystems/ttc.yaml (command-loss timer 24 h; uplink-dropout window 60 s)]*

A rule that reports "fired" is not proof that the intended action happened. A configuration error can route a rule to a function that does not match its description, and nothing on board will notice; the operator therefore confirms the effect in telemetry rather than in the event log.

Three operating rules come with them.

**Know which rules exist and which are enabled.** The single disabled rule is a good example. A large attitude error does not, by itself, put EOSAT-1 into safe mode through an event-action. The spacecraft's own threshold rules do command attitude safe mode if the error stays above 5° for 420 s, but only once the spacecraft has been declared in routine operations. A team that plans a pass on the assumption that "FDIR will catch it" must know which FDIR, and when.

**Do not fight the autonomy.** If an event-action rule has switched a unit off, switching it back on before the cause is understood invites the rule to fire again, or worse, defeats the protection. The instructor scenarios for EOSAT-1 make the point with an over-current trip: the right response is to leave the line off in that pass and investigate.

**Disable a rule only with the FD's approval, for a stated time.** The EOSAT-1 manual allows individual rules to be disabled for testing or commissioning, with explicit ground authorisation, and requires rules to stay enabled in routine operations except with formal approval and a risk assessment. Every disabled rule is logged with the time it is to be re-enabled and the person who will do it. End of life is the one phase in which some rules are disabled for good (Chapter 19).

### 17.3.4 EOSAT-1's escalation ladder

Fault management works as a ladder of thresholds: as a condition gets worse, the spacecraft's response gets broader. EOSAT-1's power ladder is the clearest example, because one physical quantity, the energy left in the battery, drives every rung. Table 17.6 lists the rungs in the order the spacecraft meets them as the battery discharges. EPS is the electrical power subsystem.

**Table 17.6** — EOSAT-1's power escalation ladder, in the order met as the battery discharges.

| Rung | Threshold | Approx. SoC equivalent | On-board response |
|---|---|---|---|
| 1 | Bus voltage 28.4 V | 46 % | Under-voltage flag; on-board warning; MCS yellow; payload line shed |
| 2 | Bus voltage 27.8 V | 40 % | Focal-plane cooler line shed |
| 3 | Bus voltage 27.7 V | 39 % | EPS safe mode; on-board alarm; MCS red |
| 4 | Bus voltage 27.2 V | 33 % | S-band transmitter line shed |
| 5 | SoC 30 % | 30 % | Load-shed stage 1: payload standby, cooler off, heater duty halved |
| 6 | Bus voltage 26.5 V | 26 % | Wheel line shed |
| 7 | Bus voltage 26.1 V | 22 % | Attitude safe mode (COARSE_SUN); propulsion line shed |
| 8 | SoC 20 % | 20 % | Payload powered off; stage 2: attitude to COARSE_SUN, heaters off |
| 9 | Bus voltage 25.9 V | 20 % | Under-voltage cascade: attitude safe mode, payload off, heaters to standby |
| 10 | SoC 15 % | 15 % | EPS safe mode (second trigger) |
| 11 | SoC 10 % | 10 % | SoC critical event: payload line off by event-action; stage 3, survival: payload, cooler and propulsion lines off, transmitter power minimal; computer, receiver, battery heater and attitude safe mode remain |

*[Source: simulation.yaml eps.bus_protection (28.4, 27.7, 26.1, 25.9 V), eps.load_shed.levels_v (28.4, 27.8, 27.2, 26.5, 26.1 V), eps.load_shed.soc_stage_thresholds_pct (30, 20, 10 %); subsystems/fdir.yaml (SoC 20 % and 15 % rules); fdir/fault_propagation.yaml (cascade at 25.9 V; stage contents); monitoring/s19_rules.yaml (SoC-critical rules). SoC equivalents are derived on the linear open-circuit curve 24.0–33.6 V (number log, Battery and bus); under load the bus sits lower than the open-circuit value, so the voltage rungs arrive earlier than the table suggests.]*

<!-- FIG: Vertical ladder diagram. Left axis: battery state of charge, 100 % at top to 0 % at bottom; right axis: the corresponding open-circuit bus voltage, 33.6 V to 24.0 V (linear). Eleven horizontal rungs at the positions of Table 17.6, each labelled with its threshold and on-board response, grouped by colour band: yellow band (rungs 1–2, "loads shed one by one"), orange band (rungs 3–7, "safe modes"), red band (rungs 8–11, "survival"). A dashed line at 28.9 V labelled "shed lines restored, one per tick, above here". A marker on rung 4 labelled "S-band goes quiet here; the UHF beacon does not". Source: Table 17.6. House style. -->

![Figure 17.2](figures/out/fig_b2_17_2_power_ladder.png)

**Figure 17.2** — EOSAT-1's power escalation ladder. Each rung broadens the response; the S-band transmitter is shed at about a third of charge, while the UHF beacon, on the non-switchable receiver line, keeps reporting.

Four features of the ladder matter to the operator.

- **The ground can act a rung ahead.** The under-voltage card CTG-001 checks the same per-line levels as the spacecraft, so the power console can shed the next load before the spacecraft does, at a moment of its own choosing.
- **Shedding only slows the fall.** The bus follows the battery. Only charge, which means Sun on the arrays, brings the voltage back up.
- **Restoration is partly automatic.** The spacecraft restores lines it shed on bus voltage, one at a time and in reverse order, once the bus recovers above 28.9 V. Loads switched off by a safe mode or by the power-subsystem mode are restored only by the ground.
- **The transmitter is on the ladder.** At rung 4 the S-band transmitter line is shed. From then on a pass can start silent with the radio healthy, because the spacecraft is protecting its battery. The UHF beacon is a separate transmitter on the receiver line, which cannot be switched off by a power-line command, so it keeps reporting battery voltage and state of charge. Section 17.8 builds a case on this.

*[Source: simulation.yaml eps.load_shed (auto_restore, restore_hysteresis_v 0.5 V above 28.4 V); subsystems/ttc.yaml beacon.eps_line (ttc_rx, non-switchable); telemetry/hk_structures.yaml (beacon report contents)]*

The other subsystems have their own ladders. Each of EOSAT-1's spacecraft-level threshold rules carries a level: level 1 acts on one unit (payload off, a heater, a wheel disabled); level 2 commands a safe mode of the power subsystem, the attitude subsystem or the computer; level 3 declares a spacecraft emergency, which on EOSAT-1 happens on more than four reboots or on loss of the internal data bus. The modelled fault cascades also escalate their recovery: a first-level response, then, if the fault persists, a second after 30 s and a third, final one after a further 60 s. For the radio, the sequence is reduce transmitter power, switch antenna, shut the transmitter down; for attitude, safe mode, attitude reset, emergency halt.

*[Source: subsystems/fdir.yaml (rule levels; reboot count > 4 and data-bus loss at level 3); fdir/fault_propagation.yaml recovery_escalation (three levels; delays 30 s and 60 s; recovery actions)]*

### 17.3.5 Say which number you mean

An operator meets several small integers that all sound like "level", and confusing them is one of the most persistent errors at the console:

- the **fault-management level** of Table 17.4 (0 unit to 3 ground), which says *who* acts;
- the **threshold-rule level** (1 unit action, 2 safe mode, 3 emergency), which says *how broad* the on-board response is;
- the **FDIR alert level** in EOSAT-1 housekeeping (0 nominal, 1 caution, 2 warning, 3 critical), which summarises *how bad* the spacecraft thinks things are;
- the **anomaly severity** of Table 17.1 (green to red), which is the ground's judgement of consequences.

On the loop, say the name with the number: "FDIR alert level two", "severity orange". A bare "level two" is an invitation to a misunderstanding at the worst moment.

*[Source: telemetry/parameters.yaml (FDIR alert level, 0–3); subsystems/fdir.yaml; manual/08_fdir.md §2.1]*

---

## 17.4 Contingency or emergency?

The test that separates a contingency from an emergency is the make-safe question asked with a clock: *if nothing more is done on this pass, will the spacecraft still be safe at the next?*

- If **yes**, it is a contingency. The team works at the pace of the severity, usually with a card whose first steps the on-board fault management has already partly executed.
- If **no**, it is an emergency. The FD takes direct control, the team works the emergency card in the current pass, and the severity goes to red.

Two times decide the answer. The **time to the next contact** is known from the pass plan; for EOSAT-1 it is usually about half an hour and never more than about 80 minutes with all five stations. The **time to damage** has to be estimated by the owning console: how long until the battery reaches its survival level, until a temperature reaches its red line, until the momentum saturates. If the time to damage is longer than the time to the next contact, with margin, the team can afford to diagnose first.

EOSAT-1's cards show the line in practice (Table 17.7).

**Table 17.7** — Contingency or emergency: paired examples on EOSAT-1.

| Situation | Contingency (CTG) | Emergency (EMG) |
|---|---|---|
| Power | Bus under-voltage that the spacecraft has caught and shed, with the battery charging in sunlight: CTG-001 | Battery still falling in sunlight after everything has been shed, or SoC below 10 %: EMG-002 |
| Communication | One silent pass, the beacon heard, or the ground at fault: CTG-019, CTG-003 | No telemetry for two or more pass windows: EMG-004 |
| Attitude | Attitude error above its limit, rates low: CTG-002 | Body rates above 2°/s on any axis (tumbling): EMG-005 |
| Computer | An unexpected reboot, the computer back in its boot loader: CTG-010, CTG-021 | The computer unresponsive or degraded so that a commanded reboot is needed: EMG-003 |
| Thermal | A zone over its yellow limit, trend understood: CTG-004 | A heater stuck on and a temperature rising out of control: EMG-006 |
| Several at once | — | Two or more emergency indicators together, or the spacecraft in its emergency mode: EMG-001 |

*[Source: procedure_index.yaml; emergency card triggers in procedures/emergency/*.md (EMG-002 SoC below 10 %; EMG-004 two pass windows; EMG-005 rates above 2°/s; EMG-001 two or more indicators)]*

**Escalation and de-escalation.** An anomaly can move between the two. A contingency becomes an emergency when the time-to-damage estimate drops below the time to the next contact, or when a second, unrelated anomaly arrives during the first. An emergency becomes a contingency once the spacecraft is stable, power-positive and commandable: the FD hands control back to the console leads, polls the room again and says so on the loop. The handback is as deliberate as the takeover, and it is logged.

**Bias towards safety when unsure.** If the team cannot say whether the spacecraft will survive to the next contact, it treats the anomaly as an emergency. An unnecessary safe-mode entry costs hours of recovery; a delayed one can cost the mission.

---

## 17.5 Ground segment or spacecraft?

Chapter 10 §10.5 gives the method for the case that matters most, the silent pass: check the station, find a second receiver, read the last telemetry received, and only then command the spacecraft, least intrusive first. This section adds the same discipline for the other anomalies a ground fault can imitate.

**The UHF beacon is an independent witness.** EOSAT-1 carries a second, physically separate transmitter: a UHF beacon on its own antenna and its own band, powered from the receiver line that no power-line command can open. Every 30 s it sends a short report with the battery voltage and state of charge, the computer's mode, its reboot count, the software image running, the active computer and the state of the S-band power amplifier. A university or amateur station can hear it (Chapter 10 §10.4.4). If the beacon is heard and the S-band is not, the fault is narrowed to the S-band chain, on the ground or on board, in one step. If the beacon is not heard either, the finding is far more serious. In the boot loader the beacon is the only downlink there is, which is why a beacon pattern with the boot-loader image is the first indicator of an unexpected reboot.

*[Source: subsystems/ttc.yaml beacon (separate radio; ttc_rx line; HK report only); telemetry/hk_structures.yaml (beacon report every 30 s: battery voltage, SoC, computer mode, reboot count, software image, active computer, power-amplifier state)]*

**The database is part of the ground.** A wrong calibration curve or a wrong limit makes a healthy parameter look out of limits; a wrong command definition makes a correct command fail. Chapter 6 §6.3.4 treats database errors as operational hazards. Before a telemetry anomaly is declared a spacecraft fault, the raw value is checked against the calibration and the limit against its source.

**The operations team is part of the ground.** The last commands sent, and the last procedure revisions, are reviewed before anything else is assumed. The four real cases of §17.9 include one in which the spacecraft was healthy and the ground's own software was wrong, and one in which a value uploaded by the ground made the spacecraft's autonomy act against it.

Table 17.8 lists discriminators for anomalies other than the silent pass.

**Table 17.8** — Discriminating a ground fault from a spacecraft fault, for anomalies other than a silent pass.

| Observation | Points to the ground | Points to the spacecraft |
|---|---|---|
| A telemetry value out of limits | The raw value is plausible but the calibration or limit was recently changed; related parameters are normal; the value is stale or flagged invalid | The value is confirmed in raw telemetry and agrees with related parameters and with the beacon |
| A command not executed | No acceptance report at all, and the uplink was not radiated, or was on the wrong frequency or the wrong encoding | Refused with a failure code at acceptance or execution; the code names the reason (CTG-030) |
| A command executed, wrong result | The command definition or argument encoding in the database differs from the on-board software | The on-board state or an interlock differs from what the procedure assumed |
| Housekeeping from one subsystem stops | Display or processing filter; a report not enabled after a reboot | Internal data bus or unit failure (CTG-017) |
| Orbit or pass predictions disagree with observed acquisition | Stale or wrong orbit product | Unplanned velocity change: thruster leak, unplanned firing |

*[Source: procedures/contingency/tc_rejection.md (failure codes and stages); procedures/contingency/bus_failure_switchover.md; Chapter 6 §6.3; Chapter 10 §10.5]*

---

## 17.6 Cascading failures

A **cascade** is a sequence in which one fault causes others, directly or through the spacecraft's own responses. Cascades are the hardest anomalies to diagnose, because the symptoms the team sees first are the last links of the chain, and because the spacecraft's autonomy, designed to contain one failure, can carry its effects into another subsystem.

EOSAT-1's configuration models its cascades explicitly. A bus under-voltage below 25.9 V sends the attitude subsystem to safe mode, the payload off and the non-essential heaters to standby. An over-current trip on the attitude power line sends the attitude subsystem to safe mode and stops imaging. A double wheel failure sends the attitude subsystem to safe mode and powers off the payload. A battery over-temperature reduces the charge rate, switches off the heaters and reduces the payload duty. A loss of the internal data bus sends attitude and power to safe mode and puts the payload off and the radio in standby. Each link is a reasonable design decision; together they mean that one primary fault can produce alarms in four subsystems within seconds.

*[Source: sim/configs/eosat1/fdir/fault_propagation.yaml (fault cascades, actions and delays)]*

The cascades also illustrate a lesson that every operations team learns sooner or later: an autonomous response can make a fault worse. Consider a double-wheel-failure response that switches off the whole wheel power line. If that line also feeds the magnetorquers and the attitude sensors, the response turns a recoverable wheel problem into a dark, tumbling spacecraft, and it cannot be undone, because the fault cannot clear with the sensors unpowered. EOSAT-1's double-wheel cascade therefore powers off the payload and leaves the line alone. The operator's counterpart is to ask, of every autonomous action reported, whether it can be reversed by command, and to treat one that cannot as a finding in its own right.

**Working a cascade.** Three practices help.

1. **Find the first event, which may not be the first alarm.** Sort every event by its on-board time rather than by its arrival on the ground; stored telemetry from a gap arrives after real-time telemetry from the pass.
2. **Expect the response to be part of the chain.** A safe-mode entry, a load shed or a unit switch-over changes the spacecraft's state and produces its own alarms. Mark each autonomous action on the timeline and ask what it caused.
3. **Look for the second fault in the transition.** A fault that occurs during a reconfiguration, such as a safe-mode entry or a unit switch-over, can leave the spacecraft in a state nobody designed. ESA named exactly this among the possible scenarios for the loss of Envisat in 2012: a short circuit that triggered safe mode, with a second anomaly during the transition leaving the spacecraft in an unknown state.

*[Source: ESA, "ESA declares end of mission for Envisat", press release 15-2012, 9 May 2012]*

<!-- FIG: Timeline of the illustrative cascade of §17.8.1, on one horizontal time axis (hours, not to scale) with three tracks. Track 1 "Cause": solar string open (t0), unnoticed in a gap. Track 2 "Spacecraft response": SoC falling across two eclipses; payload shed at 28.4 V; cooler shed at 27.8 V; EPS safe mode at 27.7 V; S-band transmitter line shed at 27.2 V; beacon continues (drawn as a dotted line through to the end). Track 3 "What the ground sees": AOS at the next station with no S-band carrier; CTG-019 started; beacon heard by a second station with SoC 32 % and boot image normal; FD reclassifies as a power contingency; CTG-024 / CTG-001 path. Arrows from each Track-2 event to the Track-3 symptom it causes. Values from Table 17.6. House style. -->

![Figure 17.3](figures/out/fig_b2_17_3_cascade.png)

**Figure 17.3** — An illustrative EOSAT-1 cascade: a power fault in a contact gap appears on the ground as a silent pass. The first alarm the team sees is the last link of the chain.

---

## 17.7 Deciding under pressure

Anomalies arrive at bad times: in the last two minutes of a pass, in the middle of the night, during a manoeuvre. Under that pressure, people make predictable mistakes. Aviation has studied them for decades, and the operations room borrows its answers: the crew resource management (CRM) practices of the United States Federal Aviation Administration's advisory circular AC 120-51E cover communication and decision behaviour, team building, and workload management and situation awareness (Chapter 5 §5.7 introduces them for the voice loop).

*[Source: FAA, Advisory Circular AC 120-51E, *Crew Resource Management Training*, 22 January 2004, ¶12 and Appendix 1]*

### 17.7.1 Four traps

- **Acting to be doing something.** The loss-of-signal clock pushes the team to send *something* before the pass ends. A command sent without a hypothesis to test is a guess, and a guess changes the state the next pass starts from.
- **Seeing what you expect.** Once a hypothesis is named, evidence that fits it is noticed and evidence against it is explained away. The FD protects against this by asking, for the leading hypothesis, "what would we expect to see if this were wrong?".
- **Pressing on with the plan.** A pass planned for a downlink or a manoeuvre tends to continue after the first sign of trouble, because stopping costs something visible and continuing costs something that is not yet visible.
- **Staying quiet.** A junior operator who notices something odd and assumes someone more senior has already seen it is the most common silent failure in any team. AC 120-51E asks crew members to speak up and to state their information with appropriate persistence; in a control room, that is the anomaly call-out of Chapter 5 §5.6, made even when the caller is not sure.

### 17.7.2 Practices that counter them

**The FD slows the room down.** The FD's hardest job in an anomaly is to resist the pressure to fix things quickly and keep the team in the order of the method. "Hold" is a decision, and often the best one available.

**One voice, one action at a time.** The FD gives or withholds the GO for each commanded step; the card lead executes; everyone else monitors and reports. Two consoles commanding in parallel during an anomaly produce exactly the uninterpretable result that §17.2.3 warns against.

**Decide explicitly between recover now, defer and escalate.** Recover now if the cause is understood, the response is carded, the spacecraft is stable and there is time to verify the result before loss of signal. Defer if the spacecraft is stable and the recovery is better done with analysis, the right people or a better pass; there is no prize for fixing in this pass something that will keep until the next. Escalate, to safe mode or to an emergency card, when the spacecraft is not stable, the cause is not understood and time is short.

**Prefer the reversible action.** Hold and observe before commanding; request telemetry before reconfiguring; never send a command whose effect cannot be undone while the cause is unknown.

**Use the formal channel.** A concern raised by e-mail or in a corridor is a concern that can be lost. Every anomaly, including one that is only suspected, goes into the log and the anomaly tracking system. The loss of Mars Climate Orbiter (§17.9.4) is the standard example.

**Watch for fatigue.** A team that has worked an anomaly through a night shift makes worse decisions in the morning than a rested team. The FD hands over (Chapter 5 §5.8) before fatigue decides for the team, and staffing for a long anomaly is planned like staffing for a phase (Chapter 4 §4.5.3).

---

## 17.8 Three illustrative cases on EOSAT-1

The three cases below are illustrative: they are built from EOSAT-1's configuration and its cards rather than from flight records. Each follows the five steps.

### 17.8.1 The silent pass that was a power problem

**Detect.** At acquisition over Svalbard there is no S-band carrier. The ground segment engineer reports the station healthy and tracking on a fresh prediction. The telemetry, tracking and command (TT&C) console starts the no-telemetry card, CTG-019, whose first steps confirm the ground before anything is sent to the spacecraft. The FD calls the severity yellow.

**Make safe.** The ground is clean, so the TT&C console asks the network for the UHF beacon. A volunteer station heard it twenty minutes earlier and a second university station hears it now: the computer is running its application software, the reboot count is unchanged, the S-band power amplifier is reported on, and the battery is at 32 % state of charge. That is below rung 4 of Table 17.6: the spacecraft has shed its own S-band transmitter line. The FD reclassifies the anomaly as a power contingency at orange and stops the radio walk of CTG-019: there is no point commanding the radio chain of a spacecraft that has switched its transmitter off on purpose. The spacecraft is in the sunlit part of its orbit and the beacon shows the state of charge rising slowly. The FD judges that the spacecraft will be safe at the next contact, so the anomaly stays a contingency, and the power console prepares CTG-001.

**Diagnose.** Once the bus recovers above 28.9 V the spacecraft restores the transmitter line itself, and at the next pass the S-band carrier returns with the stored housekeeping from the gap. The timeline shows the array current on one wing falling to about half its predicted value at an eclipse exit three orbits earlier, followed by two eclipses of deeper discharge than usual and the loads shed one by one. The first event was the loss of a solar string, and the silent pass was its fourth consequence.

**Recover.** The power console works the solar-array degradation card, CTG-009, and the energy budget is recomputed for the reduced array. The imaging plan is cut to what the new budget sustains. Loads are restored in reverse shed order, one per pass, each confirmed over a full eclipse.

**Close out.** The anomaly report records the root cause and two lessons. The beacon had shown a falling state of charge for an hour before the silent pass, but no one was monitoring it between contacts: an alarm on the beacon's battery reading is added to the network service. And CTG-019, which already reads the beacon's power-amplifier state, gains a check of the beacon's battery reading before the radio chain is walked.

### 17.8.2 A star tracker goes blind during imaging

**Detect.** During a fine-pointing imaging pass, the attitude console sees star tracker 1 change from tracking to blind, the attitude error start to climb and the estimator begin to reject measurements. An on-board event reports the tracker blind.

**Make safe.** Systems reports that the event-action rule has already switched to star tracker 2. The attitude console confirms the second tracker tracking and the attitude error settling. The FD stops the capture in progress, because the images taken during the transition will not meet the pointing requirement, and holds the next capture. The spacecraft is stable; severity yellow.

**Diagnose.** The orbit geometry shows that tracker 1's field of view passed close to the Sun at the moment it went blind. A blinded tracker recovers when the Sun leaves its field; a failed tracker does not. The attitude console watches tracker 1 come back to tracking a few minutes later.

**Recover.** The team stays on tracker 2 for the rest of the day and plans the next imaging attitudes with a Sun-exclusion check for tracker 1. The star tracker card, CTG-008, is closed at its first branch; its fallback to Sun pointing, used only if both trackers are lost, was not needed.

**Close out.** The planning tool's attitude check gains a Sun-exclusion constraint for each tracker; the card did not change. The case shows the most common anomaly outcome: the spacecraft handled it, the team confirmed it and changed a plan.

### 17.8.3 An unexpected reboot

**Detect.** In the middle of a pass all S-band telemetry stops. About fifteen seconds later the UHF beacon is heard with the boot-loader image running, the reboot count one higher and the reboot cause recorded as the watchdog. Systems calls it out; the FD calls the severity orange.

**Make safe.** In the boot loader the spacecraft has no payload, no schedule and no attitude control beyond what its boot sequence provides; its only downlink is the beacon. The team does not command while the computer is still starting. Systems works the watchdog recovery card, CTG-010: confirm the boot loader is stable, then boot the application software and confirm it is running.

**Diagnose.** The application boots normally, and the team checks what a boot changes. The application starts with only the power and beacon housekeeping reports enabled, so every other report must be re-enabled by command; a team that waits for attitude or thermal housekeeping without re-enabling it is looking at a forgotten step rather than a new fault. The time is re-synchronised, the rate tier reselected, and the on-board event log is dumped. It shows a computer load near its limit in the minutes before the reset, during a large stored-telemetry dump overlapping an imaging sequence.

**Recover.** Housekeeping, time and rate are restored step by step. The planning rules are changed so that large dumps and imaging do not overlap. The reboot counter is not cleared until the review board has seen the event.

**Close out.** The lesson goes to the planning rules and to the watchdog card, which gains an explicit list of what a boot resets. If the reboots had repeated, the escalation would have gone through the boot-loader recovery card, CTG-021, to the switch to the redundant computer, CTG-011; on EOSAT-1, more than four reboots make the spacecraft declare an emergency on its own.

*[Source for §17.8: Table 17.6; subsystems/ttc.yaml and telemetry/hk_structures.yaml (beacon); simulation.yaml default_enabled_sids (power and beacon reports at boot); subsystems/fdir.yaml (reboot count > 4); instructor cue cards in design/docs/course/instructor_book.md Ch 18 (first indicators for star tracker blinding and watchdog reset), retold. The events and values in the narratives are invented.]*

---

## 17.9 Four cases from public reports

### 17.9.1 Hubble Space Telescope, 2021: methodical diagnosis

On 13 June 2021 the payload computer of the Hubble Space Telescope halted, and the spacecraft's main computer, no longer receiving its keep-alive signal, put the science instruments into a safe configuration. Science stopped. Over the following month the team worked through the candidate causes one at a time, least risky first: a restart of the payload computer; a switch to a backup memory module, on the suspicion of a degrading memory; tests of other modules of the computer, including the first in-flight power-on of the backup payload computer, which showed the same errors; then other units in the chain. By 14 July the team concluded that the likely cause was a power control unit whose regulator was out of range or whose protection circuit had degraded and stuck. Ground commands could not reset it, so the team switched to the backup side of the whole science instrument command and data handling unit. The switch procedure had first been tested over several days and reviewed formally before it was flown on 15 July. The instruments were back in operation on 17 July.

**For operations:** the spacecraft made itself safe, which gave the team a month to diagnose without risk; the hypotheses were tested in order of increasing risk; the irreversible step was rehearsed and reviewed before it was flown.

*[Source: NASA, "NASA Returns Hubble Space Telescope to Science Operations", 19 July 2021]*

### 17.9.2 Hitomi, 2016: an unverified upload and an autonomy that acted on it

JAXA's X-ray observatory Hitomi was lost on 26 March 2016. *Concurrent Spacecraft Design* Chapter 15 §15.4.7 tells the story from the design side; JAXA's investigation also found operational causes. After an attitude manoeuvre completed out of ground contact, the attitude estimator carried a large error in its gyro bias, and star tracker data that would have corrected it were rejected because they disagreed with the estimate. The spacecraft began to rotate while its controller believed it was still. Telemetry from two passes showed low power, no Sun presence and an abnormal temperature distribution, but the anomaly was not recognised. When the wheel momentum reached its limit, the controller switched to a thruster-based safe hold, and the thrusters fired in unintended directions because their control parameters were wrong. The rotation accelerated, and parts of the spacecraft separated.

The parameters had been changed a month earlier, after a boom deployment changed the mass properties. The change was not in the pre-launch operational documents; the values were generated with a development tool by a contractor's operator, who omitted a sign conversion; they were uploaded without being checked on the simulator, and the agency made no final readiness check before ordering the operation. JAXA's interim report also cites unreported star tracker anomalies, manoeuvres performed at the end of visibility with no telemetry confirmation, and an underestimation of risk in the early phase.

**For operations:** a value sent to the spacecraft is under configuration control like a procedure (Chapter 7 §7.6); telemetry that shows low power and no Sun is an anomaly whether or not an alarm rings; and the autonomy that is meant to save the spacecraft acts on whatever the ground has given it.

*[Source: JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, 24 May 2016]*

### 17.9.3 STEREO-B, 2014–2016: losing contact during a planned test

On 1 October 2014 NASA lost contact with STEREO Behind, one of two solar observatories, during a planned test of the safe mode it would use during solar conjunction. One step of the test was to let the spacecraft's hard command-loss timer, which resets the spacecraft after three days without commands, expire. The reset happened as expected. The few packets recovered afterwards showed the inertial measurement unit powered on, meaning the star tracker had not locked in time, and one laser gyro giving bad data: two attitude-control failures at once. The team broadcast commands to bring the star tracker back, reactivate the transmitter and disable the failed unit, without success. Recovery attempts continued for months. On 21 August 2016, during a monthly recovery operation, the Deep Space Network locked onto STEREO-B's carrier; the team then powered down the transmitter's high voltage to save the battery while it assessed the spacecraft.

**For operations:** a planned test of a recovery mechanism is itself a risky activity and needs its own contingency plan; a loss of contact need not end a mission, and a long, patient listening campaign is part of the emergency response (EMG-004 has one); a spacecraft's command-loss timer is a recovery tool that the ground should know as well as its own procedures. EOSAT-1's equivalent switches transponder after 24 hours without an accepted telecommand.

*[Source: STEREO Science Center, "Loss of Contact with STEREO Behind" (status page, revised 25 October 2016); NASA, "NASA Establishes Contact With STEREO Mission", 22 August 2016; subsystems/ttc.yaml cmd_loss_switch_timeout_s]*

### 17.9.4 Mars Climate Orbiter, 1999: a ground fault and a concern that was not escalated

Mars Climate Orbiter was lost at Mars orbit insertion on 23 September 1999. NASA's Mishap Investigation Board found the root cause on the ground: a ground software file used to model the small velocity changes from momentum desaturations gave its output in English units instead of the metric units required, so the trajectory effect of each desaturation was underestimated by a factor of 4.45. The spacecraft's own software was correct. The board found that working-level staff had noticed discrepancies between navigation solutions during cruise, but that the navigation team's concerns were not communicated effectively to operations and project management: they were raised by e-mail rather than through the project's formal problem-reporting process, and some team members did not understand what that process was for. A contingency trajectory correction was discussed shortly before orbit insertion but not performed; its analysis, procedures and go/no-go criteria had not been prepared.

**For operations:** the ground segment, including its software, is the first suspect; a concern that is not in the formal anomaly system does not exist for the people who decide; and a contingency that has no prepared procedure and no decision criteria is not an option on the day.

*[Source: NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 10 November 1999]*

---

## Summary

| Topic | Key takeaway |
|---|---|
| Anomaly | Any departure from expected behaviour, of the spacecraft, the ground segment or the operations team; most are not failures |
| Contingency and emergency | Defined by time: will the spacecraft be safe at the next contact if nothing more is done? If not, the FD takes direct control |
| Severity | Green, yellow, orange, red, as in *Concurrent Spacecraft Design*; about consequences, declared by the FD |
| Method | Detect, make safe, diagnose, recover, close out; safe before the cause is known, recovered only after |
| Fault management | Four levels; by the time the ground sees an alarm the spacecraft has usually acted. EOSAT-1: 38 monitors, 30 event-action rules (29 enabled), a power ladder of 11 rungs, threshold rules at three levels, a 24 h command-loss switch |
| Levels | Fault-management level, rule level, FDIR alert level and anomaly severity are different numbers: say which |
| Ground or spacecraft | Rule out the ground first; EOSAT-1's UHF beacon is an independent witness; the database and the team's own commands are part of the ground |
| Cascades | Find the first event, which may come before the first alarm; the spacecraft's own responses are links of the chain; look for a second fault in the transition |
| Under pressure | Hold is a decision; one action at a time; recover now, defer or escalate explicitly; prefer the reversible; use the formal channel |
| Cases | Hubble (diagnose safely, test before switching), Hitomi (unverified upload, ignored indications), STEREO-B (risky test, patient recovery), Mars Climate Orbiter (ground fault, concern not escalated) |

---

## Problems

1. **Method.** EOSAT-1's battery temperature rises 4 °C above its trend over two orbits while still inside its yellow limit. Work through the five steps of Table 17.2 and write the output of each step as it would appear in the operations log. Which severity do you assign, and why?

2. **What did the spacecraft do?** A pass starts with the following on the event list: bus under-voltage warning; payload line switched off; focal-plane cooler line switched off; EPS safe-mode entry. List what the on-board fault management has done, which rungs of Table 17.6 it has passed, and the first three things the power console should check before sending any command.

3. **Time budget.** With all loads shed except the computer (6 W), the receiver (1.5 W), the attitude subsystem in COARSE_SUN (4 W) and the battery heater (8 W, on thermostat, assume a 50 % duty), estimate how long EOSAT-1's 100 Wh battery can carry the spacecraft from 25 % state of charge to 10 % with no input from the arrays. Compare your answer with the longest gap between contacts. Is this a contingency or an emergency?

4. **Contingency or emergency.** For each of the following, decide which it is and name the card: (a) one wheel's speed oscillating by ±600 rpm, attitude error within limits; (b) body rates of 3°/s on two axes after a safe-mode entry; (c) no telemetry at one station, beacon heard by another; (d) state of charge 8 % and falling in sunlight. Justify each answer with the two times of §17.4.

5. **Disabled monitor.** During commissioning a team disables the on-board monitor on star tracker 1's status because it trips during a calibration. Using Table 17.5, state which autonomous response is lost while the monitor is disabled, what the team must do to cover the gap, and what the log entry must contain.

6. **Ground or spacecraft.** The bus voltage displayed in the MCS drops by 2.1 V from one sample to the next and stays there, while the battery voltage, the battery current and the beacon's battery reading are unchanged. List the hypotheses on the ground side and on the spacecraft side, the evidence for each, and the order in which you would test them.

7. **Cascade.** Using the fault cascades of §17.6, write the chain of events that follows an over-current trip on EOSAT-1's attitude power line during an imaging pass, with the alarms the team would see in the order they arrive. Which alarm is the first event?

8. **Say which number.** An operator reports "level two" on the loop after an on-board event. Write four different meanings this could have on EOSAT-1, and rewrite the call-out so that it cannot be misunderstood.

9. **Hitomi.** Read the JAXA interim report (reference 4). List three operational findings and, for each, the practice of this chapter or of Chapter 7 that would have caught it.

10. **Mars Climate Orbiter.** The navigation team's concerns travelled by e-mail. Design the minimum anomaly-reporting rule for a three-person CubeSat team that would have forced the concern into a decision. What must the rule say about who decides and by when?

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.8.2.3 and Annex H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016, services 5, 12 and 19. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
3. NASA, "NASA Returns Hubble Space Telescope to Science Operations", NASA Science, 19 July 2021. [https://science.nasa.gov/missions/hubble/nasa-returns-hubble-space-telescope-to-science-operations/](https://science.nasa.gov/missions/hubble/nasa-returns-hubble-space-telescope-to-science-operations/)
4. JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, Japan Aerospace Exploration Agency, 24 May 2016 (interim report). [https://global.jaxa.jp/projects/sat/astro_h/files/topics_20160524.pdf](https://global.jaxa.jp/projects/sat/astro_h/files/topics_20160524.pdf)
5. STEREO Science Center, "Loss of Contact with STEREO Behind", NASA Goddard Space Flight Center, status page revised 25 October 2016. [https://stereo-ssc.nascom.nasa.gov/behind_status_orig.shtml](https://stereo-ssc.nascom.nasa.gov/behind_status_orig.shtml)
6. NASA, "NASA Establishes Contact With STEREO Mission", NASA Goddard Space Flight Center, 22 August 2016. [https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission](https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission)
7. NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 10 November 1999. US government work. [https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf](https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf)
8. ESA, "ESA declares end of mission for Envisat", press release N° 15-2012, 9 May 2012. [https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat](https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat)
9. Federal Aviation Administration, *Crew Resource Management Training* (Advisory Circular AC 120-51E), FAA, 22 January 2004. US government work. [https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/22879](https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/22879)
10. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 15 and 18.
