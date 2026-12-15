# Chapter 1 — The electrical power system and its requirements

> **Recommended background.** D1, *Concurrent Spacecraft Design*, chapters 5 (requirements), 8 (budgets and margin policy) and 9 (power and thermal); ECSS-E-ST-20C Rev.2 §5 [ECSS-E-ST-20]; ECSS-E-ST-10-02C Rev.1 on verification methods [ECSS-E-ST-10-02]. The EOSAT-1 configuration used throughout is in `sim/configs/eosat1/`.

Every other subsystem on a spacecraft assumes that electricity is there when it is wanted, at a voltage it can use, and that a fault somewhere else will not take it away. The electrical power system (EPS) is the subsystem that makes those assumptions true. It is also the subsystem whose failure ends a mission most completely: a spacecraft with a broken payload can still be commanded and diagnosed, while a spacecraft with a flat battery and no array power is silent. This chapter sets out what an EPS does, how the European and US standards organise the work, how mission needs become a small set of power requirements that can be verified, why power systems fail, and how EOSAT-1's EPS is built and modelled. Chapter 2 then starts the physics with the Sun and the orbit.

## Learning objectives

By the end of this chapter you will be able to:

1. State the functions of a spacecraft EPS (generate, store, condition, distribute, monitor, protect) and map them to the clauses of ECSS-E-ST-20C Rev.2 §5.
2. Distinguish power requirements from energy requirements, and compute both for a spacecraft load profile.
3. Derive EPS requirements from the mission, the concept of operations and the other subsystems, and write power requirements that can be verified by test, analysis, review of design or inspection.
4. Draw EOSAT-1's EPS block diagram with its lines, protection and telemetry points.
5. Explain, with open failure data, why the EPS figures so often in early small-satellite losses.

---

## 1.1 What the power system must do

### 1.1.1 Functions and boundaries

An EPS **generates** electrical power, almost always from a solar array in Earth orbit. It **stores** energy for the periods when generation is absent or short of demand: eclipse, attitude manoeuvres that point the array away from the Sun, and the hours after separation before the array is deployed. It **conditions** power, which means converting the array's output to a form the battery and the bus can accept, controlling charge, and holding the bus within its voltage window. It **distributes** power to the loads through switched and unswitched lines. It **monitors** voltages, currents, temperatures and the battery state of charge, and reports them as telemetry. It **protects**: against over-current on a line, under-voltage on the bus, over-charge and over-temperature of the battery, and against a fault in one load propagating to the rest of the spacecraft.

Figure 1.1 draws these functions as blocks. The solid arrows are the power path; the dashed arrows are monitoring and control.

![Figure 1.1](figures/out/fig_s3_01_1_eps_blocks.png)

**Figure 1.1** — Functional block diagram of a spacecraft EPS. Generation, conditioning and distribution form the power path to the loads; storage exchanges energy with the bus in both directions; monitoring and protection observe every block and act through the distribution switches and the on-board fault management.

