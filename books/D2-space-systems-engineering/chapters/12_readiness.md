# Chapter 12 — Technology, Manufacturing and Integration Readiness

> **Recommended background.** ECSS-E-AS-11C (the ECSS adoption of ISO 16290, which defines the technology readiness levels and their assessment criteria) and the ECSS-E-HB-11A *TRL guidelines*, especially its Tables 5-1, 7-1 and 7-3; NPR 7123.1D, Appendix E (NASA TRL definitions and success criteria); the NASA *Technology Readiness Assessment Best Practices Guide* and GAO-20-48G, *Technology Readiness Assessment Guide*. This chapter uses the equipment list and heritage of *Concurrent Spacecraft Design* (D1) Chapter 13, the review campaign of Chapter 9, the risk register of Chapter 10 and the schedule network of Chapter 11. The verification campaign that raises the TRL of flight hardware belongs to Chapter 13 and to V1, *Assembly, Integration and Test*.

At the EOSAT-1 PDR the imager was at TRL 5. Its optics and cooled focal plane had been shown to work as a breadboard in a relevant environment, but no model representative of the flight design had yet been tested. The engineering model was in build and would finish its thermal-vacuum and imaging test 17 weeks after the review. The board passed the PDR with an action to hold a delta review for the imager (Chapter 9, worked example 9A), and Chapter 10 carried the consequence as risk R-04. This chapter asks the questions behind that action. What does a TRL actually certify, and what evidence does each level need? What do NASA, ESA and the US Government Accountability Office expect at PDR, and does EOSAT-1 meet it? How is a technology readiness assessment done, and what does it find when applied to EOSAT-1's propulsion module, a catalogue product the project treats as mature? And how do manufacturing and integration readiness extend the same reasoning beyond the technology itself?

## Learning objectives

By the end of this chapter, you will be able to:

1. Assess the TRL of an element with the ISO 16290 / ECSS-E-AS-11C and NPR 7123.1D Appendix E definitions, and state the evidence each level needs
2. Carry out a technology readiness assessment (TRA) following the GAO and NASA best-practice guides, including the treatment of heritage, and write a technology plan with off-ramps
3. Explain manufacturing and integration readiness, the reviews where they are judged, and how a small project can track them
4. Connect readiness to the model philosophy and to the review gates, and quantify the schedule consequence of a readiness gap
5. Recognise the common misuses of TRL and design an assessment that avoids them

---

## 12.1 Readiness scales

### 12.1.1 Technology readiness levels

The technology readiness level scale grades the maturity of a technology for a stated use, from basic principles to flight-proven, in nine steps. Two versions are in current use in space projects. NASA's is defined in NPR 7123.1D Appendix E, which gives for each level a definition, separate descriptions for hardware and software, success criteria (the documented evidence the level needs) and examples. ESA and the other ECSS members use ISO 16290, adopted as ECSS-E-AS-11C, with the guidance of ECSS-E-HB-11A. The handbook records that the European scale previously in use (based on Mankins' 1995 descriptions) is obsolete and sets out how ISO 16290 differs from it: levels 1–4, 8 and 9 are equivalent, the old level 5 is split, the old level 6 is shifted and the old level 7 removed, so that the boundary between levels 5, 6 and 7 is drawn differently.

*[Source: NPR-7123 Appendix E; ECSS-E-HB-11 Figure 4-1, Table 5-1]*

**Table 12.1** — Technology readiness levels: the ISO 16290 / ECSS-E-AS-11C definitions, the model ECSS-E-HB-11A associates with each, and NASA's success criterion (NPR 7123.1D Appendix E, hardware), paraphrased.

| TRL | ISO 16290 definition | Associated model (ECSS-E-HB-11A Table 7-1) | NASA success criterion (paraphrased) |
|---|---|---|---|
| 1 | Basic principles observed and reported | — | Peer-reviewed documentation of the underlying research |
| 2 | Technology concept and/or application formulated | Synoptic, block diagram | Documented description of the application addressing feasibility and benefit |
| 3 | Analytical and experimental critical function and/or characteristic proof of concept | Proof-of-concept model: mathematical models, simulations supported by experimental data | Documented analytical or experimental results validating predictions of key parameters |
| 4 | Component and/or breadboard functional verification in laboratory environment | Breadboard of the element | Documented test performance agreeing with predictions; relevant environment defined |
| 5 | Component and/or breadboard critical function verification in a relevant environment | Breadboard or sub-scaled EM for the critical functions | Documented test performance agreeing with predictions; scaling requirements defined |
| 6 | Model demonstrating the critical functions of the element in a relevant environment | Full-scale EM, structural, thermal or development model, representative for critical functions in form, fit and function | Documented test performance agreeing with predictions (high-fidelity prototype addressing all critical scaling issues) |
| 7 | Model demonstrating the element performance for the operational environment | Qualification model (the project may allow an EQM or PFM instead) | Documented test performance in the operational environment |
| 8 | Actual system completed and accepted for flight ("flight qualified") | Flight model acceptance tested and integrated in the final system | Qualified through test and demonstration |
| 9 | Actual system "flight proven" through successful mission operations | Flight model, flight proven | Mission operation results |

