# Chapter 13 — Verification Planning and Close-out

> **Recommended background.** ECSS-E-ST-10-02C Rev.1 (Verification), clauses on the verification process and its document requirements definitions; ECSS-Q-ST-10-09C (Nonconformance control system); NASA Systems Engineering Handbook, §5.3 (product verification). This chapter continues *Concurrent Spacecraft Design* (D1) Chapter 14, which defines the ATIR(D) methods and builds a first compliance matrix, and it uses the requirement baseline of Chapter 2, the configuration control of Chapter 6, the budgets of Chapter 7 and the review rules of Chapter 9. The environmental test campaign itself belongs to V1, *Assembly, Integration and Test*.

*EOSAT-1, Monday 11 May 2026: acceptance review.* The protoflight model is back from its environmental tests, and the board's first document is a table of thirty requirement lines with a status against each. Two years earlier, at the system requirements review, every EOSAT-1 requirement already carried a verification method, and that column of the requirement set was a promise. Between the preliminary design review and the acceptance review the project has to turn each promise into evidence: an analysis report that someone else can rerun, a test report with the configuration of the article under test, an inspection record, a review-of-design report, or a demonstration logged on the simulator. This chapter is about the planning and bookkeeping that make the evidence arrive on time, at the right level, against the right baseline, and about what the project does when it does not. It writes EOSAT-1's verification plan, keeps a verification control document for thirty of its requirements, turns the simulator's power-budget tool into a verification by analysis that runs on every configuration change, and closes the operations requirements by demonstration before the operational readiness review. Along the way the close-out exposes six open findings, three of them owned by other volumes, and one gap between an automated check and the requirement it is meant to verify.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write a verification plan to ECSS-E-ST-10-02C Rev.1 with verification levels, stages, methods and a model philosophy, and explain how each choice follows from the requirement and the risk.
2. Maintain a verification control document (VCD), close requirements with evidence of the right kind, and roll its status up for a review.
3. Plan verification by analysis as a check that runs on every configuration change, and specify its pass rule so that it verifies the requirement as written.
4. Handle nonconformances, deviations and waivers at the qualification and acceptance reviews, and decide which open items may cross into orbit.
5. Compute what a run of successful demonstrations proves, and argue the close-out of a requirement that cannot be tested.

---

## 13.1 From ATIR(D) to a verification programme

D1 Chapter 14 ends with a compliance matrix: each requirement of a Phase A design is given one or more of the methods analysis, test, inspection, review of design and demonstration, and a short line saying how it will be shown. That matrix answers the question "can this requirement be verified?" A verification programme answers four more: at which level of the product tree, in which stage of the project, on which model, and with what evidence closing it.

The five methods themselves do not change after SRR. ECSS-E-ST-10-02C Rev.1 recognises test, analysis (which includes verification by similarity), review of design and inspection; NASA practice in the NASA Systems Engineering Handbook lists analysis, demonstration, inspection and test, and treats demonstration as its own method where ECSS treats it as a kind of test [ECSS-E-ST-10-02] [NASA-SEH]. D2 keeps D1's five-letter set, A, T, I, R and D, so that a requirement written in either tradition maps cleanly.

*[Source: ECSS-E-ST-10-02C Rev.1, verification methods; NASA SEH §5.3; D1 §14.2]*

What changes is everything around the method. In Phase A a line such as "SR-PWR-001: analysis, then test" is enough. By CDR the same line has to say which analysis (the simulator's power-budget tool, at the end-of-life sizing case, at the worst solar beta angle of the year), which test (an illumination test of the protoflight model's arrays at acceptance), which configuration each is run against, and what number passes. By the acceptance review (AR) each line needs a pointer to a report and a status. Between those dates the requirement may change (Chapter 6), its budget may shrink (Chapter 7), the hardware may fail a test and be reworked, and the team that wrote the line may have left. The verification programme is the machinery that keeps the line and its evidence in step through all of that.

The rest of the chapter builds on the following properties of that machinery.

**Every requirement has exactly one owner of its closure.** A line closed "by system test" with no named owner is closed by nobody. The VCD names the person or organisation who will produce and sign the evidence.

**Evidence is tied to a configuration.** A test report on the engineering model is evidence for the design; a test report on the protoflight model after a harness rework is evidence for the hardware that will fly. The VCD records which baseline (Chapter 6) the evidence was produced against, so that a later change reopens exactly the lines it affects.

**Closure criteria are written before the evidence exists.** The threshold that closes a line is written into the line at PDR. A team that decides what "pass" means after it has seen the result has stopped verifying and started describing.

---

## 13.2 The verification plan

### 13.2.1 Levels, stages and methods

ECSS-E-ST-10-02C Rev.1 asks the supplier for a verification plan, with its content fixed by a document requirements definition (DRD) in the standard's annexes, and expects it to mature with the design through Phases B and C [ECSS-E-ST-10-02]. EOSAT-1 issues it in draft at PDR and updates it at CDR. The plan sets out the verification strategy in three dimensions.

*Verification levels* follow the product tree (Chapter 8): equipment, subsystem, element or spacecraft, and system including the ground segment. A requirement is verified at the lowest level at which the evidence is still conclusive and at the highest level at which the interfaces it depends on are present. EOSAT-1's imager supply interface IR-PL-001 (5.0 V, 5.5 W imaging, 2.4 W standby) is verified at subsystem level on the FlatSat, where the electrical power subsystem and the imager engineering model meet; verifying it on the protoflight spacecraft as well adds nothing but cost. Its downlink requirement SR-LNK-001, by contrast, depends on the transponder, the antenna, the attitude, the ground station and the link software at once, and only a system-level test with a station closes it.

