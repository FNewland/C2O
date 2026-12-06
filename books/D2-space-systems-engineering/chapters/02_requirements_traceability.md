# Chapter 2 — Requirements Engineering and Traceability after SRR

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 5 (requirement types, the shall convention, the NASA SEH Appendix C checklist, requirement levels, traceability rules and ATIR(D) verification methods) and Chapter 8 (budgets and Table 8.4). ECSS-E-ST-10C Rev.1, clause 5.2 and Annexes J, N and O; ECSS-E-ST-10-06C, clauses 6 to 8 and Annex A; NASA Systems Engineering Handbook, Appendix C.

*EOSAT-1, Monday 18 March 2024: system requirements review.* The board has the technical requirements specification in front of it: six mission requirements, fifteen system requirements, and below them the first subsystem, interface and operations requirements the team has derived in ten weeks of Phase B. Nine of them still carry a TBD or a TBC. One of them, the launch mass, is already broken by the design it describes. The board's task is to decide whether this set is good enough to freeze as the functional baseline, the reference against which every later design decision, test and waiver will be judged.

D1 Chapter 5 taught how to write a requirement and how to build a hierarchy from mission to component. This chapter starts where that left off, with a requirement set that already exists and must now be kept coherent for four years. It covers the structure of the specification tree and the technical requirements specification; the quality rules that keep a requirement verifiable through Phase C; allocation of requirements and budgets to subsystems, and the justification behind each allocation; traceability, measured by coverage and orphan metrics and tested against the configuration of the spacecraft itself; and the management of TBDs, TBCs and change. The running example is EOSAT-1's seed requirement set, 47 requirements kept as YAML in the volume's analysis folder and checked by a script on every run.

## Learning objectives

By the end of this chapter, you will be able to:

1. Structure a technical requirements specification to ECSS-E-ST-10-06C and a specification tree to ECSS-E-ST-10C Annex J.
2. Allocate system requirements to subsystems and interfaces, including budget allocations, and record the rationale in a requirements justification file.
3. Build and audit a requirements traceability matrix with upward, downward and verification traces, and compute its coverage and orphan metrics.
4. Manage TBD and TBC items and requirement change, and measure requirement volatility.
5. Trace a requirement to the configuration key that demonstrates it, and show the trace failing when the configuration drifts.

---

## 2.1 From the SRR baseline to the allocated baseline

### 2.1.1 Specification tree and requirement levels

A system requirement does not stay at system level. ECSS-E-ST-10C asks the system engineering function to derive, generate, control and maintain the requirements for the lower-level elements, to keep requirements consistent within and between levels, and to make sure each lower-level requirement has a justification [ECSS-E-ST-10]. The vehicle for this is the set of technical requirements specifications of the next lower products, organised in a specification tree. The specification tree DRD (ECSS-E-ST-10C Annex J) is short: a graphical decomposition from the system specification at the top to the lower-level product specifications, with recurrent products and products outside the supplier's responsibility identified, and the whole kept coherent with the product tree and the business agreement structure [ECSS-E-ST-10]. Requirements common to several lower-level products can be gathered into support specifications, such as general design and interface requirements, environmental, test or EMC specifications.

*[Source: ECSS-E-ST-10C Rev.1, §5.2.1, §5.2.3.1 and Annex J]*

The specification tree is part of the design definition file, and it is the structure on which traceability and internal interfaces are managed. Its shape should therefore follow the product tree closely. For EOSAT-1 the tree has five requirement classes, each with an identifier prefix that reflects its type, as ECSS-E-ST-10-06C recommends [ECSS-E-ST-10-06]:

- **MR** mission requirements, from the mission statement and the stakeholders (owner: the project);
- **SR** system requirements on the spacecraft as a whole, grouped by function (PL payload, PWR power, DV delta-V, DAT data, LNK link, MASS, AOCS, THM thermal, STR structure, RED redundancy, EOL end of life);
- **SSR** subsystem requirements, one group per subsystem specification (PL, OBC, EPS, TTC, AOCS, PROP, TCS, STR);
- **IR** interface requirements, between subsystems (EPS, PL, AOCS) and with external systems (TTC to ground, GS ground stations, LV launch vehicle);
- **OR** operations requirements, on behaviours the operators depend on.

Figure 2.1 draws the seed set as a tree. The subsystem column mixes SSR, IR and OR requirements because all three are allocated requirements at the same depth below the system level; the colour distinguishes them.

![Figure 2.1](figures/out/fig_d2_02_1_spec_tree.png)

**Figure 2.1** — EOSAT-1 seed requirement set as a tree. Lines run from each requirement to its parents; curved lines link requirements to parents in the same column. White boxes are audit findings of worked example 2A (an orphan, two childless system requirements and one requirement without a verification method). Orange tags mark items flagged TBD or TBC at SRR.

*[Source: analysis/ch02_requirements_metrics.py; figures/scripts/fig_d2_02_1_spec_tree.py]*

### 2.1.2 The technical requirements specification

The technical requirements specification (TS) is the document that carries a level of the tree. ECSS-E-ST-10-06C defines its purpose: to establish the intended purpose of a product, its constraints and environment, its operational and performance features for each situation of its life profile, and the permissible boundaries, in terms of requirements frozen for designing and developing the solution [ECSS-E-ST-10-06]. The DRD in its Annex A asks for, in order: the user's need, which puts the product into perspective with related products and recalls the needs of the higher-tier system; the selected concept; the life profile, which for a spacecraft runs through AIT, transport, launch-site preparation, launch, transfer, in-orbit operation and end of life; the environments and constraints of each life-profile situation; and then the requirements themselves.

*[Source: ECSS-E-ST-10-06C, Annex A]*

The same standard classifies requirements into types: functional, mission, interface, environmental, operational, human factor, integrated logistics support, physical, product-assurance-induced, configuration, design and verification requirements [ECSS-E-ST-10-06]. The classification matters less for its own sake than as a completeness check: a subsystem specification with no environmental, no verification and no configuration requirements is almost certainly missing something. The NASA SEH Appendix C validation checklist makes the same point with its own list, asking whether functional, performance, interface, environment, facility, transportation, training, personnel, operability, safety, security, appearance and design requirements have all been considered [NASA-SEH].

