# Chapter 14 — Hardware test, hardware-in-the-loop and handover

An on-board computer is finished when the evidence says it meets its requirements and the people who will program and fly it have what they need to do so. This chapter covers both parts. It plans the verification of EOSAT-1's OBC from the first power-up of a bare board to the acceptance review, sets the unit's environmental and radiation test levels, builds a hardware-in-the-loop test around the EOSAT-1 simulator and runs a fault-injection campaign on it, and closes with the handover package that S7, *Flight Software*, and O1, *Spacecraft Mission Operations*, receive.

The campaign is the chapter's centre. It drives the real simulator headless, injects every hardware fault in the OBC model's catalogue, records what the telemetry shows and compares the result with what manual 04, the FDIR configuration and O1's contingency cards expect. Most cases pass. Three behaviours do not match the documents, and each turns into a design-review finding: after a reset in the application the integrated simulator never returns to the application without a ground command; a memory fault leaves no event in the event log; and the ground's memory check cannot cover an image in one request, nor detect every double-bit error with its 16-bit checksum over a long block. Two earlier findings, the watchdog held in safe mode and the bus failure that ends in emergency, are confirmed by test.

System-level assembly, integration and test of the whole spacecraft belong to V1, *Assembly, Integration and Test*; S6 stops at the unit and at the hardware-in-the-loop bench.

## Learning objectives

By the end of this chapter, you will be able to:

1. Plan the verification of an OBC from board bring-up to acceptance, with test levels, models and pass criteria.
2. Specify unit environmental tests (vibration, thermal vacuum, EMC) for an OBC from GEVS and ECSS.
3. Design a radiation test campaign (total dose, heavy-ion and proton single-event effects) for a commercial part.
4. Build a hardware-in-the-loop test with the simulator as the environment, and run a fault-injection campaign on it.
5. Assemble the hardware handover package for flight software and for operations.

---

## 14.1 The verification plan for an OBC

### 14.1.1 Methods, levels and models

Every requirement is verified by test, analysis, review of design or inspection, at a stated level, on a stated model. Chapter 1 assigned methods to EOSAT-1's six OBC requirements (R-OBC-01 to R-OBC-06); this chapter turns that assignment into a plan.

EOSAT-1's model philosophy is set at series level: a protoflight model (PFM) for the spacecraft, with an engineering model (EM) for the avionics and no separate qualification model (`books/kit/EOSAT1_SERIES_BASELINE.md`). For the OBC that means two boards. The EM is electrically and functionally representative, built with commercial-grade equivalents where flight parts are expensive or slow to procure; it carries functional, hardware-in-the-loop and fault-injection testing and the flight software's development. The PFM is the flight unit, tested once at protoflight levels (qualification amplitudes for acceptance durations), then flown. Cold redundancy means EOSAT-1 flies two OBC boards; both are PFMs, and both go through the same tests.

The protoflight approach saves a unit and its test campaign, and puts the qualification stress on the hardware that flies. Its consequence for test planning is that every test must be justified by what it finds, because each one consumes some of the flight unit's life; GEVS and the ECSS testing standard both set protoflight levels and durations for this reason [GEVS-B].

### 14.1.2 The flow

Figure 14.1 shows the order. Bring-up and functional testing come first and on both models: there is no point shaking a board whose memory interface has a solder fault. Hardware-in-the-loop work and fault injection run on the EM, in parallel with the PFM's build. Radiation testing works on piece parts, often before the board exists. Environmental testing is on the PFM, at unit level, before the OBC goes into the spacecraft; V1 repeats a subset at system level.

![Figure 14.1](figures/out/fig_S6_14_1_vflow.png)

**Figure 14.1** — Verification flow for the EOSAT-1 OBC, with the model each step uses. Drawn for this book (`figures/scripts/fig_S6_14_1_vflow.py`).

### 14.1.3 The verification matrix

> **Worked example 14.1. Verification matrix for the OBC.**
>
> **Inputs.** Requirements R-OBC-01 to R-OBC-06 (Chapter 1, Table 1.3), with four hardware requirements this volume adds: the watchdog contract (Chapter 4, Worked example 12.1), EDAC and scrubbing (Chapters 5 and 8), latch-up protection (Chapter 8) and ground memory verification (Section 14.6). Model philosophy PFM plus avionics EM. Evidence produced in this volume: proofs and simulations of Chapter 12, analyses of Chapter 13, the campaign and checks of this chapter.
>
> **Method.** For each requirement state the method (T, A, R, I), the level, the model, the pass criterion and the current status, distinguishing evidence already in hand from evidence still to be produced on hardware.
>
> **Result.** Table 14.1. Three requirements already have analysis or model-level evidence that closes them for this design stage; R-OBC-03's recovery clause fails on the integrated simulator (Section 14.5.3); the rest await hardware.
>
> **Sanity check.** Every requirement has at least one test or analysis whose pass criterion is a number; no requirement relies on review alone; every environmental requirement is tested on the PFM, the unit that flies.

**Table 14.1** — Verification matrix for the EOSAT-1 OBC (T test, A analysis, R review of design, I inspection; EM engineering model, PFM protoflight model).