*Verification stages* follow the project timeline. ECSS names qualification, acceptance, pre-launch, in-orbit and, for returning vehicles, post-landing [ECSS-E-ST-10-02]. Qualification shows that the design meets its requirements with margin; acceptance shows that a particular unit, built to the qualified design, is free of workmanship defects; pre-launch checks show that nothing changed between acceptance and the launch pad; in-orbit verification closes what only the space environment can show, such as the pointing of the imager against a star field or the first image.

*Verification methods* are chosen per requirement and per stage. A single requirement often uses two: analysis to close it on the design at CDR, test or inspection to confirm it on the flight hardware at AR. In the 30-line sample of §13.3, 17 lines use two methods.

**Table 13.1** — Verification method by stage: what each method is good for on a small spacecraft, and what it cannot do.

| Method | Strong at | Weak at | Typical EOSAT-1 use |
|---|---|---|---|
| Analysis (A) | Cases that cannot be tested on the ground (end-of-life power, orbit lifetime, radiation dose, worst beta angle); exploring every case cheaply; rerunning after every change | Only as good as its model; a model must itself be validated by test or published benchmark | SR-PWR-001 by `power_budget.py`; SR-DV-001 by the rocket equation; SR-EOL-001 by orbit decay |
| Test (T) | Direct evidence on real hardware; finds what nobody modelled | Expensive; tests one article in one configuration; some environments cannot be reproduced | Protoflight random vibration and thermal vacuum (V1); RF tests at 2025/2200 MHz; FlatSat bus tests |
| Inspection (I) | Presence, configuration, workmanship, mass, dimensions, labels | Says nothing about performance | PFM mass 12.38 kg; harness redundancy; connector keying |
| Review of design (R) | Requirements that are met by the design itself (redundancy, use of a standard, a documented process) | Can miss errors that only build or test reveal (Genesis, Chapter 16) | Cold redundancy SR-RED-001 at CDR; operating rules in the flight operations manual |
| Demonstration (D) | Functional and operational behaviour with a pass/fail outcome; procedures | Few runs prove little statistically (§13.2.3) | Operations cards flown on the simulator; command-loss transponder switch |

*[Source: ECSS-E-ST-10-02C Rev.1; NASA SEH §5.3; D1 §14.2; EOSAT-1 lines from X-04]*

### 13.2.2 Model philosophy and test facilities

The model philosophy says which physical models the project builds and what each is for. It is a cost and risk decision made at PDR, and the verification plan is where its consequences are written down. The series baseline fixes EOSAT-1's philosophy: a protoflight model (PFM) for the spacecraft, plus an engineering model for the avionics, and no separate qualification model [EOSAT1_SERIES_BASELINE]. D2's schedule adds an engineering model and a qualification-level test campaign for the imager, the one unit whose technology readiness at PDR (TRL 5, X-05) did not justify a protoflight approach on its own, and a FlatSat from PDR plus three months [EXTENSION X-07].

The protoflight choice has three verification consequences that the plan must state openly.

1. **Qualification and acceptance happen on the same article.** The PFM is tested to protoflight levels (qualification levels at acceptance durations), so a single campaign closes both stages. For EOSAT-1 the random-vibration protoflight level is 8.19 grms against a maximum predicted environment of 5.57 grms [EOSAT1_SERIES_BASELINE]; V1 derives both numbers and owns the test.
2. **Every anomaly in the campaign is a flight anomaly.** There is no qualification model to absorb a failure. A rework on the PFM reopens every VCD line whose evidence came from the reworked area, and the plan names the regression tests that close them again.
3. **The design margin is shown once.** Units that are not tested at qualification levels anywhere (the catalogue avionics) rely on supplier qualification data, which the verification plan accepts by review of design on the condition that the unit, its configuration and its environment match the supplier's qualification. That condition is the one Genesis broke (Chapter 16), so the plan lists what "match" means for each such unit. A launch provider can set a narrower rule than the standards: the rideshare user's guide of the baseline launch is understood to exclude qualification by similarity at spacecraft level, so supplier data can support a unit and cannot replace the spacecraft's own protoflight test (to be confirmed against the provider's guide, section 6; V1 and V2 own the reading).

The plan also names the facilities. A small team owns few of them: a FlatSat on a bench, a ground-station link through a partner, and the open simulator that O1 uses as EOSAT-1's operations-validation facility [O1]. Vibration, thermal-vacuum and RF anechoic facilities are booked, and their booking dates are schedule items with long lead (Chapter 11).

### 13.2.3 What a demonstration proves

Demonstrations close many operations requirements, and a team should know what a run of successful demonstrations can and cannot prove. If a function succeeds with probability $R$ on each independent trial, the probability that it succeeds $n$ times in a row is $R^n$. A demonstration of $n$ successes with no failure supports, at confidence $C$, the claim that the reliability is at least $R_L$ when the chance of seeing $n$ successes from a function with reliability $R_L$ is no more than $1-C$:

$$R_L^{\,n} = 1 - C$$

Solving for the number of trials needed to show reliability $R$ at confidence $C$ gives the zero-failure (success-run) formula:

$$n = \frac{\ln(1-C)}{\ln R}$$

rounded up to the next integer. Table 13.2 evaluates it.

**Table 13.2** — Number of consecutive successful trials with no failure needed to demonstrate reliability $R$ at confidence $C$.

| $R$ | $C$ | $n$ (exact) | $n$ (trials) | $R^n$ |
|---|---|---|---|---|
| 0.90 | 0.90 | 21.85 | 22 | 0.0985 |
| 0.95 | 0.90 | 44.89 | 45 | 0.0994 |
| 0.99 | 0.90 | 229.11 | 230 | 0.0991 |
| 0.90 | 0.50 | 6.58 | 7 | 0.4783 |

*[Source: analysis/ch13_verification.py (13D); NUMBERS.md]*