*[Source: ECSS-E-ST-10-06C, §6.2; NASA SEH Rev 2, Appendix C.4]*

For a project that keeps its requirements as data, the TS is a generated view. EOSAT-1's requirement set is a YAML list in which each entry carries an identifier, a level, the requirement text, its parents, its verification methods, its owner, any TBD or TBC flag with the review by which it must close, and a trace to the configuration key or analysis that shows compliance. A short script turns the list into the TS of any level, into the RTM, into the requirements justification file and into the verification control document. The planned C2O tool T1 `se_trace` (tools/TOOL_MAP.md) will do this for every volume; until it exists, `analysis/ch02_requirements_metrics.py` does it for this chapter.

---

## 2.2 Writing requirements that survive Phase C

### 2.2.1 Quality rules and how a tool checks them

ECSS-E-ST-10-06C clause 8 states the characteristics every technical requirement must have [ECSS-E-ST-10-06]:

- **performance**: described in quantifiable terms, with the method of determining the performance stated where needed to remove ambiguity;
- **justification**: justified, with the responsible entity identified;
- **configuration management and traceability**: under configuration control, traceable backwards to its source and forwards to its implementation;
- **ambiguity, uniqueness, identifiability**: unambiguous, unique, carrying a unique identifier;
- **singularity**: separately stated, never a combination of two requirements;
- **completeness**: self-contained;
- **verification**: verifiable by one or more approved methods;
- **tolerance**: with the tolerance specified for each parameter.

The standard then recommends performance wording over "how to" wording, positive complete sentences, the verbal forms "shall" for requirements, "should" for recommendations, "may" for permission and "can" for possibility, and it forbids 27 terms in a requirement, among them "and/or", "etc.", "goal", "relevant", "appropriate", "as far as possible", "optimize", "minimize", "maximize", "typical", "sufficient", "adequate", "small", "large" and "state of the art" [ECSS-E-ST-10-06].

*[Source: ECSS-E-ST-10-06C, §8.2–8.3]*

The NASA SEH Appendix C checklist overlaps these rules and adds a few of its own: "will" is reserved for facts or declarations of purpose, so a requirement in NASA usage never uses it; requirements are stated positively; TBD values are kept to a minimum, a best estimate marked "to be resolved" (TBR) with its rationale, owner and closure date being preferred; each requirement carries a rationale with its assumptions; and each statement has one subject and one predicate [NASA-SEH].

*[Source: NASA SEH Rev 2, Appendix C.1–C.4]*

Some of these rules can be checked by a program and some cannot. A script can find forbidden terms, count the occurrences of "shall", detect requirements with no number in them, flag likely compound statements, and test that every identifier is unique and every parent exists. It cannot tell whether a requirement is correct, necessary or feasible; those judgments stay with reviewers. SpaceCDF carries a rule set of this kind (`design/.../configs/requirement_rules.yaml`, used by its requirement quality service); the Chapter 2 script implements the ECSS forbidden-term list and four structural checks directly so that its results can be reproduced without a running server.

Run on the EOSAT-1 seed set, the checker flags 9 of the 47 requirements (Table 2.1). Six findings are real defects that a reviewer would raise as review item discrepancies. Three are false positives: requirements such as SR-RED-001 (cold redundancy of three units) and OR-003 (every procedure run on the simulator before ORR) contain no number and are still perfectly verifiable, by review of design and by demonstration respectively. A rule-based checker should therefore report findings for a person to disposition and never reject a requirement on its own.

**Table 2.1** — Quality findings on the EOSAT-1 seed set (worked example 2A).

| Requirement | Finding | Disposition |
|---|---|---|
| SR-STR-001 | forbidden term "adequate"; no quantified threshold | Defect. Replace by a first-frequency threshold from the launch service agreement (TBD, owner S1) |
| SSR-STR-001 | forbidden term "sufficient"; no quantified threshold | Defect. Derive a stiffness requirement once SR-STR-001 is quantified |
| SR-PL-003 | possible compound requirement (SNR and radiometric accuracy) | Defect. Split into SR-PL-003a (SNR ≥ 200 per band) and SR-PL-003b (radiometric accuracy 5 %) |
| MR-002 | possible compound requirement (altitude and inclination) | Defect at system level, accepted at mission level: the orbit is one design choice; split when traced to SR level |
| SSR-PL-002 | possible compound requirement (imaging and standby power) | Defect. Split into two power requirements with separate verification steps |
| SR-THM-001 | no quantified threshold | Defect. Reference the unit qualification ranges table (S2) as an applicable document |
| SR-RED-001 | no quantified threshold | False positive: verified by review of design |
| OR-003 | no quantified threshold | False positive: verified by demonstration on the simulator, 73 procedures |
| OR-004 | no quantified threshold | False positive: verified by demonstration and review |

*[Source: analysis/ch02_requirements_metrics.py, quality(); ECSS-E-ST-10-06C §8.3.3]*

### 2.2.2 Operations and disposal requirements: writing them before PDR

Requirements on operations and on disposal are the ones most often left until the design is fixed, because the people who will write them, operators and mission analysts, join projects late. ECSS-M-ST-10C lists the preparation of the space debris mitigation plan and the disposal plan among the Phase B tasks [ECSS-M-ST-10], and ECSS-E-ST-10C Table A-1 expects the debris mitigation plan at every review from MDR onward [ECSS-E-ST-10]. On the NASA side, decommissioning and disposal plans are baselined at the ORR [NPR-7123], which means their requirements must be stable well before it.

*[Source: ECSS-M-ST-10C §4.4.3.4.1; ECSS-E-ST-10C Rev.1 Table A-1; NPR 7123.1D §5.2.2.2]*

