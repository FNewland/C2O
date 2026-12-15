# Chapter 16 — Propulsion verification, test and safety

A propulsion module is the subsystem on a small spacecraft most able to hurt people on the ground or damage the spacecraft beside it on the launcher, because it is built to release stored energy on command. Its verification therefore has two jobs: to show that the module does what the mission needs (delivers its impulse, arms only when it should, aborts when it must, lasts as long as the mission) and to show the launch provider and the range that it cannot do anything else. A pressurised chemical module stores a gas and an energetic liquid; EOSAT-1's iodine gridded-ion thruster stores a solid at no pressure, but it carries kilovolt grids, a 60 W power unit and a corrosive propellant, and its life is counted in starts. This chapter builds the verification of EOSAT-1's thruster from the requirements in its configuration. It sets out the verification approach and model philosophy, explains why the thruster is outside the pressurised-hardware standard and keeps the former monopropellant tank as the worked example of proof, burst and leak levels, plans the unit and spacecraft tests with the cycle-life test that the mission needs, works through inhibits and launch safety, specifies the flight software and FDIR that protect the thruster in orbit, and lists what the propulsion engineer hands over to operations. Two findings shape the plan: the mission needs 848 starts against 109 in the published qualification (S5-DR-16), and the inhibit scheme of the iodine unit has to be defined and shown independent (S5-DR-14, re-scoped). Every number is computed by `analysis/ch16_pressure_levels.py`, `analysis/ch16_verification_matrix.py` and `analysis/ch16_problems.py` and recorded in `analysis/NUMBERS_ch16.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. Build a propulsion verification matrix, with a method (analysis, test, inspection, review of design) and a level for each requirement.
2. Classify propulsion hardware against ECSS-E-ST-32-02C and, where it is pressurised, define its proof, burst and leak verification levels.
3. Plan unit and system tests for chemical and electric thrusters, including a life test sized from the mission's starts and firing hours.
4. Apply launch-safety requirements, count inhibits correctly, and prepare the hazardous-materials data.
5. Prepare the propulsion handover to operations: calibrations, limits, cards and data.

---

## 16.1 Verification approach and model philosophy

ECSS distinguishes four verification methods. **Analysis** shows compliance by calculation or simulation; **test** by measuring the product's performance under specified conditions; **inspection** by examining the product or its documentation (dimensions, materials, workmanship, as-built configuration); **review of design** by showing that approved design documents meet the requirement. Each requirement is assigned one or more methods and a level (component, module or subsystem, spacecraft) at which the evidence is produced, and the assignment is recorded in a verification matrix. The propulsion standards ECSS-E-ST-35C and ECSS-E-ST-35-01C structure the propulsion-specific requirements and their verification, the second for both liquid and electric propulsion [ECSS-E-35; ECSS-E-35-01]; V1, *Assembly, Integration and Test*, covers the verification process and facilities for the whole spacecraft.

The **model philosophy** decides which physical models are built and what each is used for. The series baseline for EOSAT-1 is a protoflight model, with an engineering model for the avionics and no separate qualification model (`books/kit/EOSAT1_SERIES_BASELINE.md`). A protoflight model is tested at qualification levels for acceptance durations, so the flight hardware itself carries the qualification evidence for the design. For propulsion this needs care, because some qualification tests consume the hardware: a burst test destroys a tank, and a life test wears out a thruster's grids or catalyst bed. The usual answer, and the one assumed here, is a split.

- **The thruster unit** is a supplier's qualified product of the NPT30-I2 class, delivered loaded with iodine [ASSUMPTION: loading by the supplier, as for the flight unit Rafalskyi and colleagues describe]. Its qualification for performance, environment and life is done by the supplier on separate units, and the flight unit is acceptance-tested by firing in vacuum. EOSAT-1's mission asks more starts of it than the published qualification covers, so a life test sized to the mission is a requirement of this plan (section 16.3.2).
- **The spacecraft-level items** (power line and harness, inhibits, thermal path, plume clearance, EMC, software) are verified on the protoflight spacecraft and the avionics engineering model.
- **The flight software** is verified on the avionics engineering model and in a software validation facility before it runs on the protoflight spacecraft (S7, *Flight Software*).

The former monopropellant module needed a different split: a qualified thruster, a tank qualified by burst test on a lot sample or by leak-before-burst analysis with every flight tank proof-tested, and a protoflight module proof-tested, leak-tested and vibrated with a simulant. Section 16.2 keeps that tank as the worked example of the pressurised-hardware standard. Figure 16.1 shows the path from a requirement to its close-out.

![Figure 16.1](figures/out/fig_s5_16_1_verification_flow.png)

**Figure 16.1** — Verification flow for the propulsion module: each requirement is given a method and a level, planned in the verification matrix, evidenced by a report, record or inspection sheet, and closed at the qualification or acceptance review; a failed or waived item returns to the requirement as a finding, waiver or change.

*[Source: `figures/scripts/fig_s5_16_1_verification_flow.py`]*

---

## 16.2 Pressurised hardware: classification, MEOP, proof, burst and leak-before-burst

ECSS-E-ST-32-02C Rev.2 sets the structural design and verification requirements for pressurised hardware [ECSS-E-32-02]. Its provisions on classification, design pressures, factors and tests decide the verification of a chemical propulsion module, and its classification decides whether they apply at all.

**Classification.** The standard defines a pressure vessel as hardware designed mainly to store pressurised fluid with a stored energy of at least 19 310 J, or with a pressure of at least 0.69 MPa (or 0.10 MPa where a release would create a hazard) [ECSS-E-32-02, §3.2.36]. Other pressurised items are pressurised structures or pressure components (lines, fittings, valves, filters, transducers). A launch provider applies its own definition as well. The rideshare user's guide of the series' baseline launch defines a pressure vessel as an item with more than 20 000 J of stored energy or a maximum expected operating pressure above 100 psid (0.69 MPa) [SPX-RPUG, §5.5], close to the ECSS thresholds but a separate text, so a project classifies its hardware against both `[ASSUMPTION: clause and figures as read for the series from Version 11 of the guide; to be confirmed against the issue in force for the launch]`.

EOSAT-1's iodine reservoir holds a solid whose vapour pressure is set by temperature (Chapter 14, Table 14.3). At the 110 °C abort limit it is 10.0 kPa, and even at the 113.7 °C melting point it is 12.1 kPa, 1.7 % of 0.69 MPa and an eighth of the 0.10 MPa hazard threshold (`analysis/ch16_pressure_levels.py`). The reservoir is therefore not a pressure vessel, and the thruster has no pressurant, no pressure regulator and no high-pressure line. Its structural verification is that of any unit under the launch loads (V1). This is the largest single simplification the change of propulsion brought to the verification plan, and the rest of this section applies only to the former module, kept as a worked example.

**Design pressures.** Proof pressure is the product of the maximum design pressure (MDP) and the proof factor, and design burst pressure the product of MDP and the burst factor [ECSS-E-32-02, §§3.2.14, 3.2.41]. The standard takes its definitions of MDP and of the maximum expected operating pressure (MEOP) from ECSS-E-ST-32. In outline, MEOP is the highest pressure the hardware is expected to see in service, including the effects of temperature, and MDP adds the pressure that credible failures of other components, such as a regulator, could impose. A blowdown system with no regulator has no such failure, so this book takes MDP equal to MEOP at the maximum predicted tank temperature [ASSUMPTION: to be confirmed against the ECSS-E-ST-32 definitions].

**Factors.** Table 4-1 of the standard gives the factors for unmanned missions [ECSS-E-32-02, Table 4-1]. For pressure vessels the proof factor is 1.25 and the burst factor 1.5. For lines and fittings below 38 mm in diameter they are 1.5 and 4.0; for other pressure components, 1.5 and 2.5; for pressurised structures, 1.1 and 1.25. Where a different burst factor is agreed with the customer, the proof factor follows from it as $(1 + j_{burst})/2$ for burst factors below 2.0 [ECSS-E-32-02, §4.3.1].

**Tests and failure mode.** All pressurised hardware undergoes an initial non-destructive inspection, a proof-pressure test, a leak test and a final non-destructive inspection, which for metallic pressure vessels covers at least the weld joints [ECSS-E-32-02, §4.3.2.3]. Where a leak-before-burst failure mode is specified, it is demonstrated by analysis, test or both [ECSS-E-32-02, §4.3.2.1]. The allowable leak and permeation rates are not given as numbers: they are to be established by analysis of the pressurised system, so that it operates throughout its specified life [ECSS-E-32-02, §4.2.1].

*[Source: ECSS-E-ST-32-02C Rev.2, fetched from ecss.nl on 2026-12-01; see `SOURCES.md`, [ECSS-E-32-02]]*

**Worked example 16.1 — Former baseline: verification pressures for the monopropellant module.**

*Inputs.* The former module of Chapter 13 (§13.6). Three candidate MDPs: 22.0 bar (the configured BOL pressure, extension X6's original proposal), 24.0 bar (the arm-interlock ceiling) and 24.76 bar (the 50 °C hot case of Worked example 13.4, finding S5-DR-11). Factors from Table 4-1 as above. Tank stored energy and pressure at BOL from Table 13.1.

*Method.* Classify the tank; multiply each MDP by each factor pair.

*Result.* The tank stored 1306 J at 2.2 MPa: below the energy threshold and above the 0.69 MPa pressure threshold, so it was a pressure vessel. Table 16.1 gives the levels.

**Table 16.1** — Former baseline: proof and design burst pressures for the monopropellant module (bar), from ECSS-E-ST-32-02C Rev.2 Table 4-1 (unmanned).

| Item (factors) | MDP 22.0 bar: proof / burst | MDP 24.0 bar: proof / burst | MDP 24.76 bar: proof / burst |
|---|---|---|---|
| Tank, pressure vessel (1.25 / 1.5) | 27.5 / 33.0 | 30.0 / 36.0 | 30.9 / 37.1 |
| Lines and fittings < 38 mm (1.5 / 4.0) | 33.0 / 88.0 | 36.0 / 96.0 | 37.1 / 99.0 |
| Valves, filter, transducer (1.5 / 2.5) | 33.0 / 55.0 | 36.0 / 60.0 | 37.1 / 61.9 |

*[Source: `analysis/ch16_pressure_levels.py`]*

*Sanity check.* Each entry is a product of two given numbers; the proof factor 1.25 for the vessel agrees with the standard's relation $(1 + 1.5)/2$ = 1.25.

The choice of MDP moves every level by up to 12.5 %. Taking 22.0 bar, as extension X6 first proposed, would proof-test the tank at 27.5 bar while it could see 24.8 bar in service, leaving the proof test only 11 % above a credible operating pressure instead of the intended 25 %. The book's recommendation for the former module was the hot-case value once S2 had predicted the maximum tank temperature (finding S5-DR-11). The thruster's own inlet is qualified by its supplier; the ECAPS 1 N unit is specified for inlet pressures up to 22 bar [ECAPS-1N], so a hot-case MDP above 22 bar would also have to be checked against the thruster's qualified range.

**Leak budget.** Because the standard leaves the allowable leak rate to analysis, the propulsion engineer must derive it. The pressurant and the propellant each need a budget.

**Worked example 16.2 — Former baseline: allowable leak rates.**

*Inputs.* Pressurant 6.00 g of nitrogen (Table 13.1); propellant 0.400 kg; design life 3 years (series baseline); an allowance of 1 % of each over the life [ASSUMPTION: a budget allocation for this example]; nitrogen density at standard conditions 1.2506 kg/m³.

*Method.* Allowed mass loss divided by life, converted to standard cubic centimetres per second; for the helium test, scaled by $\sqrt{M_{N_2}/M_{He}}$ for molecular flow through a fine leak [ASSUMPTION: molecular-flow regime].

*Result.* The pressurant budget allows 0.060 g of nitrogen in 3 years, 48 scc, an average of $5.1 \times 10^{-7}$ scc/s of nitrogen, equivalent to a helium leak of $1.3 \times 10^{-6}$ scc/s ($1.4 \times 10^{-6}$ mbar L/s) in a helium leak test. The propellant budget allows 4.0 g in 3 years, $4.2 \times 10^{-5}$ mg/s. Losing 1 % of the propellant costs about 0.67 m/s of capability; losing 1 % of the pressurant lowers every pressure by 1 %, and with it the thrust, without changing the capability.

*Sanity check.* Dimensions: g/s divided by g/cm³ gives cm³/s. The helium factor $\sqrt{28.01/4.003}$ = 2.65.

*[Source: `analysis/ch16_pressure_levels.py`]*

The helium figure would have been the module-level acceptance criterion, measured at MEOP before and after the environmental tests. It is demanding but routinely achieved with welded joints and metal-sealed fittings; elastomer seals, threaded joints and the diaphragm's permeation are where a small module's leak budget is spent.

---

## 16.3 Tests

Figure 16.2 lays out the test sequence for EOSAT-1's thruster, from the supplier's unit tests to the spacecraft.

![Figure 16.2](figures/out/fig_s5_16_2_test_sequence.png)

**Figure 16.2** — Test sequence for EOSAT-1's iodine thruster: unit tests by the supplier (firing in vacuum, neutralisers, reservoir, cycle life on a qualification unit), acceptance of the delivered loaded unit, spacecraft environmental tests with the iodine loaded, and final spacecraft checks.

*[Source: `figures/scripts/fig_s5_16_2_test_sequence.py`]*

### 16.3.1 Unit tests: thrust, power, neutralisers and reservoir

**Firing in vacuum.** Thrust, specific impulse and power at the N1 and LOW operating points are measured on a thrust balance in a high-vacuum facility, because background gas changes the discharge and the measurement (Chapter 14, §14.7). Specific impulse comes from the iodine mass lost over a long firing against the integrated thrust; a firing of several hours is needed to resolve a flow of 0.07 mg/s by weighing. The acceptance firing of the flight unit confirms the operating point that `prop.yaml` uses (0.80 mN at no more than 60 W, 1165 s or better) and measures the thrust-vector direction, which this book bounds at 1° (3σ) [EXTENSION X4] until the supplier states it.

**Neutralisers.** Each of the two filament neutralisers is tested for its emission current against the beam current it must match, about 15 mA at N1 (Chapter 14, Worked example 14.2), and the switchover between them (`PROP_NEUT_SELECT`) is tested on the unit and again on the spacecraft.

**Reservoir and iodine loss.** The warm-up time from the cold-case module temperature to the 80 °C arm threshold, the thermostat's hold in the 85/95 °C band and the iodine lost per start and per cool-down are measured in thermal vacuum. These numbers replace the lumped model of Chapter 14 (Worked example 14.3) and the simulator's loss law, which Chapter 10 uses as a conservative bound (213 mg per arc).

### 16.3.2 Thruster life: hours, impulse and cycles

Life is qualified on separate units. The published evidence for the flight unit is a ground qualification of 120 hours in 109 on–off cycles; ThrustMe's 2021 conference paper reports 150 hours over 126 cycles across its test units; the rated life is about 1500 hours of firing, 5500 N s, and 3600 hours per neutraliser filament [RAFALSKYI-2021; THRUSTME-NPT30]. EOSAT-1's mission (Chapter 10, Table 10.6) needs 283 hours, 814 N s and 848 starts. Hours and impulse are inside the ratings with large margins, and the in-orbit demonstration fired for 80 to 90 minutes at a time, longer than EOSAT-1's 20-minute arcs. The starts are not covered: 848 is 7.8 times the published 109.

**Design-review finding S5-DR-16. The mission needs 848 thruster starts; the published ground qualification covers 109.**

*Observation.* Chapter 10 counts 848 firing arcs for the two-year mission and its disposal, each a full thermal and electrical cycle of the unit: reservoir warm-up from module temperature, ignition of the neutraliser and the RF discharge, grid high voltage on and off, cool-down. The published qualification covers 109 such cycles and 120 hours.

*Analysis.* The cycle stresses (thermal cycling of the reservoir and its seals, filament ignition, grid voltage transients) do not scale with firing hours, so the hour margin (283 of 1500) gives no evidence on cycles. A life test is normally run to a margin above the mission need; this book takes 1.5 times, 1272 cycles and 424 hours of firing. At one cycle per 94.5-minute orbit, the flight cadence, the test lasts 83 days.

*Consequence.* Until the cycle life is demonstrated, the mission's 848 starts, and the 505 starts of the disposal reserve in particular, rest on extrapolation.

*Options.* (a) Make a cycle-life test to 1272 cycles a requirement of the propulsion verification plan (PR-07 of Table 16.3), on a qualification unit, and ask the supplier for current life-test data, which may already cover it. (b) If the test or the data fall short, lengthen the arcs: 21.5 minutes, the power limit, needs 789 starts; about 24 minutes, with the payload standby load shed during campaigns, about 707 (Chapter 14, §14.8.7). (c) Combine the drag make-up arcs into fewer, longer campaigns. *Owner:* S5, with the supplier; D4 for the reliability case and O1 for the cycle reserve in NOM-014.

### 16.3.3 Functional and electrical tests at spacecraft level

At spacecraft level the tests verify the interfaces of Chapter 14: the `prop` power line at its 82 W rating and its 4.0 A trip, carried by three paralleled 24 AWG pairs (S3, D4); the reservoir heater and its thermostat on TCS circuit 2; the telemetry of reservoir temperature (0x0B04), vapour pressure (0x0B1C), neutraliser states (0x0B1D to 0x0B1F), beam current (0x0B20) and grid voltage (0x0B21); and the arming sequence and interlocks end to end. A full firing on the spacecraft in a vacuum chamber is possible but costly; the usual practice, assumed here, is to fire the unit at acceptance and to verify the spacecraft interfaces with the unit powered but not firing, or with a load simulator on the line [ASSUMPTION: to be agreed with the supplier and V1]. The EMC test with the RF discharge and the grid high voltage needs the unit operating, so it is either done with the unit firing in a chamber or replaced by the supplier's emission data and a spacecraft-level susceptibility test of the S-band and UHF receivers (S8).

### 16.3.4 Environmental tests with iodine loaded

The unit is vibration-tested and shock-tested loaded, because the iodine's 0.378 kg is a third of its wet mass. A solid propellant needs no simulant, does not slosh, and is not drained afterwards, which removes the cleaning and drying steps that a liquid module's environmental test needs. The thermal-vacuum test of the spacecraft includes the propulsion hot case: a 20-minute arc, or its dissipation simulated by heaters, with the module temperature measured against the +50 °C limit and the 50.6 °C that the simulator predicts (finding S5-DR-18, Chapter 14). The spacecraft-level vibration levels come from the series baseline (5.57 g rms maximum predicted environment, 8.19 g rms protoflight random) and are V1's to apply.

*Former baseline.* The monopropellant module would have needed valve cycling and seat-leak tests, transducer calibration (its only measurement of propellant remaining), a filter rating check against a 0.38 mm throat, hot fire at three inlet pressures across the blowdown, a proof test of the assembled module at 1.5 times MDP, helium leak tests before and after environmental testing, a flow test with a simulant, and vibration with water as a simulant, 78 g lighter than the propellant it replaced.

---

## 16.4 Safety

### 16.4.1 Inhibits and the CubeSat specification

The CubeSat Design Specification requires at least three inhibits to propulsion activation, requires the propulsion system to be designed, integrated and tested to the range-safety manual it names, and treats propellants and pressurised systems as hazardous materials [CDS-14.1, §§2.1.3, 2.1.4, 2.1.6]. Section 13.5 set out the counting rule: each inhibit must on its own prevent activation, and inhibits must be independent so that one failure cannot remove two of them.

An ion thruster is activated when its propellant flows and its discharge and grids are powered. EOSAT-1's configuration gives the following barriers between the stored iodine and a firing:

- the EPS `prop` power line, a switched output that is off by default and the last line in the load-shed order (`eps.yaml`), which powers the power unit and, as billed in `prop.yaml`, the reservoir heater;
- the reservoir heater on TCS circuit 2 (`HEATER_THRUSTER`), without which the iodine stays solid at a vapour pressure of a few hundredths of a kilopascal and no discharge can be held;
- the power unit's ignition and grid high voltage, enabled only by `PROP_EXECUTE` after a successful arm;
- in software, the two-step arming sequence with code 0xA5C3 and the interlocks of Chapter 9, Table 9.5.

**Design-review finding S5-DR-14 (re-scoped for the iodine baseline). The iodine unit's three hardware inhibits are not yet defined as independent.**

*Observation.* The former finding concerned the monopropellant module: its two latch valves were parallel branches, so they counted as one inhibit, and branch A was open at power-on, which left two hardware inhibits against the three required. The valves went with that module. The iodine unit offers three candidate barriers in series (line switch, reservoir heater, power-unit enable), but the heater and the power unit are both fed from the `prop` line as the configuration bills them, and the heater and the arm command are both driven by the on-board software.

*Analysis.* A common cause can collapse two inhibits into one (Worked example 16.3): one software fault that switched on the heater circuit and commanded `PROP_EXECUTE` would remove two barriers at once, leaving the EPS line switch, itself under software control. For the launch phase, when the spacecraft is unpowered, all three barriers are open-circuit, and the deployment switches hold the EPS off; the concern is in orbit and during ground testing.

*Consequence.* The safety data package cannot yet show three independent inhibits as [CDS-14.1, §2.1.4] requires; the hazard has fallen with the change of propulsion (no pressure, no liquid), but the requirement still applies to propulsion activation.

*Options.* (a) Show independence by design: a separate command path for the heater circuit and the power-unit enable, and a hardware arm input on the unit tied to the deployment switches. (b) Add a dedicated inhibit switch in the unit's supply, controlled by the deployment switches. (c) Ask the launch provider to accept an electric thruster with no stored pressure under a reduced inhibit count, with the hazard analysis as justification. *Owner:* S5, with V2, *Launch Interfaces and Procurement*, for the safety data package, S7 for the command paths and O1 for the LEOP card that enables the unit. *Severity:* Medium (was High for the former module).

**Worked example 16.3 — What an inhibit is worth.**

*Inputs.* Each inhibit fails open (or is opened inadvertently) with probability $10^{-3}$ over the launch campaign, independently [ASSUMPTION: illustrative].

*Method.* For $k$ independent inhibits in series, inadvertent activation needs all $k$ to fail: $P = p^k$.

*Result.* Three inhibits give $10^{-9}$; two give $10^{-6}$; one gives $10^{-3}$.

*Sanity check.* Each inhibit removed multiplies the probability by 1000, and the specification accordingly states its requirement as a count of inhibits. The calculation is only as good as the independence assumption: a common cause (one power bus feeding two drivers, one software fault commanding two switches) collapses two inhibits into one. Independence is therefore a verification item in its own right, closed by review of the design and by inspection of the as-built harness.

*[Source: `analysis/ch16_problems.py`]*

### 16.4.2 Handling iodine

Iodine is stored as a solid, so there is no propellant loading at the launch site and no pressurisation; the unit arrives from its supplier with its iodine in the reservoir [ASSUMPTION: as for the flight unit described by Rafalskyi and colleagues; to be confirmed in the procurement]. What remains is to keep the iodine where it is. It sublimes slowly at room temperature (0.04 kPa at 25 °C from the `prop.yaml` fit, Chapter 14) and its vapour attacks some metals and condenses on cold surfaces, so the unit's exit and any vent stay covered until late in integration, the integration area follows the supplier's handling instructions, and the spacecraft is not baked out with the reservoir open. The propulsion engineer supplies the unit's hazard data, the handling instructions and its storage temperature limits to V1 and V2.

*Former baseline.* The green monopropellants were developed to reduce the handling burden of hydrazine (Chapter 13), and they do, but they remain energetic liquids. The former module would have been loaded at the launch site or an approved facility by trained staff with protective equipment, following a written procedure with hold points, after its final leak test with the pressurant; the procedure recorded the propellant mass loaded, the pressurant pressure and temperature (which together fixed MEOP, finding S5-DR-11) and the final leak check, with spill response, ventilation and waste disposal planned in advance.

### 16.4.3 Range safety documentation

A launch provider asks for a safety data package for any spacecraft carrying propulsion. For EOSAT-1's iodine thruster it holds the inhibit diagram (finding S5-DR-14), the inhibit verification records, the hazardous-materials declaration (0.378 kg of solid iodine in the thruster, and the lithium-ion battery), the classification of the reservoir as not a pressure vessel (section 16.2), the high-voltage and RF hazard data of the power unit, and the hazard analysis. There is no pressure-vessel data, no loading procedure and no pressurant. The CubeSat specification points to the range-safety manual against which the propulsion system is designed and tested [CDS-14.1, §2.1.3], and the series baseline's rideshare dispenser has its own user's guide (V2, which owns the declarations). This chapter's verification matrix and the hazard section of D4's FMECA are the core of the package. The former module would have added the pressure-vessel data of Table 16.1, its proof and leak records and its loading procedure.

---

## 16.5 Flight software and FDIR for propulsion

The on-board software is the thruster's in-flight safety system, and its requirements come straight from `prop.yaml` and the monitoring configuration. S7 implements them; the propulsion engineer specifies them and verifies them by test.

- **Arming.** Two-step arm (`PROP_SET_BURN` then `PROP_ARM` with the code within 300 s), refused unless all interlocks hold, with a distinct failure code and inhibit-mask bit for each (Chapter 9, Table 9.5): reservoir at or above 80 °C (bit 0) and at or below 110 °C (bit 1), iodine at or above 19 g (bit 2), a healthy neutraliser selected (bit 8), and the attitude, charge, phase and daylight conditions.
- **Arc aborts.** Attitude error above 2°, reservoir below 75 °C (flow too low to hold the discharge) or above 110 °C, arc time above the 1800 s watchdog, beam faults (grid short, neutraliser failure, ignition failure), eclipse entry, or the EPS `prop` line shed; each sets an abort reason. A second abort latches an inhibit that only the ground can clear (`prop_basic`). The load-shed order is unchanged, but at 60 W the `prop` line is now the largest switchable load, so a shed in mid-arc is a realistic abort case.
- **Monitoring.** S12 monitors the reservoir temperature against a −20 to 105 °C warning band and a 110 °C alarm (0x0B04), iodine remaining below 40 g (0x0B02), the specific-impulse estimate below 900 s, which is the low-thrust trigger (0x0B0A), and Δv remaining below 40 m/s (0x0B0C) (`monitoring/s12_definitions.yaml`). An iodine loss outside firing is seen in the trend of 0x0B02 against the firing log and in the loss-rate parameter 0x0B16.
- **Event actions.** S19 aborts an arc on attitude error (rule 8001) or a reservoir out of band (8002), switches the reservoir heater off if the reservoir passes 110 °C (8003), sets the propulsion inhibit when a loss outside firing is detected (8004), disarms on safe-mode entry (8005) and aborts on critical battery charge (8006) (`monitoring/s19_rules.yaml`).

The failure modes the FDIR must handle change with the thruster: the former latch valve stuck open and tank overpressure are replaced by a failed neutraliser (A or B) and a grid short; an iodine loss and a thrust shortfall from grid erosion or low mass utilisation remain [EOSAT1-IODINE, §8.4]. D4 carries the FMECA rows.

*Former baseline.* The monopropellant module's FDIR rested on the tank pressure: a leak enlarges the ullage of a blowdown tank and lowers the pressure. Worked example 16.4 keeps that analysis as a worked example of a rate monitor sized from a transducer's noise. In a blowdown tank a liquid leak $\dot m_L$ enlarges the ullage at $\dot m_L/\rho$, so the pressure falls at

$$\frac{dP}{dt} = -\frac{P}{V_u}\,\frac{\dot m_L}{\rho}$$

which is larger when the tank is full (small ullage, high pressure) than late in life.

**Worked example 16.4 — Former baseline: leak detection time.**

*Inputs.* The simulator's default injected leak, 2 mg/s (`prop_basic` failure specification); transducer noise 0.05 bar (1σ) [ASSUMPTION: to be replaced by the calibrated value]; detection at a 3σ pressure change, 0.15 bar; tank states at BOL (22.0 bar, 237.4 cm³ ullage) and after the active phase (14.74 bar, 0.255 kg remaining).

*Method.* The rate above; detection time = 0.15 bar / rate; propellant lost in that time.

*Result.* At BOL the pressure falls at 0.54 bar/h; the leak is detected after 16.7 min, having lost 2.0 g, and would empty the tank in 2.3 days. After the active phase the rate is 0.24 bar/h, detection takes 37.3 min and loses 4.5 g, and the remaining propellant would be gone in 1.5 days. A latch valve stuck open with a seeping FCV, modelled in the simulator at 20 mg/s by default, would empty the post-active-phase tank in 3.5 hours (Problem 16.6).

*Sanity check.* At BOL, $(22/237.4) \times (2 \times 10^{-6}/1240 \times 10^6) \times 3600$ = 0.54 bar/h. A leak of 2 mg/s is about 47 000 times the allowable propellant leak of Worked example 16.2, so it is a failure to be detected and isolated.

*[Source: `analysis/ch16_pressure_levels.py`, `analysis/ch16_problems.py`]*

The example supported the former design's on-board isolation rule. EOSAT-1 is in contact with a ground station for a small fraction of each orbit, so a leak that began just after a pass could run for an hour before the ground saw it. The same argument holds for the iodine thruster's rule 8004, which sets the propulsion inhibit within the monitoring cycle when a loss outside firing is detected, without waiting for a pass.

---

## 16.6 Handover to operations

The propulsion engineer's last deliverable is a package that lets the operations team fly the thruster safely and get the predicted performance from it. Table 16.2 lists its contents for EOSAT-1, with where each item is used in O1.

**Table 16.2** — Propulsion handover to operations.

| Item | Content for EOSAT-1 | Used in |
|---|---|---|
| Performance model | Measured thrust, specific impulse and power at N1 and LOW from the acceptance firing, replacing the design values of `prop.yaml`; arc Δv and arc efficiency (Chapter 9) | arc planning, NOM-004 |
| Calibration plan | Commissioning arcs in blocks between two orbit solutions; thrust scale factor and pointing estimated from orbit determination (Chapter 7, Worked example 7.5; Chapter 9, §9.5) | commissioning |
| Limits | Reservoir 80 °C arm, 75/110 °C abort, 85/95 °C thermostat, 105 °C S12 warning; iodine floor 19 g; attitude error 2°; state of charge 45 %; firing watchdog 1800 s | S12 monitoring, interlock table |
| Interlock and abort behaviour | Each interlock and abort code, its cause and the operator's response, including neutraliser and grid faults | NOM-013, CTG-028 |
| Warm-up | Warm-up time against module temperature (Chapter 14, Worked example 14.3, replaced by the measured curve); arm when the reservoir reads 80 °C, whatever the elapsed time; heater off at the end of every arc | NOM-013 |
| Power | Arc length against season and β angle within the 1.10 power ratio (Chapter 14, §14.8.5); no arcs in eclipse | NOM-004, planner |
| Thermal | Module temperature limit and the hot-season arc length (finding S5-DR-18) | NOM-013 |
| Iodine accounting | Remaining iodine from the firing log and from the measured loss per start and cool-down; their expected disagreement | trend analysis, reserve policy |
| Reserve policy | From mid-mission keep 40 m/s of Δv, 170 h of rated firing life and 505 cycles for disposal (Chapter 10; finding S5-DR-15 on the configured 500) | mission planning |
| Life tracking | Burn counter (0x0B12) and total on-time (0x0B13) against the life-test result (finding S5-DR-16) and the neutraliser hours per filament | trend analysis |
| Disposal and passivation | 459-arc campaign with the arc centre tracking the apogee, daily orbit determination, heater, power unit and line off, inhibit latched | NOM-014 |
| Anomaly data | Neutraliser failure and switchover, grid short and restart, ignition failure, iodine loss signatures, thrust shortfall | CTG-028, training scenarios |
| As-built data | Mass properties and measured thrust offset, unit serial number and test history, measured warm-up and loss, cycle count at delivery | all |

*[Source: `prop.yaml`, `monitoring/s12_definitions.yaml`, `monitoring/s19_rules.yaml`; O1 card references as in `sim/docs/PROPULSION_GUIDE.md`]*

The simulator's failure models (neutraliser failed, grid short, iodine loss, thrust degraded) and its training scenarios exercise most of these items before flight, and their parameters should be updated from the as-built data so that the team trains on the thruster it will fly.

---

## 16.7 EOSAT-1's propulsion verification plan

**Worked example 16.5 — EOSAT-1's propulsion verification matrix.**

*Inputs.* `prop.yaml` (iodine load and residual, thrust and power in both modes, specific impulse, reservoir limits and heater, interlocks, aborts, arming, thrust offset), `simulation.yaml` (the 82 W `prop` line), Chapter 10's mission totals, extension X6, the CubeSat specification's inhibit requirement, the IADC passivation requirement, and the model philosophy of section 16.1.

*Method.* One requirement per configuration key or external requirement, generated by script from the configuration so the matrix follows it; a method and level per requirement.

*Result.* Table 16.3: nineteen requirements, with test as a method on 16, analysis on 8, review of design on 4 and inspection on 2.

**Table 16.3** — EOSAT-1 propulsion verification matrix, iodine baseline (A analysis, T test, I inspection, R review of design; C component, M module or unit, S spacecraft).

| ID | Requirement | Method | Level | Evidence |
|---|---|---|---|---|
| PR-01 | Deliver 65.76 m/s as 20-min arcs with 0.378 kg of iodine, above the 19 g residual | A, T | M | rocket equation with start-up and cool-down losses (Ch. 10); Isp and loss per firing from vacuum firing tests |
| PR-02 | Thrust 0.80 mN at ≤ 60 W (N1); 0.35 mN at ≤ 50 W (LOW) | T | °C | thrust balance in a high-vacuum facility, both modes, start and end of life test |
| PR-03 | Specific impulse >= 1165 s at N1 | T | °C | iodine mass loss over a long firing (weighing) against the integrated thrust |
| PR-04 | Reservoir reaches 80 °C with 20 W in ≤ 15 min from the cold case | T, A | M | thermal-vacuum warm-up test; lumped-node and network correlation (Ch. 14) |
| PR-05 | Not a pressure vessel: iodine vapour ≤ 12.1 kPa up to the 110 °C limit (0.69 MPa threshold) | A, R | M | vapour-pressure analysis (Ch. 14); design review of the reservoir and the 113.7 °C melting margin |
| PR-06 | Iodine lost outside firing within the propellant budget; heater-off cool-down closes the flow path | T, A | M | mass loss over repeated warm-up and cool-down cycles in vacuum (Ch. 10 uses 213 mg per arc as the bound) |
| PR-07 | Cycle life: 1272 on-off cycles (1.5 × 848) and 424 h of firing | T | °C | life test on a qualification unit, or supplier life-test data covering both (S5-DR-16) |
| PR-08 | Arm refused unless all interlocks hold (8 configured interlocks and the neutraliser check) | T | S | software test of every interlock branch on the flight software, then functional test on the spacecraft |
| PR-09 | Arc aborts at attitude error > 2.0°, reservoir < 75 °C or > 110 °C, t > 1800 s; beam faults | T | S | fault-injection tests in the software validation facility and on the EM (grid short, neutraliser, ignition) |
| PR-10 | Two-step arming: `PROP_SET_BURN` within 300 s of `PROP_ARM` with code | T | S | command-sequence test, including stale and wrong-code cases |
| PR-11 | At least three independent inhibits to activation [CDS-14.1, §2.1.4] | R, I, T | S | inhibit-diagram review, as-built inspection, functional test of each inhibit |
| PR-12 | Thrust-vector offset ≤ 5 mm from the centre of mass; thrust-vector misalignment ≤ 1° (3σ, X4) | I, A | S | mass-properties measurement and alignment inspection; beam-axis data from the supplier |
| PR-13 | prop line ≤ 82 W with heater and firing together; trip at 4.0 A; ignition 35 W | T | M | electrical functional test with the flight harness (three paralleled 24 AWG pairs) |
| PR-14 | Iodine compatible with wetted and exposed materials; no cold optical surface in view of the exit plane | R, A, T | S | material list review; supplier compatibility data; plume view-factor analysis (Ch. 14) |
| PR-15 | Unit survives qualification vibration and shock with iodine loaded | T | M | random vibration and shock on the loaded unit (V1) |
| PR-16 | Passivation at end of life: reservoir heater off, power unit off, inhibit latched [IADC-2025, §5.2.1] | R, A | S | design review; end-of-life telemetry of reservoir temperature and line state (Ch. 15) |
| PR-17 | Two neutraliser filaments, each able to neutralise the beam; switchover by command | T | °C | emission current test of each filament; switchover test |
| PR-18 | Module temperature ≤ +50 °C through a 20-min arc in the hot case | A, T | S | thermal analysis and thermal-balance test with the thruster firing or simulated (S5-DR-18) |
| PR-19 | RF discharge and grid high voltage compatible with the S-band and UHF receivers | T | S | conducted and radiated emission test with the unit firing (S8) |

*[Source: `analysis/ch16_verification_matrix.py`]*

*Sanity check.* Every row of `prop.yaml` that states a performance, a limit or a protection appears in the matrix, and every test in Figure 16.2 closes at least one row. Four rows are tied to open findings and cannot close until the findings are dispositioned: PR-07 (cycle life, S5-DR-16), PR-11 (inhibits, S5-DR-14), PR-18 (module temperature, S5-DR-18) and PR-12, whose 1° bound waits for the supplier's figure.

The matrix makes the remaining work visible, and it differs from the former module's in where the work lies. The former sixteen-row matrix had four rows (PR-05 tank proof and burst, PR-11 inhibits, PR-12 thrust offset, PR-16 passivation) held open by the MEOP, inhibit, momentum and passivation findings (S5-DR-11, -14, -10, -13). The change of propulsion closed three of those findings and removed the pressure vessel from the plan; it added a life test sized in cycles, a thermal limit at zero margin and an EMC test of a new emitter. A verification plan with open findings is normal at a preliminary design review; at the critical design review each should have a disposition, and at the qualification review the evidence.

---

## Verification note

This chapter's numbers are verified as follows. The reservoir classification rests on the vapour-pressure fit of `prop.yaml`, which reproduces the 2–6 kPa the flight unit's paper gives for 80–100 °C. The cycle-life test is sized from Chapter 10's arc count with a stated factor of 1.5. The former module's proof and burst levels are products of the standard's factors and the MDP choices, with the proof factor checked against the standard's own relation; its leak budget is checked dimensionally and its helium conversion by the molecular-flow factor; its leak-detection rate by hand from the gas law. The verification matrix is generated from the configuration by script, so that a change to `prop.yaml` changes the matrix. The assumptions to be replaced are the supplier's loading of the unit, the spacecraft-level test approach without a full firing, the 1° thrust-vector bound and, for the former module, MDP equal to MEOP, the 1 % leak allocations and the transducer noise. The inhibit finding is verified by reading the configuration; on hardware it would be verified by review of the as-built schematic and harness and by functional test of each inhibit.

## Summary

Propulsion verification shows both that the thruster performs and that it cannot fire unless commanded. With a protoflight approach, life evidence comes from separate qualification units or the supplier, and the flight unit is acceptance-tested by firing in vacuum. EOSAT-1's iodine reservoir holds at most 12.1 kPa of vapour, below the 0.69 MPa at which ECSS-E-ST-32-02C calls hardware a pressure vessel, so the proof, burst and leak verification that a chemical module needs drops out; the former monopropellant tank, kept as the worked example, was a pressure vessel by its 2.2 MPa and needed proof and burst levels of up to 30.9 and 37.1 bar. The mission's 848 starts against 109 in the published qualification make a 1272-cycle life test the central item of the plan (S5-DR-16). The unit is vibrated with its iodine loaded, needs no simulant and no loading at the launch site, and goes into the safety data package as a hazardous-material declaration of 0.378 kg of solid iodine. Inhibits must be independent and in series; the iodine unit's line switch, reservoir heater and power-unit enable have still to be shown independent (S5-DR-14). On board, S19 rules abort an arc on attitude or reservoir excursions, switch the heater off above 110 °C and set the inhibit on an iodine loss. The handover package carries the measured performance, calibration plan, limits, warm-up, power and thermal rules, reserve policy, life tracking and the disposal campaign to operations.

## Problems

**16.1** *Methods.* Assign a verification method and level to each of: (a) the reservoir warm-up time; (b) the arm code; (c) neutraliser switchover; (d) the thrust offset; (e) iodine compatibility of the surfaces in view of the exit plane; (f) the S19 rule that sets the inhibit on an iodine loss.

**16.2** *Proof factor (former baseline).* With an MDP of 24.76 bar, compute the proof and design burst pressures of the former module's tank and of its 1/8-inch propellant lines.

**16.3** *Iodine loss.* If the reservoir heater were left on for 10 minutes after each arc, at the nominal flow of 0.07 mg/s, how much extra iodine would the mission's 848 arcs lose?

**16.4** *Inhibit fault tree.* With inhibits that each fail independently with probability $10^{-3}$, compare the probability of inadvertent activation with three and with two inhibits. Name one common cause that would defeat the calculation for EOSAT-1's iodine unit.

**16.5** *Life test.* A cycle-life test runs 1.5 times the mission's starts, one cycle per 94.5-minute orbit with a 20-minute firing in each. How long does it take, and how many firing hours does it accumulate? Compare with the published qualification.

**16.6** *Neutraliser failure.* Filament A fails at the start of the disposal campaign. How many firing hours must filament B deliver to finish it, as a fraction of its 3600-hour rating? What should the operations rule be if filament A fails during the active phase instead?

**16.7** *Handover.* What warm-up time should the handover package give for a −5 °C module, from the lumped model of Chapter 14, and what replaces that figure after the thermal-vacuum test?

## Answers

**16.1** (a) Test and analysis, unit (thermal-vacuum warm-up, model correlation); (b) test, spacecraft (command-sequence test); (c) test, unit and spacecraft (emission and switchover); (d) inspection and analysis, spacecraft (mass properties, alignment); (e) review of design, analysis and test, spacecraft (materials data, view-factor analysis); (f) test, spacecraft (fault injection on the software validation facility and engineering model).

**16.2** Tank: proof 30.9 bar, burst 37.1 bar. Lines below 38 mm: proof 37.1 bar, burst 99.0 bar.

**16.3** 35.6 g, about a fifth of the iodine the simulator's model leaves after the mission.

**16.4** $10^{-9}$ against $10^{-6}$. One software fault that both switches on the reservoir heater and commands `PROP_EXECUTE`, or one power line feeding both the heater and the power unit.

**16.5** 1272 cycles; 83.5 days; 424 h of firing, 3.5 times the 120 h and 11.7 times the 109 cycles of the published qualification.

**16.6** 153 h, 4.3 % of the rating. Start the disposal campaign at once, because the second filament is the disposal's only redundancy (Chapter 15).

**16.7** 973 s (16.2 min) from −5 °C, against 719 s from 15 °C; the measured warm-up curve from the thermal-vacuum test.

*[Source: `analysis/ch16_problems.py`, `analysis/ch14_problems.py`]*

## References

- [CDS-14.1] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, CP-CDS-R14.1, February 2022.
- [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026.
- [ECSS-E-35] ECSS, *Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009.
- [ECSS-E-35-01] ECSS, *Liquid and electric propulsion for spacecraft*, ECSS-E-ST-35-01C, 15 November 2008.
- [ECSS-E-32-02] ECSS, *Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025.
- [RAFALSKYI-2021] Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access).
- [SPX-RPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021, read 2026-12-04.
- [IADC-2025] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025.
- Series baseline: `books/kit/EOSAT1_SERIES_BASELINE.md`.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `eps.yaml`, `simulation.yaml`, `monitoring/s12_definitions.yaml`, `monitoring/s19_rules.yaml`; simulator model `prop_basic.py`; `sim/docs/PROPULSION_GUIDE.md`.
