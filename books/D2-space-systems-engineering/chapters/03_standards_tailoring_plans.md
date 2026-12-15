# Chapter 3 — Standards, Tailoring and the Project's Plans

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 3 (ECSS hierarchy, document types, tailoring and the EARM, NASA standards, CDS Rev 14) and Chapter 8 (Table 8.4 margin policy). ECSS Standards Trees (March 2025); ECSS-E-ST-10C Rev.1, clause 7 and Annexes A and D; ECSS-Q-ST-10C Rev.1, clause 5.1 and Annex A; NPR 7123.1D, Chapter 6 and Appendix H; NASA Systems Engineering Handbook, Appendix J.

*EOSAT-1, Monday 15 July 2024: preliminary design review.* Among the documents the board signs off today are three that contain no engineering at all, in the sense of numbers about the spacecraft. One is a list of about thirty standards with a column headed "applicability" and a column of reasons. One is a table of the seventeen NASA common technical processes, each marked fully compliant or tailored. The third is the project plan, whose systems engineering chapter says which margins the project will hold at each phase, which models it will build, which documents it will produce at each review and who signs what. ECSS-M-ST-10C lists among the PDR objectives the release of the final management, engineering and product assurance plans [ECSS-M-ST-10]. From today these plans bind the team as firmly as the requirements bind the design.

This chapter describes the standards a space project works under and how a project chooses which of their requirements apply to it. It explains the ECSS and NASA mechanisms for recording that choice, the applicability matrix and the compliance matrix; the plans that turn the choice into commitments, above all the system engineering plan and the product assurance plan; and the three roles, project manager, system engineer and product assurance manager, whose separation the plans rely on. It ends with EOSAT-1's tailored standard set, its NASA-equivalent compliance matrix and the structure of its system engineering plan, and with a design-review finding that a single line of that plan, the ΔV margin rule, decides whether the propulsion budget closes.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the ECSS branches and disciplines, the document types and the DRD system, and NASA's structure of directives, standards and handbooks.
2. Tailor a standard set for a mission using an applicability matrix (ECSS) and the NPR 7123.1D Appendix H compliance matrix (NASA), and justify each entry.
3. Draft the structure of a system engineering plan and a product assurance plan, and explain how they bind the team.
4. Explain the roles of project manager, system engineer and product assurance manager, and why the product assurance function needs its own access to higher management.

---

## 3.1 The standards a space project lives under

### 3.1.1 ECSS branches and current issues

The European Cooperation for Space Standardization publishes its standards in branches, each divided into disciplines. The March 2025 edition of the ECSS Standards Trees shows, under the system description (ECSS-S-ST-00) and the glossary of terms (ECSS-S-ST-00-01), five branches [ECSS-TREES]:

- **space project management (M)**: project planning and implementation (M-10), configuration and information management (M-40), cost and schedule management (M-60), risk management (M-80);
- **space product assurance (Q)**: product assurance management (Q-10), quality assurance (Q-20), dependability (Q-30), safety (Q-40), EEE components (Q-60), materials, mechanical parts and processes (Q-70), software product assurance (Q-80);
- **space engineering (E)**: system engineering (E-10), electrical and optical (E-20), mechanical (E-30), software (E-40), communications (E-50), control (E-60), ground systems and operations (E-70) and security (E-80);
- **space sustainability (U)**: space debris (U-10), planetary protection (U-20) and space situational awareness (U-30);
- **industrialisation, production and maintenance (I)**: industrialisation (I-10), manufacturing (I-20) and maintenance, repair and overhaul (I-30).

*[Source: ECSS Standards Trees, March 2025]*

D1 §3.2.2 described four branches; the industrialisation branch is the fifth, recent and so far thin, with one published standard on integrated production support. For a spacecraft project the M, Q, E and U branches carry nearly all the obligations.

Within each discipline the Trees list published standards (ST), handbooks (HB), technical memoranda (TM) and adoption notices (AS), with a marker on documents under revision. Adoption notices bring an international standard into the ECSS system: ECSS-E-AS-11C adopts ISO 16290 on technology readiness levels, and ECSS-U-AS-10C Rev.1 adopts ISO 24113 on space debris mitigation requirements [ECSS-TREES]. The issue of a standard matters, because requirements change between issues. In the March 2025 Trees, for example, the system engineering discipline holds ECSS-E-ST-10C Rev.1, the verification standard ECSS-E-ST-10-02C Rev.1, the testing standard ECSS-E-ST-10-03C Rev.1, the space environment standard ECSS-E-ST-10-04C Rev.1 and the interface management standard ECSS-E-ST-10-24C Rev.1; product assurance management is ECSS-Q-ST-10C Rev.1; dependability ECSS-Q-ST-30C Rev.1 and safety ECSS-Q-ST-40C Rev.1 [ECSS-TREES]. A project's list of applicable documents names each standard with its issue and freezes that issue for the contract; later issues are adopted only by a change.

*[Source: ECSS Standards Trees, March 2025, management, engineering, product assurance and sustainability sheets]*

The ECSS system has one more feature that a newcomer meets immediately: the **document requirements definition** (DRD). A requirement such as "the system engineering function shall establish and maintain the requirements traceability matrix in conformance with Annex N" calls a DRD, an annex of the standard that specifies the purpose, scope and content of the document to be delivered. ECSS-E-ST-10C Rev.1 alone defines DRDs for the mission description document, the system concept report, the system engineering plan, the technology plan and technology matrix, the design definition file, the function tree, the technical budget, the specification tree, the design justification file, the trade-off report, the RTM, the requirements justification file and the product user manual [ECSS-E-ST-10]. Its informative Annex A then tabulates which of these documents are expected at which review. The DRD system is what makes ECSS prescriptive about documents; it is also what makes a tailored document set possible, because each DRD can be mapped onto a project document of the team's choosing (§3.5).

*[Source: ECSS-E-ST-10C Rev.1, Annexes A to P]*

### 3.1.2 NASA directives, standards and handbooks

