# Chapter 1 — From Feasibility to Disposal: the Systems Engineering Lifecycle

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 1 (§1.2 the System-V, §1.3 the 17 common technical processes, §1.4 lifecycle phases and review gates) and Chapter 16 (§16.5 SRR and PDR criteria). ECSS-M-ST-10C Rev.1, clause 4.4 (project phasing); NPR 7120.5F, Chapter 2 and Table 2-5; NPR 7123.1D, Chapter 5 and Appendix F; NASA Systems Engineering Handbook (NASA/SP-2016-6105 Rev 2), §6.5 on baselines.

*EOSAT-1, Monday 8 January 2024.* The Phase A study is finished. The team holds a mission statement, a concept with a 6U bus, a sun-synchronous orbit at 513 km and a four-band ocean-colour imager, a first set of system requirements, a mass budget that closes on paper, a risk register with seven entries and a cost estimate. Today the project starts Phase B. In ten weeks it holds its system requirements review; thirty-one and a half months from today, if the plan holds, the spacecraft separates from a rideshare dispenser. Two years after that the team will decide, at the end-of-life review, that the mission has done its work, and fire the propellant that is left to bring the perigee down.

This chapter lays out that path. It describes the European (ECSS) and American (NASA) project lifecycles from the end of the feasibility phase to disposal, the reviews that close each phase, the technical baselines each review fixes, and the evidence each review expects. It then uses the published data on the cost of late error correction to argue where in the lifecycle the systems engineering effort has to fall, and closes by laying EOSAT-1's own schedule against the ECSS framework. Later chapters fill in each part: requirements and traceability (Chapter 2), standards and plans (Chapter 3), models (Chapter 4), interfaces, configuration, budgets and design files (Part II), reviews, risk, cost and readiness (Part III), and the transition to operations and disposal (Part IV).

## Learning objectives

By the end of this chapter, you will be able to:

1. Map the ECSS Phases B to F and their reviews (SRR, PDR, CDR, QR, AR, ORR, FRR, LRR, CRR, ELR, MCR) onto the NASA phases, key decision points and life-cycle reviews, and onto the NASA common technical processes.
2. State, for each phase, the technical baseline it produces (functional, allocated, design, as-built, operational) and the evidence that closes it.
3. Use the published error-cost escalation data to argue when a systems engineering activity must be done.
4. Draw the EOSAT-1 project lifecycle with its dates, durations and baselines, and check it against the placement of reviews in the standards.

---

## 1.1 Where D1 stopped

### 1.1.1 What a Phase A study hands over

D1 took a mission from a need to a feasible concept. In ECSS terms it covered Phase 0 (mission analysis and needs identification) and Phase A (feasibility), closed by the mission definition review (MDR) and the preliminary requirements review (PRR). ECSS-M-ST-10C lists what the PRR must release: preliminary management, engineering and product assurance plans; the initial technical specification; confirmation that the system concept is feasible technically and programmatically; and the selection of the system and operations concepts and technical solutions, *including the model philosophy and verification approach*, to be carried into Phase B [ECSS-M-ST-10].

*[Source: ECSS-M-ST-10C, §4.4.3.3.3]*

The last item is easy to overlook. A feasibility study that closes its mass budget but does not say how many models will be built, which units will be tested at qualification level, or whether the flight model will double as the qualification article, hands Phase B a concept whose cost and schedule cannot yet be estimated. D1 Chapter 14 introduced the verification methods (analysis, test, inspection, review of design, and demonstration in NASA usage); Chapter 13 of this book turns them into a verification programme. Here it is enough to note that the verification approach is already a Phase A output.

For a team that worked through D1 with SpaceCDF, the Phase A hand-over is a concrete set of files: a requirement tree from stakeholder needs down to subsystem level (D1 Chapter 5), a function tree (D1 Chapter 6), an N² interface matrix and Phase A budgets with maturity and system margins (D1 Chapter 8, Table 8.4), a 5 × 5 risk register (D1 Chapter 15) and a parametric and bottom-up cost estimate with review gate criteria (D1 Chapter 16).

### 1.1.2 What changes after SRR: from feasibility to commitment

One detail of placement needs settling before going further. D1 Table 1.2 follows the NASA life cycle, in which the system requirements review (SRR) falls in Phase A. ECSS places it differently. Phase A ends with the PRR, and Phase B contains two reviews: the SRR, held during the course of Phase B, and the preliminary design review (PDR) at its end [ECSS-M-ST-10]. The European SRR comes after a first iteration of the preliminary design; its stated objectives are the release of the final technical specifications, an assessment of the preliminary design definition and an assessment of the preliminary verification programme. This book follows the ECSS placement throughout and gives the NASA equivalent once, in the cross-reference of §1.3.3.

*[Source: ECSS-M-ST-10C, §4.4.3.4.2–4.4.3.4.3]*

