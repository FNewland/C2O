# Chapter 1 — What Product Assurance Is For

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 3 (the ECSS families and tailoring) and Chapter 15 (risk, FMECA and single-point failures); *Space Systems Engineering* (D2), Chapter 3 (standards, tailoring and the project plans) and Chapter 9 (technical reviews). Primary documents: ECSS-Q-ST-10C Rev.1, *Product assurance management*, clause 5 and Annexes A, B and D; ECSS-Q-ST-30C Rev.1, *Dependability*; the JAXA *Hitomi Experience Report* of 24 May 2016.

A spacecraft is built once, tested on the ground, and then operated for years by people who can no longer touch it. Every defect that survives integration and test goes into orbit with it, and most of them can only be worked around from the ground, if at all. Product assurance (PA) is the set of activities that a project runs to find those defects early, to keep them from being made in the first place, and to leave records that let the team, its customer and its launch provider trust what was delivered. This chapter sets out what PA covers in the European Cooperation for Space Standardization (ECSS) system and its NASA counterparts, how a project organises it, what it delivers at each review, and how a ten-person CubeSat team can run it without pretending to be a prime contractor. It ends with the outline of the PA plan for EOSAT-1, the 6U Earth-observation spacecraft that the whole book uses as its flight example.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the ECSS-Q branch, from ECSS-Q-ST-10 to ECSS-Q-ST-80, and state which discipline each standard governs.
2. Explain why the PA function is independent of the project and engineering lines, and draw a PA organisation for a 10-person CubeSat team.
3. List the contents of a PA plan and map each PA activity to the review at which its output is due, from the system requirements review (SRR) to the launch readiness review (LRR).
4. Distinguish quality assurance, dependability and safety, and explain how each feeds the project's risk register.
5. Write a one-page PA plan outline for EOSAT-1.

---

## 1.1 Why space hardware needs product assurance

### 1.1.1 No repair after launch

On the ground, a failed unit is a nuisance with a price. A connector that was crimped badly shows up as an intermittent fault in thermal vacuum testing; the unit is opened, the contact is replaced, the test is repeated, and the schedule slips by a week. In orbit the same fault is permanent. The team can switch to a spare if it designed one in, change an operating mode to live with the loss, or accept that a function has gone. D2 (Chapter 1) shows how the cost of correcting an error grows with the phase in which it is found; the step that matters most in this book is the last one, from the launch site to orbit, where the cost of correction stops being money and becomes mission capability.

The open record of small spacecraft shows how often defects reach orbit. NASA Goddard's analysis of the Saint Louis University CubeSat database, covering launches from 2000 to mid-2015, estimates that only 0.646 of CubeSats with a recorded end date survived their first day after deployment, and that the median life of those that did was 110 days by a non-parametric Kaplan–Meier estimate [KAMINSKIY-GSFC-2015]. A NASA Ames study of small-satellite missions from 2000 to 2016 found that 41.3 % failed in whole or in part, including 6.1 % lost to launch-vehicle failures [JACKLIN-2019]. Chapter 4 looks at these data sets critically, but no reading of them suggests that small spacecraft fail mostly from old age. They fail early, and a large share of the early failures trace back to things a PA programme exists to catch: parts that were never screened, workmanship that was never inspected, interfaces that were never tested end to end, and software parameters that were never checked against the hardware they drive.

*[Source: KAMINSKIY-GSFC-2015, §6.2 and §6.3.1; JACKLIN-2019, abstract]*

For EOSAT-1 the contrast is stark. A standard reliability prediction, built in Chapter 3 from planning failure rates and the spacecraft's redundancy architecture, gives a probability of 0.930 that the imaging and downlink functions still work after one year and 0.830 after the three-year design life. The Kaplan–Meier survival of launched CubeSats at one year is about 0.34. The prediction is a statement about random part failures in a design that was built and tested as specified; the field record includes everything else. Most of this book is about the "everything else", and about the tools that PA has for closing that gap: analysis that changes the design while it can still change, discipline over parts, materials and processes, enough functional test time to shake out infant mortality, and records that let a team learn from its own failures.

*[Source: analysis/ch01_pa_plan.py (1D), from ch03_rbd_eosat1.py and ch02_distributions.py]*

### 1.1.2 Hitomi: a quality-management failure read through its investigation report

The Japanese X-ray astronomy satellite Hitomi (ASTRO-H) was lost on 26 March 2016, a few weeks into its commissioning. The Japan Aerospace Exploration Agency (JAXA) published its experience report on 24 May 2016 [JAXA-HITOMI-2016]. The report repays reading in full, because it shows a large, well-funded project losing a spacecraft through a chain in which every link was a PA activity done partially or not at all. D1 (Chapter 15, §15.4.7) uses the case to introduce single-point failures; here it is read for what it says about PA.

The report describes the loss as a chain of mechanisms. First, the star tracker repeatedly dropped from tracking into acquisition mode; after a filter reset, the on-board estimate of the inertial reference unit's (IRU) bias rate stuck at about 21.7 °/h, and the attitude control system computed a rotation that was not happening. Star tracker data that disagreed with the estimate by more than 1° were rejected, so the error could not correct itself. Second, the magnetic torquers could not unload the reaction wheels, whose momentum rose towards its limit; the coarse sun sensor was not used as a trigger for safe hold, so nothing on board recognised the anomaly. Third, when the wheel momentum reached 112 N m s against a 120 N m s limit and the spacecraft entered its thruster-based safe hold, the thrusters fired with control parameters that had been changed on 25 February, after the extendable optical bench was deployed, and uploaded on 28 February. A sign conversion had not been made and the parameters had not been run through the simulator, so the thrusters accelerated the spin. Fourth, the spin exceeded the load limits of the solar array paddles and the optical bench, which broke away.

*[Source: JAXA-HITOMI-2016, Chapter 4 and §5.1.1–5.1.4 (slides 30–66)]*