NASA's structure has three layers. **Directives**, the NASA Policy Directives (NPD) and NASA Procedural Requirements (NPR), carry binding requirements; for a flight project the two that matter most here are NPR 7120.5F on program and project management and NPR 7123.1D on systems engineering processes and requirements [NPR-7120] [NPR-7123]. **Standards**, such as NASA technical standards and centre standards like GSFC-STD-1000 (Goddard's rules for the design, development, verification and operation of flight systems) [GSFC-1000], carry technical requirements a project invokes. **Handbooks**, such as the NASA Systems Engineering Handbook [NASA-SEH] and the NASA Systems Modeling Handbook NASA-HDBK-1009A [NASA-HDBK-1009], give guidance without adding requirements. NPR 7123.1D states the point explicitly for the SEH: the practices documented in the handbook are best practices for the 17 processes and are not additional requirements [NPR-7123]. Its Appendix I lists the NASA and endorsed external standards that apply to systems engineering.

*[Source: NPR 7123.1D, §3.1.4 and Appendix I]*

Each requirement of NPR 7123.1D carries an identifier in square brackets, SE-01 upward. SE-07 to SE-23 are the 17 process requirements, one for each common technical process, each requiring the project manager to identify and implement an approved process "as tailored and customized" for the product layer [NPR-7123]. Other identifiers cover the SEMP, the life-cycle review products, technical performance measures and their reporting. Because every requirement has an identifier, compliance can be recorded line by line, which is what Appendix H does (§3.2.2).

*[Source: NPR 7123.1D, §3.2 and Appendix H]*

### 3.1.3 ISO standards for small spacecraft

Three ISO standards address small spacecraft directly, and a CubeSat project should obtain them even though none is free to read. ISO 17981:2024 covers the CubeSat interface: unit-to-unit interfaces in a stacked and a backplane style, the platform-to-payload interface, and the content of a unit data sheet [ISO-17981]. ISO 11892:2024 gives the format of an interface control document between a unit and the spacecraft [ISO-11892]. ISO 19683, in a second edition of 2026, covers design qualification and acceptance tests of small spacecraft and units [ISO-19683]. This book has read only the public previews of the three; it cites them for their scope, uses the common pins of ISO 17981 in Chapter 5, and draws no other content from them. They do not appear in Table 3.1, which lists what EOSAT-1's project invoked.

*[Source: public previews and catalogue pages of ISO 17981:2024, ISO 11892:2024 and ISO 19683:2026; full texts not read]*

---

## 3.2 Tailoring

### 3.2.1 Applicability matrices and the EARM

D1 §3.2.4 introduced tailoring as ECSS-S-ST-00C describes it: a process that runs from the project's characteristics and risks to the selection of applicable standards and requirements, recorded in an ECSS applicable requirements matrix (EARM) that gives, for every requirement of each partially applicable standard, the status applicable, applicable with modification or not applicable. This section adds two things the standards provide to make that work tractable.

The first is **pre-tailoring by product type**. ECSS-E-ST-10C Rev.1 clause 7 contains a matrix that states, for every requirement of the standard, its applicability to nine space product types: space system; space segment element and subsystem; space segment equipment; launch segment element and subsystem; launch segment equipment; ground segment element and subsystem; ground segment equipment; ground support equipment; and software [ECSS-E-ST-10]. The entries are coded: X applicable; – not applicable; // applicability not definable in advance and to be set during tailoring; >> applicable to a lower product type, with tailoring the responsibility of that type's customer; and X# or //# with a numbered comment. The comments limit applicability; they never modify a requirement. The standard marks the software and ground columns as not applicable throughout, on the grounds that ECSS-E-ST-70, ECSS-E-ST-40 and ECSS-Q-ST-80 are sufficient for those products [ECSS-E-ST-10]. Many requirements carry the comment that their applicability below element level should be tailored at each level depending on product heritage, engineering complexity and industrialisation context. ECSS-Q-ST-10C Rev.1 has a matrix of the same kind for product assurance [ECSS-Q-ST-10].

*[Source: ECSS-E-ST-10C Rev.1, clause 7, Tables 7-1 and 7-2; ECSS-Q-ST-10C Rev.1, pre-tailoring table]*

For a CubeSat the pre-tailoring matrix answers half the tailoring question at once. A 6U spacecraft is a space segment element; its units are equipment. Requirements marked X for an element apply to the spacecraft; those marked // must be decided; those marked >> are the unit suppliers' business. For catalogue units bought with flight heritage, that last category is large.

The second is the **applicability matrix at the level of whole standards**, the summary the project's list of applicable documents carries. For each standard it gives one of three statuses and a reason. "Applicable" (A) means every requirement applies as written. "Applicable with modification" (M) means some requirements are modified or not applicable, and the EARM row for that standard records which. "Not applicable" (N) means the standard is not invoked, and the reason must say how its concern is covered instead. Worked example 3A builds EOSAT-1's matrix.

### 3.2.2 The NASA Appendix H compliance matrix

NPR 7123.1D provides its compliance matrix as Appendix H. The matrix lists each requirement's identifier, its paragraph, its statement and its rationale, followed by a "Comply?" column and a "Justification" column. The project enters FC for fully compliant, T for tailored or NA for not applicable, and the justification documents the rationale for tailoring, how the requirement will be tailored, or why it does not apply [NPR-7123]. The completed matrix is attached to the SEMP when the SEMP goes for approval. Projects may substitute a matrix against their centre's implementation of the NPR.

*[Source: NPR 7123.1D, Appendix H, §H.1]*

NPR 7123.1D distinguishes tailoring from customisation. A requirement that is not met as written is tailored, and that needs approval through the compliance matrix or a waiver. A life-cycle review that is held but combined with another review, or resequenced, counts as customisation; it needs no waiver, but the approach should be documented in the SEMP or the review plan [NPR-7123]. Appendix G adds that tailoring and customising the review entrance and success criteria are expected, and that a decision *not* to tailor should itself be justified to the technical authority. For small projects, the SEMP material may be incorporated in the project plan if the technical authority approves [NPR-7123]. Each of these provisions is used in EOSAT-1's tailoring.

*[Source: NPR 7123.1D, §5.2.2.2, §6.2 and Appendix G.1.2]*

### 3.2.3 Tailoring by mission class and risk

Standards are written for the general case, which for ECSS means large missions with long customer–supplier chains. Tailoring scales them to a project's size, its acceptance of risk and its other obligations. Four drivers determine where a CubeSat project lands.

The **consequence of failure** sets how much verification and assurance are worth buying. A 6U technology or science mission with a three-year design life and a few million dollars of cost can accept single-string units that a flagship mission could not. NPR 7120.5F expresses this in its expected maturity at CDR: risk commensurate with the project's payload classification [NPR-7120].

