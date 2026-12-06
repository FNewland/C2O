# Chapter 18 — Contingency Cards

> **Recommended background.** Chapter 7 §7.7 (the operations reference card and how to read it) and the card-reading key in the front matter; Chapter 17 (the anomaly method, the escalation ladder and the line between contingency and emergency). The emergency cards are in Chapter 19; the alarm-to-card links of the mission control system are in Chapter 6 §6.7.7.

This chapter prints EOSAT-1's contingency set: the thirty contingency (CTG) cards, of which twenty-seven are active and three are retired pointers. Each card is the planned response to a known anomaly that leaves time to confirm and diagnose before acting. The chapter first explains how the set is organised and how a team uses a contingency card in practice, then prints the cards grouped by subsystem, each group introduced by a short note on what its cards have in common and how they lead into one another. The most important cards are printed as two-page spreads; the rest are half-page quick cards that outline the response.

## Learning objectives

By the end of this chapter, you will be able to:

1. Locate the contingency card for a given symptom, using the subsystem grouping, the trigger boxes and the alarm-to-card link
2. Explain why a contingency card begins by checking what the on-board fault management has already done
3. Follow a chain of contingency cards from a first card to its recovery or escalation card
4. Decide when a quick card is enough and when the full card is needed
5. Identify, for each subsystem group, the condition that turns its contingency into an emergency

---

## 18.1 How the contingency set is organised

### 18.1.1 Numbers and groups

The card numbers follow the order in which the simulator procedures were written rather than the subsystem they belong to: the power cards are CTG-001, CTG-005, CTG-009, CTG-012, CTG-013, CTG-023 and CTG-024. The numbers are kept, because the course slides, the videos and the simulator all use them, but the book prints the cards grouped by subsystem, in the order an operator is likely to look for them. Table 18.1 is the index.

**Table 18.1** — EOSAT-1's contingency cards by subsystem group, with lead console, printed format and the other cards each one sends the operator to. Console call-signs as on the cards: EPS/TCS (Power & Thermal: electrical power and thermal control subsystems), FDYN (Flight Dynamics, the attitude console), TT&C, SYS (FDIR / Systems), PAY (Payload Operations), PROP (Propulsion).

| Group (section) | Card | Title | Lead | Format | Sends you to |
|---|---|---|---|---|---|
| Power and thermal (§18.3) | CTG-001 | Under-Voltage Load Shed | EPS/TCS | Spread | — |
| | CTG-005 | EPS Safe Mode | EPS/TCS | Spread | CTG-009, EMG-002 |
| | CTG-009 | Solar Array Degradation | EPS/TCS | Spread | CTG-002, CTG-005 |
| | CTG-004 | Thermal Exceedance | EPS/TCS | Quick | CTG-002, CTG-023, EMG-001, EMG-006 |
| | CTG-012 | Overcurrent Response | EPS/TCS | Quick | — |
| | CTG-013 | Battery Cell Failure | EPS/TCS | Quick | CTG-001, EMG-006 |
| | CTG-023 | Progressive Load Shed | EPS/TCS | Quick | CTG-001, CTG-009 |
| | CTG-024 | Solar Panel Loss Response | EPS/TCS | Quick | CTG-001, CTG-002, CTG-023 |
| Attitude (§18.4) | CTG-002 | AOCS Anomaly Recovery | FDYN | Spread | CTG-005, CTG-007, EMG-001 |
| | CTG-007 | Reaction Wheel Anomaly | FDYN | Spread | CTG-002, EMG-005 |
| | CTG-008 | Star Tracker Failure | FDYN | Spread | CTG-002 |
| | CTG-027 | GPS Time Synchronisation and AOCS Recovery | FDYN | Spread | EMG-005 |
| | CTG-025 | AOCS Sensor Loss Recovery | FDYN | Quick | CTG-002, CTG-008 |
| | CTG-029 | Gyro Failure Recovery | FDYN | Quick | CTG-002, CTG-008, EMG-005 |
| Communications (§18.5) | CTG-019 | No Telemetry at Pass Start | TT&C | Spread | CTG-010, CTG-011, EMG-004 |
| | CTG-003 | TTC Link Loss Recovery | TT&C | Spread | CTG-010, EMG-004 |
| | CTG-014 | BER Anomaly | TT&C | Quick | CTG-003 |
| | CTG-020 | Ground Station Antenna Failure | TT&C | Quick | CTG-003, CTG-019 |
| Data handling (§18.6) | CTG-010 | OBDH Watchdog Recovery | SYS | Spread | CTG-002, CTG-021, EMG-003 |
| | CTG-021 | OBC Bootloader Recovery | SYS | Spread | CTG-002, EMG-003 |
| | CTG-011 | OBC Redundancy Switchover | SYS | Spread | CTG-017, CTG-021 |
| | CTG-016 | Memory Segment Failure | PAY | Quick | — |
| | CTG-017 | Bus Failure Switchover | SYS | Quick | CTG-011 |
| | CTG-030 | Telecommand Rejection and Verification Failure | SYS | Quick | CTG-003, CTG-019, CTG-021, CTG-028, CTG-029, EMG-003 |
| Payload and propulsion (§18.7) | CTG-006 | Payload Anomaly | PAY | Quick | CTG-004, CTG-005 |
| | CTG-015 | Corrupted Image Recovery | PAY | Quick | CTG-016 |
| | CTG-028 | Propulsion Anomaly | PROP | Quick | CTG-004, CTG-006, EMG-001 |
| Retired pointers (§18.8) | CTG-018 | Boot Loader Recovery (retired) | SYS | Pointer | CTG-021 |
| | CTG-022 | CAN Bus Failure Isolation (retired; merged into CTG-017) | SYS | Pointer | CTG-017 |
| | CTG-026 | AOCS Actuator Stuck Recovery (retired; merged into CTG-007) | FDYN | Pointer | CTG-007 |