*[Source: ECSS-E-HB-11 Figure 4-1 and Table 7-1; NPR-7123 Appendix E]*

The scale has properties that matter for everything that follows.

**A TRL belongs to an element in a use.** The level is assigned to a specific element (a component, a unit, a subsystem) for a specific application and environment. NASA's systems engineering guidance, quoted in the 2026 *State-of-the-Art of Small Spacecraft Technology* report, puts it bluntly for heritage systems: if the architecture and the environment have changed, the TRL drops to 5, at least initially, and an analysis showing that the new environment or architecture is close enough to the old one may then justify 6 or 7, but the element is no longer at 9 [SST-SOA §1.3.2].

**The relevant environment is defined by the project.** NASA's TRL 4 success criterion includes a documented definition of the potentially relevant environment, and the TRL 5 criterion a documented definition of scaling requirements. For a CubeSat imager the relevant environment is at least thermal vacuum across the predicted operating temperatures of the optics and focal plane, plus the launch vibration that may misalign the optics. A TRL 5 claim based on an ambient-pressure test does not meet the definition.

**Each level is earned by a documented result.** Every success criterion in NPR 7123.1D Appendix E begins with "documented". A TRL is the conclusion of an assessment of evidence; a team that cannot point to the test report has a belief about its TRL and no rating.

### 12.1.2 Thresholds at the gates

The scale becomes a project tool when it is tied to the review gates. Three published positions apply at PDR, the entry to detailed design.

- **NASA.** NPR 7120.5F's template for the technology development content of a project plan asks the project to identify the new technologies (TRL below 6), and to describe the activities, models and key tests that will bring each to TRL 6 by PDR, with off-ramp decision gates and alternative development paths if a technology does not mature as expected [NPR-7120].
- **ESA.** ECSS-E-HB-11A Table 7-1 describes TRL 6 as the normal threshold for starting the detailed definition and production phases (Phases C and D). It allows one exception: where scaling effects have been assessed as negligible, the risk of a technology at TRL 5 can be considered equivalent to TRL 6 for entry into Phase C.
- **GAO.** GAO-20-48G's best practice is that a technology should reach at least TRL 6, and preferably TRL 7, before it enters a formal acquisition programme, and it observes that a project below TRL 7 at its preliminary design review lacks a solid technical basis [GAO-TRA, pp. 15–16].

*[Source: NPR-7120 (technology development plan template, §8.0 of the plan outline); ECSS-E-HB-11 Table 7-1; GAO-TRA pp. 15–16]*

The three positions agree on the principle (technology development should be finished before detailed design starts) and differ on the level, with GAO the strictest. All three state the threshold for each critical technology, so the system's readiness at a gate is that of its least mature critical element.

Later in the lifecycle the handbook ties TRL 7 to a validated qualification model (or an EQM or PFM where the project allows), TRL 8 to a flight model integrated in a system that has passed its acceptance review, which it calls the threshold for the operations phase, and TRL 9 to a flight model proven in operation, reached at commissioning in its Table 5-1.

---

## 12.2 Technology readiness assessment

A technology readiness assessment is a systematic, evidence-based evaluation of the maturity of a project's critical technologies at a point in time. GAO-20-48G describes a high-quality TRA in five steps [GAO-TRA, Table 2]:

1. **Prepare the TRA plan and select the TRA team.** The plan states the purpose, scope, schedule and the TRL definitions to be used; the team includes subject-matter experts independent of the technology's developers.
2. **Identify the critical technologies.** GAO defines a critical technology as one that is new or novel, or used in a new or novel way, and needed for the system to meet its performance requirements or the programme's key objectives within cost and schedule; it may be hardware, software, a process or a combination.
3. **Assess the critical technologies.** Each is rated against the TRL definitions on the basis of documented evidence (test reports, analyses, demonstrations), with the environment of the evidence compared with the relevant environment of the project.
4. **Prepare the TRA report.** The report records the ratings, the evidence for each and any disagreement.
5. **Use the TRA report findings.** The findings feed the technology plan, the risk register and the decision at the gate.

GAO adds that a TRA is a snapshot in time, and reports expert opinion that a rating's shelf life is about one to six months [GAO-TRA, p. 29]. A rating made for SRR is not evidence at PDR.

*[Source: GAO-TRA Table 2, pp. 6, 9, 29; NASA-TRA]*

NASA's *Technology Readiness Assessment Best Practices Guide* covers the same ground for NASA projects, and the NASA systems engineering handbook pairs the TRA with an assessment of the advancement degree of difficulty (AD2), which estimates how hard it will be to close each gap between the current TRL and the required one. The two answer different questions: the TRA says where a technology is, and AD2 says how much effort and risk it will take to get it where it needs to be [NASA-SEH, Appendix G].

**Heritage.** Most CubeSat units are bought as catalogue products with flight history, and the commonest mistake in a CubeSat TRA is to assign TRL 9 because the product has flown. ECSS-E-HB-11A Table 7-3 gives the rule. It defines four heritage categories, taken from ECSS-E-ST-10-02 Table 5-1:

**Table 12.2** — Heritage categories and their TRL consequence for re-use (after ECSS-E-HB-11A Table 7-3).

| Category | Description | Qualification programme | TRL for the re-using project |
|---|---|---|---|
| A | Off-the-shelf, unmodified, qualified to a programme at least as severe as the new project's, same manufacturer, tools and processes | None | Existing TRA remains valid |
| B | Off-the-shelf, unmodified, but qualified to a less severe or different programme | Delta qualification, case by case | Re-assigned as TRL 6 |
| C | Off-the-shelf with design modifications (design, parts, materials, tools, processes, procedures, supplier or manufacturer) | Delta or full qualification, case by case | Original TRA no longer valid; a new TRA is needed, with outcomes from TRL 4 to 6; below 6 if the change affects the technology providing the critical function |
| D | Newly designed and developed | Full qualification | A TRA is needed |

*[Source: ECSS-E-HB-11 Table 7-3]*

The table also connects the TRL to the maturity categories used for mass and power margins in Chapter 7 (X-03): a unit in heritage category A or B carries the smallest maturity allowance, a category D unit the largest. A team that rates a unit category A for its mass margin and TRL 5 for its readiness, or the reverse, has two inconsistent views of the same evidence.

A catalogue board ordered with options raises a question the table does not answer by itself. The option sheet changes the unit electrically (supply pins, bus address, pull-ups, termination, the tie of the mounting holes to 0 V), and the vendor's qualification was run on some variant. The unit is in category A only if the vendor's qualification evidence covers the variant ordered; where the evidence is for another variant, or the vendor cannot say, the unit is in category B and the delta is whatever test shows that the options make no difference to the qualified behaviour. The evidence to ask for is the qualification report's statement of the configuration tested, and it is filed in the unit's evaluation dossier (D4, Chapter 15 and Appendix D).

The Genesis board's finding on heritage (Chapter 9 §9.7) is the reason for this discipline: the capsule avionics unit was treated as heritage from Stardust, and that belief led to reduced attention in design review and to a verification by similarity that was done incorrectly [GENESIS-MIB, Root Cause 4.1].

---

## 12.3 The technology plan and the technology matrix

ECSS-E-ST-10C Rev.1 defines two document requirement descriptions for technology: the **technology plan** (Annex E) and the **technology matrix** (Annex F). The matrix lists, for each element whose technology is not yet mature, its current TRL, the target TRL and the review by which it must be reached; the plan describes how each gap is closed: the activities, the models built and tested, the facilities, the schedule and the cost, and the decision points.

*[Source: ECSS-E-ST-10 Annexes E, F]*

A technology plan earns its place when it contains what a schedule alone does not.

**The evidence that will close each step.** "TRL 5 to 6 by CDR" is a target. "TRL 6 when the engineering model passes thermal-vacuum imaging tests across −10 °C to +40 °C optics temperature with the focal plane at its set-point, documented in test report TR-PL-004" is a plan, because it names the model, the environment and the record.

**Off-ramps.** NPR 7120.5F asks for off-ramp decision gates and alternative development paths if technologies do not mature as expected. An off-ramp is a pre-agreed decision date and an alternative ready to take: a catalogue unit, a descoped performance, a different architecture. Without one, a technology that fails its test is matured inside the project at whatever cost it takes.

**The link to the risk register.** Each gap between the current and required TRL is a risk with a cause, an event and a consequence (Chapter 10), and the plan's activities are that risk's mitigation steps. EOSAT-1's R-04 is the imager's technology plan seen from the risk side; its waterfall (Chapter 10, Table 10.3) and the technology matrix should show the same dates.

---

## 12.4 Manufacturing and integration readiness

### 12.4.1 Manufacturing readiness

A technology that works once in a laboratory may not be producible to specification, at the required rate, by the processes the project intends to use. **Manufacturing readiness levels** (MRL), a ten-level scale developed in US defence acquisition, grade that producibility; GAO-20-48G describes the scale and notes that such supplementary scales have been proposed and used with varying success through a programme's life [GAO-TRA, p. 10]. Space standards address manufacturing readiness at the gates rather than with a separate scale:

- ECSS-M-ST-10C Rev.1 makes the first CDR objective an assessment of the qualification and validation status of the critical processes and their readiness for Phase D (§4.4.3.5.3), and, where development leads to recurring products, completes the QR with a functional configuration verification at which the first article is analysed for reproducibility and the production master files are released (§4.4.3.6.3).
- NASA holds a production readiness review for projects developing multiple similar flight or ground units, which checks that production plans, facilities and personnel are ready (NPR 7123.1D Table G-8), and its PDR success criteria include that manufacturability has been adequately included in the design (Table G-6).

For EOSAT-1, a single spacecraft, manufacturing readiness concerns the processes used once: the imager's optical alignment and the bonding and integration of its cooled focal plane, the PCB panels carrying solar cells, and the harness. The relevant question at CDR is whether each such process has been demonstrated on the engineering model by the people and with the tools that will build the PFM. For a constellation (Problem 12.3) manufacturing readiness becomes a first-order issue, because the cost and schedule of the twentieth unit depend on the process being stable by the second.