The **depth of the supply chain** sets how much of each standard falls on the project and how much on its suppliers. Catalogue units with flight heritage arrive with their own qualification evidence; the pre-tailoring marker >> passes their requirements to the unit level, and the project's work becomes reviewing that evidence.

**External obligations** cannot be tailored away. The launch provider's interface requirements, the CubeSat Design Specification [CDS-14.1], the frequency licence and the debris mitigation rules apply whatever the project decides about ECSS. In EOSAT-1's matrix, the debris adoption notice and the CDS are both applicable as written.

The **size of the team** sets how many separate documents and boards it can run. A seven-person student team cannot staff a configuration control board, a material review board and a separate verification team; it can run one board that changes its chair and membership with the question (§3.4), and keep its documents as generated views of a single repository.

These drivers lead to a pattern that recurs in the EOSAT-1 matrix: management and engineering processes are kept, with the number of documents reduced; product assurance at parts level is replaced by product assurance at unit level; and external obligations stay untouched.

---

## 3.3 The plans that bind the team

### 3.3.1 The system engineering plan (ECSS-E-ST-10C Annex D) and the SEMP

The system engineering plan (SEP) defines the approach, methods, procedures, resources and organisation that coordinate the technical activities needed to specify, design, verify, operate and maintain the system. It covers the whole lifecycle within the business agreement, is established for each item of the product tree, and is part of the project management plan [ECSS-E-ST-10]. The DRD notes that its emphasis should follow the phase: more on risk and new technology in Phases 0 to B, more on verification and validation in Phases C and D. ECSS-E-ST-10C Table A-1 expects the SEP at every review from MDR to AR.

*[Source: ECSS-E-ST-10C Rev.1, Annex D, §D.1.2; Table A-1]*

The DRD's expected content, condensed, is:

1. Introduction, and the applicable documents: the business agreement, the project management plan, the product assurance plan, the configuration management plan, the production plan, the mission operations plan and the integrated logistics support plan.
2. Project overview: objectives and constraints (including the critical issues identified at the start of the phase, the applicable national and international regulations, and the capacity for verification and validation by test, analysis or simulation); the product evolution logic; the phases, reviews and planning, with milestone dates and the critical path; the procurement approach; the initial critical issues.
3. System design approach: the inputs (business agreement, outputs of earlier phases, related plans, external and internal facilities), the coordinate system document and the system of units; the outputs, with the strategy, design activities, engineering activities per technical event, **the model philosophy** and **the margin policy according to project phase, product category and maturity level**; the methods (concurrent engineering, iteration cycles), the interrelation of disciplines, the interaction with customer and suppliers, control activities and the assessment of COTS use; the team's responsibilities and organisation; coordination.
4. Implementation: the systems engineering process tailored to the project, with each task's inputs, outputs and actors; the integration of the engineering disciplines (mechanical, electrical, software, communications, control, environment, production, operations, logistics, human factors); the work packages in the WBS.
5. Related plans: programmatic, verification, engineering discipline and operations plans, annexed or referenced, with the constraints they place on systems engineering.
6. Methods, tools and models, including those used for traceability and for demonstrating verification.

*[Source: ECSS-E-ST-10C Rev.1, Annex D, §D.2.1]*

Item 3 matters most for the rest of this book. ECSS-E-ST-10C §5.4.1.2 requires the system engineering function to define and apply the margin policy agreed between customer and supplier, as defined in the SEP; the standard itself prescribes no margin numbers [ECSS-E-ST-10]. The SEP is therefore where a project's margin numbers become binding, and two projects that both "comply with ECSS" can hold very different margins. Worked example 3C and finding D2-DR-02 show what that means for EOSAT-1.

*[Source: ECSS-E-ST-10C Rev.1, §5.4.1.2]*

The NASA counterpart is the systems engineering management plan (SEMP). NPR 7123.1D requires it, baselined at SRR for projects, and points to the annotated outline in Appendix J of the SEH [NPR-7123]. That outline asks, among much else, for the technical performance measures derived from the measures of effectiveness and performance, including the minimum set NPR 7123.1D requires: mass margins for hardware projects, power margins for powered projects and review trends, meaning the closure of review actions [NASA-SEH]. NASA-HDBK-1009A adds that a project using system models should write a modelling plan as a subset of the SEMP, listing the products the models support, modelling resources, roles, tools, conventions, model accessibility and model management [NASA-HDBK-1009]; Chapter 4 picks this up.

*[Source: NPR 7123.1D §6.2 and §5.2.2.2; NASA SEH Rev 2, Appendix J §7.4; NASA-HDBK-1009A §5]*

### 3.3.2 The product assurance plan (ECSS-Q-ST-10C Annex A)

The product assurance plan (PAP) sets out how the supplier will meet the project's product assurance requirements. Its DRD in ECSS-Q-ST-10C Rev.1 Annex A has ten parts: introduction; applicable and reference documents; product assurance management; quality assurance; dependability; safety; EEE components; materials and processes; software product assurance; and other PA requirements not covered in the earlier parts [ECSS-Q-ST-10]. Each technical part corresponds to a Q-branch discipline, and each is tailored by the same applicability matrix as the standards it implements. For EOSAT-1 the EEE components part is short: the matrix applies ECSS-Q-ST-60C with modification, and the part states the tailoring that D4, *Product Assurance and Reliability*, develops: a Level 2 parts policy with derating for the on-board computer, the power distribution module and the battery protection, a lower level with upscreening elsewhere, and an evaluation dossier with unit acceptance data for each bought unit.

*[Source: ECSS-Q-ST-10C Rev.1, Annex A, §A.2.1]*

The PA plan's first part fixes the organisation. ECSS-Q-ST-10C requires the supplier to assign a project PA manager who reports to the project manager and has unimpeded access to higher management; who, whatever other responsibilities they hold, has the organisational authority to establish and implement the PA programme; and who is the project's focal point for product assurance [ECSS-Q-ST-10]. The PA manager interfaces with project management, with risk and configuration management, with the customer and with lower-tier suppliers on all product assurance matters.

*[Source: ECSS-Q-ST-10C Rev.1, §5.1.1.1 and the clauses that follow it]*

### 3.3.3 Configuration, risk, verification and cost and schedule plans