*[Source: procedure_index.yaml (IDs, titles); cards/CTG-*.yaml (lead, format); cross-references extracted from the simulator procedure files at the book's baseline; retired cards as in §18.8. Call-signs as in Chapter 4 Table 4.2a.]*

### 18.1.2 Spreads and quick cards

A two-page spread costs two pages, and often a blank page before it, because a spread always opens on a left-hand page. The book prints twelve contingency cards as spreads and the rest as quick cards. The twelve were chosen by how often other cards send the operator to them, plus three that the course decks and videos walk through step by step: CTG-001, CTG-003 and CTG-019.

A quick card is an outline in its own right rather than a cut-down procedure. It gives the trigger, the make-safe action, what to diagnose, how to recover and the end state, in half a page. It is enough for a trained controller to recognise the situation, make the spacecraft safe and call the right people. The quick card is complete as printed; the full step-by-step procedure behind each one is held in the simulator's procedure set, and a team that has time works from it. A team that has two minutes before loss of signal works from the quick card.

*[Source: ECSS-E-ST-70C, clause 5.3.2 (operations procedures and the conditions of their execution)]*

### 18.1.3 Triggers and severities

Every contingency card opens with a **trigger** box: the observations, any one of which means the card applies. Good triggers describe the problem as the operator first sees it rather than the fault as the designer describes it. "Wheel 2 speed pinned at zero while its current stays high" is a trigger; "wheel 2 bearing seizure" is a diagnosis. The instructor cue cards of the ORBIT NORTH course record the first indicator of each injected failure, and they are the best source for triggers that match what a console actually shows.

Each card also carries a **severity** in words. The severity on a card is the starting value; the Flight Director (FD) sets the actual severity of each anomaly when it is declared (Chapter 17 Table 17.1).

---

## 18.2 Using a contingency card

Chapter 7 §7.7 explains how a card is laid out. This section adds how a contingency card is used under pressure.

**Entering the card.** The alarm, the anomaly call-out and the mission control system's link usually point to a card within seconds (Chapter 6 §6.7.7). The lead reads the trigger box aloud on the loop and confirms that at least one trigger is met. If none is, the card does not apply, however close it looks; the team works the anomaly method without a card (Chapter 17 §17.2) and the FD decides whether a nearby card can be borrowed for its make-safe steps.

**Read the abort box before step 1.** The ABORT and HOLD conditions apply at every step. On a contingency card they usually name the emergency card that takes over if the situation worsens. The abort box is the card's form of the watchdog part of a procedure in the ECSS procedure language (Chapter 7 §7.2.1).

*[Source: ECSS-E-ST-70-32C, clause 5.1 and Annex A (procedure structure: preconditions, main body, watchdog, confirmation)]*

**The first steps check what the spacecraft did.** Almost every EOSAT-1 contingency card starts by reading the on-board state: which lines are shed, which rule fired, which mode the attitude subsystem is in. The ground then completes, confirms or undoes the on-board response without repeating it.

**Branches are decisions on telemetry.** A branch row names the parameter and the value that decide the path. The under-voltage card, CTG-001, is the clearest example: its whole structure is a ladder of branch rows on one parameter, the bus voltage, at the same levels the spacecraft sheds at (Chapter 17 Table 17.6).

**The next card is the recovery or the escalation.** Contingency cards end in one of three ways: the spacecraft is back to nominal and the next card is a routine one; the spacecraft is in an accepted degraded state and the next card is the one that restores the rest later; or the situation has worsened and the next card is an emergency card. Table 18.1 shows which cards each card can send you to. Figure 18.1 draws the main chains.

<!-- FIG: Directed graph of the contingency set. Nodes are cards, grouped in five coloured clusters (Power and thermal; Attitude; Communications; Data handling; Payload and propulsion); spread cards drawn as larger boxes, quick cards smaller, the three retired pointers (CTG-018, CTG-022, CTG-026) dashed with arrows to CTG-021, CTG-017 and CTG-007. Edges from Table 18.1 ("sends you to"). The six EMG cards drawn as octagons along the right edge, with every edge into them highlighted. Three chains emphasised with thicker edges: CTG-020 → CTG-003 → EMG-004; CTG-010 → CTG-021 → EMG-003; CTG-002 → CTG-007 → EMG-005. Source: Table 18.1. House style. -->

![Figure 18.1](figures/out/fig_b2_18_1_contingency_graph.png)

**Figure 18.1** — The contingency set as a graph. Each arrow is a reference from one card to another; the arrows that leave the set end at the emergency cards of Chapter 19.

**Leaving the card.** The end state is signed off by the lead and the FD, with the anomaly number. A contingency card that ends with the spacecraft in an accepted degraded state also opens the work that follows: new limits, a revised plan, a trend to watch (Chapter 11 §11.3).

---

## 18.3 Power and thermal

The power cards protect the one resource the spacecraft cannot borrow: the energy in its 100 Wh battery. They share a structure. First, read how far down the escalation ladder the spacecraft has already gone (Chapter 17 Table 17.6). Second, make sure the arrays face the Sun, because only charge lifts the bus. Third, restore loads one at a time, in reverse shed order, each over a full eclipse.

The three spreads cover the three ways the energy balance goes wrong. **CTG-001** responds to an under-voltage on the bus by completing, from the ground and in a controlled order, the load shedding the spacecraft has not already done; its branch rows sit at the spacecraft's own per-line shed levels, so the power console can shed one level ahead. **CTG-005** recovers the power subsystem from its safe mode, entered at 27.7 V on the bus or at a low state of charge, and restores loads only when the battery has recovered. **CTG-009** responds when the on-board monitors report a solar string yielding less than 70 % of its expected output while lit. The spacecraft only reports this condition; it takes no action, because whether a weaker string matters depends on the season and the plan, and that is a ground decision.

Among the quick cards, **CTG-023** is the state-of-charge counterpart of CTG-001, for a long discharge in which the battery is falling steadily rather than the bus crossing a voltage level. **CTG-012** handles a power line tripped on over-current; the trip is correct, so the line stays off until the cause is known, and re-enabling it needs the trip flag reset first. **CTG-013** and **CTG-024** handle a lost battery cell and a lost body panel, both of which leave a smaller energy budget to plan with. **CTG-004** handles a zone over its thermal limit; it is printed here because heaters and loads are the power console's tools.

A battery that keeps falling in sunlight after everything has been shed, or a state of charge below 10 %, crosses the group's emergency boundary into EMG-002; a heater stuck on with a temperature rising out of control is EMG-006.

*[Source: simulation.yaml eps.bus_protection, eps.load_shed; monitoring/s12_definitions.yaml (array-yield monitors at 70 %, report only); procedures/contingency/undervoltage_loadshed.md, eps_safe_mode.md, solar_array_degradation.md, progressive_load_shed.md, overcurrent_response.md]*

{{card CTG-001}}

{{card CTG-005}}

{{card CTG-009}}

{{card CTG-004 quick}}
{{card CTG-012 quick}}
{{card CTG-013 quick}}
{{card CTG-023 quick}}
{{card CTG-024 quick}}

---

## 18.4 Attitude

EOSAT-1's attitude and orbit control subsystem (AOCS) carries four reaction wheels in a pyramid, two star trackers, six coarse Sun-sensor heads, a single magnetometer, three single-axis gyros, three magnetorquers and a Global Positioning System (GPS) receiver. Redundancy differs from unit to unit, and the attitude cards follow it: where there is a spare, the card switches to it; where there is not, the card reconfigures the estimator to fly on what is left; and where the result is not good enough for fine pointing, the card accepts a degraded mode.

The four spreads cover the most frequent cases. **CTG-002** is the general attitude card, entered on a large attitude error, a hot wheel or a blinded tracker, and aimed at restoring stable nadir pointing. **CTG-007** isolates a misbehaving or seized wheel and continues on three; a three-of-four pyramid still controls all three axes, at the cost of more frequent momentum management. **CTG-008** switches from star tracker 1 to star tracker 2 and falls back to Sun pointing only if both are lost; the on-board rule usually makes the switch first (Chapter 17 §17.8.2). **CTG-027** recovers from a time-synchronisation problem: a jump in on-board time of more than 5 s sends the attitude subsystem to its safe boot mode, and the card re-establishes GPS time and then re-commissions the attitude modes in order.

The quick cards cover the rarer failures: a sensor lost with no spare (**CTG-025**) and a gyro with a bias that will not calibrate out (**CTG-029**). A wheel seized rather than degraded once had its own card, CTG-026; its steps were the same as CTG-007's, so it was merged into CTG-007, which now carries the stuck-wheel trigger.

Body rates above 2°/s on any axis mean the spacecraft is tumbling, which is the group's emergency boundary and the trigger for EMG-005.

*[Source: subsystems/aocs.yaml (four wheels; mode codes); procedures/contingency/aocs_anomaly.md, reaction_wheel_anomaly.md, star_tracker_failure.md, gps_time_sync_recovery.md, aocs_sensor_loss_recovery.md, gyro_failure.md; procedures/emergency/loss_of_attitude.md (2°/s)]*

{{card CTG-002}}

{{card CTG-007}}

{{card CTG-008}}

{{card CTG-027}}

{{card CTG-025 quick}}
{{card CTG-029 quick}}

---

## 18.5 Communications

The communications cards begin on the ground. A silent or failing pass is more often a ground fault than a spacecraft fault, and the ground can be checked without sending anything to the spacecraft (Chapter 10 §10.5; Chapter 17 §17.5).

**CTG-019**, for no telemetry at the start of a pass, is the model. It confirms the station, its pointing, its prediction and its configuration first; it needs a recent orbit prediction and enough pass left to finish the triage. Only then does it send anything. Its first command is a blind housekeeping request, because on EOSAT-1 any accepted telecommand keys the transmitter for 300 s: no telemetry before the first command of a pass is normal, no telemetry after it is the contingency. The card then walks the spacecraft's radio chain: a blind switch to the redundant transponder, which is heard only if the selected unit's receiver is alive; the power amplifier, switched on and if necessary cycled; and the antenna. Each step is the least intrusive one that could discriminate the next hypothesis. The card also reads the ultra-high-frequency (UHF) beacon, which reports the state of the power amplifier: a beacon showing the amplifier off sends the operator straight to the amplifier step. The beacon's battery reading deserves the same attention, because a silent S-band may be the spacecraft protecting its battery, in which case the right card is a power card (Chapter 17 §17.8.1).

**CTG-003** handles a link that is lost after acquisition or drops mid-pass. After the same ground check it tries a blind re-acquisition on the primary transponder, then the redundant one, then the primary again, and verifies link quality and the health of the power and computer subsystems once the link returns; a link that comes back weak is stepped down to the low data rate. If no link returns after two consecutive passes, it hands over to the emergency card.

The quick cards cover a rising bit error rate (**CTG-014**), which is worked like a link that is degrading rather than lost, and a ground-station antenna failure (**CTG-020**). CTG-020 is an advisory card: it contains no spacecraft telecommand, because the fix is on the ground and in the plan.

No telemetry for two or more consecutive pass windows is the group's emergency boundary, EMG-004. Before that point, the spacecraft's own command-loss timer has not yet run: EOSAT-1 switches to its other transponder only after 24 hours without an accepted telecommand.

*[Source: procedures/contingency/no_telemetry_at_pass.md, ttc_link_loss.md, ber_anomaly.md, gs_antenna_failure.md; procedure_index.yaml (CTG-020 advisory); subsystems/ttc.yaml cmd_loss_switch_timeout_s; procedures/emergency/loss_of_communication.md]*

{{card CTG-019}}

{{card CTG-003}}

{{card CTG-014 quick}}
{{card CTG-020 quick}}

---

## 18.6 Data handling and on-board software

The data-handling cards deal with the computer, its software, its memory and its internal data bus. They are the cards where the order of steps matters most, because a reboot or a switch-over resets state that the rest of the spacecraft depends on.

**CTG-010** responds to a reboot that the ground did not command. It confirms that the computer has restarted correctly, restores what a boot resets, and decides whether the cause was a one-off or systemic (Chapter 17 §17.8.3). **CTG-021** recovers a computer that has stayed in its boot loader: the spacecraft is reduced to the UHF beacon and has no stores, no schedule and no payload, and the card brings the application back carefully, without making the situation worse. **CTG-011** switches from computer A to computer B when computer A keeps failing; it is the last resort before the emergency card for a reboot commanded from the ground, EMG-003.

The quick cards handle a failed segment of the payload mass memory (**CTG-016**), a failed internal data bus (**CTG-017**), and a telecommand refused or not verified (**CTG-030**). CTG-030 deserves a word: a refused command is usually the spacecraft protecting itself, and the failure code says why. The card decodes the reason and sends the operator to the card that deals with it, rather than retrying the command.

*[Source: procedures/contingency/obdh_watchdog_recovery.md, obc_bootloader_recovery.md, obc_redundancy_switchover.md, memory_segment_failure.md, bus_failure_switchover.md, tc_rejection.md; procedure_index.yaml]*

{{card CTG-010}}

{{card CTG-021}}

{{card CTG-011}}

{{card CTG-016 quick}}
{{card CTG-017 quick}}
{{card CTG-030 quick}}

---

## 18.7 Payload and propulsion

The payload cards share one rule: the payload is mission-critical but not survival-critical. The default make-safe action is to take the instrument to standby or off and protect the platform, then investigate. **CTG-006** handles a focal-plane temperature out of limits or rising too fast with the cooler running; **CTG-015** handles images that fail their checksums, and decides between a thermal cause, a memory segment (handed to CTG-016) and a one-off.

**CTG-028** handles a propulsion anomaly: low thrust, a failed neutraliser, a grid short or failed ignition, an iodine loss or a reservoir out of band. Its recovery objective is to make the thruster safe and to know exactly how much velocity change and firing life remain, rather than to fix the thruster. On EOSAT-1 the thruster has three uses: collision avoidance, limited drag make-up and the end-of-life disposal arcs, for which at least 40 m/s, 170 h of firing life and 500 firings are reserved from mid-mission (Chapter 19). A propulsion anomaly is therefore also a disposal question.

*[Source: procedures/contingency/payload_anomaly.md, corrupted_image.md, propulsion_anomaly.md; subsystems/prop.yaml (uses of the thruster; reserve policy)]*

{{card CTG-006 quick}}
{{card CTG-015 quick}}
{{card CTG-028 quick}}

---

## 18.8 Retired cards

Three contingency cards are retired. Each is printed as a pointer, so that an operator holding an old reference, a course slide or a video that cites the old number is sent to the card that replaced it. A retired card commands nothing.

- **CTG-018**, Boot Loader Recovery, duplicated the boot-loader recovery card and had drifted from it. Use **CTG-021**.
- **CTG-022**, CAN Bus Failure Isolation, was a near-duplicate of the bus switchover card: the same trigger, the same switch and the same checks. Its few extra checks (the application image running, the computer temperature, the bus voltage after the switch, and never switching back to a bus that recovers by itself) were moved into **CTG-017**.
- **CTG-026**, AOCS Actuator Stuck Recovery, repeated most of the reaction-wheel card. Its stuck-wheel trigger, its two housekeeping samples 30 s apart and its last-resort cut of the wheels power line were moved into **CTG-007**.

Retiring a card rather than deleting it is the configuration-control rule of Chapter 7 §7.6: an identifier, once issued, is never reused for something else.

*[Source: cards CTG-017, CTG-007, CTG-018, CTG-022, CTG-026 (revision notes); procedure_index.yaml]*

{{card CTG-018 quick}}
{{card CTG-022 quick}}
{{card CTG-026 quick}}

---

## Summary

| Topic | Key takeaway |
|---|---|
| The set | 30 contingency cards, 27 active; CTG-018, CTG-022 and CTG-026 retired and printed as pointers to CTG-021, CTG-017 and CTG-007 |
| Organisation | Numbers kept from the simulator; cards printed by subsystem group, in the order an operator looks for them |
| Formats | 12 spreads, chosen by how often other cards send the operator to them, plus CTG-001, CTG-003 and CTG-019; the rest quick cards |
| Triggers | Written as the console first shows the problem, in the operator's terms rather than the designer's name for the fault |
| Use | Read the trigger aloud; read the abort box first; check what the spacecraft did before acting; branches decide on telemetry; the next card is the recovery or the escalation |
| Emergency boundaries | Power: battery falling in sunlight after full shed, or SoC below 10 % (EMG-002). Attitude: rates above 2°/s (EMG-005). Communications: no telemetry for two pass windows (EMG-004). Computer: commanded reboot needed (EMG-003). Thermal: runaway heater (EMG-006) |

---

## Problems

1. **Find the card.** For each first indicator, name the card and the section of this chapter: (a) one wheel's speed pinned at zero while its current stays high; (b) the beacon heard with the boot-loader image and the reboot count up by one; (c) a solar string at 60 % of its expected yield while lit; (d) a command refused at acceptance with a failure code; (e) no carrier at acquisition, station healthy.

2. **Spread or quick.** Choose one quick card from Table 18.1 and argue whether it should be promoted to a spread. Use the criteria of §18.1.2, the number of cards that send the operator to it, and the time pressure under which it is used.

3. **Chain.** Starting from CTG-019, follow every path in Table 18.1 to its end. Which paths end at an emergency card, which at a routine card, and which have no next card? Propose a next card for each path that has none.

4. **What did the spacecraft do?** CTG-001 opens with the spacecraft having already shed its payload and cooler lines. Write the first two steps of the card as they should read, so that they confirm the on-board response without repeating it.

5. **Trigger writing.** Rewrite the trigger of CTG-029, Gyro Failure Recovery, as three observations an attitude console would see first. Use the parameter names of the card's telemetry table.

6. **Emergency boundary.** For the communications group, the boundary with EMG-004 is two pass windows without telemetry. Using EOSAT-1's contact statistics (Chapter 8 or Chapter 10), estimate the elapsed time this represents at worst, and compare it with the 24-hour command-loss timer. What should the team do in the time between the two?

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.3.2 (operations procedures) and 5.8.2.3 (anomaly review). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 31 July 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