The wheel momentum at safe-hold entry was 0.933 of its limit, and 27 days separated the upload of the wrong parameters from the loss of the spacecraft (analysis/ch01_pa_plan.py, 1A). The parameters sat dormant in memory for almost four weeks because nothing exercised them until an anomaly occurred. JAXA's root-cause analysis found no manufacturing or test problem; comprehensive testing had finished in February 2015 [JAXA-HITOMI-2016, §5.2.2]. The causes it lists are of a different kind, and each of them maps onto a PA activity that this book teaches:

- **Requirements.** The mission requirements were detailed for observation and sparse for safety and reliability, at JAXA and at its suppliers. A dependability programme starts from dependability requirements (Chapters 3, 4 and 16).
- **FDIR design.** A sun-angle fault detection and the star tracker non-update flag were dropped in favour of ground operations, leaving the safe-hold trigger dependent on one attitude estimate. A failure modes, effects and criticality analysis (FMECA) with a hardware–software interaction analysis looks for exactly this dependence (Chapter 5).
- **Parameter control.** The thruster parameters were changed outside the approved operational plan, by oral instruction, and neither the support company nor JAXA verified them before upload. Software product assurance and configuration control treat a parameter upload as a software change (Chapter 14).
- **Anomaly reporting.** Unexplained star tracker events were not reported in substance to the safety and mission assurance group. A nonconformance and alert system that reaches the PA function is the remedy (Chapter 15).
- **Review practice.** The review committees did not manage concerns comprehensively, and not every member agreed with the decision not to readjust the attitude filter design. Independent PA review exists to keep such dissent on the record (§1.3).

*[Source: JAXA-HITOMI-2016, §5.2.1 and §5.2.3 (slides 67–79)]*

None of these is an exotic failure. Each is the kind of omission that a PA function, independent of the schedule and with authority to stop work, is set up to find. The report's own list of organisational causes includes an underestimate of initial-phase risk and operations judged premature, which are as much PA management findings as engineering ones.

## 1.2 The ECSS-Q branch

### 1.2.1 Q-10 to Q-40: management, quality, dependability and safety

ECSS organises its standards in three families: E (engineering), M (management) and Q (product assurance), with a fourth family, U, for sustainability. D1 (Chapter 3) and D2 (Chapter 3) describe the system and its tailoring. The Q branch is itself divided into disciplines, each with a level-1 standard and a set of lower-level standards and handbooks. Figure 1.1 shows the documents this book cites, with their current issues as checked for this volume.

![Figure 1.1](figures/out/fig_d4_01_1_q_branch.png)

**Figure 1.1** — The ECSS-Q branch with the standards cited in this book. The two orange branches, PA management and dependability, are the subject of this chapter and of Chapters 2–7. Issues are those current on 1 December 2026; ECSS-Q-HB-30-08A is shown because Chapter 4 uses it for history, although ECSS's own 2023 training marks it obsolete.

*[Source: SOURCES.md, §A.1; ECSS-L2-Q30-2023]*

**ECSS-Q-ST-10C Rev.1, *Product assurance management*,** is the backbone. It requires the supplier to set up and run a PA programme, appoint a PA manager, write a PA plan, control critical items, report PA status, audit itself and its suppliers, control nonconformances and alerts, and keep quality records [ECSS-Q-ST-10C-R1, clause 5]. It names the disciplines it integrates (quality assurance, dependability, safety, EEE components, materials and processes, software PA) and calls up two standards normatively: ECSS-Q-ST-10-04C for critical-item control and ECSS-Q-ST-10-09C for the nonconformance control system. Its annexes contain the document requirements definitions (DRDs) for the PA plan (Annex A), the qualification status list (Annex B) and the qualification certificate for launch-segment products (Annex C), and an informative table of PA deliverables by milestone (Annex D).

*[Source: ECSS-Q-ST-10C-R1, clause 5 and Annexes A–D]*

**ECSS-Q-ST-20C Rev.2, *Quality assurance*,** covers what most engineers mean by "quality": the quality system, procurement control, inspection and test witnessing, handling and storage, the control of manufacturing and integration, and the records that prove each was done [ECSS-Q-ST-20C-R2]. Quality assurance answers the question "was the product made and verified as its documentation says?".

**ECSS-Q-ST-30C Rev.1, *Dependability*,** covers reliability, availability and maintainability. It requires dependability requirements to be set and allocated, a dependability plan, and analyses that feed the design: FMECA, reliability prediction, fault tree analysis, worst-case and parts-stress analysis, and critical-item identification [ECSS-Q-ST-30C-R1]. Its lower-level standards include ECSS-Q-ST-30-02C for FMEA/FMECA, ECSS-Q-ST-30-09C for availability analysis and ECSS-Q-ST-30-11C Rev.2 for derating of EEE components. Dependability answers "how likely is the product to keep doing its job, and what happens when it does not?".

**ECSS-Q-ST-40C Rev.1, *Safety*,** covers hazards to people, to the launch vehicle and to other spacecraft, and the safety programme that identifies, reduces and verifies them [ECSS-Q-ST-40C-R1]. Its lower-level standards include ECSS-Q-ST-40-02C for hazard analysis and ECSS-Q-ST-40-12C, which adopts IEC 61025 for fault tree analysis. Safety answers "can this product hurt anyone, and what stops it?". For a CubeSat the main safety customers are the launch provider and the dispenser operator (Chapter 8).

### 1.2.2 Q-60, Q-70 and Q-80: parts, materials and software

**ECSS-Q-ST-60C Rev.4, *EEE components*,** sets the component classes, the selection and procurement rules, and the evaluation, screening and lot acceptance a part must pass for each class [ECSS-Q-ST-60C-R4]. ECSS-Q-ST-60-13C Rev.2 covers commercial components, which most CubeSats use, and ECSS-Q-ST-60-15C Rev.1 covers radiation hardness assurance. All three were reissued in 2025. Chapters 9 to 11 use them.