The SEP references the other plans; this book gives each its own chapter. The **configuration management plan** (ECSS-M-ST-40; Chapter 6) defines configuration items, baselines, change control and status accounting; for EOSAT-1 it describes Git tags as baselines and merge requests as change requests. The **risk management plan** (ECSS-M-ST-80; Chapter 10) sets the policy, scoring scales and acceptance authority. The **verification plan** (ECSS-E-ST-10-02, released at PDR with the model philosophy; Chapter 13) defines verification levels, stages, methods and models. The **AIT plan** (ECSS-E-ST-10-03), expected from PDR, sequences assembly, integration and test. The **space debris mitigation plan** (ECSS-U-AS-10) runs from MDR to MCR. The **cost and schedule** documents (ECSS-M-ST-60; Chapter 11) fix the baseline master schedule and the cost at completion in Phase B.

*[Source: ECSS-M-ST-10C §4.4.3.4; ECSS-E-ST-10C Rev.1 Table A-1 and Annex D]*

Small projects are tempted to merge all of these into one plan, and for a team of a dozen people that is usually right, provided the merged plan keeps each plan's content identifiable so that a reviewer can find the configuration rules or the risk scales. NPR 7123.1D's allowance for putting SEMP material into the project plan of a small project rests on the same logic [NPR-7123].

---

## 3.4 Roles: project manager, system engineer, PA manager

Three roles lead a space project, and the plans of §3.3 divide the authority between them (Figure 3.2).

The **project manager** owns cost, schedule, contracts and the project's decisions, and chairs the configuration control board, because a change to the baseline is a change to what the customer is paying for.

The **system engineer** owns the technical baseline: the requirements and their allocation, the interfaces, the budgets and their margins, the design definition and justification, and the verification programme. ECSS-E-ST-10C addresses its requirements to the "system engineering function", which a team can share; one named person still has to be accountable for the coherence of the whole.

The **product assurance manager** owns the assurance that the product is built and verified as specified: quality, nonconformance control, parts and materials, safety and dependability. The PA manager chairs the material review board that dispositions nonconformances (ECSS-Q-ST-10-09; Chapter 6).

![Figure 3.2](figures/out/fig_d2_03_2_org.png)

**Figure 3.2** — The project manager, system engineer and product assurance manager in the EOSAT-1 organisation. The PA manager reports to the project manager and has unimpeded access to higher management (ECSS-Q-ST-10C §5.1.1.1b). The boards each role chairs or sits on are listed in the centre; the review board is independent of all three.

*[Source: ECSS-Q-ST-10C Rev.1 §5.1.1.1; ECSS-M-ST-10C; ECSS-E-ST-10C Rev.1 Annex D §D.2.1<4.3>]*

The separation exists because the three roles answer different questions, and the answers conflict exactly when a project is under pressure. A nonconformance found two weeks before shipment can be accepted "use as is", repaired, or scrapped. The project manager's schedule favours the first; the PA manager's job is to say whether the evidence supports it; the system engineer's job is to say what the nonconformance does to the margins and requirements. ECSS keeps the PA manager in the project manager's reporting line and gives the PA manager a route around it, unimpeded access to higher management, for the case where the project manager overrules a quality finding the PA manager believes is unsafe [ECSS-Q-ST-10]. The Columbia Accident Investigation Board's discussion of organisational causes, in which schedule pressure and reliance on past success shaped how technical concerns were heard, is the reference case for what happens when such routes do not work [CAIB]; Chapter 10 returns to it.

In a small team the roles are still needed even when there are fewer people than roles. A common and workable arrangement in university projects puts the project manager and system engineer roles on two students and the PA role on a faculty member or an engineer outside the student team, who has standing with the department and no stake in the schedule. The combination to avoid is PA held by the person who also holds the schedule. Problem 3.4 asks for the case for and against in a seven-person team.

---

## 3.5 EOSAT-1's tailored standard set and SEP

### 3.5.1 The applicability matrix

> **Worked example 3A. EOSAT-1 applicability matrix**
>
> *Inputs.* The ECSS Standards Trees (March 2025) for the current issues; the pre-tailoring matrices of ECSS-E-ST-10C Rev.1 and ECSS-Q-ST-10C Rev.1 for a space segment element; EOSAT-1's characteristics: a 6U spacecraft, 12.378 kg wet, 3-year design life (eps.yaml), protoflight model philosophy (series baseline), mostly catalogue units with flight heritage, two custom or modified units (imager, iodine thruster), no pressure vessel since the change to solid iodine (ECR-006, Chapter 6), a university-scale team, a rideshare launch with its own interface requirements.
>
> *Method.* For each standard, assign A, M or N and write the reason, using the four drivers of §3.2.3. Count the statuses with `analysis/ch03_tailoring.py`.
>
> *Result.* Table 3.1: 32 entries, 9 applicable as written, 23 applicable with modification, none not applicable.

**Table 3.1** — EOSAT-1 applicability matrix (A applicable, M applicable with modification, N not applicable). Issues as listed in the ECSS Trees of March 2025; where the Trees show a revision in progress, the issue is fixed in the project's list of applicable documents.

