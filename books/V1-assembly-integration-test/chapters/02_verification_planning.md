# Chapter 2 — Verification Planning

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapters 5 (requirements) and 14 (verification and validation, including the ATIR(D) methods and the UniSat-1 matrix); ECSS-E-ST-10-02C Rev.1 (Verification), clauses 4–6 and Annex B; ECSS-E-HB-10-02A (Verification guidelines); NASA Systems Engineering Handbook §5.3. Chapter 1 of this book introduced the words used here.

Verification is a plan made at the start of a project and executed throughout it, in which every requirement is assigned the evidence that will close it, the event that will produce that evidence and the review that will accept it. A good plan makes the test campaign short, because nothing is tested that does not need testing and nothing that needs testing is forgotten. A poor plan produces a campaign that runs late, tests the wrong things at the wrong levels, and reaches the acceptance review with requirements that no one ever arranged to verify. This chapter teaches how to choose a verification method, how to keep the verification control document (VCD) as controlled data that a script can check, how to find coverage gaps, and how to write the verification plan that a CDR and a test readiness review will read. The worked example builds a VCD for 30 EOSAT-1 system requirements and finds four kinds of gap in it.

## Learning objectives

By the end of this chapter, you will be able to:

1. Assign a verification method (test, analysis, review of design, inspection; demonstration as a NASA method) to a requirement with written rationale, and choose the level and stage at which it is closed
2. Build a verification control document with the content of ECSS-E-ST-10-02 Annex B and keep it as data
3. Derive a verification matrix for a spacecraft from its requirements and identify coverage gaps with explicit rules
4. Write the sections of a verification plan that a CDR and a TRR will check
5. Explain how verification by similarity and heritage is argued, and recognise when the argument fails

---

## 2.1 Verification as a process

ECSS-E-ST-10-02 treats verification as a process with its own planning, its own documents and its own control board, running from the earliest requirements to the in-orbit stage [ECSS-E-ST-10-02]. The process has three dimensions, which together locate every piece of verification evidence: the **method** (how the evidence is produced), the **level** (on which item) and the **stage** (at what point in the life cycle). A fourth attribute, the **model** on which a test is run, links the plan to the model philosophy of Chapter 3.

Figure 2.1 shows the chain that a single requirement passes through, using EOSAT-1's random vibration requirement as the thread. The requirement is given a method; the method needs a model to be tested on; the model is tested at a level derived from the environment; the test follows a procedure; the procedure produces a result; a result that misses its criterion produces a nonconformance report (NCR); and a review accepts the evidence and closes the line in the VCD. Each link is a document and an owner. A break anywhere in the chain leaves a requirement with a test report that does not answer it, which is the most common way a campaign that ran every test still fails its acceptance review.

![Figure 2.1](figures/out/fig_v1_02_1_chain.png)

**Figure 2.1** — The verification chain from requirement to review, with EOSAT-1 requirement R20 (protoflight random vibration) as the worked thread. The evidence flows back to the requirement through the VCD.

*[Source: drawn for this book; chain after the volume plan and ECSS-E-ST-10-02C Rev.1 §5]*

### 2.1.1 Methods and their order of confidence

ECSS-E-ST-10-02 recognises four methods. NASA lists a fifth, demonstration, which ECSS counts as a form of test without quantitative measurement [ECSS-E-ST-10-02; NASA-SEH; D1 §14.2].

- **Test (T).** A controlled stimulus or environment is applied and the response is measured against a criterion. The highest-confidence method for anything that can be reproduced on the ground, and the most expensive in time, facilities and risk to the hardware.
- **Analysis (A).** Calculation, simulation or similarity reasoning shows that the requirement is met. Cheap to repeat, applicable to conditions that cannot be produced on the ground, and only as good as the model and its inputs. ECSS includes *similarity* under analysis: the argument that an item is the same as, or close enough to, one already verified.
- **Review of design (R).** Examination of documents, drawings and records shows that the design meets the requirement. Suited to requirements on the design itself (a material is on the approved list, a redundancy exists, a process is followed).
- **Inspection (I).** Examination of the as-built item, by eye or with simple measuring instruments, shows a physical property: mass, dimension, marking, workmanship, the presence of a part.
- **Demonstration (D).** Operation of the item shows a function without precise measurement. In this book, following ECSS, a demonstration is recorded as a test with a qualitative pass criterion.

The methods are often described as ranked by confidence, test first. That ranking holds only when all four could apply. For a requirement on the as-built mass, inspection with a calibrated scale is the strongest evidence there is; for a requirement on the in-orbit pointing jitter, no ground test reproduces the condition and analysis, followed by measurement in orbit, is the only route. The useful question is which method gives sufficient confidence at the lowest cost and risk, and the answer is recorded with its reason.

### 2.1.2 Levels: equipment, subsystem, element, system

A requirement is verified at the level where the evidence is cheapest and most complete. ECSS distinguishes the product tree levels of equipment (a unit), subsystem, element (a spacecraft, or a ground segment) and system (the mission) [ECSS-E-ST-10-02]. For a CubeSat the subsystem level is thin: most subsystems are a single unit, or a unit and its harness, and they are tested either as units by their suppliers or as part of the spacecraft. EOSAT-1's plan therefore uses two levels in practice, **equipment** for unit performance that the supplier measures (a battery's capacity, an imager's spectral bands) and **system** for everything that depends on the integrated spacecraft. GEVS Appendix B makes the same observation about CubeSats: most environmental verification happens at the payload level, in the dispenser, because there are no lower levels of assembly at which to do it [GEVS App. B].

