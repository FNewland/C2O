# D2 — *Space Systems Engineering Through the Lifecycle* — research plan

Status: chapters drafted and integrated, 2026-12-01 (integrating review, see REVIEW.md). The plan below is the
original research plan; where it and the chapters differ, the chapters win and the differences are listed in
"As written" directly below. Source keys refer to `SOURCES.md`; numbers to `NUMBERS.md`; extensions (X-nn) to
`EOSAT1_EXTENSIONS.md`; tools to `TOOLS.md`.

## As written (integrating review, 2026-12-01)

**Table P.1** — Files of the volume as written: title, words, figures, tables and problems.

| File | Title | Words | Figures | Tables | Problems |
|---|---|---|---|---|---|
| `00_front_matter.md` | Front matter (title page, preface, Using this book with the C2O tools) | 2 009 | 0 | 0 | 0 |
| `01_lifecycle.md` | Chapter 1 — From Feasibility to Disposal: the Systems Engineering Lifecycle | 6 965 | 3 | 4 | 6 |
| `02_requirements_traceability.md` | Chapter 2 — Requirements Engineering and Traceability after SRR | 7 838 | 3 | 3 | 8 |
| `03_standards_tailoring_plans.md` | Chapter 3 — Standards, Tailoring and the Project's Plans | 7 803 | 2 | 4 | 7 |
| `04_mbse_open_tools.md` | Chapter 4 — Model-Based Systems Engineering with Open Tools | 6 916 | 3 | 1 | 7 |
| `05_interface_management.md` | Chapter 5 — Interface Management and Interface Control Documents | 7 349 | 3 | 4 | 7 |
| `06_configuration_management.md` | Chapter 6 — Configuration Management and Change Control | 6 640 | 3 | 5 | 8 |
| `07_budgets_margins.md` | Chapter 7 — Technical Budgets and Margins through the Lifecycle | 6 275 | 4 | 6 | 9 |
| `08_design_definition_tpm.md` | Chapter 8 — Design Definition, Justification and Technical Performance Measurement | 5 729 | 3 | 4 | 6 |
| `09_technical_reviews.md` | Chapter 9 — Technical Reviews from SRR to End of Life | 9 007 | 3 | 6 | 8 |
| `10_risk_management.md` | Chapter 10 — Risk Management through the Lifecycle | 6 639 | 2 | 5 | 8 |
| `11_cost_schedule_evm.md` | Chapter 11 — Cost, Schedule and Earned Value | 6 735 | 4 | 5 | 9 |
| `12_readiness.md` | Chapter 12 — Technology, Manufacturing and Integration Readiness | 6 423 | 2 | 7 | 8 |
| `13_verification.md` | Chapter 13 — Verification Planning and Close-out | 7 998 | 2 | 5 | 8 |
| `14_operations_eol.md` | Chapter 14 — Transition to Operations, In-Orbit Systems Engineering and End of Life | 7 074 | 2 | 5 | 8 |
| `15_tailoring_cubesats.md` | Chapter 15 — Tailoring Systems Engineering for CubeSats and University Teams | 6 157 | 2 | 5 | 8 |
| `16_lessons_failures.md` | Chapter 16 — Lessons from Documented Failures | 5 378 | 1 | 2 | 8 |
| `91_appendix_a_data_pack.md` | Appendix A — EOSAT-1 Systems Engineering Data Pack | 1 651 | 0 | 8 | 0 |
| `92_appendix_b_se_trace.md` | Appendix B — Requirements and Traceability Tool: User Guide and Validation Cases | 1 171 | 0 | 1 | 0 |
| `93_appendix_c_margins.md` | Appendix C — Margin Tracker: User Guide and Validation Cases | 960 | 0 | 1 | 0 |
| `94_appendix_d_review_pack_evm.md` | Appendix D — Review Packs and Earned Value: User Guide and Validation Cases | 901 | 0 | 1 | 0 |
| `95_appendix_e_review_crossref.md` | Appendix E — Review Criteria Cross-reference | 1 175 | 0 | 2 | 0 |
| `96_appendix_f_glossary.md` | Appendix F — Glossary and Acronyms (EN/FR) | 2 295 | 0 | 2 | 0 |
| `97_appendix_g_findings.md` | Appendix G — Register of Design-Review Findings | 2 496 | 0 | 3 | 0 |
| `99_back_matter.md` | Back matter (About, Licence, Acknowledgement of Generative AI, Colophon) | 1 593 | 0 | 0 | 0 |

Total 125 177 words (plan: about 105 000), 16 chapters in four parts (1–4, 5–8, 9–13, 14–16) and seven appendices; Chapter 17 (product lines) was added to Part IV on 2026-12-15 and is not in the word count.

**Deviations from the plan.**
- Appendix G (register of design-review findings, D2-DR-01 to D2-DR-20 at the December review, D2-DR-01 to D2-DR-23 since 15 December 2026) added to the six planned appendices.
- The three planned tools `reqtrace`, `margintrack` and `reviewpack` (TOOLS.md) appear in the chapters and appendices
  as two planned tools, `se_trace` (requirements, traceability, margins and VCD) and `review_pack` (review packs and
  EVM), following the series tool map; neither is built, and the chapters compute with the `analysis/` scripts.
  Appendices B, C and D specify them.
- Analysis scripts are named `chNN_<topic>.py` (not `NN_<topic>.py`), and more were written than planned:
  `ch01_schedule`, `ch02_requirements_metrics`, `ch02_dv_trace`, `ch02_power_allocation`, `ch03_tailoring`,
  `ch04_exchange_audit`, `ch04_sysml_rollup`, `ch05_interfaces`, `ch06_change_impact`, `ch07_margins`,
  `ch08_disposal_trade`, `ch09_reviews`, `ch10_risk_reserve`, `ch11_cpm`, `ch12_readiness`, `ch13_verification`,
  `ch14_operations_eol`, `ch15_tailoring`, `ch16_lessons`, `appA_datapack`, plus `00_baseline_check`.
- Requirement baseline: the chapters use a 47-requirement seed set (Chapter 2) and a 30-requirement VCD sample
  (Chapter 13) instead of the planned ~200-requirement YAML set; Chapter 9's PDR pack sizes the full baseline at
  205 requirements as a teaching data set (E9-1). The TBD/TBC counts of Chapters 2 and 9 refer to these two
  different sets and are labelled as such in Appendix A.
- Model philosophy: the chapters follow the series baseline (protoflight spacecraft, engineering models for avionics
  and imager, no qualification model); X-07 has been aligned.