| Branch | Standard | Title | Status | Rationale |
|---|---|---|---|---|
| M | ECSS-M-ST-10C Rev.1 | Project planning and implementation | M | All phases and reviews kept; management, SE and PA plans merged into one project plan with three chapters |
| M | ECSS-M-ST-10-01C | Organization and conduct of reviews | M | RID process and independent board kept; data packs generated from Git; one-day collocation |
| M | ECSS-M-ST-40C Rev.1 | Configuration and information management | M | Git tags as baselines, merge requests as change requests; CCB = SE + PA + PM |
| M | ECSS-M-ST-60C | Cost and schedule management | M | Master schedule and EVM at WBS level 2, monthly |
| M | ECSS-M-ST-80C | Risk management | A | 5 × 5 register with owners and triggers as written |
| E | ECSS-E-ST-10C Rev.1 | System engineering general requirements | M | DRDs merged (DDF and DJF one file per review; RJF inside the requirement YAML); margin policy per SEP |
| E | ECSS-E-ST-10-02C Rev.1 | Verification | M | Protoflight philosophy; VCD generated from the requirement set; verification by analysis in CI |
| E | ECSS-E-ST-10-03C Rev.1 | Testing | M | Protoflight levels and durations of the launch service agreement where they differ |
| E | ECSS-E-ST-10-04C Rev.1 | Space environment | A | Environment models as written (owner D3) |
| E | ECSS-E-ST-10-06C | Technical requirements specification | A | Clause 8 enforced by the quality checker (Chapter 2) |
| E | ECSS-E-ST-10-09C | Reference coordinate system | A | Body and orbit frames of geometry.yaml |
| E | ECSS-E-ST-10-24C Rev.1 | Interface management | M | IRD and ICD combined per interface; IDD replaced by the as-built configuration files |
| E | ECSS-E-AS-11C | Technology readiness levels (ISO 16290) | A | TRL assessment of every unit at SRR, PDR, CDR |
| E | ECSS-E-ST-20C Rev.2 | Electrical and electronic | M | Bus, grounding and EMC clauses; EMC tested at spacecraft level only |
| E | ECSS-E-ST-31C | Thermal control | M | Model correlation against the protoflight thermal-vacuum test only |
| E | ECSS-E-ST-32C Rev.1 | Structural general requirements | M | Factors of safety and model checks applied; no structural qualification model |
| E | ECSS-E-ST-35C Rev.1 | Propulsion general requirements | M | Applied to the procured thruster through supplier data; the pressure-vessel clauses fell away with ECR-006 (solid iodine, no pressure vessel) |
| E | ECSS-E-ST-40C | Software | M | Criticality category assessed; software reviews merged with system reviews |
| E | ECSS-E-ST-50C Rev.2 | Communications | A | S-band link and protocol choices recorded as written |
| E | ECSS-E-ST-60-30C | Satellite AOCS requirements | M | Performance and stability clauses applied to a catalogue AOCS suite |
| E | ECSS-E-ST-70C | Ground systems and operations | M | Operations preparation and ORR kept; simulator as operations validation facility |
| E | ECSS-E-ST-70-41C | Telemetry and telecommand packet utilization | A | EOSAT-1 flies PUS services; mission tailoring of subtypes in the TM/TC database |
| Q | ECSS-Q-ST-10C Rev.1 | Product assurance management | M | PA plan as a chapter of the project plan; PA manager not on the schedule line |
| Q | ECSS-Q-ST-10-09C Rev.1 | Nonconformance control system | M | Single-level MRB (PA, SE, supplier); NCR log in the issue tracker |
| Q | ECSS-Q-ST-20C Rev.2 | Quality assurance | M | Inspection points at integration only |
| Q | ECSS-Q-ST-30C Rev.1 | Dependability | M | System-level FMECA; derating (ECSS-Q-ST-30-11C) kept for the OBC, PDM and battery protection, by family sampling elsewhere (D4) |
| Q | ECSS-Q-ST-40C Rev.1 | Safety | M | Hazard analysis for the battery and the iodine thruster (hazardous material, heater, high voltage) |
| Q | ECSS-Q-ST-60C Rev.4 | EEE components | M | EEE-INST-002 Level 2 for the OBC, PDM and battery protection, Level 3 with upscreening elsewhere (D4); bought units covered by an evaluation dossier, unit acceptance data and a radiation review |
| Q | ECSS-Q-ST-70C Rev.2 | Materials, mechanical parts and processes | M | Declared materials list and outgassing screening only |
| Q | ECSS-Q-ST-80C | Software product assurance | M | Merged with the software development plan |
| U | ECSS-U-AS-10C Rev.1 | Space debris mitigation (ISO 24113) | A | Disposal within 5 years and passivation; drives MR-004 |
| — | CDS Rev 14.1 | CubeSat Design Specification | A | Launch interface; mass line exceeded and handled by deviation (X-02) |

*[Source: analysis/ch03_tailoring.py; ECSS Standards Trees March 2025; ECSS-E-ST-10C Rev.1 clause 7; ECSS-Q-ST-10C Rev.1]*

> *Sanity check.* The counts by branch, from the script, are M branch 1 A and 4 M; E branch 6 A and 11 M; Q branch 8 M; U branch 1 A; launch interface 1 A; total 9 + 23 = 32.
>
> *Reading.* No standard is declared not applicable. The EEE components entry is the modification with the largest residual risk. An earlier issue of this matrix set it to N on the ground that catalogue units arrive as tested assemblies; the tailoring now follows D4, which applies a Level 2 parts policy and keeps derating on the three units the project designs or modifies at part level (OBC, PDM, battery protection), and covers bought units by a dossier, acceptance data and a radiation review owned by D3 and D4. Every A in the engineering branch is a standard whose requirements a CubeSat meets naturally (requirement writing, coordinate systems, TRL, PUS). Every M has a one-line description of the modification, which the EARM expands to the requirement level. Two entries matter for the launch: ECSS-U-AS-10C Rev.1 and the CDS are applicable as written, because the debris rules and the launch provider's interface cannot be negotiated by the project. Figure 3.1 draws the matrix as a tree.

![Figure 3.1](figures/out/fig_d2_03_1_ecss_tree.png)

**Figure 3.1** — The ECSS standards EOSAT-1 invokes, by branch, coloured by applicability status (worked example 3A). The system description ECSS-S-ST-00 and the glossary ECSS-S-ST-00-01 sit above all branches.

*[Source: analysis/ch03_tailoring.py; figures/scripts/fig_d2_03_1_ecss_tree.py]*

### 3.5.2 The NASA-equivalent compliance matrix

EOSAT-1 is an ECSS project, but its team also needs to answer the question a NASA-funded CubeSat would face: which of NPR 7123.1D's process requirements does it meet as written?

> **Worked example 3B. NPR 7123.1D Appendix H rows for the 17 common technical processes**
>
> *Inputs.* NPR 7123.1D requirements SE-07 to SE-23 (sections 3.2.2.1 to 3.2.18.1), one per process; EOSAT-1's tailoring decisions of Table 3.1.
>
> *Method.* Mark each FC, T or NA with a justification, as Appendix H asks.
>
> *Result.* Table 3.2: 7 fully compliant, 10 tailored, none not applicable.

**Table 3.2** — EOSAT-1 compliance with NPR 7123.1D's 17 common technical process requirements (Appendix H format, abridged).