At the SRR the project moves from study to commitment. Before it, requirements are proposals that the customer and supplier negotiate; after it, they are the technical specification against which the supplier will be paid, verified and accepted. Phase B also brings the plans that bind the project to their final form, establishes the baseline master schedule and the cost at completion, fixes the product tree, the work breakdown structure and the specification tree, starts long-lead procurement, and prepares the space debris mitigation plan and the disposal plan [ECSS-M-ST-10]. From this point every change to a requirement, a budget allocation or an interface goes through configuration control (Chapter 6), and every change has a price that grows with time (§1.5).

For EOSAT-1 the step from Phase A to Phase B is also a change in who does the work. A concurrent-design study can be run by a dozen people in a few weeks; Phase B needs a project organisation with a project manager, a system engineer and a product assurance manager whose roles are separated (Chapter 3, §3.4), and a set of suppliers for the bought units. The systems engineering function becomes the owner of the technical baseline: the coherent set of requirements, design definitions, interface definitions, budgets and verification records that describes the spacecraft at a given moment.

---

## 1.2 The ECSS project phases

### 1.2.1 Phases B to F and their reviews

ECSS divides a space project into seven phases, 0, A, B, C, D, E and F, and attaches to each one or more project reviews whose outcome decides whether the project is ready to move on. Phases 0, A and B elaborate requirements and concepts, identify the activities and resources, make the first risk assessments and start pre-development; Phases C and D develop and qualify the space and ground segments; Phase E launches, commissions, uses and maintains them; Phase F disposes of what was launched and of the ground segment [ECSS-M-ST-10]. Activities may overlap phases where the risk is accepted, and configuration baselines are established at the conclusion of the major activities and their reviews.

*[Source: ECSS-M-ST-10C, §4.4.1]*

Table 1.1 lists the phases from B onward with their reviews and the primary objectives that ECSS-M-ST-10C gives each review. The wording is condensed; the standard itself is short and worth reading in full.

**Table 1.1** — ECSS Phases B to F, their reviews and the primary review objectives (condensed from ECSS-M-ST-10C §4.4.3).

| Phase | Review | When | Primary objectives |
|---|---|---|---|
| B Preliminary definition | SRR, system requirements review | During Phase B | Release final technical specifications; assess the preliminary design definition and the preliminary verification programme |
| | PDR, preliminary design review | End of Phase B | Verify the preliminary design against project and system requirements; release final management, engineering and PA plans; release product tree, WBS and specification tree; release the verification plan with model philosophy |
| C Detailed definition | CDR, critical design review | End of Phase C | Assess qualification status of critical processes; confirm compatibility with external interfaces; release the final design, the AIT planning, flight manufacturing and test, and the user manual |
| D Qualification and production | QR, qualification review | During Phase D | Confirm that verification has shown the design, including margins, meets requirements; verification record complete at all levels; waivers and deviations acceptable |
| | AR, acceptance review | End of Phase D | Product free of workmanship errors; acceptance record complete; as-built checked against as-designed; acceptance data package complete; authorise delivery |
| | ORR, operational readiness review | End of Phase D | Operational procedures ready and compatible with the flight system; operations teams ready; ground segment accepted for operations |
| E Utilisation | FRR, flight readiness review | Before launch | Flight and ground segments, with tracking, communications and safety systems, ready for launch |
| | LRR, launch readiness review | Immediately before launch | Declare readiness of launcher, space and ground segments; authorise launch |
| | CRR, commissioning result review | End of commissioning | All elements perform within specification; readiness for routine operations; typically the formal hand-over to the operator |
| | ELR, end-of-life review | Completion of the mission | Mission has completed its useful operation; all on-orbit elements configured for safe disposal |
| F Disposal | MCR, mission close-out review | End of Phase F | All disposal activities completed |

*[Source: ECSS-M-ST-10C, §4.4.3.4–4.4.3.8]*

Behind the review names, Table 1.1 holds points that govern a systems engineer's planning. First, the QR and the AR are verification reviews, and their objectives are written in terms of the *verification record* being complete: what the board examines there is the verification control document (Chapter 13), and the work that fills it starts at SRR. Second, the ORR sits at the end of Phase D, before the FRR, so the operations team must be ready before the spacecraft is declared ready to fly (O1, *Spacecraft Mission Operations*, Chapter 12, describes the ORR from the operations side). Third, ECSS places the FRR and the LRR in Phase E: the launch campaign is part of utilisation, and the disposal plan is finalised during Phase E, ahead of the ELR.

ECSS also allows project-specific reviews between these milestones: a software detailed design review, an in-orbit operations review, a first article configuration review for serial production, or a system design review [ECSS-M-ST-10]. A CubeSat team that needs an intermediate checkpoint between PDR and CDR, for example after its engineering model tests, can insert one without departing from the standard.

### 1.2.2 Customer–supplier chains and the recursive lifecycle

A space project is a chain of customers and suppliers. An agency or a university programme is the top-level customer; a prime contractor supplies the spacecraft; subcontractors supply units; their suppliers supply parts. Each link in the chain runs its own lifecycle on its own product, and the reviews of the different levels are sequenced. ECSS-M-ST-10C states the rule: from the PRR to the PDR the reviews run top-down, starting with the top-level customer and its first-level supplier and continuing down the chain; from the CDR to the AR they run bottom-up, starting with the lowest-level supplier and working up to the top [ECSS-M-ST-10]. The standard calls this the V model of reviews.

