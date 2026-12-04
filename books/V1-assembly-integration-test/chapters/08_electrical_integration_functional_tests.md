# Chapter 8 — Electrical Integration and Functional Tests

> **Recommended background.** GSFC-STD-7000B (GEVS) §2.3 and Appendix B §2.3; GSFC-STD-1000 ("Gold Rules"); ECSS-E-ST-20C Rev.2 (Electrical and electronic); ECSS-E-ST-10-03C Rev.1 (Testing); ECSS-E-ST-70-41C (PUS). Chapter 2 builds the verification control document into which every functional test reports; Chapter 7 describes the EGSE and the conversion of operations cards into test procedures. S3, *Spacecraft Power Systems*, owns the power-on sequence and the bus protection ladder; S6 and S7 own the onboard computer and flight software; O1 owns the commissioning cards reused here.

Electrical integration is where a set of individually tested units becomes a spacecraft. The units have passed their acceptance tests at the supplier, the harness has been built and inspected, the flight software runs on the FlatSat, and none of that proves that the units will work together. Most integration failures are mundane: a connector pin swapped between drawing and harness, a return wire not connected, a unit whose ground reference differs from the one its neighbour assumed, a current draw higher than the datasheet because a mode was left on. Each can destroy a unit at first power-on if it is not caught before the mate.

This chapter follows the electrical integration of EOSAT-1 from the first harness check to the comprehensive performance test that will be repeated before and after every environmental test. It explains safe-to-mate checks, bonding and isolation measurements, the first power-on and the sequential power-up, the hierarchy of functional tests and how they are built from the commissioning procedures, fault-injection tests of the protection functions, flight software loading, and the accumulation of operating hours. The EOSAT-1 examples predict the bus-current profile of the sequential power-on and map how much of the 13 commissioning procedures can be run on the ground, which becomes the design of the comprehensive performance test.

## Learning objectives

By the end of this chapter, you will be able to:

1. Plan and perform safe-to-mate checks (pin-by-pin resistance, isolation, signal levels) with a break-out box
2. Run bonding, isolation and power-on tests and interpret their results against the design
3. Design a comprehensive performance test (CPT) and a reduced functional test, and decide when each is run
4. Reuse commissioning procedures as system functional tests and show what each verifies and what it cannot
5. Plan FDIR tests and failure-free operating hours for a CubeSat, and tailor the GEVS operating-time guidance with reasons

Vendor products are named in this chapter as representative examples; no endorsement is implied.

---

## 8.1 Before the first mate

### 8.1.1 Harness checks

The harness is the first item integrated and the last to be trusted. GEVS asks that harnesses be tested before they are mated to other hardware, to verify the routing of signals, impedance, isolation and overall workmanship [GEVS, §2.3.1]. For a CubeSat harness of a few dozen wires the checks are quick and mechanical, and they catch the most common class of integration error: the harness that does not match its drawing.

**Table 8.1** — Harness checks before first mate (EOSAT-1 plan).

| Check | Method | Pass criterion |
|---|---|---|
| Continuity | Pin-to-pin resistance, each conductor end to end, through break-out boxes at both ends | Below the conductor resistance plus contact allowance (for 0.5 m of AWG 24, 84.0 mΩ/m gives 42 mΩ per conductor, C8.7) |
| Wiring map | Every pin checked against the wiring list, including the absence of connection to all other pins | No open, no short, no swap |
| Isolation | Each conductor to all others and to the shield and connector shell, with an insulation tester at a low test voltage | ≥ 1 MΩ [EXTENSION V1-X19], pending the EMC plan |
| Shield continuity | Shield to connector backshell at the termination end | Continuity, single-end termination as drawn |
| Workmanship | Visual inspection of crimps, solder joints, strain relief, bend radius, labels | Workmanship standard of the project |

The continuity criterion comes from the conductor itself. With copper resistivity 1.72 × 10⁻⁸ Ω·m and the AWG diameter law, AWG 24 copper has 84.0 mΩ/m (C8.7), consistent with published wire tables. A measured value well above the computed one points to a poor crimp, the wrong gauge, or a series connection through an unexpected path.

### 8.1.2 Safe-to-mate

A safe-to-mate check proves, before two connectors are joined for the first time, that joining them will not damage either side. GSFC's Gold Rules require it for flight hardware [GSFC-STD-1000], and GEVS Appendix B tells CubeSat projects to plan interface tests from the breadboard stage onwards, pointing to the same rule [GEVS, App. B §2.3.1]. The check is done with a break-out box that brings every pin of the connector pair to a test jack, so that each pin can be measured with the other side either open or connected through the box (Figure 8.1).

![Figure 8.1](figures/out/fig_v1_08_1_safe_to_mate.png)

**Figure 8.1** — Safe-to-mate set-up with a break-out box. The harness side is mated to the box; the unit side stays open until the unpowered and powered checks pass.

The sequence has three stages:

1. **Unpowered, both sides.** Measure each pin's resistance to its return and to chassis on the harness side and on the unit side, separately. A power input that reads a few ohms to its return on the unit side is a short or an input capacitor discharging; a power input that reads open is a missing connection or an unpowered regulator. Compare with the values expected from the unit's interface control document.
2. **Powered harness, unit not mated.** Apply power to the harness through a current-limited supply and measure the voltage on every pin of the harness-side connector: the power pins at the expected voltage and polarity, every signal and spare pin at zero. This is the step that catches a power line routed to a signal pin.
3. **Mate and power.** With both stages passed, mate the connector, apply power through the same current limit, and read the current against the predicted step (§8.3). Only then remove the break-out box and mate directly.

**Table 8.2** — Safe-to-mate table for a notional S-band radio power and data connector (illustrative pin-out drawn for teaching; no supplier pin-out is used).

| Pin | Function | Unpowered, unit side | Powered, harness side, unit open | After mate |
|---|---|---|---|---|
| 1 | +Vbus (TX line) | > 1 kΩ to pin 2 (input capacitor charges) | 28.8 V ± 0.5 V to pin 2 when the line is ON; 0 V when OFF | Current within the predicted band |
| 2 | Power return | < 1 Ω to chassis via unit (if unit grounds return), else open | 0 V | – |
| 3 | +Vbus (RX, non-switchable) | > 1 kΩ to pin 2 | 28.8 V ± 0.5 V | Current 1.5 W / 28.8 V = 0.052 A ± 10 % |
| 4, 5 | Data link (differential) | 100 Ω across the pair if terminated | 0 V ± 0.1 V | Link established; packets counted |
| 6 | Spare | Open to all | 0 V | – |
| Shell | Shield | < 10 mΩ to unit case | – | – |

Every safe-to-mate needs two further precautions. The current limit is set from the expected load: for EOSAT-1's first power-on, 120 % of the step-0 load at the lowest bus voltage is 0.375 A (C8.10), so a short draws 0.375 A for the time it takes to switch off, where an unlimited bench supply would deliver several amperes. And the break-out box and the meters are themselves configuration items: calibrated, with serial numbers recorded in the as-run log, and the box's own wiring checked before use, because a miswired box gives readings that look valid and are wrong.

*[Source: GEVS §2.3.1 and App. B §2.3.1; GSFC-STD-1000]*

---

## 8.2 Bonding, grounding and isolation

Bonding is the low-resistance electrical connection between structural parts and unit cases; grounding is the deliberate connection of circuits to a reference; isolation is the deliberate absence of a connection. ECSS-E-ST-20 [ECSS-E-ST-20] sets the general requirements for bonding, grounding and isolation of spacecraft electrical systems. A CubeSat usually follows a single-point ground: the power return is tied to structure at one point, near the EPS, and every unit keeps its power return isolated from its case so that return currents do not flow through the structure.

The measurements at integration are:

- **Bonding resistance** of each unit case to the structure, and across each structural joint, with a four-wire milliohmmeter. A high value means paint or anodising under a mounting foot, a missing bonding strap, or a loose fastener.
- **Isolation** of the primary power return from structure with the single-point ground link open, and of each unit's power return from its case, with an insulation tester. A low value means an unintended ground, which creates a ground loop once the single-point link is closed.
- **Single-point ground closure**: closing the link and measuring the return-to-structure resistance at the designated point.

EOSAT-1's configuration does not define bonding and isolation values. This book proposes them as an extension, pending the EMC control plan of Chapter 11 and S3.

**Table 8.3** — Bonding and isolation criteria for EOSAT-1 (V1-X19, proposed).

| Measurement | Criterion | Instrument |
|---|---|---|
| Unit case to structure, each unit | ≤ 10 mΩ | Four-wire milliohmmeter |
| Across each structural joint in the bonding path | ≤ 10 mΩ | Four-wire milliohmmeter |
| Primary power return to structure, single-point link open | ≥ 1 MΩ | Insulation tester, test voltage ≤ 50 V |
| Each unit's power return to its case (units with isolated returns) | ≥ 1 MΩ | Insulation tester, ≤ 50 V |
| Single-point ground, link closed | ≤ 10 mΩ | Four-wire milliohmmeter |

The test voltage is kept low because CubeSat units are not designed for the insulation test voltages used on high-voltage spacecraft, and a high test voltage can damage the input protection the test is meant to verify. Every isolation measurement is repeated after each environmental test that could have moved a harness against structure: vibration, and thermal cycling.

---

## 8.3 First power-on and sequential power-up

The first application of power to the integrated spacecraft is a hazardous operation in the sense of Chapter 6 §6.2.4: a written procedure, a current-limited supply, hold points and the quality representative present. EOSAT-1 powers up in the order of its LEOP and commissioning cards, so that the ground power-up rehearses the flight power-up and the expected telemetry is the expected telemetry in orbit.