- The GSD threshold of Chapter 8 is a 35 m design-to value under SR-PL-001 (40 m), not a separate requirement.
- Chapter 4's SysML v2 listing was not executed in the pilot implementation's kernel in this edition (Problem 4.1).
- Chapter 16 adds the MarCO flight review as a counter-example (§16.7).

## Purpose and audience

D1, *Concurrent Spacecraft Design*, takes a mission from need to a feasible, reviewed concept: Phase 0/A, the
SRR-level requirement set, a first N² matrix, Phase A budgets, a risk register and a cost estimate. O1,
*Spacecraft Mission Operations*, starts at the hand-over to the operations team. D2 covers the systems
engineering between and around them: how a team keeps a spacecraft's technical baseline coherent from the
system requirements review through preliminary and detailed design, qualification, acceptance, launch,
commissioning and disposal, and how it decides, at each review, whether to go on.

Readers: final-year undergraduates, graduate students in systems engineering (the uOttawa MSE is one target),
early-career engineers, and student CubeSat teams who have finished a Phase A study and now have to run the
project. They are assumed to know D1's material (requirements method, N², Phase A budgets, ATIR(D), 5 × 5 risk,
parametric cost, review gate definitions); D2 refers back to D1 by chapter and does not repeat it.

What the reader does in D2: carries EOSAT-1 through every review from SRR to ELR, using its real configuration
as the "as-built" end state, a requirement baseline and budgets kept as YAML in Git, open MBSE tools (SysML v2
pilot implementation and Eclipse Capella), and three small C2O tools for traceability, margins and review packs.

