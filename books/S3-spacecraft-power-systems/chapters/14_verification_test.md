# Chapter 14 — Verifying the power system: analysis, inspection and test

> **Recommended background.** Chapter 1 (EOSAT-1's requirements, Table 1.2), Chapters 3 and 6 (cell physics and cell models), Chapter 7 (battery safety), Chapters 9 and 10 (conditioning and protection), Chapter 13 (model validation). ECSS-E-ST-10-02C Rev.1 (verification) and ECSS-E-ST-10-03C Rev.1 (testing) [ECSS-E-ST-10-02; ECSS-E-ST-10-03]; ECSS-E-ST-20C Rev.2 §5.11 [ECSS-E-ST-20]; GSFC-STD-7000B (GEVS) [GEVS]. V1, *Assembly, Integration and Test*, owns the facilities and the general test conventions.

A power system is designed by analysis and accepted by evidence. The evidence comes from four methods, defined in ECSS-E-ST-10-02 as test, analysis, review of design and inspection [ECSS-E-ST-10-02], applied at every level from a single solar cell to the spacecraft in its thermal-vacuum chamber. No ground test reproduces the orbit: there is no chamber with a real AM0 Sun, a 94-minute day and three years of radiation. So most of the power requirements of Chapter 1 are closed by analysis, and the tests exist to measure the inputs those analyses need and to find the workmanship faults that analyses cannot see. This chapter plans EOSAT-1's EPS verification: the matrix that ties each requirement to its evidence, the tests at each level and their pass criteria, the translation of a solar-simulator measurement into an orbit prediction with its uncertainty, the screening of the battery cells, and the day-in-the-life test that brings the whole system together on a solar-array simulator. It ends with the data the test campaign must hand to operations, which is where Chapter 15 starts.

## Learning objectives

By the end of this chapter you will be able to:

1. Build an EPS verification matrix that assigns a method, a level and a phase to each requirement, and plan the test sequence from cell to spacecraft.
2. Specify solar-cell, panel and wing tests, translate a calibrated solar-simulator I–V measurement to AM0 and orbit conditions, and state its uncertainty.
3. Derive battery cell screening and matching criteria from the design analysis, and specify battery acceptance and safety tests in line with JSC-20793 and the open Li-ion standards.
4. Plan unit, protection and end-to-end tests, including a day-in-the-life test driven by a solar-array simulator programmed from the energy-balance analysis.
5. Define pass/fail criteria, and list the measurements that become the in-orbit baseline.

---

## 14.1 Verification planning

### 14.1.1 The verification matrix

A verification matrix lists each requirement against the methods that will close it, the level at which each method applies (cell, panel, unit, battery, EPS, spacecraft), the model on which it is performed and the evidence that results. ECSS-E-ST-10-02 calls the resulting document the verification control document and asks that it be kept up to date as evidence arrives [ECSS-E-ST-10-02]. The matrix is written when the requirements are, because a requirement whose verification cannot be planned is usually a requirement that cannot be verified (Chapter 1, §1.3.2).

**Worked example 14.1: EOSAT-1's EPS verification matrix.** *Inputs:* the eight top-level requirements of Chapter 1, Table 1.2, with their check values; the lower-level design requirements that later chapters derived (cell parameters, battery capacity, trip levels, bus impedance, conducted emission, inhibits). *Method:* for each requirement, identify the quantity that decides it, the lowest level at which that quantity can be measured, and the analysis that carries the measurement to orbit conditions. *Result:* Table 14.1.

**Table 14.1** — EOSAT-1 EPS verification matrix (T test, A analysis, R review of design, I inspection; EM engineering model, PFM protoflight model).

| Requirement | Methods | Level and model | Evidence and pass criterion |
|---|---|---|---|
| EPS-R1, R2: EOL orbit-average power ≥ 1.05 × load with one string failed | A, supported by T | Cell lot (T), wings and panels PFM (T), EPS budget (A) | Translated wing I–V (WE14.2) in the Chapter 2/12 budget; ratio ≥ 1.05 (analysis today: 1.64 and 1.42) |
| EPS-R3: longest-eclipse DoD ≤ 35 % | A, T | Battery PFM capacity (T), budget (A) | Measured capacity in the Chapter 7 sizing; DoD ≤ 35 % (today 13.3 %) |
| EPS-R4: 16 700 cycles at nominal DoD | A, T | Cell lot life test on samples (T), ageing analysis (A) | Lot life data within the Chapter 6 fit's scatter; capacity criterion WE14.3 |
| EPS-R5: user interfaces within 24.0–33.6 V | R, then T | Datasheets and ICDs (R); units EM and PFM; spacecraft PFM | Review first: every bought unit's published input range contains the window (rail-user list, Chapter 8 §8.4.4). Then every unit performs at 24.0 V and 33.6 V on a bench supply; bus measured in all modes during the DITL. **Review not passed on two lines (S3-DR-28 thruster, S3-DR-29 S-band transceiver): a unit is not taken above its stated maximum on the bench until its supplier has confirmed what the maximum means** |
| EPS-R6: one shorted cell keeps the bus above the UV flag | A, T | Simulator (A), battery EM with cell-short emulation (T) | **Not met in the baseline (S3-DR-01)**; re-verify after the cell-count-aware ladder is implemented |
| EPS-R7: no single EPS failure removes both unswitched lines | R, T | FMECA (R), PDM-B switchover on the spacecraft PFM (T) | FMECA closed; switchover without loss of the computer (S3-DR-14 decides the method) |
| EPS-R8: LEOP tumbling generation > unswitched load | A, T | Analysis (A), LEOP rehearsal on the simulator (T) | Ratio > 1 (today 1.23) |
| Cell electrical parameters (EXT-S3-01, -02, -09) | T | Cell lot samples | AM0 I–V at 28 °C and temperature coefficients measured; assumptions in EOSAT1_EXTENSIONS replaced |
| Battery capacity, resistance, OCV curve | T | Cells (screening), battery PFM | WE14.3 criteria; measured DC resistance and C/20 OCV curve replace EXT-S3-05 and the anchored curve (S3-DR-02, S3-DR-03) |
| Over-current trip levels and coordination | A, T | PDM EM and PFM | Each trip within its set point and above inrush (Chapter 10, S3-DR-12) |
| Bus impedance and stability | A, T | EPS EM | Measured output impedance below the mask of Chapter 9 |
| Conducted emission and susceptibility | T | Units EM, spacecraft PFM | Within the project's ECSS-E-ST-20-07 tailoring (Chapter 10) |
| Inhibits, separation switches, remove-before-flight | I, T | Spacecraft PFM | Inhibit count and function per the launch provider's rules [CDS14.1]: RBF pin and three separation switches, one in the battery return (Chapter 7 §7.4.3); battery negative to structure open with all inhibits open (§7.4.5) |

*[Source: Chapter 1 Table 1.2; Chapters 5–12; ECSS-E-ST-10-02 for the method definitions]*

The matrix has features typical of a power system. Most top-level requirements are closed by analysis supported by test, so the tests are chosen to measure analysis inputs: cell coefficients, wing I–V, battery capacity and resistance. One requirement is closed against a known failure of the design (EPS-R6), and the matrix must say so until the design changes. And several lower-level requirements exist only because an analysis assumed a value; each `[EXTENSION]` or `[ASSUMPTION]` in this volume is a line in the matrix that a test will close.

### 14.1.2 Model philosophy

The model philosophy says which hardware models are built and what each is used for. ECSS-E-ST-10-03 defines qualification and acceptance testing and the levels and durations each uses [ECSS-E-ST-10-03]; GEVS gives the NASA equivalent and the protoflight approach, in which a single flight model is tested at qualification levels for acceptance durations [GEVS].

A CubeSat EPS usually follows a reduced philosophy. The EPS boards and the battery come as qualified commercial products with a heritage claim and a datasheet; the project builds an engineering model (EM) of its own EPS configuration for a flatsat, on which software, protection logic and interfaces are tested, and then a protoflight spacecraft. For EOSAT-1 this means:

- an EPS EM (MPPT, BMS, PDM boards) on the flatsat with a solar-array simulator and a battery simulator, used for functional, protection, stability and conducted-emission tests;
- a battery EM, or the flight battery under strict control, for the charge-control and thermal tests that need real cells;
- flight wings and body panels tested at panel level before integration;
- a protoflight spacecraft that goes through the environmental sequence with electrical performance tests between environments.

The risk the philosophy accepts is that a design fault found on the protoflight model is found late. The flatsat exists to move as many of those discoveries as possible onto the EM.

### 14.1.3 Test sequence

Figure 14.1 shows the flow from cell to spacecraft. Each level closes what it can reach and passes measured data upward; the analysis box carries those data to orbit conditions and closes the budget requirements.

![Figure 14.1](figures/out/fig_s3_14_1_test_flow.png)

**Figure 14.1** — EPS verification flow from cell to spacecraft and orbit. Each level closes the requirements it can reach; the analysis translates the measurements to orbit conditions.

The order inside the spacecraft campaign follows the standard environmental sequence: a baseline electrical performance test, vibration, a post-vibration test, thermal vacuum with tests at each plateau, electromagnetic compatibility, and a final test before shipment (§14.5.4). The EPS is special in one respect: it is the only subsystem whose stored energy is a hazard during the campaign itself, so the battery's state of charge, inhibits and logbook are controlled from the moment the cells arrive (§14.3.4).

---

## 14.2 Solar cells and arrays

### 14.2.1 Lot acceptance

ECSS-E-ST-20-08 sets the qualification and lot-acceptance requirements for solar cells, coverglasses, solar cell assemblies and photovoltaic assemblies, including the electrical measurements on cells and the electron and proton irradiation tests that the radiation analysis of ECSS-E-ST-20 refers to [ECSS-E-ST-20-08]. For a CubeSat buying cells already mounted on a commercial wing, the lot data come from the supplier, and the project's job is to obtain them, read them and check that they support the analysis.

For EOSAT-1 the lot data must close three assumptions of this volume. The cell area of 30.18 cm² and the temperature coefficients of the maximum-power voltage and current (EXT-S3-02) and of the open-circuit voltage (EXT-S3-09) were assumed from typical triple-junction values because no public datasheet giving them was found. The coefficients matter in two places: the hot end-of-life string voltage, which sets the buck converter's headroom (only 0.91 V by Chapter 5's estimate, finding S3-DR-15), and the cold open-circuit voltage at eclipse exit, which sets the converter's voltage rating (finding S3-DR-16). Problem 14.8 shows that a 0.2 mV/K error in the open-circuit coefficient of an 18-cell string moves the 65 °C voltage by 0.13 V, which is 15 % of the 0.91 V headroom.

