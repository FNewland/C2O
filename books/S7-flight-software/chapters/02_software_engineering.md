# Chapter 2 — Software Engineering for Space

> **Recommended background.** ECSS-E-ST-40C Rev.1 (*Software*) and ECSS-Q-ST-80C Rev.2 (*Software product assurance*), both of 30 April 2025 and free after registration at ecss.nl; NASA NPR 7150.2D (*NASA Software Engineering Requirements*) and NASA-STD-8739.8B (*Software Assurance and Software Safety Standard*), both United States government works. From this series, D2, *Space Systems Engineering*, for the system life cycle, reviews and configuration management that this chapter specialises to software.

Flight software cannot be inspected after launch except through the telemetry it chooses to produce, and it cannot be repaired except by itself, through the upload path it implements. A defect that escapes to orbit is found by its consequences. The space software standards exist to make escapes rare and to make the ones that happen recoverable: they ask for requirements that can be traced to tests, designs that can be reviewed, verification whose rigour grows with the harm a failure can do, and a configuration record good enough to rebuild the exact binary that flies. This chapter describes the ECSS software standards and their NASA counterparts, shows how software is classified by criticality and what each class demands, tailors the process for a three-person CubeSat team without losing traceability, sets up configuration management for EOSAT-1's OBSW and its database, and gives a method for qualifying software that the team did not write.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Explain the ECSS-E-ST-40C Rev.1 software life cycle, its reviews and its main documents, and map them to NASA NPR 7150.2D.
2. Classify software by criticality (ECSS-Q-ST-80C Rev.2 categories, NASA classes) and state what each category demands.
3. Tailor the process for a small team and a CubeSat without losing traceability.
4. Set up configuration management and a software development plan for EOSAT-1's OBSW.
5. Decide how to qualify reused software such as an RTOS, a framework or simulator code.

---

## 2.1 Why process matters for code that cannot be reached

Flight software differs from most other software in how it runs, fails and is maintained. It runs once, in an environment that cannot be fully reproduced on the ground: radiation upsets, thermal extremes, a degraded battery, a sequence of events nobody planned. Its failures are expensive, because the spacecraft is the only copy of the system and the software is the part that decides what the spacecraft does when something goes wrong. And it is maintained remotely, through a narrow link, by people who cannot see the processor.

The accident record makes the point repeatedly. ESA's inquiry board for the first Ariane 5 flight found that software reused from Ariane 4 raised an exception on a data conversion that had been left unprotected, and the exception handling shut down both inertial reference units, which were working correctly [ARIANE501]. The board's account is about process: the reused code was never revalidated against the new trajectory, and the decision to leave the conversion unprotected had been justified for Ariane 4 and never revisited. NASA's Mars Climate Orbiter board found that a ground software product delivered impulse data in English units where the interface specified metric units [MCO]. Neither failure needed a clever bug. Each needed a gap in the chain from requirement to verification, and each would have been caught by a check the process should have demanded.

Process therefore has a specific job in this volume. It ensures that every requirement on EOSAT-1's OBSW has a test or analysis that shows it is met, that the rigour of that evidence matches the consequence of failure, that reused code is revalidated in its new context, and that the configuration in orbit is known to the octet.

---

## 2.2 The ECSS software standards

### 2.2.1 ECSS-E-ST-40C Rev.1: processes and reviews

ECSS-E-ST-40C Rev.1, issued in April 2025 and replacing the 2009 edition, is the engineering standard for space software [ECSS-E-40]. It defines the software life cycle as a set of processes, each with activities, expected outputs and the review at which those outputs are assessed. The processes are: the software-related system requirements process, by which the system level allocates requirements to software; software management; requirements and architecture engineering; design and implementation engineering; validation; delivery and acceptance; verification, which runs alongside all the others; operation; and maintenance.

The standard ties these to the project reviews of ECSS-M-ST-10C and adds software-specific ones.