EOSAT-1's own history shows what happens otherwise. Its configuration first ruled that the spacecraft would have no deorbit capability, on decay figures computed at a 450 km orbit that the spacecraft does not fly; when the orbit was corrected to the 513 km of its two-line element set, natural decay at solar minimum rose to 14.2 years, beyond the 5-year rule, and a 34.3 m/s disposal burn had to be added (prop.yaml). Chapter 1 priced that change. In the requirement set it touches MR-004 (re-entry within 5 years), SR-DV-001 (ΔV capability), SR-EOL-001 (residual lifetime after disposal) and a new OR-004 (disposal burns and passivation commandable from any station). Written at SRR, those four requirements would have cost a few person-weeks. The operations requirements of the seed set follow the same logic: OR-001 (no transmission until 1800 s after separation), OR-002 (switch to the redundant transponder after 24 h without a valid telecommand) and OR-003 (every operations procedure validated on the simulator before ORR) are behaviours the operations team designs its cards around (O1, Chapters 7 and 12), and each has to be agreed while the flight software is still being specified.

---

## 2.3 Allocation and derived requirements

### 2.3.1 Functional and performance allocation

Allocation assigns each system requirement, with its verification methods, to the lower-level products that will meet it, and writes it into their specifications [ECSS-E-ST-10]. Functional allocation follows the function tree (D1 Chapter 6): the function "acquire image" goes to the imager, "store image" to the on-board computer's mass memory, "downlink image" to the S-band transponder. Performance allocation splits a numerical requirement among contributors, and produces *derived requirements*: requirements that no stakeholder asked for but that the design needs for a stakeholder requirement to be met.

*[Source: ECSS-E-ST-10C Rev.1, §5.2.3.5]*

The pointing chain of EOSAT-1 is a compact example. MR-001 asks for ocean-colour imagery; SR-PL-001 turns it into a ground sample distance of no more than 40 m, which the imager meets with 33.4 m. Holding that resolution on the ground needs a stable boresight, so the system engineer derives SR-AOCS-001: the attitude control shall hold the boresight within 0.10° (3σ) of the commanded attitude during imaging. That number is then split among the error sources: the control loop, the star tracker, the alignment between the imager and the star tracker, and thermal distortion. If errors are independent and of zero mean, their 3σ values combine as a root sum square,

$$\theta_{sys} = \sqrt{\sum_{i} \theta_i^2}$$

so a contributor that takes $\theta_1$ leaves $\sqrt{\theta_{sys}^2 - \theta_1^2}$ for the rest. EOSAT-1's NOMINAL mode has a closed-loop pointing error of 0.020° (1σ) in aocs.yaml, 0.060° at 3σ; against the 0.10° allocation the remaining contributors share $\sqrt{0.10^2 - 0.060^2} = 0.080°$, or 0.0566° each if two of them divide it equally (Problem 2.2). The subsystem requirement SSR-AOCS-001 records the control-loop share; the alignment and distortion shares become requirements on the structure and the thermal design.

### 2.3.2 Budget allocation as requirements

A technical budget is a requirement in disguise. ECSS-E-ST-10C asks the system engineering function to define, control and maintain every technical budget in terms of target, current status and trends, and to apportion and control budget requirements at all levels of the system decomposition [ECSS-E-ST-10]. Each line of an allocated budget is a requirement on a unit ("the on-board computer shall draw no more than 6.0 W"), and the sum of the allocations plus the margin the system engineer holds back must stay inside the system requirement. Chapter 7 treats budgets and margin policies in full; the worked example below shows the allocation step for power.

*[Source: ECSS-E-ST-10C Rev.1, §5.4.1.2]*

> **Worked example 2B. Allocating EOSAT-1's nominal-imaging power load**
>
> *Inputs.* The simulator's power tool `sim/tools/power_budget.py`, run as a separate process for the nominal-imaging profile at the worst-generation day (day 345 of the year, β = −31.2°): end-of-life orbit-average generation 45.1 W, orbit-average load 26.5 W, and the load split into power lines. ESA's maturity margins of 5, 10 and 20 % for catalogue, modified and new equipment [ESA-MARGIN], with categories assigned as in X-03: catalogue units (on-board computer, S-band receiver and transmitter) A, the integrated AOCS suite C, the custom imager and its focal-plane cooler D. ESA's 20 % system margin on power [ESA-MARGIN].
>
> *Method.* For each line, the maximum expected value is the current best estimate times one plus its maturity margin. The required generation under the ESA rule is the sum of MEVs times 1.20. The allocation ceiling available to units is the generation divided by 1.20; the difference between that ceiling and the MEV sum is the reserve the system engineer holds. Half of the reserve is distributed pro rata to the units as working allowance; half is kept at system level.
>
> *Result.* Table 2.2.

**Table 2.2** — EOSAT-1 nominal-imaging power allocation at PDR (worked example 2B).

| Power line | CBE (W) | Category | Maturity margin | MEV (W) | Allocation (W) |
|---|---|---|---|---|---|
| AOCS suite (NOMINAL mode) | 9.38 | C | 10 % | 10.32 | 11.80 |
| On-board computer | 6.00 | A | 5 % | 6.30 | 7.20 |
| S-band transmitter (pass duty) | 3.60 | A | 5 % | 3.78 | 4.32 |
| FPA cooler (duty-cycled) | 3.41 | D | 20 % | 4.09 | 4.68 |
| Imager (imaging 25 % of the orbit, standby otherwise) | 2.60 | D | 20 % | 3.11 | 3.56 |
| S-band receiver | 1.50 | A | 5 % | 1.57 | 1.80 |
| **Sum** | **26.49** | | **10.2 % (weighted)** | **29.18** | **33.4** |
| System reserve held by the system engineer | | | | | 4.2 |
| Allocation ceiling (45.1 W / 1.20) | | | | | 37.6 |

*[Source: analysis/ch02_power_allocation.py; sim/tools/power_budget.py --profile nominal_imaging]*

> The ESA rule requires 29.18 × 1.20 = 35.0 W of end-of-life generation against 45.1 W available, an excess of 10.1 W. The margin against capability is 41.2 % on current best estimates and 35.3 % on maximum expected values.
>
> *Sanity checks.* The six lines sum to 26.49 W against the tool's load of 26.47 W; the 0.01 W difference comes from the tool's own averaging of heater duty, and the heater lines themselves average below 0.01 W in this profile. In the limiting cases where every line is category A or every line category D, the MEV sum would be 27.8 W or 31.8 W; the weighted 29.2 W lies between. The required generation, 35.0 W, matches the independent estimate in NUMBERS.md 2.5, which assumed a 10 % mean maturity margin; the weighted value here is 10.2 %.
>
> *Reading.* Each allocation becomes a subsystem requirement (SSR-OBC-001 for the on-board computer, SSR-PL-002 and SSR-PL-003 for the imager and its cooler, SSR-TTC-002 for the transmitter). The reserve is the system engineer's to release, through the change process of Chapter 6, when a unit's estimate grows. The allocation covers nominal imaging only. Continuous imaging needs 46.1 W at the worst beta angle, more than the array delivers, and SR-PWR-002 closes that case with an operating rule that limits the imaging duty to 77.9 %.