The boundary of the EPS has to be drawn explicitly, because the interfaces are where responsibility gets lost. On EOSAT-1 the EPS owns the array cells and their harness to the converter, the maximum power point tracker (MPPT), the battery and its heater line, the power distribution module (PDM) with its switches and over-current trips, and the EPS housekeeping electronics. It does not own the solar array drive mechanism (an AOCS actuator that the EPS powers and whose pointing it depends on), the thermal design of the battery compartment (a TCS responsibility that sets the battery's temperature), or the fault management software that reacts to EPS alarms (an OBDH function that reads EPS telemetry). Each of those boundaries carries a requirement in both directions, and §1.3 shows how they are written.

### 1.1.2 Power, energy and the difference between them

Power is a rate: the watts a load draws or the array delivers at an instant. Energy is the integral of power over time: the watt-hours drawn over an orbit, an eclipse or a pass. The two sets of requirements size different parts of the EPS. Peak power sizes the converters, the distribution switches, the harness and the battery's discharge current. Orbit-average power and eclipse energy size the array and the battery capacity.

EOSAT-1 shows how far apart the two can be. Its nominal orbit-average load, computed by the simulator's power-budget tool from the unit powers in the configuration, is 22.9 W [NUMBERS H4.3]. During an imaging pass over a ground station the spacecraft may have, at the same instant, the on-board computer (6 W), the receiver (1.5 W), the transmitter at its HIGH data-rate tier (11 W), the imager in its imaging mode (5.5 W), the focal-plane cooler (15 W), the AOCS in fine pointing (15 W) and the battery heater (8 W) all on. That sum is 62.0 W, 2.71 times the orbit average. On the unregulated battery bus the current for this peak is 2.58 A at the bottom of the voltage window (24.0 V) and 1.85 A at the top (33.6 V). The distribution and the battery must carry the current at the low voltage, because constant-power loads draw more current as the bus falls.

The same spacecraft uses 36.1 Wh per 94.5-minute orbit at the nominal load, and 13.3 Wh during the longest eclipse of the year (34.9 minutes). The battery's 100 Wh nameplate is therefore discharged by 13.3 % in a nominal eclipse [NUMBERS H5.1, H5.2]. That depth of discharge, repeated 5566 times a year, governs battery life (Chapter 6). The 62 W peak, by contrast, matters to the battery only through its current and to the energy budget only through how long it lasts.

A useful habit is to write every load in two columns: its power when on, and its energy per orbit. A cooler that draws 15 W for 20 minutes per orbit costs 5 Wh; a 1.5 W receiver that is never off costs 2.4 Wh per orbit. The cooler is the larger power problem and the smaller energy problem.

### 1.1.3 The EPS in the system

The EPS has interfaces with every subsystem, and several of them run both ways.

- **AOCS.** The attitude sets the angle between each array face and the Sun, so the AOCS mode determines generation (Chapter 2). The solar array drive (SADA) is an AOCS-commanded mechanism powered by the EPS. The AOCS is also one of the largest loads, from 4 W in coarse Sun pointing to 15 W in fine pointing on EOSAT-1 (`aocs.yaml`, `control.modes`).
- **TCS.** Array temperature sets cell voltage and power (Chapter 3); battery temperature sets capacity, resistance and the allowed charge rate (Chapter 6). The battery and on-board computer heaters are EPS loads switched on PDM lines 5 and 6. All the electrical power the spacecraft uses ends as heat that the TCS must reject.
- **OBDH.** The on-board computer commands the PDM switches, runs the fault detection, isolation and recovery (FDIR) logic that reacts to EPS alarms, and stores and forwards EPS telemetry. Its own line is one of the two that can never be switched off.
- **TT&C.** The receiver is the other unswitched line, so that the spacecraft can always be commanded. The transmitter is the largest switchable load during passes.
- **Payload.** The imager and its cooler are the loads that the energy budget must accommodate, and the first lines the EPS sheds when the bus voltage falls.

A compact way to record these interfaces is the EPS row and column of the spacecraft N² matrix (D1, chapter 8). Problem 3 asks you to build it.

---

## 1.2 Standards and practice

### 1.2.1 The ECSS E-20 family

The European standard for spacecraft electrical engineering is ECSS-E-ST-20C Rev.2, *Electrical and electronic* [ECSS-E-ST-20]. Its clause 5 covers the power system and is the spine of this book. It asks for power and energy budgets with margins (§5.2), for computation of the array's current–voltage characteristic at beginning and end of life (§5.5), for battery design and safety (§5.6), for bus regulation, charge and discharge management, under- and over-voltage protection and converters (§5.7), for distribution and protection (§5.8), and for verification (§5.11). Two of its budget requirements recur throughout this book: the power budget must close with a system margin when one array string has failed, and the battery must tolerate the failure of one cell (§5.2.2.2 and §5.6.2) [ECSS-E-ST-20].

*[Source: ECSS-E-ST-20C Rev.2 §5, as recorded in this volume's SOURCES.md.]*

Around it sit more specialised standards: ECSS-E-ST-20-08 on photovoltaic assemblies and components [ECSS-E-ST-20-08], ECSS-E-ST-20-20 on the electrical interface between the power supply and its users [ECSS-E-ST-20-20] with its guidelines handbook [ECSS-E-HB-20-20], ECSS-E-ST-20-07 on electromagnetic compatibility [ECSS-E-ST-20-07], ECSS-E-ST-20-06 on spacecraft charging [ECSS-E-ST-20-06], and the Li-ion battery testing handbook ECSS-E-HB-20-02 [ECSS-E-HB-20-02]. The ECSS training course on the E-20 series maps how these documents fit together [ECSS-course-E20]. System-level budgets and margin policy are in ECSS-E-ST-10 [ECSS-E-ST-10], and the verification methods used in §1.3 are those of ECSS-E-ST-10-02 [ECSS-E-ST-10-02].

Table 1.1 maps the six EPS functions to the clauses that govern them and to the chapters of this book.

**Table 1.1** — EPS functions, the ECSS clauses that govern them, and where this book treats them.

| Function | ECSS-E-ST-20C Rev.2 and related | Chapters |
|---|---|---|
| Generate | §5.5 power generation, I(V) at BOL/EOL; ECSS-E-ST-20-08 | 2–5 |
| Store | §5.6 batteries and battery safety; ECSS-E-HB-20-02 | 6, 7 |
| Condition | §5.7 bus, charge/discharge management, converters; ECSS-E-ST-20-20 | 8, 9 |
| Distribute | §5.8 distribution; ECSS-E-ST-20-20 (user interface) | 10 |
| Monitor | §5.7 and §5.8 telemetry requirements | 10, 11, 15 |
| Protect | §5.7 UV/OV, §5.8 protection; ECSS-E-ST-20-06 (charging) | 4, 10, 11 |
| Budgets and verification | §5.2 budgets and margins, §5.11 verification; ECSS-E-ST-10, -10-02 | 1, 12–14 |

### 1.2.2 NASA and US practice

NASA has no single equivalent of ECSS-E-ST-20 for uncrewed spacecraft. Goddard's *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, collects the design rules most often quoted, including a table of power margins by project phase and a rule on solar array qualification with calibrated I–V testing [GSFC-STD-1000I]. Battery safety for anything flown on or near a crewed vehicle follows JSC-20793 [JSC-20793D]. Environmental testing follows GEVS, GSFC-STD-7000 [GEVS]. For CubeSats, the CubeSat Design Specification adds the deployment switches, remove-before-flight pin and inhibits that keep the EPS dead until separation [CDS14.1], and launch providers add their own documents [LSP-REQ-317]. NASA's *State-of-the-Art Small Spacecraft Technology* report surveys the cells, arrays, batteries and power management products available to a CubeSat EPS designer, and is the open reference this book uses for product data [SoA2026].

Where this book gives the NASA equivalent of an ECSS term it does so once. The ECSS *power conditioning and distribution unit* and the NASA *power management and distribution* (PMAD) system, the term the SoA report uses [SoA2026], name the same set of functions.

### 1.2.3 Margins and how each standard defines them

A margin compares what is available with what is needed. The two common definitions differ in the denominator, and the difference matters when margins are small.

The **ratio form** compares available power with required power:

$$M_{ratio} = \frac{P_{avail}}{P_{req}} - 1$$

The **GSFC form**, used in GSFC-STD-1000 Table 1.06-1, divides by the available power [GSFC-STD-1000I]:

$$M_{GSFC} = \frac{P_{avail} - P_{req}}{P_{avail}}$$

For EOSAT-1 at end of life (EOL) and the worst-generation β angle of the year, the orbit-average generation is 45.7 W and the nominal orbit-average load 22.9 W (Chapter 2 derives the first figure). The ratio form gives a margin of 99.4 %; the GSFC form gives 49.9 %. The same spacecraft, the same numbers, and a factor of two between the two percentages. A requirement for a "5 % margin" means available power of at least 1.05 times required in the ratio form, and at least 1/(1 − 0.05) = 1.0526 times in the GSFC form. The GSFC form is the stricter of the two for any positive margin, and converges on the ratio form as the margin goes to zero.

GSFC-STD-1000 asks for power margins against EOL capability that shrink with project maturity: more than 25 % before Phase A, 20 % in Phase A, 15 % in Phase B, 10 % in Phase C and 5 % in Phase D [GSFC-STD-1000I]. ECSS-E-ST-20 asks for a 5 % system margin at acceptance review with one string lost and one battery cell failed [ECSS-E-ST-20]. D1 uses the ESA two-level margin policy (equipment maturity margins plus a phase-dependent system margin) for mass, and applies GSFC's power schedule to power (D1, Table 8.4). In this book every margin is stated with its definition; where none is stated, the GSFC form is meant.

Margins on energy are written per orbit. EOSAT-1's EOL energy margin at the worst β is (45.7 − 22.9) W × 94.49 min = 35.9 Wh per orbit, and 39.1 Wh at the longest-eclipse β [NUMBERS H6.1, H6.2]. The simulator's own power-budget run gives 35.0 Wh; the 0.9 Wh gap comes from the 1.3 % difference in generation that Chapter 2 traces to the shadow model and the noise term.

---

## 1.3 From mission needs to power requirements

### 1.3.1 Requirement sources

Power requirements are derived; very few come straight from the customer. They come from five places.

1. **The mission.** Lifetime (three years for EOSAT-1, `eps.yaml` `array_losses.design_life_years`), orbit (513 km Sun-synchronous at 97.39°, LTAN about 10:00, `orbit.yaml`) and the payload's duty cycle set the energy to be supplied and the environment the array ages in.
2. **The concept of operations.** Modes and their timelines (nominal imaging, contact passes, manoeuvres, safe mode, LEOP) fix the load profile. EOSAT-1's simulator scripts six profiles, from quiescent to continuous imaging; the book uses the nominal (22.9 W) and nominal-with-imaging (26.5 W) orbit averages.
3. **The other subsystems.** Each load states its power, voltage range, inrush, and whether it must survive every fault (the on-board computer and receiver). The TCS states the heater power needed to keep the battery above its charge limit; the AOCS states the attitudes the array must work in.
4. **Standards and launch documents.** ECSS-E-ST-20 imposes the one-string and one-cell rules; the CubeSat Design Specification imposes inhibits and separation switches [CDS14.1]; a launch provider may impose battery-safety tests [LSP-REQ-317, JSC-20793D].
5. **Lessons learned.** Failure data (§1.4) motivate requirements that no single standard states, such as surviving LEOP with the wings stowed.

### 1.3.2 Writing verifiable power requirements

A good requirement states what the EPS must achieve, under which conditions, and how much, without prescribing the design. The test of a requirement is whether a verification engineer can say in advance what evidence will close it.

Compare three versions of the same need.

- "The EPS shall provide sufficient power for all modes." This is unverifiable: *sufficient* has no number, *all modes* has no list, and there is no condition (season, age, failure state).
- "The solar array shall be 0.44 m²." This is a design decision written as a requirement. It can be verified by inspection, but it says nothing about whether the spacecraft has enough power.
- "Over any orbit at end of life, at the worst-generation β angle of the year, in NOMINAL mode with one solar array string failed, the orbit-average power delivered to the bus shall be at least 1.05 times the orbit-average nominal load." This one names the condition, the quantity, the threshold and the failure case. It can be verified by analysis, using test data from the array and the units.

The conditions are where most of the engineering lies. For power, the usual ones are life (beginning of life, BOL, or EOL), season (the β angle and eclipse length), attitude mode, failure case, and temperature. A requirement that leaves one of these open will be verified at whichever value suits the verifier.

### 1.3.3 Worked example 1.1: EOSAT-1's top-level EPS requirements

**Inputs.** Mission lifetime 3 years (`eps.yaml`); orbit and eclipse from `orbit.yaml` via Chapter 2 (worst-generation β −30.7°, eclipse fraction 0.358; longest eclipse 34.9 minutes at β −20.6°); EOL plane-of-array constant 267.2 W/m² [NUMBERS H2.3]; nominal and nominal-imaging orbit-average loads 22.9 W and 26.5 W (`power_budget.py`, O1 number log); battery 100 Wh, 8S-1P, 24.0–33.6 V (`eps.yaml`); depth-of-discharge limit 35 % for nominal operations (manual `01_eps.md` §2.2); bus-protection ladder of `simulation.yaml` (under-voltage flag 28.4 V, EPS safe 27.7 V); one array string of 18 cells of 30.18 cm² [EXTENSION EXT-S3-02, EXT-S3-03]; unswitched loads, on-board computer 6 W and receiver 1.5 W (`eps.yaml`).

**Method.** For each requirement, compute the check value with the closed-form models of Chapters 2 and 6 (script `analysis/ch01_requirements.py`), and assign the verification methods of ECSS-E-ST-10-02: test (T), analysis (A), review of design (R) and inspection (I) [ECSS-E-ST-10-02].

The check value of the first requirement needs the loss of one string. A wing string of 18 cells covers 18 × 30.18 cm² = 0.0543 m². On a tracked wing it contributes $K_{EOL} A_{str} \cos\beta (1 - f)$ to the orbit average:

$$\Delta P = 267.2 \times 0.0543 \times \cos(30.7^\circ) \times (1 - 0.358) = 8.0\ \mathrm{W}$$

so the EOL generation with one string lost is 45.7 − 8.0 = 37.6 W, which is 1.64 times the nominal load and 1.42 times the nominal-imaging load. The wing string is the worst single string because it is tracked and so carries more energy per cell than any body-mounted string.

**Result.** Table 1.2 gives the eight requirements.

**Table 1.2** — EOSAT-1 top-level EPS requirements, check values and verification methods (T test, A analysis, R review of design, I inspection). Check values from `analysis/ch01_requirements.py`.

| ID | Requirement | Check value | Verification | Status |
|---|---|---|---|---|
| EPS-R1 | Over any orbit at EOL, worst-generation β, NOMINAL mode, one array string failed, orbit-average power delivered to the bus ≥ 1.05 × the nominal orbit-average load. | 37.6 W vs 22.9 W: ratio 1.64 | A (Ch. 2, 5, 12), supported by T (cell lot and panel I–V tests) | Met |
| EPS-R2 | As EPS-R1 for the nominal-with-imaging profile. | 37.6 W vs 26.5 W: ratio 1.42 | A, T as R1 | Met |
| EPS-R3 | Battery depth of discharge in the longest eclipse of the year, nominal load at EOL, ≤ 35 % of nameplate capacity. | 13.3 % (limit/actual 2.62) | A (Ch. 7); T (capacity test at acceptance) | Met |
| EPS-R4 | The battery shall complete 16 700 charge–discharge cycles (3 years at 15.24 orbits per day) at the nominal eclipse depth of discharge without falling below its end-of-life capacity criterion. | Screening estimate 27 300 cycles at 13.3 % DoD (D1 fit to open NMC data) | A (Ch. 6); T (cell lot life test) | Met at screening level |
| EPS-R5 | Power at every user interface shall stay within 24.0–33.6 V in all modes and transients; every user shall meet its performance across that window. | Battery OCV window 24.0–33.6 V; bus capped at 33.4 V in the simulator | T (unit and system functional tests at both extremes); R (each bought unit's published input range against the window, Chapter 8 §8.4.4) | Open until unit tests. **Not met as written on two lines by review of design:** the thruster (12 to 28 V) and the S-band transceiver (11 to 28 V) state a maximum below the bus above 41.7 % state of charge (S3-DR-28, S3-DR-29) |
| EPS-R6 | With one battery cell short-circuited, the EPS shall keep the bus above the under-voltage flag (28.4 V) over the nominal SoC range. | 7 × 4.2 V = 29.4 V at full charge (1.0 V headroom); flag reached at 88.1 % SoC of the 7-cell pack | A (Ch. 7, 11); T (failure injection on the simulator, cell short test on the qualification battery) | **Not met: design-review finding** |
| EPS-R7 | No single failure inside the EPS shall remove power from both unswitched lines (on-board computer and receiver). | Cold-redundant PDM-B path; single bus | R (FMECA, Ch. 11); T (PDM-B switchover test) | Open until FMECA |
| EPS-R8 | From separation until wing deployment, tumbling with body panels only, orbit-average generation at BOL shall exceed the unswitched load. | 9.26 W vs 7.5 W: ratio 1.23 | A (Ch. 2, 7); T (LEOP rehearsal on the simulator) | Met |

**Sanity check.** The EOL generation used in R1 agrees with the simulator's year-long sweep within 1.3 % (Chapter 2), the eclipse energy matches O1's figure of about 13 Wh per 35-minute eclipse, and the cycle count matches GomSpace's projection of about 5500 cycles per year for its LEO cells [GS-cell]. A one-line check of R1: the wings alone deliver 35.4 W orbit average at EOL and worst β, so losing 8 W of wing still leaves more than the 22.9 W load before any body panel is counted.

EPS-R6 and EPS-R8 need comment.

**EPS-R6** is the one-cell rule of ECSS-E-ST-20 §5.6.2 [ECSS-E-ST-20], and EOSAT-1 does not meet it as configured. The battery has eight cells in series and no bypass device; the bus-protection ladder in `simulation.yaml` is fixed in volts for eight cells. If one cell shorts, the fully charged pack is 7 × 4.2 = 29.4 V, only 1.0 V above the 28.4 V under-voltage flag. The linear open-circuit voltage of a seven-cell pack reaches the flag at 88.1 % state of charge, so after any eclipse the bus would sit in load shed. At GomSpace's recommended end-of-charge voltage of 4.0 V per cell [GS-BPX] the shorted pack never rises above 28.0 V at all [NUMBERS H7.3]. This is reported as a design-review finding: the options are a cell-count-aware protection ladder that the FDIR rescales when a cell failure is detected, a cell bypass device, or a 4S-2P battery that halves the voltage step a single cell makes. Chapter 7 analyses each, and Chapter 11 works the fault through the FDIR (finding S3-DR-01, Appendix E).

**EPS-R8** looks generous at a ratio of 1.23, but its margin is 1.76 W and rests on the battery being well charged at separation. It also depends on how the tumbling generation is modelled. The simulator's fallback for a spacecraft without a valid Sun vector multiplies the Cauchy mean projected area by |cos β|, which gives 7.97 W instead of 9.26 W at the worst β; Chapter 2 §2.4.4 explains why the cos β factor does not belong in a tumbling average.

### 1.3.4 Requirement-to-verification matrix

Verification is planned when the requirement is written. For each requirement in Table 1.2 the matrix records the method, the level at which it is closed (cell, panel, battery, EPS, spacecraft), the phase, and the evidence. Most power requirements are closed by analysis, because no ground test reproduces the orbit; the analysis then inherits the uncertainty of the test data that feed it. EPS-R1 is typical: cell lot acceptance tests measure the cell I–V curve and temperature coefficients (Chapter 3), panel tests under a calibrated solar simulator confirm the assembled output (Chapter 14), and the orbit-average figure is computed from those measurements with the geometry of Chapter 2. A requirement closed by analysis on datasheet values alone is closed at a lower level of confidence, and the verification control document should say so.

Flight telemetry gives a second, later verification: EOSAT-1's EPS housekeeping packet reports array string currents (0x0103, 0x0104), battery voltage, current, temperature and state of charge (0x0100–0x0102, 0x0109), bus voltage (0x0105), generation and consumption (0x0106, 0x0107) and the string-yield monitors (0x014C–0x014E) at 1 Hz (manual `01_eps.md` §4). Problem 5 asks you to list which of these closes each requirement in orbit, and Problem 6 to match each requirement with the O1 contingency card that protects it.

---

## 1.4 Why power systems fail

### 1.4.1 Small-satellite failure data

Open data on small-satellite failures are incomplete, because successful missions publish and failed ones often do not. Jacklin's NASA study of small satellites launched between 2000 and 2016 classified a mission as failed when it achieved little of its stated objective, and as partially failed when component failures prevented some objectives; where no post-launch publication could be found, the mission was presumed failed [Jacklin2019]. On that basis 41.3 % of the small satellites launched in the period failed or partially failed: 24.2 % were total mission failures, 11 % partial failures and 6.1 % launch vehicle failures [Jacklin2019].

*[Source: Jacklin, NASA/TM-2018-220034, summary and Appendix A.]*

Jacklin's Appendix A lists each failed or partially failed mission with a sentence on what went wrong. A keyword screen of its 199 entries (script `analysis/ch01_requirements.py`, searching for phrases such as "power system", "battery", "solar array" and "low voltage") finds the power system mentioned in 30 entries, 15.1 % of all entries. In 89 entries the satellite was never heard or was presumed failed, so the cause is unknown; among the 110 entries with a described failure, the power system appears in 27.3 %. A keyword screen counts every mention of the power system, whatever its role: in some entries the power system is the consequence of another failure (an attitude loss that left the panels off the Sun, for example), and a careful reading would move a few entries in each direction. Figure 1.2 shows both views.

![Figure 1.2](figures/out/fig_s3_01_2_failures.png)

**Figure 1.2** — Left: outcomes of small satellites launched 2000–2016, from Jacklin's summary. Right: keyword screen of the 199 entries of Jacklin's failure catalogue; the power system is mentioned in 30, and 89 entries record no contact or a presumed failure with no stated cause.

*[Source: redrawn from Jacklin (2019); screen computed in `analysis/ch01_requirements.py` from the appendix text, saved in `analysis/data/`.]*

Langer and Bouwmeester's statistical study of CubeSat reliability reaches the same qualitative conclusion from a different dataset: the EPS is among the leading contributors to early CubeSat failures [Langer2016]. The Aerospace Corporation's guidance on improving CubeSat mission success puts power-subsystem testing, including test-as-you-fly of the deployment and power-on sequence, among its central recommendations [Venturini2017].

### 1.4.2 Failure classes in the EPS

The failures in the open record fall into a few classes, and each maps to a requirement or a design rule.

- **The array never produces enough.** Wings that fail to deploy (two SENSE satellites in Jacklin's list), a power budget that was optimistic (PW-Sat's consumption was higher than expected) and arrays that are off the Sun because the attitude failed. Requirements EPS-R1, EPS-R2 and EPS-R8 address the first two; the third is a system interface with the AOCS.
- **The battery is lost.** Cells that fail or degrade (QuakeSat lost both batteries six months into the mission; Sich-2 stopped after a battery failure), batteries that are over-discharged in LEOP and cannot be recovered, and thermal problems (TET-1's internal temperature was higher than predicted and affected the battery voltage) [Jacklin2019]. Requirements EPS-R3, EPS-R4 and EPS-R6 address these; Chapter 7 adds the safety and thermal design.
- **The power system cannot charge the battery.** ASUSat-1 and FalconSat-1 were both lost within hours or days because the array could not charge the battery [Jacklin2019]. These are faults in conditioning and charge control (Chapters 8 and 9) and in the test campaign that should have found them (Chapter 15).
- **A fault propagates.** A short in one load that pulls down the bus takes every other load with it. Line protection and its coordination (Chapter 10) and the single-failure rule EPS-R7 address this class.
- **The EPS causes problems elsewhere.** RAX-1's EPS generated electromagnetic interference that degraded the receiver [Jacklin2019]. Conducted emissions from converters are an EMC requirement on the EPS (Chapter 10).

The pattern behind most of these is that the failure would have been visible on the ground, in a test that reproduced the flight sequence or in an analysis that covered the failure case. This book therefore pairs every design method with its verification.

---

## 1.5 EOSAT-1's power system

### 1.5.1 Configuration

EOSAT-1 is a 6U CubeSat with a 12.0 kg dry mass. Its EPS is configured in `sim/configs/eosat1/subsystems/eps.yaml` and described in the user manual `manual/01_eps.md`. Figure 1.3 shows the topology.

![Figure 1.3](figures/out/fig_s3_01_3_eosat1_topology.png)

**Figure 1.3** — EOSAT-1 power topology: solar array (five body panels and two SADA-tracked wings) through a maximum power point tracker to the unregulated battery bus; the 8S-1P battery on the bus; the cold-redundant PDM with nine lines. For each line, the right-hand columns give the largest power it carries, its over-current trip, and the ratio of trip current to line current at the top and bottom of the bus window. Data: `eps.yaml`, `simulation.yaml`, `manual/01_eps.md`, `analysis/ch01_requirements.py`.

**Generation.** Five body faces carry triple-junction GaAs cells of 29.5 % efficiency: +X and −X (0.060 m² each), +Y and −Y (0.030 m² each) and +Z (0.018 m²); the −Z face carries the imager aperture and radiator and has no cells. The body total is 0.198 m². Two deployable wings, one on each Y face, add 0.120 m² of cells each, modelled on the EnduroSat 6U deployable array [ES-6Uarray]. They rotate on a single-axis solar array drive about body Y, which in the nominal nadir-pointing attitude is the orbit normal, so the drive can follow the Sun's projection on the orbit plane. The array's loss stack (cell mismatch and assembly 0.85, temperature at 65 °C, MPPT 0.97, harness 0.95) gives a plane-of-array constant of 291.2 W per square metre of projected cell area at BOL and 267.2 W/m² after three years [NUMBERS H2.1, H2.3]. Chapter 3 names the cell, the AZUR Space 3G30-Advanced [EXTENSION EXT-S3-01], and Chapter 5 lays it out in strings.

**Storage.** The battery is a GomSpace NanoPower BPX in its 8S-1P configuration: eight 18650 Li-ion cells in series, 100 Wh nameplate, 28.8 V nominal, 24.0–33.6 V [GS-BPX]. The simulator models it with a linear open-circuit voltage over that range, a 0.05 Ω series resistance, a coulombic charge efficiency of 0.94 and a constant-voltage taper that starts at 90 % state of charge (`eps.yaml`, `battery`). Chapters 6 and 7 compare these modelling choices with the datasheet.

**Conditioning.** The manual describes an MPPT feeding an unregulated battery-clamped bus; the bus follows the battery voltage and is capped at 33.4 V in the simulator. The array-to-bus architecture is one of the open questions of this volume (finding S3-DR-06): the simulator publishes a string maximum-power voltage of 32.4 V, below the top of the battery window, which a step-down (buck) MPPT cannot use. Chapter 8 treats this as an architecture trade.

**Distribution.** A cold-redundant power distribution module has nine lines (Figure 1.3). Lines 0 (`obc`) and 1 (`ttc_rx`) cannot be switched off; lines 2–8 are switched, all default off at power-up, and are energised in dependency order by the LEOP-007 sequential power-on procedure. A hardware separation timer holds every switched line off for 30 minutes after separation. PDM-B is unpowered until the ground commands a switchover.

**Protection.** Each line has an over-current trip with a 50 ms trip time. The bus is protected by a voltage ladder in `simulation.yaml` with one named value per decision: under-voltage flag and on-board load shed at 28.4 V (45.8 % SoC of the healthy pack), EPS safe mode at 27.7 V, AOCS safe mode at 26.1 V, fault-propagation cascade at 25.9 V, and an over-voltage flag at 34.0 V. Load shedding walks the order payload, FPA cooler, transmitter, AOCS, propulsion, each line at its own voltage level.

The over-current column of Figure 1.3 deserves a second look. The manual states that each trip is 150 % of the line's nominal current at 28 V. Computed from the line powers in the configuration, the ratios are far from uniform: the on-board computer trips at 2.0 A, 8.0 times its 0.25 A draw at 24 V and 11.2 times its draw at 33.6 V, so a fault would have to dissipate about 58 W before the line opened; the payload line trips at 10.9–15.3 times its imaging current. At the other end, the AOCS line trips at 0.8 A against 0.625 A drawn in fine pointing at 24 V, a ratio of 1.28 that leaves little room for wheel inrush at a low bus. This is finding S3-DR-12 (Appendix E), worked in Chapter 10, where trip levels are set from the load's inrush and fault current and coordinated with the source.

### 1.5.2 Telemetry and commands

The EPS publishes its housekeeping in SID 1, which is enabled at power-up so that operators can judge whether the spacecraft is power-safe before switching anything else on (`simulation.yaml`, `housekeeping`). Table 1.3 lists the parameters that the requirements of Table 1.2 rely on.

**Table 1.3** — EOSAT-1 EPS telemetry used to verify the top-level requirements in flight (manual `01_eps.md` §4, §2.3).

| Parameter | ID | Unit | Used for |
|---|---|---|---|
| bat_voltage, bat_soc, bat_temp | 0x0100–0x0102 | V, %, °C | EPS-R3, R4, R6: depth of discharge, cell health, thermal state |
| sa_a_current, sa_b_current | 0x0103, 0x0104 | A | EPS-R1: string health |
| bus_voltage | 0x0105 | V | EPS-R5, R6: bus window, ladder |
| power_cons, power_gen | 0x0106, 0x0107 | W | EPS-R1, R2: orbit energy balance |
| eclipse_flag | 0x0108 | — | eclipse timing for R3 |
| bat_current | 0x0109 | A | charge acceptance, coulomb counting |
| line status and current | 0x0110–0x011F, 0x014A–0x014B | —, A | EPS-R7, protection |
| oc_trip_flags | 0x010D | bitmask | protection events |
| sa_a_yield_pct, sa_b_yield_pct, sa_string_lit | 0x014C–0x014E | %, bitmask | EPS-R1: string loss detection |
| wing_status | 0x0144 | bitmask | EPS-R8: deployment confirmation |

The EPS is commanded through PUS service 8 functions: `EPS_POWER_ON` and `EPS_POWER_OFF` with a line index, `EPS_EMERGENCY_LOAD_SHED` with a stage, `EPS_DEPLOY_WING`, and `HEATER_CONTROL` for the battery heater (manual `01_eps.md` §2.3 and §6). O1, *Spacecraft Mission Operations*, describes how these are used in LEOP (LEOP-007), commissioning (COM-001, EPS checkout) and the power contingency cards: CTG-001 under-voltage load shed, CTG-005 EPS safe mode, CTG-009 solar array degradation, CTG-012 over-current response, CTG-013 battery cell failure, CTG-023 progressive load shed, CTG-024 solar panel loss, and EMG-002 total power failure.

### 1.5.3 How the simulator models it

The EPS model in the open simulator (`sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`) runs at 1 Hz. It computes generation face by face as projected cell area times the plane-of-array constant times the illuminated fraction from the orbit propagator, with the wings following the Sun under a rate-limited drive. It ages the array linearly per sunlit hour, splits the current into strings A (+X, +Y, +Z and the +Y wing) and B (the opposite faces and wing), bills each line from the configuration and the live state of AOCS, TCS and propulsion, integrates the battery state of charge with the coulombic efficiency and taper, and applies the protection ladder and load shed. Failure injections cover panel and string loss, cell failure, bus short and a stuck drive.

What the model does not contain is as important for this book. It has no current–voltage physics: the string voltage is a fixed 32.4 V constant and the MPPT a fixed efficiency, so architecture questions (Chapter 8) cannot be flown on it. The battery's open-circuit voltage is linear, its resistance is the configuration's 0.05 Ω, and it has no capacity fade. A cell failure is modelled as a fixed 3.7 V drop. Array temperature is held at a constant 65 °C; the thermal network does not yet supply it. Each chapter states where the model is adequate for the question at hand, computes the same quantity by an independent route, and records the comparison in `analysis/NUMBERS_chNN.md`. Chapter 2's orbit-average generation, for instance, agrees with the simulator to within 1.6 %, while Chapter 4 shows that the model's ageing rate is much larger than trapped-particle radiation alone would produce.

---

## Summary

**Table 1.4** — Chapter 1 in brief.

| Topic | Key points |
|---|---|
| EPS functions | Generate, store, condition, distribute, monitor, protect; boundaries with AOCS (attitude, SADA), TCS (temperatures, heaters), OBDH (commands, FDIR), TT&C and payload |
| Power and energy | Peak power sizes converters, switches and harness; orbit-average power and eclipse energy size array and battery. EOSAT-1: 62.0 W peak against 22.9 W orbit average; 13.3 Wh per longest eclipse |
| Standards | ECSS-E-ST-20C Rev.2 §5 with E-20-08, E-20-20, E-20-07, E-20-06, E-HB-20-02; GSFC-STD-1000I, JSC-20793, GEVS, CDS for NASA and CubeSat practice |
| Margins | Ratio form (available/required − 1) and GSFC form ((available − required)/available) differ by a factor of two at EOSAT-1's margins: 99.4 % vs 49.9 % |
| Requirements | Name the condition (life, season, mode, failure case, temperature), the quantity and the threshold; assign T/A/R/I when writing them |
| WE1.1 | Eight EOSAT-1 requirements; one-string-lost EOL generation 37.6 W (1.64 × nominal load); EPS-R6 (one-cell failure) not met: design-review finding |
| Failure data | 41.3 % of small satellites 2000–2016 failed or partially failed; power system mentioned in 30 of 199 catalogue entries, 27.3 % of those with a stated failure |
| EOSAT-1 | 0.198 m² body + 0.240 m² tracked wings; BPX 100 Wh 8S-1P on a 24.0–33.6 V bus; nine PDM lines, two unswitched; trip ratios 1.3–15 × line current: design-review finding |

---

## Problems

1. **Power or energy.** Classify each statement as a power requirement, an energy requirement or neither, and say which EPS element it sizes: (a) the transmitter draws 11 W during HIGH-rate dumps; (b) the battery shall supply the longest eclipse with DoD below 35 %; (c) the bus shall stay above 24.0 V during wheel spin-up; (d) the array shall deliver 45 W orbit average at EOL; (e) the payload shall image for 30 minutes per orbit; (f) the PDM switch shall carry 2.5 A continuously; (g) the battery heater keeps the pack above 5 °C; (h) the spacecraft shall survive 72 hours in safe mode; (i) the harness drop shall be below 0.3 V; (j) the battery shall be charged before the next eclipse.

2. **Rewrite three requirements.** Rewrite each so that it can be verified and state the method: (a) "The EPS shall be robust to failures"; (b) "The battery shall be large enough"; (c) "The array shall have a 30 % margin".

3. **The EPS row of the N² matrix.** Build the EPS row and column of EOSAT-1's N² matrix with the interfaces of §1.1.3. For each cell, name what flows (power, data, heat, mechanical load, pointing) and one requirement that governs it.

4. **Two margin definitions.** EOSAT-1's EOL orbit-average generation at the worst β is 45.7 W and the nominal load 22.9 W. (a) Compute the margin in the ratio form and the GSFC form. (b) What generation would just meet a 5 % margin in each form? (c) Compute the GSFC margin for the 26.5 W nominal-imaging load.

5. **Telemetry for verification.** For each requirement in Table 1.2, name the telemetry parameters of Table 1.3 that would verify it in flight, and describe one condition under which the telemetry would be insufficient.

6. **Cards and requirements.** For each requirement in Table 1.2, identify the O1 contingency card that protects it in operations (§1.5.2). Which requirement has no card, and what would the card do?

7. **A peak in eclipse.** The 62.0 W peak of §1.1.2 occurs for 10 minutes during an eclipse over a ground station. (a) What energy does it take from the battery, and what depth of discharge is that on the 100 Wh nameplate? (b) What current flows at 24.0 V? (c) Is EPS-R3 still met if this happens in the longest eclipse in addition to the nominal load? Explain the assumption you make about the nominal load during the 10 minutes.

8. **Trip levels.** The on-board computer line of EOSAT-1 trips at 2.0 A. (a) What power can a fault dissipate on this line at 28.8 V before the trip acts? (b) What trip current would correspond to the manual's stated rule of 150 % of the line's maximum current, evaluated at the bottom of the bus window? (c) Give one reason why a designer might still choose a trip well above 150 % for this line.

### Answers

1. Power: (a) converter and switch, (c) bus regulation and battery current, (f) switch rating, (i) harness. Energy: (b) battery capacity, (d) array area, (e) array and battery, (h) array, battery and safe-mode load. (g) is a thermal requirement whose heater power is an EPS load; (j) is an energy-balance and charge-rate requirement on array and charge control.
2. Example: (a) "No single failure in the EPS shall remove power from both unswitched lines" (R, FMECA; T, switchover); (b) as EPS-R3 (A, T); (c) "At PDR, orbit-average generation at EOL, worst β, NOMINAL mode shall exceed the nominal orbit-average load by at least 30 % (GSFC form)" (A).
3. Open answer; at minimum: EPS→AOCS power, AOCS→EPS attitude and SADA pointing; EPS→TCS heat, TCS→EPS array and battery temperatures; EPS↔OBDH commands, telemetry, FDIR; EPS→TT&C unswitched receiver power; EPS→payload switched power.
4. (a) 99.4 % (ratio), 49.9 % (GSFC). (b) 24.0 W (ratio form, 24.045 W); 24.1 W (GSFC form, 24.105 W). (c) 42.0 %.
5. Open answer; for example EPS-R6 needs bat_voltage and an independent cell-voltage measurement, which EOSAT-1's housekeeping does not provide.
6. R1, R2: CTG-009, CTG-024; R3: CTG-001, CTG-023; R5: CTG-001, CTG-005; R6: CTG-013; R7: CTG-012 and the PDM-B switchover; R8: LEOP-007 and EMG-002. R4 (cycle life) has no card; trending of capacity and end-of-discharge voltage would support it (O1 routine operations).
7. (a) 10.3 Wh, 10.3 % DoD. (b) 2.58 A. (c) If the 62 W replaces the 22.9 W nominal load for those 10 minutes, the eclipse energy rises by (62.0 − 22.9) W × 10 min = 6.5 Wh to about 19.9 Wh, DoD 19.9 %: still within 35 %.
8. (a) 57.6 W. (b) 0.375 A (1.5 × 6 W / 24.0 V). (c) Inrush at power-up or a reboot transient on a line that must never trip falsely; a false trip on an unswitched lifeline is itself a hazard.

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022.
- [ECSS-E-ST-20-08] ECSS, *Photovoltaic assemblies and components*, ECSS-E-ST-20-08C Rev.2, 20 April 2023.
- [ECSS-E-ST-20-20] ECSS, *Electrical design and interface requirements for power supply*, ECSS-E-ST-20-20C, 15 April 2016.
- [ECSS-E-HB-20-20] ECSS, *Guidelines for electrical design and interface requirements for power supply*, ECSS-E-HB-20-20A, 15 April 2016.
- [ECSS-E-ST-20-07] ECSS, *Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022.
- [ECSS-E-ST-20-06] ECSS, *Spacecraft charging*, ECSS-E-ST-20-06C Rev.1, 15 May 2019.
- [ECSS-E-HB-20-02] ECSS, *Li-ion battery testing handbook*, ECSS-E-HB-20-02A, 1 October 2015.
- [ECSS-course-E20] ECSS, *ECSS course: E-20 series Electrical Engineering*, ESA-ESTEC, 2023.
- [ECSS-E-ST-10] ECSS, *System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017.
- [ECSS-E-ST-10-02] ECSS, *Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [GSFC-STD-1000I] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 2025.
- [JSC-20793D] NASA JSC, *Crewed Space Vehicle Battery Safety Requirements*, JSC-20793 Rev. D, 2017.
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 2021.
- [CDS14.1] Cal Poly, *CubeSat Design Specification*, Rev. 14.1, 2022.
- [LSP-REQ-317] NASA LSP, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 2014.
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026.
- [Jacklin2019] Jacklin, S. A., *Small-Satellite Mission Failure Rates*, NASA/TM-2018-220034, 2019.
- [Langer2016] Langer, M. & Bouwmeester, J., "Reliability of CubeSats — Statistical Data, Developers' Beliefs and the Way Forward", Small Satellite Conference, 2016.
- [Venturini2017] Venturini, C. C., *Improving Mission Success of CubeSats*, Aerospace Report TOR-2017-01689, 2017.
- [GS-BPX] GomSpace, *NanoPower BPX 100 Wh Datasheet*, DS 1076870 rev. 1.1.0, 2026.
- [GS-cell] GomSpace, *NanoPower Battery 3500 mAh Datasheet*, DS 1076871 rev. 1.0.0, 2026.
- [ES-6Uarray] EnduroSat, *6U CubeSat Deployable Solar Array*, product page.
- D1: Newland, F., *Concurrent Spacecraft Design*, open space book series, CC BY 4.0.
- O1: Newland, F., *Spacecraft Mission Operations*, open space book series, CC BY 4.0.

Full entries, URLs and verification dates are in the volume's SOURCES.md.