**ECSS-Q-ST-70C Rev.2, *Materials, Mechanical Parts and Processes*,** sets the rules for selecting, qualifying and controlling materials and processes, and calls up a large family of process standards [ECSS-Q-ST-70C-R2]. This book uses the outgassing test (ECSS-Q-ST-70-02C), crimping (ECSS-Q-ST-70-26C Rev.1) and the high-reliability soldering standard (ECSS-Q-ST-70-61C) in Chapters 12 and 13.

**ECSS-Q-ST-80C Rev.2, *Software product assurance*,** sets software criticality categories and the assurance activities each category demands, in step with the software engineering standard ECSS-E-ST-40C Rev.1 [ECSS-Q-ST-80C-R2]. Chapter 14 applies it to EOSAT-1's flight software and its FDIR tables.

Table 1.1 summarises the branch as this book uses it.

**Table 1.1** — The ECSS-Q disciplines, the question each answers, and where this book treats them.

| Discipline | Level-1 standard | Question it answers | Main outputs on a CubeSat | Chapters |
|---|---|---|---|---|
| PA management | ECSS-Q-ST-10C Rev.1 | Is there a PA programme, with an owner and a plan, that covers every discipline? | PA plan, critical-item list, PA status reports, NCR system | 1, 15, 16 |
| Quality assurance | ECSS-Q-ST-20C Rev.2 | Was the product made and verified as documented? | Inspection points, procurement records, logbooks, end item data package | 13, 15 |
| Dependability | ECSS-Q-ST-30C Rev.1 | How likely is it to keep working, and what happens when it fails? | Reliability requirements and allocation, RBD, FMECA, FTA, derating | 2–7, 10 |
| Safety | ECSS-Q-ST-40C Rev.1 | Can it hurt people, the launcher or other spacecraft? | Hazard analysis, inhibit design, safety data package | 8 |
| EEE components | ECSS-Q-ST-60C Rev.4 | Are the parts fit for the mission and its environment? | Declared parts list, screening, radiation assessment | 9–11 |
| Materials and processes | ECSS-Q-ST-70C Rev.2 | Are materials and processes qualified and controlled? | Declared materials and processes lists, outgassing data, workmanship certification | 12, 13 |
| Software PA | ECSS-Q-ST-80C Rev.2 | Is the software developed and verified to its criticality? | Criticality analysis, software PA plan, verification records | 14 |

*[Source: ECSS-Q-ST-10C-R1, clause 5; the level-1 standards as listed in SOURCES.md]*

### 1.2.3 NASA equivalents

NASA spreads the same disciplines over agency standards and centre documents with no single numbered branch. Those that this book cites, all freely available, are listed in Table 1.2. NASA terms are given once and the ECSS terms used thereafter: a nonconformance report (NCR) is what NASA projects often call a discrepancy report or problem report, and the PA manager corresponds to the mission assurance manager or chief safety and mission assurance officer on a NASA project.

**Table 1.2** — NASA and US government documents used in this book alongside the ECSS-Q branch.

| Discipline | Document | Scope as used here |
|---|---|---|
| EEE parts assurance | NASA-STD-8739.10 (2017) | Agency parts assurance requirements |
| EEE parts selection, screening, derating | EEE-INST-002 (GSFC, 2003, Add. 1 2008) | Part levels 1–3 by mission class and duration; derating tables |
| EEE parts management | MSFC-STD-3012A (2012) | Parts grades 1–4 and derating analysis for MSFC hardware |
| Parts application | MIL-HDBK-978B (NASA) | Application notes by part family |
| Workmanship: harnesses | NASA-STD-8739.4A (2016, Change 4 2022) | Crimping, cables, harnesses and wiring |
| Workmanship: polymerics | NASA-STD-8739.1 | Conformal coating and staking |
| Destructive physical analysis | MIL-STD-1580 | DPA of EEE parts |
| Small-mission practice | NASA Small Spacecraft Systems Virtual Institute, SSRI knowledge base | Small-mission parts and reliability practice |

*[Source: SOURCES.md, §A.2]*

A practical difference between the two systems matters on a small project. ECSS-Q-ST-10C Rev.1 contains a pre-tailoring matrix by product type and expects the customer to tailor the whole branch to the project [ECSS-Q-ST-10C-R1, clause 6]; NASA's EEE-INST-002 builds the tailoring into its part levels, which it ties to mission duration and risk [EEE-INST-002]. Chapter 9 compares the two approaches for EOSAT-1's parts list. Problem 1.6 asks you to compare the scope of ECSS-Q-ST-10C Rev.1 and NASA-STD-8739.10 for a parts question.

## 1.3 Organising product assurance

### 1.3.1 Independence and the reporting line

ECSS-Q-ST-10C Rev.1 requires the supplier to name the people responsible for PA management and for each PA discipline, and to appoint a project PA manager. The PA manager reports to the project manager, has direct access to higher management, has the organisational authority to establish and run the PA programme whatever other duties they hold, and is the project's focal point for PA [ECSS-Q-ST-10C-R1, §5.1.1.1]. Reviews and audits are carried out by people who are not directly involved in the work being reviewed [ECSS-Q-ST-10C-R1, §5.1.1.3]. The PA manager interfaces with project management, risk management, configuration management, engineering, procurement, assembly, integration and verification (AIV), the customer and lower-tier suppliers [ECSS-Q-ST-10C-R1, §5.1.2].

*[Source: ECSS-Q-ST-10C-R1, §5.1.1–5.1.2]*