*[Source: ECSS-M-ST-10C, §4.4.1, Figure 4-4]*

The rule has a direct planning consequence. A spacecraft PDR cannot verify a preliminary design whose unit-level requirements do not yet exist, so the system PDR precedes the unit PDRs. A spacecraft CDR cannot release a design whose units have not passed their own CDRs, so the unit CDRs precede the system CDR. For EOSAT-1 most units are catalogue products with their own heritage reviews behind them; the custom imager and the modified propulsion module are the two units whose own reviews sit on the critical path (Chapter 12 returns to their readiness).

A business agreement may cover a single phase or a group of phases or sub-phases (Phase B1 and B2, or B2, C1 and C2), depending on funding, competitive tendering, schedule and perceived risk [ECSS-M-ST-10]. Whatever the contractual split, every project follows the phases in sequence and achieves the objectives of each.

---

## 1.3 The NASA life cycle and its equivalents

### 1.3.1 KDPs, life-cycle reviews and technical reviews

NASA separates two kinds of event that ECSS combines. A *key decision point* (KDP) is a management decision by the decision authority on whether and how the project proceeds into the next phase; it is recorded in a signed decision memorandum [NPR-7120]. A *life-cycle review* is the evaluation that informs that decision. NPR 7120.5F Table 2-5 pairs them for projects: the mission concept review (MCR) informs KDP A; the SRR and the mission or system definition review (MDR or SDR) inform KDP B; the PDR informs KDP C; the CDR follows without a decision point of its own; a production readiness review (where several similar systems are built) and the system integration review (SIR) inform KDP D; the ORR and the mission or flight readiness review inform KDP E; the post-launch assessment review (PLAR), critical events readiness reviews and the post-flight assessment review are reviews without a KDP; the decommissioning review (DR) informs KDP F; and the disposal readiness review (DRR) closes the project.

*[Source: NPR 7120.5F, §2.4.1 and Table 2-5]*

NPR 7120.5F also lists reviews outside that table. The system acceptance review (SAR) evaluates whether an end item is mature enough to be shipped from its supplier to the launch site or operational facility, and the launch readiness review (LRR) evaluates the project and its ground, hardware and software systems for readiness for launch [NPR-7120]. The SAR is the closest NASA equivalent of the ECSS acceptance review.

*[Source: NPR 7120.5F, Table 2-6]*

Below the life-cycle reviews sit technical reviews, which the technical team holds to monitor its own work. NPR 7123.1D lists their purposes: assess status and progress, validate the technical trade-offs explored and the design solutions proposed, identify technical weaknesses or marginal design and recommend corrective action, judge readiness for the next event, make recommendations to management, keep a historical record of decisions, and assess the technical risk profile [NPR-7123]. A life-cycle review is complete only when the dispositions of all review item discrepancies and requests for action are agreed, the board report is distributed, liens have closure plans, and the decision authority signs a memorandum.

*[Source: NPR 7123.1D, §5.2.2.9 and §5.2.3.1]*

### 1.3.2 The 17 common technical processes

D1 Chapter 1 §1.3 introduced NASA's 17 common technical processes, which NPR 7123.1D calls the systems engineering engine. They divide into three groups: system design processes for the top-down design of each product (stakeholder expectations definition, technical requirements definition, logical decomposition, design solution definition); product realisation processes for the bottom-up realisation of each product (implementation, integration, verification, validation, transition); and cross-cutting technical management processes (technical planning, requirements management, interface management, technical risk management, configuration management, technical data management, technical assessment, decision analysis) [NPR-7123]. NPR 7123.1D assigns each process a numbered requirement, SE-07 to SE-23, that the project manager must implement in an approved, tailored form; Chapter 3 uses those numbers to tailor EOSAT-1.

*[Source: NPR 7123.1D, §3.1 and §3.2.2–3.2.18]*

The value of the process list for this book is that it is independent of phase. Requirements management, interface management, configuration management and risk management run from the first day of Phase B to the last day of Phase F; what changes from phase to phase is the product the processes act on and the maturity expected of it. ISO/IEC/IEEE 15288 organises the same ground into agreement, organisational project-enabling, technical management and technical processes; it is a paid standard and appears in this book only as further reading.

### 1.3.3 A cross-reference table, review by review

Table 1.2 sets the ECSS reviews against their nearest NASA counterparts. The correspondence is approximate. A NASA PDR informs a KDP that commits the agency budget for implementation; an ECSS PDR closes Phase B within a business agreement whose commitment may already have been made. The NASA SIR has no ECSS counterpart, and the ECSS QR has no single NASA counterpart: qualification evidence is assessed at the NASA CDR, SIR and ORR according to the project.

**Table 1.2** — ECSS reviews and their nearest NASA counterparts, with the KDP each informs and the technical baseline that follows.