### Worked example 8.1 — EOSAT-1 sequential power-on current profile

**Question.** What bus current should the EGSE and the telemetry show after each step of EOSAT-1's ground power-on, and what pass band should each step have?

**Inputs.** Line powers from `eps.yaml`: OBC 6.0 W (non-switchable), S-band receive chain 1.5 W (non-switchable), transmitter 5.0 W at the LOW tier and 11.0 W at the HIGH tier, payload 2.4 W in standby and 5.5 W imaging, FPA cooler 15.0 W. AOCS suite power by mode from `aocs.yaml control.modes`: OFF 1.0 W, DETUMBLE 4.0 W, NOMINAL 9.0 W, FINE_POINT 15.0 W. Bus voltage nominal 28.8 V; range 24.0 V (empty battery) to the 33.4 V cap (`eps.yaml`). The step order follows LEOP-007 and then COM-004, COM-009, COM-010 and COM-012. Heater lines stay off at room temperature, as LEOP-007 step 2 requires (each heater only if its zone needs heat).

**Method.** EOSAT-1's loads are regulated converters, which draw constant power: the current is $I = P/V$, so it rises as the bus falls. Sum the powers cumulatively in step order and divide by the bus voltage at 28.8 V for the prediction, and at 24.0 V and 33.4 V for the envelope. The pass band on each step is ±10 % of the predicted power (assumption), wide enough for converter efficiency variation and telemetry resolution, narrow enough to catch a unit drawing a mode it should not be in.

**Result.**

**Table 8.4** — Predicted bus load and current for EOSAT-1's ground power-on (C8.1.0–C8.1.9).

| Step | Action (card) | Load (W) | Current at 28.8 V (A) | at 24.0 V (A) | at 33.4 V (A) |
|---|---|---|---|---|---|
| 0 | Separation switches released: OBC + S-band receiver | 7.5 | 0.260 | 0.312 | 0.225 |
| 1 | Transmitter on, LOW tier, into RF load (LEOP-004 state) | 12.5 | 0.434 | 0.521 | 0.374 |
| 2 | AOCS suite line on, MODE_OFF (LEOP-007 step 3) | 13.5 | 0.469 | 0.562 | 0.404 |
| 3 | DETUMBLE (LEOP-007 step 5) | 16.5 | 0.573 | 0.688 | 0.494 |
| 4 | Wheels enabled, NOMINAL (COM-004) | 21.5 | 0.747 | 0.896 | 0.644 |
| 5 | Payload line on, STANDBY (COM-009) | 23.9 | 0.830 | 0.996 | 0.716 |
| 6 | FPA cooler on (COM-010) | 38.9 | 1.351 | 1.621 | 1.165 |
| 7 | FINE_POINT (COM-012 step 1) | 44.9 | 1.559 | 1.871 | 1.344 |
| 8 | Payload IMAGING (COM-012 step 4) | 48.0 | 1.667 | 2.000 | 1.437 |
| 9 | Transmitter HIGH tier for dump (COM-012 step 8) | 54.0 | 1.875 | 2.250 | 1.617 |

*[Source: `analysis/ch08_electrical.py`; EOSAT-1 `eps.yaml`, `aocs.yaml`, `procedures/leop/sequential_power_on.md`]*

![Figure 8.2](figures/out/fig_v1_08_2_power_on.png)

**Figure 8.2** — Expected bus current during EOSAT-1's sequential power-on: prediction at 28.8 V with its ±10 % pass band, and the currents at 24.0 V and 33.4 V. Data from `analysis/out_v1b/ch08_profile.json`.

The step-0 pass band at 28.8 V is 0.234–0.286 A (C8.4). The steady ground configuration after step 5, with the transmitter on continuously at the LOW tier and the payload in standby, is 23.9 W (C8.2). The full-load step 9 is 1.88 times the 28.8 W load that `eps.yaml` uses as its nominal sizing figure (C8.3); on the ground the power SCOE supplies it, and the EGSE supply's current limit for that step is 2.70 A (C8.9).

**Checks.** The simulator's own power budget tool (`sim/tools/power_budget.py --profile nominal`) reports an orbit-average nominal load of 22.6 W at the worst-generation beta angle, with the transmitter at an orbit-average 3.77 W because it transmits only during contacts. Replacing the continuous 5.0 W transmitter in the 23.9 W ground figure with the 3.77 W orbit average gives 22.67 W, which agrees with the tool to within its rounding. The step increments can be checked one by one against the configuration: step 6 adds exactly the cooler's 15.0 W; step 7 adds the 6.0 W difference between FINE_POINT and NOMINAL. Dimensionally, W/V = A.

**Line currents against their limits.** Each switchable line has over-current limits in `mcs/limits.yaml`. The worst case is the lowest bus voltage, where constant-power loads draw the most current.

**Table 8.5** — Worst-case line currents at 24.0 V against the MCS over-current limits (C8.5.0–C8.5.7).