Two traps come with the choice of level. A requirement verified only at equipment level can still fail at system level, through an interface the unit test did not include: a radio that meets its spurious-emission specification on the bench may still desensitise the spacecraft's own receiver. A requirement verified only at system level can leave a fault undiagnosed: if a functional test fails after vibration, the absence of unit-level baselines makes it harder to say which unit changed.

### 2.1.3 Stages: qualification, acceptance, pre-launch, in-orbit

ECSS defines verification stages through the life cycle [ECSS-E-ST-10-02]:

- **qualification**, which demonstrates that the design meets its requirements with margin;
- **acceptance**, which demonstrates that a flight item is free of workmanship defects and conforms to the qualified design;
- **pre-launch**, which verifies the flight configuration and its readiness at the launch site and during final preparations;
- **in-orbit**, which verifies the requirements that can only be closed in space, during commissioning;
- **post-landing**, for returned items, which EOSAT-1 does not have.

On a protoflight programme the qualification and acceptance stages are run on the same article in one campaign, at qualification levels and acceptance durations (Chapter 3). The VCD still records which requirements are closed for the design (qualification) and which for the flight unit (acceptance), because a future spacecraft built to the same design would need only the second.

*[Source: ECSS-E-ST-10-02C Rev.1 §5.2; GEVS App. B §2]*

---

## 2.2 Choosing the method

### 2.2.1 Decision logic and its pitfalls

Figure 2.2 gives a decision tree for a first assignment. It asks, in order: is the requirement about a document, a process or a design feature (review of design); is it a physical property of the as-built item (inspection); can the condition be reproduced on the ground with flight-like hardware (test); and, if not, is there a validated model or a qualified similar item (analysis or similarity)? A requirement that falls through every branch is one for which the project has no method yet. It must either get a validating test planned for the model, or be closed in orbit.

![Figure 2.2](figures/out/fig_v1_02_2_method_tree.png)

**Figure 2.2** — Decision tree for a first assignment of verification method. The last box is the case the CDR must not leave open: a requirement with no ground method.

*[Source: drawn for this book from the method definitions of ECSS-E-ST-10-02C Rev.1 and D1 Table 14.1]*

The tree is a starting point. Four pitfalls recur in real plans.

**Analysis chosen because test is expensive, without a plan to validate the model.** Analysis of a thermal, structural or power model is only as good as the model. ECSS-E-ST-31 expects a thermal model to carry an uncertainty of at least 10 K until it has been correlated with a thermal balance test [ECSS-E-ST-31]. A requirement closed by an uncorrelated model has been verified to within that uncertainty and no better.

**Test chosen at a level where the test cannot see the requirement.** "Survive launch" verified by a vibration test at system level shows that the spacecraft works after vibration; it does not show that a unit inside the spacecraft saw less than its qualification level, because nothing measured the unit's response. Response accelerometers at critical units, or an analysis using the test-correlated model, close that gap (Chapter 9).

**Requirements that cannot be verified as written.** "The spacecraft shall survive the launch environment" has no level, no duration, no criterion and no environment named. Its verifiable form names the environment (the protoflight random level, 8.19 grms, 20–2000 Hz, one minute per axis), the criterion (no change beyond the signature-sweep limits; functional test passed before and after) and the item (the spacecraft in its flight-identical test pod). Rewriting such requirements is part of verification planning, and the planners should have the authority to send them back.

**Requirements that the design does not meet.** Verification planning is often the first time someone reads every requirement against the configuration with the question "how would we show this?". It is a good point at which to find requirements the design already violates. EOSAT-1 has two (§2.5.2).

### 2.2.2 Similarity and heritage arguments

Most CubeSat units are bought, and most arrive with their supplier's qualification data. Verification by similarity uses that data instead of repeating the tests. ECSS-E-ST-10-02 frames the argument with four heritage categories (Table 3.1 of Chapter 3 gives them in full): category A items are used unchanged in an environment no more severe than the one they were qualified for, and need only acceptance testing; category B items are unchanged but were qualified for a different environment, and need a delta qualification for the differences; category C items are modified, and need a delta or full qualification depending on the modification; category D items are new designs and need full qualification [ECSS-E-ST-10-02, Table 5-1].

A similarity argument has to show three things, and fails if any is missing.

1. **The item is the same.** Same design, same manufacturer, same processes and parts, same configuration options. A supplier who has changed a component, a board revision or a production site since the qualification has broken this link, and often does not say so unless asked.
2. **The qualification environment envelops the new one.** For vibration, the qualification spectrum must exceed the new mission's acceptance or protoflight level at every frequency as well as in overall grms, and the test must have been run in comparable mounting conditions. For thermal, the qualification range must cover the new predicted range plus margins. A qualification at higher grms with a different spectral shape can fall below the new level in one band.
3. **The evidence exists and is available.** A datasheet line saying "qualified to GEVS" is a claim. The evidence is the test report: levels, durations, the article's serial number and configuration, the functional results before and after, and the nonconformances raised.