| ECSS review (phase) | NASA counterpart | NASA KDP | Baseline that follows (EOSAT-1) |
|---|---|---|---|
| MDR (end of 0) | MCR | KDP A | Mission statement |
| PRR (end of A) | SRR (Phase A) | — | Preliminary requirements |
| SRR (during B) | SRR and MDR/SDR | KDP B | Functional |
| PDR (end of B) | PDR | KDP C | Allocated |
| CDR (end of C) | CDR | — | Design (product) |
| — | SIR | KDP D | — |
| QR (during D) | evidence at CDR, SIR, ORR | — | Qualified design |
| AR (end of D) | SAR | — | As-built |
| ORR (end of D) | ORR | KDP E (with FRR) | Operational |
| FRR, LRR (E, before launch) | FRR (or MRR), LRR | KDP E | — |
| CRR (E, after commissioning) | PLAR | — | In-orbit performance record |
| ELR (end of E) | DR | KDP F | Disposal configuration |
| MCR (end of F) | DRR | — | Project closed |

*[Source: ECSS-M-ST-10C §4.4.3; NPR 7120.5F Tables 2-5 and 2-6; NASA SEH Rev 2 §6.5]*

Figure 1.1 draws the same information on one axis, with the two sets of phases and the five technical baselines between them.

![Figure 1.1](figures/out/fig_d2_01_1_lifecycle.png)

**Figure 1.1** — ECSS phases and reviews (top) and NASA phases, key decision points and life-cycle reviews (bottom), with the technical baselines used in this book between them. Phase widths are schematic. The functional baseline is fixed at the ECSS SRR and at the NASA SDR.

*[Source: ECSS-M-ST-10C §4.4.3; NPR 7120.5F Table 2-5; NASA SEH Rev 2 §6.5.1.2]*

---

## 1.4 Baselines and maturity

### 1.4.1 Functional, allocated, design, as-built, operational

A baseline is an agreed description of a product's attributes at a point in time, placed under configuration control so that every later change is proposed, assessed, approved and recorded against it. ECSS-E-ST-10C asks the system engineering function to establish the system configuration baselines to be placed under control at defined milestones, and refers to ECSS-M-ST-40 for their detail [ECSS-E-ST-10]. The NASA Systems Engineering Handbook names four baselines [NASA-SEH]:

- the **functional baseline**, the approved configuration documentation describing the system's performance requirements (functional, interoperability, interface) and the verification required to demonstrate them, established at the SDR;
- the **allocated baseline**, the performance-oriented documentation allocating those requirements to each configuration item, established at the PDR;
- the **product baseline**, the approved technical documentation describing each configuration item for production, deployment and operational support, established at the CDR;
- the **as-deployed baseline**, at the ORR, when the design is functional and ready for flight and all changes are incorporated in the documentation.

*[Source: ECSS-E-ST-10C Rev.1 §5.4.2.2; NASA SEH Rev 2 §6.5.1.2.2]*

EOSAT-1 uses five baselines, adding the as-built baseline at the acceptance review because ECSS places the comparison of the as-built product with the as-designed product at the AR (Table 1.1) [EXTENSION X-10]. Table 1.3 lists them with what each contains for EOSAT-1 and the file in which it lives.

**Table 1.3** — EOSAT-1 technical baselines, the review that fixes each, and its content.

| Baseline | Fixed at | Content for EOSAT-1 | Where it lives |
|---|---|---|---|
| Functional | SRR | Mission and system requirements with verification methods; system-level budgets and their allocations to the spacecraft | Requirement YAML (Chapter 2), tagged in Git |
| Allocated | PDR | Subsystem and interface requirements, unit-level budget allocations, interface requirement documents, verification plan | Requirement YAML, interface control files (Chapter 5), budgets (Chapter 7) |
| Design (product) | CDR | Design definition file, drawings, unit specifications, released ICDs, AIT plan, user manual | Design definition file (Chapter 8), configuration files |
| As-built | AR | Measured masses, as-built configuration list, acceptance data package, open waivers | `sim/configs/eosat1/` as delivered |
| Operational | ORR | As-built plus validated operations procedures, TM/TC database, on-board parameter tables, ground segment configuration | Configuration plus procedure index (73 cards) |

*[Source: EOSAT1_EXTENSIONS.md X-10; O1 Chapter 12; sim/configs/eosat1/procedures/procedure_index.yaml]*

The simulator configuration in `sim/configs/eosat1/` plays a particular part in this book. It describes the spacecraft *as built and flown*: it is the end state of the as-built and operational baselines. Every requirement in Chapter 2 traces to a key in it, and the history of rulings recorded in its comments becomes, in Chapter 6, the history of engineering changes that took the project from its functional baseline to that end state.

### 1.4.2 Work-product maturity terminology (NPR 7123.1D Appendix F)

Between baselines, documents mature. NPR 7123.1D gives a vocabulary for that maturity that is precise enough to put into a review plan. For documents not under configuration control, "initial" applies to products developed and updated continually, "final" to products expected to exist only in final form (minutes, final reports) and "update" to products expected to evolve. For configuration-controlled documents, "preliminary" is information stabilising before it goes under control (a product may stay preliminary through several reviews); "baseline" puts the product under configuration control so that changes are tracked, approved and communicated; "approve" applies to products, such as concept documentation, that are not under classic configuration control but whose changes must still be recorded; and "update" applies to baselined products expected to evolve, with each update going through the same approval as the original [NPR-7123].