| ID | Requirement (short form) | Method | Level, model | Pass criterion | Status in this volume |
|---|---|---|---|---|---|
| R-OBC-01 | CPU load ≤ 50 % NOMINAL, ≤ 85 % any mode | A, T | unit, EM | measured load with flight software in each mode below limits | A done (Ch 3: 35 %, 55 % EMERGENCY, S6-DR-03); T open |
| R-OBC-02 | HK store ≥ 1.5 × longest contact gap | R, T | unit, EM | store holds ≥ 1.5 × gap of HK at configured rates | R done (Ch 1, Ch 5); T open (HIL) |
| R-OBC-03 | P(OBC available, 3 y) ≥ 0.99; recovery ≤ 60 s without ground action | A, T | subsystem, EM | 0.99 by parts-count model; application back ≤ 60 s after a hang | A done (Ch 13: 0.99706 with $c$ = 0.99); T **fails on the integrated simulator** (§14.5.3) |
| R-OBC-04 | Time within 1.0 s; sync ≤ 23 h or GPS | A, T | subsystem, EM | drift ≤ 12 ppm over temperature; correlation residual | A done (Ch 9); drift injection reproduced (§14.5.3) |
| R-OBC-05 | Parts TID ≥ 12 krad(Si) (Ch 7 proposes a higher figure, S6-DR-12) | R, A, T | part | lot test data for each sensitive part | R open; T plan in §14.4 |
| R-OBC-06 | Operate −20 to +70 °C board | T | unit, PFM | full functional test at protoflight plateaus | open; levels in §14.3 |
| R-OBC-07 | Watchdog bites 30 s after the last valid kick; early kick bites | A, T | board, EM | bite at 30 s ± one kick tolerance; early kick bites | A done (Ch 12: proof); T open on EM |
| R-OBC-08 | SEC-DED corrects all single and flags all double errors; full scrub ≤ 20 min | A, T | board, EM | exhaustive error-pattern test; scrub period measured | A done (Ch 12: 7 839 and 14 820 cases); T open |
| R-OBC-09 | Latch-up on a protected branch is removed and the OBC restarts | A, T | board, EM | trip at threshold within response time; clean restart | A done (Ch 8); T open (current injection) |
| R-OBC-10 | Ground can verify any image region by checksum | T, R | unit, EM | MEM_CHECK result equals ground computation | T done on simulator (§14.6.2); R raises a finding |

## 14.2 Board bring-up and functional test

Bring-up is the first power-up of an assembled board, and it is done in steps that each limit the damage a fault can cause.