| Req. | NPR § | Process | Comply? | Justification |
|---|---|---|---|---|
| SE-07 | 3.2.2.1 | Stakeholder expectations definition | FC | One customer, one ConOps (O1) |
| SE-08 | 3.2.3.1 | Technical requirements definition | FC | Requirement set in YAML, ECSS-E-ST-10-06C rules |
| SE-09 | 3.2.4.1 | Logical decomposition | T | Function tree at system level only |
| SE-10 | 3.2.5.1 | Design solution definition | FC | Design definition file per review |
| SE-11 | 3.2.6.1 | Product implementation | T | Catalogue units bought; imager and harness made |
| SE-12 | 3.2.7.1 | Product integration | T | One integration flow on the protoflight model |
| SE-13 | 3.2.8.1 | Product verification | T | Protoflight; analysis in CI replaces some unit tests |
| SE-14 | 3.2.9.1 | Product validation | T | Operations validated on the simulator, not on a second model |
| SE-15 | 3.2.10.1 | Product transition | FC | Shipment and launch-site plan as written |
| SE-16 | 3.2.11.1 | Technical planning | T | SEMP merged into the project plan (allowed for small projects, NPR 7123.1D §6.2) |
| SE-17 | 3.2.12.1 | Requirements management | FC | Git, merge-request review, trace checks |
| SE-18 | 3.2.13.1 | Interface management | T | IRD and ICD combined per interface |
| SE-19 | 3.2.14.1 | Technical risk management | FC | 5 × 5 register, monthly review |
| SE-20 | 3.2.15.1 | Configuration management | T | Git baselines; no separate CM organisation |
| SE-21 | 3.2.16.1 | Technical data management | T | Repository plus generated documents |
| SE-22 | 3.2.17.1 | Technical assessment | T | Reviews per X-07, some combined (customisation); TPMs per SEP |
| SE-23 | 3.2.18.1 | Decision analysis | FC | Trade-off reports to ECSS-E-ST-10C Annex L |

*[Source: analysis/ch03_tailoring.py; NPR 7123.1D §3.2 and Appendix H]*

> *Sanity check.* The script asserts that the table holds exactly SE-07 to SE-23 in order; 7 + 10 + 0 = 17.
>
> *Reading.* No process is marked NA. A 6U mission needs all 17 processes, and the tailoring changes the way each is carried out. The T entries cluster in product realisation and in the technical management processes that a large organisation would staff separately. Combining two reviews (SE-22) is customisation in NPR 7123.1D's terms and needs no waiver, only documentation.

### 3.5.3 The SEP, its document set and its margin policy

The EOSAT-1 project plan carries the SEP as its second chapter, structured as the Annex D DRD with two additions: a document map that shows where each DRD lives, and the margin policy table.

The document map starts from ECSS-E-ST-10C Table A-1. Read column by column, the table expects 23 systems engineering documents at PDR, of which 10 are expected complete at PDR: the interface requirements document, the technology plan, the technology readiness status list, the technology matrix, the function tree, the product tree, the specification tree, the technical requirements specifications for the next lower level, the RTM and the requirements justification file [ECSS-E-ST-10]. EOSAT-1 carries those 23 DRDs in 7 project documents (Table 3.3). Each project document is generated from the repository where possible, so that the requirement baseline, the RTM, the RJF and the VCD are four views of one YAML file and cannot disagree.

**Table 3.3** — ECSS-E-ST-10C Table A-1 documents expected at PDR and the EOSAT-1 project document that carries each.

| EOSAT-1 document | DRDs carried at PDR |
|---|---|
| D1 Project plan (PM, SE and PA chapters) | System engineering plan; space debris mitigation plan; other related plans |
| D2 Requirement baseline (YAML; TS, RTM, RJF and VCD generated) | Specification tree; TS for the next lower level; RTM; RJF; VCD |
| D3 Design definition and justification file | Coordinate system document; design definition file (system and next lower level); function tree; product tree; design justification file; trade-off reports |
| D4 Interface control file (IRD and ICD per interface) | Interface requirements document; interface control document |
| D5 Technology and readiness file | Technology plan; technology readiness status list; technology matrix |
| D6 Verification and AIT plan | Verification plan; AIT plan |
| D7 Budgets (generated margin report) | Technical budget |

*[Source: analysis/ch03_tailoring.py; ECSS-E-ST-10C Rev.1 Table A-1, read by column position]*

> **Worked example 3C. EOSAT-1 SEP margin policy**
>
> *Inputs.* ECSS-E-ST-10C §5.4.1.2 and Annex D (margin policy by phase, product category and maturity, defined in the SEP); ESA's margin philosophy for assessment studies SRE-PA/2011.097 [ESA-MARGIN]; GSFC-STD-1000 Rule 1.06 [GSFC-1000]; D1 Table 8.4; EOSAT-1's own ΔV rule recorded in prop.yaml; the values collected in `analysis/d2_extensions.yaml`.
>
> *Method.* Collect the margins that apply to each budget into one table and state, for each, its source.
>
> *Result.* Table 3.4.

**Table 3.4** — EOSAT-1 SEP margin policy (worked example 3C).

| Budget | Margin | Phase A | Phase B (PDR) | Phase C (CDR) | Phase D | Source |
|---|---|---|---|---|---|---|
| Mass | Equipment maturity, category A/B (off the shelf) | 5 % | 5 % | 5 % | measured | ESA SRE-PA/2011.097 |
| Mass | Equipment maturity, category C (modified) | 10 % | 10 % | 10 % | measured | ESA SRE-PA/2011.097 |
| Mass | Equipment maturity, category D (new) | 20 % | 20 % | 20 % | measured | ESA SRE-PA/2011.097 |
| Mass | System margin on summed MEV | 20 % | 10 % | 5 % | 0 % | D1 Table 8.4 (ESA, GSFC-STD-1000) |
| Mass | Propellant residual | 2 % | 2 % | 2 % | 2 % | ESA SRE-PA/2011.097 |
| Power | Margin against EOL capability (pre-A 25 %) | 20 % | 15 % | 10 % | 5 % | GSFC-STD-1000 Rule 1.06 (D1 Table 8.4) |
| Power | ESA alternative: system margin on MEV | 20 % | 20 % | 20 % | 20 % | ESA SRE-PA/2011.097 |
| ΔV | Phase C margin, then operations reserve | 5 % + 10 % | 5 % + 10 % | 5 % + 10 % | 5 % + 10 % | EOSAT-1 rule (prop.yaml) |
| ΔV | ESA alternative: calculated / maintenance lines | 5 % / 100 % | 5 % / 100 % | 5 % / 100 % | 5 % / 100 % | ESA SRE-PA/2011.097 |
| Thruster starts | Life test against predicted starts | ≥ 1.5 × | ≥ 1.5 × | ≥ 1.5 × | ≥ 1.5 × | S5 Chapter 16 (S5-DR-16), added after ECR-006 |
| Memory, CPU | Margin | 50 % | 50 % | 50 % | 50 % | ESA SRE-PA/2011.097 |