*[Source: analysis/ch02_power_allocation.py; O1 numbers.json]*

### 2.3.3 The requirements justification file

Every allocated number needs a reason, and the reasons are lost faster than the numbers. The requirements justification file (RJF, ECSS-E-ST-10C Annex O) records them. It presents the rationale for the selected concept, the life profile and the environments and constraints of each life-profile situation, and then, for each technical requirement of the specification, its justified source, the entity responsible for it, the reason for the specified performance where several sources induce it, the justification of the quantified performance (the range, and the approach used to set the level: measurement, estimation, analysis), and the justification of the selected verification method [ECSS-E-ST-10]. For commercial off-the-shelf products the RJF includes a compliance matrix between the product's characteristics and the requirements. At the top of the customer–supplier chain the RJF is a document in its own right; at lower levels it may be part of the design justification file.

*[Source: ECSS-E-ST-10C Rev.1, Annex O]*

In a requirement set kept as data, the RJF is a set of fields on each requirement: `source` (the parent requirement, a standard, a launch provider document or an analysis), `owner`, `rationale`, `basis` (how the number was set) and `method_rationale`. For EOSAT-1's SR-DAT-001, the justification would read: source MR-005 (delivery within 24 h); performance 300 s, chosen as two-thirds of the 449 s mean pass so that housekeeping and commanding fit in the rest; basis the image size in payload.yaml and the HIGH rate in ttc.yaml; method analysis, then demonstration on the simulator. Writing the basis down is what exposes a weak one, as §2.5.3 shows for this very requirement.

---

## 2.4 Traceability

### 2.4.1 The requirements traceability matrix

ECSS-E-ST-10C requires forward and backward traceability of every requirement to its sources, to the lower-level requirements, to changes in the design that modify requirements, and to its verification close-out, documented in the verification control document [ECSS-E-ST-10]. The requirements traceability matrix (RTM, Annex N) holds the relationships between a product's requirements and the apportioned requirements of its lower-level elements. Its rules are precise. The RTM lists every technical requirement of the product's specification and every lower-level element with its requirements, using identical identifiers. Each requirement of the product *shall* be linked to at least one requirement of a lower-level element. Each lower-level requirement *should* be linked to a requirement of the product, and one that is not must be justified, with its retention or removal agreed between customer and supplier [ECSS-E-ST-10].

*[Source: ECSS-E-ST-10C Rev.1, §5.2.2 and Annex N]*

The asymmetry between "shall" and "should" is deliberate. A product requirement with no child is a requirement nobody has undertaken to meet; a lower-level requirement with no parent may be legitimate (a design constraint the supplier imposes on itself), but it costs money and must be shown to be wanted. D1 §5.4.3 called the three directions of trace upward, downward and horizontal (to verification); the RTM DRD covers the first two, the VCD the third.

### 2.4.2 Coverage, orphans and impact analysis

Three coverage metrics summarise an RTM. With $N$ the number of requirements in the set, $N_{MR}$ the number at the top level, $N_{orph}$ the number of lower-level requirements with no parent, $N_{up}$ the number of mission and system requirements, $N_{cl}$ the number of those with no child, and $N_{nm}$ the number of requirements with no verification method:

$$C_{up} = \frac{N - N_{MR} - N_{orph}}{N - N_{MR}}$$

$$C_{down} = \frac{N_{up} - N_{cl}}{N_{up}}$$

$$C_{ver} = \frac{N - N_{nm}}{N}$$

The target for each is 100 %; anything below is a list of findings with names. D1 defined a single coverage figure equal to $C_{ver}$; the three-way split shows where a gap lies.

> **Worked example 2A. Auditing EOSAT-1's seed requirement set**
>
> *Inputs.* The 47 requirements of the seed set in `analysis/ch02_requirements_metrics.py`: 6 MR, 15 SR, 16 SSR, 6 IR and 4 OR, each with parents, verification methods (A analysis, T test, I inspection, R review of design, D demonstration), owner, TBD/TBC flag and configuration trace. The set extends the X-04 seed table; the thresholds are configuration values or values derived from them; the wording is this book's.
>
> *Method.* Build the parent and child graph, check that every named parent exists, compute $C_{up}$, $C_{down}$ and $C_{ver}$, list orphans, childless upper-level requirements and requirements without a method, run the quality rules of §2.2.1, and count TBD and TBC items open at each review.
>
> *Result.* $C_{up}$ = 97.6 % with one orphan, SSR-TCS-002 (OBC heater switching below −10 °C), which has no system parent. $C_{down}$ = 90.5 % with two childless system requirements, SR-PWR-002 (the continuous-imaging duty rule) and SR-EOL-001 (residual lifetime after disposal). $C_{ver}$ = 97.9 %, with IR-AOCS-001 (star tracker quaternions at 4 Hz) carrying no verification method. The quality checker flags 9 requirements (Table 2.1). Nine items are TBD or TBC at SRR: five TBD and four TBC.
>
> *Sanity check.* The counts add up: 41 lower-level requirements, of which 40 have a parent (40/41 = 97.6 %); 21 upper-level requirements, of which 19 have a child (19/21 = 90.5 %); 46 of 47 with a method (97.9 %).
>
> *Reading.* Each finding has a fix and an owner. SSR-TCS-002 needs a parent: it belongs under SR-THM-001, and adding the link is a one-line change. The two childless system requirements are of two kinds. SR-PWR-002 is an operating rule whose child is an operations requirement not yet written (a flight rule in the planner, owned by operations). SR-EOL-001 is a requirement verified at system level by analysis, and its proper child is a flight dynamics requirement on the disposal manoeuvre sequence. IR-AOCS-001 needs a method before PDR; test on the FlatSat is the natural one.

