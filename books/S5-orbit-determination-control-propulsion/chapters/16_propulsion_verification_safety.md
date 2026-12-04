# Chapter 16 — Propulsion verification, test and safety

A propulsion module is the one subsystem on a small spacecraft that can hurt people on the ground and destroy the spacecraft next to it on the launcher. It stores a pressurised gas and an energetic liquid, and it is built to release both on command. Its verification therefore has two jobs: to show that the module does what the mission needs (delivers its impulse, arms only when it should, aborts when it must) and to show the launch provider and the range that it cannot do anything else. This chapter builds the verification of EOSAT-1's module from the requirements in its configuration. It sets out the verification approach and model philosophy, derives the proof, burst and leak levels from ECSS-E-ST-32-02C, plans the component, thruster, module and spacecraft tests, works through inhibits and loading safety, specifies the flight software and FDIR that protect the module in orbit, and lists what the propulsion engineer hands over to operations. A design-review finding comes from the inhibit count: EOSAT-1's two latch valves are parallel branches, so they cannot be two of the three inhibits the CubeSat specification requires. Every number is computed by `analysis/ch16_pressure_levels.py`, `analysis/ch16_verification_matrix.py` and `analysis/ch16_problems.py` and recorded in `analysis/NUMBERS_ch16.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. Build a propulsion verification matrix, with a method (analysis, test, inspection, review of design) and a level for each requirement.
2. Define proof, burst and leak verification levels for pressurised hardware from ECSS-E-ST-32-02C.
3. Plan component and system tests (valve cycling, hot fire, flow, leak, functional) and their place in acceptance and qualification.
4. Apply launch-safety requirements, count inhibits correctly, and plan propellant loading.
5. Prepare the propulsion handover to operations: calibrations, limits, cards and data.

---

## 16.1 Verification approach and model philosophy

ECSS distinguishes four verification methods. **Analysis** shows compliance by calculation or simulation; **test** by measuring the product's performance under specified conditions; **inspection** by examining the product or its documentation (dimensions, materials, workmanship, as-built configuration); **review of design** by showing that approved design documents meet the requirement. Each requirement is assigned one or more methods and a level (component, module or subsystem, spacecraft) at which the evidence is produced, and the assignment is recorded in a verification matrix. The propulsion standards ECSS-E-ST-35C and ECSS-E-ST-35-01C structure the propulsion-specific requirements and their verification [ECSS-E-35; ECSS-E-35-01]; V1, *Assembly, Integration and Test*, covers the verification process and facilities for the whole spacecraft.

The **model philosophy** decides which physical models are built and what each is used for. The series baseline for EOSAT-1 is a protoflight model, with an engineering model for the avionics and no separate qualification model (`books/kit/EOSAT1_SERIES_BASELINE.md`). A protoflight model is tested at qualification levels for acceptance durations, so the flight hardware itself carries the qualification evidence for the design. For a propulsion module this needs care, because some qualification tests cannot be performed on flight hardware at all: a burst test destroys the tank, and a catalyst-bed life test consumes the thruster. The usual answer, and the one assumed here, is a split.

- **The thruster** is a supplier's qualified product (or, for EOSAT-1, the generic scaled unit of extension X4 with the ECAPS 1 N HPGP as its reference), qualified by the supplier on separate units for life, pulses and thermal cycles, and acceptance-tested as a flight unit by hot fire.
- **The tank** is qualified by analysis with a burst test on a qualification tank from the same lot, or by analysis alone with a demonstrated leak-before-burst failure mode, and every flight tank is proof-tested and leak-tested [ECSS-E-32-02].
- **The module** is a protoflight unit: assembled, proof-tested at the assembly level, leak-tested, functionally tested, vibrated with a simulant and retested.
- **The flight software** is verified on the avionics engineering model and in a software validation facility before it runs on the protoflight spacecraft (S7, *Flight Software*).

Figure 16.1 shows the path from a requirement to its close-out.

![Figure 16.1](figures/out/fig_s5_16_1_verification_flow.png)

**Figure 16.1** — Verification flow for the propulsion module: each requirement is given a method and a level, planned in the verification matrix, evidenced by a report, record or inspection sheet, and closed at the qualification or acceptance review; a failed or waived item returns to the requirement as a finding, waiver or change.

*[Source: `figures/scripts/fig_s5_16_1_verification_flow.py`]*

---

## 16.2 Pressurised hardware: MEOP, proof, burst and leak-before-burst

ECSS-E-ST-32-02C Rev.2 sets the structural design and verification requirements for pressurised hardware [ECSS-E-32-02]. Its provisions on classification, design pressures, factors and tests decide the verification of a small propulsion module.

**Classification.** The standard defines a pressure vessel as hardware designed mainly to store pressurised fluid with a stored energy of at least 19 310 J, or with a pressure of at least 0.69 MPa (or 0.10 MPa where a release would create a hazard) [ECSS-E-32-02, §3.2.36]. Other pressurised items are pressurised structures or pressure components (lines, fittings, valves, filters, transducers).

**Design pressures.** Proof pressure is the product of the maximum design pressure (MDP) and the proof factor, and design burst pressure the product of MDP and the burst factor [ECSS-E-32-02, §§3.2.14, 3.2.41]. The standard takes its definitions of MDP and of the maximum expected operating pressure (MEOP) from ECSS-E-ST-32. In outline, MEOP is the highest pressure the hardware is expected to see in service, including the effects of temperature, and MDP adds the pressure that credible failures of other components, such as a regulator, could impose. A blowdown system with no regulator has no such failure, so this book takes MDP equal to MEOP at the maximum predicted tank temperature [ASSUMPTION: to be confirmed against the ECSS-E-ST-32 definitions].

**Factors.** Table 4-1 of the standard gives the factors for unmanned missions [ECSS-E-32-02, Table 4-1]. For pressure vessels the proof factor is 1.25 and the burst factor 1.5. For lines and fittings below 38 mm in diameter they are 1.5 and 4.0; for other pressure components, 1.5 and 2.5; for pressurised structures, 1.1 and 1.25. Where a different burst factor is agreed with the customer, the proof factor follows from it as $(1 + j_{burst})/2$ for burst factors below 2.0 [ECSS-E-32-02, §4.3.1].

**Tests and failure mode.** All pressurised hardware undergoes an initial non-destructive inspection, a proof-pressure test, a leak test and a final non-destructive inspection, which for metallic pressure vessels covers at least the weld joints [ECSS-E-32-02, §4.3.2.3]. Where a leak-before-burst failure mode is specified, it is demonstrated by analysis, test or both [ECSS-E-32-02, §4.3.2.1]. The allowable leak and permeation rates are not given as numbers: they are to be established by analysis of the pressurised system, so that it operates throughout its specified life [ECSS-E-32-02, §4.2.1].

*[Source: ECSS-E-ST-32-02C Rev.2, fetched from ecss.nl on 2026-12-01; see `SOURCES.md`, [ECSS-E-32-02]]*

**Worked example 16.1 — Verification pressures for EOSAT-1's module.**

*Inputs.* Three candidate MDPs: 22.0 bar (the configured BOL pressure, extension X6's original proposal), 24.0 bar (the arm-interlock ceiling) and 24.76 bar (the 50 °C hot case of Worked example 13.4, finding S5-DR-11). Factors from Table 4-1 as above. Tank stored energy and pressure at BOL from Table 13.1.

*Method.* Classify the tank; multiply each MDP by each factor pair.

*Result.* The tank stores 1306 J at 2.2 MPa: below the energy threshold and above the 0.69 MPa pressure threshold, so it is a pressure vessel. Table 16.1 gives the levels.

**Table 16.1** — Proof and design burst pressures for EOSAT-1's module (bar), from ECSS-E-ST-32-02C Rev.2 Table 4-1 (unmanned).

| Item (factors) | MDP 22.0 bar: proof / burst | MDP 24.0 bar: proof / burst | MDP 24.76 bar: proof / burst |
|---|---|---|---|
| Tank, pressure vessel (1.25 / 1.5) | 27.5 / 33.0 | 30.0 / 36.0 | 30.9 / 37.1 |
| Lines and fittings < 38 mm (1.5 / 4.0) | 33.0 / 88.0 | 36.0 / 96.0 | 37.1 / 99.0 |
| Valves, filter, transducer (1.5 / 2.5) | 33.0 / 55.0 | 36.0 / 60.0 | 37.1 / 61.9 |

*[Source: `analysis/ch16_pressure_levels.py`]*

*Sanity check.* Each entry is a product of two given numbers; the proof factor 1.25 for the vessel agrees with the standard's relation $(1 + 1.5)/2$ = 1.25.

The choice of MDP moves every level by up to 12.5 %. Taking 22.0 bar, as extension X6 first proposed, would proof-test the tank at 27.5 bar while it could see 24.8 bar in service, leaving the proof test only 11 % above a credible operating pressure instead of the intended 25 %. This book recommends the hot-case value once S2 has predicted the maximum tank temperature (finding S5-DR-11), and uses 24.76 bar in the verification matrix below. The thruster's own inlet is qualified by its supplier; the ECAPS 1 N unit is specified for inlet pressures up to 22 bar [ECAPS-1N], so a hot-case MDP above 22 bar would also have to be checked against the thruster's qualified range.

**Leak budget.** Because the standard leaves the allowable leak rate to analysis, the propulsion engineer must derive it. The pressurant and the propellant each need a budget.

**Worked example 16.2 — Allowable leak rates for EOSAT-1.**

*Inputs.* Pressurant 6.00 g of nitrogen (Table 13.1); propellant 0.400 kg; design life 3 years (series baseline); an allowance of 1 % of each over the life [ASSUMPTION: a budget allocation for this example]; nitrogen density at standard conditions 1.2506 kg/m³.

*Method.* Allowed mass loss divided by life, converted to standard cubic centimetres per second; for the helium test, scaled by $\sqrt{M_{N_2}/M_{He}}$ for molecular flow through a fine leak [ASSUMPTION: molecular-flow regime].

*Result.* The pressurant budget allows 0.060 g of nitrogen in 3 years, 48 scc, an average of $5.1 \times 10^{-7}$ scc/s of nitrogen, equivalent to a helium leak of $1.3 \times 10^{-6}$ scc/s ($1.4 \times 10^{-6}$ mbar L/s) in a helium leak test. The propellant budget allows 4.0 g in 3 years, $4.2 \times 10^{-5}$ mg/s. Losing 1 % of the propellant costs about 0.67 m/s of capability; losing 1 % of the pressurant lowers every pressure by 1 %, and with it the thrust, without changing the capability.

*Sanity check.* Dimensions: g/s divided by g/cm³ gives cm³/s. The helium factor $\sqrt{28.01/4.003}$ = 2.65.

*[Source: `analysis/ch16_pressure_levels.py`]*

The helium figure is the module-level acceptance criterion, measured at MEOP before and after the environmental tests (section 16.3.3). It is demanding but routinely achieved with welded joints and metal-sealed fittings; elastomer seals, threaded joints and the diaphragm's permeation are where a small module's leak budget is spent.

---

## 16.3 Tests

Figure 16.2 lays out the test sequence for EOSAT-1's module, from components to the loaded spacecraft.

![Figure 16.2](figures/out/fig_s5_16_2_test_sequence.png)

**Figure 16.2** — Test sequence for the EOSAT-1 propulsion module: component tests, module tests before and after environmental testing, and spacecraft-level tests ending with loading at the launch site.

*[Source: `figures/scripts/fig_s5_16_2_test_sequence.py`]*

### 16.3.1 Component tests: valves, transducers and filters

**Valves.** Each latch valve and the flow-control valve is tested for internal leakage across the seat, external leakage, response time (opening and closing), operating voltage range and, at qualification, cycle life. The number of cycles in qualification must cover the ground-test cycles, the in-flight cycles with margin and the cycles of any pulsed operation. EOSAT-1's FCV opens once per burn or burn segment (a few hundred times over the mission if the disposal is segmented, finding S5-DR-10), and its latch valves a few dozen times; a valve qualified for thousands of cycles has ample margin. The FCV's minimum on-time, 0.10 s [EXTENSION X4], is verified by response-time measurement at the end of qualification cycling, when the valve is most worn.

**Pressure transducer.** The transducer is calibrated across its range and temperature, because it is the only measurement of propellant remaining in a blowdown system (Chapter 13: the gas law turns pressure and temperature into ullage volume). Its accuracy sets the uncertainty of the remaining-propellant estimate and its noise the leak-detection threshold of section 16.5.

**Filter.** The filter's rating is checked against the smallest passage downstream (the thruster's injector and throat, a third of a millimetre across, Chapter 12), and its pressure drop is measured at flight flow rates.

### 16.3.2 Thruster hot fire and catalyst-bed life

Hot-fire testing in a vacuum chamber measures what Chapter 12 showed cannot be computed reliably: thrust and specific impulse against inlet pressure, impulse bit and pulse-mode performance, and the catalyst bed's warm-up and life. For EOSAT-1, the acceptance hot fire of the flight thruster should cover at least three inlet pressures across the blowdown (22, about 15 and 9.3 bar) to replace the linear $I_{sp}(P)$ and $F(P)$ of `prop.yaml` with measured curves, with more points near the low-pressure end where most of the firing time is spent (Chapter 12).

Life is qualified on separate units. ECAPS reports for its 1 N HPGP thruster 60 000 pulses, 25 hours of accumulated firing and a longest single firing of 1.5 hours [ECAPS-1N]. EOSAT-1's whole mission fires for 1.13 hours, and its longest single burn is 450 s (Chapter 12), so the reference thruster's demonstrated firing time is 22 times the mission's need. A thruster that is not the reference unit, as EOSAT-1's generic scaled thruster is not, must show equivalent evidence for its own design.

The preheat model of Chapter 13 is correlated during thermal-vacuum testing of the module: the measured time for the bed to reach 180 °C at two module temperatures fixes the heat capacity and conductance of the single-node model, which then predicts the preheat time in any orbit case.

### 16.3.3 Leak and functional tests at system level

At module level, after assembly, the module is proof-tested (lines and components at 1.5 times MDP, the tank already proof-tested at 1.25 times MDP as a component) and helium leak-tested at MEOP against the budget of Worked example 16.2. Functional tests then verify each valve's operation and position telemetry, the heater and its thermostat, the pressure and temperature telemetry, and the valve-driver power (2 W while armed or firing, `prop.yaml`). The leak and functional tests are repeated after vibration and thermal tests, because those are the tests that loosen fittings and crack welds.

A flow test with a simulant measures the system's pressure drop from tank to thruster inlet at flight flow rates, which confirms the assumption of Chapter 12 that the chamber pressure is a fixed fraction of tank pressure, and checks that no passage is blocked.

### 16.3.4 Environmental tests with propellant or simulant

The module is vibration-tested and shock-tested loaded, because the liquid's mass and slosh change the dynamic response. Loading real propellant for an environmental test adds hazard and cleaning, so a simulant with similar density and viscosity is used where possible. Water is the obvious simulant for a monopropellant of near-unit density; filled to the same volume as EOSAT-1's 322.6 cm³ of LMP-103S, it weighs 0.322 kg, 78 g less than the propellant (Problem 16.5), so the test either adds ballast or accepts a lower mass and a shifted centre of mass, which S1, *Spacecraft Structures*, must account for. After the test the simulant must be removed completely and the system dried, because residual water is incompatible with some propellants and catalyst materials. The spacecraft-level vibration levels come from the series baseline (5.57 g rms maximum predicted environment, 8.19 g rms protoflight random) and are V1's to apply.

---

## 16.4 Safety

### 16.4.1 Inhibits and the CubeSat specification

The CubeSat Design Specification requires at least three inhibits to propulsion activation, requires the propulsion system to be designed, integrated and tested to the range-safety manual it names, and treats propellants and pressurised systems as hazardous materials [CDS-14.1, §§2.1.3, 2.1.4, 2.1.6]. Section 13.5 set out the counting rule: each inhibit must on its own prevent activation, and inhibits must be independent so that one failure cannot remove two of them.

EOSAT-1's configuration has the following barriers between the stored propellant and a firing (Figure 13.1):

- the EPS `prop` power line, a switched output that is off by default and is the last line in the load-shed order (`eps.yaml`), which powers the valve drivers and the catalyst-bed heater;
- the two latch-valve branches, A and B, in parallel; the simulator model starts with branch A open and branch B closed (`prop_basic`), and arming requires either branch open;
- the normally closed flow-control valve, opened only by `PROP_EXECUTE` after a successful arm;
- in software, the two-step arming sequence with code 0xA5C3 and the nine interlocks of section 13.6.3.

**Design-review finding S5-DR-14. The two latch valves are parallel branches, so they count as one inhibit, and branch A is open at power-on.**

*Observation.* Extension X6 maps the CubeSat specification's three inhibits to latch valve A, latch valve B and the FCV. In the configuration and the simulator, A and B are alternative flow paths, either of which allows a burn, and A is open at power-on.

*Analysis.* Two valves in parallel stop the flow only when both are closed, so together they are one inhibit. With branch A open, as the simulator models it from power-on, the mechanical barriers in series are the FCV alone. Counting the EPS line switch, the hardware inhibits in series are the EPS switch and the FCV: two, against the three required. The arm code and the interlocks are software and are not usually counted for launch, when the spacecraft is unpowered or its software has not started.

*Consequence.* As modelled, the module does not meet the three-inhibit requirement of [CDS-14.1, §2.1.4], which a launch provider will check in the safety data package.

*Options.* (a) Integrate and launch with both latch valves closed (latching valves hold their position without power), so that the latch pair is one inhibit, the FCV a second and the EPS line switch a third; open branch A as a commissioning step in LEOP and make the simulator's initial state match the launch state. The three must then be shown independent: separate command and power paths for the latch drivers and the FCV driver, so that no single fault opens two. (b) Add a dedicated inhibit switch in the valve-driver supply, controlled by the deployment switches, which also gives a launch inhibit independent of the EPS software. (c) Both, for margin. Option (a) costs only a procedure and an inspection; (b) removes the dependence on that demonstration if the independence of the EPS switch and the FCV driver cannot be shown. *Owner:* S5, with V2, *Launch Interfaces and Procurement*, for the safety data package and O1 for the LEOP card that opens the latch.

**Worked example 16.3 — What an inhibit is worth.**

*Inputs.* Each inhibit fails open (or is opened inadvertently) with probability $10^{-3}$ over the launch campaign, independently [ASSUMPTION: illustrative].

*Method.* For $k$ independent inhibits in series, inadvertent activation needs all $k$ to fail: $P = p^k$.

*Result.* Three inhibits give $10^{-9}$; two give $10^{-6}$; one gives $10^{-3}$.

*Sanity check.* Each inhibit removed multiplies the probability by 1000, and the specification accordingly states its requirement as a count of inhibits. The calculation is only as good as the independence assumption: a common cause (one power bus feeding two drivers, one software fault commanding two valves) collapses two inhibits into one. Independence is therefore a verification item in its own right, closed by review of the design and by inspection of the as-built harness.

*[Source: `analysis/ch16_problems.py`]*

### 16.4.2 Handling green propellants and loading

The green monopropellants were developed to reduce the handling burden of hydrazine (Chapter 13), and they do. They remain energetic liquids. Loading is done at the launch site, or at a facility approved by the launch provider, by trained staff with protective equipment, following a written procedure with hold points, after the module has passed its final leak test with the pressurant and before the spacecraft is integrated into its dispenser. The procedure records the propellant mass loaded (by weighing), the pressurant pressure and temperature (which together fix MEOP, finding S5-DR-11), and the final leak check. Spill response, ventilation and waste disposal are planned before the propellant arrives. The launch provider's requirements govern, and V2 owns the interface; the propulsion engineer supplies the propellant safety data, the loading procedure and the module's pressure history.

### 16.4.3 Range safety documentation

A launch provider asks for a safety data package for any spacecraft carrying propulsion: the propulsion schematic with inhibits, the pressure-vessel data (materials, MEOP, MDP, proof and burst levels and test records, leak-before-burst or safe-life analysis), the propellant's hazard data, the inhibit verification records, the loading procedure and the hazard analysis. The CubeSat specification points to the range-safety manual against which the propulsion system is designed and tested [CDS-14.1, §2.1.3], and the series baseline's rideshare dispenser has its own user's guide (V2). This chapter's verification matrix, Table 16.1, Figure 13.1 corrected for finding S5-DR-14, and the hazard section of D4's FMECA are the core of EOSAT-1's package.

---

## 16.5 Flight software and FDIR for propulsion

The on-board software is the module's in-flight safety system, and its requirements come straight from `prop.yaml` and the monitoring configuration. S7 implements them; the propulsion engineer specifies them and verifies them by test.

- **Arming.** Two-step arm (`PROP_SET_BURN` then `PROP_ARM` with the code within 300 s), refused unless all nine interlocks hold, with a distinct failure code and inhibit-mask bit for each (section 13.6.3).
- **Burn aborts.** Attitude error above 2°, tank pressure below 4 bar, catalyst bed above 350 °C, burn time above 300 s, latch valves closed, propellant depleted, or the EPS `prop` line shed; each closes the FCV and sets an abort reason. A second abort latches an inhibit that only the ground can clear (`prop_basic`).
- **Monitoring.** S12 monitors the tank pressure band and its rate of change (the leak detector), the catalyst-bed temperature, propellant remaining and low thrust (`sim/docs/PROPULSION_GUIDE.md`).
- **Event actions.** S19 closes both latch branches when a leak is detected (`monitoring/s19_rules.yaml`, rule `prop_isolate_on_leak`), so the response to a leak does not wait for a ground pass.

The leak detector's sensitivity is set by the transducer. In a blowdown tank a liquid leak $\dot m_L$ enlarges the ullage at $\dot m_L/\rho$, so the pressure falls at

$$\frac{dP}{dt} = -\frac{P}{V_u}\,\frac{\dot m_L}{\rho}$$

which is larger when the tank is full (small ullage, high pressure) than late in life.

**Worked example 16.4 — Leak detection time.**

*Inputs.* The simulator's default injected leak, 2 mg/s (`prop_basic` failure specification); transducer noise 0.05 bar (1σ) [ASSUMPTION: to be replaced by the calibrated value]; detection at a 3σ pressure change, 0.15 bar; tank states at BOL (22.0 bar, 237.4 cm³ ullage) and after the active phase (14.74 bar, 0.255 kg remaining).

*Method.* The rate above; detection time = 0.15 bar / rate; propellant lost in that time.

*Result.* At BOL the pressure falls at 0.54 bar/h; the leak is detected after 16.7 min, having lost 2.0 g, and would empty the tank in 2.3 days. After the active phase the rate is 0.24 bar/h, detection takes 37.3 min and loses 4.5 g, and the remaining propellant would be gone in 1.5 days. A latch valve stuck open with a seeping FCV, modelled in the simulator at 20 mg/s by default, would empty the post-active-phase tank in 3.5 hours (Problem 16.6).

*Sanity check.* At BOL, $(22/237.4) \times (2 \times 10^{-6}/1240 \times 10^6) \times 3600$ = 0.54 bar/h. A leak of 2 mg/s is about 47 000 times the allowable propellant leak of Worked example 16.2, so it is a failure to be detected and isolated.

*[Source: `analysis/ch16_pressure_levels.py`, `analysis/ch16_problems.py`]*

The example supports the design choice of an on-board isolation rule. EOSAT-1 is in contact with a ground station for a small fraction of each orbit, so a leak that began just after a pass could run for an hour before the ground saw it; the S19 rule closes the latches within the monitoring cycle once the rate monitor trips. The isolation is only as good as the latch valves' seats, which is why internal leakage across them is a component acceptance test (section 16.3.1).

---

## 16.6 Handover to operations

The propulsion engineer's last deliverable is a package that lets the operations team fly the module safely and get the predicted performance from it. Table 16.2 lists its contents for EOSAT-1, with where each item is used in O1.

**Table 16.2** — Propulsion handover to operations.

| Item | Content for EOSAT-1 | Used in |
|---|---|---|
| Performance model | Measured $F(P)$ and $I_{sp}(P)$ from acceptance hot fire, replacing the linear model of `prop.yaml`; blowdown law with the tank's measured volume and the loaded mass | burn planning, NOM-004; `predict_burn_time_s` |
| Calibration plan | First burns sized for calibration; thrust scale factor and pointing estimated from orbit determination before and after (Chapter 7, Worked example 7.5; Chapter 9, §9.5) | commissioning |
| Limits | Tank pressure band (6–24 bar arm interlock, 4 bar abort), catalyst bed (180 °C arm, 350 °C abort), propellant floor 5 g, attitude error 2°, state of charge 45 %, burn time 300 s with the procedure to raise it | S12 monitoring, interlock table |
| Interlock and abort behaviour | Each interlock and abort code, its cause and the operator's response | NOM-013, CTG-028 |
| Preheat | Preheat time against module temperature (Worked example 13.2): arm when the bed reads 180 °C, whatever the elapsed time | NOM-013 |
| Momentum | Largest burn segment per wheel loading, dump time between segments (finding S5-DR-10) | NOM-013, NOM-014 |
| Propellant accounting | Remaining propellant from pressure and temperature, and from burn integration; their expected disagreement | trend analysis, reserve policy |
| Reserve policy | Keep 38 m/s for disposal from mid-mission (39.3 m/s if S5-DR-12 option (a) is adopted) | mission planning |
| Disposal and passivation | Burn sequence, retiming to the current apogee, depletion, venting (finding S5-DR-13), inhibit latch | NOM-014 |
| Anomaly data | Leak signatures and detection times (Worked example 16.4), stuck-valve behaviour, underperformance signature | CTG-028, training scenarios |
| As-built data | Mass properties and measured thrust offset, valve serial numbers and cycle counts, pressure history, loading record | all |

*[Source: `prop.yaml`; O1 card references as in `sim/docs/PROPULSION_GUIDE.md`]*

The simulator's training scenarios (`prop_valve_stuck_open`, `prop_slow_leak`, `prop_underperformance`, `prop_burn_eclipse_power`, `prop_attitude_loss_mid_burn`) exercise most of these items before flight, and their parameters should be updated from the as-built data so that the team trains on the module it will fly.

---

## 16.7 EOSAT-1's propulsion verification plan

**Worked example 16.5 — EOSAT-1's propulsion verification matrix.**

*Inputs.* `prop.yaml` (capability, thrust, specific impulse, tank, interlocks, aborts, arming, thrust offset, valve power, propellant), extension X6, the CubeSat specification's inhibit requirement, the IADC passivation requirement, and the model philosophy of section 16.1.

*Method.* One requirement per configuration key or external requirement, generated by script from the configuration so the matrix follows it; a method and level per requirement.

*Result.* Table 16.3: sixteen requirements, with test as a method on 13, analysis on 7, inspection on 3 and review of design on 3.

**Table 16.3** — EOSAT-1 propulsion verification matrix (A analysis, T test, I inspection, R review of design; C component, M module, S spacecraft).

| ID | Requirement | Method | Level | Evidence |
|---|---|---|---|---|
| PR-01 | Deliver at least 64.1 m/s with 0.400 kg of propellant | A, T | M | rocket equation through the blowdown (Ch 12–13); Isp(P) from hot fire at three or more inlet pressures |
| PR-02 | Thrust 0.33 N at 22.0 bar, proportional to pressure | T | C | hot-fire thrust-stand test at 22, 15 and 9.3 bar |
| PR-03 | Isp 220 s at BOL, 196 s at EOL | T | C | hot fire with propellant flow measured |
| PR-04 | 560 cm³ tank holds the load with ullage at 22.0 bar | I, A | C | volume by weighing a water fill; ullage by analysis |
| PR-05 | Tank proof and burst per ECSS-E-ST-32-02C Table 4-1 (PV 1.25/1.5 × MDP) | T, A | C | proof test of every flight tank; burst on a qualification tank, or analysis with leak-before-burst |
| PR-06 | External leak below the allowable rate over the design life | T | M | helium leak test at MEOP before and after environmental tests |
| PR-07 | Catalyst bed reaches 180 °C with 12 W in at most 20 min | T, A | M | thermal-vacuum preheat test; RC model correlation (Ch 13) |
| PR-08 | Arm refused unless all nine interlocks hold | T | S | software test of every interlock branch, then functional test on the spacecraft |
| PR-09 | Burn aborts at attitude error > 2°, P < 4 bar, catbed > 350 °C, t > 300 s | T | S | fault-injection tests in the software validation facility and on the engineering model |
| PR-10 | Two-step arming: `PROP_SET_BURN` within 300 s of `PROP_ARM` with code | T | S | command-sequence test, including stale and wrong-code cases |
| PR-11 | At least three independent inhibits to activation [CDS-14.1, §2.1.4] | R, I, T | S | inhibit-diagram review, as-built inspection, functional test of each inhibit (finding S5-DR-14) |
| PR-12 | Thrust-vector offset at most 5.0 mm from the centre of mass | I, A | S | mass-properties measurement and alignment inspection; momentum analysis (finding S5-DR-10) |
| PR-13 | Valve power at most 2.0 W while armed or firing | T | M | electrical functional test |
| PR-14 | Propellant compatible with wetted materials for the storage life | R, A, T | C | materials list review, supplier compatibility data, storage test on samples |
| PR-15 | Module survives qualification vibration and shock with propellant or simulant | T | M | random vibration and shock with simulant (V1) |
| PR-16 | Passivation possible at end of life [IADC-2025, §5.2.1] | R, A | S | design review of the venting path; depletion analysis (finding S5-DR-13) |

*[Source: `analysis/ch16_verification_matrix.py`]*

*Sanity check.* Every row of `prop.yaml` that states a performance, a limit or a protection appears in the matrix, and every test in Figure 16.2 closes at least one row. Three rows (PR-11, PR-12, PR-16) are tied to open findings and cannot close until the findings are dispositioned; PR-05 depends on the MEOP ruling of finding S5-DR-11.

The matrix makes the remaining work visible. Four of the five design-review findings of Parts IV and V meet here: the momentum finding (S5-DR-10) changes PR-12's limit from 5.0 mm to about 0.5 mm or changes the burn procedure; the MEOP finding (S5-DR-11) sets PR-05's levels; the passivation finding (S5-DR-13) decides whether PR-16 can be closed by design; and the inhibit finding (S5-DR-14) decides PR-11. A verification plan with open findings is normal at a preliminary design review; at the critical design review each should have a disposition, and at the qualification review the evidence.

---

## Verification note

This chapter's numbers are verified as follows. The proof and burst levels are products of the standard's factors and the MDP choices, with the proof factor checked against the standard's own relation. The leak budget is checked dimensionally and its helium conversion by the molecular-flow factor. The leak-detection rate is checked by hand from the gas law. The verification matrix is generated from the configuration by script, so that a change to `prop.yaml` changes the matrix. Three assumptions carry through the chapter and are to be replaced: MDP equal to MEOP at the hot-case temperature (pending the ECSS-E-ST-32 definitions and S2's temperature prediction), the 1 % leak allocations, and the transducer noise. The inhibit finding is verified by reading the simulator model; on hardware it would be verified by review of the as-built schematic and harness and by functional test of each inhibit.

## Summary

Propulsion verification shows both that the module performs and that it cannot fire unless commanded. With a protoflight approach, life and burst evidence comes from separate qualification units or analysis, and every flight tank is proof-tested and leak-tested. ECSS-E-ST-32-02C Rev.2 classifies EOSAT-1's tank as a pressure vessel by its 2.2 MPa pressure, sets proof and burst at 1.25 and 1.5 times MDP for the tank and 1.5 and 4.0 for small lines, and leaves the allowable leak rate to analysis; for a 1 % allocation over three years EOSAT-1's helium acceptance criterion is about $1.3 \times 10^{-6}$ scc/s. With the hot-case MDP of 24.76 bar the tank's proof and burst pressures are 30.9 and 37.1 bar. Hot fire replaces the configured linear thrust and specific-impulse curves; the reference thruster's demonstrated firing time is 22 times EOSAT-1's need. Inhibits must be independent and in series, and EOSAT-1's parallel latch branches count as one, which with branch A open at power-on leaves two hardware inhibits against the three required (S5-DR-14). On board, the rate monitor detects a 2 mg/s leak in 17 to 37 minutes and the S19 rule isolates it. The handover package carries the measured performance, calibration plan, limits, preheat and momentum rules, reserve policy and disposal procedure to operations.

## Problems

**16.1** *Methods.* Assign a verification method and level to each of: (a) the tank volume; (b) the arm code; (c) the minimum valve on-time; (d) the thrust offset; (e) propellant compatibility of the diaphragm; (f) the S19 leak-isolation rule.

**16.2** *Proof factor.* With an MDP of 24.76 bar, compute the proof and design burst pressures of the tank and of the 1/8-inch propellant lines.

**16.3** *Leak loss.* A seat leak of $10^{-4}$ mg/s persists for the 2-year active phase. How much propellant is lost, and what capability does that cost at 208 s?

**16.4** *Inhibit fault tree.* With inhibits that each fail independently with probability $10^{-3}$, compare the probability of inadvertent activation with three and with two inhibits. Name one common cause that would defeat the calculation for EOSAT-1.

**16.5** *Simulant.* What mass of water fills the same volume as EOSAT-1's propellant load, and what is the mass difference? What must the vibration test do about it?

**16.6** *Stuck-open valve.* A latch valve sticks open with a seeping FCV at the simulator's default 20 mg/s, after the active phase (0.255 kg remaining). How long until the tank is empty, and what does CTG-028 have to achieve in that time?

**16.7** *Handover.* For EOSAT-1, how long after a 2 mg/s leak starts at BOL will the rate monitor detect it, with 0.05 bar transducer noise and a 3σ threshold? What item of the handover package uses this number?

## Answers

**16.1** (a) Inspection (water-fill weighing), component; (b) test, spacecraft (command-sequence test); (c) test, component (response time after cycling); (d) inspection and analysis, spacecraft (mass properties, alignment); (e) review of design, analysis and test, component (materials data and storage test); (f) test, spacecraft (fault injection on the software validation facility and engineering model).

**16.2** Tank: proof 30.9 bar, burst 37.1 bar. Lines below 38 mm: proof 37.1 bar, burst 99.0 bar.

**16.3** 6.3 g; 1.04 m/s.

**16.4** $10^{-9}$ against $10^{-6}$. One power line (the EPS `prop` line) feeding both the latch drivers and the FCV driver, or one software fault commanding both.

**16.5** 0.322 kg; 78 g less than the propellant. Add ballast to match mass and centre of mass, or accept and analyse the difference (S1).

**16.6** 3.5 hours. Isolate both latch branches (the S19 rule does this on board), confirm the stuck branch, bound the remaining Δv and latch the ground inhibit, all within the time to the next pass or by on-board action.

**16.7** 16.7 minutes; the anomaly-data item (leak signatures and detection times) and the CTG-028 card.

*[Source: `analysis/ch16_problems.py`, `analysis/ch16_pressure_levels.py`]*

## References

- [CDS-14.1] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, CP-CDS-R14.1, February 2022.
- [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- [ECSS-E-35] ECSS, *Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009.
- [ECSS-E-35-01] ECSS, *Liquid and electric propulsion for spacecraft*, ECSS-E-ST-35-01C, 15 November 2008.
- [ECSS-E-32-02] ECSS, *Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025.
- [IADC-2025] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025.
- Series baseline: `books/kit/EOSAT1_SERIES_BASELINE.md`.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `eps.yaml`, `monitoring/s19_rules.yaml`; simulator model `prop_basic.py`; `sim/docs/PROPULSION_GUIDE.md`.