The check in the last column is the binomial statement itself: with $n$ trials, $R^n$ falls just below $1-C$, and with $n-1$ it would not. Read the other way, five successful demonstrations of a deployment at 90 % confidence show a reliability of at least $0.1^{1/5} = 0.631$, and one successful demonstration shows only 0.100. A single successful run of the command-loss transponder switch on the FlatSat therefore shows that the function exists and is wired correctly, which is what the requirement asks, and says almost nothing about how often it will work. Reliability claims for a CubeSat come from analysis, heritage data and parts quality (D4, *Product Assurance and Reliability*), and the verification plan should say so instead of letting a demonstration carry a claim it cannot support.

---

## 13.3 The verification control document

### 13.3.1 What the VCD holds

The verification control document is the living record of verification. ECSS-E-ST-10-02C Rev.1 defines its content by DRD: for each requirement, the method or methods, the level and stage, the reference to the planned activity, the reference to the evidence and the close-out status [ECSS-E-ST-10-02]. EOSAT-1 presents it at every review from PDR onwards, and at AR it is the main input to the decision. Once the requirement set is kept as YAML (Chapter 2), the VCD is generated from the requirement records and the evidence records, and it is exactly as correct as those data.

D2 writes EOSAT-1's VCD as the output of a small script over the requirement baseline [EXTENSION X-04]. The tool that will own this function in the series, `se_trace` (T1 in the C2O tool map), is planned and not yet built; the chapter's numbers come from `analysis/ch13_verification.py`, which holds the 30-line sample and computes its roll-up. Appendix B describes the fields and checks a tool needs; the script implements the subset this chapter uses.

### 13.3.2 Worked example 13A: a 30-line VCD for EOSAT-1

**Inputs.** Thirty requirements: the 17 seed requirements of X-04 (mission, system, interface and operations), four more from Chapter 2's seed set (pointing SR-AOCS-001, 0.10° at 3σ; ground sample distance SR-PL-001, at most 40 m; thermal limits SR-THM-001; mission duration MR-003), and nine system and subsystem requirements added here on the launch environment, radiation shielding, watchdog, clock drift, fault protection, frequency coordination, the CubeSat deployment rule, the drag area used in lifetime analysis and the propulsion arming interlocks [EXTENSION X-04 addendum]. Each threshold is a configuration value or a value of the series baseline; each line's planned closure stage is D2's verification plan (an assumption of this volume, built on the review dates of X-07).

**Method.** Each line is assigned methods, a level, a planned closure stage (CDR, QR, AR, ORR or in-orbit at the CRR) and a state at AR. The script counts, rolls up and checks that every line is counted once.

**Table 13.3** — EOSAT-1 verification control document, 30-line sample, state at the acceptance review (11 May 2026). Levels: M mission, S system, SS subsystem, I interface, O operations. "Planned (ORR)" and "planned (IOV)" lines are not due by AR.

| ID | Lvl | Methods | Closes at | State at AR | Evidence (abridged) |
|---|---|---|---|---|---|
| MR-001 | M | T, D | CRR | planned (IOV) | EM band test at QR; first light and calibration in orbit |
| MR-002 | M | A | CDR | closed | orbit analysis; launch-provider orbit |
| MR-003 | M | A, R | CDR | closed | 2-year ΔV budget; 3-year EOL power case |
| SR-MASS-001 | S | I | AR | closed with RFD | PFM mass 12.38 kg against 12.00 kg; deviation and mission-specific allocation |
| SR-PWR-001 | S | A, T | AR | closed | `power_budget.py` at worst beta; array illumination test |
| SR-PWR-002 | S | A, R | CDR | closed by operating rule | imaging duty ≤ 77.9 % in the flight operations manual |
| SR-LNK-001 | S | A, T | AR | closed | link-budget ladder; RF compatibility test with a station |
| SR-DAT-001 | S | A, D | ORR | planned (ORR) | end-to-end data flow, image dump at 128 kbit/s |
| SR-DV-001 | S | A | CDR | closed | rocket equation: 354.3 against 65.76 m/s |
| SR-EOL-001 | S | A | CDR | closed | decay analysis: 4.2 years at solar minimum |
| SR-RED-001 | S | R, I | AR | closed | design review at CDR; PFM harness inspection |
| SR-AOCS-001 | S | A, T | CRR | planned (IOV) | AOCS simulation, 0.10° at 3σ; sensor tests; COM-003/005 in orbit |
| SR-PL-001 | S | A, T | CRR | planned (IOV) | geometry 33.4 m against ≤ 40 m; EM optical test; first light |
| SR-THM-001 | S | A, T | AR | **open (NCR)** | thermal network; PFM thermal vacuum; S2 findings open |
| SR-LCH-001 | S | T | AR | closed | PFM random vibration at protoflight level |
| SR-RAD-001 | S | A | CDR | closed | dose-depth analysis with 2.5 mm Al (D3) |
| SR-WDG-001 | SS | I, T | AR | **open (NCR)** | config 30 s; manual 10 s |
| SR-CLK-001 | SS | A, T | AR | **open (NCR)** | config 12 ppm; manual "< 1 ms/day" |
| SR-FDIR-001 | S | T, D | ORR | planned (ORR) | 17 protection rules exercised |
| SR-ITU-001 | S | A | CDR | **open (finding)** | S-band PFD against ITU Article 21 (L1, S8) |
| SR-CDS-001 | S | I, T | AR | **open (finding)** | first transmission against the CDS 45-minute rule (V2, V1) |
| SR-DRAG-001 | S | A | CDR | **open (finding)** | drag area 0.07 m² below the 0.0827 m² ram face (S5) |
| SR-PROP-001 | SS | T, D | ORR | planned (ORR) | arm interlocks: PFM functional test; simulator demonstration |
| IR-EPS-001 | I | T | QR | closed | FlatSat bus test, 24.0–33.6 V at every user |
| IR-PL-001 | I | T | QR | closed | EM imager on FlatSat |
| IR-TTC-001 | I | T | AR | closed | PFM RF test, 2025.0/2200.0 MHz |
| IR-GS-001 | I | A | ORR | planned (ORR) | station acceptance data, G/T 18.5–22.0 dB/K |
| OR-001 | O | T, D | ORR | planned (ORR) | separation-timer test; LEOP simulation |
| OR-002 | O | T, D | ORR | planned (ORR) | command-loss switch: FlatSat test; simulator run |
| OR-003 | O | D | ORR | planned (ORR) | 73 cards flown on the simulator; static audit |