| Line (parameter) | Load (W) | Current at 24.0 V (A) | Yellow / red high (A) | Margin to yellow |
|---|---|---|---|---|
| OBC (0x0118) | 6.0 | 0.250 | 1.8 / 2.0 | +620 % |
| TTC RX (0x0119) | 1.5 | 0.062 | 0.25 / 0.3 | +300 % |
| TTC TX, HIGH (0x011A) | 11.0 | 0.458 | 0.9 / 1.0 | +96 % |
| Payload, IMAGING (0x011B) | 5.5 | 0.229 | 2.2 / 2.5 | +860 % |
| FPA cooler (0x011C) | 15.0 | 0.625 | 0.8 / 1.0 | +28 % |
| Battery heater (0x011D) | 8.0 | 0.333 | 0.4 / 0.5 | +20 % |
| OBC heater (0x011E) | 4.0 | 0.167 | 0.25 / 0.3 | +50 % |
| AOCS suite, FINE_POINT (0x011F) | 15.0 | 0.625 | 0.7 / 0.8 | +12 % |

The AOCS suite line has the smallest margin: 12 % to its yellow limit at 24.0 V in FINE_POINT (C8.6). In flight the bus does not reach 24.0 V in normal operation, because the EPS enters safe mode at 27.7 V (`simulation.yaml eps.bus_protection.eps_safe_v`), where the margin is 29 % (C8.6b). But the power-on test is run on a power SCOE that can be set to any voltage, the steady-state mode powers in `aocs.yaml` are averages, and a wheel spin-up or a magnetorquer pulse at the same time as a FINE_POINT entry raises the instantaneous current above the average.

> **Design-review finding V1-DR-10.** The AOCS suite line (0x011F) yellow-high of 0.7 A leaves 12 % above the FINE_POINT average current at 24.0 V and 29 % at the 27.7 V EPS-safe level; transients from wheel spin-up are not covered by the average.
> **Options.** (a) Measure the AOCS line current during COM-004 wheel spin-up and COM-005 mode transitions on the FlatSat, then set the yellow limit from the measured peak plus a stated margin. (b) Add a validity condition or a persistence filter to the limit check so that transients shorter than a stated time do not alarm. (c) Keep the limit and accept transient yellow alarms during AIT, documented in the AIT limit set.
> **Recommendation.** (a), with (b) if the measured transients justify it; owners S4 (AOCS power) and S3 (protection levels). The ground power-on test at 24.0 V is the place to measure it.

**Harness drop.** At the HIGH-tier transmitter current of 0.458 A at 24.0 V, a 0.5 m AWG 24 supply and return pair drops 39 mV (C8.8), negligible against the bus. The calculation is still worth making for each line during harness design, because the same arithmetic for a heater line on a long, thin harness can produce a drop that matters.

---

## 8.4 Functional and performance tests

### 8.4.1 CPT, LPT and RFT

A functional test shows that the spacecraft does what it is supposed to do; a performance test shows how well. In practice the two are combined into a small hierarchy of test types, run at different depths and frequencies through the campaign.

GEVS defines the **comprehensive performance test (CPT)** as a detailed demonstration that the hardware and software meet their performance requirements within allowable tolerances, conducted on each hardware element after each stage of assembly [GEVS, §2.3.2]. The **limited performance test (LPT)** is run before, during and after environmental tests, as appropriate, to show that functional capability has not been degraded, and wherever a CPT is not warranted or practicable [GEVS, §2.3.3]. For CubeSats, GEVS Appendix B notes that CPTs are generally run once before environmental testing as a baseline and may need to be descoped [GEVS, App. B §2.3.2]. ECSS-E-ST-10-03 uses the terms full functional test and reduced functional test for the same pair of ideas [ECSS-E-ST-10-03].

**Table 8.6** — Functional test types and their use on EOSAT-1.

| Test (ECSS term / NASA term) | Content | When on EOSAT-1 | Duration |
|---|---|---|---|
| Full functional test / CPT | Every function and mode, every redundant path, performance against requirements | Baseline after integration; after the full environmental sequence; before shipment | 6.9 h estimated (C8.14) |
| Reduced functional test / LPT | Power-up, each subsystem alive and in its main mode, key performance parameters, link at each rate tier | Before and after each vibration axis; at TVAC plateaus other than the first hot and cold; after transport | < 2 h |
| Aliveness or health check | Power-up, housekeeping nominal, basic command response | Daily during integration; at the launch site | 15–30 min |
| Special performance tests | Specific measurements: power balance with SAS orbit profile, RF performance, imager focus | As the VCD requires (Chapters 11–13) | Per test |

The design rule for the reduced test is that it must detect the failures the environmental test could cause. Vibration can break a solder joint, unseat a connector or crack a crystal; thermal cycling can open an intermittent joint. A reduced test that powers every line, reads every unit's housekeeping and exercises every data interface detects a broken harness or a dead unit, which is what matters after vibration, without repeating the hours of performance measurement. Problem 6 asks for the design of a reduced test under 2 hours.