House conventions: ECSS terminology first with the NASA term given once (NPR 7123.1D, NPR 7120.5F); UK
spelling; SI; costs in CAD (D1's 2025 Bank of Canada basis).

**Running thread.** Each chapter opens at a dated point of the EOSAT-1 project schedule (X-07): kick-off of
Phase B (January 2024), SRR, PDR, CDR, QR, AR, ORR, FRR/LRR, launch on 2026-08-20 (orbit.yaml `t0_epoch`), CRR,
ELR (August 2028) and mission close-out. The real configuration rulings recorded in the YAML files (X-10) become
the project's engineering changes.

**Structure.** 16 chapters in four parts plus six appendices, about 105 000 words.

---

## Part I — The lifecycle and its rules

### Chapter 1 — From Feasibility to Disposal: the Systems Engineering Lifecycle (≈ 6 000 words)

Learning outcomes — the reader can:
1. Map ECSS Phases B–F and their reviews (SRR, PDR, CDR, QR, AR, ORR, FRR, LRR, CRR, ELR, MCR) onto NASA Phases B–F, KDPs and life-cycle reviews, and onto ISO 15288 process groups.
2. State, for each phase, the baseline it produces (functional, allocated, design, as-built, operational) and the evidence that closes it.
3. Use the published error-cost escalation data to argue when an SE activity must be done.
4. Draw the EOSAT-1 project lifecycle with dates and baselines.

Sections:
- 1.1 Where D1 stopped
  - 1.1.1 What a Phase A study hands over
  - 1.1.2 What changes after SRR: from feasibility to commitment
- 1.2 The ECSS project phases
  - 1.2.1 Phases B to F and their reviews
  - 1.2.2 Customer–supplier chains and the recursive lifecycle
- 1.3 The NASA life cycle and its equivalents
  - 1.3.1 KDPs, life-cycle reviews and technical reviews
  - 1.3.2 The 17 common technical processes
  - 1.3.3 A cross-reference table, review by review
- 1.4 Baselines and maturity
  - 1.4.1 Functional, allocated, design, as-built, operational
  - 1.4.2 Work-product maturity terminology (NPR 7123.1D App. F)
- 1.5 When to do the work: the cost of late errors
- 1.6 EOSAT-1's project lifecycle

Worked examples: **1A** EOSAT-1 lifecycle map — inputs X-07 milestone dates, T0 = orbit.yaml `t0_epoch`;
method: lay reviews against ECSS-M-ST-10C §4.4.3 placement and NPR 7120.5F Table 2-5; output: durations
(NUMBERS 6.1–6.3). **1B** Cost of moving a requirement change — inputs Stecklein factors; method: apply to the
X-10(b) disposal-burn change (decided in Phase E of the real config history, re-dated to Phase B vs Phase D);
check: factors' bounds.

Figures: 1.1 ECSS/NASA lifecycle with reviews and baselines (`figures/scripts/fig_d2_01_1_lifecycle.py`, data:
ECSS-M-ST-10/NPR-7120 tables typed into the script); 1.2 EOSAT-1 Gantt of phases and reviews
(`fig_d2_01_2_eosat_gantt.py`, data `analysis/d2_extensions.yaml milestones`); 1.3 error-cost escalation bands
(`fig_d2_01_3_error_cost.py`, data STECKLEIN-2004 ranges).

Analysis: `analysis/01_schedule.py` (durations, float), reuses H6.

Problems (6): map a given ESA review list to NASA; place five documents on the baseline at which they first
become controlled; compute cost escalation for three late changes; redraw EOSAT-1's lifecycle with a 9-month
CDR slip and find which review moves; classify ten activities by ISO 15288 process; critique a CubeSat team plan
that holds only PDR and FRR.

Sources: ECSS-M-ST-10, NPR-7120, NPR-7123, NASA-SEH, NASA-PMH, STECKLEIN-2004, D1, O1.

### Chapter 2 — Requirements Engineering and Traceability after SRR (≈ 7 500 words)

Learning outcomes:
1. Structure a technical requirements specification to ECSS-E-ST-10-06C and a specification tree to ECSS-E-ST-10C Annex J.
2. Allocate system requirements to subsystems and interfaces, including budget allocations, and record the rationale (RJF).
3. Build and audit an RTM with upward, downward and verification traces; compute coverage and orphan metrics.
4. Manage TBD/TBC items and requirement change, and measure requirement volatility.
5. Trace a requirement to the configuration key that demonstrates it.

Sections:
- 2.1 From the SRR baseline to the allocated baseline
  - 2.1.1 Specification tree and requirement levels
  - 2.1.2 The technical requirements specification
- 2.2 Writing requirements that survive Phase C
  - 2.2.1 Quality rules (NASA SEH App. C, ECSS-E-ST-10-06C) and how a tool checks them
  - 2.2.2 Operations and disposal requirements: writing them before PDR
- 2.3 Allocation and derived requirements
  - 2.3.1 Functional and performance allocation
  - 2.3.2 Budget allocation as requirements
  - 2.3.3 The requirements justification file
- 2.4 Traceability
  - 2.4.1 The RTM (ECSS-E-ST-10C Annex N)
  - 2.4.2 Coverage, orphans, and impact analysis
  - 2.4.3 Traceability to evidence: requirements as tests on the configuration
- 2.5 TBDs, TBCs and requirement volatility
- 2.6 EOSAT-1's requirement baseline

Worked examples: **2A** EOSAT-1 requirement tree — X-04 seed set, ~200 requirements in YAML; method: `reqtrace
check`; output: coverage %, orphans, TBD count. **2B** Allocation of the 26.5 W nominal-imaging load and the
45.1 W EOL generation (O1 numbers.json) to units with category margins; check: sum vs H2. **2C** Requirement
trace to config: SR-DV-001 → prop.yaml dV lines; perturb `propellant_mass_kg` to 0.38 kg in a temp copy and show
the trace fail (ΔV capability 63.6 m/s by rocket equation at 208 s, below 64.1 m/s required). **2D** Volatility metric on
the X-10 changes.

Figures: 2.1 EOSAT-1 specification tree (`fig_d2_02_1_spec_tree.py`, data `requirements/*.yaml`); 2.2 RTM
coverage heat-map by level and method (`fig_d2_02_2_rtm.py`); 2.3 TBD/TBC burn-down SRR→CDR (`fig_d2_02_3_tbd.py`,
data: reqtrace history [X-04]).

Analysis: `analysis/02_requirements_metrics.py` (calls `tools/reqtrace`), `analysis/02_dv_trace.py` (rocket-eq.
check of 2C).

Problems (8): rewrite six faulty requirements against both rule sets; allocate a pointing budget; compute
coverage from a given RTM; find orphans in a 30-line RTM; write the derived requirements from SR-DAT-001;
write the disposal requirement set from ISED/IADC obligations (O1 Ch 19) at PDR; volatility for a stated change
log; config-trace three requirements of your own.

Sources: ECSS-E-ST-10-06, ECSS-E-ST-10, NASA-SEH, NPR-7123, STECKLEIN-2004, D1 Ch 5–6, O1 Ch 19.

### Chapter 3 — Standards, Tailoring and the Project's Plans (≈ 6 500 words)

Learning outcomes:
1. Describe the ECSS M, E, Q and U branches and the DRD system, and NASA's NPR/standard/handbook structure.
2. Tailor a standard set for a mission class using an applicability matrix (ECSS) and the NPR 7123.1D Appendix H compliance matrix (NASA).
3. Draft the structure of an SEP/SEMP and a PA plan and explain how they bind the team.
4. Explain the PM–SE–PA triangle and why PA independence matters.

Sections:
- 3.1 The standards a space project lives under
  - 3.1.1 ECSS branches and current issues (ECSS Trees, March 2025)
  - 3.1.2 NASA directives, standards and handbooks
- 3.2 Tailoring
  - 3.2.1 Applicability matrices and EARM (from D1 §3.2.4)
  - 3.2.2 NASA Appendix H compliance matrix
  - 3.2.3 Tailoring by risk class
- 3.3 The plans that bind the team
  - 3.3.1 The system engineering plan (ECSS-E-ST-10C Annex D) / SEMP
  - 3.3.2 The product assurance plan (ECSS-Q-ST-10C Annex A)
  - 3.3.3 Configuration, risk, verification and cost/schedule plans
- 3.4 Roles: project manager, system engineer, PA manager
- 3.5 EOSAT-1's tailored standard set and SEP

Worked examples: **3A** EOSAT-1 applicability matrix for ~25 standards (applicable / modified / not
applicable, with rationale); **3B** NPR 7123.1D App. H rows for a NASA-equivalent Class D CubeSat (17 processes,
fully/partially/tailored); **3C** SEP table of contents with margin policy (X-03, D1 Table 8.4) as required by
ECSS-E-ST-10C §5.4.1.2.

Figures: 3.1 ECSS document tree for EOSAT-1 (`fig_d2_03_1_ecss_tree.py`, data ECSS-TREES); 3.2 PM–SE–PA
organisation (`fig_d2_03_2_org.py`).

Problems (6): tailor ECSS-E-ST-10-02C for a 1U; fill App. H for UniSat-1; identify which plan owns five
decisions; argue for and against PA independence in a 7-person team; list DRDs due at PDR for EOSAT-1; compare
two tailoring rationales.

Sources: ECSS-TREES, ECSS-E-ST-10, ECSS-Q-ST-10, ECSS-M-ST-10, NPR-7123, NASA-SEH, D1 Ch 3.

### Chapter 4 — Model-Based Systems Engineering with Open Tools (≈ 8 000 words)

Learning outcomes:
1. Explain what a system model holds that a document set does not, and what model management NASA-HDBK-1009A asks for.
2. Write a SysML v2 textual model of EOSAT-1's product tree, interfaces, requirements and a mass/power roll-up, and run it in the pilot implementation's Jupyter kernel.
3. Build the same system in Capella along the Arcadia perspectives, and compare the two.
4. Exchange data between SpaceCDF, Capella, SysML v2, ReqIF and ECSS-E-TM-10-25, and state what each loses.

Sections:
- 4.1 Why model
  - 4.1.1 Documents, models and the authoritative source of truth
  - 4.1.2 Model scope, fidelity and management (NASA-HDBK-1009A)
- 4.2 SysML v2
  - 4.2.1 KerML and SysML v2: parts, ports, connections, requirements, constraints
  - 4.2.2 The pilot implementation and Jupyter kernel
  - 4.2.3 EOSAT-1 in SysML v2: product tree, interfaces, requirement checks, roll-ups
- 4.3 Arcadia and Capella
  - 4.3.1 Operational, system, logical and physical analysis; EPBS
  - 4.3.2 EOSAT-1 in Capella
- 4.4 Exchange and the digital thread
  - 4.4.1 ECSS-E-TM-10-25, ReqIF, Capella and SysML v2 exports from SpaceCDF
  - 4.4.2 From model to simulator configuration
- 4.5 The CubeSat reference model and when MBSE pays for a small team

Worked examples: **4A** `models/eosat1.sysml`: parts with `mass` attributes from tcs.yaml nodes; constraint
`totalMass <= allocation`; evaluated in the Jupyter kernel; check: equals H1 sum 11.23 kg + 0.77 kg. **4B** Capella
model generated by SpaceCDF `/export/capella.zip` from an EOSAT-1 study, then refined by hand (functional chain
"acquire image → store → downlink"); **4C** loss audit: export EOSAT-1 to ReqIF and re-import; count fields kept.

Figures: 4.1 SysML v2 textual and graphical views side by side (screenshot from the pilot; `fig_d2_04_1_sysml.py`
renders the textual model's tree with matplotlib); 4.2 Arcadia perspectives for EOSAT-1 (`fig_d2_04_2_arcadia.py`);
4.3 exchange map SpaceCDF ↔ Capella ↔ SysML v2 ↔ ReqIF ↔ simulator (`fig_d2_04_3_exchange.py`).

Analysis: `analysis/04_sysml_rollup_check.py` (parses the .sysml attributes with a regex and compares with H1).

Problems (7): extend the SysML model with power modes; write a requirement with a constraint; model the
EPS–payload interface with ports; add an operational activity in Capella; compare two models' coverage; estimate
the effort break-even for MBSE on a 3U vs 6U; specify a model-management plan for a student team.

Sources: OMG-SYSML2, SYSML2-PILOT, CAPELLA, ARCADIA, NASA-HDBK-1009, ECSS-E-TM-10-25, KASLOW-2016, KASLOW-2017,
NASA-SEH.

---

## Part II — Controlling the technical baseline

### Chapter 5 — Interface Management and Interface Control Documents (≈ 6 500 words)

Learning outcomes:
1. Run the ECSS-E-ST-10-24C Rev.1 interface process: identification (IID), requirements (IRD), control (ICD), definition (IDD).
2. Write an ICD with every parameter bounded, owned and verified, and close its TBDs by CDR.
3. Manage external interfaces: launcher/dispenser, ground segment, frequency coordination.
4. Explain how an interface failure propagates, using the Mars Climate Orbiter reports.

Sections:
- 5.1 From the N² matrix to controlled interfaces (builds on D1 §8.3)
- 5.2 ECSS-E-ST-10-24C Rev.1 documents
  - 5.2.1 IID, IRD, ICD, IDD
  - 5.2.2 Ownership, approval and the interface control working group
- 5.3 Writing an ICD
  - 5.3.1 Electrical, data, mechanical, thermal and RF parameters
  - 5.3.2 Software interfaces: telemetry and telecommand definitions as ICDs
- 5.4 External interfaces
  - 5.4.1 Launcher and dispenser (CDS Rev 14.1 and the mission-specific ICD)
  - 5.4.2 Space–ground: frequencies, rates, station characteristics
- 5.5 Interface verification and the MCO lesson
- 5.6 EOSAT-1's interface set

Worked examples: **5A** EPS–payload ICD: battery bus 24.0–33.6 V (eps.yaml), 5.0 V rail, 5.5/2.4 W, load-shed
order and levels (simulation.yaml); verification per line. **5B** Space–ground ICD: 2025/2200 MHz, TC 4 kbit/s,
TM 1/16/128 kbit/s (ttc.yaml), station G/T 18.5–22.0 dB/K; check: link margin at 5° = 26 dB (O1 log).
**5C** Launch ICD mass line: 12.40 kg vs CDS 12.00 kg (NUMBERS 1.9) → raise RFD (X-02).

Figures: 5.1 EOSAT-1 N² with interface IDs (`fig_d2_05_1_n2.py`, data reqtrace IR-xxx); 5.2 ICD lifecycle
IID→IRD→ICD→as-built against reviews (`fig_d2_05_2_icd_life.py`); 5.3 MCO interface chain (`fig_d2_05_3_mco.py`, data MCO-MIB).

Problems (7): write the AOCS–OBC data ICD; find five unbounded parameters in a sample ICD; ICD for the UHF
beacon; dispenser ICD compliance table for EOSAT-1; trace an XTCE TM definition as an ICD; MCO-style unit check
procedure; assign interface owners in a three-organisation project.

Sources: ECSS-E-ST-10-24, CDS-14.1, MCO-MIB, MCO-SRB, NASA-SEH, D1 Ch 8, 15.

### Chapter 6 — Configuration Management and Change Control (≈ 7 000 words)

Learning outcomes:
1. Identify configuration items and define the baselines at each review.
2. Run a change through request, impact analysis, CCB decision and baseline update; distinguish deviation, waiver and nonconformance.
3. Keep configuration status accounting and run functional and physical configuration audits.
4. Apply CM to models, software and YAML configuration under Git.

Sections:
- 6.1 What configuration management controls
  - 6.1.1 Configuration items and the configuration item list
  - 6.1.2 Baselines from SRR to ORR
- 6.2 Change control
  - 6.2.1 Change request, change proposal, impact analysis
  - 6.2.2 The change control board
  - 6.2.3 Deviations, waivers and nonconformances (ECSS-M-ST-40C, ECSS-Q-ST-10-09C)
- 6.3 Status accounting and audits
- 6.4 Configuration management of models, software and data
  - 6.4.1 Git as a configuration system: tags, branches, reviews
  - 6.4.2 Generated documents and number logs
- 6.5 Configuration in flight: on-board parameters and the Hitomi loss
- 6.6 EOSAT-1's configuration history

Worked examples: **6A** The five real config rulings (X-10) as ECRs, each with impact on budgets: e.g. disposal
burn adds 34.3 m/s and closes ΔV by +2.8 m/s only (H3); OBC 15 → 6 W; FPA cooler 10 → 15 W found by
consistency gate. **6B** Status-accounting audit finds the unallocated 0.77 kg (X-01, NUMBERS 1.3). **6C** Request
for deviation on SR-MASS-001 (X-02). **6D** Git tag per baseline and the generated number log (O1
`scripts/number_log.py` pattern).

Figures: 6.1 change process swim-lane (`fig_d2_06_1_change_flow.py`); 6.2 EOSAT-1 change timeline against
reviews (`fig_d2_06_2_change_timeline.py`, data X-10); 6.3 baseline/CI hierarchy (`fig_d2_06_3_baselines.py`).

Analysis: `analysis/06_change_impact.py` (recomputes H1–H3 before/after each X-10 change).

Problems (8): classify ten events as change/deviation/waiver/NCR; impact analysis of moving the imager mass
+0.2 kg at CDR; write a CCB minute; design a CI list for a 3U; FCA/PCA checklist for EOSAT-1 AR; Git branching
policy for a student team; status-accounting reconciliation exercise; Hitomi parameter-change control procedure.

Sources: ECSS-M-ST-40, ECSS-Q-ST-10-09, NASA-SEH, NPR-7123, HITOMI, O1.

### Chapter 7 — Technical Budgets and Margins through the Lifecycle (≈ 8 000 words)

Learning outcomes:
1. Build a technical budget to ECSS-E-ST-10C Annex I with CBE, maturity margin, MEV, system margin and allocation.
2. Apply and compare margin policies (ESA SRE-PA/2011.097, D1 Table 8.4, GSFC-STD-1000 Rule 1.06) to mass, power, ΔV, data and link.
3. Track margin history and judge burn rate against the policy envelope.
4. Decide when a negative margin needs a design change, an allocation change or a waiver.
5. Verify a budget by analysis in a script that runs with every configuration change.

Sections:
- 7.1 Budgets as controlled requirements
- 7.2 Margin policies
  - 7.2.1 Maturity and system margins (ESA)
  - 7.2.2 Phase ladders (D1 Table 8.4, GSFC Rule 1.06)
  - 7.2.3 ΔV, data, memory and processor margins
- 7.3 The mass budget from PDR to launch
- 7.4 The power budget: modes, beta, end of life
- 7.5 ΔV and propellant
- 7.6 Data, link and pointing budgets in brief
- 7.7 Margin history and the MPIAT finding
- 7.8 EOSAT-1's budgets across the lifecycle

Worked examples: **7A** EOSAT-1 mass budget at SRR, PDR, CDR, AR — inputs tcs.yaml nodes, X-01, X-03, CDS 12.00 kg;
method: margintrack; results NUMBERS 1.4–1.10 (−24.6 % at PDR against CDS; allocation of 14.95 kg needed).
**7B** Power: gen 45.1 / load 26.5 W (power_budget.py) → 41.2 % margin against EOL capability, above every GSFC
threshold; continuous imaging −2.2 % → operating rule; analytic check 35.6 W from wings alone. **7C** ΔV: 66.9
m/s capability vs 64.1 required (EOSAT-1 rule, +4.3 %) and 74.0 required (ESA rule, −7.2 m/s): two policies,
two answers. **7D** Margin burn-down plot SRR→AR.

Figures: 7.1 compound margin envelope by phase with EOSAT-1 points (`fig_d2_07_1_mass_envelope.py`, data H1);
7.2 power margin vs GSFC ladder (`fig_d2_07_2_power.py`, data H2); 7.3 ΔV stack under two policies
(`fig_d2_07_3_dv.py`, data H3); 7.4 margin history (`fig_d2_07_4_history.py`, data margintrack snapshots).

Analysis: `analysis/00_baseline_check.py` (H1–H3), `analysis/07_margin_history.py`.

Problems (9): redo 7A with all units category C; find the allocation that gives +10 % at CDR; power margin at
β = −20.8° (gen 47.0 W); propellant residual effect; recompute 7C with drag at 1.5× design case; data budget for
two images per pass; memory margin per SRE-PA; margin burn-rate trend from a given table; write the waiver for
continuous imaging.

Sources: ECSS-E-ST-10, ESA-MARGIN, GSFC-1000, CDS-14.1, MPIAT, D1 Ch 8, O1.

### Chapter 8 — Design Definition, Justification and Technical Performance Measurement (≈ 6 000 words)

Learning outcomes:
1. Assemble a design definition file and a design justification file and say what goes in each at PDR and CDR.
2. Select technical performance measures and set their planned profiles and tolerance bands.
3. Run a Phase B trade-off to ECSS-E-ST-10C Annex L, including sensitivity and the decision record.
4. Use the product tree to anchor design files, budgets and the WBS.

Sections:
- 8.1 The product tree as the backbone (ECSS-M-ST-10C §4.3.4)
- 8.2 Design definition file and design justification file
- 8.3 Trade-offs after SRR
  - 8.3.1 The trade-off report
  - 8.3.2 Sensitivity and robustness of a decision
- 8.4 Technical performance measures
  - 8.4.1 Choosing TPMs
  - 8.4.2 Planned profiles, bands and alarms
- 8.5 EOSAT-1's design files and TPMs

Worked examples: **8A** EOSAT-1 product tree from configs (subsystems/*.yaml) with CI numbering; **8B** trade:
disposal by propulsion vs drag device vs natural decay (inputs prop.yaml decay figures 5.0/14.2 yr natural, 1.5/4.2
yr after burn; ΔV 34.3 m/s; mass); **8C** TPM set: wet mass, EOL power margin, ΔV margin, link margin at 5°,
imager GSD (33.4 m, payload.yaml), with planned profiles.

Figures: 8.1 product tree (`fig_d2_08_1_product_tree.py`, data configs); 8.2 trade sensitivity tornado
(`fig_d2_08_2_tornado.py`); 8.3 TPM chart with bands (`fig_d2_08_3_tpm.py`, data margintrack).

Analysis: `analysis/08_disposal_trade.py` (weighted scoring + sensitivity; uses prop.yaml values).

Problems (6): DJF entry for the S-band choice; TPM selection for a comms CubeSat; rerun 8B with weights from
three stakeholders; detect an out-of-band TPM; product tree for UniSat-1; trade report critique.

Sources: ECSS-E-ST-10, ECSS-M-ST-10, NASA-SEH, D1 Ch 4, 13.

---

## Part III — Decisions, risk, cost and readiness

### Chapter 9 — Technical Reviews from SRR to End of Life (≈ 8 000 words)

Learning outcomes:
1. Organise a review to ECSS-M-ST-10-01C: data package, review item discrepancies (RIDs), board, collocation, close-out.
2. State the objectives and success criteria of SRR, PDR, CDR, QR, AR, ORR, FRR, LRR, CRR, ELR and MCR, with NASA equivalents (NPR 7123.1D App. G).
3. Assemble a review data pack from controlled files and judge readiness against criteria.
4. Recognise review failure modes, using the Genesis CDR.

Sections:
- 9.1 What a review is for
- 9.2 Conducting a review (ECSS-M-ST-10-01C)
  - 9.2.1 Data package and RIDs
  - 9.2.2 Board, team and the decision
- 9.3 Design reviews: SRR, PDR, CDR (beyond D1 §16.5)
- 9.4 Production and qualification reviews: QR, AR (NASA SIR, SAR/PSR)
- 9.5 Readiness reviews: ORR, FRR, LRR (with O1 Ch 12)
- 9.6 In-orbit and closing reviews: CRR, ELR, MCR (NASA PLAR, DR, DRR)
- 9.7 When reviews fail: Genesis, and the review that skimmed
- 9.8 EOSAT-1's review campaign

Worked examples: **9A** EOSAT-1 PDR pack generated by `reviewpack` (requirements coverage, margins H1–H3, risk
top 7 X-09, open TBDs, RFD on mass); board outcome GO WITH ACTIONS. **9B** QR criteria and NCR status; **9C** CRR
criteria from O1 COM-013 exit state.

Figures: 9.1 review process timeline with RID flow (`fig_d2_09_1_review_flow.py`); 9.2 ECSS↔NASA review
cross-walk (`fig_d2_09_2_crosswalk.py`); 9.3 RID closure curve (`fig_d2_09_3_rids.py`, data X-07 assumed RIDs).

Problems (8): write RIDs for a sample PDR pack; set CDR entry criteria for EOSAT-1; disposition 12 RIDs; decide
GO/NO GO from a CDR scorecard; ORR checklist from O1 Ch 12; Genesis review redesign; a CubeSat-scale review
plan; map ELR evidence to O1 Ch 19.

Sources: ECSS-M-ST-10-01, ECSS-M-ST-10, NPR-7123, NPR-7120, NASA-PMH, GENESIS-MIB, CUBESAT-101, D1 Ch 16, O1 Ch 12.

### Chapter 10 — Risk Management through the Lifecycle (≈ 6 500 words)

Learning outcomes:
1. Run the ECSS-M-ST-80C process and NASA's RIDM/CRM, and explain how they differ.
2. Maintain a risk register with owners, mitigations, triggers and burn-down plans.
3. Connect risks to margins, cost reserve and schedule margin quantitatively.
4. Recognise organisational risk (normalisation of deviance, schedule pressure) and design countermeasures.

Sections:
- 10.1 Risk after Phase A (from D1 Ch 15)
- 10.2 ECSS-M-ST-80C and NASA NPR 8000.4C
  - 10.2.1 Policy, plan, assessment
  - 10.2.2 Risk-informed decisions and continuous risk management
- 10.3 The register in use
  - 10.3.1 Mitigation plans, triggers and waterfall charts
  - 10.3.2 Risk acceptance and residual risk
- 10.4 Risk, margin and reserve
- 10.5 Organisational risk: Columbia and the safety culture
- 10.6 EOSAT-1's risks from PDR to ELR

Worked examples: **10A** X-09 register; waterfall for R-01 (mass) and R-04 (imager TRL). **10B** expected cost of
risk vs reserve: P80−P50 = 135 kCAD (NUMBERS 4.5) against risk-weighted cost of mitigations. **10C** RIDM on the
disposal approach (links 8B).

Figures: 10.1 5 × 5 matrix with EOSAT-1 risks at PDR and CDR (`fig_d2_10_1_matrix.py`, data X-09); 10.2 risk
waterfall (`fig_d2_10_2_waterfall.py`).

Analysis: `analysis/10_risk_reserve.py`.

Problems (7): score five new risks; write a mitigation plan with trigger; risk acceptance memo; compute exposure
vs reserve; RIDM matrix for an alternative; identify organisational precursors in a case text; register for a
student team.

Sources: ECSS-M-ST-80, NPR-8000, NASA-RMH2, ECSS-Q-ST-10, CAIB, MPIAT, D1 Ch 15.

### Chapter 11 — Cost, Schedule and Earned Value (≈ 8 000 words)

Learning outcomes:
1. Build a product-oriented WBS and dictionary from the product tree (ECSS-M-ST-10C, NASA WBS Handbook).
2. Build an integrated master schedule, find the critical path and size schedule margin.
3. Refine a cost estimate from parametric to bottom-up and express it as a confidence distribution; explain the JCL policy.
4. Compute and interpret EVM indicators (CV, SV, CPI, SPI, EAC, TCPI) and forecast completion.
5. Explain why mass-based CERs fail at CubeSat mass and what to use instead.

Sections:
- 11.1 From product tree to WBS
- 11.2 Scheduling
  - 11.2.1 Networks, critical path, float
  - 11.2.2 Schedule margin and long-lead items
- 11.3 Estimating through the lifecycle
  - 11.3.1 Parametric, analogy, engineering build-up (from D1 Ch 16)
  - 11.3.2 Cost risk, S-curves and the joint confidence level
- 11.4 Earned value management
  - 11.4.1 Performance measurement baseline
  - 11.4.2 Indicators and forecasts
  - 11.4.3 EVM for small projects
- 11.5 EOSAT-1's cost and schedule

Worked examples: **11A** WBS (X-06 lines) and schedule (X-07; 31.4 months to T0). **11B** D1 CERs at EOSAT-1
masses: 6 672 kCAD vs bottom-up 924 kCAD (ratio 7.2). **11C** Monte Carlo: P50 2 126, P70 2 209, P80 2 261
kCAD; moment check 2 265. **11D** EVM at month 15: CPI 0.857, SPI 0.873, EAC 1 465 kCAD, schedule forecast 35.5
months (NUMBERS H5).

Figures: 11.1 WBS tree (`fig_d2_11_1_wbs.py`); 11.2 Gantt with critical path (`fig_d2_11_2_cpm.py`); 11.3 cost
S-curve (`fig_d2_11_3_scurve.py`, data H4); 11.4 EVM PV/EV/AC curves (`fig_d2_11_4_evm.py`, data X-11).

Analysis: `analysis/00_baseline_check.py` (H4–H6), `analysis/11_cpm.py` (critical-path solver, checked against
a hand-solved 6-activity network).

Problems (9): WBS for a 3U; CPM on a 12-activity network; schedule margin rule; P70 from a given set; correlation
effect on P80; EVM from a monthly table; EAC choice argument; cost growth with MPIAT's 30 % underfunding; CER
validity range argument.

Sources: ECSS-M-ST-60, ECSS-M-ST-10, NASA-CEH, NASA-WBS, NASA-SCHED, NASA-EVM, GAO-COST, NPR-7120, MPIAT, D1 Ch 16.

### Chapter 12 — Technology, Manufacturing and Integration Readiness (≈ 6 000 words)

Learning outcomes:
1. Assess TRL with the ISO 16290/ECSS-E-AS-11C and NASA App. E criteria and the evidence each level needs.
2. Run a technology readiness assessment and write a technology plan (ECSS-E-ST-10C Annexes E, F).
3. Explain MRL and IRL and their use at CDR and before production.
4. Connect readiness to model philosophy and to the review gates.

Sections:
- 12.1 Readiness scales (ECSS-E-AS-11C, NPR 7123.1D App. E)
- 12.2 Technology readiness assessment (NASA TRA guide, GAO-20-48G)
- 12.3 The technology plan and matrix
- 12.4 Manufacturing and integration readiness
- 12.5 Readiness, model philosophy and gates
- 12.6 EOSAT-1's readiness path

Worked examples: **12A** EOSAT-1 TRL table (X-05) and the imager path TRL 4→6 by CDR via EM; **12B** TRA for the
1U green-monoprop module with SST-SOA as evidence base.

Figures: 12.1 TRL vs phase for EOSAT-1 units (`fig_d2_12_1_trl.py`, data X-05); 12.2 model philosophy tree
(`fig_d2_12_2_models.py`).

Problems (6): assign TRL from evidence descriptions; TRA steps for a new sensor; MRL for a 20-unit
constellation; IRL of payload–OBC interface; tech plan for a TRL 4 item; discuss TRL misuse cases.

Sources: ECSS-E-AS-11, ECSS-E-HB-11, NPR-7123, NASA-TRA, GAO-TRA, SST-SOA, ECSS-E-ST-10.

### Chapter 13 — Verification Planning and Close-out (≈ 7 000 words)

Learning outcomes:
1. Write a verification plan to ECSS-E-ST-10-02C Rev.1 Annex A with levels, stages and model philosophy.
2. Maintain a verification control document and close requirements with evidence (test report, review-of-design report).
3. Plan the verification-by-analysis that runs on every configuration change.
4. Handle nonconformances, waivers and verification close-out at QR and AR.

Sections:
- 13.1 From ATIR(D) to a verification programme (D1 Ch 14 → here)
- 13.2 The verification plan
  - 13.2.1 Levels, stages, methods
  - 13.2.2 Model philosophy and test facilities
- 13.3 The verification control document
- 13.4 Continuous verification: analysis in CI
- 13.5 Close-out at QR and AR; NCRs and waivers
- 13.6 EOSAT-1's verification close-out (environmental tests themselves: V1)

Worked examples: **13A** VCD for 30 EOSAT-1 requirements (reqtrace); **13B** power_budget.py as automated
verification by analysis (exit status rule: margin ratio ≥ 1.10, no load-shed in nominal); **13C** OR-001…003
verified by demonstration on the simulator (procedure audit gate).

Figures: 13.1 verification flow per level and stage (`fig_d2_13_1_vflow.py`); 13.2 VCD closure curve SRR→AR
(`fig_d2_13_2_vcd.py`, data reqtrace).

Problems (7): write VP section for the propulsion module; method selection for 10 requirements; VCD status
roll-up; CI rule for a link budget; NCR disposition; Genesis "verification by similarity" analysis; close-out
argument for an untestable requirement.

Sources: ECSS-E-ST-10-02, ECSS-Q-ST-10-09, NASA-SEH, GENESIS-MIB, D1 Ch 14.

---

## Part IV — Into orbit and out again; practice

### Chapter 14 — Transition to Operations, In-Orbit Systems Engineering and End of Life (≈ 7 000 words)

Learning outcomes:
1. Specify the systems engineering content of ORR, FRR/LRR, CRR, ELR and MCR, and NASA ORR, FRR, PLAR, DR, DRR.
2. Write operations requirements and verify them before launch.
3. Run in-flight change control for software and on-board parameters.
4. Plan and evidence disposal compliance and close out the project.

Sections:
- 14.1 What operations needs from systems engineering (with O1 Ch 1)
- 14.2 Operations requirements and their verification
- 14.3 Readiness reviews from the SE side
- 14.4 Systems engineering in Phase E
  - 14.4.1 Anomalies as requirements feedback
  - 14.4.2 In-flight changes: software and parameters (Hitomi)
- 14.5 Phase F: disposal, passivation, close-out
- 14.6 EOSAT-1 from ORR to MCR

Worked examples: **14A** ORR evidence: 73 procedures, simulator validation (O1 log); **14B** ELR: residual ΔV
reserve ≥ 38 m/s (prop.yaml policy), disposal 513→390 km, residual life 1.5/4.2 yr; **14C** in-flight parameter
change procedure designed against the Hitomi findings.

Figures: 14.1 hand-over timeline (`fig_d2_14_1_handover.py`); 14.2 ΔV reserve over the mission
(`fig_d2_14_2_dv_reserve.py`, data prop.yaml).

Problems (6): ORR criteria for a ground segment; write OR for safe mode; ELR decision with partial failure; in-
flight software change checklist; MCR report outline; ISED/IADC compliance matrix.

Sources: ECSS-M-ST-10, NPR-7123, NPR-7120, HITOMI, O1 Ch 12, 19, CUBESAT-101.

### Chapter 15 — Tailoring Systems Engineering for CubeSats and University Teams (≈ 6 500 words)

Learning outcomes:
1. Derive a minimum document and review set for a CubeSat from risk, cost and launch-provider obligations.
2. Plan reviews with external boards at university scale.
3. Organise a student team's SE roles, decision rules and hand-overs across academic terms.
4. Judge which SE practices to keep in full, scale down or drop, with reasons.

Sections:
- 15.1 Why tailoring matters more for small projects
- 15.2 What a launch provider and regulator require regardless (CubeSat 101, CDS, licences)
- 15.3 A minimum viable SE set
- 15.4 Reviews at university scale
- 15.5 Teams, turnover and decisions
- 15.6 EOSAT-1 re-planned as a university mission

Worked examples: **15A** EOSAT-1 tailored plan: 4 reviews (SRR+PDR combined, CDR, AR/ORR, FRR) and ~12
documents; residual risk discussion; **15B** effort estimate for SE at 10–15 % of labour [ASSUMPTION, to be
sourced].

Figures: 15.1 full vs tailored document matrix (`fig_d2_15_1_tailoring.py`); 15.2 team turnover vs schedule
(`fig_d2_15_2_turnover.py`).

Problems (6): tailor for a 1U; review board composition; term hand-over plan; requirement count right-sizing;
CubeSat 101 compliance checklist; argue a skipped review.

Sources: CUBESAT-101, CDS-14.1, NPR-7123, ECSS-TREES, MARCO-2019, KASLOW-2016, D1.

### Chapter 16 — Lessons from Documented Failures (≈ 6 000 words)

Learning outcomes:
1. Read an investigation report for its systems engineering causes, separating direct, contributing and organisational causes.
2. Map each cause to the SE process (interfaces, verification, reviews, margins, CM, risk culture) that should have caught it.
3. Turn lessons into checks in a project's own plans and tools.

Sections:
- 16.1 How to read an investigation report
- 16.2 Interfaces and units: Mars Climate Orbiter
- 16.3 Margins under fixed constraints: the Mars Program assessment
- 16.4 Verification and review: Genesis
- 16.5 Organisation and culture: Columbia
- 16.6 Operations change control: Hitomi
- 16.7 A small mission that worked: MarCO
- 16.8 From lessons to checks on EOSAT-1

Worked example: **16A** a cause → process → check table; each check implemented as a reqtrace or reviewpack rule
for EOSAT-1.

Figures: 16.1 cause-to-process matrix (`fig_d2_16_1_causes.py`, data typed from the reports).

Problems (6): analyse a short report; map causes to processes; design a check; compare MCO reports (MIB vs JPL
SRB); write a lesson for your own team; critique a lessons-learned database entry.

Sources: MCO-MIB, MCO-SRB, MPIAT, GENESIS-MIB, CAIB, HITOMI, MARCO-2019, STECKLEIN-2004.

---

### Chapter 17 — Product Lines and Repeatable Builds (≈ 2 000 words; added 2026-12-15)

Added after the GenCube review. Sections: 17.1 one spacecraft or a platform; 17.2 the backbone as a controlled
interface (ISO 17981 common pins, GenCube GC-A profile; no vendor pin tables); 17.3 parts as interface records
(source, status, completeness by data group, public and private tiers); 17.4 configurable to be compatible
(machine checks, adapters, no inhibit on an adapter); 17.5 configuration management for a line (platform and
mission baselines, variant identity, effectivity); 17.6 budgets and margins (envelopes, thermal and grounding
classes); 17.7 reviews, documents and verification (Table 17.1; qualification of repeated builds is outside the
book); 17.8 what stays slow; 17.9 the examples. Not yet written, to add in a later pass: a worked example on the
second, buildable example once it exists (interface check report, reused document set, delta review); figures;
an analysis script (the chapter computes no numbers). The fleet qualification route is not taught (owner ruling).

## Appendices (≈ 10 000 words)

- **A — EOSAT-1 systems engineering data pack**: requirement baseline summary, interface list, budgets by phase,
  risk register, review dates (generated from YAML).
- **B — `reqtrace` user guide and validation cases** (TOOLS.md §2.1).
- **C — `margintrack` user guide and validation cases** (reproduces D1 §8.4.2 and H1–H3).
- **D — `reviewpack` and EVM: user guide and validation cases**.
- **E — Review criteria cross-reference**: ECSS reviews vs NASA reviews, objectives and evidence.
- **F — Glossary (EN/FR) and acronyms**.
- **G — Register of design-review findings** (added while drafting; D2-DR-01 to D2-DR-23 since 15 December 2026).

## Analysis scripts needed (all in `analysis/`)

As written: see the list under "As written" above (21 scripts, all rerun without failure on 2026-12-01). Each prints its numbers for NUMBERS.md and carries one independent check.

## Interfaces with other volumes

| Volume | D2 takes | D2 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Phase 0/A method and results: requirement writing (Ch 5), function tree (Ch 6), N² and Table 8.4 margins (Ch 8), V&V methods (Ch 14), 5 × 5 risk and FMECA (Ch 15), cost methods and SRR/PDR criteria (Ch 16) | the post-SRR continuation; corrections found (margin ladder use, CER ranges) via the editor |
| D3 *Space Environment* | environment specification as requirements (radiation, atomic oxygen, debris flux) | requirement format and traceability rules; review placement of environment analyses |
| D4 *Product Assurance and Reliability* | dependability, FMECA, parts and NCR depth; ECSS-Q branch detail | PA plan's place in the project (Ch 3), risk register interface (X-09), NCR/waiver process frame; agree who owns the risk register |
| S1–S8 (subsystems) | each subsystem's budget contributions, ICD content, TRL evidence, verification methods | budget and margin rules, ICD template, requirement IDs (SSR-xxx), review criteria each subsystem must meet |
| P1 *Optical Payloads*, P2 *RF Payloads* | imager performance requirements and TRL path (P1); RF payload requirement patterns (P2) | payload requirement allocation and ICD with the bus |
| V1 *Assembly, Integration and Test* | test campaign, facilities, test reports | verification plan, VCD and model philosophy; QR/AR criteria |
| V2 *Launch Interfaces and Procurement* | dispenser ICD and the mission-specific mass allocation (X-02); procurement and supplier management | the launch interface's place in interface management and the RFD process |
| O1 *Spacecraft Mission Operations* | phases, ORR, cards, number log, EOSAT-1 operational facts | operations requirements and their verification before ORR; ELR/MCR SE content |
| O2 *Signals from Orbit* | link budget method and margins | link-margin requirement and its trace |
| O3 *Space Situational Awareness Analysis* | conjunction and lifetime analyses (CAM ΔV, disposal) | requirement and review placement of those analyses |
| L1 *Space Law, Licensing and Export* | licence obligations (ISED, registration, export control) as requirements | compliance matrix pattern |
| L2 *Space Sustainability* | debris-mitigation requirements and their evidence | disposal requirement trace and ELR evidence |

## Open questions for the author (≤ 8)

1. **Launch mass allocation (X-02).** EOSAT-1's 12.40 kg wet mass exceeds the CDS 6U typical maximum (12.00 kg). May D2 tell the story as an SRR requirement broken in Phase B and resolved by a deviation and a mission-specific dispenser allocation? Which public dispenser user guide should V2 and D2 use for the value (≥ 14.95 kg needed for zero margin at PDR)?
2. **Unallocated 0.77 kg (X-01).** Correct `tcs.yaml` (structure node 3.97 kg) or keep the gap as D2's status-accounting example?
3. **Cost baseline (X-06).** Accept the scaled bottom-up (2 108 kCAD, all assumed) or provide real quotes/ranges? Keep CAD?
4. **Fictional history (X-07, X-10).** Is a back-dated 2024–2026 project history acceptable, with the real config rulings re-dated as Phase B–D changes? And confirm 2 years of routine operations with the 3-year EPS case as margin (X-08).
5. **ΔV policy conflict (H3).** EOSAT-1 closes under its own 5 % + 10 % rule (+2.8 m/s) but not under ESA's assessment-study rule (−7.2 m/s). Present this openly as a teaching point?
6. **Tools.** Build `reqtrace`, `margintrack` and `reviewpack` as `tools/` packages, or as SpaceCDF features? Who owns the risk register (D2 or D4) and the VCD (D2 or V1)?
7. **MBSE emphasis.** SysML v2 textual (pilot implementation) as the primary notation with Capella second, and no SysML v1 tool chapter — agreed?
8. **Balance ECSS/NASA and Canada.** Lead with ECSS and give NASA equivalents once (as D1/O1), and should CSA project practice appear (only if public sources exist)?