*[Source: ECSS-M-ST-10 §4.4.3.5.3, §4.4.3.6.3; NPR-7123 Tables G-6, G-8; GAO-TRA p. 10]*

### 12.4.2 Integration readiness

Two mature units can still fail to work together. Integration readiness asks how far the interface between two elements has been demonstrated, as distinct from how mature each element is. GAO-20-48G discusses integration and system readiness measures in its appendix on system-level readiness, and the literature proposes several integration readiness scales. This book does not adopt one of them. A small project can get most of the benefit from an interface maturity ladder tied to the ICD lifecycle of Chapter 5, applied to each interface in the N² matrix:

**Table 12.3** — An interface maturity ladder for a small project, tied to the ICD lifecycle (Chapter 5) and the model philosophy (§12.5). This is a working scale of this book.

| Rung | Evidence | Typical review |
|---|---|---|
| 1 | Interface identified in the N² matrix and the IID | SRR |
| 2 | Interface requirements (IRD) written and parameters bounded in the ICD | PDR |
| 3 | Interface verified by analysis (electrical, data rate, timing, thermal) | PDR–CDR |
| 4 | Interface demonstrated against an emulator or simulator of the other side | CDR |
| 5 | Interface demonstrated between engineering models (FlatSat) | CDR–QR |
| 6 | Interface demonstrated on the integrated flight model in the test environment | QR–AR |
| 7 | Interface demonstrated in orbit | CRR |

Applied to EOSAT-1's payload–OBC interface (the 5.0 V rail, the data link and the commanding of the imager, IR-PL-001 and its data counterparts), rung 5 is reached on the FlatSat when the imager EM and the avionics EM exchange image data under the flight software; the network of Chapter 11 has the avionics EM and FlatSat (activity H) finishing at week 51 and the imager EM test (D) at week 44, so rung 5 is reachable before CDR at week 62 only if the imager EM moves to the FlatSat directly after its environmental test. That is a planning decision the ladder makes visible.

---

## 12.5 Readiness, model philosophy and gates

The model philosophy (ECSS-M-ST-10C Rev.1 makes its release a PDR objective, alongside the verification plan) decides which models are built, and therefore which TRLs can be demonstrated, and when. ECSS-E-HB-11A Table 7-1 associates each TRL with the models that typically demonstrate it: breadboards up to TRL 5; full-scale engineering, structural, thermal or development models representative for the critical functions at TRL 6; a qualification model at TRL 7, with the note that a project can allow an EQM or PFM instead; and the flight model at TRL 8 and 9.

EOSAT-1 follows the series baseline model philosophy: a protoflight model plus engineering models for avionics and the imager, and no separate qualification model [EOSAT1_SERIES_BASELINE]. Figure 12.2 shows the models and the reviews they feed.

![Figure 12.2](figures/out/fig_d2_12_2_models.png)

**Figure 12.2** — EOSAT-1 model philosophy: engineering models for the imager and avionics, analysis models for structure and thermal, a protoflight model tested once at protoflight levels for both qualification and acceptance, and the open simulator for operations validation; arrows show which model's evidence each review uses.

The consequences for readiness are direct. With no QM, TRL 7 for any EOSAT-1-developed element can be reached only on the PFM (which the handbook allows), so no element developed by the project can be at TRL 7 at CDR. TRL 6 must be reached on an engineering model before CDR, which for the imager is the EM thermal-vacuum and imaging test. For a bought unit, TRL 7 at CDR is possible only on the strength of the supplier's own qualification evidence, which the project must obtain and assess.

![Figure 12.1](figures/out/fig_d2_12_1_trl.png)

**Figure 12.1** — TRL of EOSAT-1's units at SRR, PDR and CDR (X-05) against TRL 6, the threshold for entering Phase C in NPR 7120.5F's technology plan and ECSS-E-HB-11A. Lines are offset slightly for legibility.

---

## 12.6 EOSAT-1's readiness path

### 12.6.1 Worked example 12A: the TRL table at PDR and the imager

**Inputs.** EOSAT1_EXTENSIONS X-05 (TRL by unit and review, Table 12.4); the thresholds of §12.1.2; the Chapter 11 network (activities C, imager EM design and build, 26 weeks after SRR; D, EM test, 8 weeks; G, imager detailed design, 18 weeks); the schedule margin of 8.0 weeks before delivery (Chapter 11).

**Table 12.4** — EOSAT-1 TRL by unit (X-05) and the units below each published PDR threshold.

| Unit | SRR | PDR | CDR | Basis (X-05) |
|---|---|---|---|---|
| Imager (custom pushbroom, cooled FPA) | 4 | 5 | 6 | New optics and detector integration; EM test planned before CDR |
| Propulsion module (1U green monopropellant; iodine ion thruster after ECR-006) | 6 | 6 | 7 | Catalogue class with flight history; mounting and thermal changes |
| AOCS suite | 7 | 8 | 8 | Catalogue units, new combination |
| EPS (wings, SADA, battery) | 8 | 8 | 9 | Catalogue with flight history |
| OBC, S-band, UHF beacon | 8 | 9 | 9 | Catalogue with flight history |