### 14.2.2 Solar simulators and AM0 calibration

A solar simulator reproduces sunlight with a lamp and filters. Steady-state simulators illuminate continuously and suit small samples and long measurements; large-area pulsed simulators, or flashers, fire a light pulse of a few milliseconds during which an electronic load sweeps the I–V curve, and suit whole panels and wings because the pulse does not heat the sample. Three properties characterise a simulator: how closely its spectrum matches AM0 in each wavelength band, how uniform its irradiance is over the test plane, and how stable it is during the measurement.

The simulator's intensity is set with a reference cell: a cell of the same type as the test article whose short-circuit current under true AM0 is known. NASA Glenn calibrates such cells on high-altitude aircraft flights that carry them above most of the atmosphere and extrapolates to zero air mass [Scheiman2002]; the calibration chain from flight data to the AM0 short-circuit current is documented in an open NASA report [Myers2018]. In the laboratory, the operator adjusts the simulator until the reference cell reads its calibrated current, then measures the test article.

A triple-junction cell complicates this, because its current is set by whichever junction generates least (Chapter 3, §3.3.1). If the simulator's spectrum is slightly richer in blue than AM0, the top junction of the test cell generates more current and the cell may become limited by a different junction than in orbit. The spectral mismatch factor $M$ corrects the measured current for the difference between the simulator's spectrum and AM0, weighted by the spectral responses of the test and reference cells; flashers for multi-junction cells use several lamp channels so that each junction can be set separately. A measured current is divided by $M$ before it is used. An error of 1 % in $M$ is a 1 % error in power (problem 14.1).