*[Source: NPR 7123.1D, Appendix F]*

A product marked "baseline" at a review is expected to enter the review as at least a final draft and to leave it baselined, updated for the review's discrepancies and actions. Baselining does not mean the product is mature, only that it is controlled. NPR 7123.1D §5.2.2.2 then names the work products each life-cycle review must see: at the SRR a baselined SEMP and baselined requirements; at the MDR or SDR approved TPM definitions, a baselined architecture and a baselined allocation of requirements to the next lower level; at the PDR a preliminary design solution and baselined integration and verification and validation plans; at the CDR a baselined detailed design; at the ORR baselined decommissioning and disposal plans; at the FRR baselined verification and validation results and final certification for flight; at the DR and the DRR updated decommissioning and disposal plans [NPR-7123].

*[Source: NPR 7123.1D, §5.2.2.2]*

ECSS expresses the same idea through its document requirement definitions (DRDs). ECSS-E-ST-10C Annex A tabulates, for each systems engineering document, the reviews at which it is expected; successive crosses in a row show increasing maturity and the last cross the review at which the document is complete [ECSS-E-ST-10]. A few rows show the pattern. The technical requirements specification is delivered at SRR. The specification tree is expected at SRR and completed at PDR. The interface control document appears at SRR and is updated at every review up to the LRR. The design justification file runs from PRR to QR. The product user manual first appears at CDR and is maintained to MCR. Chapter 3 uses this table to build the EOSAT-1 document set.

*[Source: ECSS-E-ST-10C Rev.1, Annex A, Table A-1]*

---

## 1.5 When to do the work: the cost of late errors

Every systems engineering text asserts that errors cost more to fix the later they are found. Stecklein and co-authors at NASA Johnson Space Center set out to put numbers on that claim for systems, as opposed to software, and published the result at the 2004 INCOSE symposium [STECKLEIN-2004]. They used three methods: a bottom-up roll-up of the tasks needed to fix errors found in a large spacecraft project, a total-cost breakdown, and a top-down hypothetical project. Normalising the cost to fix a requirements error found in the requirements phase to 1 unit, they found that the same error costs 3 to 8 units if found in design, 7 to 16 units in manufacturing and build, 21 to 78 units in integration and test, and from 29 to more than 1500 units in operations.

*[Source: Stecklein et al. 2004, abstract and Tables 3–8]*

Their bottom-up method, applied to a large spacecraft, gave factors of 8 in design, 16 in build, 21 in test and 29 in operations; the same paper sets these against published software cost factors of 5 to 7 in design, 10 to 26 in build, 50 to 177 in test and 100 to 1000 in operations [STECKLEIN-2004]. The spread in the operations phase is the widest because the cost of an error found in flight depends on whether it can be worked around at all: a parameter change uploaded from the ground costs little, an error that loses the mission costs the mission. Figure 1.3 shows the ranges on a logarithmic scale.

![Figure 1.3](figures/out/fig_d2_01_3_error_cost.png)

**Figure 1.3** — Relative cost to fix a requirements error by the phase in which it is found (requirements phase = 1), from Stecklein et al. (2004). The right-hand axis converts the factors into person-weeks for the EOSAT-1 disposal change of worked example 1B, with a base effort of 3 person-weeks (an assumption).

*[Source: STECKLEIN-2004; analysis/ch01_schedule.py]*

The data argue for a specific allocation of systems engineering effort. Requirements, interfaces and the verification approach are the three products whose errors propagate into everything built after them, and their cost to fix grows by an order of magnitude between Phase B and integration. A team that defers interface definition to Phase C, or writes its verification plan after CDR, is choosing the right-hand side of Figure 1.3.