The TriScape100 datasheet gives an example of the second point. It states a random vibration rating of 14.1 grms on a GSFC-STD-7000 basis [SIMERA-TS100], which matches the overall level of the GEVS generalised component qualification profile [GEVS Table 2.4-3]. EOSAT-1's system protoflight input is 8.19 grms (Chapter 3), so the rating is 1.72 times the system input in overall terms. That ratio says nothing about the imager's mounting: the imager sits on the spacecraft structure, whose resonances amplify the input at some frequencies. The similarity argument needs either a measured or analysed response at the imager's interface, compared with the qualification spectrum frequency by frequency, or a response limit placed on the system test (Chapter 9). EOSAT-1's imager is also category C, because its optics differ from the datasheet product, which further weakens the similarity claim.

Similarity argued for a unit does not carry up to the spacecraft. A launch provider's system-level test is run on the flight spacecraft whatever the heritage of its units, and the rideshare guide used for EOSAT-1, as read for this edition, does not accept similarity as qualification at that level [SPX-RPUG §6.1, `TO BE CONFIRMED against the guide`].

*[Source: ECSS-E-ST-10-02C Rev.1 Table 5-1; SIMERA-TS100; GEVS Table 2.4-3; analysis/ch03_test_levels.py]*

### 2.2.3 When analysis needs a test to validate the model

Some requirements can only be verified by analysis at system level, because the condition cannot be produced on the ground: the orbit-average power at end of life, the temperature range over a year of beta angles, the structural margins under the quasi-static design loads. The analysis is then the verification, and its model has to be validated by a test that exercises it in conditions the ground can produce. The test is planned for the model, and the requirement it serves is a model-correlation requirement that someone must write down.

Every spacecraft has at least the pairs of Table 2.1.

**Table 2.1** — Requirements closed by analysis, and the test that validates each model.

| Analysis closes | Model | Test that validates the model |
|---|---|---|
| Temperatures over the mission | Thermal network | Thermal balance test in vacuum, two or more steady cases (Chapter 10) |
| Structural margins, first-mode frequency | Finite-element model | Low-level sine signature and modal survey; random test responses (Chapter 9) |
| Orbit-average and end-of-life power | Array and battery model | Illumination test of the arrays (I–V curves), battery capacity and impedance tests (Chapter 8) |

When the validating test is missing, the VCD shows a requirement closed by analysis, a green cell, and hides the fact that the analysis rests on an unvalidated model. The EOSAT-1 example finds exactly this case.

---

## 2.3 The verification control document

### 2.3.1 Fields and status codes

The verification control document lists every requirement with its verification planning and, as the campaign proceeds, its status and close-out evidence. ECSS-E-ST-10-02 defines its content in a document requirements definition (DRD) in Annex B [ECSS-E-ST-10-02]. In paraphrase, each entry carries:

- the requirement's identifier and text (or a reference to it), and its source document;
- the verification method or methods, the level and the stage;
- the reference to the verification activity (the test, analysis, review or inspection) in the verification plan, and the model on which it is performed;
- the reference to the evidence (test report, analysis report, inspection record) once it exists;
- the status and, where the requirement is not met, the reference to the nonconformance, deviation or waiver;
- remarks, including the responsible person or organisation.

The status codes a project uses should be few and defined. EOSAT-1 uses five: **planned** (method and event assigned); **in progress** (event started); **closed** (evidence accepted by the verification control board); **closed with deviation** (evidence accepted with a nonconformance or waiver attached); **open finding** (the requirement is not met by the configuration, or the method is not available). A sixth state, "not applicable", is used only with a recorded tailoring decision.

A VCD kept as a spreadsheet tends to drift: columns are added, formulas break, two versions circulate. Keeping it as data (one structured record per requirement, in a text format under configuration control) lets a script check the rules every time it changes and draw the matrix for each review. This is the purpose of the VCD tool proposed for C2O (TOOLS.md B2; T1 `se_trace` in the tool map). It is not built yet, so the EOSAT-1 VCD in this chapter is held in `analysis/ch02_vcd_eosat1.py`, which is the tool's prototype.

### 2.3.2 The verification control board

ECSS-E-ST-10-02 asks for a body that controls the verification process: it approves the plan, monitors the progress, and accepts the close-out of each requirement on the evidence. On a large project it is a formal board with the customer present; on a CubeSat it can be the systems engineer, the quality lead and one person from outside the team, meeting weekly during the campaign. The rule that matters most is that the person who wrote a test report never declares its requirement closed.

The board makes three kinds of decision: **close** a requirement on its evidence; **change** a method, level or stage (for example from test to analysis when a facility is unavailable, which is a method deviation recorded with its risk); and **refer** a non-compliance to the nonconformance process of Chapter 14.

### 2.3.3 Close-out evidence

A requirement is closed when its evidence answers the requirement as written. The common failures are a test report that records the test but not the comparison with the criterion, an analysis whose inputs are not those of the flight configuration, and an inspection without a record of who inspected what and when. The board's question for each close-out is simple: if an outsider read only this record, would they agree the requirement is met? Where the answer depends on context only the team knows, the record is incomplete.

---

## 2.4 The verification plan and the AIT plan