### 14.2.3 Panel and wing tests

Each panel and wing is tested after assembly and again after the environmental tests that might crack cells or interconnects:

- I–V curve of each string under the flasher, translated to AM0 and 28 °C;
- electroluminescence imaging, in which a forward current through the string makes the cells emit infrared light and cracks show as dark lines;
- insulation resistance between the cell circuit and the substrate, and continuity of each string and its return;
- bypass-diode and blocking-diode function, checked by forward and reverse current;
- after thermal cycling and vibration, the same measurements repeated and compared with the first set.

GSFC-STD-1000 Rev. I includes a rule on solar array qualification and calibrated I–V testing among its design and verification rules for flight systems [GSFC-STD-1000I].

**Worked example 14.2: from a flasher measurement to orbit power.** *Inputs.* One EOSAT-1 wing: two parallel strings of 18 cells [EXTENSION EXT-S3-03], cells as in Chapter 3 [EXTENSION EXT-S3-01, -02, -09]. For this example the "true" wing is the single-diode cell model of Chapter 5 with a current factor of 0.96 for cell mismatch (1 %), interconnects (1 %) and coverglass (2 %), all assumptions. The measurement is synthetic: the flasher set by its reference cell to 1300 W/m², a spectral mismatch factor of 1.010, the wing at 25.0 °C, 120 I–V points with 0.1 % electrical noise (all assumptions for the example) (`analysis/ch14_iv_translation.py`).

*Method.* Translate each measured point to AM0 (1361 W/m²) and 28 °C:

$$I_c = \frac{I_m}{M}\,\frac{1361}{E_m} + \frac{dI_{sc}}{dT}\,(28 - T_m)$$

$$V_c = V_m + \frac{dV_{oc}}{dT}\,(28 - T_m) - R_s\,(I_c - I_m)$$

with the wing's temperature coefficients (+0.58 mA/K for current, −108 mV/K for the 18-cell open-circuit voltage) and series resistance (0.92 Ω, from the cell fit). Find the maximum-power point of the translated curve. Then carry it to orbit with the configuration's chain: the power coefficient −0.0020 /K to 65 °C, the MPPT factor 0.97 and the harness factor 0.95, and the age factor 0.9175 for three-year EOL.

*Results.*

- Measured: short-circuit current 0.9595 A, maximum power 40.86 W.
- Translated to AM0 and 28 °C: 42.05 W at 43.23 V, against 42.02 W for the true wing, an error of +0.07 %. Without the translation the measured power would be 2.75 % low.
- Predicted delivered power at normal incidence: 35.88 W at BOL and 32.92 W at EOL, against 34.95 W and 32.06 W in the configuration (0.120 m² of cells times K) [NUMBERS H3.5].

**Table 14.2** — Uncertainty budget for the wing prediction (relative, one standard deviation; values are assumptions typical of a calibrated flasher, stated for the example).

| Contribution | 1σ |
|---|---|
| Reference-cell calibration | 1.0 % |
| Spectral mismatch factor | 0.7 % |
| Irradiance non-uniformity | 1.0 % |
| Temperature measurement (1 K) | 0.2 % |
| Electrical measurement | 0.2 % |
| Repeatability | 0.3 % |
| **Measurement at AM0, 28 °C** | **1.63 %** |
| Orbit temperature (10 K) | 2.16 % |
| Tracking and conversion | 1.0 % |
| Harness | 1.5 % |
| **Prediction at BOL** | **3.25 %** |
| Three-year age factor | 3.0 % |
| **Prediction at EOL** | **4.42 %** |

*[Source: analysis/ch14_iv_translation.py]*

With a coverage factor of 2, the wing's AM0 maximum power lies between 40.68 and 43.42 W, its BOL delivered power between 33.55 and 38.21 W, and its EOL delivered power between 30.01 and 35.83 W. The configured EOL value, 32.06 W, sits inside the band.

![Figure 14.2](figures/out/fig_s3_14_2_iv_cal.png)

**Figure 14.2** — Synthetic flasher measurement of one EOSAT-1 wing at 1300 W/m² and 25 °C, the curve translated to AM0 and 28 °C with its k = 2 measurement band, and the true wing. Right: the power curves near the maximum-power point.

*Sanity checks.* The translated curve recovers the true wing to 0.07 %, well inside the 1.63 % measurement uncertainty, which checks the algebra. A second route to the delivered power takes Chapter 5's 36-cell wing at 65 °C after the MPPT and harness factors, 36.93 W [ch05 N5.15], and applies the same 0.96 assembly factor: 35.45 W. The 1.2 % difference from 35.88 W comes from the temperature translation: Chapter 5 translated its diode model, whose power falls by 8.45 % from 28 to 65 °C, while this example uses the configuration's linear coefficient, 7.4 % over the same range.