- **System requirements review (SRR).** The requirements baseline, the customer's statement of what the software must do, is agreed.
- **Preliminary design review (PDR).** The technical specification (the supplier's software requirements and interface specifications) and the architecture are agreed. ECSS-E-ST-40C names the first part the software requirements review (SWRR), which may be held separately and earlier.
- **Critical design review (CDR).** The detailed design, the code and the unit and integration test results are assessed; the detailed design review (DDR) may be held separately.
- **Test readiness reviews (TRR) and test review boards (TRB).** Before and after each formal test campaign.
- **Qualification review (QR).** The software is shown to meet its technical specification and requirements baseline.
- **Acceptance review (AR).** The customer accepts the software for use.

The expected outputs are grouped into files: the requirements baseline, the technical specification, the design definition file, the design justification file (verification and validation evidence), the management file, the maintenance file, the operational file and the product assurance file. Each file is made of documents defined by document requirements definitions (DRDs) in the standard's annexes: among them the software requirements specification, the interface control document, the software design document, the software development plan, the verification and validation plans and reports, the release document and the user manual. Figure 2.1 places the reviews on the familiar V.

![Figure 2.1](figures/out/fig_s7_02_1_vmodel.png)

**Figure 2.1** — The software V-model with the reviews of ECSS-E-ST-40C Rev.1. Each activity on the right verifies or validates the product on the left at the same level; the review under each box is where its output is assessed.

*[Source: ECSS-E-ST-40C Rev.1 software life cycle and reviews; figures/scripts/fig_s7_02_1_vmodel.py]*

On a small project the document list matters less than two features of the standard. One is the separation of verification (did we build the product right, checked activity by activity) from validation (did we build the right product, checked against the requirements baseline and the technical specification). The other is that the standard is written to be tailored: a project selects the clauses that apply, records the selection in a compliance matrix and agrees it with the customer. Section 2.5 does this for EOSAT-1.

### 2.2.2 ECSS-Q-ST-80C Rev.2: software product assurance

ECSS-Q-ST-80C Rev.2, issued with E-40 Rev.1, is the product assurance standard [ECSS-Q-80]. Where E-40 says what engineering activities produce, Q-80 says how the project assures that the products are fit: the software product assurance plan, the criticality classification that sets the rigour of everything else, coding standards, metrics, nonconformance handling, the handling of reused software, and the independence of verification. It defines four software criticality categories, A to D, in terms of the consequence of the software's failure: catastrophic, critical, major, and minor or negligible. The category of each component then selects which requirements of E-40 and Q-80 apply and how strictly. Structural coverage targets, the degree of independence in verification and validation, and the depth of the software dependability and safety analyses all rise with category. Section 2.4 classifies EOSAT-1's components and Chapter 15 sets the coverage targets that follow.

### 2.2.3 The handbooks

Four ECSS handbooks support the two standards; they give guidance and do not add requirements.

- ECSS-E-HB-40A, the software engineering handbook, explains how to apply E-40, including architecture and design practice [ECSS-E-HB-40].
- ECSS-E-HB-40-01A, the agile software development handbook, shows how iterative development fits the E-40 reviews [ECSS-E-HB-40-01].
- ECSS-Q-HB-80-01A, on reuse of existing software, gives the questions a project asks of software it did not develop [ECSS-Q-HB-80-01].
- ECSS-Q-HB-80-03A Rev.1, on software dependability and safety, describes software FMECA, software fault tree analysis and the criticality analysis that leads to the category of each component [ECSS-Q-HB-80-03]. ECSS-Q-HB-80-04A covers software metrics [ECSS-Q-HB-80-04].

---

## 2.3 The NASA framework

### 2.3.1 NPR 7150.2D and software classes

NASA's software engineering requirements are in NPR 7150.2D, effective 8 March 2022 [NPR-7150]. Its requirements carry identifiers of the form SWE-nnn, and an appendix states which apply to each software class. The classes are defined in Appendix D by the software's role. Class A is human-rated space software. Class B is non-human space-rated software needed for primary mission objectives, together with software for large-scale aeronautics vehicles. Class C covers mission support software and software for secondary objectives, and its examples include CubeSat and SmallSat mission software. Class D is basic science, engineering design and research software, Class E design concept and research software, and Class F general-purpose business and IT software. Low-cost, non-primary, university-supplied instruments are named among the exclusions from Class B. NASA's handbook, NASA-HDBK-2203, gives the rationale and guidance for each SWE requirement online [NASA-SWEHB].

### 2.3.2 NASA-STD-8739.8B: assurance, safety and IV&V

NASA-STD-8739.8B is the software assurance and software safety standard [NASA-8739.8]. It assigns the assurance tasks that run beside the engineering tasks of NPR 7150.2D, and it contains the criteria by which software is determined to be safety-critical: software that can cause or contribute to a hazard, that controls or mitigates a hazard, or that detects and reports hazardous conditions. The determination is made per component and adds requirements regardless of class. The same standard covers independent verification and validation (IV&V), which NASA performs through its IV&V facility for projects that meet its selection criteria; a CubeSat mission of EOSAT-1's kind would not normally receive it.

### 2.3.3 Mapping ECSS categories to NASA classes

The two systems classify by different properties, so any mapping is approximate. ECSS categories follow the consequence of a component's failure; NASA classes follow the role of the software in the mission, with safety-criticality determined separately. A NASA Class B flight program may contain components that ECSS would place in categories B, C and D. Figure 2.2 shows the correspondence used in this volume and where EOSAT-1's components fall.

![Figure 2.2](figures/out/fig_s7_02_2_class_map.png)

**Figure 2.2** — ECSS-Q-ST-80C Rev.2 software criticality categories (by consequence of failure) beside NPR 7150.2D software classes (by role), with the number of EOSAT-1 OBSW components placed in each category by worked example 2.1. The lines show the usual correspondence; it is approximate because the two schemes classify different properties.

*[Source: ECSS-Q-ST-80C Rev.2; NPR 7150.2D Appendix D; analysis/ch02_criticality.py; figures/scripts/fig_s7_02_2_class_map.py]*

For a NASA CubeSat, Class C applies to the flight software as a whole, and the safety-critical determination of NASA-STD-8739.8B then raises the rigour for the components that control hazards. An ECSS project instead assigns a category to each component from the start. In practice the two routes converge: the safe-mode chain gets the most rigour, housekeeping and data handling get less.

---

## 2.4 Criticality analysis

### 2.4.1 From system FMECA to software criticality

Software has no failure modes of its own in the hardware sense; it fails when it does the wrong thing, does nothing, or does the right thing at the wrong time. Criticality analysis therefore starts at the system. The system FMECA (ECSS-Q-ST-30-02C) lists the functions whose failure has severe consequences [ECSS-Q-30-02]; the software criticality analysis of ECSS-Q-HB-80-03A asks, for each software component, which of those functions it implements or can disturb, and takes the worst consequence as its category [ECSS-Q-HB-80-03].

The analysis becomes usable with the following rules.

1. **Classify by worst credible consequence with no other failure.** A component whose failure alone can lose the mission is category B on an uncrewed spacecraft. Category A is reserved for consequences that are catastrophic in the ECSS sense, which includes loss of life; EOSAT-1 has no such hazard.
2. **Account for propagation.** A low-category component that can corrupt the memory or starve the processor time of a high-category one takes the higher category, unless partitioning prevents the interference. On a single processor without memory protection between tasks, this rule pulls most of the OBSW up.
3. **Credit hardware mitigation explicitly.** If an independent hardware function (a watchdog in logic, a thermostat, a current limiter) bounds the consequence of a software failure, the software category may be lowered, and the hardware function becomes part of the safety argument.

### 2.4.2 EOSAT-1 classification

The configuration gives evidence for which components sit on the safe-mode chain. `fdir/fault_propagation.yaml` defines 9 fault cascades, of which 7 cascade entries command a subsystem into safe mode; the safe-mode OBCP (`obcp/02_safe_mode_entry.yaml`) has 5 steps dispatching S8 functions 83, 16, 20, 20 and 0; and of the 30 S19 rules, 3 command a mode change directly (ea 2004, AOCS attitude error to COARSE_SUN; ea 3003, OBC overtemperature to SAFE; ea 5004, CPU overload to SAFE).

> **Worked example 2.1. Criticality classification of EOSAT-1's OBSW components**
>
> *Inputs.* `fdir/fault_propagation.yaml` (cascades and their actions); `obcp/02_safe_mode_entry.yaml`; `monitoring/s19_rules.yaml`; `manual/08_fdir.md` §3 (the safe-mode sequence); extension E-4.
>
> *Method.* List the OBSW components. For each, state the worst consequence of its failure with no other failure, mark whether it is on the chain that detects a fault and reaches the safe configuration, and assign the ECSS-Q-ST-80C Rev.2 category by consequence.
>
> *Result.* Table 2.1.
>
> **Table 2.1** — Software criticality categories of EOSAT-1's OBSW components.
>
> | Component | Worst consequence of failure | Safe-mode chain | Category |
> |---|---|---|---|
> | Boot loader (PROM) | spacecraft cannot boot or be recovered | yes | B |
> | TC decoding and acceptance (S1 path) | spacecraft cannot be commanded | yes | B |
> | Watchdog servicing | hang not detected, or healthy software reset in a loop | yes | B |
> | S12 on-board monitoring | fault not detected, safe mode not entered | yes | B |
> | S19 event-action dispatcher | wrong or missing autonomous response | yes | B |
> | OBCP engine (S18) running OBCP 2 | safe-mode sequence not executed | yes | B |
> | Mode manager (OBC_SET_MODE, safe mode) | safe configuration not reached | yes | B |
> | EPS load-shed control | battery exhausted | yes | B |
> | AOCS application (control law) | loss of attitude, power and thermal at risk | yes | B |
> | Time management (S9) | wrong time tags and schedule timing | no | C |
> | S11 time-based schedule | planned activity missed or misplaced | no | C |
> | Housekeeping (S3) | telemetry lost or wrong for a period | no | C |
> | Packet stores (S15) and dump | stored data lost | no | C |
> | Memory management (S6) | patch fails or corrupts a region (guarded by checks) | no | C |
> | Payload control | imaging lost | no | C |
> | Large-data transfer (S13) | image downlink delayed | no | D |
>
> Of 16 components, 9 are category B (56.2 %), 6 category C and 1 category D.
>
> *Check.* Every component marked on the safe-mode chain is category B, and no component is category A; both checks in the script pass.
>
> *Sanity check.* The split matches extension E-4 (boot loader, FDIR and safe-mode chain, TC path and watchdog in B; the rest in C) with two additions argued here: the AOCS control law, because COARSE_SUN pointing is what keeps the safe mode power-positive, and EPS load shed, because it is the action that protects the battery. Rule 2 of §2.4.1 then raises a question the table does not settle: on a single processor without memory partitioning, a category C component that overruns its stack can corrupt a category B one. Either the RTOS configuration provides isolation (Chapter 4) or the C components are developed to category B rules.

*[Source: analysis/ch02_criticality.py; extension E-4; ECSS-Q-ST-80C Rev.2 category definitions]*

The configuration's own history shows why the S19 dispatcher belongs in category B. Rule ea 2004 commands AOCS mode 3, COARSE_SUN; the comment beside it records that, without its argument byte, the same rule commanded mode 0, AOCS off (`monitoring/s19_rules.yaml`). A one-octet omission in a table turned the response to a large attitude error into switching attitude control off. Category B rigour requires that the table be reviewed against its requirements and that each rule be tested to its effect; either step would have caught the omission.

---

## 2.5 Tailoring for small missions

### 2.5.1 What can be merged, what cannot be dropped

Tailoring removes or merges requirements that do not add value for a given project, and records why. ECSS-E-ST-40C Rev.1 expects it [ECSS-E-40], and so does NPR 7150.2D through its class-based applicability and its tailoring provisions [NPR-7150]. For a team of three building a 6U spacecraft, what can be merged is mostly paperwork; what cannot be dropped is evidence.

**Can be merged.** Documents with the same author and audience: the development plan, configuration management plan, verification plan and product assurance plan become one software development plan with chapters for each. Reviews that fall close together: the SWRR with the system PDR, the DDR with the CDR, the QR with the AR on a protoflight model. Requirements and interface specifications in one document, with the database (XTCE) standing in for most of the telemetry and telecommand interface definition.

**Cannot be dropped.** A requirements baseline that the customer (here the mission owner and operations team) has agreed. Traceability from each requirement to its verification. A criticality analysis, because it decides where the limited test effort goes. Configuration control of everything that flies or is used to verify what flies. Independent review of the category B code, even if independence means a member of another subsystem team. Regression testing of every change before upload. A record of known defects at each release.

### 2.5.2 Agile within ECSS

ECSS-E-HB-40-01A describes how an agile process fits the E-40 reviews [ECSS-E-HB-40-01]. The idea is to keep the reviews as the points where the customer agrees a baseline, and to run short iterations between them, each of which ends with working, tested software and updated documentation. The requirements baseline is agreed at SRR as for any project; the technical specification grows by increments, each increment's requirements being reviewed as it is planned; and the design justification file is filled continuously by the automated test results of each iteration. For a CubeSat team this suits the reality that requirements on the OBSW firm up as the subsystems mature. The risk is that the documentation lags the code; the defence is to make the documentation an output of the build, as EOSAT-1 does for its database (§2.6.2).

> **Worked example 2.2. A tailored review plan and document tree for a three-person OBSW team**
>
> *Inputs.* The E-40 reviews of §2.2.1; the files and documents of the standard; the agile guidance of ECSS-E-HB-40-01A; EOSAT-1's model philosophy (protoflight model plus an engineering model for avionics, series baseline); the criticality split of Table 2.1.
>
> *Method.* Merge reviews that fall close together; merge documents with the same author and audience; keep every artefact that carries verification evidence; then check that every review has its entry products.
>
> *Result.* Table 2.2.
>
> **Table 2.2** — Tailored software reviews and their entry products for EOSAT-1.
>
> | Review | Held with | Entry products |
> |---|---|---|
> | SRR | system SRR | requirements baseline (OBSW requirements, operations needs, interface requirements to subsystems); criticality analysis, first issue |
> | SWRR + PDR | system PDR | software requirements specification with trace to the baseline; architecture (task set, Chapter 3; framework and boot chain, Chapter 4); software development plan; database first issue; resource budgets (Chapter 1) |
> | DDR + CDR | system CDR | design document; code of category B components with review records; unit and integration test results; updated budgets measured on the engineering model; validation specification |
> | TRR / TRB | before and after each validation campaign | validation procedures; test configuration (build identifier, database version, simulator version); results and nonconformance reports |
> | QR + AR | protoflight acceptance | validation report against specification and baseline; coverage report; known-defects list; release document; user manual input to O1 |
>
> *Check.* Each review in the table lists the product that the next review assesses: the baseline at SRR is traced in the specification at PDR, the specification is verified by the tests at CDR, and the tests are summarised in the validation report at QR and AR. No E-40 review is dropped; four pairs are merged. The documents shrink to a plan, a specification, a design document, the database, a validation specification and report, and a release document, plus the test records that a build produces automatically.
>
> *Sanity check.* Each merged pair occurs within weeks of the other on a CubeSat schedule, so merging loses no information; the protoflight model philosophy already merges qualification and acceptance at system level.

*[Source: ECSS-E-ST-40C Rev.1; ECSS-E-HB-40-01A; EOSAT-1 series baseline (model philosophy)]*

---

## 2.6 Configuration management of software

### 2.6.1 Baselines, versions and builds

Configuration management makes it possible to answer, at any moment, three questions: what exactly is in orbit, what exactly was tested, and are they the same. For software the configuration items are the source code, the build scripts and the version of every tool in the chain (compiler, linker, libraries), the on-board tables and procedures, the database, the test procedures and their results, and the released binary with its checksum. A build is reproducible when the same configuration produces a bit-identical binary; without that property, a fix cannot be tested on exactly the image that will fly.

EOSAT-1 exposes its software identity in telemetry: the parameter `sw_version` (0x030B) reports the version of the running image, 0x0100 in the simulator's model, and the boot loader reports its own version in the beacon (`manual/04_obdh.md` §3.2). The ground compares this value with the version it expects before any operation that depends on the software, such as a memory load addressed to a known location. Figure 2.3 shows the flow from change request to a confirmed image in orbit.

![Figure 2.3](figures/out/fig_s7_02_3_cm.png)

**Figure 2.3** — Configuration management flow for EOSAT-1's OBSW, from a change request (software problem report or nonconformance report) to an image uploaded into `app_b`, checked, selected and confirmed by its `sw_version` telemetry. The items under control are listed below the flow.

*[Source: ECSS-E-ST-40C Rev.1 configuration management and delivery; `subsystems/obdh.yaml` (sw_version 0x030B); `memory/memory_map.yaml`; figures/scripts/fig_s7_02_3_cm.py]*

The last step, select and boot, needs a telecommand that EOSAT-1's catalogue does not have: there is no way to tell the boot loader to start image B. Extension E-7 proposes one, `OBC_SELECT_IMAGE`, with a CRC check and fallback; Chapter 11 develops it.

### 2.6.2 The database as a configuration item

The telemetry and telecommand database defines every packet, parameter, calibration and command argument. It is used by the OBSW (to build packets), by the ground (to decode them and to build commands) and by the tests (to check both). If the three copies diverge, the spacecraft and the ground disagree about what the octets mean, which is the Mars Climate Orbiter failure in another form [MCO].

EOSAT-1 holds its database as YAML catalogues in `sim/configs/eosat1/` and generates an XML Telemetric and Command Exchange (XTCE) file from them with `sim/tools/generate_xtce.py`. XTCE is the Object Management Group's format for exchanging such databases, which CCSDS also publishes [XTCE-OMG], and ECSS-E-ST-70-31C defines the monitoring and control data the ground needs [ECSS-E-70-31]. The generated file carries a header version string that includes the source revision (`xtce/eosat1.xml`, `Header version="1.0+…"`), so a ground system can check that the database it loaded was generated from the same configuration as the software under test. Making the database a single source from which the flight tables, the ground definitions and the test vectors are all generated is the most effective configuration management measure a small team can take; Chapter 6 shows how.

---

## 2.7 Reuse and qualification of existing software

Most small-spacecraft OBSW is built on software the team did not write: an RTOS, a framework, drivers from the processor vendor, libraries. ECSS-Q-ST-80C Rev.2 requires that such software be assessed for its suitability in the new context and the result recorded [ECSS-Q-80], and ECSS-Q-HB-80-01A gives the method [ECSS-Q-HB-80-01]. The questions fall into five groups.

1. **Functional fit.** Does the software do what the new requirements need, and nothing that could interfere with them? Which of its features will be used, and which disabled?
2. **Documentation and evidence.** Are its requirements, design, test cases and results available? What coverage did its tests achieve, and on which configuration?
3. **Context.** Was it used before on the same processor, compiler and configuration? What changes in the new context (as Ariane 501 showed, a new trajectory is a new context [ARIANE501])?
4. **Configuration and maintenance.** Is the exact version identifiable and buildable? Who fixes defects, and how are fixes delivered?
5. **Licence and export.** May it be used, modified and distributed under the project's terms? Is any part export-controlled?

The answers decide what the project must add: missing tests, a coverage measurement on the target, a review of the parts used, a restriction on features. The result is recorded in a software reuse file.

> **Worked example 2.3. Reuse assessment of RTEMS and NASA cFS for EOSAT-1**
>
> *Inputs.* The five question groups above; RTEMS documentation [RTEMS-DOC]; the cFS bundle repository and the GSFC capability page [CFS, CFS-ETD]; extension E-2 (RTEMS on a LEON3FT); the criticality split of Table 2.1.
>
> *Method.* Answer each group for each product from its public documentation; state what the EOSAT-1 project must add.
>
> *Result.* Table 2.3.
>
> **Table 2.3** — Reuse assessment of RTEMS and cFS for EOSAT-1 (summary of the software reuse file).
>
> | Question group | RTEMS (kernel, BSP for LEON3) | cFS (cFE, OSAL, PSP, selected apps) | EOSAT-1 must add |
> |---|---|---|---|
> | Functional fit | tasks, rate-monotonic manager, semaphores with priority inheritance, timers; EOSAT-1's declared OS (`04_obdh.md` §2.1) | software bus, executive, events, time, tables; apps covering several PUS services (Chapter 4) | list of features used; disable unused managers; PUS adaptation layer for cFS |
> | Documentation and evidence | user, classic API, BSP and software engineering manuals published | open repositories with requirements and tests per component | coverage of the used parts on the target at category B for kernel services on the safe-mode chain |
> | Context | LEON BSPs are part of the RTEMS distribution | OSAL supports Linux, RTEMS, VxWorks and QNX; used on more than 40 missions per GSFC | integration tests of the exact RTEMS release, compiler and BSP configuration |
> | Configuration and maintenance | versioned releases (6.3 listed) | versioned bundle (7.0.1) | pin versions; mirror sources; record toolchain in the build |
> | Licence and export | open-source licence; check terms for the BSP and libraries | Apache-2.0 | licence review; export screening (L1) |
>
> *Check.* Each question group has an answer and an action for each product; the actions concentrate on target-specific evidence, which neither product can supply for EOSAT-1's exact configuration.
>
> *Sanity check.* The heritage claims rest on the projects' own published statements [CFS-ETD, RTEMS-DOC] and do not replace verification on the target; ECSS-Q-HB-80-01A treats previous use as evidence to be weighed, never as qualification by itself.

*[Source: ECSS-Q-HB-80-01A; RTEMS-DOC; CFS; CFS-ETD]*

The simulator raises the reuse question from the other direction. Its Python service dispatcher implements EOSAT-1's TC acceptance, S1 reporting and S6 memory service, and it has been tested by 358 test files and by operators flying procedures. It is tempting to treat it as a reference for flight code. It is a good reference for behaviour (what the OBSW must do in each case) and a poor one for implementation: it runs on a desktop operating system, allocates memory freely, and its timing has nothing to do with a LEON3. Problem 2.5 asks you to argue the case.

---

## Summary

Space software standards exist because flight software is used in an environment that cannot be reproduced, fails expensively and is maintained remotely. ECSS-E-ST-40C Rev.1 defines the software processes and their reviews (SRR, PDR with SWRR, CDR with DDR, TRR and TRB, QR, AR) and the files of documents each produces; ECSS-Q-ST-80C Rev.2 adds product assurance and the four criticality categories, A to D by consequence of failure, that set the rigour of everything else. NASA's NPR 7150.2D classifies software by role into classes A to F, places CubeSat mission software in Class C, and relies on NASA-STD-8739.8B to raise the rigour of safety-critical components.

Criticality analysis starts from the system FMECA, takes the worst consequence of each component's failure, accounts for propagation between components and credits independent hardware mitigation. For EOSAT-1, 9 of 16 components are category B, all of them on the safe-mode chain, and the lack of memory partitioning on a single processor argues for developing the rest to the same rules or isolating them. A three-person team can merge four pairs of reviews and most of the planning documents, but it cannot drop the baseline, the traceability, the criticality analysis, configuration control, independent review of category B code or regression testing. Reused software is assessed for functional fit, evidence, context, maintenance and licence, and the evidence it lacks on the target is added by the project.

---

## Problems

**2.1** A 3U CubeSat carries an attitude determination task, a beacon generator, a camera driver, a deployment timer for its antenna and a file system for images. Classify each component in an ECSS-Q-ST-80C Rev.2 category, giving the worst consequence of its failure and stating any hardware mitigation you credit.

**2.2** Draft the table of contents of a single software development plan for EOSAT-1 that merges the development, configuration management, verification and product assurance plans. For each chapter, name the E-40 or Q-80 subject it covers.

**2.3** Suppose the author decides that EOSAT-1's FDIR chain is category C. List what changes in verification (Chapter 15), in review and in the safety argument, and state what evidence you would then need to show that a category C defect cannot prevent safe-mode entry.

**2.4** Build a requirement-to-test trace for three S12 requirements of your own on EOSAT-1 (for example, on the battery state-of-charge monitor). Give each requirement an identifier, its parent in the baseline, its verification method and the test that verifies it.

**2.5** Argue for or against reusing the simulator's Python service dispatcher (`service_dispatch.py`) as flight code on a Linux payload processor. Use the five question groups of §2.7 and say what would have to be added.

**2.6** Map the ECSS-E-ST-40C Rev.1 software reviews of Figure 2.1 to the NASA life-cycle reviews of a Class C project, and say where the mapping is weakest.

**2.7** In Table 2.1, 9 of 16 components are category B. If memory partitioning between tasks were available and the six category C components and one category D component were isolated, what share of the components would need category B rigour? If partitioning is not available and rule 2 of §2.4.1 is applied, what share?

---

## Answers

**2.1** Open answer. A defensible set: attitude determination C (degraded pointing, no loss of mission on a 3U without propulsion) unless the power budget depends on pointing, then B; beacon generator B if it is the only telemetry before the radio is commissioned, else C; camera driver C; antenna deployment timer B (failure prevents all communication) unless a hardware timer independently deploys, in which case C with the hardware credited; image file system C, or B if it shares memory with category B code without protection.

**2.2** Open answer. Typical chapters: organisation and responsibilities (Q-80 management); life cycle and reviews (E-40 management, tailored as Table 2.2); development environment and toolchain (E-40, configuration items); standards and rules for coding (Q-80); configuration and change management (E-40, Q-80); verification and validation approach by category (E-40 verification and validation, Q-80 coverage); reuse (Q-80, ECSS-Q-HB-80-01A); nonconformance and problem reporting (Q-80); delivery and maintenance (E-40).

**2.3** Coverage targets drop to the category C level; independence of verification may be relaxed; the FDIR tables may be reviewed to category C rules. The safety argument must then show that the hardware (independent watchdog, current limiters, thermostats) bounds the consequence of an FDIR failure, or that safe mode is also reached by a path that does not use the FDIR software, such as the boot loader after a watchdog reset.

**2.4** Open answer. Example: OBSW-MON-010 (parent: operations need for autonomous battery protection) "The OBSW shall raise event 0x0102 within 3 cycles of `eps.bat_soc` falling below 10 %", method T, verified by a SIL test that drives the SoC through the threshold and checks event and timing.

**2.5** Open answer. Against: no evidence of timing or memory behaviour on the target; dynamic allocation and an interpreter on the critical path; the tests verify behaviour against a model and not on the target; category B functions would need coverage and review the code was not developed for. For: behaviour well tested, readable, and Linux payload processors run Python. A defensible position is to reuse its behaviour as the specification and its tests as validation cases, and to reimplement for flight.

**2.6** SRR maps to the project SRR; PDR (with SWRR) to the PDR; CDR (with DDR) to the CDR; TRR and TRB to the test readiness reviews of the integration phase; QR and AR together correspond approximately to the system acceptance and the operational and flight readiness reviews. The mapping is weakest at QR, which NASA has no single equivalent for, and at the SWRR, which NASA covers inside the project's own software reviews.

**2.7** With isolation: 9/16 = 56.2 % (unchanged; the category B components are the same). Without isolation and with rule 2 applied to every component that shares the processor and memory: 16/16 = 100 %.

---

## References

Keys refer to `SOURCES.md`, where each entry gives the full citation, URL and date checked.

- [ECSS-E-40] ECSS-E-ST-40C Rev.1, *Software*, 30 April 2025.
- [ECSS-Q-80] ECSS-Q-ST-80C Rev.2, *Software product assurance*, 30 April 2025.
- [ECSS-E-HB-40] ECSS-E-HB-40A, *Software engineering handbook*, 11 December 2013.
- [ECSS-E-HB-40-01] ECSS-E-HB-40-01A, *Agile software development handbook*, 7 April 2020.
- [ECSS-Q-HB-80-01] ECSS-Q-HB-80-01A, *Reuse of existing software*, 5 December 2011.
- [ECSS-Q-HB-80-03] ECSS-Q-HB-80-03A Rev.1, *Software dependability and safety*, 20 November 2017.
- [ECSS-Q-HB-80-04] ECSS-Q-HB-80-04A, *Software metrication handbook*, 30 March 2011.
- [ECSS-Q-30-02] ECSS-Q-ST-30-02C, *Failure modes, effects (and criticality) analysis*, 6 March 2009.
- [ECSS-E-70-31] ECSS-E-ST-70-31C, *Monitoring and control data definition*.
- [XTCE-OMG] Object Management Group, *XML Telemetric & Command Exchange Format (XTCE)*, Version 1.2 (the schema the EOSAT-1 generator writes), https://www.omg.org/spec/XTCE/1.2; Version 1.3, July 2025, is current, https://www.omg.org/spec/XTCE
- [NPR-7150] NASA, NPR 7150.2D, *NASA Software Engineering Requirements*, 2022.
- [NASA-8739.8] NASA-STD-8739.8B, *Software Assurance and Software Safety Standard*, 2022.
- [NASA-SWEHB] NASA-HDBK-2203, *NASA Software Engineering and Software Assurance Handbook*, Rev. C.
- [ARIANE501] ESA, "Ariane 501 — Presentation of Inquiry Board report", Press Release 33-1996.
- [MCO] NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 1999.
- [RTEMS-DOC] RTEMS Project, *RTEMS documentation*.
- [CFS] NASA GSFC, *core Flight System* bundle repository, v7.0.1.
- [CFS-ETD] NASA GSFC, "Core Flight System" capability page.
- From this series: D2, *Space Systems Engineering*.