*[Source: analysis/ch02_requirements_metrics.py, run 2026-12-01]*

Figure 2.2 shows the second half of the audit: how verification methods are distributed over the levels. The pattern is the expected one. System requirements lean on analysis (12 of the 15 carry it, usually followed by test), subsystem requirements on test (12 of 16), and operations requirements on demonstration. A system-level column of tests and no analyses, or a subsystem column of analyses and no tests, would deserve a question at the review.

![Figure 2.2](figures/out/fig_d2_02_2_rtm.png)

**Figure 2.2** — Verification methods assigned in the EOSAT-1 seed set, by requirement level. A requirement with two methods counts in both columns; one interface requirement has no method yet.

*[Source: analysis/ch02_requirements_metrics.py; figures/scripts/fig_d2_02_2_rtm.py]*

The child graph also answers the question asked at every change board: what does this change touch? The impact set of a requirement is the set of all its descendants. In the seed set, a change to SR-PWR-001 reaches eight requirements (the battery, cell, OBC, imager, cooler and transmitter allocations and two interface requirements). A change to MR-002, the orbit, reaches only three by declared links: SR-DV-001 and the two propulsion requirements below it. The real orbit change from 450 km to 513 km also modified SR-EOL-001 and moved the imager's ground sample distance in SR-PL-001, neither of which descends from MR-002 in the tree. Both depend on the altitude through physics that the trace graph does not record. An RTM finds the impacts its authors declared; analysis models (Chapter 4) are needed to find the rest.

### 2.4.3 Traceability to evidence: requirements as tests on the configuration

A requirement is closed when there is evidence that the product meets it. For many requirements the evidence is a number in the product's own configuration: the battery capacity, the downlink frequency, the separation timer. If each requirement carries the address of that number and the comparison that must hold, compliance can be checked by a program, on every change, exactly as a software test suite checks code. The `config:` trace of the EOSAT-1 seed set does this. Each trace names a file and key in `sim/configs/eosat1/` (or a computation from several keys, or a value in O1's number log) together with a comparator and a threshold. The read-only configuration reader of the C2O tools, `c2o_core.eosat1` (tool T0), returns each value with its provenance: file, key path and the Git blob identifier of the file contents.

Of the 47 requirements, 40 carry a trace. Seven are manual: they rest on analyses or documents that a script cannot read (for example SR-EOL-001, whose 4.2-year residual lifetime is recorded in a prop.yaml comment, and MR-004, whose 5-year rule comes from the licensing regime described in O1 Chapter 19). The other 33 are evaluated automatically. Thirty-one pass and two fail. SR-MASS-001, the wet mass at launch of no more than 12.00 kg, fails against a configured wet mass of 12.378 kg. That failure is the subject of the request for deviation in Chapter 6 and of the mass budget in Chapter 7; the trace keeps it visible in every run until the deviation is approved and the requirement is changed to the mission-specific allocation (X-02). SSR-PROP-001 fails because it still asks for the 0.400 kg of propellant the former LMP-103S module carried, and the iodine thruster that replaced it (Chapter 6, ECR-006) is loaded with 0.378 kg. Its sibling SSR-PROP-002 passes, but only because its trace now reads the iodine thruster's 1165 s against a 196 s floor that was written for a blowdown tank.

> **Design-review finding D2-DR-20.** *Two propulsion requirements still describe the former module.* ECR-006 changed SR-DV-001 to the iodine thruster's budget (65.76 m/s) and left its children as they were. SSR-PROP-001 (load ≥ 0.400 kg) fails against 0.378 kg, although 0.378 kg gives 354.3 m/s against the 65.76 m/s required. SSR-PROP-002 (specific impulse ≥ 196 s at end-of-life tank pressure) names a tank pressure the iodine unit does not have. Neither child constrains what now limits the thruster: its starts (848 for the mission against 109 in the published qualification) and its firing time (283 h of a 1500 h rating). **Options.** (a) Rewrite SSR-PROP-001 as an iodine load derived from SR-DV-001 with the start-up and cool-down losses (about 200 g with the 19 g residual, S5 Chapter 10) and SSR-PROP-002 as the specific impulse at the N1 operating point, and add children for starts and firing hours with the 1272-cycle life test as their verification (S5-DR-16); (b) delete the two children and let SR-DV-001 carry the propulsion allocation; (c) keep them with a recorded deviation. The book leaves the requirement texts as they are and recommends (a). **Owner:** system engineer with S5.

Some traces check more than a single value. SSR-PL-003, the focal-plane cooler power, is a *consistency* trace: it reads the cooler power from both eps.yaml and payload.yaml and passes only if they agree and meet the threshold. In the configuration's history the two files once disagreed, 10 W against 15 W (change X-10(d)); a consistency trace would have failed on the day they drifted apart. IR-EPS-001, the bus voltage range, is a *range* trace on two keys at once, the battery open-circuit voltages at 0 % and 100 % state of charge.