The example also measures the configuration's inherent factor. Referred to the 0.1086 m² of cells actually laid on the wing, the predicted power implies an inherent factor of 0.964, against the 0.85 that `eps.yaml` applies to 0.120 m². The two descriptions give the same wing power to within 2.7 %, because the configuration's larger area absorbs most of its lower factor; a measured wing would replace both with one number. The largest term in the EOL uncertainty is the age factor, which a ground test cannot reduce, and the next is the orbit temperature, which S2's correlated thermal model would.

### 14.2.4 Deployment tests

A wing that does not deploy is the single largest loss in the open failure record of small satellites (Chapter 1, §1.4.2). EOSAT-1's wings are held by a burn-wire hold-down and release mechanism and deploy on springs in about 30 s (`eps.yaml`, `wing_deploy_time_s`). The deployment test programme verifies:

- release on the flight burn-wire circuit, powered from the battery at the end of its LEOP discharge, at the cold-case temperature;
- full deployment and latching with the gravity offloaded, with the deployment time measured;
- the deployment-status telemetry (`wing_status`, 0x0144) and the change in array current when each wing opens;
- the number of release actuations on the flight hardware counted against the mechanism's allowance.

The power analysis supplies the test's motivation and one of its limits: with the wings stowed and the spacecraft tumbling, the battery loses 6.2 Wh per orbit and reaches the 50 % LEOP abort threshold in about ten hours (Chapter 12, Table 12.3), so the release circuit must work on the first attempt from a partly discharged battery.

---

## 14.3 Batteries

### 14.3.1 Cell screening

Li-ion cells from one production lot differ in capacity, internal resistance and self-discharge. A battery with one weak cell behaves as a battery of weak cells, because in a single series string the weakest cell reaches its voltage limits first. Screening measures every cell, rejects the ones outside limits and selects a matched set. NASA's guidelines on Li-ion use in space set out cell selection, matching and acceptance [McKissock2009]; GomSpace cites them as the basis of its cell flight acceptance test and states that its cells pass JSC 66548 lot tests [GS-cell]. The Aerospace Corporation's open Li-ion battery standard covers cell and battery qualification and acceptance [Ang2021], and ECSS-E-HB-20-02 is ESA's handbook of Li-ion test methods [ECSS-E-HB-20-02].

The limits should come from the design, and the next example derives them.

**Worked example 14.3: EOSAT-1's cell acceptance and matching criteria.** *Inputs.* The governing battery sizing case of Chapter 7: 96.3 Wh of nameplate energy, set by cycle life with 20 % fade [ch07 N7.11]; eight cells in series at 3.6 V nominal and 3.5 Ah to 2.5 V (3.1 Ah to 2.95 V) at 1.5 A [GS-cell]; the D1 cycle-life fit $N = 618\,\mathrm{DoD}^{-1.88}$ [ch06]; the eclipse current at the nominal load, 0.795 A [ch06 N6.10]; the datasheet impedance limit, 40 mΩ at 1 kHz; the slope of the anchored OCV curve at 50 % state of charge [ch06]. *Method:* derive each limit from the quantity it protects (`analysis/ch14_acceptance.py`). *Results:* Table 14.3.

**Table 14.3** — EOSAT-1 cell acceptance and matching criteria derived from the design.

| Criterion | Limit | Derivation |
|---|---|---|
| Capacity, 1.5 A to 2.5 V, 20 °C | ≥ 3.34 Ah (95.5 % of datasheet) | 96.3 Wh / 8 cells = 12.04 Wh per cell at 3.6 V |
| Capacity, 1.5 A to 2.95 V | ≥ 2.96 Ah | same fraction of 3.1 Ah |
| Capacity matching | every cell within ±1.5 % of the set mean | half of the 3.8 % sizing margin (100/96.3 Wh), rounded down; the weakest cell then cycles 1.5 % deeper and loses 2.8 % of cycle life |
| AC impedance at 1 kHz | ≤ 40 mΩ | datasheet limit [GS-cell] |
| Impedance matching | within ±10 % of the set median | 2.5 mW of extra heat and 3.2 mV of voltage spread at 0.795 A: negligible, so the limit screens for outliers |
| DC resistance at 10 s | measured and recorded | replaces EXT-S3-05 and closes S3-DR-02 |
| Self-discharge | OCV drop over a 14-day stand at 50 % SoC, temperature-controlled; reject cells more than 5.6 mV below the lot mean or outside 3σ | a 50 µA internal leak removes 0.48 % of charge in 14 days, 5.6 mV on the OCV slope of 11.6 mV per % |
| OCV curve | C/20 charge and discharge on lot samples | replaces the anchored curve and closes S3-DR-03 |

*[Source: analysis/ch14_acceptance.py; GS-cell; Chapters 6 and 7]*

*Check.* The capacity criterion and the governing sizing case are the same number expressed per cell, so a pack of eight cells that just pass holds exactly 96.3 Wh, which is what Chapter 7 requires at BOL for the end-of-life case to close with 20 % fade. The matching band trades the sizing margin against the yield of the screening: problem 14.3 shows that from a lot with a 1.2 % standard deviation of capacity, 79 % of cells fall inside a ±1.5 % band, so eleven cells must be screened to find eight, before spares and destructive samples.

Figure 14.3 shows why screening needs a population. It applies the EOSAT-1 limits, scaled to a 2.0 Ah rating, to seven 18650 cells from NASA's open PCoE dataset that were tested at 22–24 °C with 2 A constant-current discharges [PCoE-battery]. Their first-cycle capacities to a common 2.7 V cut-off range from 1.687 to 2.035 Ah, a spread of 19.1 % of the mean, and their resistances (EIS series plus charge-transfer resistance) from 99.7 to 224.8 mΩ. Only one cell passes the capacity limit, and the largest set within the matching window has two cells. The recomputed capacity of B0005, 1.8565 Ah, agrees with the dataset's own field, 1.857 Ah, which checks the extraction.