The arrangement keeps the PA manager inside the project, where the information is, and gives them a route around the project manager for the case where schedule pressure is about to override a quality or safety finding. D2 (Chapter 3) describes the triangle of project manager, system engineer and PA manager from the systems side; the PA side of it reduces to two questions. Who decides that a product is acceptable? The material review board, chaired by PA, on the evidence. Who can stop work? Anyone who sees a safety or quality problem, with the PA manager as the person who must be told and who must take it further if the project does not act.

Independence is easy to state and hard to keep. In the Hitomi report, unexplained star tracker events stayed inside the operations team instead of reaching the safety and mission assurance group [JAXA-HITOMI-2016, §5.2.3]. The organisation chart had an independent assurance function; the information never reached it. A PA organisation should therefore be judged by its information flows as much as by its boxes: which reports go to the PA manager automatically, which meetings PA attends by right, and which documents cannot be released without a PA signature.

### 1.3.2 The PA plan

The supplier prepares, maintains and implements a PA plan that meets the customer's PA requirements, follows the DRD of Annex A, is submitted to the customer for approval, and may refer to the company's quality manual [ECSS-Q-ST-10C-R1, §5.1.3]. The Annex A DRD has ten parts: introduction; applicable and reference documents; PA management; quality assurance; dependability; safety; EEE components; materials and processes; software PA; and other PA requirements not covered by the earlier parts [ECSS-Q-ST-10C-R1, Annex A]. Each technical part corresponds to a Q discipline and is tailored by that discipline's applicability matrix.

*[Source: ECSS-Q-ST-10C-R1, §5.1.3 and Annex A; D2, Chapter 3 §3.3.2]*

A PA plan earns its keep by being specific. "Parts will be selected with care" commits the project to nothing. "EEE parts for the OBC, PDM and battery protection are EEE-INST-002 Level 2 or ECSS class 2 equivalents; all other parts are commercial, procured from franchised distributors, with the upscreening defined in §7.3" commits the project to a parts list that can be checked, a budget that can be estimated and a review criterion that can be applied. The test of each paragraph is whether a reviewer could tell, from the project's records, whether it had been done.

The plan also fixes the PA status report. ECSS-Q-ST-10C Rev.1 requires regular reporting of PA status and progress, covering progress of PA tasks, PA reviews, audits and mandatory inspection points, waivers, nonconformances, critical items, qualification status, EEE parts, materials and processes, and alerts; the report may form part of the project progress report [ECSS-Q-ST-10C-R1, §5.2.2]. On a small project a one-page status sheet, kept in the same repository as the design and updated before each review and each monthly progress meeting, does the job.

### 1.3.3 PA at the reviews

The ECSS review sequence and the purpose of each review are set out in D2 (Chapter 9). PA delivers something to each of them. ECSS-Q-ST-10C Rev.1 gives an informative table in Annex D mapping PA documents to milestones from the mission definition review to the end-of-life review; in it the PA plan, the critical-item list and the qualification status list appear first as preliminary issues and are updated at later reviews [ECSS-Q-ST-10C-R1, Annex D]. Figure 1.2 shows the tailoring this book adopts for EOSAT-1. The slots are this book's choice for a protoflight CubeSat project and should be checked against the contract of any real project; the data are in `analysis/data/pa_deliverables.yaml`.

![Figure 1.2](figures/out/fig_d4_01_2_pa_reviews.png)

**Figure 1.2** — PA deliverables against the ECSS review sequence for EOSAT-1 (P preliminary, U updated, F final or as-built). The critical design review (CDR) carries the most PA deliverables, nine of the ten rows; the launch readiness review carries three: the safety data package, the final nonconformance and waiver status, and the PA status report.

*[Source: analysis/data/pa_deliverables.yaml; analysis/ch01_pa_plan.py (1C); ECSS-Q-ST-10C-R1, Annex D, as tailored here]*

The pattern in Figure 1.2 follows the logic of the reviews. At SRR, PA must show that the dependability and safety requirements exist and that the PA plan says how they will be met; this is where Hitomi's "few requirements for safety and reliability" would have been caught. At the preliminary design review (PDR), the analyses must have been run on the preliminary design, early enough to change it: the reliability block diagram of Chapter 3 and the functional FMECA of Chapter 5 belong here, along with the first declared parts, materials and processes lists. At CDR the analyses are repeated on the detailed design, and the critical-item list carries a control plan for each item. At the qualification review (QR) the qualification status list is closed. At the acceptance review (AR) the as-built configuration, the final declared lists, the nonconformance status and the end item data package are presented. At LRR the safety data package is final and every open nonconformance carries an approved waiver.

### 1.3.4 Quality, dependability, safety and the risk register

Quality assurance, dependability and safety overlap, and a small team often runs them as one activity. They are still different questions, and they feed the project's risk register differently. ECSS-M-ST-80C sets the risk management process [ECSS-M-ST-80C]; D2 (Chapter 10) applies it to EOSAT-1. ECSS-Q-ST-10C Rev.1 links PA to it through the critical-item programme: the PA manager identifies and evaluates critical items to support project risk management and makes sure that mitigation is in place [ECSS-Q-ST-10C-R1, §5.2.4]. The critical-item control standard, ECSS-Q-ST-10-04C, sets how such items are identified, listed and controlled [ECSS-Q-ST-10-04C].

In practice the three disciplines feed the register as follows.

- **Dependability** produces probabilities and single-point failures. A block that dominates the unreliability of Chapter 3's diagram, or an FMECA row with a catastrophic or critical consequence and no compensating provision, becomes a risk with a likelihood that can be estimated and a mitigation that can be costed (a spare, a better part, more test time).
- **Safety** produces hazards. A hazard is reduced in a fixed order of precedence until the residual risk is acceptable to the safety authority (Chapter 8), and the mission benefit of accepting it does not enter that judgement. A hazard that cannot be closed blocks the launch, whatever the project's risk appetite.
- **Quality assurance** produces evidence and nonconformances. A nonconformance that is accepted "use as is" leaves a residual risk that must be recorded, and a pattern of nonconformances in one process or supplier is itself a risk to the programme.