> **Worked example 1B. The disposal-burn change in Phase B and in Phase D**
>
> *Situation.* EOSAT-1's configuration history records a real ruling: the earlier decision that the spacecraft would have no deorbit capability was reversed on 30 October 2026, adding a 34.3 m/s disposal burn that lowers the perigee from 513 km to 390 km (prop.yaml). In this book's project history the change is re-dated into the development phases [EXTENSION X-10]; Chapter 6 treats it as a review item raised at CDR and approved in April 2025, early in Phase D. How much would it cost to make in Phase B, in Phase D, and in Phase E?
>
> *Inputs.* Stecklein cost factors (above). The effort to add the disposal requirement and close it at SRR: 3 person-weeks of mission analysis, propulsion sizing and budget update `[ASSUMPTION]`. The change was decided while EOSAT-1 carried an LMP-103S monopropellant blowdown module, so the ΔV figures are those of that former module: capability 66.9 m/s (208 s mean Isp, 12.0 kg dry, 0.400 kg propellant), impulsive ΔV lines and EOSAT-1's margin rule (5 % Phase C margin and 10 % operations reserve) as prop.yaml printed them on 30 October 2026 (held in `analysis/_former_prop.py`).
>
> *Method.* Multiply the base effort by the factor range of each phase. Then compute the ΔV budget with and without the disposal line, to see what the change consumed.
>
> *Result.* At SRR the change costs 3 person-weeks. Found in design (Phase B or C) it costs 9 to 24 person-weeks; in build 21 to 48; in integration and test (Phase D) 63 to 234; in operations 87 to 4500 person-weeks. The ΔV budget without the disposal line requires 24.5 m/s against 66.9 m/s of capability, a margin of 42.4 m/s; with it, 64.1 m/s is required and the margin falls to 2.8 m/s. The disposal line and its share of the margins, 39.6 m/s, consumed 93 % of the margin that existed.
>
> *Sanity check.* The difference between the two margins, 42.4 − 2.8 = 39.6 m/s, equals the disposal line multiplied by the margin factors, 34.3 × 1.05 × 1.10 = 39.6 m/s (the script asserts the identity). The propellant needed for 64.1 m/s at 208 s from 12.0 kg dry is 0.383 kg, below the 0.400 kg loaded, so the change fits without new hardware.
>
> *Reading.* The factors describe average errors that need rework of hardware or software. EOSAT-1's change needed neither, because the propulsion module had been sized with a large ΔV margin, and the change was paid for out of that margin. The Phase A sizing had left 42.4 m/s; after the change 2.8 m/s remained for every later change, and the budget closed only thinly.
>
> EOSAT-1 has since replaced the module with an iodine gridded-ion thruster (Chapter 6, ECR-006). Run on that baseline, the same disposal line is 35.60 m/s, because it is flown as low-thrust arcs, and with its margins it takes 41.1 m/s, 12.5 % of the 329.7 m/s margin it finds (capability 354.3 m/s against 24.64 m/s required without it). It also takes 459 of the mission's 848 thruster starts, 54 % of them. A change of the same size would now be paid for in starts and firing hours, the quantities the thruster's qualification covers least (Chapter 7).

*[Source: analysis/ch01_schedule.py; prop.yaml dV budget, former and current; STECKLEIN-2004]*

---

## 1.6 EOSAT-1's project lifecycle

The simulator configuration fixes one date of EOSAT-1's project: the mission epoch, `t0_epoch` = 2026-08-20T12:00:00Z in orbit.yaml, which this book takes as the launch date. Every other date in the project history is a planning assumption, back-planned from T0 and recorded as extension X-07 in `analysis/d2_extensions.yaml` [EXTENSION X-07]. The assumption is chosen to look like a credible small-mission schedule: reviews in the ECSS order, a Phase D long enough for a protoflight campaign, and a commissioning phase that matches O1's planning values.

> **Worked example 1A. EOSAT-1 lifecycle map**
>
> *Inputs.* Milestones from X-07: Phase B kick-off 2024-01-08, SRR 2024-03-18, PDR 2024-07-15, CDR 2025-03-17, QR 2026-01-19, AR 2026-05-11, ORR 2026-06-22, FRR 2026-07-27, LRR 2026-08-18, T0 2026-08-20, CRR 2026-09-17, ELR 2028-08-21, MCR 2028-10-16 `[ASSUMPTION]`. T0 from orbit.yaml. Review placement from ECSS-M-ST-10C §4.4.3. Month length 30.4375 days (a mean Gregorian month).
>
> *Method.* `analysis/ch01_schedule.py` asserts that T0 equals the configuration epoch and that the milestones are in order, then computes the interval between successive reviews and the duration of each ECSS phase, with phase boundaries at the review that closes it: Phase B from kick-off to PDR (SRR inside it), Phase C to CDR, Phase D to ORR (QR, AR and ORR inside it), Phase E to ELR (FRR, LRR, launch and CRR inside it), Phase F to MCR.
>
> *Result.* Table 1.4.

**Table 1.4** — EOSAT-1 review intervals and phase durations (worked example 1A).

| Interval | Days | Months |
|---|---|---|
| Kick-off → SRR | 70 | 2.3 |
| SRR → PDR | 119 | 3.9 |
| PDR → CDR | 245 | 8.0 |
| CDR → QR | 308 | 10.1 |
| QR → AR | 112 | 3.7 |
| AR → ORR | 42 | 1.4 |
| ORR → FRR | 35 | 1.1 |
| FRR → LRR | 22 | 0.7 |
| LRR → T0 | 2 | 0.1 |
| T0 → CRR | 28 | 0.9 |
| CRR → ELR | 704 | 23.1 |
| ELR → MCR | 56 | 1.8 |
| **Phase B** (kick-off → PDR) | 189 | 6.2 |
| **Phase C** (PDR → CDR) | 245 | 8.0 |
| **Phase D** (CDR → ORR) | 462 | 15.2 |
| **Phase E** (ORR → ELR) | 791 | 26.0 |
| **Phase F** (ELR → MCR) | 56 | 1.8 |
| **Kick-off → T0** | 955 | 31.4 |