![Figure 14.3](figures/out/fig_s3_14_3_acceptance.png)

**Figure 14.3** — Illustrative screening of seven NASA PCoE 18650 cells against EOSAT-1-derived limits scaled to a 2.0 Ah rating. Only B0006 passes the capacity limit; the largest matched set (B0005, B0007) has two cells. The PCoE cells were a laboratory population that was never screened as a flight lot.

### 14.3.2 Battery acceptance

Once the cells are assembled into the BPX pack, the battery is accepted as a unit. The acceptance tests repeat the cell measurements on the pack and add the ones that only the assembly can fail:

- capacity at room temperature over the configured charge window, with the pass criterion of WE14.3 multiplied by eight: at least 96.3 Wh;
- DC resistance at 10 s and AC impedance, compared with the sum of the cell values;
- charge retention over a defined stand;
- insulation resistance between the cell circuit and the case;
- function of the battery-management protections (cell over- and under-voltage, temperature, balancing) and of the integral heater and its thermostat;
- vibration at acceptance level and thermal vacuum with charge and discharge cycles, with capacity and resistance measured before and after;
- mass, dimensions and the status of the vent paths.

The pack's datasheet gives the reference values and the 8S-1P configuration [GS-BPX]; the project's acceptance report records the measured ones, and those become the battery's entries in the in-orbit baseline (§14.6).

### 14.3.3 Safety tests

Battery safety tests are destructive and are done on lot samples, never on the flight battery. JSC-20793 sets the battery safety requirements for crewed vehicles, which also apply to CubeSats deployed from or near them: cell screening, protection against overcharge, over-discharge and external short, venting, and resistance to thermal-runaway propagation [JSC-20793D]. NASA's work on propagation in 18650 packs shows how cell spacing, interstitial materials and venting paths decide whether one cell's failure spreads [Darcy2018]. GomSpace's cells carry a current-interrupt device and a vent [GS-cell].

The EPS-level safety checks that are not destructive belong in the matrix too: the count and function of the inhibits between the battery and the loads, the deployment switches and the remove-before-flight pin, verified by inspection and by test on the protoflight spacecraft against the CubeSat Design Specification and the launch provider's rules [CDS14.1]. Chapter 7 derived EOSAT-1's inhibit scheme; its verification is a continuity measurement in each switch state and a functional test that the spacecraft stays unpowered with any one inhibit closed.

### 14.3.4 Storage and handling during AIT

A battery that is mishandled during assembly, integration and test can lose capacity before launch, or worse. The rules are simple and must be written down: store at the state of charge and temperature the supplier recommends, never deep-discharge, charge only with the controlled ground charger or the flight charge controller, and record every charge, discharge, temperature excursion and mechanical event in the battery logbook from the day the cells arrive (Chapter 7, §7.6). The logbook is the battery's history, and the in-orbit capacity estimate of Chapter 15 starts from the last capacity it records.

The day-in-the-life test of §14.5.2 uses the flight battery for a day. Twenty-four hours is 15.24 orbits, so 15 cycles of about 13 % depth of discharge: 0.09 % of the 16 699 cycles of the three-year requirement (`analysis/ch14_ditl_profile.py`). The cycles are negligible; the test's risk lies in handling.

---

## 14.4 Power conditioning and distribution

### 14.4.1 Unit tests

The EPS boards are tested on the flatsat with a solar-array simulator (SAS), a battery or battery simulator, and electronic loads. The tests measure the quantities that Chapters 9 and 10 assumed:

- **MPPT converter efficiency** at the operating points of Chapter 9 (cold eclipse exit, hot end of life, quarter power), against the analysed 0.962 to 0.985 [ch09 N9.15–N9.18];
- **tracking efficiency** with the SAS programmed to move the I–V curve as an orbit does, against the perturb-and-observe simulation of Chapter 9 (99.84 % with a 0.3 V step);
- **charge control**: the constant-current limit (3.4 A), the constant-voltage set point and its accuracy, the termination current and the re-arm threshold, and the low-temperature charge inhibit that Chapter 11 recommended (finding S3-DR-20);
- **telemetry calibration**: each current and voltage channel against a reference meter over its range. The gain uncertainty of the string-current channels decides how small a string loss operations can detect (Chapter 15, WE15.1);
- **bus output impedance** across frequency, against the mask of Chapter 9 (§9.4.2);
- **distribution**: switch on-resistance, line-current telemetry, the PDM-B switchover with the computer powered (finding S3-DR-14).

### 14.4.2 Protection tests

A protection test proves that a protection works by making it operate, and the art is to do so without damaging the flight hardware. Over-current trips are tested with an electronic load on each line, raising the current in steps until the line opens and recording the trip current and time. At EOSAT-1's payload trip, 2.5 A at a 33.4 V bus for the 50 ms trip time, the load absorbs 4.2 J; a staircase from 0.1 to 2.5 A in one-second steps takes 0.30 Wh from the source (problem 14.5). The test verifies the configured levels and, once the design adopts them, the proposed levels of Chapter 10 (finding S3-DR-12).

The under-voltage ladder and the load shed are tested with a battery simulator, a bidirectional supply that emulates the battery's open-circuit voltage and resistance, never with the flight battery, because the test must take the bus down through every rung to the cascade level at 25.9 V. The test checks each rung's voltage, the shed order, one line shed per step, the 0.5 V restore hysteresis, and the events and telemetry at each step. When the cell-count-aware ladder of Chapter 11 is implemented (finding S3-DR-01), the same test is repeated with the battery simulator emulating a seven-cell pack.