**Table 12.5** — EOSAT-1 units below each TRL threshold at PDR.

| Threshold at PDR | Units below it |
|---|---|
| NPR 7120.5F technology plan: TRL 6 by PDR | Imager (TRL 5) |
| ECSS-E-HB-11A: TRL 6 to enter Phase C | Imager (TRL 5) |
| GAO-20-48G: preferably TRL 7 by PDR | Imager (TRL 5), propulsion module (TRL 6) |

*[Source: EOSAT1_EXTENSIONS X-05; analysis/ch12_readiness.py]*

The system's minimum TRL is 4 at SRR, 5 at PDR and 6 at CDR. EOSAT-1 entered Phase C with one critical technology below the threshold that both NASA and ESA guidance set.

**Method.** List the options for the imager and price their schedule consequence on the Chapter 11 network.

1. **Hold the PDR until the EM test is complete.** Add the EM test (D) as a predecessor of PDR and re-solve the network.
2. **Bus PDR as planned, imager delta-PDR at the end of the EM test.** The bus enters Phase C at week 27; the imager's detailed design (G) already starts after the EM test in the baseline network, so a delta-PDR at the end of D adds a review but no logic.
3. **Invoke the handbook's scaling clause.** Argue that the imager's TRL 5 breadboard results carry negligible scaling effects, so that TRL 5 is equivalent to TRL 6 for Phase C entry.
4. **Take an off-ramp.** Hold a catalogue imager as the alternative, to be adopted if the EM test fails.

**Result.**

**Table 12.6** — Options for the imager at TRL 5 and their effect on the review dates and the 8-week schedule margin.

| Option | PDR | CDR | AR | Effect on the 8-week margin |
|---|---|---|---|---|
| Baseline (as flown in the plan) | week 27 (2024-07-15) | week 62 | week 122 | margin intact, imager risk carried (R-04) |
| 1 Hold PDR for the EM test | week 44 (2024-11-11) | week 79 (2025-07-14) | week 139 (2026-09-07) | 17-week slip; delivery 9 weeks late, AR after T0 |
| 2 Delta-PDR for the imager | bus week 27; imager week 44 (2024-11-11) | week 62 | week 122 | no slip; imager detailed design has zero float |
| 3 Scaling clause | week 27 | week 62 | week 122 | no slip, if the argument is accepted |
| 4 Off-ramp to a catalogue imager | week 27 | depends on the alternative's lead time | — | protects schedule, loses mission performance |

Option 1 meets the thresholds to the letter and loses the launch: the 17-week slip exceeds the 8-week margin by 9 weeks, which puts the AR after the planned launch date. Option 3 is not available on EOSAT-1's evidence: the imager is a new optical design with a cooled focal plane, and the thermal behaviour of the optics and the focal-plane cooler at full scale is exactly the kind of scaling effect the clause excludes. Option 2 is what the PDR board chose. It does not change the fact that the imager entered detailed design at TRL 5; it confines the consequence to the imager and puts a formal decision point (the delta-PDR) at week 44, which is also the natural date for option 4's off-ramp decision. Because the imager's detailed design is on the critical path with zero float (Chapter 11), any slip of the EM test moves the CDR day for day.

**Finding.** EOSAT-1 enters Phase C with its imager below the TRL 6 that NPR 7120.5F and ECSS-E-HB-11A set for that gate. This is recorded as design-review finding **D2-DR-13**, with options as above and the recommendation that the project formalise option 2 with option 4 as the pre-agreed off-ramp: a delta-PDR on the EM test results at week 44, at which the project either confirms TRL 6 or switches to a catalogue imager, with the alternative's lead time and performance documented in the technology plan before PDR.

**Sanity check.** The slip of option 1 equals the difference between the EM test's early finish (week 44) and the PDR's (week 27), as it must when PDR lies on the critical path and nothing else changes. The X-05 path (TRL 4 at SRR, 5 at PDR, 6 at CDR) is consistent with the model philosophy of §12.5: TRL 6 on a full-scale EM before CDR, and no claim of TRL 7 before the PFM.

### 12.6.2 Worked example 12B: a TRA of the propulsion module

X-05 rates the 1U green-monopropellant module TRL 6 at SRR and PDR and TRL 7 at CDR, on the basis of a catalogue class with flight history and mounting and thermal changes. This worked example tests that rating with a TRA in GAO's five steps, as the project would have made it at PDR on the module it then carried (values held in `analysis/_former_prop.py`). ECR-006 later replaced the module with an iodine gridded-ion thruster; §12.6.3 repeats the assessment for that unit.

**Step 1: plan and team.** Purpose: confirm or correct the X-05 rating for CDR. Definitions: ISO 16290 via ECSS-E-AS-11C, with ECSS-E-HB-11A Table 7-3 for heritage. Team: the propulsion engineer of the project, one external propulsion specialist, the systems engineer; the supplier provides evidence and answers questions but does not rate.