*[Source: analysis/ch01_schedule.py, run 2026-12-01; X-07]*

> *Sanity checks.* The sum of the intervals from kick-off to T0 equals the total, 955 days (the script asserts it). The ELR falls 2.00 years after T0, the end of the 2-year active phase on which prop.yaml's ΔV budget is built; the 3-year array sizing in eps.yaml leaves one year of design-life margin (X-08). The CRR falls 28 days after launch, inside O1's planning values of 1 to 3 days of LEOP followed by 2 to 4 weeks of commissioning (O1 Table 12.2) for all but the longest case; the worst case, 3 + 28 = 31 days, would overrun it, and Chapter 9 takes this up as design-review finding D2-DR-09.
>
> *Reading.* Phase D, from CDR to ORR, takes 15.2 months, 52 % of the 29.4 months of Phases B to D; Phase B takes 21 % and Phase C 27 %. The SRR comes 29.1 months before launch. Phase E is the longest phase, 26.0 months, of which 1.9 months precede launch: under ECSS placement the FRR and LRR belong to utilisation.

![Figure 1.2](figures/out/fig_d2_01_2_eosat_gantt.png)

**Figure 1.2** — EOSAT-1 project lifecycle: ECSS phases and reviews from Phase B kick-off to mission close-out, back-planned from the configured mission epoch (T0, 20 August 2026). Dates other than T0 are planning assumptions (X-07).

*[Source: analysis/d2_extensions.yaml milestones; orbit.yaml t0_epoch]*

Several features of this schedule shape the rest of the book.

The first is the short Phase B. Six months from kick-off to PDR is aggressive for a mission with a custom imager at technology readiness level 4 at SRR (X-05). The schedule works only because most units are catalogue products whose requirements can be allocated quickly, and because the imager follows a parallel engineering-model path that must reach TRL 6 before CDR. Chapter 10 carries the imager's readiness as risk R-04, and Chapter 12 tracks its path.

The second is the protoflight model philosophy (series baseline). With no separate qualification model, the QR and the AR examine evidence from the same spacecraft, four months apart. The QR asks whether the design, including its margins, is shown to meet its requirements; the AR asks whether the product built is free of workmanship errors and matches the design. On a protoflight programme the same test campaign feeds both, at qualification levels with acceptance durations, and the verification control document has to keep the two kinds of evidence apart (Chapter 13).

The third is the coupling between launch date and schedule margin. The rideshare launch slot fixes T0. If CDR slips, every later review either moves with it, and the launch slot is lost, or Phase D is compressed. Problem 1.4 works the numbers for a nine-month slip: compressing Phase D from 15.2 to 6.2 months, a 59 % reduction, is not a credible recovery for a protoflight campaign, so a slip of that size loses the slot. Chapter 11 builds the schedule network behind Figure 1.2, finds its critical path and sizes the margin a review slip can consume.

The configuration file also records changes that, in a real project, would have arrived at particular points of this schedule: the orbit moved from 450 km to 513 km, the imager re-ruled to an 8192-pixel pushbroom, the on-board computer power line rebalanced from 15 W to 6 W, the focal-plane cooler restored from 10 W to 15 W, and the disposal burn added (X-10). Chapter 2 measures their effect on the requirement set as requirement volatility, and Chapter 6 treats each as an engineering change request with its impact on the budgets.

---

## Summary

- ECSS divides a project into Phases 0 to F. From the end of feasibility the reviews are the SRR (during Phase B), PDR (end of B), CDR (end of C), QR, AR and ORR (Phase D), FRR, LRR, CRR and ELR (Phase E) and MCR (end of F). Their objectives are stated briefly in ECSS-M-ST-10C §4.4.3 and summarised in Table 1.1.
- Reviews run top-down along the customer–supplier chain from PRR to PDR and bottom-up from CDR to AR, which fixes the order of system and unit reviews.
- NASA separates key decision points (management decisions) from the life-cycle reviews that inform them; Table 1.2 maps the two systems. The SRR falls in NASA Phase A and in ECSS Phase B.
- Each review fixes a technical baseline: functional at SRR, allocated at PDR, design at CDR, as-built at AR and operational at ORR for EOSAT-1. NPR 7123.1D Appendix F and ECSS-E-ST-10C Annex A give the vocabulary and tables for the maturity of each document at each review.
- The cost to fix a requirements error grows from 1 unit in the requirements phase to 3–8 in design, 7–16 in build, 21–78 in integration and test and 29 to over 1500 in operations (Stecklein et al. 2004). EOSAT-1's disposal change was absorbed by ΔV margin, at the price of 93 % of that margin.
- EOSAT-1's assumed schedule runs 31.4 months from Phase B kick-off to launch, with Phase D taking 52 % of the development time, and 2.00 years from launch to the end-of-life review.

---

## Problems

**1.1** An ESA science mission plans the reviews MDR, PRR, SRR, PDR, CDR, QR, AR, ORR, FRR, LRR, CRR, ELR and MCR. For each, give the nearest NASA review and the NASA key decision point, if any, that it would inform. Identify one ECSS review with no single NASA counterpart and one NASA review with no ECSS counterpart.