---

## 14.5 System-level tests

### 14.5.1 Solar-array simulators and battery simulators

At spacecraft level the arrays are replaced by a solar-array simulator, a programmable supply that presents the EPS with the I–V curve of each array channel. A SAS channel is set by four numbers, short-circuit current, open-circuit voltage and the maximum-power point, and the better units interpolate a full curve from them and update it in time. EOSAT-1 needs nine channels, one per MPPT channel of its layout [EXTENSION EXT-S3-10]: four wing strings, the +X and −X strings and the short ±Y and +Z strings on boost channels.

The SAS rating follows from the array analysis. The highest open-circuit voltage is the cold beginning-of-life wing string at eclipse exit, 58.1 V at −60 °C [ch05 N5.10], so each 18-cell channel needs at least 60 V. The largest channel current is about 0.4 A in the end-of-life profile below (Table 14.4) and somewhat more at beginning of life. A battery simulator is used in place of the flight battery wherever a test must drive the bus outside the battery's safe range.

### 14.5.2 End-to-end and day-in-the-life tests

An end-to-end test runs the EPS with its real loads through the spacecraft's operating sequence. The day-in-the-life (DITL) test is the longest version: 24 hours of the mission timeline, with passes, captures, eclipses and the SAS reproducing the array output of each orbit. It is the only ground test in which the energy balance of Chapter 12 is measured on the flight hardware.

**Worked example 14.4: the SAS programme for EOSAT-1's DITL.** *Inputs.* The sizing case: three-year EOL at the worst-generation β (−30.66°, eclipse fraction 0.35756) [NUMBERS H1, H2]; the nominal attitude with tracked wings; the plane-of-array constant $K_{EOL}$ = 267.2 W/m²; channel areas from the configured cell areas (0.060 m² per wing string, as in Chapter 9; ±X 0.060 m²; ±Y 0.030 m²; +Z 0.018 m²); the cell model of Chapter 5 at EOL for the shape of each channel's curve; the wing temperature history from the simulator's thermal network (provisional, EXT-S3-07), applied to every channel as an assumption until S2 supplies body-panel temperatures.

*Method.* At each 10 s step, the power each channel must deliver at its terminals is $K_{EOL}/\eta_{MPPT}$ times its area times its illumination, because the EPS under test applies its own MPPT loss. The maximum-power voltage is the number of cells times the cell's EOL maximum-power voltage at the channel temperature; the current follows from the power, and the short-circuit current and open-circuit voltage from the cell model's ratios (`analysis/ch14_ditl_profile.py`).

*Results.*

**Table 14.4** — SAS programme for one orbit of EOSAT-1's DITL at EOL and the worst β (peak values over the orbit).

| Channel | Cells | Area (m²) | Peak power (W) | Peak Isc (A) | Peak Voc (V) |
|---|---|---|---|---|---|
| Wing strings (four, each) | 18 | 0.060 | 14.22 | 0.389 | 54.07 |
| +X | 18 | 0.060 | 14.22 | 0.378 | 44.52 |
| −X | 18 | 0.060 | 14.22 | 0.322 | 54.07 |
| −Y | 9 | 0.030 | 4.21 | 0.230 | 27.03 |
| +Z | 5 | 0.018 | 4.26 | 0.414 | 14.06 |
| +Y | 9 | 0.030 | 0 (dark all orbit at β < 0) | — | — |

*[Source: analysis/ch14_ditl_profile.py]*

The SAS delivers 47.05 W at its terminals averaged over the orbit and 75.9 W at its peak. After the 0.97 MPPT factor the orbit average is 45.64 W, against 45.67 W from the closed form of Chapter 2, a difference of 0.07 % from the 10 s discretisation. The wing channel's maximum-power voltage runs from 49.6 V at eclipse exit, with the wing at −49.0 °C, to 37.9 V in the hot part of the arc.

![Figure 14.4](figures/out/fig_s3_14_4_sas.png)

**Figure 14.4** — SAS programme for an EOSAT-1 DITL at EOL and the worst β. Top: power per channel group over one orbit from eclipse exit. Bottom: the wing channel's open-circuit and maximum-power voltages and the wing temperature.

*Pass criteria.* With the nominal timeline of loads, the per-orbit balance is +35.8 Wh before charge losses (H6.1: 35.9 Wh), with 48.7 Wh of sunlit surplus offered to the battery and 12.9 Wh drawn in eclipse. The test passes if the measured orbit-minimum state of charge settles near the simulator's 86.9 % for the same profile [ch11 N11.5], the battery returns to the end of its constant-voltage phase in every orbit, the bus stays inside 24.0–33.6 V, no protection operates, and the energy measured at the SAS terminals and at the loads closes to within the telemetry calibration. A second DITL orbit with the SAS reproducing a stuck drive at the worst seize angle (11.95 W of generation, Chapter 5) shows the negative balance and the protection ladder working on flight hardware; from 90 % state of charge the bus reaches the under-voltage flag in about four hours (problem 14.6).

### 14.5.3 EMC tests

Conducted emissions on the power lines are measured with line impedance stabilisation networks at the units' inputs and at the spacecraft bus, and conducted susceptibility by injecting ripple and transients on the bus while the units operate (Chapter 10). ECSS-E-ST-20-07 sets the EMC requirements and test methods that a project tailors [ECSS-E-ST-20-07]. The power system adds its own precautions. The SAS is itself a switching source, and its output ripple must be well below the bus ripple being measured, or the test measures the SAS. And bonding between units and structure is measured against the project's bonding requirement, for which NASA-STD-4003A gives classes and resistance limits [NASA-STD-4003A].