**Step 2: critical technology.** The module's critical function is to deliver the mission's total impulse, at the thrust levels the burns need, from a blowdown tank in a 1U volume, after two years in orbit. The required total impulse follows from prop.yaml's 0.400 kg of propellant at the mean specific impulse of 208 s (220 s at beginning of life falling to 196 s at end of blowdown):

$$I_{tot} = m_p\,I_{sp}\,g_0 = 0.400 \times 208 \times 9.80665 = 816\ \mathrm{N\,s} = 0.82\ \mathrm{kN\,s}.$$

The module's wet mass is 1.55 kg (1.15 kg dry plus propellant), so it must deliver 526 N s per kilogram of wet mass. The application is new in two respects recorded in X-05 and prop.yaml: the mounting (a single thruster on the −X face, so that retrograde burns need a 180° yaw) and the thermal environment of the catalyst-bed preheat inside a densely packed 6U.

**Step 3: assess.** Two kinds of evidence are compared with the application: the class's flight history and the heritage category of the specific unit.

The open evidence for the class is the integrated-propulsion survey of NASA's 2026 *State-of-the-Art of Small Spacecraft Technology* report, which lists each product with its total impulse, wet mass, envelope and a maturity classification it calls Progress towards Mission Infusion (PMI): D for in-development (typically TRL 4–5), E for engineering-to-flight (typically 5–6) and F for flight-demonstrated (typically 7–9). Table 12.7 lists the integrated monopropellant systems of about 1U in that survey.

**Table 12.7** — Integrated monopropellant systems of about 1U in NASA SST-SOA 2026 Table 4-3 (values as listed there; ">" denotes a lower bound) compared with EOSAT-1's requirement.

| Product (as listed) | Propellant | Total impulse (kN s) | Wet mass (kg) | Envelope | PMI | EOSAT-1 requirement / listed impulse |
|---|---|---|---|---|---|---|
| NanoAvionics EPSS C1K | ADN-based blend | > 0.4 | 1.2 | 1.3U | F | 2.04 |
| Busek BGT-X5 System | ASCENT | 0.57 | 1.5 | 1U | D | 1.43 |
| Moog monopropellant module | green or hydrazine | 0.5 | 1.0 | 1U | D | 1.63 |
| Aerojet Rocketdyne MPS-130 (1U) | ASCENT | 1.1 | 1.7 | 1U | D | 0.74 |
| EOSAT-1 module (requirement) | LMP-103S/ADN class | 0.82 | 1.55 | 1U | — | 1 |

*[Source: SST-SOA (NASA/TP-20260003140) §4.4.2 and Table 4-3; prop.yaml before ECR-006; analysis/ch12_readiness.py]*

The survey states that its data are as provided by the references and not independently verified, and that PMI complements TRL rather than replacing it. Read with that caution, the table says two things. The only flight-demonstrated product of about 1U in the survey's list is listed with a total impulse of more than 0.4 kN s; EOSAT-1 needs 0.82 kN s, 2.04 times that lower bound, and the open record does not show whether the flown units delivered that much. The products that list a total impulse at or above EOSAT-1's requirement in 1U are in development. EOSAT-1's 526 N s per wet kilogram lies between the in-development BGT-X5 (380) and MPS-130 (647). On the open evidence, then, the class has flown, but not demonstrably at EOSAT-1's total impulse in 1U.

The unit's heritage category follows from X-05's own basis: a catalogue product with mounting and thermal changes is a product with design modifications, **category C** in ECSS-E-HB-11A Table 7-3. The handbook's rule for category C is that the original TRA is no longer valid, a new TRA is needed, and its outcome lies between TRL 4 and 6, below 6 if the changes affect the technology providing the critical function. NASA's heritage rule gives the same starting point: with the architecture and environment changed, TRL 5, rising to 6 or 7 only on an analysis that shows the changes are minor [SST-SOA §1.3.2].

**Step 4: report.** The rating depends on evidence the project must obtain from the supplier:

- **TRL 6 is defensible at PDR** if the supplier's qualification of the unit demonstrates a propellant throughput and total impulse at least equal to EOSAT-1's 0.82 kN s with the margin the supplier's qualification programme specifies, and if the project's thermal analysis shows the catalyst-bed preheat and the mounting change leave the thruster in its qualified environment. Without that evidence the rating is **TRL 5**.
- **TRL 7 at CDR** requires, by Table 12.1, a model demonstrating the element's performance in the operational environment, normally a qualification model. EOSAT-1 builds no QM and its PFM test comes after CDR. TRL 7 at CDR is therefore available only if the supplier has qualified a unit of the same design to a programme at least as severe as EOSAT-1's; otherwise the rating at CDR is TRL 6.

**Step 5: use.** The TRA's findings change three things: the technology matrix, which should show the module at TRL 5 until the supplier's qualification evidence is in hand; the risk register, where R-05's acceptance of the single-string propulsion system (Chapter 10) must now also cover the readiness question, because the disposal burn of the end of life depends on the module; and the verification plan, which should add a delta qualification of the module's mounting and thermal interface on the PFM or an engineering unit. This is recorded as design-review finding **D2-DR-14**: X-05's propulsion ratings (TRL 6 at PDR, 7 at CDR) are not supported by the open evidence or by the model philosophy without supplier qualification data; they should read TRL 5 to 6 at PDR and TRL 6 at CDR until those data are assessed. §12.6.3 re-scopes the finding for the iodine thruster.