The critical-item list is where the three meet. ECSS-Q-ST-10C Rev.1 makes the PA manager responsible for it; on EOSAT-1 it is the document that tells the team which ten or so items deserve the most scrutiny in procurement, manufacture and test (§1.5).

*[Source: ECSS-Q-ST-10C-R1, §5.2.4; ECSS-Q-ST-10-04C; ECSS-M-ST-80C via D2, Chapter 10]*

## 1.4 Product assurance on a small team

### 1.4.1 One person, several hats

A university CubeSat team cannot afford a full-time PA manager, let alone separate quality, dependability and safety engineers. ECSS-Q-ST-10C Rev.1 anticipates this: the PA manager has the authority to run the programme whatever other responsibilities they hold [ECSS-Q-ST-10C-R1, §5.1.1.1], and the pre-tailoring matrix allows a project to scale the activities to the product. What the standard does not allow is for one person to check their own work, since reviews and audits must be done by people not directly involved [ECSS-Q-ST-10C-R1, §5.1.1.3].

Figure 1.3 shows one way to organise PA for EOSAT-1's ten-person team: a project manager, a system engineer, a part-time PA manager and seven subsystem and AIT leads. The PA manager is a team member with a technical role elsewhere, but not in AIT and not in the subsystem whose work they inspect most often.

![Figure 1.3](figures/out/fig_d4_01_3_pa_org.png)

**Figure 1.3** — PA organisation for a 10-person CubeSat team. The PA manager reports to the project manager and has a direct line to the faculty sponsor, who acts as higher management. The dotted line marks independent inspection: the PA manager signs the inspection points of work done by others.

*[Source: ECSS-Q-ST-10C-R1, §5.1.1.1 and §5.1.1.3, applied to the EOSAT-1 team]*

When the people cannot be separated, the roles can. The following rules have served small teams well, and each can be written into the PA plan.