> **Worked example 2C. A requirement traced to its configuration key, and the trace failing**
>
> *Inputs.* SR-DV-001: the propulsion system shall provide a ΔV capability of at least 65.76 m/s (the total required by prop.yaml's ΔV budget for the iodine thruster that EOSAT-1 carries since 4 December 2026). Configuration: dry mass 12.0 kg, iodine 0.378 kg and specific impulse 1165 s (prop.yaml).
>
> *Method.* The trace evaluates the rocket equation on the live configuration,
>
> $$\Delta V = I_{sp}\, g_0 \ln\frac{m_{dry} + m_p}{m_{dry}}$$
>
> with $g_0$ = 9.80665 m/s². The script `analysis/ch02_dv_trace.py` then copies the whole configuration tree to a temporary directory, changes `propellant_mass_kg` from 0.378 to 0.068 kg in the copy (never in `sim/`), loads the copy with the same reader and evaluates the trace again.
>
> *Result.* Live configuration: ΔV = 1165 × 9.80665 × ln(12.378/12.0) = 354.3 m/s, PASS, margin +288.6 m/s. Perturbed copy: 64.6 m/s, FAIL, margin −1.2 m/s. The reader reports a different blob identifier for the perturbed prop.yaml, so the failing result is tied to the exact file contents that produced it.
>
> *Sanity checks.* Inverting the rocket equation, the propellant that gives exactly 65.76 m/s is 0.0693 kg; 0.068 kg lies below it and 0.378 kg above, consistent with the two results. The linear sensitivity $I_{sp} g_0 / (m_{dry} + m_p)$ is 923 m/s per kilogram at the full load. With zero propellant the equation gives zero ΔV, as it must.
>
> *Reading.* The trace fails only when 82 % of the iodine is missing, so for this thruster a ΔV trace is a weak check: the scarce quantities are the thruster's starts (about 848 for the mission against 109 in the published qualification) and its firing time, which need traces of their own (S5, finding S5-DR-16). With the former LMP-103S module, whose mean specific impulse was 208 s, the same requirement of 64.1 m/s passed at 66.9 m/s and failed at 63.6 m/s when 20 g, 5 % of the load, was removed; a trace like that belongs in the acceptance review's evidence, run again on the propellant mass measured at the launch site.

*[Source: analysis/ch02_dv_trace.py, run 2026-12-04]*

Running traces on every change turns the RTM from a document that is updated before reviews into a check that fails as soon as the design drifts. It does not replace verification: a trace confirms that the configuration says what the requirement asks, and the configuration in turn has to be shown, by test, analysis or inspection, to describe the real spacecraft. Chapter 13 develops this as continuous verification by analysis.

---

## 2.5 TBDs, TBCs and requirement volatility

### 2.5.1 The TBD and TBC register

A requirement written before the design is complete often lacks a value (to be determined, TBD) or carries a value nobody has yet confirmed (to be confirmed, TBC; NASA usage prefers "to be resolved", TBR). The NASA SEH advises writing a best estimate marked TBR, with its rationale, the action needed to remove it, the person responsible and the date, in preference to a bare TBD [NASA-SEH]. The register of open items, and its trend, is one of the technical performance measures the SEH suggests a SEMP define: requirement trends in the form of percentage growth, TBD/TBR closures and number of requirement changes, and interface trends in the form of percentage ICD approval, TBD/TBR burn-down and number of interface requirement changes [NASA-SEH].

*[Source: NASA SEH Rev 2, Appendix C.3 and Appendix J §7.4]*

EOSAT-1 flagged nine items at SRR, each with the review by which it must close. Figure 2.3 shows the burn-down. Five items remain at PDR and two at CDR. The two that survive CDR are SR-STR-001 and SSR-STR-001, the first natural frequency of the spacecraft in launch configuration and the structural stiffness derived from it. Their values belong to the launch service agreement and to the structures volume (S1, *Spacecraft Structures*), and the rideshare provider's mission-specific interface document was not yet signed. An open stiffness requirement at CDR means the design is released for manufacture against an unverified constraint; the CDR board would accept it only with an action, an owner and a date before the start of the protoflight vibration test, and with a stiffness analysis showing margin against the provider's published minimum frequency.

![Figure 2.3](figures/out/fig_d2_02_3_tbd.png)

**Figure 2.3** — TBD and TBC items open in the EOSAT-1 seed set at SRR, PDR and CDR. The two items open at CDR are the structural frequency and stiffness requirements, waiting on the launch service agreement.

*[Source: analysis/ch02_requirements_metrics.py; figures/scripts/fig_d2_02_3_tbd.py]*

### 2.5.2 Requirement volatility

Requirements change after SRR, and a moderate rate of change is normal; a high or rising rate warns that the baseline was frozen too early or that the design is still searching. A simple measure is volatility over a period,

$$V = \frac{N_{add} + N_{mod} + N_{del}}{N_{base}}$$

with $N_{add}$, $N_{mod}$ and $N_{del}$ the numbers of requirements added, modified and deleted in the period and $N_{base}$ the size of the baseline. Counting change events rather than distinct requirements makes a requirement modified twice count twice, which is the behaviour wanted when the measure is used as a warning.

> **Worked example 2D. Volatility of EOSAT-1's requirement set over Phases B to D**
>
> *Inputs.* The six configuration rulings of X-10, dated into the project history as in Chapter 6 (change requests ECR-001 to ECR-006): (a) the orbit moved from 450 to 513 km and (e) the imager re-ruled as an 8192-pixel pushbroom, in Phase B; (c) the on-board computer power line rebalanced from 15 to 6 W and (d) the focal-plane cooler restored from 10 to 15 W, in Phase C; (b) the disposal burn added and (f) the monopropellant module replaced by an iodine ion thruster, in Phase D. Each change is mapped to the requirements it added or modified. Baseline: the 47 requirements of the seed set.
>
> *Method.* Count change events per phase and divide by the baseline size.
>
> *Result.* Phase B: 6 events, V = 12.8 %. Phase C: 2 events, V = 4.3 %. Phase D: 5 events, V = 10.6 %. Total over Phases B to D: 13 events, 27.7 %.
>
> *Sanity check.* Each change touches between one and four requirements; the per-phase sums 6 + 2 + 5 = 13 match the total, and 13/47 = 27.7 %. SR-DV-001 is modified twice in Phase D and counts as two events, so Phase D touches four distinct requirements.
>
> *Reading.* The profile falls from Phase B to Phase C and then rises again in Phase D, when two late changes arrive (the disposal burn, Worked example 1B, and the propulsion replacement). A rising volatility after CDR is the pattern a review board should question; here the cause is known and the change was absorbed by margin, but the trend would still appear on the project's requirement-trend chart.

*[Source: analysis/ch02_requirements_metrics.py, volatility(); X-10]*

### 2.5.3 A trace that passes on a weak basis

Traceability to configuration keys has a limit that the EOSAT-1 set exposes. SR-DAT-001 asks that one 4 MiB image be downlinked in no more than 300 s at the HIGH rate. Its trace computes 4 × 2²⁰ × 8 bits / 128 000 bit/s = 262.1 s and passes, and the result matches O1's number log. But the 4 MiB comes from `image_size_mb` in payload.yaml, and the same file's comments record that the focal-plane geometry implies a much larger raw frame: 8192 pixels × 4 bands × 12 bits × 2048 lines is 100.7 MB, 25.2 times the configured image size. The file keeps 4.0 MB deliberately, as a courseware abstraction that makes the downlink lesson work. A requirement traced to that key inherits the abstraction.

> **Design-review finding D2-DR-01. SR-DAT-001's image size does not follow from the payload design.**
>
> *Finding.* SR-DAT-001 and MR-005 rest on an image product of 4 MiB, while the configured focal plane produces a raw frame of 100.7 MB per 2048-line strip. At the HIGH rate of 128 kbit/s the raw frame needs 6291 s of downlink, 14.0 mean passes of 449 s. The on-board compressor's scene-dependent ratio of 1.5 to 4 (payload.yaml) brings this to 4194 s or 1573 s, 9.3 or 3.5 mean passes. Only 24.7 % of a frame, compressed by 4, fits one mean pass after 60 s of overhead.
>
> *Options.* (1) Define the image product as a region of interest of about a quarter of the swath or strip, or as a binned product, and write that definition as a payload requirement; SR-DAT-001 then traces to the product definition instead of a free parameter. (2) Raise the downlink capacity: a higher rate rung or more contact time (O2, *Signals from Orbit*, owns the link). (3) Accept the 4 MiB product as a documented teaching abstraction and mark SR-DAT-001's trace as resting on an assumption. Option 1 is the engineering fix; option 3 is the honest description of the current configuration.
>
> *Owner.* P1 (*Optical Payloads*) for the product definition, with O2 for the link. Chapter 5 meets the same gap on the payload data interface (finding D2-DR-01); the editor will merge the two.

*[Source: analysis/ch02_requirements_metrics.py, finding_dr21(); payload.yaml comments on image_size_mb]*

The finding is the RJF's job made concrete: writing down the basis of the 300 s (§2.3.3) is what leads to the question of where the 4 MiB comes from.

---

## 2.6 EOSAT-1's requirement baseline

Table 2.3 lists a representative third of the seed set with its trace results. The full set, with every field, is in `analysis/ch02_requirements_metrics.py` and is printed by running it.

**Table 2.3** — Extract from the EOSAT-1 requirement baseline with configuration trace results (worked examples 2A and 2C).

| ID | Requirement (abridged) | Method | Trace | Value | Result |
|---|---|---|---|---|---|
| MR-001 | Four bands at 443, 560, 665, 865 nm | T, D | mission.yaml `payload.bands` | [443, 560, 665, 865] | PASS |
| MR-002 | SSO, 513 km, 97.39° | A | mission.yaml `orbit.altitude_km` | 513 | PASS |
| SR-PL-001 | GSD ≤ 40 m at nadir | A, T | pitch × altitude / focal length | 33.39 m | PASS |
| SR-PL-002 | Swath ≥ 240 km | A, T | GSD × 8192 pixels | 273.5 km | PASS |
| SR-MASS-001 | Wet mass ≤ 12.00 kg | I | dry + propellant (prop.yaml) | 12.378 kg | FAIL |
| SR-PWR-001 | EOL generation ≥ 1.10 × nominal-imaging load | A, T | O1 number log | ratio 1.70 | PASS |
| SR-LNK-001 | Downlink margin at 5° ≥ 3 dB | A, T | O1 number log | 26 dB | PASS |
| SR-DAT-001 | 4 MiB image in ≤ 300 s at HIGH | A, D | image size / HIGH rate | 262.1 s | PASS (D2-DR-01) |
| SR-DAT-002 | ≥ 1000 images stored | A, I | memory / image size | 5000 | PASS |
| SR-DV-001 | ΔV ≥ 65.76 m/s | A | rocket equation (prop.yaml) | 354.3 m/s | PASS |
| SR-AOCS-001 | Pointing ≤ 0.10° (3σ) | A, T | 3 × NOMINAL σ (aocs.yaml) | 0.060° | PASS |
| SSR-PL-003 | FPA cooler ≤ 15.0 W | T | eps.yaml = payload.yaml | 15.0 = 15.0 W | PASS |
| SSR-OBC-001 | OBC ≤ 6.0 W | T | eps.yaml `obc_power_w` | 6.0 W | PASS |
| SSR-PROP-001 | Propellant ≥ 0.400 kg | I | prop.yaml `propellant_mass_kg` | 0.378 kg | FAIL (D2-DR-20) |
| IR-EPS-001 | Bus 24.0–33.6 V at every user | T | eps.yaml battery OCV 0 / 100 % | 24.0, 33.6 V | PASS |
| IR-GS-001 | Station G/T ≥ 18.5 dB/K | A | minimum over five stations | 18.5 dB/K | PASS |
| OR-001 | No transmission for 1800 s after separation | T, D | simulation.yaml `phases.separation_timer_s` | 1800 s | PASS |
| OR-003 | Every procedure run on the simulator before ORR | D | procedure_index.yaml count | 73 | PASS |

*[Source: analysis/ch02_requirements_metrics.py, run 2026-12-01; c2o_core.eosat1 provenance]*

The set is small on purpose. A real 6U mission carries a few hundred requirements at these levels, about 200 in the X-04 proposal, and the metrics scale without change. What does not scale is the manual work of keeping a document-based RTM current, which is the argument for treating the requirement set as data from Phase B onward. Chapter 5 extends the interface requirements into interface control documents, Chapter 6 puts the set under configuration control, and Chapter 13 closes each requirement with its verification evidence.

---

## Summary

- The specification tree (ECSS-E-ST-10C Annex J) decomposes the system specification into lower-level technical requirements specifications and must stay coherent with the product tree. EOSAT-1 uses five requirement classes: MR, SR, SSR, IR and OR.
- ECSS-E-ST-10-06C clause 8 lists the characteristics of a technical requirement and 27 forbidden terms; the NASA SEH Appendix C checklist overlaps them. A script can check the mechanical rules and must leave correctness to reviewers; on the EOSAT-1 seed set it flags 9 requirements, 3 of them false positives.
- Allocation produces derived requirements and budget requirements. EOSAT-1's nominal-imaging power load of 26.5 W becomes 29.18 W of MEV, needs 35.0 W under ESA's 20 % system margin against 45.1 W available, and leaves the system engineer a reserve of 8.4 W.
- The RTM (ECSS-E-ST-10C Annex N) requires every product requirement to have a child. The EOSAT-1 audit gives 97.6 % upward, 90.5 % downward and 97.9 % verification-method coverage, with four named findings.
- Requirements traced to configuration keys can be checked on every change. Of 33 automatic traces, 31 pass. SR-MASS-001 fails (12.378 kg against 12.00 kg), and SSR-PROP-001 fails because it still asks for the former module's load (D2-DR-20). SR-DV-001 fails in a temporary copy only when 310 g of the 378 g of iodine are removed.
- Nine TBD/TBC items at SRR fall to 5 at PDR and 2 at CDR; volatility over Phases B to D is 27.7 %. Finding D2-DR-01 shows a trace that passes on a basis the payload design does not support.

---

## Problems

**2.1** Rewrite each requirement so that it satisfies ECSS-E-ST-10-06C clause 8, and name the rule each original breaks: (a) "The battery shall be large enough for eclipse." (b) "The OBC should boot quickly." (c) "The structure shall be as light as possible and stiff." (d) "The transmitter shall have a power of 2 W, etc." (e) "The operator will check the link margin before each pass." (f) "The imager shall meet all relevant radiometric requirements."

**2.2** SR-AOCS-001 allocates 0.10° (3σ) to boresight pointing, and the NOMINAL-mode control error is 0.020° (1σ). (a) What 3σ allocation remains for the other contributors, combined by root sum square? (b) Split it equally between star tracker noise and imager-to-tracker alignment. (c) Split it equally among three contributors by adding thermal distortion.

**2.3** An RTM holds 120 requirements, 10 of them at mission level. Six lower-level requirements have no parent and nine requirements have no verification method. Compute $C_{up}$ and $C_{ver}$.

**2.4** In the following extract, identify the orphans and the childless system requirements: SR-1 (parent MR-1), SR-2 (MR-1), SR-3 (MR-2), SSR-1 (SR-1), SSR-2 (SR-1), SSR-3 (none), SSR-4 (SR-3), IR-1 (SSR-2), IR-2 (none), OR-1 (MR-2).

**2.5** From SR-DAT-001 derive the requirements that the planner and the ground segment need. Using the 449 s mean pass and the 262.1 s dump time, how many images can be dumped per mean pass if 60 s are reserved for acquisition and housekeeping, and how much time is left? Repeat for 120 s.

**2.6** Write the disposal requirement set for EOSAT-1 as it should have stood at PDR: a mission requirement, the system requirements on ΔV and residual lifetime, and the operations requirements on the disposal campaign, the propulsion reserve (prop.yaml keeps 40 m/s, 170 h of firing and 500 starts from mid-mission) and passivation. State a verification method for each.

**2.7** In one quarter of Phase C a 180-requirement baseline sees 12 modifications, 3 additions and 2 deletions. Compute the volatility. What would you look for in the change log before raising it at the CDR?

**2.8** Write `config:` traces for three requirements of your own on EOSAT-1, each naming a key in `sim/configs/eosat1/`, a comparator and a threshold. For SR-DV-001, find the propellant mass at which the trace just fails.

---

## Answers

**2.1** (a) Not quantified, contains "large enough" (no tolerance): "The battery shall deliver at least X Wh at end of life with depth of discharge ≤ Y % over the 35.2 min maximum eclipse." (b) "should" is a recommendation and "quickly" is forbidden: "The OBC shall reach application mode within N s of power-on." (c) Compound and uses "as light as possible": split into a mass requirement and a first-frequency requirement. (d) "etc." forbidden, no tolerance: "The transmitter RF output power shall be 2.0 W ± 0.2 W at NOMINAL level." (e) "will" denotes a statement of fact, and this is an operations statement: move it to the operations concept or write a product requirement on the planner. (f) "relevant" forbidden and not self-contained: list the radiometric requirements explicitly.

**2.2** (a) 0.080°. (b) 0.0566° each. (c) 0.0462° each.

**2.3** $C_{up}$ = 104/110 = 94.5 %; $C_{ver}$ = 111/120 = 92.5 %.

**2.4** Orphans: SSR-3, IR-2. Childless system requirement: SR-2 (SR-1 has SSR-1 and SSR-2; SR-3 has SSR-4).

**2.5** One image per mean pass in both cases, leaving 127 s (60 s overhead) and 67 s (120 s overhead). Derived requirements: the planner shall schedule at most one image dump per pass of mean duration; the ground station shall support the HIGH rate for at least 262 s per pass above the elevation mask.

**2.6** Open answer. A complete set includes MR-004 (re-entry within 5 years), SR-DV-001 (≥ 65.76 m/s capability, analysis), SR-EOL-001 (< 5 years residual lifetime at solar minimum after disposal, analysis), an OR on keeping at least 40 m/s, 170 h of firing and 500 starts in reserve from mid-mission (demonstration on the simulator, review), an OR on the disposal campaign of about 459 arcs over 30 days (demonstration) and an OR on passivation (test of the commands, demonstration).

**2.7** V = 17/180 = 9.4 %. Look for changes concentrated in one subsystem or one interface, repeated modification of the same requirement, and changes originating in test results rather than design maturity.

**2.8** Open answer for the three traces. SR-DV-001 just fails below 0.0693 kg of iodine (0.3831 kg of propellant with the former module).

---

## References

- [ECSS-E-ST-10] ECSS, *Space engineering — System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017.
- [ECSS-E-ST-10-06] ECSS, *Space engineering — Technical requirements specification*, ECSS-E-ST-10-06C, 6 March 2009.
- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, ESA-ESTEC, 6 March 2009.
- [ESA-MARGIN] ESA, *Margin philosophy for science assessment studies*, SRE-PA/2011.097, Issue 1 Rev 3, 15 June 2012.
- [NASA-SEH] Hirshorn, S. R., Voss, L. D. & Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NASA, 2017 (NTRS 20170001761).
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D (w/Change 2), Office of the Chief Engineer, effective 5 July 2023.