**Sanity check.** The total impulse is the rocket equation's own input: 0.400 kg at 208 s gives 816 N s, and the same propellant at beginning-of-life $I_{sp}$ of 220 s would give 863 N s, a 6 % difference consistent with the 66.9 against 70.7 m/s ΔV capabilities of NUMBERS H3. The heritage reasoning reaches the same answer by two independent routes (ECSS-E-HB-11A category C, NASA's changed-architecture rule), and the PMI classifications in Table 12.7 are consistent with the TRL ranges the survey associates with them.

### 12.6.3 The same assessment after ECR-006: the iodine thruster

ECR-006 (Chapter 6) replaced the module with a gridded-ion thruster of the ThrustMe NPT30-I2-1U class, storing 0.378 kg of solid iodine [THRUSTME-NPT30; EOSAT1-IODINE]. X-05's ratings were carried over to the new unit unchanged, so the TRA has to be repeated. Steps 1 and 5 do not change. Steps 2 to 4 do.

**Step 2: critical technology.** Total impulse no longer limits the application. EOSAT-1's budget of 65.75 m/s from 12.378 kg needs 814 N·s, 14.8 % of the 5500 N·s the brochure rates for the unit, and 678 N·s per wet kilogram against a rated 4583. The function that is new to the class is repeated use: one start per 20-minute arc, 848 starts and 283 h of firing for the mission (Chapter 7), with a reservoir heated to 80–110 °C before each start. The mounting change is still present (a single thruster on the −X face, firing in the 180° yaw), and the thermal interface is new to EOSAT-1: a doubler to the −X panel that still leaves the module at 50.6 °C against its +50 °C limit in the simulator (S2-DR-19).

**Step 3: assess.** The class has flown. The in-orbit demonstration on the 12U Beihangkongshi-1, launched in November 2020, fired the thruster for 80–90 minutes at a time and raised the orbit by 200–400 m per firing [RAFALSKYI-2021]. Its published ground qualification is 120 h over 109 on–off cycles [RAFALSKYI-2021]. EOSAT-1 needs 2.4 times those hours and 7.8 times those cycles. The unit itself would be used as a catalogue product with a new mounting and a new thermal path; a product qualified to a less severe programme than the application needs falls into ECSS-E-HB-11A **category B** for its life and category C for its interfaces, and either way a delta qualification of the cycle life is required before TRL 6 can be claimed for this use.

**Step 4: report.** TRL 6 is defensible at the review that follows ECR-006 only when a life test has demonstrated at least 1.5 × 848 = 1272 cycles on a unit of the flight design, the test S5 places in the propulsion verification plan (S5-DR-16), and the thermal analysis has closed the module temperature. Until then the rating for EOSAT-1's application is **TRL 5 to 6**. TRL 7 still needs a model in the operational environment, which EOSAT-1 reaches only on the PFM. D2-DR-14 therefore stands, with a new basis: the shortfall has moved from total impulse to cycle life.

**Sanity check.** The impulse and the cycles agree with each other: 848 arcs of 0.80 mN for 1200 s give 848 × 0.96 = 814 N·s, and 848 arcs of 20 minutes are 283 h. The hours alone are 18.8 % of the 1500 h rating, so the rating itself is not the issue; the gap lies between the rating, which is stated in hours, and the qualification evidence, which counts only 109 starts.

---

## Summary

A technology readiness level grades an element's maturity for a stated use and environment, on nine documented steps; NASA's scale is in NPR 7123.1D Appendix E and Europe's in ISO 16290 via ECSS-E-AS-11C, with ECSS-E-HB-11A tying each level to the models that demonstrate it. NASA (TRL 6 by PDR), ESA (TRL 6 to enter Phase C) and GAO (at least 6, preferably 7) agree that technology development should end before detailed design begins. A technology readiness assessment follows GAO's five steps, rates each critical technology on evidence against the relevant environment, treats heritage through categories A to D (a modified catalogue product needs a new assessment), and stays valid for a few months. The technology plan names the evidence, the models and the off-ramps, and its activities are the mitigation steps of the corresponding risks. Manufacturing and integration readiness extend the question to producibility and interfaces; space standards judge them at CDR, QR and NASA's production readiness review, and a small project can track interfaces with a ladder tied to its ICDs and models. EOSAT-1 entered Phase C with its imager at TRL 5; holding the PDR for the engineering model would have cost 17 weeks against 8 weeks of margin, so the project took a delta-PDR, which should carry a pre-agreed off-ramp. A TRA of the former propulsion module, a category C heritage item that had to deliver 0.82 kN s in 1U, rated it TRL 5 to 6 at PDR and 6 at CDR unless supplier qualification data showed more. The iodine thruster that replaced it has ample total impulse and a flight record, and the same TRA rates it TRL 5 to 6 for EOSAT-1 until a life test demonstrates 1272 starts.

---

## Problems