1. **Inspection before power.** Visual and X-ray inspection of solder joints (Chapter 13), a resistance check between every supply rail and ground for shorts, and a check of the debug-access population against the drawing (Chapter 4).
2. **Current-limited power-up.** The board is powered from a bench supply with a current limit set just above the expected input current (about 0.1 A at 24 V for EOSAT-1's 2.49 W board, Chapter 13), so a short trips the limit instead of burning a trace. Each rail's voltage and the sequencing between them are measured against the design and the GR712RC's recommended conditions [GR712RC-DS].
3. **Clock and reset.** The oscillator's frequency is measured; it bounds the time-keeping error of Chapter 9. The reset supervisor's threshold and the release timing are checked by sweeping the input supply.
4. **Debug access and memory.** The processor's debug unit is reached through JTAG; memory tests walk ones and zeros through every address and data line and write and read patterns that expose shorts between neighbouring lines. EDAC is tested by writing data with deliberately wrong check bits through the memory controller's test mode and checking the corrected and uncorrectable counts.
5. **Boot.** The boot PROM starts, the bootloader checks and loads an image, and the board emits its beacon. The watchdog is tested by stopping the kick and timing the bite, and by kicking early; both results go into R-OBC-07's evidence.
6. **Interfaces.** Each CAN controller exchanges frames with a bus analyser on both buses; the RS-422 link to the payload is looped back; the GPS pulse-per-second input is driven by a generator to check time discipline (Chapter 9).
7. **Functional test with flight software.** The flight software runs its services, and the board is exercised in each mode.

The functional test written at the end of bring-up becomes the reference test repeated before and after each environmental exposure. A small spacecraft team should automate it from the start: a script that powers the board, runs the sequence above and records every measurement, so that the same test, with the same pass criteria, runs on the bench, in the vibration lab and inside the thermal-vacuum chamber.

### 14.2.1 Adapter and test-bench boards for a stack of bought boards

The sequence above brings up a board the team designed. A stack of bought boards needs a different first step, because each board arrives finished and tested by its maker, and the fault to be found lies in how the boards meet: a pin that two of them drive, a rail outside a consumer's range, a third CAN terminator (Chapter 6, §6.8 and §6.9). A test-bench board and an adapter board find those faults before they cost a board.

**The test-bench board.** A test-bench board, or flatsat motherboard, gives every stack board its own position, a pair of 52-pin headers that is not wired to any other position by default. Nothing is bussed by accident, which is the property a stack lacks. Each pin of each position passes through a removable series element, a 0 Ω link or a resistor, with a test point on either side, and the positions are joined pin by pin only where the check table of §6.8.4 says they may be. Open university designs have published this arrangement, with a link and a test point on every pin and wider tracks on the supply pins [MOVEII-FLATSAT]. A useful bench board adds a current sensor and a limit on each position's supply, a selector that decides which rail reaches which pin of a position, switches that stand in for the deployment switches and the remove-before-flight pin, and room to probe each bus. It carries no mass or height limit, so it can be built first, while the flight stack is still on order. V1, *Assembly, Integration and Test*, Chapter 3, places the flatsat in the model philosophy, and S7, *Flight Software*, Chapter 15 (§15.7), uses it as the hardware-in-the-loop bench of §14.5.

**The adapter board.** Once a mapping has been proven on the bench it has to fly, and a board whose pins do not match the backbone needs something between it and the stack. An adapter board is a thin board in the stack with a short, closed list of jobs.

1. It passes the profile's core pins (Table 6.5) straight through.
2. It isolates every other pin, so that the default for an undecided pin is open.
3. It moves the board's buses onto the core pins where the maker put them elsewhere, through fixed links, and it keeps each side's I²C pull-ups separate with a buffer made for I²C.
4. It switches and limits the board's supply from a line the OBC controls, so that a board that hangs or latches can be removed from the stack electrically.
5. It records the board's order options, as the build file that says which links are fitted.

It carries no inhibit function. Deployment-switch and remove-before-flight lines go from the structure's switches to the power system by their own harness, because a board in the inhibit path becomes safety-critical hardware that the launch provider reviews (V2, *Launch Interfaces and Procurement*). An adapter also costs height, roughly one board position in the stack `[ASSUMPTION: an estimate from connector heights in the GenCube project's notes, to be confirmed on hardware]`, and it puts a second contact in series with every supply pin. A single adapter design with a build file for each bought board is the practical form: the layout is done once, and each build file is a small reviewed document. No published design was found that sits inside a stack and maps one named maker's board onto another's; the missions that have mixed makers' stacks at 6U and 12U did so on a mission-specific backplane.

**First power-up of a stack of bought boards.** The steps extend the list above and are run on the bench board, one board at a time.

1. **Each board alone, unpowered.** Measure the resistance and capacitance from each mounting hole to the board's 0 V (Chapter 13, §13.5.2), the resistance between CAN-H and CAN-L, which shows whether a terminator is fitted, and the resistance from each I²C line to the 3.3 V pin, which shows a pull-up. Compare each with the option sheet as ordered. A difference is settled with the maker before power is applied.
2. **The power system alone.** With no loads and the inhibit switches in their launch state, no stack pin carries a voltage. With the inhibits released, each rail is measured at the pins against the profile, and the battery line against its class from the charge states that can be reached on the bench.
3. **One board at a time, current limited.** Each board is linked to the rails through its position's series elements with the limit set just above its datasheet current. Before any pin outside the core is linked, it is probed with the board powered, so that an undocumented output is found with a meter.
4. **Buses at each addition.** With the stack unpowered, the CAN resistance reads 60 Ω at every stage once both end terminators are present. With power on, the I²C low level is measured on an oscilloscope against 0.4 V, an address scan lists the devices that answer, and each networked node is asked for its identity at its planned address.
5. **Switching.** Each switched line is turned off and on from the OBC. The rail of a board that is switched off must fall to zero; a rail that stays partly up is being fed through a signal pin (Chapter 6, §6.9.4).
6. **The stack.** Only then are the boards stacked, with their adapters. Step 4 and the return-to-structure reading of V1 Chapter 8 are repeated on the assembled stack, and the functional test of §14.2 takes over.

The record of these steps, the check table and the build files together are what the handover of §14.6 needs for a stack that the team did not design board by board. EOSAT-1's units are generic and have no makers' pin lists, so the steps cannot be run on EOSAT-1 itself; they are written for the reader's own stack.

## 14.3 Environmental tests

### 14.3.1 Random vibration

The unit's random vibration level comes from the launch environment. The series baseline uses the SpaceX rideshare maximum predicted environment of 5.57 grms; GEVS sets the protoflight level as the maximum predicted environment plus 3 dB, enveloped for a CubeSat-class unit with the workmanship spectrum (6.79 grms), for 60 s per axis [GEVS-B]. C2O's `tools/testlevels` computes the envelope from the published breakpoints: 8.19 grms, with the workmanship spectrum governing from 59.9 Hz to 667 Hz (`analysis/ch14_test_levels.py`). The same tool gives V1 and S1 their numbers, so the three volumes cannot disagree.

For the OBC the questions the test answers are whether the board's first resonance is far enough above the stack's, whether the processor's ceramic package and its gull-wing leads survive, and whether connectors stay mated. The functional test runs before and after each axis, and a low-level sine survey before and after detects any shift in resonant frequency, the usual sign of a cracked joint or a loose fastener.

### 14.3.2 Thermal vacuum

Thermal-vacuum testing exposes the unit to its temperature extremes in vacuum, where it can lose heat only by conduction and radiation, and runs the functional test at each plateau. GEVS sets the ranges from the predicted temperatures: acceptance at ±5 K beyond them, protoflight at ±10 K, qualification at ±15 K [GEVS-B]. From the OBC's predicted range of −12.6 °C to +33.0 °C (the simulator's thermal network, as used by V1 [ASSUMPTION V1-X06]) the tool gives the ranges in Table 14.2.

**Table 14.2** — GEVS thermal ranges for the EOSAT-1 OBC from the predicted −12.6 °C to +33.0 °C (`analysis/ch14_test_levels.py`, `tools/testlevels`).

| Range | Cold (°C) | Hot (°C) |
|---|---|---|
| Predicted (taken as the allowable flight range) | −12.6 | +33.0 |
| Acceptance | −17.6 | +38.0 |
| Protoflight | −22.6 | +43.0 |
| Qualification | −27.6 | +48.0 |

The protoflight range lies inside the unit rating of −40 °C to +85 °C proposed in Chapter 13, with 17.4 K at the cold end and 42.0 K at the hot end. Its cold plateau, −22.6 °C, is 2.6 K below the mission control system's red-low limit of −20 °C (`mcs/limits.yaml`), so the test equipment needs a test-mode limit set or every cold plateau raises a red alarm; V1 records the same point (V1 H3.4). And the junction temperatures of Chapter 13 at the protoflight hot plateau, 61.0 °C for the baseline mounting, show that the processor is not the unit's limit in this test.

GEVS sets a minimum number of thermal cycles over the programme; the tool reads 12 in total, of which 8 before system level, and 4 at system level, from its standard file [GEVS-B]. For a unit tested once at protoflight levels, the cycles at unit level are where workmanship faults in plated holes and solder joints show; Chapter 13 explained why those are the board's weak points in cycling.

### 14.3.3 Electromagnetic compatibility

ECSS-E-ST-20-07C Rev.2 sets the conducted and radiated emission and susceptibility tests for a unit [ECSS-E-ST-20-07C-R2]. For the OBC the two that matter most are the conducted emissions on its power input, set by the buck converter's input filter (Chapter 13), and the radiated susceptibility at the S-band transmitter's frequency, a few tens of centimetres away on EOSAT-1. EMC testing can use the EM if its layout is identical to the PFM's; a change of layout invalidates the result.

## 14.4 Radiation testing

Radiation testing is done on piece parts before they reach the board, and it answers three different questions with three different tests.

**Total ionising dose.** Does the part stay within its specification after the mission dose times the design margin? Samples from the flight lot are irradiated with gamma rays from a cobalt-60 source, under bias, in steps, with electrical measurements at each step, followed by an anneal. ECSS-Q-ST-60-15C sets when lot testing is needed and how the result is used [ECSS-Q-ST-60-15C-R1]. Chapter 7 derived the requirement for EOSAT-1's parts and found the interim 12 krad(Si) too low for the three-year design life (S6-DR-12); the test level follows whichever value the author rules.

**Heavy-ion single-event effects.** Does the part latch up, and what are its upset and functional-interrupt cross sections against linear energy transfer? The part is exposed, de-lidded or thinned where needed, to ion beams of several LETs, and the events are counted against fluence. The Weibull curve of Chapter 7 is fitted to these points.

**Proton single-event effects.** In low Earth orbit most upsets of modern parts come from trapped protons in the South Atlantic Anomaly (Chapter 7). Proton testing uses accelerator beams of tens to a few hundred MeV; LaBel and colleagues' survey of North American facilities describes where such tests are run and the pressure on beam time [LaBel-2016-Protons].

### 14.4.1 How much beam

A cross section is estimated as $\sigma = N/\Phi$ from $N$ events at fluence $\Phi$. Two statistical rules size the run.

When no event is seen, the upper bound on the cross section at confidence $CL$ follows from the Poisson probability of zero events, $e^{-\sigma\Phi} = 1 - CL$:

$$\sigma_{UL} = \frac{-\ln(1 - CL)}{\Phi}$$

At 95 % confidence the numerator is 3.00. To show that a commercial SDRAM's latch-up cross section is below 10⁻¹⁰ cm² per device with no latch-up observed, the part needs a fluence of 3.00 × 10¹⁰ particles/cm².

When events are seen, the relative standard deviation of the estimate is $1/\sqrt{N}$, so 10 % precision needs 100 events. For a device whose functional-interrupt cross section is 10⁻¹⁰ cm² [ASSUMPTION: an illustrative value], 100 events need 10¹² protons/cm², which at a facility flux of 10⁸ protons/(cm²·s) [ASSUMPTION] takes 10⁴ s, 2.78 hours of beam for one energy and one part. A test plan multiplies that by the number of energies (four or five to define the curve), the number of parts (several, for part-to-part spread) and the set-up time between runs, so a commercial SDRAM's proton campaign occupies a day or more of beam (`analysis/ch14_test_levels.py`).

### 14.4.2 What the test must see

A single-event test is only as useful as the part's state during it. An SDRAM tested while idle shows upsets in its cells; one tested while being read and refreshed at its flight rate also shows functional interrupts in its control logic, which on many modern parts dominate the system-level effect. The part should be exercised as the OBC uses it, at its flight supply voltage, with its current monitored at a sampling rate fast enough to see the onset of a latch-up and the protection circuit's response (Chapter 8).

## 14.5 Hardware-in-the-loop and software-in-the-loop

### 14.5.1 Test architectures

Three arrangements test an OBC against the rest of the spacecraft without the rest of the spacecraft present.

- **Software-in-the-loop (SIL).** The flight software runs on a model of the processor or on a workstation, against a model of the spacecraft. No hardware is involved, so it runs from the first week of software development and can run faster than real time. Verilator's cycle-based models of FPGA logic (Chapter 12) can join such a set-up.
- **Processor-in-the-loop.** The flight software runs on the real processor, an EM board or a development board, and the spacecraft models run on a separate computer, linked by a convenient interface. Timing and memory behaviour are real; the electrical interfaces are not.
- **Hardware-in-the-loop (HIL).** The OBC under test is connected through its real electrical interfaces (CAN, RS-422, the pulse-per-second line, its power input) to an interface computer that converts between those interfaces and the simulation. The OBC cannot tell it is not in the spacecraft, within the fidelity of the models.

HIL sits between unit test and system test: it tests the OBC's hardware, firmware and software together, under fault conditions that cannot be produced on the integrated spacecraft without risk, before the spacecraft exists. It does not replace system test, because the boundary between the real and the simulated is where unmodelled behaviour hides.

### 14.5.2 Using the EOSAT-1 simulator as the environment

Figure 14.2 shows a HIL bench built around the EOSAT-1 simulator. The simulator provides the spacecraft: power, attitude, thermal, communications and payload models, and the failure manager the instructor console uses. An interface computer turns the simulator's sensor values into CAN frames on both buses and the OBC's actuator commands back into simulator inputs, generates the pulse-per-second signal and emulates the `obc` power line, so that a power cycle on the simulator's distribution unit is a real power cycle on the board. The mission control system closes the loop on the ground side.

![Figure 14.2](figures/out/fig_S6_14_2_hil.png)

**Figure 14.2** — Hardware-in-the-loop bench with the EOSAT-1 simulator as the environment: the simulator's spacecraft models, an interface computer with the OBC's real electrical interfaces, the OBC engineering model, and the ground systems and test scripts. Drawn for this book (`figures/scripts/fig_S6_14_2_hil.py`).

Two properties of the simulator shape the bench. It steps at 1 Hz (`mission.yaml sim_tick_hz`), so the interface computer must hold each value between steps and interpolate where the OBC samples faster; housekeeping at 1 s and the attitude control loop's own rate (S4) bound what the bench can represent. And its OBC model is itself a model of the hardware under test; on the bench that model is switched off, and the real OBC takes its place. Before the EM exists, the same simulator runs with its own OBC model in place, which is how the campaign below was run: the method, the scripts and the expected responses carry over unchanged to the bench.

### 14.5.3 The fault-injection campaign

> **Worked example 14.2. Fault-injection campaign on the simulator.**
>
> **Inputs.** The simulator's OBC failure catalogue (`obdh_basic.py` FailureSpecs: `watchdog_reset`, `obc_crash`, `memory_errors`, `memory_corruption`, `memory_segment_fail`, `bus_failure`, `cpu_spike`, `boot_image_corrupt`, `clock_drift`), injected through the failure manager as the instructor console does; FDIR enabled (`fdir.yaml`); telemetry `reboot_count` 0x030A, `uptime` 0x0308, `last_reboot_cause` 0x0316, `sw_image` 0x0311, `boot_state` 0x0A15, `obc_mode` 0x0300, `seu_count` 0x0319, `mem_errors` 0x031E, `mmm_used` 0x0303, bus status 0x030E, 0x030F and 0x0A11, `time_ref` 0x0A13 and the on-board clock 0x0309 with 0x0A12. Expected responses from manual 04 §2.2, §3.1, §3.4 and §3.6, `fdir.yaml` and O1's cards CTG-010, CTG-016, CTG-017 and CTG-021.
>
> **Method.** Run the full `SimulationEngine` headless; boot the application and settle for 60 s in NOMINAL; save that state with the simulator's breakpoint manager and restore it before each case, so that the cases are independent and reproducible; inject, step at 1 s for the case's window, record every parameter and every event (`analysis/ch14_injection_campaign.py`).
>
> **Result.** Table 14.3. Seven of the thirteen cases behave as the documents expect, two of them with a caveat noted in the table. Six differ: two through findings already raised (S6-DR-02, S6-DR-07) and four through two new ones (S6-DR-20, S6-DR-21); Section 14.6 adds a third (S6-DR-22).
>
> **Sanity check.** Each case was compared with a control: the same restored state without injection shows no reboot, no event and no counter change over the same window. The clock-drift case reproduces the injected rate exactly: 500.0 ppm measured, 1.800 s gained in 3 600 s against 1.8 s expected, which also checks that the fine time field is being read. The watchdog-reset case reproduces Chapter 4's simulator run: the bite is registered on the first tick, with `last_reboot_cause` = 2.

**Table 14.3** — Results of the fault-injection campaign on the EOSAT-1 simulator (`analysis/results_ch14_campaign.json`). Times in seconds after the injection; "boot cmd" is a ground OBC_BOOT_APP.

| Case | Expected (source) | Observed | Result |
|---|---|---|---|
| `watchdog_reset` in NOMINAL | reboot, cause watchdog; auto-boot to the application (manual 04 §3.1, §3.4) | bootloader at 1 s, cause 2, `reboot_count` +1, clock reset to the epoch (`time_ref` 0); **no auto-boot** in 60 s | differs (S6-DR-20) |
| `watchdog_reset`, boot cmd at 29 s | application 10 s after the command (CRC window) | application at 39 s, 10 s after the command; mode NOMINAL | passes |
| `watchdog_reset` in SAFE | reboot (watchdog armed in all application modes, S6-DR-07 recommendation) | no reboot in 120 s; watchdog held | differs (confirms S6-DR-07) |
| `obc_crash` | as `watchdog_reset` | as `watchdog_reset`: bootloader at 1 s, cause 2, no auto-boot | differs (S6-DR-20) |
| `memory_errors` (5) | `mem_errors` +5, no reboot; SEU events (Ch 8, §8.6) | `mem_errors` +5, no reboot, **no event** | differs (S6-DR-21) |
| `memory_corruption` | MEMORY_ERROR event 0x0302, reboot cause 3 (FailureSpec; Ch 8) | reboot at 1 s, cause 3, `mem_errors` +10, OBC_REBOOT event; **no MEMORY_ERROR event** | differs (S6-DR-21) |
| `memory_segment_fail` (0) | `mem_errors` +1, `mmm_used` rises (CTG-016) | `mem_errors` +1, `mmm_used` +6.25 points, no event | passes; no event (S6-DR-21) |
| `bus_failure` A | switch to CAN-B (manual 04 §3.6) | BUS_FAILURE_A, `can_bus_status` 0, FDIR spacecraft emergency; no switch | differs (confirms S6-DR-02) |
| `bus_failure` A, OBC_SELECT_BUS B at 29 s | recovery on CAN-B (CTG-017) | active bus B, `can_bus_status` 1 | passes |
| `cpu_spike` 100 % | CPU limit alarms; risk of watchdog timeout above 98 % (manual 04 §7) | S12 alarms, OBC to SAFE; no watchdog bite (CPU load not coupled to the watchdog in the model) | passes (alarms); watchdog coupling not modelled |
| five `obc_crash`, 40 s apart | FDIR emergency at `reboot_count` > 4 (`fdir.yaml`); hold in bootloader after three consecutive resets (manual 04 §2.2) | `reboot_count` 1 to 5, FDIR emergency on the fifth; `sw_image` alternates 0, 1, 0, 1, 0 (see text) | emergency passes; hold differs (S6-DR-20, I3) |
| `boot_image_corrupt` + OBC_REBOOT | next boot fails its CRC, `boot_state` 3 (CTG-021) | bootloader, no boot attempted (no auto-boot), so the corrupt image is not detected until a boot command | passes for CTG-021 once commanded; masked by S6-DR-20 |
| `clock_drift` 500 ppm for 3 600 s | 1.8 s gained (500 ppm, manual 12) | 500.0 ppm, 1.800 s | passes |

The first row is the campaign's most consequential result. The OBC model's own reboot routine arms a 10 s auto-boot unless the boot is inhibited, as manual 04 §3.1 says. But the simulator's engine, on detecting that the OBC has dropped from the application to the bootloader, puts the whole spacecraft back into bootloader operations and clears the pending boot (`engine.py`, `_enter_bootloader_mode`). In the integrated simulator, therefore, a watchdog bite or a crash in the application leaves the OBC in the bootloader until the ground sends OBC_BOOT_APP. Chapter 4's run of the OBC model on its own saw the auto-boot at 10 s, because the engine was not there to cancel it; this campaign, with the engine, does not. Figure 14.3 shows the telemetry recorded in two of the cases.

![Figure 14.3](figures/out/fig_S6_14_3_injection_trace.png)

**Figure 14.3** — Telemetry recorded in the campaign: (a) a watchdog bite in NOMINAL leaves the OBC in the bootloader, with `reboot_count` incremented and `uptime` restarted; (b) five crashes 40 s apart, with the software image alternating between bootloader and application and the FDIR threshold on `reboot_count` (`figures/scripts/fig_S6_14_3_injection_trace.py`, data from `analysis/results_ch14_traces.json`).

The five-crash case shows the other half of the behaviour. The first crash, from the application, leaves the OBC in the bootloader. The second, 40 s later, arrives while the OBC is already in the bootloader; the engine does not re-enter bootloader operations, the model's auto-boot survives, and the application is back 10 s later. The third crash leaves it in the bootloader again, and so on: `sw_image` 30 s after each crash reads 0, 1, 0, 1, 0. The FDIR rule on `reboot_count` declares the emergency on the fifth reboot, as configured. The consecutive-reset hold of manual 04 §2.2 does not appear at all; Chapter 8 discussed how it and the total-count rule should combine (inconsistency I3, S6-DR-14).

> **S6-DR-20. After a reset in the application, the integrated simulator never returns to the application without a ground command.** *Finding:* manual 04 §3.1 and §3.4 describe an automatic boot 10 s after a watchdog or crash reset, and the OBC model implements it; the engine cancels it whenever the OBC drops from the application to the bootloader, so recovery waits for a ground contact. A reset that happens while already in the bootloader does auto-boot, which makes successive resets alternate between the two behaviours. *Consequence:* requirement R-OBC-03's recovery clause (≤ 60 s without ground action, 40 s by Chapter 4's analysis of the OBC model) is not met by the integrated simulator; the OBC can sit in the bootloader, with the payload and attitude control off, for up to the longest contact gap. Operators trained on the simulator learn a recovery that the documented spacecraft does not need. *Options:* (a) let the engine keep the OBC model's pending auto-boot when it enters bootloader operations after a reboot, so the documented behaviour holds; (b) change manual 04 to say that recovery from the bootloader is always commanded, and change R-OBC-03 accordingly; (c) implement the manual's consecutive-reset hold, auto-booting after the first and second resets and holding after the third. S6 recommends (a) with (c), which gives the documented autonomy and the documented protection against a boot loop. *Analysis:* `analysis/ch14_injection_campaign.py`, cases `wd_nominal`, `obc_crash` and `five_crashes`.

> **S6-DR-21. Memory faults leave no event in the event log.** *Finding:* the OBC model's `memory_corruption` and `memory_segment_fail` injections set an event (MEMORY_ERROR or MEMORY_SEGMENT_FAIL, 0x0302) in a single-slot variable that a later event in the same tick overwrites, so neither reaches the event stream; `memory_errors` raises none. The operator sees only counters (`mem_errors` 0x031E, `mmm_used` 0x0303) and, for corruption, `last_reboot_cause` = 3 after the reboot. *Consequence:* the fault-to-telemetry map of Chapter 8 and the expected symptoms of the instructor configuration list events that never arrive; an operator who scans the event log after an unexplained reboot finds OBC_REBOOT and no cause. *Options:* (a) queue memory events through the same path as OBC_REBOOT; (b) remove the events from the documentation and rely on `last_reboot_cause` and the counters. S6 recommends (a). *Analysis:* `analysis/ch14_injection_campaign.py`, cases `mem_errors`, `mem_corruption`, `seg_fail`.

### 14.5.4 How many injections

A fault-injection campaign that wants to claim a coverage, for example that at least 99 % of single upsets in some register set are corrected, needs enough trials. With zero failures in $n$ independent injections, the claim holds at confidence $CL$ if $p^n \le 1 - CL$:

$$n = \frac{\ln(1 - CL)}{\ln p}$$

At 95 % confidence, 99 % coverage needs 299 injections without failure, and 99.9 % needs 2 995. A Monte Carlo of 20 000 campaigns of 299 injections on a mechanism whose true coverage is exactly 99 % passes 4.9 % of them, which checks the rule (`analysis/ch14_test_levels.py`). The thirteen cases of Table 14.3 are a functional campaign, one injection per fault type; the statistical campaigns belong to the EM, where each injection takes seconds and thousands are affordable, and to RTL simulation, where Chapter 12's scrubber took 250 000 visits in under ten seconds.

## 14.6 Handover to flight software and to operations

### 14.6.1 What S7 and O1 receive

Beside the hardware itself, the hardware team hands over the facts that the software and the operators must respect, and these are the part more often forgotten. Table 14.4 lists EOSAT-1's, with where each is defined in this volume.

**Table 14.4** — The OBC hardware handover package.

| Item | Content for EOSAT-1 | Receiver | Defined in |
|---|---|---|---|
| Processor and clock | GR712RC, one core used, 80 MHz [EXTENSION E1] | S7 | Ch 3 |
| Memory map | address regions, access rules, both configuration maps reconciled (S6-DR-08) | S7, O1 | Ch 5 |
| Memory protection | SDRAM with the GR712RC's 16-bit Reed–Solomon EDAC, PROM/SRAM 8-bit BCH [GR712RC-DS]; scrub period 20 min; counters 0x0319, 0x031E | S7, O1 | Ch 5, Ch 8 |
| Watchdog contract | timeout 30 s (configuration; manual says 10 s, I2); window opening 0.5 s; kick from a supervisory task in every mode (S6-DR-07); bite resets the processor and leaves the power distribution alone | S7 | Ch 4, Ch 12 |
| Boot and recovery | bootloader restricted command set; 10 s CRC window; auto-boot behaviour (S6-DR-20); reboot counters and FDIR (S6-DR-14) | S7, O1 | Ch 4, §14.5 |
| Time hardware | TCXO 12 ppm; CUC 4 + 2 octets from the configured epoch; clock reset to the epoch at every reboot; GPS discipline and holdover | S7, O1 | Ch 9 |
| Buses | dual CAN at 1 Mbit/s [EXTENSION E6], bus selection by command (S6-DR-02); RS-422 to the payload | S7 | Ch 6 |
| Latch-up protection | per-branch thresholds and response times; restart behaviour and cause code | S7, O1 | Ch 8 |
| Ground memory services | MEM_LOAD ≤ 512 bytes, MEM_DUMP ≤ 1 024 bytes, MEM_CHECK with CRC-16 (§14.6.2, S6-DR-22) | O1 | Ch 5, §14.6 |
| Fault-to-telemetry map | each hardware fault, its telemetry, its event and its card | O1 | Ch 8, Table 14.3 |
| Test evidence and open findings | verification matrix status, design-review register | both | Table 14.1, Appendix E |

The package is a controlled document. Once S7 builds on the memory map and the watchdog contract, a change to either is a change request with impact on both teams, and the configuration-control board treats it as such.

### 14.6.2 Verifying memory from the ground

Operators verify uploaded software, patched tables and suspect regions by asking the OBC for a checksum of a memory range (PUS service 6, subtype 9) and comparing it with the value computed on the ground from the file they uploaded [ECSS-E-ST-70-41C].

> **Worked example 14.3. Memory check on the ground.**
>
> **Inputs.** Memory map `memory/memory_map.yaml`: application image B at 0x00180000, 512 KiB, read-write, unpatched bytes read as `(address >> 8) & 0xFF`; limits `max_load_bytes` 512, `max_dump_bytes` 1 024, `max_check_bytes` 0x100000 (1 MiB). Telecommand catalogue: MEM_CHECK carries `length` as an unsigned 16-bit field. Checksum CRC-16/CCITT-FALSE, polynomial 0x1021, preset 0xFFFF (`service_dispatch.py`, Chapter 5).
>
> **Method.** On the simulator, boot the application, load a 16-byte patch at 0x00180100 with MEM_LOAD, then send MEM_CHECK for 0x00180000 and 65 535 bytes and read the CRC in the TM(6,10) report. On the ground, rebuild the same 65 535 bytes from the memory map's fill rule plus the patch and compute the CRC with an implementation independent of the simulator's (`binascii.crc_hqx`). Then examine what the check can and cannot detect (`analysis/ch14_memory_check.py`).
>
> **Result.** Spacecraft and ground both give 0x578A; flipping one bit of the ground image gives 0xCFE6, so the check is sensitive to the patch. Checking the whole 512 KiB image takes 9 requests, because the 16-bit length field cannot express more than 65 535 bytes; the configured 1 MiB limit can never be reached. Loading the image takes 1 024 MEM_LOAD commands of 512 bytes.
>
> **Sanity check.** The CRC routine reproduces the standard check value 0x29B1 for "123456789" (Chapter 5); the ground computation uses a different implementation and agrees with the spacecraft to the bit.

The second half of the result concerns the checksum itself. CRC-16's generator, $x^{16} + x^{12} + x^5 + 1$, factors into $(x + 1)$ times a primitive polynomial of degree 15. The multiplicative order of $x$ modulo that factor is 32 767, so any two bit errors exactly 32 767 bits apart (or a multiple of it) leave the CRC unchanged. Within 32 751 data bits (4 093 bytes) no such pair fits and every double-bit error is detected; over a 65 535-byte block, 3 932 168 of the block's 1.37 × 10¹¹ bit pairs go undetected, a fraction of 2.9 × 10⁻⁵. The script confirms it: two bits 32 767 apart flipped in the block give 0x578A, the CRC of the unflipped block. A 32-bit CRC detects the same pair. The fraction is small, and a corrupted image would usually also fail the bootloader's own check; but the ground check is the operators' independent evidence that an upload is correct, and its blind spot should be known.

> **S6-DR-22. The ground memory check cannot cover an image in one request, and its CRC-16 misses some double-bit errors over long blocks.** *Finding:* MEM_CHECK's length field is 16 bits wide (`tc_catalog.yaml`, `service_dispatch.py`), so a check covers at most 65 535 bytes although `memory_map.yaml` allows 1 048 576; a 512 KiB image needs 9 checks. Over blocks longer than 4 093 bytes the CRC-16 has Hamming distance 2: double-bit errors 32 767 bits apart are not detected (2.9 × 10⁻⁵ of all pairs in a 65 535-byte block). *Consequence:* image verification takes nine telecommands and nine reports, each a chance for a procedure error, and its error-detection guarantee is weaker than its operators may assume. *Options:* (a) widen the length field to 32 bits so the configured limit applies, and keep CRC-16 for short checks; (b) add a CRC-32 check type for image-length regions, as many missions do for software uploads; (c) keep the 16-bit field and set `max_check_bytes` to 4 093 bytes so that every check keeps Hamming distance 4, at the cost of 129 checks per image. S6 recommends (a) with (b). *Analysis:* `analysis/ch14_memory_check.py`.

### 14.6.3 After launch

Handover does not end at launch. The OBC's in-orbit telemetry (reboot counts and causes, EDAC counters, scrub progress, clock offset, temperatures) is the long-term test of the analyses in this volume: the upset rate against Chapter 7's prediction, the reboot rate against Chapter 8's assumptions, the board temperature against Chapter 13's. O1's trending (O1 Chapter 11) collects it; the hardware team should ask for it, compare it with the predictions and record the comparison, because the next OBC will be designed from those numbers.

## Summary

EOSAT-1's OBC is verified on an engineering model and two protoflight boards, from current-limited bring-up through functional, hardware-in-the-loop and fault-injection testing on the EM to environmental testing of the PFMs. A stack of bought boards is brought up first on a test-bench board that gives each board its own position with a link and a test point on every pin, one board at a time, and flies with adapter boards that pass only the backbone's core pins, isolate the rest and carry no inhibit function. Protoflight random vibration is 8.19 grms for 60 s per axis, and the protoflight thermal range is −22.6 °C to +43.0 °C, inside the proposed −40 °C to +85 °C unit rating but 2.6 K below the ground red-low limit. A zero-event radiation test bounds a cross section at 3.00/Φ at 95 % confidence, and 10 % precision needs 100 events, a few hours of proton beam per energy for a typical commercial memory. The fault-injection campaign on the integrated simulator reproduced the clock drift and the FDIR emergency on the fifth reboot exactly, confirmed the held watchdog in SAFE and the emergency on a single CAN failure, and found that a reset in the application never auto-boots (S6-DR-20) and that memory faults leave no event (S6-DR-21). The ground memory check agrees with a ground computation to the bit, but needs nine requests for an image and misses double-bit errors 32 767 bits apart (S6-DR-22). The handover package gives S7 and O1 the memory map, the watchdog contract, the boot behaviour, the time hardware and the fault-to-telemetry map, under configuration control.

## Problems

**14.1** EOSAT-1's OBC is built as an EM and two PFMs. State which of the following tests each model undergoes: random vibration, thermal vacuum, EMC, HIL fault injection, total-dose testing of the SDRAM lot.

**14.2** The thermal-vacuum test of an OBC PFM has four cycles between the protoflight plateaus of Table 14.2, a ramp rate of 1 K/min, a dwell of 2 h at each plateau and a 3 h functional test at each plateau. How long do the cycles take, excluding pump-down?

**14.3** No latch-up was seen on a commercial flash part in a heavy-ion run of 1.0 × 10⁷ ions/cm² at the highest LET. What is the 95 % upper bound on its latch-up cross section? What fluence would bound it below 10⁻⁸ cm²?

**14.4** A HIL bench steps the simulator at 1 Hz, and the interface computer sends the OBC a new gyro sample every 0.25 s by interpolation. What is the largest age of the attitude data the OBC sees, and what does that imply for testing a 4 Hz attitude control loop?

**14.5** Write a fault-injection test case for `memory_corruption` on the EM: the stimulus, the expected telemetry and events (as the documents intend), and the pass criterion.

**14.6** Using the zero-failure rule, how many injections without failure demonstrate 99.9 % correction coverage at 90 % confidence?

**14.7** List six items from Table 14.4 that S7 needs before writing its boot and fault-management code, and explain for two of them what goes wrong if the hardware team changes them later.

### Answers

**14.1** Random vibration and thermal vacuum: both PFMs. EMC: EM if its layout is identical to the PFM's, otherwise a PFM. HIL fault injection: EM. Total-dose testing: samples from the SDRAM flight lot (piece parts), neither board.

**14.2** Span 43.0 − (−22.6) = 65.6 K; one cycle has two ramps of 65.6 min and two plateaus of 5 h, about 12.2 h; four cycles about 48.7 h.

**14.3** $\sigma_{UL}$ = 3.00 / 10⁷ = 3.0 × 10⁻⁷ cm²; fluence 3.00 / 10⁻⁸ = 3.0 × 10⁸ ions/cm².

**14.4** Up to 1 s old in true simulator state, with interpolation filling in the 0.25 s samples; a 4 Hz loop sees smooth but delayed data, so the bench tests the loop's logic and modes but not its phase margin, which needs a simulator stepping at least at the loop rate.

**14.5** Stimulus: inject an uncorrectable error in SDRAM through the memory controller's test mode, in NOMINAL. Expected: reboot within 1 s, `last_reboot_cause` 3, `reboot_count` +1, `mem_errors` incremented, MEMORY_ERROR event 0x0302 then OBC_REBOOT, bootloader beacon, auto-boot within 10 s (manual 04), clock reset to the epoch. Pass: all of these within 15 s, and the application back in NOMINAL after the boot with no other parameter out of limits.

**14.6** $n = \ln(0.10)/\ln(0.999)$ = 2 301.4, so 2 302 injections.

**14.7** Memory map, memory protection and scrub, watchdog contract, boot and recovery behaviour, time hardware, bus selection. A change to the watchdog timeout or window after S7 has fixed its task periods can turn legitimate blocking into false bites or let a runaway loop escape; a change to the memory map moves the image slots and patch windows that S7's loader and O1's upload procedures address, so an upload could land in the wrong region.