### 8.4.2 From commissioning cards to system tests

EOSAT-1 has 13 commissioning procedures (COM-001 to COM-013) that check out every subsystem in orbit and end with the declaration of nominal operations (`procedures/procedure_index.yaml`). They are the natural source of the system functional tests: they exercise every unit in its flight modes with the flight commands, and every step has a verification. Running them on the ground validates them as procedures (ECSS-E-ST-70 system validation, Chapter 13) and tests the spacecraft at the same time.

### Worked example 8.2 — Ground coverage of the commissioning procedures as the CPT

**Question.** How much of EOSAT-1's commissioning sequence can be run on the ground, with what equipment, and how long would a CPT built from it take?

**Inputs.** The 13 commissioning procedure files; the EGSE and stimuli of Chapter 7 (§7.1.1); unit times for execution (assumptions stated below).

**Method.** Parse each procedure into its steps (`### Step` headings) and count the `**TC:**` and `**Verify:**` lines in each step. Classify each step:

- **G**, runnable on the bench with the EGSE as it is (power SCOE as a fixed supply, umbilical and RF SCOEs, check-out terminal);
- **S**, runnable on the ground with a stimulus or environment: the solar array simulator for power steps; star, GPS or optical stimuli for sensor and payload steps; a Helmholtz cage for magnetic steps; hardware-in-the-loop sensor stimulation for closed-loop AOCS modes; the TVAC chamber for cooler steps that need vacuum;
- **O**, orbit only: steps that need the real orbit geometry, a real Earth scene, multiple ground stations or a real eclipse with the real thermal environment.

Estimate the CPT duration from 60 minutes of set-up, 1 minute per telecommand and 0.5 minute per verification (assumptions) over the G and S steps.

**Result.**

**Table 8.7** — Ground coverage of EOSAT-1's commissioning sequence (C8.11–C8.14).

| Quantity | Value |
|---|---|
| Steps in COM-001 to COM-013 | 112 |
| Bench (G) / with stimulus (S) / orbit only (O) | 76 / 28 / 8 |
| Telecommand lines / verify lines in G and S steps | 215 / 275 |
| Estimated CPT duration | 6.9 h |

![Figure 8.3](figures/out/fig_v1_08_3_cpt.png)

**Figure 8.3** — Ground coverage of the 13 commissioning procedures. Data from `analysis/out_v1b/ch08_cpt.json`, parsed from the procedure files with the classification in `analysis/ch08_electrical.py`.

Of the 112 steps, 76 (68 %) can be run on the bench with the EGSE alone, 28 (25 %) need a stimulus or an environment, and 8 (7 %) can only be run in orbit. The orbit-only steps are the RSSI-against-elevation profile and multi-station verification of COM-006, the cooler's behaviour through a real eclipse in COM-010, the calibration-site overpass and images of COM-011, the first-light assessment of COM-012, and the hand-over step of COM-013. These eight steps, with the tests they imply, go into the verification control document as items closed in commissioning, and the list goes to the operations team as part of "what was not tested" (Chapter 15).

COM-005, the AOCS mode transitions, is the procedure most dependent on stimulus: 7 of its 8 steps need closed-loop attitude control, which on the ground means either a hardware-in-the-loop set-up that feeds simulated sensor data to the OBC, or running the transitions open-loop with the actuators commanded but no real dynamics. EOSAT-1's plan uses the simulator as the dynamics model in a hardware-in-the-loop arrangement for the FlatSat, and an open-loop functional check on the protoflight model.

The estimated duration of 6.9 h is about one working day, which fits GEVS Appendix B's description of a CPT run once as a baseline. A CPT repeated after each environmental test at this length is affordable for EOSAT-1; one that took several days would push the project towards using the reduced test at points where the full test is needed.

**Checks.** The step counts are made by parsing the procedure files, with an assertion that each procedure's number of steps equals the number of classification tags, so a procedure edited after this analysis stops the script with an error and cannot be miscounted unnoticed. The classification sums to 112. The duration estimate scales linearly with the unit times; doubling the verification time to 1 minute raises it by 2.3 h, which does not change the conclusion that the CPT fits in a long day.

### 8.4.3 Performance tests by subsystem

The CPT verifies functions; some performance requirements need dedicated measurements. Table 8.8 lists the ones EOSAT-1 makes at system level and where they are described.

**Table 8.8** — EOSAT-1 system-level performance measurements.