**1.2** Using ECSS-E-ST-10C Rev.1 Table A-1 (summarised in §1.4.2 and in Chapter 3), give for each of the following documents the first review at which it is expected and the review at which it is expected complete: (a) technical requirements specification; (b) interface control document; (c) verification control document; (d) design justification file; (e) product user manual.

**1.3** Three errors are each worth 1 person-week to fix if found in the requirements phase: (A) a connector pin assignment between two units, found at PDR; (B) a harness length, found during integration; (C) a ground-station uplink frequency, found during commissioning. Using the Stecklein ranges, give the range of effort to fix each, and the geometric mean of each range as a single planning figure.

**1.4** EOSAT-1's CDR slips by nine months. (a) If every later review keeps its spacing, on what date does T0 fall? (b) If T0 is fixed by the launch slot, to what duration must the CDR-to-ORR interval shrink, and by what percentage? (c) Which review would you move first, and what evidence would you ask for before accepting the compressed plan?

**1.5** Assign each activity to one of NPR 7123.1D's 17 common technical processes: (a) writing the EOSAT-1 power budget allocation to units; (b) running the CCB that approves the OBC power change; (c) the thermal-vacuum test of the protoflight model; (d) flying the operations cards on the simulator before ORR; (e) agreeing the dispenser ICD with the launch provider; (f) the disposal trade between propulsion and a drag device; (g) shipping the spacecraft to the integrator; (h) updating the risk register after PDR; (i) the CDR itself; (j) archiving the as-built configuration files with their Git tag.

**1.6** A student CubeSat team proposes to hold only two reviews, a PDR and an FRR. Using Table 1.1, list the review objectives that their plan leaves without a decision point, state which baselines would never be formally fixed, and propose the smallest set of additional reviews that restores them (Chapter 15 develops this question).

---

## Answers

**1.1** MDR→MCR (KDP A); PRR→SRR in NASA Phase A (no KDP); SRR→SRR and MDR/SDR (KDP B); PDR→PDR (KDP C); CDR→CDR (no KDP; KDP D follows the SIR); QR→no single counterpart (evidence at CDR, SIR and ORR); AR→SAR; ORR→ORR (KDP E with FRR); FRR→FRR or MRR (KDP E); LRR→LRR; CRR→PLAR; ELR→DR (KDP F); MCR→DRR. ECSS review without single NASA counterpart: QR. NASA review without ECSS counterpart: SIR.

**1.2** (a) SRR, complete at SRR; (b) first SRR, maintained to LRR; (c) PRR (verification matrix only), maintained to MCR; (d) PRR, complete at QR; (e) CDR, maintained to MCR.

**1.3** (A) design phase: 3–8 person-weeks, geometric mean 5; (B) integration and test: 21–78 person-weeks, geometric mean 40; (C) operations: 29 to more than 1500 person-weeks, geometric mean of 29 and 1500 is 209 (a lower bound, since the upper end is open).

**1.4** (a) Nine months = 274 days: CDR moves to 2025-12-16 and T0 to 2027-05-21. (b) The CDR-to-ORR interval of 462 days (15.2 months) must fall to 188 days (6.2 months), a 59 % compression. (c) Open answer; a credible response protects the QR content and re-plans the test campaign, and concludes that the slot is lost unless the slip is recovered before CDR.

**1.5** (a) logical decomposition and design solution definition (allocation of requirements to lower level); (b) configuration management; (c) product verification; (d) product validation; (e) interface management; (f) decision analysis; (g) product transition; (h) technical risk management; (i) technical assessment; (j) technical data management (with configuration management).

**1.6** Without SRR, the final technical specification is never released and the functional baseline is never fixed; without CDR, the final design, AIT planning and flight manufacturing are never released and the design baseline is never fixed; without QR and AR, nobody confirms that the verification record is complete or authorises delivery, and the as-built baseline is never checked against the design; without ORR, operations readiness and the ground segment are never accepted; without CRR and ELR, hand-over and disposal configuration are never decided. A minimum addition is a combined SRR/PDR, a CDR, and a combined AR/ORR, with the CRR and ELR kept as short in-orbit reviews.

---

## References

- [ECSS-E-ST-10] ECSS, *Space engineering — System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017.
- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, ESA-ESTEC, 6 March 2009.
- [NASA-SEH] Hirshorn, S. R., Voss, L. D. & Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NASA, 2017 (NTRS 20170001761).
- [NPR-7120] NASA, *NASA Space Flight Program and Project Management Requirements*, NPR 7120.5F w/Change 3, effective 3 August 2021.
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D (w/Change 2), Office of the Chief Engineer, effective 5 July 2023.
- [STECKLEIN-2004] Stecklein, J. M., Dabney, J., Dick, B., Haskins, B., Lovell, R. & Moroney, G., "Error Cost Escalation Through the Project Life Cycle", 14th Annual INCOSE International Symposium, Toulouse, 19–24 June 2004, JSC-CN-8435 (NTRS 20100036670).