1. **No self-inspection.** Every mandatory inspection point names an inspector who did not do the work. With seven leads, every lead can inspect another subsystem's work.
2. **Four-eye release.** No procedure, parameter table or software image is released for flight use without a second signature from someone outside its author's subsystem. Hitomi's thruster parameters would have met this rule at the point of upload.
3. **PA owns the NCR log.** Anyone may raise a nonconformance; only the review board, chaired by the PA manager, closes it. The log lives in the project's issue tracker with a label that the PA manager alone can remove.
4. **Escalation without permission.** The PA plan names the faculty sponsor as higher management and states that the PA manager may raise a concern with them without the project manager's agreement. Writing this down before the first conflict is easier than negotiating it during one.
5. **External review at the big gates.** At PDR and CDR, at least one reviewer comes from outside the team (another university team, an industry mentor, the launch broker's engineer). D2 (Chapter 9) describes how to run such a review board.

The conflict that bites hardest on a small team is between AIT and PA. The AIT lead is under the most schedule pressure in the last months before shipment and is also the person who knows the hardware best. If the AIT lead is also the PA manager, every inspection of AIT work is a self-inspection. Problem 1.2 asks you to design the controls for a five-person team where this cannot be avoided.

### 1.4.2 Quality records and the end item data package

ECSS-Q-ST-10C Rev.1 requires quality records that give objective evidence that PA tasks were performed, with their storage and archiving handled under the configuration and information management standard ECSS-M-ST-40 [ECSS-Q-ST-10C-R1, §5.2.6]. On a CubeSat the records that matter most are few and specific: the as-built configuration (serial numbers, software versions, parameter tables), the logbook of each flight unit, the inspection records at each mandatory inspection point, the test reports and their raw data, the nonconformance reports with their dispositions, and the declared parts, materials and processes lists as built.

The end item data package (EIDP) collects these records for each delivered item and travels with it; for the spacecraft itself it is the package presented at the acceptance review. V1, *Assembly, Integration and Test*, sets out its contents for EOSAT-1. For PA the rule is that the EIDP is assembled continuously, as the records are made, and never reconstructed from memory in the week before shipment. A team that keeps its records in a version-controlled repository, with each test report committed alongside the procedure it executed and the software version it ran, has most of its EIDP by the time it reaches AR.

Records also serve a purpose after launch. O1, *Spacecraft Mission Operations* (Chapter 11), shows how operators use the archive of ground test data to judge whether a telemetry value in orbit is new behaviour or something the unit always did. An anomaly review board that can open the thermal vacuum log of the same unit and see the same signature saves days.

## 1.5 EOSAT-1: the PA plan outline

### 1.5.1 Inputs

The worked example builds the outline of EOSAT-1's PA plan from its configuration. The inputs are:

- **Product tree.** The subsystem list of `sim/configs/eosat1/manual/00_mission_overview.md` §4 (EPS, AOCS, OBDH, TCS, TTC, payload) and the propulsion module of `subsystems/prop.yaml`, with unit counts from the subsystem configs and manuals.
- **Redundancy architecture.** `manual/00_mission_overview.md` §4.3 (OBC A/B cold, transponder primary/redundant cold, PDM A/B cold, magnetometer single string, star cameras ST1/ST2), `manual/02_aocs.md` §2.1 and `subsystems/aocs.yaml` (four reaction wheels in a pyramid, three fibre-optic gyros, six coarse sun sensor heads, one GPS receiver), `subsystems/ttc.yaml` (two burn-wire-released S-band patches; a UHF beacon on the non-switchable `ttc_rx` line).
- **Reliability ranking.** The Chapter 3 mission-success block diagram, which identifies the blocks that dominate the predicted unreliability.
- **Model philosophy.** A protoflight model plus an engineering model for the avionics, with no separate qualification model [EOSAT1_SERIES_BASELINE].
- **Standards.** ECSS-Q-ST-10C Rev.1 (PA plan DRD, Annex A; critical items, §5.2.4); ECSS-Q-ST-10-04C; the review sequence of D2 Chapter 9.

### 1.5.2 Product tree and critical-item candidates

Table 1.3 lists the product tree at unit level with the information the PA plan needs: redundancy, the source of the unit, and whether the unit is a critical-item candidate.

**Table 1.3** — EOSAT-1 product tree at unit level for the PA plan.

| Subsystem | Units | Redundancy | Source in the configuration | Critical-item candidate |
|---|---|---|---|---|
| EPS | 5 body-mounted GaAs panels; 2 deployable wings (0.120 m² of cells each, burn-wire release); BPX 8S1P Li-ion battery, 100 Wh; EPS control and MPPT; PDM paths A/B; 9 power lines (7 switchable) | Wings counted 1-of-2 (Chapter 3); PDM A/B cold; battery and control single | `eps.yaml`; `00_mission_overview.md` §4.2 | Battery (single, stored energy); EPS control/MPPT (single); wing release (one-shot) |
| AOCS | 4 reaction wheels (pyramid); 2 star cameras; 1 magnetometer on a boom; 3 magnetorquers; 3 fibre-optic gyros; 6 CSS heads; 1 GPS receiver | 3-of-4 wheels; star cameras 1-of-2; magnetometer and gyro unit single | `aocs.yaml`; `02_aocs.md` §2.1 | Magnetometer (single, loss ends detumble and magnetic desaturation); gyro unit (single) |
| OBDH | OBC A/B (LEON3-FT, EDAC memory, RTEMS); dual CAN bus; mass memory | Cold pair, switched by ground command | `04_obdh.md` §2.1; `obdh.yaml` | No (redundant), but flight software and FDIR tables are software critical items (Chapter 14) |
| TCS | MLI, radiator, battery heater, OBC survival heater, thermostats | Heaters single | `tcs.yaml` | No |
| TTC | S-band transponder P/R; 2 S-band patches (burn-wire release); UHF beacon transmitter | Transponder cold pair; patch release single one-shot | `ttc.yaml`; `05_ttc.md` | Patch release (single one-shot event) |
| Payload | Multispectral imager (4 bands), FPA cooler | Single | `payload.yaml` | Imager (single; custom unit) |
| Propulsion | NPT30-I2-class iodine gridded-ion thruster: 0.378 kg solid iodine, reservoir heated to 80–110 °C, two neutralisers (replaced a 560 cm³ LMP-103S blowdown module on 4 December 2026) | Single; outside the mission-success chain | `prop.yaml` | Iodine (hazardous material); high voltage in the grids; no pressure vessel |

*[Source: `sim/configs/eosat1/` files as listed; analysis/ch01_pa_plan.py (1B)]*

The critical-item screen applied here uses four criteria, chosen for this project and recorded in the PA plan: (a) a single-string unit whose failure ends the mission-success function; (b) a one-shot event; (c) a unit that stores hazardous energy or contains hazardous material; (d) a custom or modified unit without flight heritage. ECSS-Q-ST-10-04C gives the formal process for identification and control [ECSS-Q-ST-10-04C]; the criteria above are the project's application of it, and Chapter 15 returns to the control plans.

The Chapter 3 diagram shows why the screen matters. Of its 18 blocks, 12 are single string. Those 12 account for 0.930 of the sum of the block unreliabilities at three years, and the six single-string critical-item candidates (magnetometer, gyro unit, payload imager, S-band patch release, battery, EPS control) account for 0.765 of it (analysis/ch01_pa_plan.py, 1B). The propulsion module and the battery are on the list for safety reasons independent of the reliability ranking. A team that puts its scrutiny on these items in procurement, inspection and test is spending its PA effort where the analysis says the mission will be lost.

### 1.5.3 The one-page outline

The PA plan outline follows the ten parts of the Annex A DRD. Each line states a commitment specific enough to be checked.

1. **Introduction.** Scope: EOSAT-1 space segment, protoflight model and avionics engineering model; ground support equipment covered only for electrical safety. Tailoring: ECSS-Q-ST-10C Rev.1 pre-tailored for a space segment element and tailored further in the project's applicability matrix.
2. **Applicable and reference documents.** The Q-branch standards of Table 1.1 at the issues in SOURCES.md; CubeSat Design Specification Rev. 14.1 [CDS-R14.1]; the launch provider's and dispenser operator's interface requirements (V2).
3. **PA management.** PA manager named, part time, reporting to the project manager with direct access to the faculty sponsor; PA status sheet monthly and at each review; self-audit before PDR and CDR; critical-item list per §1.5.2; NCR log in the issue tracker, review board chaired by PA (Chapter 15).
4. **Quality assurance.** Mandatory inspection points at board delivery, harness completion, each integration step and before each environmental test; logbook per flight unit; as-built configuration list including software versions and parameter tables; EIDP assembled continuously.
5. **Dependability.** Reliability requirement $R(3\,\mathrm{y}) \ge 0.80$ for the imaging and downlink functions [EXTENSION X1]; RBD at SRR and PDR, updated at CDR (Chapters 2–4); functional FMECA at PDR, hardware FMECA and HSIA at CDR (Chapter 5); fault tree for loss of command (Chapter 6); derating per ECSS-Q-ST-30-11C Rev.2 or EEE-INST-002 (Chapter 10); functional test time target (Chapter 7).
6. **Safety.** Hazard analysis at SRR, updated at PDR and CDR; battery, iodine (hazardous material) and thruster high-voltage hazards, with no pressure vessel since the change to the iodine thruster; inhibit design meeting CDS 2.3.7 and 2.3.8; safety data package to the launch provider by LRR (Chapter 8).
7. **EEE components.** Parts policy [EXTENSION X5]: EEE-INST-002 Level 2 or equivalent for OBC, PDM and battery protection; commercial parts with upscreening elsewhere; declared parts list from PDR; radiation assessment against the D3 environment (Chapters 9–11).
8. **Materials and processes.** Declared materials and processes lists from PDR; outgassing screening to CDS 2.1.7 (TML ≤ 1.0 %, CVCM ≤ 0.1 %); soldering and crimping to ECSS-Q-ST-70-61C and -26C by certified operators (Chapters 12, 13).
9. **Software PA.** Criticality categories [EXTENSION X6]; FDIR tables, safe-mode logic and event-action tables category B; parameter uploads controlled as software changes with simulator verification and a second signature (Chapter 14).
10. **Other.** Alerts: subscribe to supplier notices and review them at each PA status meeting; lessons-learned record kept for the next mission (Chapter 15).

*[Source: ECSS-Q-ST-10C-R1, Annex A (structure); EOSAT1_EXTENSIONS.md (X1, X5, X6); CDS-R14.1, §2.1.7, §2.3.7, §2.3.8]*

### 1.5.4 Checks on the outline

The example closes with checks in both directions. First, every part of the Annex A DRD has at least one commitment, and every commitment names the chapter where the method is taught, so a reviewer can trace each line to an output. Second, the deliverables of the outline are cross-checked against the review descriptions of D2 (Chapter 9): each PA output in Figure 1.2 appears at a review whose purpose needs it. The dependability analyses arrive at PDR, when the design can still change in response to them; the as-built declared lists and the EIDP arrive at AR, where the delivered configuration is accepted; and the safety data package is final at LRR, where the launch authority needs it.

The outline also exposes open points for the project, recorded in the PA plan as actions. The flight manual describes the OBC switchover in two ways: the redundancy table of `00_mission_overview.md` §4.3 gives "ground command or FDIR after 3 watchdog resets", while `04_obdh.md` §2.2 and the FDIR table of `08_fdir.md` (OBDH-02) have the OBC staying in its bootloader after three consecutive resets and awaiting ground intervention. The PA consequence, for the reliability model and for operations, is worked out in Chapter 3 (§3.4.3) as design-review finding D4-DR-02. And the manual's watchdog period of 10 s differs from the 30 s of `obdh.yaml`, a known configuration-versus-manual mismatch recorded in the series baseline and owned by S6 and S7 [EOSAT1_SERIES_BASELINE].

---

## Summary

- Product assurance is the set of activities that keep defects out of flight hardware and software and leave records that let others trust the product. Space makes it necessary because defects that reach orbit can rarely be repaired, and the open record shows that small spacecraft fail mostly early.
- The ECSS-Q branch covers PA management (Q-10), quality assurance (Q-20), dependability (Q-30), safety (Q-40), EEE components (Q-60), materials and processes (Q-70) and software PA (Q-80). ECSS-Q-ST-10C Rev.1 ties them together through the PA plan, the PA manager and the critical-item and nonconformance systems.
- The PA manager reports to the project manager and has direct access to higher management; reviews and audits are done by people not involved in the work. On a small team the people overlap, but the rules (no self-inspection, four-eye release, PA-owned NCR log, written escalation route) keep the roles apart.
- PA delivers something at every review, with the dependability analyses due at PDR so that they can still change the design, and the safety data package final at LRR.
- Hitomi was lost through gaps in requirements, FDIR design, parameter control, anomaly reporting and review practice, every one of them a PA activity.
- EOSAT-1's PA plan outline follows the ten-part DRD of ECSS-Q-ST-10C Rev.1 Annex A; its critical-item screen picks out six single-string items that carry 0.765 of the summed block unreliability, and adds the propulsion module (and the battery a second time) for safety.

## Problems

**1.1** Assign each of the following activities to the ECSS-Q discipline (Q-10, Q-20, Q-30, Q-40, Q-60, Q-70, Q-80) whose standard governs it: (a) outgassing screening of a potting compound; (b) witnessing a vibration test; (c) a fault tree for inadvertent deployment; (d) derating a ceramic capacitor; (e) the critical-item list; (f) categorising the FDIR software; (g) total ionising dose testing of a regulator; (h) a hazard report for the battery; (i) a reliability block diagram; (j) chairing the nonconformance review board; (k) crimp pull testing; (l) a qualification status list; (m) a lot acceptance test of a microcontroller; (n) procurement inspection of a harness; (o) an availability analysis of the ground station network.

**1.2** A five-person team has a project manager, a system engineer and three engineers, one of whom must act as both AIT lead and PA manager. State the conflict of interest, and write three controls in the PA plan that keep inspection independent. How many people must be qualified as inspectors for every mandatory inspection point to have an inspector who did not do the work, if each engineer does the work at one third of the points?

**1.3** For Hitomi, list which PA activity in Chapters 5, 14 and 15 of this book would have caught each of the four mechanisms described in the JAXA report (§1.1.2). Using the report's dates, how many days did the erroneous thruster parameters sit in on-board memory before the loss, and what fraction of its limit was the wheel momentum at safe-hold entry?

**1.4** Write the PA section of a CubeSat mission proposal in at most 400 words, for a 3U spacecraft with a two-year design life, a commercial camera and no propulsion.

**1.5** Using Figure 1.2, count the PA deliverables due at each review for EOSAT-1, and say which review carries the most. Map each of the open PA items of §1.5.4 to the review that must close it, and justify the choice.

**1.6** Compare the scope of ECSS-Q-ST-10C Rev.1 and NASA-STD-8739.10 for the following question: "May the OBC use a commercial microcontroller, and what evidence is needed?" Say which document answers it, which only points elsewhere, and where the answer lives.

**1.7** In the Chapter 3 block diagram, 12 of the 18 blocks are single string. Using the block unreliabilities of Table 3.4, compute the share of the summed block unreliability carried by the single-string blocks and by the six critical-item candidates of §1.5.2. If the magnetometer were duplicated as a cold pair (Chapter 3, §3.8.4), which block would then head the list?

**1.8** EOSAT-1's PA status sheet must report the items listed in ECSS-Q-ST-10C Rev.1 §5.2.2. Draft the sheet as a table with one row per item, and fill it in for the state of the project at PDR.

### Answers

**1.1** (a) Q-70; (b) Q-20; (c) Q-40 (fault tree per ECSS-Q-ST-40-12C, used for safety); (d) Q-30 (ECSS-Q-ST-30-11C); (e) Q-10; (f) Q-80; (g) Q-60 (ECSS-Q-ST-60-15C); (h) Q-40; (i) Q-30; (j) Q-10 (ECSS-Q-ST-10-09C); (k) Q-70; (l) Q-10 (Annex B DRD); (m) Q-60; (n) Q-20; (o) Q-30 (ECSS-Q-ST-30-09C).

**1.2** The person who would sign the AIT inspection points also did, or directed, the AIT work. Controls: the system engineer and one other engineer are named inspectors for AIT points; the PA manager's own work is audited by the project manager before CDR and AR; the faculty sponsor is the escalation route. With each of three engineers working at one third of the points, every point has two engineers who did not do the work, so at least two qualified inspectors are needed; three are needed if the AIT lead is excluded from inspection altogether and the project wants a backup for absence.

**1.3** Mechanism 1 (attitude estimate): FMECA and HSIA of the attitude chain (Chapter 5). Mechanism 2 (no sun-based safe-hold trigger, unloading failure): FMECA detection column and FDIR verification by fault tree (Chapters 5, 6). Mechanism 3 (thruster parameters): software PA and parameter upload control (Chapter 14). Unreported star tracker events and review practice: the nonconformance and alert system (Chapter 15). The parameters were in memory for 27 days (28 February to 26 March 2016), and the momentum was 112/120 = 0.933 of its limit.

**1.4** Open answer. A good answer names the PA manager and reporting line, the standards and their tailoring, the parts policy, the reliability requirement and the analyses, the safety approach for the launch provider, and the records delivered at acceptance.

**1.5** SRR 6, PDR 8, CDR 9, QR 6, AR 7, LRR 3; CDR carries the most. The OBC switchover inconsistency must be closed by CDR, because the FDIR design and the reliability model are baselined there. The watchdog-period mismatch must also be closed by CDR (configuration baseline), and verified at QR.

**1.6** ECSS-Q-ST-10C Rev.1 requires an EEE parts programme and points to ECSS-Q-ST-60C and -60-13C for the rules; it does not itself answer the question. NASA-STD-8739.10 sets agency parts assurance requirements and refers to centre documents such as EEE-INST-002 for levels and screening. The answer (commercial part allowed for this mission class, with upscreening, lot data and radiation evidence) lives in ECSS-Q-ST-60-13C Rev.2 or EEE-INST-002, as applied in Chapter 9.

**1.7** Single-string share 0.1712/0.1841 = 0.930; six candidates 0.1408/0.1841 = 0.765. With the magnetometer duplicated, the gyro unit and the payload imager head the list at 0.0260 each.

**1.8** Open answer; the rows are PA task progress, PA reviews, audits and mandatory inspection points, waivers, nonconformances, critical items, qualification status, EEE parts, materials and processes, and alerts.

## References

- [CDS-R14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, February 2022.
- [ECSS-L2-Q30-2023] ECSS, *ECSS Standardization Level 2 — Q30 Dependability* (training slides), September 2023.
- [ECSS-M-ST-80C] ECSS, *Space project management — Risk management*, ECSS-M-ST-80C, 31 July 2008.
- [ECSS-Q-ST-10C-R1] ECSS, *Space product assurance — Product assurance management*, ECSS-Q-ST-10C Rev.1, 15 March 2016.
- [ECSS-Q-ST-10-04C] ECSS, *Space product assurance — Critical-item control*, ECSS-Q-ST-10-04C, 31 July 2008.
- [ECSS-Q-ST-20C-R2] ECSS, *Space product assurance — Quality assurance*, ECSS-Q-ST-20C Rev.2, 1 February 2018.
- [ECSS-Q-ST-30C-R1] ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017.
- [ECSS-Q-ST-40C-R1] ECSS, *Space product assurance — Safety*, ECSS-Q-ST-40C Rev.1, 15 February 2017.
- [ECSS-Q-ST-60C-R4] ECSS, *Space product assurance — EEE components*, ECSS-Q-ST-60C Rev.4, 30 April 2025.
- [ECSS-Q-ST-70C-R2] ECSS, *Space product assurance — Materials, mechanical parts and processes*, ECSS-Q-ST-70C Rev.2, 15 October 2019.
- [ECSS-Q-ST-80C-R2] ECSS, *Space product assurance — Software product assurance*, ECSS-Q-ST-80C Rev.2, 30 April 2025.
- [EEE-INST-002] NASA GSFC, *EEE-INST-002: Instructions for EEE Parts Selection, Screening, Qualification, and Derating*, NASA/TP-2003-212242, 2003, Addendum 1, 2008.
- [EOSAT1_SERIES_BASELINE] Editor's register, *EOSAT-1 series baseline*, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026.
- [JACKLIN-2019] Jacklin, S. A., *Small-Satellite Mission Failure Rates*, NASA/TM-2018-220034, March 2019.
- [JAXA-HITOMI-2016] JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, 24 May 2016.
- [KAMINSKIY-GSFC-2015] Kaminskiy, M., *CubeSat Data Analysis*, NASA GSFC Code 371, November 2015.
- Further NASA documents in Table 1.2: NASA-STD-8739.10, MSFC-STD-3012A, MIL-HDBK-978B, NASA-STD-8739.4A, NASA-STD-8739.1, MIL-STD-1580, SSRI-KB (full citations in SOURCES.md).