| Subsystem | Measurement | Equipment | Chapter |
|---|---|---|---|
| EPS | Power balance over a simulated orbit; array input from SAS with BOL and EOL curves; battery charge and discharge | SAS, battery unit | 8 (COM-001 S steps) |
| TT&C | Transmit power and frequency at each tier; receiver sensitivity; bit-error rate; frame and packet throughput | RF SCOE, calibrated attenuators | 11, 13 |
| AOCS | Sensor polarity and phasing; actuator polarity; wheel speed response; magnetorquer dipole | Helmholtz cage, rotation fixture, stimuli | 12 |
| Payload | Dark frames, flat field, focus and modulation transfer at a collimator; FPA cooler pull-down in vacuum | Integrating sphere, collimator, TVAC | 10, 13 |
| OBDH | CPU load, memory, watchdog, mode excursions, software upload | Check-out terminal | 8 (COM-007, NOM-006) |
| TCS | Heater function and thermostat set points; thermal balance | TVAC | 10 |

---

## 8.5 FDIR and fault-injection tests

EOSAT-1's onboard fault detection, isolation and recovery (FDIR) is configured in `subsystems/fdir.yaml`, `fdir/fault_propagation.yaml` and the onboard monitoring definitions, with the bus protection ladder set in `simulation.yaml`: under-voltage at 28.4 V (load shed begins), EPS safe mode at 27.7 V, AOCS safe mode at 26.1 V, and the under-voltage cascade at 25.9 V. FDIR has to be tested because a protection function that has never run on the hardware is only a design claim; it has to be tested carefully because a protection function acts on the spacecraft, and some of its actions cannot be undone on flight hardware without cost.

The EOSAT-1 approach uses three levels:

1. **On the simulator**, every FDIR case in the failure catalogue is injected with the failure manager, and the onboard response and the operations response (the contingency card) are run end to end. Nothing is at risk, so this is where the destructive and the hard-to-recover cases are tested: total power failure, OBC reboot, loss of attitude.
2. **On the FlatSat**, the cases whose detection and response can be exercised without damage are repeated on engineering hardware: under-voltage by lowering the bench supply, over-current by switching in a resistive load, watchdog by suspending the software, communication loss by disconnecting the RF path.
3. **On the protoflight model**, only the cases that verify the flight wiring and the flight configuration of the protection, done by methods that stimulate the detection without stressing the hardware.

COM-008 shows the third level in practice. Its step 4 tests the load-shed latch by command: it sends `EPS_EMERGENCY_LOAD_SHED(stage=1)`, verifies that the shed stage latches, that the event is reported and that the payload line is off, then clears the latch and verifies that nothing is re-powered automatically. It deliberately does not command stages 2 or 3, because stage 3 sheds the transmitter and drops the link. On the ground the same reasoning holds with a different reason: the link is a cable, but the test of stage 3 belongs on the FlatSat.

### What a fault-injection test may not do to flight hardware

The EOSAT-1 under-voltage load shed is triggered by the bus falling below 28.4 V. On the protoflight model, there are two ways to make that happen. One is to discharge the flight battery until the bus falls, which consumes a charge cycle of the flight battery at a high depth of discharge, depends on the battery's real state and temperature, and leaves the spacecraft with a nearly empty battery that must then be recharged under supervision. The other is to replace the battery's contribution with the power SCOE through the umbilical, with the battery isolated, and lower the SCOE voltage through the protection levels in steps, verifying the onboard response at each. The second method tests the detection thresholds, the shed order and the events, which is what the requirement is about, without spending battery life. The rules for EOSAT-1's fault-injection tests on the protoflight model are therefore:

- no test that discharges the flight battery below the state of charge allowed by S3's battery rules;
- no test that operates a one-shot device (burn wires, the UHF antenna release) except the planned deployment tests of Chapter 12, which have their own consumable replacement plan;
- no test that runs a unit outside its rating, including thermal faults induced by disabling heaters in vacuum;
- no test that depends on the flight software being modified for the test; if a test hook is needed, it is part of the flight software baseline and is verified as inhibited at the end of the campaign.

Problem 4 asks for the design of the under-voltage test.

---

## 8.6 Flight software loading and configuration

The flight software is loaded on the OBC during integration, first on the FlatSat, then on the protoflight model, and reloaded each time a new version is released. S7 owns the software verification; AIT owns the load procedure, the configuration record and the system-level tests that the software must pass in its flight configuration.

The load uses the same path as an in-orbit upload where possible. EOSAT-1's software upload card, NOM-006, uploads a patch or a full application image, verifies it by checksum comparison and activates it with an explicit boot command; it records the software version before and after (`obdh.sw_version`, 0x030B) and requires a GO/NO-GO at each gate. Running NOM-006 through the umbilical or the RF SCOE for every ground software load does three things at once: it loads the software, it validates the upload procedure on the flight hardware, and it measures the upload time at each link rate, which operations will need.

The configuration record for each load contains the software version and its build identifier, the checksum of the image, the onboard configuration tables loaded with it (for example monitoring definitions and event-action tables), the date, and the procedure run identifier. On a CubeSat, the OBC has one application image and no boot-bank selection (NOM-006 states that the previous image is not retained on board), so a failed load on the ground is recovered through the bootloader path, which should itself be tested once on the FlatSat. The software tested in the environmental campaign must be the software that flies, or the differences must be analysed and the affected tests repeated. A late software change that alters a mode transition or a protection threshold makes the CPT that preceded it out of date for that function.