The magnetic moment of the power circuits, which Chapter 10 found comparable with the AOCS's residual-dipole allowance for an unfortunate string return path, is checked by measuring the spacecraft's dipole with the arrays powered from the SAS and with them unpowered.

### 14.5.4 Environmental test sequence and electrical performance between tests

GEVS describes an environmental verification programme in which electrical performance tests are repeated between environments, so that a change caused by vibration or thermal vacuum is caught and attributed to the environment that caused it [GEVS]. For the EPS, a short electrical performance test (bus voltage, line switching, telemetry plausibility, battery voltage and temperature) runs after each environment, and a full one (SAS-driven charge and discharge, protection checks, array string continuity) at the start and end of the campaign.

Thermal vacuum adds tests that only it can do: the battery heater's thermostat cycling at 5 and 10 °C, the charge controller's behaviour with a cold battery (finding S3-DR-20), the cold start of the EPS from the battery after a long cold soak, and the wing temperatures and string voltages at the hot and cold plateaus where the wings are in the chamber. Each comparison with the previous test uses the same SAS programme and the same load timeline, so that the only variable is the hardware.

---

## 14.6 Test as you fly

"Test as you fly, fly as you test" asks that the ground tests reproduce the flight sequence and configuration wherever possible, and that every exception be listed and covered by analysis. The Aerospace Corporation's guidance on CubeSat mission success puts test-as-you-fly of the deployment and power-on sequence among its central recommendations [Venturini2017]. The open failure record shows why: ASUSat-1 and FalconSat-1 were lost within days because the array could not charge the battery [Jacklin2019], a fault that a test reproducing the first hours of flight on the flight hardware would have found.

For EOSAT-1 the flight sequence to reproduce runs from separation: the deployment switches release, the 30-minute separation timer holds every switched line off, the computer and receiver start on the battery, the AOCS detumbles, the wings deploy on the burn-wire circuit, and LEOP-007 powers the switched lines in dependency order (Chapter 1, §1.5.1). A test on the protoflight spacecraft runs that sequence with the SAS programmed for the tumbling, stowed configuration and then for deployed wings, with the battery starting at its launch state of charge. The exceptions are known and few: the deployment is tested with gravity offloaded, the SAS reproduces the array's electrical output but not its thermal behaviour, and the radiation environment is covered entirely by analysis (Chapter 4).

The last product of the verification campaign is the in-orbit baseline, the set of ground measurements against which flight telemetry will be compared. For the EPS it contains: each string's translated I–V curve and its short-circuit current at a known temperature; the battery's measured capacity, 10 s DC resistance and C/20 OCV curve; the calibration of every EPS telemetry channel; each line's current at each operating mode; and the final state of charge and logbook at launch. Problem 14.7 computes the first number operations will compare: the power the spacecraft should generate when it is Sun-pointed in COM-001. Chapter 15 starts from this baseline.

---

## Summary

- EOSAT-1's EPS requirements are closed mostly by analysis supported by test; the tests measure analysis inputs (cell coefficients, wing I–V, battery capacity and resistance) and find workmanship faults. The verification matrix of Table 14.1 records one requirement, EPS-R6, as not met in the baseline (S3-DR-01).
- A calibrated flasher measurement, translated to AM0 and 28 °C with the spectral mismatch, temperature and series-resistance corrections, recovers the true wing to 0.07 %; uncorrected, it would be 2.75 % low. The predicted EOL delivered power of one wing is 32.9 W with a k = 2 band of 30.0 to 35.8 W, which contains the configured 32.1 W.
- Cell screening limits derived from the design are a capacity of at least 3.34 Ah to 2.5 V (95.5 % of datasheet), matching within ±1.5 %, impedance within ±10 % of the set median, and a self-discharge stand sensitive to a 50 µA leak (5.6 mV in 14 days). The measured DC resistance and C/20 OCV curve close S3-DR-02 and S3-DR-03.
- Protection tests use electronic loads and a battery simulator; the under-voltage ladder must never be exercised on the flight battery.
- The DITL test reproduces the EOL worst-β orbit on a nine-channel SAS delivering 47.05 W at its terminals (45.64 W after the MPPT factor, within 0.07 % of the closed form); its pass criteria come from the energy budget and the simulator's state-of-charge prediction.
- Test as you fly means reproducing the separation, power-on and deployment sequence on the protoflight spacecraft, and handing operations a baseline of measured array, battery and telemetry data.

---

## Problems

**14.1 Spectral mismatch.** A flasher set to 1361 W/m² by its reference cell gives a test cell a short-circuit current of 0.500 A. The spectral mismatch factor is 1.02. What is the AM0 short-circuit current, and what error results if $M$ is ignored?

**14.2 Calibration budget.** Recompute the measurement uncertainty of Table 14.2 for a flasher with 2 % irradiance non-uniformity, keeping the other terms. State the expanded uncertainty with k = 2.

**14.3 Screening yield.** A lot of cells has a mean capacity of 3.52 Ah and a standard deviation of 1.2 % of the mean, normally distributed. What fraction passes the 3.34 Ah limit of Table 14.3? What fraction lies within ±1.5 % of the lot mean, and how many cells must be screened to find eight?

**14.4 Protoflight sequence.** Write the order of tests and electrical performance tests for EOSAT-1's protoflight spacecraft, from arrival of the integrated spacecraft to shipment, and say where the battery's state of charge is checked.

**14.5 Protection test energy.** The payload line trips at 2.5 A after 50 ms on a 33.4 V bus. How much energy does the electronic load absorb during the trip? How much energy does a staircase test from 0.1 A to 2.5 A in 0.1 A steps of 1 s draw from the source?

