# Chapter 11 — Verification for Launch and the Readiness Reviews

> **Recommended background.** ECSS-E-ST-10-02C Rev.1 (verification) [E1002] and ECSS-E-ST-10-03C Rev.1 (testing) [E1003]; NASA Systems Engineering Handbook, sections on verification and on the flight and launch readiness reviews [NASASEH]; GSFC-STD-7000B (GEVS) [GEVS]; SpaceX *Rideshare Payload User's Guide* v11, chapter 6 and Appendices D and G [SXRPUG]; *CubeSat 101*, sections 2.11–2.12 and chapter 6 [CS101]. Chapter 2 built the first lines of EOSAT-1's compliance matrix and Chapter 3 derived its test levels; Chapters 9 and 10 produced the pressure and inhibit evidence. V1, *Assembly, Integration and Test*, plans and runs the test campaign whose results this chapter closes against the launch requirements, and O1, *Spacecraft Mission Operations*, Chapter 12, describes the same readiness reviews from the operations side.

By the time a CubeSat reaches its launch readiness reviews, nearly all the work in this volume has been done: the launch is bought, the interface is controlled, the hazards are reported, the inhibits are designed and the spacecraft has been tested. What remains is to show it. The launch provider, the dispenser provider and the range each need a record, line by line, of how every requirement they placed on the spacecraft was verified, by whom, with what result, and what is still open. This chapter turns the compliance matrix of Chapter 2 into that record. It describes the verification control document and the evidence a rideshare provider asks for; settles which random-vibration level EOSAT-1 must show, a question with a less obvious answer than it seems; derives the measurement that closes the mass and centre-of-gravity lines; follows the mission readiness review, the flight readiness review and the readiness letters that close the launch interface; and treats the waivers and open items that every real launch carries. The EOSAT-1 worked example produces a twenty-line extract of the launch verification control document from a script, closes sixteen lines, leaves three open with their owners and dispositions, and writes the waiver for the spacecraft's 0.40 kg excess over the CubeSat Design Specification's 6U mass.

## Learning objectives

By the end of this chapter, you will be able to:

1. Convert a launch compliance matrix into a verification control document whose every line names a method, an event, an item of evidence and a status
2. Select the verification events a rideshare provider requires for a CubeSat, including the random-vibration level appropriate to its dispenser, and show whether a workmanship test envelopes it
3. Specify a mass-properties measurement that meets a launch provider's tolerance and compute the uncertainty of a centre-of-gravity measurement by weighing
4. Prepare a mission readiness review and the flight and launch readiness inputs for a CubeSat, including the readiness letters of a rideshare provider
5. Decide whether an open item, a nonconformance or a requirement that is not met blocks launch, and write a waiver request when it does not

---

## 11.1 From compliance matrix to verification control document

### 11.1.1 What the document is

A compliance matrix lists requirements and says how the design meets each one. A verification control document (VCD) does the same job at the end of the programme: for each requirement it records the verification method, the level and event at which verification was done, the evidence that shows the result, and the status, and it is kept current until the last item is closed. ECSS-E-ST-10-02 defines the verification process, its four methods and the VCD as the document that tracks verification to close-out [E1002]. The methods are:

- **test (T)**, in which the product is operated or exposed to an environment and measured;
- **analysis (A)**, including similarity and simulation, used where a test is impossible or would not add confidence;
- **review of design (R)**, in which documents, drawings or software are examined against the requirement;
- **inspection (I)**, in which physical features (dimensions, workmanship, configuration) are examined.

NASA's handbook uses test, analysis, demonstration and inspection [NASASEH]. The difference matters only at the edge: the ECSS review of design covers requirements met on paper (a procedure states a constraint, a drawing shows a feature), where NASA would call some of these inspection and others analysis. A CubeSat team should use the vocabulary of its launch contract and define the codes at the top of its VCD.

A launch VCD differs from the spacecraft's internal VCD in scope and in reader. It contains only the requirements that the launch provider, the dispenser provider, the range and the licensing authorities placed on the spacecraft: its interface requirements, its safety requirements and its environmental test requirements, perhaps forty to a hundred lines for a CubeSat. Its readers are engineers at another company who have never seen the spacecraft. Every line therefore has to stand on its own: the requirement quoted or paraphrased with its clause number, the evidence named so precisely that a reviewer can ask for it by title, and a status that means the same thing to everyone.

*[Source: ECSS-E-ST-10-02C Rev.1 landing page; NASA/SP-2016-6105 Rev 2]*

### 11.1.2 What the rideshare provider actually receives

The rideshare guide does not ask for a VCD by that name. It asks for the documents from which one is assembled, at fixed milestones [SXRPUG App. G, Table G-3]:

- at mission integration kick-off: the payload configuration, CAD model, dynamic model and a mass-properties estimate within ±15 %;
- with the mission integration analysis inputs: the separation verification analysis, the transmitter verification, the electrical interface pinout, the environmental test approach and schedule, and the propulsion system details;
- with the range safety submissions at L−6 months: the Spacecraft Declaration of Hazardous Systems and a signed compliance letter for the mission-tailored version of the range safety manual SSCMAN 91-710;
- with the final mission integration analysis inputs (L−3.5 months in the typical schedule of the guide's Figure 1-2): refined mass properties within ±1 % for payloads of 10 kg or more and ±5 % below, and the payload environmental verification report;
- at L−2 months: the hazardous procedures of the ground operations plan, the licensing certification letter and copies of the licences, coordination with the space surveillance agency, and the as-measured mass.

SpaceX returns an ICD revision for signature "including a compliance matrix and status for all open deliverables" [SXRPUG App. G, Table G-2]. The provider's compliance matrix and the customer's VCD are two views of the same evidence, and the customer who keeps a VCD with references to these deliverables can answer the provider's matrix line by line. The environmental verification report is written on the provider's template and must list every test-like-you-fly exception, every test-versus-flight difference in boundary conditions and any hardware that will fly but was not tested, and must explain any "Advised" test that was not done [SXRPUG 6.4].

*[Source: SpaceX Rideshare Payload User's Guide v11, section 6.4, Appendix G Tables G-2 and G-3, Figure 1-2]*

Figure 11.1 traces the flow from a launch requirement through its verification event to the evidence that closes it.

![Figure 11.1](figures/out/fig_v2_11_1_vflow.png)

**Figure 11.1** — Verification flow for launch. Each launch requirement is assigned a method and level, verified at an event, and closed by evidence on a VCD line; a failed verification becomes a nonconformance that is reworked and retested or accepted through a waiver; the VCD status is presented at the mission, flight and launch readiness reviews.

*[Source: figures/scripts/fig_v2_11_1_vflow.py]*

---

## 11.2 Required evidence and who witnesses it

### 11.2.1 The CubeSat Design Specification's minimum

The CubeSat Design Specification leaves test levels to the launch provider and states that the provider's requirements supersede any other source, with GEVS and SMC-S-016 as guides where the vehicle is unknown [CDS14 3]. Its minimum is short: random vibration at the provider's levels and durations, a thermal-vacuum bakeout to the provider's specification, shock testing if the provider requires it (it notes that shock tests are typically not required for CubeSats), and a visual inspection and measurement of critical areas [CDS14 3.1–3.4]. It describes a qualification route, with an engineering unit tested to qualification levels and the flight unit to acceptance levels, and a protoflight route, in which the flight unit is tested to protoflight levels and must not be disassembled or modified afterwards without going through the waiver process [CDS14 3.5]. EOSAT-1 follows the protoflight route with an engineering model for avionics, as the series baseline records.

### 11.2.2 The rideshare provider's tables

The rideshare guide gives two test tables. Table 6-1 applies to payloads tested as a fully integrated assembly; Table 6-2 applies to fully containerised CubeSats tested at unit level, and the guide defines "fully containerized" exactly: no holes in the dispenser larger than 0.250 in (6.35 mm) in diameter, with holes making up less than 10 % of the dispenser's surface. CubeSats in dispensers that do not meet the definition, and the dispenser itself, are tested at Table 6-1 levels [SXRPUG 6.6]. The two tables differ in what they demand of a protoflight unit, as Table 11.1 shows.

**Table 11.1** — Protoflight verification requirements of the SpaceX rideshare guide for a CubeSat, by the guide's two test tables. "Required" and "advised" are the guide's terms.

| Test | Table 6-1 (payload level; non-containerised CubeSat) | Table 6-2 (fully containerised CubeSat) |
|---|---|---|
| Quasi-static load | required, 1.25 × limit load, 3 axes | not required |
| Sine vibration | advised, 1.25 × limit, 4 oct/min | not required |
| Acoustic | advised, MPE + 3 dB, 1 min | not required |
| Shock | advised, MPE + 3 dB, 2 actuations per axis | advised, MPE + 3 dB, 2 actuations per axis |
| Random vibration | required, MPE + 3 dB, 1 min per axis | required, MPE, 1 min per axis |
| Power inhibits | required, during random vibration | required, during random vibration |
| EMC | advised, 6 dB margin by test or 12 dB by analysis | advised, same |
| Thermal vacuum and cycling | advised, acceptance ± 5 °C, 20 cycles | advised, same |
| Integrated leak test | required, at MEOP, 5 min | required, at MEOP, 5 min |

*[Source: SpaceX Rideshare Payload User's Guide v11, Tables 6-1 and 6-2, section 6.6]*

A footnote to Table 6-2 adds a warning: SpaceX requires CubeSat random testing to no less than the MPE, strongly advises that the MPE be derived from a fully integrated test, and states that failure to use derived levels is to be understood as an under-test, highlighted in the environmental summary report [SXRPUG Table 6-2 note 1]. The dispenser provider's manual says the same from its side: CubeSats are commonly tested directly to the guide's loads rather than to derived loads, on test fixtures that do not represent the flight dispenser structurally, and the Nova's structure amplifies vibration locally near its first natural frequency [EXONOVA 3.5].

### 11.2.3 Which random level for EOSAT-1: finding V2-DR-18

Whether EOSAT-1's slot is "fully containerized" decides which random level its protoflight test must reach. The EXOpod Nova has large access windows on three sides, which the user manual shows as removable [EXONOVA 4.2.5]. Whether the windows are closed in flight, and whether the closed slot meets the 6.35 mm and 10 % criteria, is a question for Exolaunch and SpaceX; the manuals read for this volume do not answer it. V2 records **V2-DR-18** to get the answer in writing at the mission integration kick-off, before the test approach is submitted.

The answer matters less than it might, because of how the levels compare. Figure 11.2 shows the rideshare MPE, the MPE + 3 dB level and the GEVS workmanship spectrum, and the margin of the workmanship spectrum over each.

![Figure 11.2](figures/out/fig_v2_11_2_vibe_margin.png)

**Figure 11.2** — Top: the SpaceX rideshare random MPE for CubeSat dispensers, the MPE + 3 dB level, and the GEVS workmanship spectrum. Bottom: margin of GEVS workmanship over the MPE (the Table 6-2 protoflight level) and over MPE + 3 dB (the Table 6-1 protoflight level). Shaded: the workmanship test does not envelope the level.

*[Source: analysis/ch11_vcd.py; figures/scripts/fig_v2_11_2_vibe_margin.py; SpaceX Rideshare Payload User's Guide v11, Table 4-6; GSFC-STD-7000B]*

The overall levels are 5.57 grms for the MPE, 7.87 grms for MPE + 3 dB and 6.78 grms for GEVS workmanship. A team that tested only to workmanship would have a higher overall level than the MPE, and still would not cover it: the MPE rises to 0.03 g²/Hz between 800 and 925 Hz while the workmanship spectrum is rolling off at −3 dB/octave, so the workmanship test falls **1.42 dB** below the MPE at 925 Hz and is below it from 777 to 1 285 Hz. Against MPE + 3 dB the shortfall is **4.43 dB** at 925 Hz, and the workmanship test is also below at the low end, from 20 to 60 Hz. The comparison between two spectra has to be made frequency by frequency, whatever their overall grms.

The series baseline sets EOSAT-1's protoflight random test at 8.19 grms, which is the frequency-by-frequency envelope of MPE + 3 dB and GEVS workmanship; the `testlevels` tool of the C2O suite (`tools/testlevels`) computes the exact envelope as 8.189 grms, and this volume's own integration gives 8.19 grms. The baseline level satisfies Table 6-1 and exceeds Table 6-2 everywhere, and it includes the GEVS workmanship minimum that screens for assembly defects. Whatever the answer to V2-DR-18, the baseline test closes the random-vibration line. If the slot proves to be fully containerised, the team may choose to test at the Table 6-2 level enveloped with workmanship (6.94 grms), lowering the risk of over-testing a flight unit, and V1 owns that choice. If the slot is not containerised, Table 6-1 also requires a quasi-static load test at 1.25 times the limit load, which S1 and V1 must add to the campaign.

*[Source: analysis/ch11_vcd.py, grms_*, GEVS_over_*, GEVS_below_*, grms_envelope_*; books/kit/EOSAT1_SERIES_BASELINE.md (launch environment)]*

### 11.2.4 The other evidence, and who sees it happen

The remaining lines of a CubeSat's launch VCD close on evidence from five kinds of event.

- **Fit check.** The dispenser provider requires a virtual fit check with simplified CAD, a measurement of the rails on the assembled satellite, and preferably a physical fit check in a Nova or Nova TestPod [EXONOVA 2.3.1]; the CubeSat Design Specification requires the dispenser developer to do at least one fit check of the flight unit and a final one just before integration [CDS14 2.4.7]. These are witnessed by the dispenser provider by definition.
- **Inhibit tests.** The DITL and the inhibit monitoring during vibration (Chapter 10) produce time-stamped logs and oscilloscope records. A mission integrator approves the DITL procedure before the test and may witness it [CS101 6.9.1].
- **Pressure tests.** Proof and leak tests produce reports with calibrated instrument records and, for submersion tests, video [SXRPUG 6.8.3–6.8.4].
- **Mass properties.** A calibrated scale and a documented method (§11.3).
- **Documents.** Materials list with outgassing data (TML ≤ 1.0 %, CVCM ≤ 0.1 %) [CDS14 2.1.7], the orbital debris assessment, the battery report, the transmitter survey, the venting analysis and the compliance letter, the flight certification set that *CubeSat 101* lists [CS101 6].

Witnessing is less formal on a commercial rideshare than on a NASA mission: the provider reviews reports and logs rather than sending an inspector to every test. That puts the burden on the record. A test without a signed as-run procedure, calibration certificates for the instruments and photographs of the configuration has not happened, as far as a reviewer is concerned.

---

## 11.3 Mass properties measurement

### 11.3.1 What is required

The mass-properties report gives the spacecraft's mass, centre of gravity, moments and products of inertia in a stated coordinate system. A first estimate goes in early, because the launch provider uses it for its own load and trajectory analyses, and the measured values must stay inside the tolerances of that estimate; a spacecraft whose final mass properties fall outside them can be removed from the manifest [CS101 6.4]. The rideshare guide sets the tolerances: ±15 % on the current best estimate at kick-off, refined to ±1 % for payloads of 10 kg or more (±5 % below) for the final Monte Carlo trajectory analysis, with later updates required to fall inside the bounds already given, and an as-measured mass at L−2 months adjusted for any non-flight items present during the measurement [SXRPUG App. G, Table G-3]. The dispenser provider adds a centre-of-gravity guideline for a 6U or 6UXL slot of ±45 mm in X, ±20 mm in Y and ±70 mm in Z from the geometric centre, which it describes as a guideline rather than a firm limit [EXONOVA Table 2].

For EOSAT-1 at 12.378 kg wet, the final tolerance of ±1 % is ±0.124 kg and the kick-off tolerance ±1.86 kg.

### 11.3.2 Centre of gravity by weighing

The usual way to measure a small spacecraft's CG is to weigh it on three load cells under a rigid platform. With cell $i$ at position $(x_i, y_i)$ in the spacecraft's frame reading force $F_i$, static equilibrium gives the weight and the CG in the plane of the cells:

$$W = \sum_i F_i, \qquad x_{cg} = \frac{\sum_i F_i x_i}{W}, \qquad y_{cg} = \frac{\sum_i F_i y_i}{W}.$$

The third coordinate comes from a second weighing with the spacecraft rotated onto another face. The partial derivative of $x_{cg}$ with respect to one reading is $(x_i - x_{cg})/W$, so independent cell errors of standard deviation $\sigma_F$ produce

$$\sigma_{x_{cg}} = \frac{\sigma_F}{W}\sqrt{\sum_i (x_i - x_{cg})^2}.$$

For three cells at 120° on a circle of radius $r$ with the CG at the centre, the sum is $1.5 r^2$ in each axis. With EOSAT-1's weight of 121.4 N, cells on a 0.20 m radius and a cell noise of 0.05 N (both assumptions, typical of a laboratory weighing platform), the formula gives 0.101 mm, and a Monte Carlo simulation of 200 000 weighings gives 0.10 mm. Load-cell noise is therefore not what limits the measurement. The dominant errors are in locating the spacecraft on the platform (the fixture's datum against the spacecraft's rails) and in the non-flight items present (RBF pin, protective covers, test harness), each of which must be either removed or accounted for by mass and position. A measurement budget for the CG line of the VCD should list those terms and show a total well inside the dispenser guideline; for EOSAT-1, a few millimetres of total uncertainty against the ±20 mm Y guideline leaves ample room.

*[Source: analysis/ch11_vcd.py, weigh_W, sigma_cg_*; assumption A12 (cell radius 0.20 m, σ_F = 0.05 N)]*

Moments of inertia are usually computed from the CAD mass model rather than measured on CubeSats, and the rideshare guide's ±1 % tolerance on them is met by a model whose total mass and CG have been corrected to the measured values. EOSAT-1's thruster arrives loaded with its 0.378 kg of iodine, so the as-measured mass is the wet mass and needs no fuelling correction. A spacecraft fuelled at the launch site reports the dry mass and the weighed propellant load of §9.6.3, with the fill mass stated because it sets MEOP.

### 11.3.3 The mass line and the CDS limit

EOSAT-1's wet mass of 12.378 kg is 0.378 kg (3.2 %) above the CubeSat Design Specification's 6U limit of 12.00 kg and 3.622 kg below the EXOpod Nova 6UXL slot allowance of 16.0 kg (H1). The measurement tolerance cannot change the conclusion either way. At the low end of the ±1 % band the spacecraft would weigh 12.254 kg, still 0.254 kg over the CDS limit; at the high end, 12.502 kg, leaving 3.498 kg of margin to the slot allowance. A measurement error of 3.2 % would be needed to hide the CDS exceedance, which is more than three times the provider's tolerance. Line VC-01 (slot allowance) closes by test; line VC-02 (CDS limit) can close only by waiver (§11.6.3).

*[Source: analysis/ch11_vcd.py, mass_tol_*, m_wet_low_1pct, CDS_excess_at_low_bound, EXONOVA_margin_at_high_bound, CDS_needed_meas_error]*

---

## 11.4 The mission readiness review and the flight readiness review

### 11.4.1 The mission readiness review

On NASA-sponsored CubeSat launches the review that closes the spacecraft's side of the interface is the mission readiness review (MRR). *CubeSat 101* describes it as a presentation by the CubeSat team to the launch programme and the mission integrator summarising all the evidence that the CubeSat meets every ICD requirement; all deliverables must have been submitted and accepted beforehand, all testing finished and the spacecraft complete. At least one team member presents in person. The integrator provides an outline or template at least a month before, the team submits a draft at least two weeks before for a pre-check, and testing with all documentation must be complete no later than one month before the readiness reviews [CS101 2.11–2.12]. A commercial rideshare replaces the MRR with the provider's launch campaign readiness review at the end of the mission integration analysis cycle, held before the spacecraft ships [SXRPUG 1, 9.4.3.2], but the content a team should bring is the same.

An MRR agenda that follows the VCD keeps the review short and its outcome clear:

1. Spacecraft configuration as delivered: drawings, photographs, mass properties, software version.
2. VCD status: lines by method and status, with every open line, waiver and deviation listed.
3. Environmental test results against the approved test approach, with the test-like-you-fly exceptions.
4. Safety: hazard reports, inhibit analysis, DITL and vibration inhibit evidence, pressure-system file.
5. Licensing and registration status (Chapter 14).
6. Open items: each with owner, closure plan and the date by which it must close, and the team's assessment of whether it constrains shipment.
7. Shipping and campaign plan (Chapter 12).

### 11.4.2 Flight readiness and launch readiness

In the agency life cycles, the flight readiness review (FRR) examines tests, demonstrations, analyses and audits to determine the system's readiness for a safe and successful flight or launch, and the launch readiness review or poll gives the final authority to proceed [NASASEH]. For a rideshare customer these reviews belong to the launch provider and the range; the customer's part is to provide evidence and certifications at the moments the provider sets. O1 Chapter 12 treats the FRR and the launch readiness review from the operations side, where the operations team brings its readiness review results, the frozen LEOP plan with pass predictions from the launch elements, and its network bookings, and the launch readiness review becomes a GO poll of the operations team. The launch-interface engineer brings the VCD with every line closed or accepted, and the readiness letters of §11.5.

The difference between the MRR and the FRR, for a CubeSat team, lies in the treatment of open items. At the MRR an open item can carry a closure plan. At the FRR every open item has been closed, accepted by waiver, or converted into a constraint on operations that is written into the LEOP plan and the cards. A team that arrives at the FRR with an item still "in work" has asked the provider to accept a risk it has not defined.

---

## 11.5 The launch readiness poll

The rideshare guide closes the customer's side of the launch with two letters [SXRPUG App. D]. The **encapsulation readiness certification** is sent before fairing encapsulation and confirms that every remove-before-flight item has been removed, every add-before-flight item installed, every close-out photograph taken and reviewed, every mechanical and electrical connection to the dispenser hardware made, and that no entry into the fairing will be needed. It also certifies the battery state under one of three scenarios: batteries last charged to full on a stated date and flight-ready for 45 days after encapsulation; batteries charged before roll-out to the pad and flight-ready for up to five days; or batteries charged at the pad with charging ended before T−1 hour (the last two are optional services). The **launch readiness certification** is sent before roll-out to the pad. It certifies that the payload is GO for launch and conforms to the applicable range safety requirements of SSCMAN 91-710 as tailored for the mission, that the customer has reviewed all open issues and risks and knows of no constraint to launch, and that any new issue will be reported, and it repeats the battery certification.

The letters are short, and what they certify is large. The first converts the close-out checklist of Chapter 12 into a signed statement; the second converts the whole VCD into one. For EOSAT-1, which has no access after encapsulation under the standard service, Scenario A applies: the date of the last full charge is the X5 final charge, and the 45-day flight-ready period must cover encapsulation to launch. Chapter 12 computes the state of charge through that period.

On the provider's side, SpaceX gives the customer a launch vehicle readiness certificate, signed after a launch readiness review between SpaceX and the range, confirming that the vehicle is ready for countdown and launch [SXRPUG App. G, Table G-2]. The customer's operations team then holds its own GO poll (O1 Chapter 12) and, for EOSAT-1, prepares to acquire a spacecraft whose first transmission is fixed by the timers of Chapter 10.

*[Source: SpaceX Rideshare Payload User's Guide v11, Appendix D (letter templates) and Appendix G Table G-2]*

---

## 11.6 Waivers, deviations and open items at launch

### 11.6.1 Terms

A requirement that is not met can be handled in three ways: change the product until it is met, change the requirement, or accept the departure. Standards distinguish a departure agreed before the product is built, usually called a deviation, from one accepted after a nonconformance is found, usually called a waiver; the exact definitions vary between ECSS, NASA and individual contracts, and a team should use those of its launch agreement. On a rideshare, the range's position is clear: a waiver is produced for the range safety authority when a system or operation does not meet a safety requirement but is believed acceptable, it needs considerable coordination, and it is a last resort that should not be considered standard practice [SXRPUG 11.3]. The CubeSat Design Specification requires the waiver process before any disassembly of a protoflight-tested unit [CDS14 3.5.2].

### 11.6.2 What blocks launch

Not every open item blocks launch, and the decision should follow rules agreed before the FRR rather than argued during it. The following rules are consistent with the requirements in this volume:

1. **A failed safety verification blocks launch** until it is closed by rework and retest or accepted by the range through a safety waiver. A failed inhibit test, a pressure vessel without its proof record, or a hazard report without its verification all fall here. No programme pressure changes this.
2. **A failed or missing interface verification blocks integration** unless the provider accepts the risk to the launch vehicle and co-payloads in writing. Mass or CG outside the analysed bounds, an envelope that fails the fit check, or a random test below the required level are examples.
3. **A mission requirement not met** (a performance, a margin, a schedule) does not block launch unless it creates a safety or interface problem; it is the customer's risk to accept.
4. **An item converted into an operations constraint** may stay open through launch if the constraint is written in the LEOP plan, in the relevant card, and in the readiness letter's list of known risks.

### 11.6.3 Writing a waiver

A waiver request has a standard shape, whatever template the provider uses: the requirement and its source; the actual condition, measured; the cause; the effect on the hazard or the interface the requirement protects; the controls and evidence that make the departure acceptable; and the approval authority. The EOSAT-1 mass waiver of §11.7.4 shows the shape on a real case.

---

## 11.7 Worked example: the EOSAT-1 launch verification control document

### 11.7.1 Inputs

The requirements come from the compliance matrix of Chapter 2 and the analyses of Chapters 3, 4, 9 and 10, drawn from [CDS14], [SXRPUG] and [EXONOVA]. The evidence assumes the protoflight campaign that V1 plans: a fit check in a Nova TestPod and at Exolaunch, a DITL before environmental tests, a protoflight random vibration test at the series baseline level of 8.19 grms with inhibit monitoring, a thermal-vacuum bakeout, a post-vibration integrated leak test, and mass-properties measurement. The status is the expected status at the FRR, with the findings of Chapters 9 and 10 unresolved, so that the example shows what the open items look like.

### 11.7.2 Method

`analysis/ch11_vcd.py` holds the twenty lines as data, counts methods and statuses, and prints Table 11.2, so that the table in the text cannot drift from the script. The lines are numbered VC-01 to VC-20. They are a different list from the compliance lines L-01 to L-20 of Table 2.1 and Appendix A: a compliance line records whether the design meets a clause of the guide, a VCD line records how one requirement is verified and with what evidence, and the same number in the two lists does not mean the same requirement. The same script computes the vibration margins of §11.2.3 and the mass and CG numbers of §11.3.

**Table 11.2** — Extract of EOSAT-1's launch verification control document: twenty requirements with method (ECSS-E-ST-10-02 codes: T test, A analysis, R review of design, I inspection), verification event, evidence, and expected status at the flight readiness review.

| ID | Requirement | Source | Method | Event | Evidence | Status at FRR |
|---|---|---|---|---|---|---|
| VC-01 | Wet mass within dispenser slot allowance (16.0 kg) | EXONOVA T1 | T | Mass properties measurement | Mass report, calibrated scale | closed |
| VC-02 | Wet mass within CDS 6U limit (12.00 kg) | CDS14 T1 | T | Mass properties measurement | Waiver W-01 (12.378 kg) | waiver |
| VC-03 | CG within dispenser guideline box | EXONOVA T2 | T | Mass properties measurement | CG report, three-point weighing | closed |
| VC-04 | Rail dimensions and envelope | EXONOVA 2.3.1 | I | Fit check | Rail measurement sheet, fit-check record | closed |
| VC-05 | Protrusions within 25.0 / 39.5 mm | EXONOVA T1 | I | Fit check | Dimensional inspection | closed |
| VC-06 | Random vibration at the provider's level | SXRPUG 6.6 | T | Protoflight random vibration | Environmental verification report | closed |
| VC-07 | Power inhibits hold during random vibration | SXRPUG 6.7.7 | T | Protoflight random vibration | Oscilloscope/boot log, flight-like SoC | closed |
| VC-08 | Separation detection verified before and after dynamics | SXRPUG 6.1.2 | T | Functional tests around vibration | Switch continuity records | closed |
| VC-09 | Three independent RF inhibits | CDS14 2.3.7 | A,T | Inhibit analysis + DITL | Cut-set analysis, DITL report | closed |
| VC-10 | Three inhibits to deployables | CDS14 2.3.8 | A,T | Inhibit analysis + DITL | Cut-set analysis, DITL report | closed |
| VC-11 | Deployables no earlier than 30 min | CDS14 2.4.4 | T | DITL | Timer measurement, worst-case tolerance | closed |
| VC-12 | No RF earlier than 45 min | CDS14 2.4.5 | T | DITL | Timer measurement | open |
| VC-13 | Switch toggle resets timers | CDS14 2.3.2.4 | T | DITL | Toggle test record | closed |
| VC-14 | Propulsion: three inhibits to activation | CDS14 2.1.4 | A,I | Inhibit analysis, power schematic inspection | Cut-set analysis (Ch 10), power schematic | closed |
| VC-15 | Iodine reservoir is not a pressure vessel (vapour <= 12.1 kPa at 113.7 °C) | SXRPUG 5.5.2 | A | Vapour-pressure analysis | Classification note in the safety data package (Ch 7) | closed |
| VC-16 | Stowed thruster within the supplier's non-operating limit at the 69 °C hot boundary | SXRPUG T4-11 | A | Thermal analysis of the stowed unit | Thermal analysis report (S2), supplier data | open |
| VC-17 | Propulsion line and reservoir heater stay off through environments (H-03) | HR-EOSAT-02 | T | DITL and functional tests around vibration | Line and heater state records | closed |
| VC-18 | Low outgassing materials (TML <= 1.0 %, CVCM <= 0.1 %) | CDS14 2.1.7 | I | Materials list review | Declared materials list | closed |
| VC-19 | Thermal vacuum bakeout | CDS14 3.2 | T | TVAC bakeout | Bakeout report | closed |
| VC-20 | No propulsive manoeuvre before 7 days | SXRPUG 3.3.4 | R | LEOP plan and procedure review | Operations constraint OC-01 | open |

*[Source: analysis/ch11_vcd.py (REQS, printed with --table)]*

### 11.7.3 Results

Of the twenty lines, test is used on 13, analysis on 5, inspection on 4 and review of design on 1 (four lines use two methods). At the FRR, 16 lines are closed, 3 open and 1 accepted by waiver, so 80 % close on evidence alone. The open lines are those the design-review findings of Chapters 2, 9 and 10 leave open, and each has a disposition that the FRR can act on.

- **VC-12, first RF at 31.67 min against 45 min.** Finding V2-DR-16 of Chapter 10 (13.33 min early). Disposition: implement X8 or the X8b timer pair of V2-DR-15 and repeat the DITL, which closes the line; or request a waiver from the dispenser provider and the integrator, giving the rideshare guide's interpolated minimum of 4.5 s for the beacon as evidence that the launch vehicle is not at risk. The first is the clean route and costs a DITL; the waiver route depends on the integrator's flow-down of the CDS. This item blocks integration under rule 2 of §11.6.2 until one route is complete.
- **VC-16, stowed temperature of the thruster.** V2-DR-11 was raised on the former tank's MEOP and is closed for EOSAT-1, but the guide's 69 °C hot boundary that prompted it now bears on the iodine thruster. The unit's published operating range ends at +50 °C (S2-DR-19), no storage limit is published, and at 69 °C the configured fit gives an iodine vapour pressure of 1.0 kPa (§10.5.1). Disposition: obtain the supplier's non-operating limit and its data on release from a cold reservoir, and bound the unit's temperature in the dispenser with S2's analysis. Blocks launch under rule 1 if unresolved, because hazard report HR-EOSAT-02 rests on a reservoir that stays cold.
- **VC-20, seven-day propulsion rule.** The finding of Chapters 2 and 10. Disposition: operations constraint OC-01 in the LEOP and commissioning plans and on the manoeuvre card, with an on-board time-since-separation interlock as the preferred long-term fix. Closes by review of design once the documents are released; may stay open through launch under rule 4.

Two further findings sit behind lines marked closed. Line VC-09 is closed on the assumption that the switch placement of V2-DR-12 is implemented; with X2 as written it would be a failed safety verification. And line VC-06 is closed with the 8.19 grms baseline test, which satisfies the guide whatever the answer to V2-DR-18.

The vibration evidence for VC-06 compares as follows. The GEVS workmanship spectrum alone would have fallen 1.42 dB below the MPE and 4.43 dB below MPE + 3 dB at 925 Hz. The baseline envelope test at 8.19 grms covers both protoflight levels of the guide at every frequency and includes the workmanship minimum. A 1-minute run per axis, 3 minutes in total, meets the protoflight duration of both tables.

### 11.7.4 The waiver for VC-02

**Waiver W-01: EOSAT-1 wet mass above the CubeSat Design Specification 6U limit.**

- *Requirement.* CDS Rev. 14.1, Table 1: 6U maximum mass 12.00 kg.
- *Actual condition.* Wet mass 12.378 kg (dry 12.0 kg plus 0.378 kg of iodine), measured with a tolerance of ±0.124 kg; the excess is 0.378 kg (3.2 %), and at least 0.254 kg at the low end of the measurement tolerance.
- *Cause.* The propulsion module and its disposal propellant (35.60 m/s of the 65.76 m/s budget in `prop.yaml`) were added after the mass baseline; removing them would forfeit the disposal capability on which the mission's debris-mitigation case rests.
- *Effect on the interface the requirement protects.* The CDS mass limit exists to keep CubeSats within the qualified capability of generic dispensers. EOSAT-1 flies in an EXOpod Nova 6UXL slot whose allowance is 16.0 kg, qualified primarily on Falcon 9 environments [EXONOVA Table 1]; the spacecraft is 3.498 kg below that allowance at the top of its measurement tolerance. The higher mass raises the rail loads and lowers the ejection velocity slightly; both are inside the dispenser provider's qualified envelope for the slot, and the ejection velocity is set in the mission ICD.
- *Controls and evidence.* Measured mass properties (VC-01, VC-03); fit check in the flight dispenser type (VC-04, VC-05); protoflight random vibration at the baseline level in a TestPod configured for the 6UXL slot (VC-06); quasi-static loads at 10 g axial and 17 g lateral analysed with the measured mass (Chapter 3).
- *Approval.* Exolaunch as dispenser provider and integrator; SpaceX through the ICD compliance matrix.

The waiver is easy to grant because the requirement it departs from is a generic specification and the controlling limit, the slot allowance, is met with margin. Such a request is the normal case of a CubeSat flying in a dispenser built for heavier spacecraft. It would be a different request entirely if the spacecraft exceeded the slot allowance, because then the departure would be from the qualified capability of the hardware carrying it.

*[Source: analysis/ch11_vcd.py, mass_*; subsystems/prop.yaml; EXOpod Nova User Manual Rev. 1.2, Table 1 and note ***]*

### 11.7.5 Checks

- **Table against script.** Table 11.2 is printed by `ch11_vcd.py --table`; the counts (13 T, 5 A, 4 I, 1 R; 16 closed, 3 open, 1 waiver) are computed from the same list.
- **grms by two methods.** The closed-form log-log integral gives 5.57, 6.78 and 7.87 grms; the `testlevels` tool gives 5.568 and 6.784 grms and the exact envelope 8.189 grms; a 20 001-point trapezoidal integration of the envelope gives 8.19 grms. The rideshare guide publishes 5.57 grms for the MPE and GEVS quotes 6.8 grms for workmanship.
- **CG uncertainty by two methods.** Closed form 0.101 mm, Monte Carlo 0.10 mm.
- **Mass by hand.** 12.378 × 0.99 = 12.254 kg; 16.0 − 12.378 × 1.01 = 3.498 kg; (12.378 − 12.00)/12.00 = 3.2 %.

---

## Summary

Launch verification closes the interface built in the earlier chapters of this volume. The verification control document records, for every requirement the launch provider, dispenser provider, range and licensing authorities placed on the spacecraft, the method, the event, the evidence and the status, and a rideshare provider receives its content as a sequence of deliverables from kick-off to two months before launch. A CubeSat's evidence comes from fit checks, inhibit tests, pressure tests, mass-properties measurement, environmental tests and a short list of documents; the rideshare guide's random level for a CubeSat depends on whether its dispenser is fully containerised, and a workmanship test must be compared with the required level frequency by frequency, because overall grms hides the 800–925 Hz peak of the rideshare MPE. Mass properties are measured to the provider's tolerance, ±1 % for a spacecraft over 10 kg, and the accuracy of a CG measured by weighing is set by fixturing and non-flight items, with load-cell noise a minor term. The mission readiness review or its commercial equivalent presents the evidence with open items and closure plans; by the flight readiness review every item is closed, waived or written into operations; and two readiness letters convert the close-out and the whole VCD into signed statements.

For EOSAT-1 the twenty-line extract closes sixteen lines, accepts the 0.378 kg CDS mass excess by a waiver that rests on the 16.0 kg slot allowance, and leaves three lines open with dispositions: the first transmission at 31.67 min (fixed by X8 or X8b and a repeated DITL), the stowed temperature of the iodine thruster (the line that held the former tank's MEOP derivation, V2-DR-11) and the seven-day propulsion rule (an operations constraint). The protoflight random test at the series baseline level of 8.19 grms closes the vibration line whichever test table the dispenser falls under (V2-DR-18).

---

## Problems

**11.1** Close the following VCD lines, giving method, status and the one item of evidence you would cite: (a) a measured mass of 12.38 kg on a scale calibrated to ±0.01 kg; (b) a DITL log showing first burn-wire current at 31.02 min and first RF at 46.01 min; (c) for a spacecraft that carries the former module's tank (MEOP 24.86 bar, Chapter 9), a submersion leak test with 70 minutes of video at 25.5 bar and no bubbles; (d) a declared materials list with one adhesive at TML 1.3 %; (e) a random vibration test at 6.94 grms (GEVS–MPE envelope) for a slot later confirmed not to be containerised.

**11.2** Write the waiver for the CDS mass exceedance (VC-02) for a hypothetical EOSAT-1 variant at 14.5 kg wet in a 6U Nova slot (14.0 kg allowance), and explain why it is a different request from W-01.

**11.3** Draft the agenda and the speaker list for an MRR presented by a three-person university team, with the time allocated to each item in a half-day review.

**11.4** During the protoflight random test in the Y axis, the bus monitor of EOSAT-1 records three pulses of 40 µs on the bus voltage. No load boots. Decide whether this blocks launch, what the nonconformance report should say, and what must be done to close it.

**11.5** For three load cells on a 0.15 m radius with σ_F = 0.1 N, compute the CG uncertainty from cell noise for EOSAT-1, and compare it with a 2 mm fixture-location uncertainty. What is the root-sum-square total?

**11.6** A team tests its 6U CubeSat to GEVS workmanship only and argues that its 6.78 grms exceeds the rideshare MPE of 5.57 grms. Write the reviewer's reply, with the frequency and size of the worst shortfall against the MPE.

### Answers

11.1 (a) T, closed for VC-01 (margin 3.62 kg to 16.0 kg) and still a waiver for VC-02; evidence: mass report with the calibration certificate. (b) T, closed for VC-11 and VC-12 (X8b timers); evidence: DITL report. (c) T, closed for that spacecraft's vessel leak test at MEOP +5/−0 % (24.86–26.10 bar) for at least 1 h; evidence: leak test report and video. EOSAT-1 has no such line since the iodine thruster. (d) I, nonconformance: the adhesive exceeds 1.0 % TML; disposition by replacement, by bakeout and retest of the material, or by a deviation accepted by the provider. (e) T, not closed: Table 6-1 requires MPE + 3 dB; the envelope at 6.94 grms is below MPE + 3 dB at most frequencies; retest at 8.19 grms or obtain acceptance.
11.2 Open answer. It differs because 14.5 kg exceeds the slot's own qualified allowance of 14.0 kg by 0.5 kg, so the departure is from the hardware's qualified capability and must be approved by the dispenser provider on new analysis or test, or the spacecraft must move to a 6UXL slot.
11.3 Open answer following §11.4.1.
11.4 It blocks integration until dispositioned (rule 1 or 2 of §11.6.2): the NCR records the pulses, the switch states and the configuration; closure needs root cause (switch chatter or harness), evidence that no load could have powered (pulse energy against the loads' turn-on thresholds), a corrective action if needed, and a repeat of the inhibit monitoring.
11.5 0.151 mm from the cells (0.15 × √1.5 × 0.1 / 121.4 m); total about 2.0 mm, dominated by the fixture.
11.6 The overall grms does not decide coverage; GEVS workmanship is 1.42 dB below the MPE at 925 Hz and below it from 777 to 1 285 Hz, so the test does not cover the MPE.

*[Source: analysis/ch11_vcd.py; answer 11.5 computed in the same script (P5_*)]*

---

## References

- [CDS14] Johnstone, A., *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, Cal Poly SLO, February 2022.
- [CS101] NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017.
- [E1002] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [E1003] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022.
- [EXONOVA] Exolaunch GmbH, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021.
- [NASASEH] Hirshorn, S. R., Voss, L. D., Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2017.
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- Series and tools: `books/kit/EOSAT1_SERIES_BASELINE.md`; `tools/testlevels` (C2O tool T5); EOSAT-1 configuration `sim/configs/eosat1/subsystems/prop.yaml`; V2 `NUMBERS.md` (H1, H6).