*[Source: analysis/ch13_verification.py (13A); requirement thresholds from X-04 and sim/configs/eosat1; series findings from EOSAT1_SERIES_BASELINE.md]*

**Result.** Table 13.4 rolls the VCD up the way a review board reads it.

**Table 13.4** — Roll-up of the 30-line VCD.

| Quantity | Value |
|---|---|
| Lines by level (M / S / SS / I / O) | 3 / 17 / 3 / 4 / 3 |
| Lines using each method (T / A / D / I / R) | 17 / 16 / 7 / 4 / 3 |
| Lines using two methods | 17 |
| Lines planned to close at CDR / QR / AR / ORR / CRR | 8 / 2 / 10 / 7 / 3 |
| Lines due by AR | 20 |
| Lines closed at AR | 14 (70.0 % of those due) |
| of which closed with a deviation (RFD) | 1 (SR-MASS-001) |
| of which closed by an operating rule | 1 (SR-PWR-002) |
| Lines open at AR (nonconformance or finding) | 6 |
| Lines planned for in-orbit verification | 3 |

*[Source: analysis/ch13_verification.py (13A); NUMBERS.md]*

**Check.** The script asserts that the counts by stage and by state each sum to 30. A second check is the closure curve itself (Figure 13.2): the achieved count at AR (14) plus the six open lines equals the 20 lines due by AR.

![Figure 13.2](figures/out/fig_d2_13_2_vcd.png)

**Figure 13.2** — VCD closure for the 30-line EOSAT-1 sample: lines planned to close by each review, and lines closed at each review as recorded at the acceptance review.

*[Source: analysis/ch13_results.json; figures/scripts/fig_d2_13_2_vcd.py]*

**Reading the result.** Two of the six open lines are documentation nonconformances found by inspection at the physical configuration audit: the on-board computer's watchdog period is 30 s in the configuration and 10 s in the subsystem manual, and its clock drift is 12 ppm (about 1.04 s per day) in the configuration and "< 1 ms/day" in the manual [EOSAT1_SERIES_BASELINE]. Neither changes the hardware; both would mislead an operator who reads the manual during an anomaly, which is why a physical configuration audit compares the as-built documentation with the as-built item as well as the item with its drawing. S6 and S7 own both findings. Three more open lines are series findings owned by other volumes: the S-band power flux density against the ITU Radio Regulations Article 21 limits (L1, S8), the first transmission against the CubeSat Design Specification's 45-minute rule (V2, V1), and the drag area used in the lifetime and drag make-up analyses, below the spacecraft's own ram-face area (S5). The sixth, the thermal requirement, is open on the two thermal findings S2 owns: the on-board computer's red-high limit above its part rating, and imager survival in the cold load-shed case.

The open lines are where D2's job lies. The VCD makes them visible with an owner each, and §13.5 shows how the board treats them. The three lines planned for in-orbit verification (the mission's spectral bands, the pointing accuracy and the ground sample distance) were given that closure stage at PDR, and the commissioning cards of O1 Chapter 15 carry them.

### 13.3.3 Closing a line: what counts as evidence

A line moves to "closed" when its evidence exists, has been reviewed and matches the closure criterion. ECSS names the evidence documents: test reports, analysis reports, review-of-design reports and inspection reports, each by DRD [ECSS-E-ST-10-02]. Three rules keep closure honest on a small project.

1. The evidence names the configuration: the Git tag of the configuration it was produced against (Chapter 6), and for hardware the serial number and build state.
2. The person who closes the line is not the person who produced the evidence. On a seven-person team this can be as simple as a second signature in the pull request that changes the line's status.
3. A line closed by analysis names the analysis's own validation. `power_budget.py` ticks the same electrical power and thermal models that the simulator flies; those models are validated against the configured loss stack and the battery's open-circuit-voltage curve (S3, *Spacecraft Power Systems*, owns that validation), so the analysis inherits their status.

---

## 13.4 Continuous verification: analysis in CI

### 13.4.1 Why analysis must rerun

An analysis report is a snapshot. It verifies the requirement against the configuration that existed on the day it was run. EOSAT-1's own history shows how quickly that day passes: the configuration files record the orbit moving from 450 km to 513 km, the on-board computer's power line being rebalanced from 15 W to 6 W, and the focal-plane cooler line drifting to 10 W in one file while two others still said 15 W [EXTENSION X-10]. Each of those changes could have invalidated a power or ΔV closure that had been signed off. The header of `sim/tools/power_budget.py` names the cure: the tool derives everything from the configuration, sweeps the worst case, and its exit status is non-zero when the closure fails, so that the closure claim belongs to the continuous-integration job.

*[Source: sim/tools/power_budget.py (module docstring); X-10]*

A continuous-integration (CI) check of this kind is verification by analysis with three properties a signed report lacks. It runs on every change to the configuration, so its evidence is never older than the configuration. It fails loudly, so a margin violation blocks the change that caused it. And its pass rule is code, so a reviewer can read exactly what it checks.

### 13.4.2 Worked example 13B: the power budget as a verification