---

## 8.7 Operating hours and burn-in

Electronic failures are most frequent early in life, so a spacecraft that has operated for some hundreds of hours on the ground without failure has shown that it is past the period in which most workmanship defects appear. GEVS sets a baseline of 1000 hours of operating time on all flight electronic hardware before launch, with the last 350 hours of operation failure-free at the end of the verification programme; the 350-hour demonstration should include at least 200 hours in vacuum, and 100 hours each at the hot and cold dwell temperatures, and the guideline times should be tailored up or down according to hardware class and mission duration [GEVS, §2.3.4]. For CubeSats, GEVS Appendix B notes that the Gold Rules allow fewer than 1000 hours for class D missions and below, and suggests investigating alternatives such as a 500-hour burn-in at elevated temperature [GEVS, App. B §2.3.4].

**Table 8.9** — Powered hours accumulated in EOSAT-1's AIT campaign (assumed schedule; C8.15–C8.19).

| Activity | Powered hours |
|---|---|
| Bench integration and safe-to-mate power-ons (15 days × 6 h) | 90.0 |
| CPTs (4 off) | 27.5 |
| LPTs around vibration (6 off, 2 h) | 12.0 |
| TVAC powered (90 % of the 144 h chamber time of Chapter 10) | 129.7 |
| EMC and RF self-compatibility | 16.0 |
| Deployment, mass properties, alignment | 8.0 |
| System validation and end-to-end tests | 48.0 |
| Launch-site checks | 6.0 |
| **Total** | **337** |

The campaign accumulates 337 powered hours (C8.16), 0.34 of the GEVS 1000-hour baseline and 0.96 of the 350-hour failure-free window (C8.17), with vacuum hours amounting to 0.65 of the 200-hour in-vacuum share (C8.18). Adding a 500-hour elevated-temperature burn-in brings the total to 837 hours (C8.19).

The numbers lead to a tailoring decision, and the decision has to be recorded with its rationale, whichever way it goes.

> **Design-review finding V1-DR-11.** EOSAT-1's planned campaign accumulates 337 powered hours, below the GEVS 2.3.4 baseline of 1000 hours and the 350-hour failure-free window, with 130 hours in vacuum against the 200-hour guideline. No tailoring rationale is recorded.
> **Options.** (a) Record a class D tailoring under the Gold Rules allowance, with the rationale (protoflight approach, commercial units with supplier screening, three-year design life) and the risk accepted, and require the last 100 hours of system operation to be failure-free. (b) Add a 500-hour burn-in at elevated temperature (GEVS App. B), on the FlatSat engineering units and on the protoflight model in a thermal chamber at ambient pressure, bringing the total to 837 hours. (c) Extend the TVAC dwell to reach the 200-hour vacuum figure, at 70.3 hours (2.9 days) of extra chamber time (C8.18b).
> **Recommendation.** (a) with a failure-free requirement on the final 100 hours, plus (b) for the units in category C of V1-X01 (imager, cooler, propulsion electronics, OBC), whose heritage is weakest. Owner of the decision: the project's product assurance (D4) at the test readiness review for the environmental campaign.

Counting hours requires a record. The check-out terminal's archive gives power-on and power-off times for every session; the as-run logs give the configuration; a failure during the failure-free window restarts the window from the repair. The record is part of the end-item data package delivered at the acceptance review (Chapter 14).

*[Source: GEVS §2.3.4 and App. B §2.3.4; campaign hours are assumptions in NUMBERS_ch08]*

---

## Summary