*[Source: analysis/d2_extensions.yaml; ESA-MARGIN; GSFC-1000; D1 Table 8.4; prop.yaml]*

> *Sanity check.* The two mass levels compound: with EOSAT-1's 10.4 % equipment allowance at Phase B (NUMBERS.md 1.4) and the 10 % system margin, the total allowance over current best estimate is 1.104 × 1.10 − 1 = 21.5 %; the limiting cases are all-new equipment in Phase A, 1.20 × 1.20 − 1 = 44 %, and all-catalogue equipment in Phase C, 1.05 × 1.05 − 1 = 10.25 %.
>
> *Reading.* For mass and power the policy has one line per budget. For ΔV it has two, because the project's own rule and ESA's assessment-study rule give different answers, and the SEP has to choose.

At PDR, with the LMP-103S monopropellant module that EOSAT-1 then carried, the propulsion budget closed under EOSAT-1's rule and failed under ESA's. The PDR board had to disposition the difference as a finding. The finding is kept here as it was raised, with the former module's values (`analysis/_former_prop.py`); its status after the change to the iodine thruster follows it.

> **Design-review finding D2-DR-02. The SEP's ΔV margin rule decides whether the propulsion budget closes.**
>
> *Finding (at PDR, former module).* The ΔV capability is 66.9 m/s (208 s mean Isp, 0.400 kg propellant, 12.0 kg dry). Under EOSAT-1's rule, 5 % Phase C margin then 10 % operations reserve on the 55.5 m/s deterministic budget, 64.1 m/s is required and the margin is +2.8 m/s. Under ESA SRE-PA/2011.097, 5 % on accurately calculated manoeuvres (38.9 m/s, including the 34.3 m/s disposal) and 100 % on orbit maintenance (16.6 m/s of drag make-up and eccentricity control), 38.9 × 1.05 + 16.6 × 2 = 74.0 m/s is required and the margin is −7.2 m/s.
>
> *Options and analysis.* (1) Adopt EOSAT-1's rule in the SEP, and justify the smaller margin on orbit maintenance by the drag model: the maintenance line is already computed at a design-case solar flux 1.136 times the CIRA-72 mean (prop.yaml). The break-even margin on the maintenance lines, with 5 % on calculated lines, is 57 %; the SEP would have to argue that drag will not exceed the design case by more than that over two years. (2) Adopt ESA's rule and load more propellant: 74.0 m/s needs 0.4436 kg, 44 g more, occupying 358 cm³ of the 560 cm³ tank (323 cm³ today). The ullage falls from 237 to 202 cm³, so the end-of-blowdown pressure falls from 9.33 bar to 7.95 bar, still above the 6.0 bar arming floor; thrust and specific impulse at the end of blowdown fall too and would need the supplier's data. The wet mass rises to 12.44 kg, worsening the launch-mass finding (X-02, risk R-01). (3) Relax the disposal target from 390 km to 405 km perigee, which prop.yaml gives as 30.1 m/s for exactly 5.0 years of residual life at solar minimum. Under ESA's rule this still requires 69.6 m/s, a margin of −2.8 m/s, and it removes the 20 % lifetime margin of the 390 km target, so it does not close the budget alone.
>
> *Recommendation for the board.* Option 1 with an explicit drag trigger in the risk register (R-02): if the measured decay over the first six months implies drag above the design case, the project re-plans the maintenance budget before the disposal reserve of 38 m/s is touched. The recommendation depends on the drag model: the configured drag area of 0.07 m² is below the body's ram face (series baseline finding, owned by S5), and Chapter 10 shows that at the ram-face value even EOSAT-1's own rule leaves a small negative margin (D2-DR-11). Chapter 7 records the same conflict from the budget side (D2-DR-02) and develops the budget.

ECR-006 (Chapter 6) replaced the module with an iodine gridded-ion thruster of 1165 s specific impulse carrying 0.378 kg of iodine. Its capability is 354.3 m/s. Its ΔV lines are flown as 20-minute arcs, so the eccentricity and disposal lines grow by their arc losses (to 1.62 and 35.60 m/s). EOSAT-1's rule then requires 65.75 m/s and ESA's rule 40.20 × 1.05 + 16.73 × 2 = 75.67 m/s, margins of +288.6 and +278.7 m/s. Both rules close by a wide margin, and the margin on orbit maintenance could rise to 1766 % before ESA's form failed, so the choice of ΔV rule in the SEP no longer decides closure and D2-DR-02 is closed for ΔV. The SEP still needs a margin line for the quantities that do bind the new thruster, which no ΔV rule covers: the number of starts (848 against 109 in the published ground qualification) and the firing time (283 h of a 1500 h rating). S5 sets the life test at 1.5 times the predicted starts, 1272 cycles (S5-DR-16), and Chapter 7 carries these lines in the budget.

*[Source: analysis/ch03_tailoring.py, dr22(); prop.yaml, former and current; ESA-MARGIN; NUMBERS.md H3; S5 Chapter 16]*

The other sections of the EOSAT-1 SEP follow the DRD directly and draw on the rest of this book: the model philosophy (protoflight spacecraft, engineering model of the imager and avionics, FlatSat, the open simulator as operations validation facility; series baseline and X-07), the review plan of Chapter 1, the requirement method of Chapter 2, the modelling plan of Chapter 4, the interface process of Chapter 5, the configuration rules of Chapter 6, and the technical performance measures of Chapter 8. NPR 7123.1D's minimum TPMs, mass margin, power margin and review action closure, all appear in that set.

---

## Summary