**Inputs.** The EOSAT-1 configuration at O1 number-log commit 2373ae0; `sim/tools/power_budget.py --profile all --report json`; requirement SR-PWR-001 ("positive end-of-life power in nominal imaging at worst beta, with margin at least the GSFC phase value") and the tool's default gate, a margin ratio of at least 1.10 with no load-shed event.

**Method.** The tool propagates the orbit, finds the worst-case solar beta angle over a year (β = −31.2°, day 345) and the deepest-eclipse day (β = −20.8°, day 95), ticks the production power and thermal models through twelve orbits for each operating profile at the end-of-life sizing case, and reports orbit-average generation, orbit-average load, the margin ratio (generation over load), load-shed events and the minimum battery state of charge. `analysis/ch13_verification.py` runs it, applies the tool's own gate and, separately, applies the same rule to the profile that matches the requirement's wording.

**Result.**

**Table 13.5** — `power_budget.py` results at the end-of-life sizing case: orbit-average generation and load, margin ratio, load-shed events and minimum state of charge over twelve orbits.

| Case | Profile | Generation (W) | Load (W) | Ratio | Shed events | Min SoC (%) |
|---|---|---|---|---|---|---|
| Worst beta (β = −31.2°) | quiescent | 45.07 | 19.81 | 2.275 | 0 | 88.0 |
| | nominal | 45.07 | 22.86 | 1.971 | 0 | 86.9 |
| | nominal imaging | 45.07 | 26.47 | 1.702 | 0 | 86.8 |
| | manoeuvre | 45.07 | 25.82 | 1.745 | 0 | 86.3 |
| | continuous imaging | 45.07 | 46.10 | 0.978 | 12 | 40.0 |
| Deepest eclipse (β = −20.8°) | nominal | 46.99 | 22.93 | 2.049 | 0 | 85.3 |
| | nominal imaging | 46.99 | 26.39 | 1.780 | 0 | 85.2 |
| | continuous imaging | 46.99 | 46.57 | 1.009 | 0 | 54.6 |

*[Source: sim/tools/power_budget.py run of 2026-12-01 via analysis/ch13_verification.py (13B); raw output analysis/ch13_power_budget_run.json]*

The tool exits with status 0: its gate passes. The worst nominal ratio is 1.97 and the worst nominal-imaging ratio is 1.70, both well above 1.10, with no load shedding. The design imaging duty that keeps the ratio at 1.10 at worst beta is 77.9 %, the value SR-PWR-002 carries as an operating rule.

**Check.** The script recomputes every ratio as generation divided by load and asserts agreement to $10^{-9}$, and it recomputes the 77.9 % duty by the linear interpolation between the nominal and continuous-imaging profiles that the tool documents:

$$d = \frac{P_{gen}/1.10 - P_{nom}}{P_{cont} - P_{nom}} = \frac{45.07/1.10 - 22.86}{46.10 - 22.86}$$

which gives 77.9 %. As a limiting case, the continuous-imaging profile at worst beta (ratio 0.978, twelve shed events, state of charge down to 40.0 %) is exactly the operator error that risk R-06 of X-09 describes, and it is the reason SR-PWR-002 exists.

**A finding in the gate.** Reading the tool's code shows that its gate examines the profile named `nominal` only. SR-PWR-001 is written for nominal operations *with imaging*, the `nominal_imaging` profile. Today both pass with room to spare, so nothing is wrong with the spacecraft. The verification is still weaker than it looks: a configuration change that added, say, 15 W to the imager would leave the `nominal` profile untouched, the gate green, and the requirement broken. D2 records this as finding **D2-DR-15** (Appendix G), with three options:

- (a) extend the gate to every profile that a requirement names (`nominal` and `nominal_imaging`), the smallest change and the one D2 recommends;
- (b) reword SR-PWR-001 to the `nominal` profile and add a separate requirement for imaging, which moves the problem without solving it;
- (c) keep the gate and add a second CI job in the requirement repository that reads the tool's JSON output for the requirement's profile, which keeps the simulator tool unchanged and puts the rule next to the requirement.

The general lesson for continuous verification is that the pass rule has to be traced to the requirement as carefully as the requirement is traced to its parent. The VCD line for SR-PWR-001 should name the profile, the beta case, the life case and the threshold, and the CI check should test those four things and no others.

### 13.4.3 What to put in CI and what to leave out

Not every analysis belongs in continuous integration. A useful rule is to automate an analysis when three things hold: its inputs live in the controlled configuration, it runs in minutes, and its pass rule can be written as a comparison. The power budget passes all three (the run above takes a few minutes). So do the ΔV closure, the mass roll-up of Chapter 7, the link margin of SR-LNK-001 from `link_budget_ladder.py`, the procedure audit of §13.5.3, and the consistency gates that already check that `eps.yaml`, `payload.yaml` and `tcs.yaml` agree.

The ΔV closure shows how short such a check can be. With dry mass $m_d$ = 12.0 kg, iodine $m_p$ = 0.378 kg and design specific impulse $I_{sp}$ = 1165 s,

$$\Delta V = I_{sp}\, g_0 \ln\frac{m_d + m_p}{m_d}$$

gives 354.3 m/s against the 65.76 m/s required, a margin of 288.6 m/s. The script checks the logarithm against its series expansion $x - x^2/2 + x^3/3$ with $x = m_p/m_d$, which agrees to 0.01 m/s, and against the limiting case in which the 19 g residual is unusable, 336.3 m/s. With the former monopropellant module the same check gave 66.9 against 64.1 m/s, and its end-of-life limiting case (63.0 m/s) failed. A check this far from its threshold verifies little; the propulsion lines whose closure needs evidence are the life test of 1272 starts and the firing-time budget (Chapter 7, S5-DR-16), and those close by test at the supplier and by review at QR.