ECSS-E-ST-10-02 expects a verification plan that sets out the verification approach for the whole product: the model philosophy, the methods and levels, the verification events, the facilities and support equipment, the organisation and responsibilities, and the documentation; and an AIT plan that schedules and organises the assembly, integration and test activities that carry out the test part of it [ECSS-E-ST-10-02]. A small project often writes them as one document. A CDR checks that the plan is complete and consistent with the design; a TRR checks the parts of it that concern the test about to run.

A CubeSat verification plan that will survive both reviews contains the following sections.

1. **Scope and references.** The requirement documents covered, with their issues; the standards applied and how they are tailored (ECSS-E-ST-10-03, GEVS, the launch provider's guide).
2. **Model philosophy.** Which models exist and what each is used for (Chapter 3), with the heritage category of each unit.
3. **Verification approach per requirement group.** Mechanical, thermal, electrical, RF, software, operations: the methods, levels and events, and the reasons.
4. **Verification events.** Each test, analysis campaign, inspection and review, with its objectives, the requirements it closes, its entry and exit criteria, and its place in the AIT flow (Chapter 4).
5. **Test levels and durations.** The derived test specification, or a reference to it (Chapter 3).
6. **Facilities and ground support equipment.** Shaker, chamber, RF and magnetic facilities, mass-properties table, EGSE (Chapters 4 and 7).
7. **Organisation.** Who runs tests, who witnesses, who sits on the verification control board and the nonconformance board.
8. **Documentation.** Specifications, procedures, reports, the VCD, the end-item data package.
9. **In-orbit verification.** The requirements closed in commissioning and the operations procedures that close them (§2.6).
10. **The VCD**, as an annex or a controlled data file.

The CDR asks whether every requirement has a method, whether every analysis that closes a requirement has a model validation planned, and whether the plan is achievable with the facilities and schedule. A TRR asks narrower questions about one event: does the procedure test what the VCD says it will, are the pass criteria the ones in the requirement, and is the configuration of the article the one the VCD assumes?

---

## 2.5 EOSAT-1 verification matrix

### 2.5.1 Thirty system requirements and their methods

**Worked example 2.1 — A VCD for 30 EOSAT-1 system requirements.**

*Purpose.* Build the verification control document for a representative set of EOSAT-1 system requirements, apply coverage rules to it, and find what the plan is missing before the campaign starts.

*Inputs.* Thirty requirements written from configured values (Table 2.2): mass and envelope from `prop.yaml` and `geometry.yaml`; battery energy from `eps.yaml`; the end-of-life power requirement from the `eps.yaml` comment that records the power-budget tool's result (45.1 W orbit-average generation at the worst beta angle against a 28.8 W nominal load); data rates, frequencies and the 10° minimum elevation of the high-rate rung from `ttc.yaml`; the beacon from `ttc.yaml`; the focal-plane set point from `payload.yaml`; the wheel momentum and pointing from `aocs.yaml`; the separation timer from `simulation.yaml`; the number of procedures from `procedure_index.yaml` (73); and the launch-provider and CubeSat Design Specification requirements on inhibits, timing, materials and bake-out [CDS-14.1; LSP-317]. Fifteen verification events (V01–V15) are taken from the campaign of Chapter 4, from the CDR analyses to in-orbit commissioning. Methods are assigned with the logic of §2.2.

*Method.* Each requirement is held as a record (identifier, text, methods, level, stage, events, model used by any analysis, configuration status). Five coverage rules are applied by script:

- **C1** every requirement has at least one method;
- **C2** every verification event traces to at least one requirement;
- **C3** every requirement closed by analysis of a thermal, structural or power model has an event that validates that model by test;
- **C4** requirements that the configuration does not meet as it stands are listed;
- **C5** requirements that close only in orbit are listed.

As a benchmark, the same rules are first applied to the UniSat-1 matrix of D1 §14.5. They return ten requirements, none without a method, and two that need the environmental facilities (the random vibration and thermal requirements), as D1 states. The method counts (analysis 3, test 4, inspection 2, review of design 1, demonstration 3, counting confirmations) match D1's table.

*Result.* Table 2.2 is the EOSAT-1 VCD at the planning stage; Figure 2.3 is its matrix of requirements against events.

**Table 2.2** — EOSAT-1 verification control document, planning status. Methods: T test, A analysis, R review of design, I inspection. Stage: PF protoflight (qualification and acceptance combined), Acc acceptance, Pre-L pre-launch, In-orbit. Events are listed in §2.5.1.

| ID | Requirement | Methods | Level | Stage | Events | Status note |
|---|---|---|---|---|---|---|
| R01 | Wet mass at launch ≤ 12.378 kg | I, A | System | Pre-L | V01, V04, V14 |  |
| R02 | Stowed envelope within 100 × 226 × 366 mm | I, T | System | PF | V04, V07 |  |
| R03 | CG within the CDS 6U box (± 45, ± 20, ± 70 mm) | A, T | System | Pre-L | V01, V04 |  |
| R04 | Battery energy ≥ 100 Wh at BOL | R, T | Equipment | Acc | V02, V05 |  |
| R05 | EOL orbit-average generation > 28.8 W nominal load | A | System | PF | V01 |  |
| R06 | Downlink rates 1/16/128 kbit/s | T | System | Pre-L | V03, V11 |  |
| R07 | S-band uplink 2025.0 MHz, downlink 2200.0 MHz | T, I | System | Acc | V02, V11 |  |
| R08 | 128 kbit/s rung closes at elevation ≥ 10° | A, T | System | In-orbit | V01, V11, V15 |  |
| R09 | Telecommand acceptance at 4 kbit/s | T | System | Pre-L | V03, V05, V11 |  |
| R10 | UHF beacon 437.5 MHz, 1 kbit/s, 1 W | T | System | Acc | V05, V11 |  |
| R11 | FPA held at −15 °C while imaging | T, A | System | PF | V01, V08 |  |
| R12 | Imager bands 443/560/665/865 nm | R, T | Equipment | Acc | V02 |  |
| R13 | Wheel momentum ≥ 30 mN·m·s each | R, T | Equipment | Acc | V02, V05 |  |
| R14 | Pointing 1σ ≤ 0.020° in NOMINAL | A | System | In-orbit | V01, V15 |  |
| R15 | Detumble from 14 °/s within one orbit | A | System | In-orbit | V01, V15 |  |
| R16 | Residual dipole ≤ 0.02 A·m² | T, A | System | Acc | V01, V10 |  |
| R17 | No deployment or power-on before 30 min after separation | T, I | System | Pre-L | V06, V13 |  |
| R18 | No RF transmission before 45 min after separation (CDS) | T, R | System | Pre-L | V01, V13 | Not met: beacon starts at about 31 min (V1-X16) |
| R19 | Each wing deploys and latches within 30 s | T | System | PF | V06, V15 |  |
| R20 | Survive protoflight random 8.19 grms, 1 min/axis | T | System | PF | V07 |  |
| R21 | Quasi-static 10 g axial, 17 g lateral with positive margins | A | System | PF | V01 |  |
| R22 | First mode in dispenser > 150 Hz | A, T | System | PF | V01, V07 |  |
| R23 | Operate across protoflight TVAC ranges | T | System | PF | V08 |  |
| R24 | Materials TML ≤ 1.0 %, CVCM ≤ 0.1 % | R, I | System | PF | V01, V04 |  |
| R25 | Bake-out ≥ 70 °C for ≥ 3 h (LSP-317) | T | System | Acc | V08 | Conflict: battery red-high 45 °C (V1-X08) |
| R26 | Battery not charged below 0 °C | R, T | System | PF | V01, V08 |  |
| R27 | Three independent inhibits on RF transmission | R, T, I | System | Pre-L | V01, V13, V14 |  |
| R28 | RBF pin and deployment switches remove all power | I, T | System | Pre-L | V04, V13, V14 |  |
| R29 | All 73 procedures validated against the flight database | T | System | Pre-L | V03, V12 |  |
| R30 | Iodine 0.378 kg on board as delivered, propulsion inhibits in place | I, T | System | Pre-L | V14 |  |

*[Source: sim/configs/eosat1/ (values as cited in §2.5.1); CDS-14.1; LSP-317; analysis/ch02_vcd_eosat1.py]*

R04 is written as a floor, read from the configuration. The 6U CubeSat Design Specification states the same 100 Wh figure as a ceiling on stored chemical energy, and S3 computes 100.8 Wh for the pack; Chapter 8 raises the conflict as design-review finding V1-DR-20.

The fifteen events are: V01 CDR analyses and design review; V02 supplier data and unit acceptance review; V03 FlatSat (engineering model) tests; V04 incoming inspection and mass properties; V05 initial comprehensive performance test (CPT); V06 deployment tests; V07 random vibration and signature sweeps; V08 bake-out and thermal vacuum; V09 thermal balance; V10 magnetic dipole measurement; V11 RF self-compatibility and RF compatibility; V12 system validation test with the operations team; V13 final CPT and inhibit verification; V14 launch-site checks; V15 in-orbit commissioning.

![Figure 2.3](figures/out/fig_v1_02_3_vcd_matrix.png)

**Figure 2.3** — EOSAT-1 VCD coverage: requirements (rows) against verification events (columns). Outlines mark the findings of the coverage rules: the thermal balance column with no requirement (C2), the power requirement closed by an unvalidated analysis (C3), and the two requirements the configuration does not meet (C4).

*[Source: analysis/ch02_vcd_eosat1.py; figures/scripts/fig_v1_02_3_vcd_matrix.py]*

Some statistics describe the plan. The 30 requirements carry 49 method assignments: test 24, analysis 10, inspection 8, review of design 7. Twelve requirements have a single method and eighteen have two or more, which is typical where an analysis gives early confidence and a test or inspection closes the requirement. Twenty-seven requirements are verified at system level and three at equipment level, reflecting the thin subsystem layer of a CubeSat. By stage, ten close in the protoflight campaign, seven at acceptance, ten before launch and three in orbit. The matrix has 58 marked cells out of 450. The CDR analyses (V01) contribute to 14 requirements, more than any other event, which is a warning in itself: a large share of the evidence rests on analyses whose models are validated, if at all, by later tests.

### 2.5.2 Coverage and gaps

The rules return four findings.

**C1, requirements without a method: none.** Every requirement has at least one method. This is the minimum condition for passing a CDR and it is met.

**C2, an event with no requirement: V09, thermal balance.** The thermal balance test is in the campaign, and it occupies about a day of chamber time (Chapter 10), but no requirement in the set calls for it. It exists to validate the thermal model, and the requirement it serves was never written. Without that requirement the test is the first candidate for cutting when the schedule is tight, because nothing in the VCD turns red when it goes. The remedy is to write it: *R31, the thermal model shall be correlated to thermal balance test data within the criteria set by S2*, traced to V09.

**C3, an analysis without a validating test: R05, end-of-life power.** The requirement that end-of-life orbit-average generation exceed the 28.8 W nominal load is closed by analysis alone. The configuration records the analysis result, 45.1 W at the worst beta angle, a ratio of 1.57 [eps.yaml comment, `power_budget.py`]. The power model behind it has never been checked against the flight arrays: the draft campaign has no illumination test, and nothing measures the cells' current-voltage curves after integration. A 57 % margin is large, and the requirement is probably met, but the evidence consists of the model and the margin, with no measurement of the flight hardware behind it. The remedy is to add a solar-array illumination test (I–V curve per string with a calibrated light source, or at minimum a string-by-string current check in sunlight) to the initial CPT, V05, and to repeat it after the environmental tests to show the arrays were not damaged.

With R31 added and the illumination test placed in V05, the script reruns with no C1, C2 or C3 findings.

**C4, requirements the configuration does not meet: R18 and R25.** Two requirements fail on the configuration as it stands, before any test.

> **V1-DR-02 — First RF transmission before the CDS 45-minute limit.** EOSAT-1's UHF beacon starts transmitting when the separation timer expires and the boot loader starts, about 31 minutes after separation, against the CDS requirement of no transmission earlier than 45 minutes after deployment [CDS-14.1; O1 Ch. 14; V1-X16]. The series baseline lists this as a shared finding owned by V2 and V1 [EOSAT1-BASELINE]. *Options:* (a) add a beacon inhibit of at least 15 minutes after the separation timer expires (a flight-software change, with the inhibit verified by test in V13); (b) obtain a written waiver from the dispenser and launch provider; (c) gate the beacon behind the first ground command, which would remove its value in LEOP. *V1 position:* plan for (a) and verify it in the final CPT and inhibit test; carry (b) as the fallback. Until resolved, R18 has status "open finding" and cannot close at the acceptance review.

> **V1-DR-03 — Bake-out temperature against the battery limits.** The LSP-317 bake-out (70 °C for at least 3 h) is 25 K above the battery's 45 °C red-high limit and 10 K above the BPX maximum discharge temperature of 60 °C [LSP-317; GS-BPX; NUMBERS H5]. A whole-spacecraft bake at that level would exceed the battery's ratings. *Options:* (a) bake the spacecraft without the battery and bake the battery separately at a lower temperature with a measured outgassing end criterion (V1-X08, preferred); (b) bake at a reduced temperature for a longer time with the provider's agreement; (c) waive the bake with outgassing data for every material. Chapter 5 develops the plan. R25 has status "open finding" until the provider accepts the tailored bake.

**C5, requirements that close only in orbit: R14 and R15.** The pointing requirement (1σ ≤ 0.020° in NOMINAL mode) and the detumble requirement (14 °/s to the exit threshold within one orbit) have no ground test in the plan: the first needs the real disturbance environment and sensors seeing real stars, the second the real magnetic field and inertia. Both are analysed before launch and closed in commissioning (§2.6). A third requirement, R08 (the 128 kbit/s rung closing at 10° elevation), has a ground test in V11 but is closed finally in orbit, because only a real pass gives the real path and station.

*Sanity check.* The rules can be checked by hand on the matrix: the V09 column of Figure 2.3 is empty; R05 is the only analysis-only requirement whose model (power) has no validating event, since the thermal requirement R11 is backed by V09 and the structural requirements R21 and R22 by V07; and R14 and R15 are the only rows whose only non-analysis event is V15. The automated result agrees with inspection, as it must, and its value lies in rerunning it every time the VCD changes.

*Effort estimate.* With assumed unit rates of 4 person-days per test, 3 per analysis, 1 per review of design and 0.5 per inspection, the 49 method assignments represent 137.0 person-days of verification effort: 96.0 for tests, 30.0 for analyses, 7.0 for reviews and 4.0 for inspections. The rates are planning assumptions, stated so that a student can vary them (Problem 7); a real plan would cost each event separately. The estimate excludes the facility time and the integration work, which Chapter 4 schedules.

---

## 2.6 Verification that continues in orbit: commissioning as the last stage

The in-orbit stage is the last stage of verification, and for some requirements the only one. ECSS-E-ST-10-02 includes it in the verification process, so the VCD for EOSAT-1 does not close at the acceptance review: it stays open for the requirements of stage "in-orbit", and the commissioning procedures produce their evidence.

The operations procedures of O1 already contain the measurements. Table 2.3 maps the in-orbit requirements of Table 2.2 to the cards that close them.

**Table 2.3** — EOSAT-1 requirements closed in orbit, and the O1 cards that produce the evidence.

| Requirement | Card | Evidence |
|---|---|---|
| R15 Detumble within one orbit | LEOP-005 Sun Acquisition | Time from boot to the detumble exit guard (body rate below 0.5 °/s for 30 s), from archived attitude telemetry |
| R19 Wing deployment (in-orbit confirmation) | LEOP-004 Solar Array Verification | Wing status bits, generation step at deployment |
| R14 Pointing 1σ ≤ 0.020° | COM-005 AOCS Mode Transitions; COM-013 ADCS Commissioning Closure | Attitude error statistics in NOMINAL over a full orbit |
| R08 128 kbit/s at ≥ 10° | COM-006 TTC Link Verification | Frame error statistics against elevation on passes over more than one station |
| R11 FPA at −15 °C (in-orbit confirmation) | COM-010 FPA Cooler Activation | FPA temperature during the first cooled operation |

*[Source: sim/configs/eosat1/procedures/procedure_index.yaml; aocs.yaml transitions; O1 Chapters 14 and 15]*

Writing Table 2.3 before launch has two effects. The operations team knows which telemetry is evidence and keeps it in the archive with its configuration; and the verification control board knows that its work ends at the commissioning review, some weeks after launch. O1 describes the commissioning review as the gate at which the commissioning baselines become the reference for later trending [O1 §12.3.4]. In this book's terms it is also the review at which the last lines of the VCD close.

Commissioning can also reopen requirements thought closed. If the in-orbit power generation falls well below the analysed value, R05 is reopened, and the investigation starts from the model, which is the reason the illumination test of §2.5.2 matters: a ground measurement of the arrays separates a model error from damage in launch.

---

## Summary

| Topic | Key points |
|---|---|
| Three dimensions | Method (T, A, R, I; demonstration as test), level (equipment, subsystem, element, system; for a CubeSat mostly equipment and system), stage (qualification, acceptance, pre-launch, in-orbit) |
| Choosing a method | Decision tree from review of design to analysis; avoid analysis without model validation, tests that cannot see the requirement, unverifiable requirements, and missing the requirements the design already fails |
| Similarity | Same item, enveloping qualification environment frequency by frequency, evidence available; category A–D sets the delta qualification |
| VCD | One record per requirement with method, level, stage, event, model, evidence, status; few defined status codes; kept as data and checked by script |
| Control board | Approves the plan, accepts close-outs on evidence, decides method changes; the author of a report does not close its requirement |
| Plan | Ten sections from scope to in-orbit verification; CDR checks completeness, TRR checks one event |
| EOSAT-1 VCD | 30 requirements, 49 method assignments (T 24, A 10, I 8, R 7), 15 events, 58 of 450 cells; benchmark against D1 UniSat-1 passes |
| EOSAT-1 gaps | C2 thermal balance with no requirement (add R31); C3 power closed by an unvalidated model (add illumination test); C4 two configuration non-compliances (V1-DR-02 beacon timing, V1-DR-03 bake-out); C5 two requirements closed only in orbit |
| In orbit | Commissioning cards produce the evidence for the in-orbit stage; the VCD closes at the commissioning review |

---

## Problems

1. **Assigning methods.** Assign a method (or methods), level and stage to each of the following EOSAT-1 requirements, and justify each in one sentence: (a) the star trackers shall be aligned to the imager boresight within 0.05°; (b) all fasteners shall be locked; (c) the flight software shall reject telecommands with an invalid CRC; (d) the spacecraft shall re-enter within five years of the end of mission; (e) the battery shall not be charged below 0 °C; (f) the S-band transmitter output shall not exceed 2 W; (g) the deployment switches shall be of a type approved by the dispenser provider; (h) the spacecraft shall survive a 14 °/s tumble at separation; (i) the imager aperture cover shall be removed before flight; (j) the UHF beacon shall be receivable by a 10 dBi Yagi at 1000 km slant range; (k) the propulsion module shall not leak more than its specified rate; (l) the mission database shall contain every telemetry parameter the procedures use.

2. **Uncorrelated thermal model.** The EOSAT-1 thermal balance test is lost because the chamber's shroud fails. Which lines of Table 2.2 change status, from what to what, and what does the verification control board need to decide? Use the ECSS-E-ST-31 uncertainty rule in your answer.

3. **Similarity for the battery.** Write the similarity argument for flying the GomSpace BPX on EOSAT-1 under the protoflight random level of Chapter 3. List the evidence you would ask the supplier for, and identify which of the three conditions of §2.2.2 you cannot yet show.

4. **Planted gaps.** A VCD extract contains these entries: (i) R40 "Magnetometer noise < 10 nT/√Hz", method T, event none; (ii) event V20 "Acoustic test", requirements none; (iii) R41 "Battery temperature 0–45 °C in all modes", method A (thermal model), event V01 only, with no thermal balance test in the plan; (iv) R42 "Pointing 0.02°", method T, event V07. Identify each gap by the rules C1–C5 (or name a new rule where none fits) and propose the fix.

5. **Verifiable requirements.** Rewrite "the spacecraft shall survive launch" as one or more verifiable requirements for EOSAT-1, giving the environment, level, duration, item and pass criterion, and assign the methods.

6. **Closing in commissioning.** Using Table 2.2 and the O1 card list, decide which requirements close only in commissioning and name the card that closes each. Are there requirements that should close in commissioning as well as on the ground? Name two and say why.

7. **Effort.** Using the method counts of §2.5.1 and unit rates of 5 person-days per test, 2 per analysis, 1 per review of design and 0.5 per inspection, estimate the verification effort. By how much does it change from the 137.0 person-days of the chapter's rates, and which method dominates in both cases?

8. **Benchmark.** Apply rules C1 to C5 to the UniSat-1 matrix of D1 §14.5 by hand. Which requirements would rule C3 flag if no modal survey and no TVAC test were in UniSat-1's plan?

### Answers to numerical problems

7. 24 × 5 + 10 × 2 + 7 × 1 + 8 × 0.5 = 120 + 20 + 7 + 4 = 151 person-days, 14 more than 137.0; tests dominate in both (96.0 of 137.0, 120 of 151).
8. With no modal survey and no TVAC, C3 flags US-STR-001 (first mode, analysis of the structural model) and US-THM-001 (battery temperatures, analysis of the thermal model): two requirements.

**Answer outlines for the discussion problems.**

1. (a) test (alignment measurement) at system level, stage acceptance/pre-launch, with analysis of the launch and thermal shifts; (b) inspection at assembly, recorded; (c) test on the software validation facility and on the PFM (functional test), system level; (d) analysis (orbit lifetime), system level, qualification stage; (e) review of design of the charge-inhibit logic plus test at the TVAC cold plateau; (f) test (RF power measurement) at equipment and system level, acceptance stage; (g) review of design against the dispenser interface document, with inspection of the part numbers. For each remaining requirement give the same three items and one sentence of reasons; the justification carries the marks.
2. The lines closed by analysis of the thermal model (the temperature-range requirements and any heater-power requirement) can no longer be closed on a validated model; their status falls from planned closure to open, and the analysis must carry the ECSS-E-ST-31 uncertainty of at least 10 K for an uncorrelated model. The control board must decide between repeating the balance test, accepting closure by analysis with the larger uncertainty (and checking whether the margins still close, which Chapter 10 shows they do not for the OBC cold end), or carrying the requirement into commissioning with an in-orbit correlation.
3. Evidence to ask for: the qualification test report with the article's serial number, levels, spectra, durations and pre- and post-test functional results; the configuration and parts list of the qualified unit and of the delivered unit; the mounting used in the test. Condition 1 (same item) needs the supplier's configuration statement. Condition 2 (envelopment) cannot yet be shown, because the response at the battery's interface on EOSAT-1 is not known until the structural analysis or the low-level signature gives it. Condition 3 depends on the supplier releasing the report.
4. (i) C1 in its weak form: a test method with no event to perform it; add the magnetometer noise measurement to an event (Chapter 11). (ii) C2: an event with no requirement; delete the acoustic test (Chapter 3 §3.4.4) or write the requirement it serves. (iii) C3: closed by analysis of an unvalidated thermal model; add a thermal balance event or accept the uncertainty explicitly. (iv) C5: pointing cannot be shown by test on the ground; change the method to analysis on the ground plus in-orbit verification in commissioning, and list it as closing in orbit.
5. For example: 'EOSAT-1 in its launch configuration shall operate to its CPT after exposure to random vibration of 8.19 grms (protoflight envelope of Chapter 3) for 1 min in each of three axes, with no frequency shift of the first mode above 5 % and no structural damage on inspection.' Add similar requirements for sine (if retained), quasi-static load (by analysis with the S1 factors) and shock (by comparison of the tested random spectrum, converted to a shock response spectrum, with the provider's shock spectrum, Chapter 9 §9.6). Methods: test for vibration, analysis for quasi-static, the random test with that comparison for shock, inspection after test.
6. From Table 2.2, the requirements with an in-orbit stage are pointing (R14), detumble (R15) and the end-of-life power and thermal requirements that rely on models; each closes on the O1 commissioning card that measures it (see Table 2.3 for the card list). Requirements that should close on the ground and again in commissioning include the downlink rates (RF compatibility test on the ground, link performance in the first passes) and the power generation (illumination test on the ground, array currents in orbit), because the ground test validates the hardware and the orbit confirms the model.


---

## References

- [CDS-14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, 9 February 2022.
- [D1] Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), Chapters 5 and 14.
- [ECSS-E-HB-10-02] ECSS, *Space engineering — Verification guidelines*, ECSS-E-HB-10-02A, 17 December 2010.
- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/
- [ECSS-E-ST-10-24] ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024.
- [ECSS-E-ST-31] ECSS, *Space engineering — Thermal control general requirements*, ECSS-E-ST-31C, 15 November 2008.
- [EOSAT1-BASELINE] Open space book series, *EOSAT-1 series baseline*, books/kit/EOSAT1_SERIES_BASELINE.md, 1 December 2026.
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, including Appendix B (CubeSats).
- [GS-BPX] GomSpace, *NanoPower BPX 100 Wh datasheet*, document 1076870, v1.1.0, 2025.
- [GSFC-STD-1000] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 19 August 2025.
- [LSP-317] NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014.
- [NASA-SEH] NASA, *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2016.
- [O1] Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), Chapters 12, 14 and 15.
- [SIMERA-TS100] Simera Sense, *TriScape100 Datasheet*, document 036760, revision 3.
- [SPX-RPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, §6.1 and Table 6-2 (values cited; tables not reproduced). https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf
- [CDS-6U] The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018, §3.1.5. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf
- EOSAT-1 configuration: `sim/configs/eosat1/`. Analysis: `analysis/ch02_vcd_eosat1.py`; numbers in `analysis/NUMBERS_ch02.md`.