| Topic | Main points |
|---|---|
| Harness | Continuity, wiring map, isolation, shield, workmanship before mate; AWG 24 copper 84.0 mΩ/m |
| Safe-to-mate | Break-out box; unpowered both sides, powered harness with unit open, then mate under current limit (0.375 A for EOSAT-1's step 0) |
| Bonding and isolation | Single-point ground; proposed ≤ 10 mΩ bonds and ≥ 1 MΩ isolation at ≤ 50 V (V1-X19); repeated after vibration and cycling |
| Power-on | Constant-power loads, I = P/V; steps from 7.5 W (0.260 A) to 54.0 W (1.875 A) at 28.8 V; ground nominal 23.9 W agrees with the power-budget tool's 22.6 W orbit average |
| Line limits | AOCS suite line has 12 % margin to yellow at 24.0 V, 29 % at 27.7 V (V1-DR-10) |
| Functional tests | CPT/full functional, LPT/reduced functional, aliveness; commissioning cards give 112 steps: 76 bench, 28 with stimulus, 8 orbit-only; CPT about 6.9 h |
| FDIR | Simulator for all cases, FlatSat for safe injections, protoflight only by stimulating detection; never spend flight battery life or one-shot devices |
| Flight software | Load with NOM-006 through the flight path; record version, checksum, tables; fly what was tested |
| Operating hours | 337 h planned against GEVS 1000/350/200 h; tailor with a recorded rationale and a burn-in for category C units (V1-DR-11) |

---

## Problems

1. **Safe-to-mate table.** An S-band radio connector has the following notional pin-out: 1 +Vbus switched (TX), 2 +Vbus unswitched (RX), 3 power return, 4 and 5 RS-422 TX pair, 6 and 7 RS-422 RX pair, 8 enable line (3.3 V logic, active high), 9 spare, shell to shield. Write the safe-to-mate table with the expected reading at each of the three stages, including the expected current after mate with the transmitter at the LOW tier.

2. **Power-on prediction.** Predict the bus current after each of steps 0 to 3 of Table 8.4 at 28.8 V, and give the pass band for step 3 at ±10 %. If step 3 reads 0.70 A, list three possible causes and the telemetry you would check for each.

3. **Ground limits of commissioning.** From Worked example 8.2, name the commissioning steps that cannot be run on the ground and say why. For two of them, propose a ground test that verifies part of what the step verifies, and state what is left for orbit.

4. **Under-voltage test.** Design a fault-injection test for the under-voltage load shed on the protoflight model. State the configuration (battery, power SCOE, lines on), the voltage steps, the expected response at each protection level from `simulation.yaml`, and what the test must not do to flight hardware.

5. **Operating hours.** Using Table 8.9, compute the campaign hours as a fraction of the GEVS 1000-hour baseline. If a failure occurs and is repaired after 250 hours, how many further failure-free hours are needed to meet a 100-hour failure-free requirement at the end of the campaign, and how does that change the plan?

6. **Reduced functional test.** A CPT takes 6.9 h. Design a reduced test under 2 h that still detects a broken harness after vibration. With the unit times of Worked example 8.2 (30 min set-up, 1 min per telecommand, 0.5 min per verification), how long is a test with 20 telecommands and 30 verifications?

7. **Line limit.** Show that the FPA cooler line at 24.0 V draws 0.625 A, and compute the margin to its yellow limit at the 27.7 V EPS-safe level. Would you change the limit?

### Answers

1. Open answer; after mate with TX at LOW: TX line 5.0 W / 28.8 V = 0.174 A and RX line 1.5 W / 28.8 V = 0.052 A, each ±10 %. Signal and spare pins must read 0 V with the unit open; the enable line must read its idle state.
2. 0.260, 0.434, 0.469, 0.573 A (P8.2); step 3 band 0.516–0.630 A (P8.2b). 0.70 A (about 20 W) suggests an extra 3.7 W (P8.2c): a heater line on (check 0x0115, 0x0116 and the heater status), the AOCS in a higher-power mode than DETUMBLE (check 0x020F mode and 0x02C8 AOCS power), or the transmitter at HIGH instead of LOW (check the rate tier and 0x011A).
3. The eight orbit-only steps listed in §8.4.2. Example: COM-006 RSSI against elevation can be partly verified by measuring receiver input against attenuator setting on the RF SCOE (sensitivity curve), leaving the antenna pattern and the real path for orbit.
4. Open answer: battery isolated, power SCOE through the umbilical, lower the bus from 29.0 V in 0.1 V steps; expect shed stage start at 28.4 V, EPS safe at 27.7 V, AOCS safe at 26.1 V, cascade at 25.9 V; stop above any level whose action is destructive or irreversible; never discharge the flight battery or operate one-shot devices.
5. 337 h, 34 % (P8.5). After a repair at 250 h, the failure-free count restarts: at least 100 h must follow, so the plan must schedule at least 100 h of powered operation after the last repair, which with 87 h left in the schedule needs about 13 h extra (for example a longer end-to-end test or a burn-in).
6. 1.08 h (P8.6). The design should power every line, read every unit's housekeeping, exercise every data interface and the RF link at each tier, and include the isolation measurement of §8.2.
7. 15.0 W / 24.0 V = 0.625 A; at 27.7 V, 0.542 A, margin to the 0.8 A yellow 48 %. No change needed: the cooler draws constant power with no large spin-up transient, unlike the AOCS line.

---

## References

1. NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021, §2.3 and Appendix B. https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf [GEVS]
2. NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 19 August 2025. [GSFC-STD-1000]
3. ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. [ECSS-E-ST-20]
4. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [ECSS-E-ST-10-03]
5. ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024. [ECSS-E-ST-10-24]
6. ECSS, *Space engineering — Telemetry and telecommand packet utilization*, ECSS-E-ST-70-41C, 15 April 2016. [ECSS-E-ST-70-41]
7. ECSS, *Space engineering — Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009. [ECSS-E-ST-35]
8. ECSS, *Space engineering — Ground systems and operations*, ECSS-E-ST-70C, 31 July 2008. [ECSS-E-ST-70]