**14.6 A stuck drive in the DITL.** The SAS reproduces a drive stuck at the worst seize angle of Chapter 5, giving 11.95 W of orbit-average generation, with the nominal load of 22.9 W. Ignoring charge efficiency, how long does the battery take to fall from 90 % to the 45.8 % state of charge at which the open-circuit voltage reaches the under-voltage flag?

**14.7 The first commissioning number.** In COM-001 the spacecraft is Sun-pointed with both wings tracking and the +X face to the Sun. Compute the expected generation at BOL and at EOL with the configured K, and compare the EOL value with the card's statement that about 74 W is expected at end of life.

**14.8 Coefficient sensitivity.** The open-circuit voltage coefficient of the cell is −6.2 mV/K instead of the assumed −6.0 mV/K. By how much does the 18-cell string's voltage change when it is translated from 25 to 28 °C, and when it is carried from 28 to 65 °C? Express the second as a fraction of the hot EOL string voltage of 37.30 V.

### Answers

14.1 0.490 A; 2.0 % high if $M$ is ignored.
14.2 2.38 %; 4.76 % with k = 2.
14.3 0.99998 (essentially every cell); 0.789; 11 cells, before spares and destructive samples.
14.4 Arrival inspection and baseline full electrical performance test (EPT) with the SAS; battery logbook and state-of-charge check; vibration in each axis with a short EPT after each; thermal vacuum with short EPTs at each plateau, heater and cold-charge checks, and a full EPT at the end; EMC; deployment and test-as-you-fly sequence; final full EPT; battery set to launch state of charge, inhibits and remove-before-flight verified before shipment.
14.5 4.2 J; 0.30 Wh.
14.6 The deficit is 10.95 W; 44.2 Wh takes 4.04 h.
14.7 87.4 W at BOL and 80.2 W at EOL (0.300 m² × K); the whole-spacecraft peak at EOL is 80.8 W. The card's 74 W at end of life is low by about 6 W (finding S3-DR-25).
14.8 10.8 mV from 25 to 28 °C; 133 mV from 28 to 65 °C, 0.36 % of 37.30 V and 15 % of the 0.91 V buck headroom of Chapter 5.

*[Source: analysis/ch14_problems.py; out/ch14_problems.json]*

---

## References

- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. https://ecss.nl/list-of-published-ecss-standards-long/
- [ECSS-E-ST-10-03] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/
- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-E-ST-20-08] ECSS, *Space engineering — Photovoltaic assemblies and components*, ECSS-E-ST-20-08C Rev.2, 20 April 2023. https://ecss.nl/standard/ecss-e-st-20-08c-rev-2-photovoltaic-assemblies-and-components-20-april-2023/
- [ECSS-E-HB-20-02] ECSS, *Space engineering — Li-ion battery testing handbook*, ECSS-E-HB-20-02A, 1 October 2015. https://ecss.nl/
- [ECSS-E-ST-20-07] ECSS, *Space engineering — Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022. https://ecss.nl/list-of-published-ecss-standards-long/
- [GEVS] NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021. https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000
- [GSFC-STD-1000I] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 2025. https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf
- [JSC-20793D] Russell, S., *Crewed Space Vehicle Battery Safety Requirements*, JSC-20793 Rev. D, NASA JSC, March 2017. https://ntrs.nasa.gov/citations/20170009182
- [Darcy2018] Darcy, E. et al., *Driving Design Factors for Safe, High Power Batteries for Space Applications*, NASA JSC, 2018. https://ntrs.nasa.gov/citations/20180004170
- [McKissock2009] McKissock, B., Loyselle, P. & Vogel, E., *Guidelines on Lithium-ion Battery Use in Space Applications*, NASA/TM-2009-215751, 2009. https://ntrs.nasa.gov/citations/20090023862
- [Ang2021] Ang, V. J. & Zimmerman, A. H., *Lithium-ion Battery Standard for Spacecraft Applications*, Aerospace Report TR-RS-2021-00017, The Aerospace Corporation, 2021.
- [Scheiman2002] Scheiman, D. et al., *A Summary of the 2000–2001 NASA Glenn Lear Jet AM0 Solar Cell Calibration Program*, NASA GRC, 2002. https://ntrs.nasa.gov/citations/20030000610
- [Myers2018] Myers, M. G. & Snyder, D., *Calculation Method for Predicting AM0 Isc from High Altitude Aircraft Flight Data*, NASA GRC, 2018. https://ntrs.nasa.gov/citations/20180006888
- [Venturini2017] Venturini, C. C., *Improving Mission Success of CubeSats*, Aerospace Report TOR-2017-01689, The Aerospace Corporation, 2017. https://aerospace.org/sites/default/files/maiw/TOR-2017-01689.pdf
- [Jacklin2019] Jacklin, S. A., *Small-Satellite Mission Failure Rates*, NASA/TM-2018-220034, 2019. https://ntrs.nasa.gov/citations/20190002705
- [CDS14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, 2022.
- [NASA-STD-4003A] NASA, *Electrical Bonding for NASA Launch Vehicles, Spacecraft, Payloads, and Flight Equipment*, NASA-STD-4003A w/Change 1, revalidated 2026.
- [GS-cell] GomSpace A/S, *NanoPower Battery 3500 mAh Datasheet*, DS 1076871, rev. 1.0.0, 2026.
- [GS-BPX] GomSpace A/S, *NanoPower BPX 100 Wh Datasheet*, DS 1076870, rev. 1.1.0, 2026.
- [PCoE-battery] Saha, B. & Goebel, K., "Battery Data Set", NASA Prognostics Data Repository, NASA Ames Research Center, 2007.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `simulation.yaml`; procedures `commissioning/eps_checkout.md` (COM-001).