- ECSS publishes its standards in five branches (M, Q, E, U and the recent industrialisation branch I) under the system description and glossary; the ECSS Trees give the current issue of each. DRDs define the content of each document a standard calls for; ECSS-E-ST-10C Table A-1 shows when each is due.
- NASA separates binding directives (NPR 7120.5F, NPR 7123.1D), invoked standards (such as GSFC-STD-1000) and guidance handbooks (the SEH, NASA-HDBK-1009A). NPR 7123.1D's requirements carry identifiers, SE-07 to SE-23 for the 17 processes.
- ECSS supports tailoring with pre-tailoring matrices by product type (ECSS-E-ST-10C clause 7, nine product types, coded X, –, //, >>) and with the EARM; NASA with the Appendix H compliance matrix (FC, T, NA, with justification). Combining reviews is customisation in NASA terms and needs no waiver.
- The SEP (ECSS-E-ST-10C Annex D) binds the model philosophy and the margin policy; ECSS prescribes no margin numbers. The PA plan (ECSS-Q-ST-10C Annex A) has ten parts, and the PA manager reports to the project manager with unimpeded access to higher management.
- EOSAT-1's matrix lists 32 standards: 9 applicable, 23 applicable with modification, none not applicable (the EEE components standard is applied with the tailoring of D4). Its compliance with the 17 NASA processes is 7 fully compliant and 10 tailored. Its 23 PDR documents live in 7 project documents.
- With the former monopropellant module the ΔV margin rule chosen in the SEP decided whether the propulsion budget closed: +2.8 m/s under EOSAT-1's rule, −7.2 m/s under ESA's (finding D2-DR-02). The iodine thruster closes under both (+288.6 and +278.7 m/s), and the margin line that matters moves to thruster starts and firing time.

---

## Problems

**3.1** A team is building a 1U technology demonstrator with no propulsion, a single catalogue avionics board and a three-month mission. Tailor ECSS-E-ST-10-02C Rev.1 (verification) for it: which parts would you keep, which modify and which declare not applicable, and what replaces each part you remove?

**3.2** Fill in the Appendix H rows SE-07 to SE-23 for UniSat-1, D1's running example. How many FC, T and NA entries do you obtain, and which entries differ from EOSAT-1's Table 3.2, and why?

**3.3** For each decision, name the plan that owns it and the role that decides: (a) the mass margin at CDR; (b) whether an NCR on a solar-cell crack is accepted "use as is"; (c) whether the CDR slips by a month; (d) the risk score scale; (e) whether the imager is tested at qualification level on an engineering model.

**3.4** A seven-person student team proposes that its system engineer also act as PA manager. Give the strongest argument for and the strongest against, and propose an arrangement that meets ECSS-Q-ST-10C §5.1.1.1 with the people available.

**3.5** Using Table 3.3 and ECSS-E-ST-10C Table A-1, list the systems engineering documents due at EOSAT-1's PDR. How many are there, how many are expected complete at PDR, and in how many project documents does EOSAT-1 carry them?

**3.6** Two CubeSat projects both declare ECSS-Q-ST-60C (EEE components) not applicable. Project A writes "CubeSat project, standard not suitable". Project B writes "catalogue units bought as tested assemblies; parts-level control replaced by unit acceptance data and a radiation review against a 2.5 mm Al-equivalent shielding assumption". Compare the two rationales as a review board would.

**3.7** EOSAT-1's equipment maturity allowance at Phase A/B is 10.1 %. Keeping that allowance fixed, compute the total allowance over current best estimate under the system margins of Phase A (20 %), Phase B (10 %) and Phase C (5 %).

---

## Answers

**3.1** Open answer. A sound tailoring keeps the verification plan, the verification control document and test reports (possibly merged into one file), replaces qualification and acceptance stages by a single protoflight stage, declares the model philosophy clauses for multiple models not applicable, and replaces unit-level verification of the catalogue board by review of its supplier's data.

**3.2** Open answer; a typical result is 9 FC and 8 T with no NA. The entries that differ from EOSAT-1 reflect UniSat-1's lack of propulsion and its smaller team (for example product verification and interface management with fewer interfaces).

**3.3** (a) SEP, system engineer (agreed with the customer); (b) PA plan and NCR procedure, PA manager chairing the MRB; (c) project management plan, project manager; (d) risk management plan, project manager with the risk owners; (e) verification plan (model philosophy in the SEP), system engineer.

**3.4** Open answer. For: the system engineer knows the design best and a small team cannot afford a full-time PA role. Against: the system engineer is the author of the margins and verification plan the PA function should assure, and in a small team also tends to carry schedule pressure. Arrangement: PA held by a faculty member or an engineer outside the team, with a direct line to the department.

**3.5** 23 documents due at PDR; 10 expected complete at PDR; carried in 7 EOSAT-1 project documents.

**3.6** Project A's rationale states a category and no mechanism; a board would raise a discrepancy. Project B names what replaces the standard and the assumption it rests on, which a board can check and a risk register can carry.

**3.7** Phase A 32.1 %; Phase B 21.1 %; Phase C 15.6 %.

---

## References

- [CAIB] Columbia Accident Investigation Board, *Report, Volume I*, August 2003.
- [CDS-14.1] Cal Poly, *CubeSat Design Specification (1U–12U)*, Rev 14.1 (CP-CDS-R14.1), February 2022.
- [ECSS-E-ST-10] ECSS, *Space engineering — System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017.
- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, ESA-ESTEC, 6 March 2009.
- [ECSS-Q-ST-10] ECSS, *Space product assurance — Product assurance management*, ECSS-Q-ST-10C Rev.1, 15 March 2016.
- [ECSS-TREES] ECSS Secretariat, *ECSS Standards Trees* (March 2025).
- [ESA-MARGIN] ESA, *Margin philosophy for science assessment studies*, SRE-PA/2011.097, Issue 1 Rev 3, 15 June 2012.
- [GSFC-1000] NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev I, 19 August 2025.
- [NASA-HDBK-1009] NASA, *NASA Systems Modeling Handbook for Systems Engineering*, NASA-HDBK-1009A, 12 March 2025.
- [NASA-SEH] Hirshorn, S. R., Voss, L. D. & Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NASA, 2017 (NTRS 20170001761).
- [NPR-7120] NASA, *NASA Space Flight Program and Project Management Requirements*, NPR 7120.5F w/Change 3, effective 3 August 2021.
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D (w/Change 2), Office of the Chief Engineer, effective 5 July 2023.