*[Source: analysis/ch13_verification.py (13E); subsystems/prop.yaml; S5 Chapter 16]*

Analyses that need a human in the loop stay out: a structural finite-element model with a mesh study, a thermal correlation against test data, an orbit-lifetime study whose answer depends on the choice of atmosphere model. For those the CI job can still do something useful, which is to detect that an input they used has changed and mark their VCD lines "evidence stale". The planned review-pack tool of the series (T2, `review_pack`) lists such stale results by comparing the hash of each analysis's inputs with the current configuration; Appendix D sets out the rule.

---

## 13.5 Close-out at QR and AR; nonconformances and waivers

### 13.5.1 What the two reviews decide

ECSS-M-ST-10C Rev.1 places the qualification review (QR) during Phase D, to confirm that the verification process has shown the design meets the applicable requirements, and the acceptance review (AR) at the end of Phase D, to confirm that the flight product is free of workmanship errors and ready for delivery, with its verification complete [ECSS-M-ST-10]. NPR 7123.1D has no direct equivalent of the QR (its system integration and test readiness reviews cover parts of it), and its system acceptance review is the nearest match to the AR (Chapter 9, Appendix E). For a protoflight project like EOSAT-1 the two reviews look at the same campaign from two sides: the QR asks whether the design is qualified, the AR whether this unit is the qualified design.

The VCD is the spine of both. At QR the board looks at every line whose planned stage is CDR or QR (ten in the sample, eight of them closed) and at the qualification evidence for the lines due at AR. At AR it looks at every line due by AR and at the plan for the lines that remain.

### 13.5.2 Nonconformances, deviations and waivers

When verification shows that a product does not meet a requirement, the project has a nonconformance. ECSS-Q-ST-10-09C sets up the nonconformance control system: the nonconformance report (NCR), a review board that classifies it as major or minor, and a disposition such as use as is, rework, repair, return to supplier or scrap, with the corrective action that prevents a recurrence [ECSS-Q-ST-10-09]. A disposition that accepts a product which does not meet a requirement, "use as is" or "repair", needs a formal departure from the requirement, which ECSS-M-ST-40C handles by two instruments: a request for deviation (RFD), raised before the product is made, and a request for waiver (RFW), raised after it has been made and found nonconforming [ECSS-M-ST-40]. Chapter 6 treats the configuration side of both.

The distinction matters at close-out because it says when the project knew. SR-MASS-001 was known to be broken at PDR (Chapter 7 showed the wet mass could not fit in 12.00 kg with any margin), so the project raised a deviation and obtained a mission-specific allocation from the launch provider [EXTENSION X-02] (finding D2-DR-04). At AR the PFM is weighed at 12.378 kg, the line is verified by inspection against the *deviated* requirement, and it closes. Had the mass problem first appeared on the scales at AR, the same outcome would have needed a waiver, a later and more expensive conversation with a launch provider who may have no room left.