**12.1** **Assigning TRL.** Assign an ISO 16290 TRL to each, with one sentence of justification: (a) a star tracker breadboard tested on a night-sky rooftop; (b) the same tracker's full-scale engineering model tested in thermal vacuum with a star simulator; (c) a reaction wheel flown on 30 CubeSats, now used with a new motor driver chip; (d) the EOSAT-1 imager after the PFM thermal-vacuum test and the AR; (e) the same imager after commissioning. *Answer: (a) 4 (laboratory-level functional verification; a rooftop is not the relevant environment of vacuum and temperature); (b) 6; (c) heritage category C, a new TRA with outcome 4–6 since the driver is part of the critical function, likely 5 until tested; (d) 8; (e) 9.*

**12.2** **TRA steps.** Write the five GAO TRA steps for a new sun sensor that a student team designed, naming who should sit on the TRA team and what evidence would support TRL 5. *Answer: open; the team includes someone outside the design team; TRL 5 evidence is a breadboard verified for its critical function (angle accuracy) in a relevant environment (thermal vacuum across predicted temperatures, solar-spectrum illumination), documented in a test report.*

**12.3** **Manufacturing readiness for a constellation.** A 20-satellite follow-on of EOSAT-1 needs the imager built 20 times. Identify three processes whose readiness the CDR must assess under ECSS-M-ST-10C §4.4.3.5.3, and say what the QR's functional configuration verification adds. *Answer: optical alignment, focal-plane bonding and cooler integration, PCB panel and cell lay-down (or harness); the QR adds analysis of the first article for reproducibility and release of the production master files.*

**12.4** **Interface maturity.** On the ladder of Table 12.3, at what rung is EOSAT-1's payload–OBC interface at PDR, at CDR (if the imager EM joins the FlatSat after its test) and at AR? *Answer: rung 2 or 3 at PDR (ICD bounded, analysis possible), rung 5 at CDR, rung 6 at AR.*

**12.5** **Technology plan.** Write the technology matrix entry and the plan steps for the imager from TRL 4 at SRR to TRL 6 at CDR, using the Chapter 11 activities, and state at which week the imager reaches TRL 6. *Answer: TRL 5 from breadboard tests in relevant environment by PDR (week 27); EM design and build 26 weeks from SRR, EM test 8 weeks, TRL 6 at week 44 (2024-11-11); off-ramp decision at the same date.*

**12.6** **TRL misuse.** Give three ways a TRL can be misused on a CubeSat project, with the countermeasure for each. *Answer (any three): rating a flown product TRL 9 in a new environment or with modifications (apply the heritage categories); averaging TRLs across a system (use the minimum of the critical technologies); reusing an old rating (GAO's one-to-six-month shelf life; re-assess at each gate); claiming a level without a documented test in the relevant environment.*

**12.7** **Total impulse.** A heavier propulsion module would carry 0.50 kg of propellant at a mean specific impulse of 215 s. What total impulse must it deliver, and how does it compare with the MPS-130 (1U) value listed in Table 12.7? *Answer: 0.50 × 215 × 9.80665 = 1 054 N s = 1.05 kN s, just below the listed 1.1 kN s.*

**12.8** **A faster engineering model.** If the imager EM could be built in 20 weeks instead of 26, and the project held PDR until the EM test was complete, when would PDR be held and by how many weeks would delivery miss the date if the 8-week margin is kept? *Answer: PDR at week 38 (2024-09-30); slip 11 weeks; delivery 3 weeks late.*

---

## References

- [ECSS-E-AS-11] ECSS, *Adoption notice of ISO 16290 Space systems — Definition of the technology readiness levels (TRLs) and their criteria of assessment*, ECSS-E-AS-11C, 2014.
- [ECSS-E-HB-11] ECSS, *Space engineering — Technology readiness level (TRL) guidelines*, ECSS-E-HB-11A, 1 March 2017.
- [ECSS-E-ST-10] ECSS, *System engineering general requirements*, ECSS-E-ST-10C Rev.1, 2017, Annexes E and F.
- [ECSS-M-ST-10] ECSS, *Project planning and implementation*, ECSS-M-ST-10C Rev.1, 2009.
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D, 2023, Appendices E and G.
- [NPR-7120] NASA, *NASA Space Flight Program and Project Management Requirements*, NPR 7120.5F, 2021.
- [NASA-TRA] Kimmel, W. M. et al., *Technology Readiness Assessment Best Practices Guide*, NASA SP-20205003605, 2020.
- [NASA-SEH] Hirshorn, S. R. et al., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2017.
- [GAO-TRA] US GAO, *Technology Readiness Assessment Guide*, GAO-20-48G, 2020.
- [SST-SOA] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, NASA/TP-20260003140, May 2026.
- [GENESIS-MIB] Ryschkewitsch, M. (chair), *Genesis Mishap Investigation Board Report*, Volume I, NASA, 2006.
- [EOSAT1_SERIES_BASELINE] Series editor, *EOSAT-1 series baseline*, books/kit, 1 December 2026.
- [D1] Newland, F., *Concurrent Spacecraft Design*, Chapter 13.