Closure by an operating rule is a third instrument and the easiest to abuse. SR-PWR-002 accepts that continuous imaging at worst beta does not close (−2.2 % against capability, Chapter 7) and closes the line by a rule in the flight operations manual that limits imaging duty to 77.9 %. That is legitimate when three conditions hold: the rule is written into the operations products (O1's planning constraints), it is checked on board or on the ground (the load-shed protection and the planning tool), and the risk that an operator breaks it is in the register (R-06). Without all three, "closed by operating rule" means "open, and handed to operations".

### 13.5.3 Worked example 13C: operations requirements closed by demonstration

**Inputs.** OR-001 (quiet period after separation: 1800 s), OR-002 (autonomous transponder switch after command loss: 24 h) and OR-003 (every operations card validated on the simulator before ORR) from X-04; `simulation.yaml` (`phases.separation_timer_s`), `subsystems/ttc.yaml` (`cmd_loss_switch_timeout_s`), `procedures/procedure_index.yaml`, and the static auditor `sim/tools/procedure_audit.py`.

**Method.** OR-001 and OR-002 are verified twice: by a functional test on the protoflight model or FlatSat (the timer values are read back from the flight software configuration) and by demonstration in a LEOP simulation and a 24-hour no-command run on the simulator. OR-003 is verified by demonstration: every card is flown on the simulator against the current configuration (O1 Chapter 7), and the static auditor checks every telecommand and telemetry reference on every card against the command catalogue, the parameter database and the housekeeping structures.

**Result.** The configuration holds a separation timer of 1800 s (30.0 minutes) and a command-loss timeout of 86 400 s (24.0 hours), matching OR-001 and OR-002. The procedure index lists 73 procedures: 7 LEOP, 13 commissioning, 17 nominal, 30 contingency and 6 emergency. The auditor scans all 73 and reports 0 findings in each of its thirteen categories (unknown telecommand, parameter not reachable by the ground, parameter visible only to the instructor, on-demand parameter read without a fetch, and the rest).

*[Source: analysis/ch13_verification.py (13C), which runs the auditor with its report redirected to a temporary folder; simulation.yaml; ttc.yaml; procedure_index.yaml]*

**Check.** The count by family sums to 73, the number O1 prints as its card set. The auditor's own validity rests on its history: its categories were added one by one as real defects were found in operator walkthroughs (its header records, for example, a LEOP card that verified a wheel-enable parameter without fetching it, so that the console showed "no data" for the whole card). A static audit that finds zero defects is evidence that those defect classes are absent; the end-to-end flights cover the rest.

**A parent that the child does not satisfy.** OR-001 passes its own test, and its parent does not. The CubeSat Design Specification requires that a CubeSat not transmit for 45 minutes after deployment; the separation timer is 1800 s, 900 s short, and the series baseline records "first transmission before the CDS 45-minute rule" as a finding owned by V2 and V1 [EOSAT1_SERIES_BASELINE] [CDS-14.1]. Whether EOSAT-1 actually radiates at 30 minutes depends on what the beacon does at boot, which is V2's analysis. The verification lesson is D2's: a requirement verified against its own threshold can still be wrong, and the VCD has to carry the trace to the parent (SR-CDS-001) so that both lines are seen together. Chapter 2's trace audit would flag the pair; the VCD shows it as an open line at AR.

### 13.5.4 Which open lines may cross into orbit

At AR the board has six open lines in the sample and must decide, line by line, whether the spacecraft may ship. A rule that works for a small project has three outcomes.

- **Must close before shipment.** Anything that affects safety of the launcher or co-passengers, a launch-provider requirement, or a licence condition. SR-CDS-001 and SR-ITU-001 are in this class: the first is a launch-provider requirement, the second a regulatory one. Their owners (V2/V1 and L1/S8) must close them, by analysis that shows compliance, by a change to the timer or the transmit power, or by a documented agreement with the launch provider or the regulator.
- **May close before ORR.** Documentation nonconformances whose fix changes no hardware: SR-WDG-001 and SR-CLK-001. The manuals are corrected, the operations cards that cite them are re-checked, and the lines close at ORR.
- **May cross into orbit with a recorded acceptance.** Findings whose consequence is an analysis margin or an operational constraint and that cannot be resolved by more ground evidence: SR-DRAG-001 changes the predicted drag make-up and disposal lifetime (Chapter 14 and S5), and SR-THM-001's two findings become operating constraints for the cold load-shed case and the on-board computer's hot limit until S2's corrective action. Each needs a waiver signed by the board, an entry in the risk register and a note in the operations products.

The decision at AR is then "GO with actions": ship once the first class is closed, with the second and third classes on a dated action list.

---

## 13.6 EOSAT-1's verification close-out

### 13.6.1 The verification plan in one page

D2's verification plan for EOSAT-1, written at PDR and updated at CDR, is short enough to state here. Figure 13.1 lays out its levels and stages.

![Figure 13.1](figures/out/fig_d2_13_1_vflow.png)

**Figure 13.1** — EOSAT-1 verification flow by level and stage: where qualification, acceptance, pre-launch and in-orbit evidence is produced, under a protoflight model philosophy with an imager engineering model and a FlatSat.

*[Source: figures/scripts/fig_d2_13_1_vflow.py; model philosophy from EOSAT1_SERIES_BASELINE.md and X-07]*

- **Scope.** All requirements of the X-04 baseline, about 200 lines, with verification levels equipment, subsystem, spacecraft, and system with ground segment.
- **Model philosophy.** Spacecraft PFM; avionics engineering model; imager engineering model with qualification-level tests; FlatSat from October 2024; the open simulator as the operations-validation facility.
- **Stages.** Qualification (EM and FlatSat tests, PFM at protoflight levels) closing at QR on 19 January 2026; acceptance closing at AR on 11 May 2026; pre-launch validation closing at ORR on 22 June 2026; in-orbit verification closing at the CRR on 17 September 2026 [EXTENSION X-07].
- **Methods.** As Table 13.1, with analysis lines that rerun in CI wherever the inputs are controlled configuration.
- **Evidence.** Test reports, analysis reports, review-of-design reports and inspection reports to the ECSS-E-ST-10-02C Rev.1 DRDs, each naming the configuration tag and, for hardware, the serial number.
- **Close-out.** The VCD generated from the requirement and evidence records at every review; open lines classified at AR as in §13.5.4; in-orbit lines handed to the commissioning plan with the card that closes each.

### 13.6.2 Where the environmental tests fit

The environmental test campaign (random vibration, shock, thermal vacuum, electromagnetic compatibility) produces most of the AR evidence for the spacecraft-level lines. V1 owns its design: test levels and durations, the test sequence, test-readiness reviews, fixtures and facilities, the handling of anomalies on the test floor. D2 owns three things around it: the trace from each test to the requirements it closes, the rule that each test report names the configuration of the article, and the regression tests after any rework. A test campaign planned without the VCD tends to measure what the facility can measure, and a VCD written without the campaign tends to assume tests that no facility will run.

### 13.6.3 The requirement that cannot be tested

Some EOSAT-1 requirements cannot be tested at all before launch. SR-EOL-001 (residual orbital lifetime after disposal under five years at solar minimum) is one: no test reproduces two years of drag and a disposal burn. Its close-out argument has four parts, and every untestable requirement needs the same four.

1. **The method is stated.** Circular-orbit decay integrated to 120 km with a ballistic coefficient of 77.9 kg/m² and a CIRA-72 exponential atmosphere, scaled by 0.35 for solar minimum, as recorded in `prop.yaml`.
2. **The method is validated.** The same method reproduces the 4.8-year figure that the earlier 450 km analysis quoted at solar minimum, and a cross-check with NRLMSIS 2.1 at F10.7 = 140 gives 4.7 years from 513 km against 5.0 years by the exponential model.
3. **The sensitivity is shown.** At sustained F10.7 = 70 the NRLMSIS figure from the 390 km disposal perigee is 7.2 years, outside the rule; the drag area in the analysis is itself an open finding (SR-DRAG-001). Chapter 14 takes the sensitivity further.
4. **The residual risk is owned.** R-03 in the risk register (X-09) carries it, with a trigger and an owner, through to the end-of-life review.

*[Source: subsystems/prop.yaml (decay method and cross-checks); X-09]*

The line closes at CDR on the analysis. It stays visible because its risk does, and the end-of-life review of Chapter 14 reopens it with flight data.

---

## Summary

- A verification programme adds level, stage, model and evidence to each method chosen at Phase A. ECSS-E-ST-10-02C Rev.1 sets out the verification plan and the verification control document; EOSAT-1 uses a protoflight spacecraft, an avionics engineering model, an imager engineering model and a FlatSat.
- The VCD is generated from the requirement and evidence records. In EOSAT-1's 30-line sample, 14 of the 20 lines due by AR are closed, one with a deviation (mass) and one by an operating rule (continuous imaging); six are open, five of them on findings owned by other volumes, and three lines close in orbit.
- Verification by analysis is strongest when it reruns on every configuration change and fails loudly. `power_budget.py` passes its own gate (worst nominal ratio 1.97, worst nominal-imaging ratio 1.70); the gate checks a different profile from the one SR-PWR-001 names, finding D2-DR-15.
- Operations requirements close by demonstration on the simulator: 73 cards, 0 findings in the static audit, timers of 1800 s and 24 h as required. OR-001 meets its own threshold and leaves its parent, the CDS 45-minute rule, open.
- Zero-failure demonstrations prove little about reliability: 22 successes are needed for 90 % reliability at 90 % confidence, and five successes show only 0.631.
- At AR each open line is classified: closed before shipment, closed before ORR, or carried into orbit with a waiver, a risk entry and an operations note.

---

## Problems

**13.1** Write the verification plan section for EOSAT-1's iodine propulsion unit: verification levels, stages and methods for (a) the ΔV capability, (b) the arming interlocks, (c) the cycle life and (d) the module temperature during a 20-minute arc. State which line closes at CDR, QR, AR and ORR. *(Answer: (a) analysis at CDR, 354.3 m/s against 65.76 m/s required; (b) test at AR, demonstration on the simulator at ORR; (c) life test of 1272 cycles at the supplier on a unit of the flight design, review of the test report at QR (S5-DR-16); (d) analysis at CDR with the thermal model, confirmed in the thermal-vacuum test at AR, where the 50.6 °C simulator result against the +50 °C limit must be closed (S2-DR-19). With a solid propellant there is no proof-pressure or leak-tightness line.)*

**13.2** Choose the primary verification method and stage for: the 4 MB image dump in one pass; the 2200.0 MHz downlink frequency; the presence of a cold-redundant on-board computer; the 33.4 m ground sample distance; the 12.378 kg wet mass; the residual lifetime after disposal; the 17 protection rules; the separation timer; the battery capacity of 100 Wh; the 24 h command-loss switch. *(Answer: A+D at ORR; T at AR; R at CDR with I at AR; A at CDR, T in orbit; I at AR; A at CDR; T+D at ORR; T at AR; T at acceptance; T+D at ORR.)*

**13.3** A VCD of 180 lines has, at AR, 112 closed, 9 closed with a waiver, 4 closed by an operating rule, 11 open nonconformances and 44 planned for ORR or in orbit. What percentage of the lines due by AR is closed, and what percentage of those closures needed a departure from the requirement? *(Answer: 125 of 136 due, 91.9 %; 13 of 125, 10.4 %.)*

**13.4** Write the CI rule for SR-LNK-001 (downlink margin ≥ 3 dB at 5° elevation on the HIGH rung): inputs, the tool, the pass condition, and what must cause the check to rerun. The current achieved margin is 26 dB; by how many decibels could the transmit power fall before the check fails? *(Answer: 23 dB, assuming margin falls decibel for decibel with transmit power.)*

**13.5** During PFM thermal vacuum the imager's focal-plane temperature reaches −5 °C at the cold plateau, 3 K above its required maximum. Write the NCR: classification, three candidate dispositions, and the VCD lines it reopens. Which disposition needs an RFW? *(Answer: major if the requirement is a performance requirement; use as is, rework of the cooler drive, or change of the thermal design; use as is needs an RFW.)*

**13.6** Genesis's G-switch orientation was verified by comparing drawings with a heritage design instead of the planned test (Chapter 16). Write the verification-by-similarity argument the team would have needed, and identify the step that would have exposed the inversion. *(Answer: the similarity argument must show identical part, mounting and orientation relative to the deceleration vector; checking orientation on the as-built hardware against the deceleration direction exposes the inversion.)*

**13.7** A deployable antenna must show reliability 0.98 at 90 % confidence by ground deployments with no failure. How many deployments are needed? If the hinge is qualified for 50 cycles, is the demonstration possible on the flight unit? *(Answer: n = ln 0.10 / ln 0.98 = 113.97, so 114 deployments; no, 114 > 50, so the claim must rest on a test article or on analysis.)*

**13.8** Write the close-out argument for an untestable requirement of your choice (for example "the spacecraft shall not break up from stored energy after passivation"), using the four parts of §13.6.3. *(Answer: open; the four parts are method, validation, sensitivity and owned residual risk.)*

---

## References

- [CDS-14.1] Cal Poly, *CubeSat Design Specification (1U–12U)*, Rev 14.1 (CP-CDS-R14.1), February 2022.
- [D1] Newland, F., *Concurrent Spacecraft Design*, volume D1 of the open space book series, CC BY 4.0, Chapter 14.
- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009.
- [ECSS-M-ST-40] ECSS, *Space project management — Configuration and information management*, ECSS-M-ST-40C Rev.1, 6 March 2009.
- [ECSS-Q-ST-10-09] ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018.
- [EOSAT1_SERIES_BASELINE] Editor's register of series-wide EOSAT-1 decisions, books/kit/EOSAT1_SERIES_BASELINE.md, 1 December 2026.
- [GENESIS-MIB] Ryschkewitsch, M. (chair), *Genesis Mishap Investigation Board Report*, Volume I, NASA, 2006.
- [NASA-SEH] Hirshorn, S. R., Voss, L. D. & Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NASA, 2017.
- [O1] Newland, F., *Spacecraft Mission Operations*, volume O1 of the open space book series, CC BY 4.0, Chapters 7, 12 and 15.
