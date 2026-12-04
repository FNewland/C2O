# S7 — Flight Software: Processor and FPGA — Volume plan

Status: research plan (2026-12-01); all 16 chapters, six appendices, front and back matter drafted (2026-12-01/02) and reviewed (2026-12-03), see "As written" below. Source keys refer to `SOURCES.md`;
numbers H1–H5 to `NUMBERS.md`; extensions E-1 to E-9 to `EOSAT1_EXTENSIONS.md`; tools to `TOOLS.md`.

## Purpose and audience

S7 teaches how to design, build, verify and maintain the software and programmable logic that run a small
spacecraft: the on-board software (OBSW) on the processor and the functions placed in an FPGA beside it. It is
written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft
design (D1, *Concurrent Spacecraft Design*) and have met the operator's view of packets, services and on-board
automation (O1, *Spacecraft Mission Operations*, Ch. 3). Readers should be able to program in C and Python and
read a state machine; no prior HDL is assumed.

At the end of the book a reader can take the on-board software requirements of a mission, choose an
architecture, operating system and framework, implement the PUS-C services the mission needs, put the
link-layer functions into an FPGA, show by analysis and test that both meet their requirements, and hand over a
system that operators can patch in flight.

The flight example is EOSAT-1, whose OBSW is modelled in the open simulator (`sim/`). The simulator stands in
for the flight software throughout: its service dispatcher, OBCP engine, FDIR, memory map and stores are the
executable reference that each chapter reads, measures and extends. Two open frameworks, F Prime and NASA cFS,
are used for hands-on exercises (Appendix E).

Target: 16 chapters in five parts plus five appendices, about 120 000 words. As written: 16 chapters and six appendices (A–F).

## As written (integrating review, 2026-12-03)

This section records the volume as drafted and reviewed; where it differs from the research plan below, this section wins (brief §9). The per-chapter plans that follow are kept as the record of intent.

| File | Title | Words | Figures | Tables | Scripts cited | Findings |
|---|---|---|---|---|---|---|
| `00_front_matter.md` | Title page, How to Use This Book, Using This Book with the C2O Tools | 2 161 | 0 | 0 | — | 01, 31 |
| `01_role_and_requirements.md` | Chapter 1 — Flight Software in the Spacecraft | 7 217 | 3 | 7 | `00_baseline_check.py`, `ch01_budgets.py` | 01, 02 |
| `02_software_engineering.md` | Chapter 2 — Software Engineering for Space | 5 883 | 3 | 3 | `ch02_criticality.py` | — |
| `03_real_time.md` | Chapter 3 — Real-Time Foundations | 6 080 | 3 | 1 | `ch03_inversion.py`, `ch03_rta.py` | 02, 03 |
| `04_os_frameworks.md` | Chapter 4 — Operating Systems, Frameworks and the Boot Chain | 6 137 | 4 | 3 | `ch04_boot_timeline.py`, `ch04_platform_trade.py`, `ch04_service_map.py` | 04 |
| `05_space_link.md` | Chapter 5 — The Space Link Seen from Software | 7 766 | 3 | 6 | `ch05_link_overheads.py`, `ch07_clock_budget.py` | 05, 06, 07, 08, 09, 11 |
| `06_pus_core.md` | Chapter 6 — PUS-C Commanding, Telemetry and the Database | 6 649 | 3 | 3 | `ch06_pus_core.py` | 06, 10, 11, 12, 13, 14 |
| `07_time.md` | Chapter 7 — On-Board Time | 5 754 | 3 | 3 | `ch05_link_overheads.py`, `ch07_clock_budget.py` | 15, 16, 17, 18 |
| `08_autonomy.md` | Chapter 8 — On-Board Autonomy: Monitoring, Event-Action and OBCPs | 6 039 | 3 | 4 | `ch08_autonomy.py` | 13, 19, 20, 21 |
| `09_fdir.md` | Chapter 9 — FDIR in Software | 9 182 | 3 | 3 | `ch09_fdir_latency.py`, `ch10_contacts.py` | 03, 04, 21, 22 |
| `10_storage_memory.md` | Chapter 10 — Storage, Files and Memory | 7 298 | 3 | 3 | `ch10_contacts.py`, `ch10_edac_scrub.py`, `ch10_store_fill.py` | 23, 24, 25 |
| `11_maintenance.md` | Chapter 11 — Software Maintenance in Flight | 6 260 | 3 | 2 | `ch10_contacts.py`, `ch11_patch_uplink.py` | 04, 25, 26, 27 |
| `12_fpga_hdl.md` | Chapter 12 — FPGA Functions and HDL Design | 8 064 | 4 | 3 | `ch12_encoder_timing.py`, `ch12_reference_check.py` | 05 |
| `13_hdl_verification.md` | Chapter 13 — HDL Verification and Radiation Mitigation | 7 787 | 3 | 4 | `ch13_bch_golden.py`, `ch13_coverage.py`, `ch13_tmr_reliability.py`, `ch13_wd_formal.py` | 05 |
| `14_fault_tolerance.md` | Chapter 14 — Fault-Tolerant and Safe Software | 6 916 | 3 | 3 | `ch14_gps_plausibility.py`, `ch14_p10_review.py`, `ch14_saturation.py` | 13, 16, 28, 29, 30 |
| `15_vv.md` | Chapter 15 — Software Verification and Validation | 6 089 | 3 | 4 | `ch15_coverage_example.py`, `ch15_test_inventory.py` | — |
| `16_security.md` | Chapter 16 — Security Basics | 5 608 | 2 | 5 | `ch16_sdls_overhead.py`, `ch16_threats.py` | 27, 31 |
| `91_appendix_a_pus.md` | Appendix A — EOSAT-1 PUS-C Service Reference | 4 316 | 0 | 19 | — | — |
| `92_appendix_b_ccsds.md` | Appendix B — CCSDS Field Reference | 1 887 | 0 | 11 | — | 05, 06, 11 |
| `93_appendix_c_tools.md` | Appendix C — Tool Validation Cases | 1 264 | 0 | 4 | — | 05 |
| `94_appendix_d_glossary.md` | Appendix D — Glossary | 1 727 | 0 | 1 | — | — |
| `95_appendix_e_labs.md` | Appendix E — Laboratory Exercises with F Prime and cFS | 1 698 | 0 | 1 | — | — |
| `96_appendix_f_findings.md` | Appendix F — Register of Design-Review Findings | 2 873 | 0 | 2 | — | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 51, 52, 53, 54, 55, 61, 62, 63, 64, 65, 71, 72, 73, 74, 81, 82, 83 |
| `99_back_matter.md` | About This Book | 1 611 | 0 | 0 | — | — |

Total ≈ 126 266 words including code listings in prose files; figures 49, tables 95.

**Sections as written (Chapters 1–16).**

- Chapter 1: 1.1 What flight software does; 1.2 Where on-board software requirements come from; 1.3 The EOSAT-1 on-board software; 1.4 First budgets; 1.5 How this book is organised around the simulator
- Chapter 2: 2.1 Why process matters for code that cannot be reached; 2.2 The ECSS software standards; 2.3 The NASA framework; 2.4 Criticality analysis; 2.5 Tailoring for small missions; 2.6 Configuration management of software; 2.7 Reuse and qualification of existing software
- Chapter 3: 3.1 Time-driven and event-driven software; 3.2 The task model; 3.3 Fixed-priority scheduling; 3.4 Shared resources; 3.5 Cyclic executives and rate groups; 3.6 Budgets and margins: processor, stack and heap; 3.7 Watchdogs and the schedule
- Chapter 4: 4.1 Platform choices; 4.2 Flight software frameworks; 4.3 The boot chain; 4.4 Redundancy management in software; 4.5 Device drivers and the hardware abstraction
- Chapter 5: 5.1 The stack, and the line between software and logic; 5.2 Space packets; 5.3 TM transfer frames; 5.4 TC transfer frames and COP-1; 5.5 Synchronisation and coding as interfaces; 5.6 Budgets: from parameters to channel bits; 5.7 Design-review findings from this chapter
- Chapter 6: 6.1 A service-oriented OBSW; 6.2 Telecommand acceptance and S1; 6.3 Housekeeping (S3); 6.4 Events (S5); 6.5 Functions (S8), devices (S2), parameters (S20) and test (S17); 6.6 Tailoring PUS-C for a small spacecraft; 6.7 The database as code; 6.8 Design-review findings from this chapter
- Chapter 7: 7.1 Clocks on board and on the ground; 7.2 The CUC and its epoch; 7.3 Drift and its budget; 7.4 Setting and correlating time (S9); 7.5 GPS discipline and holdover; 7.6 Time-based scheduling (S11); 7.7 Reboot and time; 7.8 Design-review findings from this chapter
- Chapter 8: 8.1 Autonomy levels and the OBSW; 8.2 S12 on-board monitoring; 8.3 S19 event-action; 8.4 OBCPs; 8.5 Mode management; 8.6 Design-review findings from this chapter
- Chapter 9: 9.1 FDIR as a software function; 9.2 From FMECA to rules; 9.3 The hierarchy on EOSAT-1; 9.4 Safe mode as software; 9.5 Fault propagation models; 9.6 Phase gating and its traps; 9.7 Latency and false alarms; 9.8 Watchdog recovery; 9.9 Worked example 9.3: software FMECA of the S19 dispatcher
- Chapter 10: 10.1 Memories on board; 10.2 Packet stores (S15); 10.3 Large data (S13) and EOSAT-1's ground-driven blocks; 10.4 Files and CFDP; 10.5 Memory management (S6); 10.6 EDAC, scrubbing and upsets
- Chapter 11: 11.1 Why spacecraft software changes after launch; 11.2 Kinds of change: parameters, tables, patches, images; 11.3 The upload chain; 11.4 Image management; 11.5 Ground reference and configuration control; 11.6 How long does an upload take?; 11.7 Lessons from flight
- Chapter 12: 12.1 Why logic instead of code; 12.2 FPGA technologies for space; 12.3 HDL for software engineers; 12.4 Clocks, resets and domain crossings; 12.5 The processor interface: registers and interrupts; 12.6 Reference designs for EOSAT-1; 12.7 The ECSS-E-ST-20-40C flow and ECSS-Q-ST-60-03C assurance
- Chapter 13: 13.1 Verification planning for FPGAs; 13.2 Testbenches and reference models; 13.3 Coverage; 13.4 Formal property checking; 13.5 Static timing and lint; 13.6 Radiation effects in FPGAs; 13.7 From simulation to board
- Chapter 14: 14.1 Faults, errors and failures in software; 14.2 Defensive design; 14.3 Coding standards; 14.4 Memory protection, stacks and heaps; 14.5 Software fault tolerance; 14.6 Case studies; 14.7 EOSAT-1 defects as lessons; 14.8 Worked examples
- Chapter 15: 15.1 Verification and validation of software; 15.2 The verification plan and traceability; 15.3 Unit testing and coverage; 15.4 Static analysis and reviews; 15.5 Integration testing; 15.6 Software-in-the-loop with the simulator; 15.7 Hardware-in-the-loop and the flatsat; 15.8 Qualification, acceptance and regression; 15.9 Independence: ISVV and IV&V
- Chapter 16: 16.1 Why small spacecraft need security; 16.2 Threats and the threat model; 16.3 Space Data Link Security; 16.4 Securing commanding on EOSAT-1; 16.5 Keys, boot and recovery; 16.6 Security in the life cycle

**Deviations from the research plan.**

1. A sixth appendix, F, *Register of Design-Review Findings*, collects the 31 findings S7-DR-01 to S7-DR-31 (Table F.1) and maps the provisional numbers used in drafting (Table F.2). Every chapter now uses the final identifiers; each chapter closes its technical sections with a findings section.
2. None of the four planned C2O tools (`linkbudget-fsw`, `rtsched`, `hdlkit`, `fswlab`) was built. The series tool map grouped them into T18 `fsw_kit` and T17 `fpga_flow` (S6). The chapters compute with the volume's own scripts in `analysis/`, and Appendix C gives the benchmark cases those scripts reproduce.
3. Analysis scripts are named `chNN_*.py` (not `NN_*.py` as planned), several chapters have more than one, and Chapters 2 and 6 gained scripts the plan did not list (`ch02_criticality.py`, `ch06_pus_core.py`). Appendix A is written directly rather than generated by `gen_appendix_a.py`.
4. Figure numbering and order differ from the plan in several chapters (for example Ch. 3: Figure 3.1 is the utilisation bound and 3.2 the Gantt chart; Ch. 4 has the trade matrix as Figure 4.1). The chapter files are authoritative.
5. Chapter 5 added two extensions, E-10 (TC link-layer parameters: VC 0, no segment header, FOP window K = 20, FARM window W = 40) and E-11 (CLCW in every TM frame), recorded in `EOSAT1_EXTENSIONS.md`.
6. The longest pass used throughout is 570 s from the simulator's propagator (Ch. 10, 11), replacing the 514 s `ttc.yaml` comment value of NUMBERS H4c; the full-image upload is 2.25 longest passes.
7. The CCSDS 660.0-B-2 citation for XTCE could not be confirmed in review and was replaced by the OMG XTCE 1.2 specification (key XTCE-OMG).
8. Problems: every chapter now has a full answer or an answer outline for each problem (several design problems in Ch. 9–16 had none before review).
9. Front matter: the planned conventions are kept; the preface adds a short "Numbers" section naming the three configuration/manual inconsistencies the chapters meet.

---

## Structure at a glance

| Part | Chapters | Theme |
|---|---|---|
| I Foundations | 1 Role and requirements; 2 Software engineering for space; 3 Real-time foundations | What OBSW must do and the process that makes it trustworthy |
| II Architecture and platforms | 4 Operating systems, frameworks and the boot chain; 5 The space link seen from software | Where the code runs and how bytes leave and enter |
| III Services | 6 PUS-C commanding, telemetry and the database; 7 On-board time; 8 On-board autonomy; 9 FDIR in software; 10 Storage, files and memory; 11 Software maintenance in flight | The functions of a PUS-based OBSW, one per chapter |
| IV Programmable logic | 12 FPGA functions and HDL design; 13 HDL verification and radiation mitigation | Moving functions into fabric and proving them |
| V Assurance | 14 Fault-tolerant and safe software; 15 Verification and validation; 16 Security | Showing it works, and keeping it safe |
| Appendices | A EOSAT-1 PUS-C service reference; B CCSDS field reference; C Tool validation cases; D Glossary; E Laboratory exercises with F Prime and cFS; F Register of design-review findings (added in drafting) | |

Each chapter opens with a short paragraph and learning outcomes and closes with a summary, problems and
references, as in O1. Every worked example states inputs, method, result with units and the sanity check.

---

## Front matter (`chapters/00_front_matter.md`, ~2 500 words)

Title page text; preface (who it is for; how to read it: Part I then any of II–V; EOSAT-1 in one paragraph with
the OBDH facts: cold-redundant LEON3FT OBCs at 80 MHz with RTEMS, 256 MB EDAC RAM, 2 GB flash, dual CAN,
boot loader and application APIDs 2 and 1, 220 telecommands over 15 PUS services); connections to D1, O1 and
the other volumes; "Using this book with the C2O tools" (simulator, `tools/linkbudget-fsw`, `rtsched`,
`hdlkit`, `fswlab`); conventions (TC[s,st]/TM[s,st] as O1; mnemonics in sans-serif; hexadecimal as `0x…`;
UK spelling; ECSS terms with NASA equivalents given once).

---

## Chapter 1 — Flight software in the spacecraft (`01_role_and_requirements.md`, ~6 000 words)

**Learning outcomes.** The reader can:
1. List the functions of a spacecraft's OBSW and allocate each to processor software, FPGA logic or ground.
2. Derive OBSW requirements from mission, operations and subsystem needs, with a verification method for each.
3. Describe EOSAT-1's OBSW architecture (boot loader, application, services, FPGA functions) from its configuration.
4. Estimate the processing, memory and data-rate budgets of an OBSW at concept level and state their margins.

**Sections.**
- 1.1 What flight software does
  - 1.1.1 Functions: commanding, telemetry, time, autonomy, FDIR, data, maintenance
  - 1.1.2 Processor, FPGA or ground: an allocation method
  - 1.1.3 The cost of software on a small mission
- 1.2 Where OBSW requirements come from
  - 1.2.1 Mission and operations (ECSS-E-ST-70-11C operability requirements)
  - 1.2.2 Subsystems as clients (AOCS, EPS, TCS, payload)
  - 1.2.3 Writing verifiable software requirements
- 1.3 The EOSAT-1 on-board software
  - 1.3.1 OBC hardware as the software sees it (E-2)
  - 1.3.2 Boot loader and application: two programs, two APIDs
  - 1.3.3 Services, functions and parameters (220 TCs, 120 functions)
  - 1.3.4 What the FPGA does (E-1)
- 1.4 First budgets
  - 1.4.1 CPU and memory budget with margins (H5b, E-9)
  - 1.4.2 Telemetry generation budget (H1a, H1b)
  - 1.4.3 Non-volatile memory budget (images, stores, configuration)
- 1.5 How this book is organised around the simulator

**EOSAT-1 worked examples.**
- WE1.1 Function allocation table for EOSAT-1: inputs `manual/04_obdh.md` §2–5, `tc_catalog.yaml` service counts, E-1; method: allocation criteria (latency, bit-level throughput, criticality, changeability); result table; check: every TC service has exactly one on-board owner.
- WE1.2 OBSW resource budget: inputs `obdh.yaml` `cpu_baseline_pct = 35.0`; RAM 256 MB, flash 2 GB (`04_obdh.md` §2.1); `memory_map.yaml` regions; method: sum allocations, apply E-9 margins; check: H5b.
- WE1.3 HK generation budget: inputs `hk_structures.yaml`; result 1755.4 bit/s all SIDs, 847.7 bit/s boot set (H1a, H1b); check: TMBuilder second route.

**Figures.**
- Fig 1.1 Context diagram of the OBSW: ground, radio, FPGA, processor, subsystems over CAN, mass memory. Script `figures/scripts/fig_s7_01_1_context.py` (matplotlib boxes; data: `04_obdh.md` §2, E-1).
- Fig 1.2 Software layers of EOSAT-1 (boot loader, RTOS, services, applications). Script `fig_s7_01_2_layers.py`.
- Fig 1.3 Bar chart of HK generation per SID. Script `fig_s7_01_3_hk_per_sid.py` (data: `analysis/00_baseline_check.json` `per_sid`).

**Analysis scripts.** `00_baseline_check.py` (H1, H5).

**Problems.**
1. Allocate a JPEG-like compressor, a star-tracker centroid loop and an S12 limit check to processor, FPGA or ground, with reasons.
2. Rewrite five vague OBSW requirements as verifiable ones and give each a verification method.
3. Recompute the HK generation rate if the AOCS report is sent at 1 s instead of 4 s; what rung duty results?
4. Enabling one more SID in the boot set: which SIDs can be added and still fit the SAFE rung (H1b)?
5. Size the non-volatile memory for two application images, the configuration store and the four S15 stores.
6. Compare EOSAT-1's OBSW function list with D1 Table 12.3.4; what does EOSAT-1 add, and why?

**Sources.** ECSS-E-40, ECSS-E-70-11, ECSS-PUS, SOA-2026, NPR-7150; D1 Ch. 12, O1 Ch. 3 (by title).

---

## Chapter 2 — Software engineering for space (`02_software_engineering.md`, ~6 500 words)

**Learning outcomes.**
1. Explain the ECSS-E-ST-40C Rev.1 software life cycle, its reviews and its main documents, and map them to NASA NPR 7150.2D.
2. Classify software by criticality (ECSS-Q-ST-80C Rev.2 categories, NASA classes) and state what each category demands.
3. Tailor the process for a small team and a CubeSat without losing traceability.
4. Set up configuration management and a software development plan for EOSAT-1's OBSW.
5. Decide how to qualify reused software (RTOS, framework, simulator code).

**Sections.**
- 2.1 Why process matters for code that cannot be reached
- 2.2 The ECSS software standards
  - 2.2.1 ECSS-E-ST-40C Rev.1: processes and reviews (SRR, PDR, CDR, QR, AR)
  - 2.2.2 ECSS-Q-ST-80C Rev.2: software product assurance
  - 2.2.3 Handbooks: E-HB-40A, Q-HB-80-01A (reuse), Q-HB-80-03A (dependability), Q-HB-80-04A (metrics)
- 2.3 The NASA framework
  - 2.3.1 NPR 7150.2D and software classes
  - 2.3.2 NASA-STD-8739.8B: assurance, safety and IV&V
  - 2.3.3 Mapping ECSS categories to NASA classes
- 2.4 Criticality analysis
  - 2.4.1 From system FMECA to software criticality
  - 2.4.2 EOSAT-1 classification (E-4)
- 2.5 Tailoring for small missions
  - 2.5.1 What can be merged, what cannot be dropped
  - 2.5.2 Agile within ECSS (E-HB-40-01A)
- 2.6 Configuration management of software
  - 2.6.1 Baselines, versions, builds (`sw_version` 0x030B)
  - 2.6.2 The database as a configuration item (XTCE)
- 2.7 Reuse and qualification of existing software

**Worked examples.**
- WE2.1 Criticality classification of EOSAT-1 OBSW components: inputs `fdir/fault_propagation.yaml`, `manual/08_fdir.md` §3, E-4; method: consequence of failure per component; result: category table; check: every component in the safe-mode chain is category B.
- WE2.2 Tailored review plan and document tree for a three-person team: method from ECSS-E-40 and E-HB-40-01; check: each E-40 review has its entry products.
- WE2.3 Reuse assessment of RTEMS and cFS against ECSS-Q-HB-80-01A questions.

**Figures.** Fig 2.1 Software V-model with ECSS reviews (script `fig_s7_02_1_vmodel.py`); Fig 2.2 ECSS category vs NASA class mapping chart (table rendered, `fig_s7_02_2_class_map.py`); Fig 2.3 Software CM flow (branch, tag, build, release, upload) (`fig_s7_02_3_cm.py`).

**Analysis scripts.** None.

**Problems.** (1) Classify five functions of another CubeSat; (2) draft the outline of a software development plan; (3) list what changes in Ch. 15 if the FDIR chain is category C; (4) build a requirement-to-test trace for three S12 requirements; (5) argue for or against reusing the simulator's Python service dispatcher as flight code; (6) map ECSS-E-40 reviews to NASA life-cycle reviews.

**Sources.** ECSS-E-40, ECSS-Q-80, ECSS-E-HB-40, ECSS-E-HB-40-01, ECSS-Q-HB-80-01, ECSS-Q-HB-80-03, ECSS-Q-HB-80-04, NPR-7150, NASA-8739.8, NASA-SWEHB, CCSDS-660.

---

## Chapter 3 — Real-time foundations (`03_real_time.md`, ~7 000 words)

**Learning outcomes.**
1. Model OBSW as periodic and sporadic tasks with periods, deadlines and worst-case execution times.
2. Derive and apply the rate-monotonic utilisation bound and exact response-time analysis.
3. Explain priority inversion and apply priority inheritance or ceiling protocols.
4. Measure and budget CPU load, stack and memory, and set a watchdog period consistent with the schedule.

**Sections.**
- 3.1 Time-driven and event-driven software
- 3.2 The task model
  - 3.2.1 Periods, deadlines, jitter
  - 3.2.2 Worst-case execution time: measurement and analysis
- 3.3 Fixed-priority scheduling
  - 3.3.1 Rate-monotonic priority assignment
  - 3.3.2 The utilisation bound, derived
  - 3.3.3 Response-time analysis
- 3.4 Shared resources
  - 3.4.1 Mutexes, semaphores and queues (FreeRTOS, RTEMS)
  - 3.4.2 Priority inversion: Mars Pathfinder
  - 3.4.3 Inheritance and ceiling protocols
- 3.5 Cyclic executives and rate groups
- 3.6 Budgets and margins: CPU, stack, heap
- 3.7 Watchdogs and the schedule

**Worked examples.**
- WE3.1 Schedulability of the EOSAT-1 task set: inputs E-3 (0.5 s / 1 s / 10 s rate groups, WCETs), consistent with `obdh.yaml` `cpu_baseline_pct = 35.0` and `mission.yaml` `sim_tick_hz = 1.0`; method: utilisation bound then RTA; result: response times; check: event simulation over the 10 s hyperperiod (`tools/rtsched`).
- WE3.2 Watchdog period check: inputs H5a = 30 s, RG-1 period 1 s; method: worst-case kick interval under overload; check: limiting case with RG-A overrunning.
- WE3.3 Priority inversion reproduced in `rtsched` with a three-task Pathfinder-like set (PATHFINDER), with and without inheritance.

**Figures.** Fig 3.1 Gantt chart of the EOSAT-1 rate groups over one hyperperiod (`fig_s7_03_1_gantt.py`, data from `analysis/03_rta.py`); Fig 3.2 Utilisation bound n(2^{1/n} − 1) vs n (`fig_s7_03_2_llbound.py`, closed form); Fig 3.3 Priority-inversion timeline with and without inheritance (`fig_s7_03_3_inversion.py`, `rtsched` output).

**Analysis scripts.** `03_rta.py`.

**Problems.** (1) RTA by hand for a four-task set; (2) find the largest AOCS WCET that keeps RG-1 schedulable; (3) show the bound tends to ln 2; (4) design a cyclic executive for the E-3 set and compare; (5) a CPU-spike failure raises load to 90 %: which deadlines fail first? (simulator `cpu_spike` injection); (6) choose a watchdog period for a 0.1 s control loop; (7) explain why the Pathfinder fix could be uplinked.

**Sources.** FREERTOS-BOOK, RTEMS-DOC, PATHFINDER, FPRIME-UM (rate groups), LL73 (further reading only).

---

## Chapter 4 — Operating systems, frameworks and the boot chain (`04_os_frameworks.md`, ~7 000 words)

**Learning outcomes.**
1. Compare bare-metal, RTOS and Linux platforms for an OBC against timing, footprint, heritage and licence criteria.
2. Describe the architectures of NASA cFS (software bus, OSAL/PSP, apps) and F Prime (components, ports, topologies) and map EOSAT-1's functions onto each.
3. Design a boot chain with a protected boot loader, two application images and safe recovery.
4. Explain how the OBSW manages redundant units and buses (OBC-A/B, CAN-A/B).

**Sections.**
- 4.1 Platform choices
  - 4.1.1 Bare metal and cyclic executives
  - 4.1.2 RTOS: FreeRTOS, RTEMS, Zephyr (SOA-2026 Table 8-6)
  - 4.1.3 Linux on payload processors
- 4.2 Flight software frameworks
  - 4.2.1 Why a framework (SOA-2026 §8.3.2)
  - 4.2.2 NASA cFS: cFE, OSAL, PSP and the app suite
  - 4.2.3 F Prime: components, ports, FPP, rate groups
  - 4.2.4 Others: GERICOS, NanoSat MO Framework, RODOS (pointers only)
  - 4.2.5 Mapping EOSAT-1 services onto cFS apps and F Prime components
- 4.3 The boot chain
  - 4.3.1 Boot ROM, boot loader, application
  - 4.3.2 EOSAT-1 boot states and the restricted command set
  - 4.3.3 Image verification and selection (E-7)
- 4.4 Redundancy management in software
  - 4.4.1 Cold-redundant OBCs
  - 4.4.2 Dual CAN bus and bus isolation (ECSS-E-ST-50-15C)
- 4.5 Device drivers and the hardware abstraction

**Worked examples.**
- WE4.1 EOSAT-1 service-to-app mapping for cFS and for F Prime: inputs `mcs/pus_services.yaml` service list; result table; check: every service mapped once; gaps listed (e.g. PUS S12/S19 vs cFS LC/SC apps).
- WE4.2 Boot timeline: inputs `04_obdh.md` §3 (auto-boot after 10 s; three watchdog resets), H5a; method: state machine trace; result: time from reset to application under each branch; check: simulator run of `test_obc_startup_bootloader.py` scenario.
- WE4.3 Platform trade study (bare metal / FreeRTOS / RTEMS / Linux) for EOSAT-1 with weighted matrix; check: sensitivity of the winner to weights.

**Figures.** Fig 4.1 cFS layered architecture redrawn (`fig_s7_04_1_cfs.py`, from CFS docs); Fig 4.2 F Prime component/port diagram of a reduced EOSAT-1 (`fig_s7_04_2_fprime.py`); Fig 4.3 EOSAT-1 boot state machine (`fig_s7_04_3_boot.py`, data `04_obdh.md` §3, event IDs 0x0050–0x0056 from `event_catalog.yaml`); Fig 4.4 Trade-study matrix (`fig_s7_04_4_trade.py`).

**Analysis scripts.** `04_boot_timeline.py`.

**Problems.** (1) Weighted trade for a different mission; (2) write the topology of three F Prime components for S17; (3) list cFS apps that implement S3, S11 and S12 equivalents; (4) design the boot-loader command set and justify each command (compare `04_obdh.md` §3.2); (5) what happens if both images fail CRC (E-7)?; (6) bus-off on CAN-A during a burn: trace the software response.

**Sources.** SOA-2026, FREERTOS-BOOK, RTEMS-DOC, CFS, CFS-ETD, OSAL, CFS-TRAIN, FPRIME, FPRIME-UM, FPRIME-SSC, ECSS-CAN, ECSS-Q-HB-80-01, GAISLER.

---

## Chapter 5 — The Space Link Seen from Software (`05_space_link.md`, ~6 500 words)

**Learning outcomes.**
1. Build and parse CCSDS space packets and PUS-C secondary headers octet by octet.
2. Explain TM and TC transfer frames, virtual channels, the CLCW and COP-1 from the software's side.
3. Compute packet, frame and coding overheads and the channel rate needed for a telemetry budget.
4. Divide link functions between software and FPGA and define the interface between them.

**Sections.**
- 5.1 The stack, and the line between software and logic
- 5.2 Space packets
  - 5.2.1 Primary header fields and APID plans
  - 5.2.2 PUS-C secondary headers and EOSAT-1 tailoring
  - 5.2.3 Packet error control
- 5.3 TM transfer frames
  - 5.3.1 Frame structure, VCs 0/1/7
  - 5.3.2 Operational control field and CLCW
  - 5.3.3 AOS frames for payload data
- 5.4 TC transfer frames and COP-1
  - 5.4.1 TC frame structure (5-octet header, 1024-octet maximum)
  - 5.4.2 FARM-1 on board, FOP-1 on the ground
- 5.5 Synchronisation and coding as interfaces
  - 5.5.1 CLTU and BCH
  - 5.5.2 ASM, randomiser, RS(255,223)
- 5.6 Budgets: from parameters to channel bits

**Worked examples.**
- WE5.1 Encode a TC[17,1] by hand to CLTU octets: inputs APID 1 (`mission.yaml`), SCID 1 (`rfsim.yaml`); check: simulator `build_tc_packet` and `tc_cltu.py` produce the same octets.
- WE5.2 HK channel budget: inputs H1a, frame 1115/1107, RS; result H1c 2021.8 bit/s, LOW duty 12.64 %, SAFE 202 % (H1d, H1e); check: overhead ratio identity.
- WE5.3 Boot set at SAFE: H1b 97.6 % duty; consequence for the boot-loader beacon design.

**Figures.** Fig 5.1 Packet-frame-CLTU nesting with octet counts (`fig_s7_05_1_nesting.py`); Fig 5.2 FARM-1 state diagram (`fig_s7_05_2_farm.py`, from CCSDS-232.1); Fig 5.3 Channel duty per rung for HK (`fig_s7_05_3_duty.py`, from `00_baseline_check.json`).

**Analysis scripts.** `05_link_overheads.py` (uses `tools/linkbudget-fsw`).

**Problems.** (1) Decode a hex dump of an EOSAT-1 TM[3,25]; (2) sequence-count gap with clean frames: where were packets lost? (cf. O1 Ch. 3 Problem 1, here from the software side); (3) add a CLCW and recompute H1c; (4) maximum MEM_LOAD data length that fits one TC frame; (5) design an APID plan per subsystem (`mission.yaml` `hk_apids`); (6) explain why the boot loader uses its own APID.

**Sources.** CCSDS-133, CCSDS-132, CCSDS-232, CCSDS-232.1, CCSDS-231, CCSDS-131, CCSDS-732, ECSS-PUS, ECSS-AS-50-25.

---

## Chapter 6 — PUS-C Commanding, Telemetry and the Database (`06_pus_core.md`, ~7 500 words)

**Learning outcomes.**
1. Implement the request-verification life cycle (S1) with failure codes and failure notices.
2. Implement housekeeping (S3), event reporting (S5), function management (S8), device access (S2), test (S17) and parameter management (S20) to a tailored specification.
3. Write a mission PUS tailoring and defend each mission-specific subtype.
4. Generate flight tables and ground databases from one source (XTCE) and verify their agreement.

**Sections.**
- 6.1 A service-oriented OBSW
- 6.2 Telecommand acceptance and S1
  - 6.2.1 Acceptance checks and their order
  - 6.2.2 Start, progress, completion; failure codes
  - 6.2.3 Failure notices and the COMMAND_REJECTED event
- 6.3 Housekeeping (S3)
  - 6.3.1 Structures, collection intervals, enable sets
  - 6.3.2 Packing, scaling and saturation
- 6.4 Events (S5)
- 6.5 Functions (S8), devices (S2), parameters (S20), test (S17)
- 6.6 Tailoring PUS-C for a small spacecraft
- 6.7 The database as code: XTCE and generated tables

**Worked examples.**
- WE6.1 Acceptance pipeline of `service_dispatch.py`: input a TTC_SET_DATA_RATE(HIGH) with antenna stowed; method: trace acceptance and execution gates; result: TM[1,1], TM[1,3], TM[1,8] with notice; check: simulator run.
- WE6.2 HK structure design: inputs SID 2 AOCS (153 octets every 4 s); method: re-pack with alternative formats; result: bits saved; check: saturation behaviour for the 0x0217 example noted in `tm_builder.py`.
- WE6.3 Database consistency check between `tc_catalog.yaml`, `parameters.yaml` and `xtce/eosat1.xml` (counts: 220 TCs, 120 S8 functions).

**Figures.** Fig 6.1 S1 sequence diagram (`fig_s7_06_1_s1.py`); Fig 6.2 HK packet layout of SID 2 (`fig_s7_06_2_sid2.py`, from `hk_structures.yaml`); Fig 6.3 Single-source database flow (`fig_s7_06_3_db.py`).

**Analysis scripts.** `06_hk_packing.py`.

**Problems.** (1) Order the acceptance checks and justify; (2) design failure codes for a new service; (3) pack a structure into a 64-octet beacon; (4) write the PUS tailoring entry for TC[15,128]; (5) find an inconsistency between two database files with a script; (6) when should S20 not be used to change a value? (7) the Mars Climate Orbiter units error as a database-interface failure (MCO).

**Sources.** ECSS-PUS, ECSS-E-70-11, ECSS-E-70-31, CCSDS-660, MCO.

---

## Chapter 7 — On-Board Time (`07_time.md`, ~6 000 words)

**Learning outcomes.**
1. Design the on-board time function: oscillator, CUC counter, epoch, time stamping.
2. Compute drift, correlation error and synchronisation cadence for a given oscillator.
3. Implement time setting (S9), GPS discipline and holdover, with events on jumps.
4. Implement time-based scheduling (S11) and analyse its failure modes.

**Sections.**
- 7.1 Clocks on board and on the ground
- 7.2 The CUC and its epoch
  - 7.2.1 Coarse and fine fields, P-field
  - 7.2.2 Roll-over and monotonic time
- 7.3 Drift and its budget
- 7.4 Setting and correlating time (S9)
- 7.5 GPS discipline and holdover
- 7.6 Time-based scheduling (S11)
  - 7.6.1 Insert, delete, reset, report
  - 7.6.2 Execution semantics and clock steps
- 7.7 Reboot and time

**Worked examples.**
- WE7.1 Drift budget: inputs `obdh.yaml` 12 ± 4 ppm, 500 ppm failure; results H3a–H3d; check: O1 values.
- WE7.2 CUC resolution and roll-over: inputs `mission.yaml` epoch J2000, 4+2 octets; results H3e, H3f; check: closed form.
- WE7.3 Schedule firing error after a missed NOM-008: inputs 3σ drift 2.074 s/day over 3 days; result: firing offset; check: sign convention of O1 Ch. 3 §3.6.4.

**Figures.** Fig 7.1 Clock offset sawtooth with GPS and holdover (`fig_s7_07_1_offset.py`, `obdh.yaml` values; different scope from O1 Fig 3.3: shows the ±3σ envelope); Fig 7.2 CUC field layout (`fig_s7_07_2_cuc.py`); Fig 7.3 S11 schedule state machine (`fig_s7_07_3_s11.py`).

**Analysis scripts.** `07_clock_budget.py`.

**Problems.** (1) Synchronisation cadence for 0.1 s accuracy; (2) why reset to epoch on reboot is a training simplification (ECSS-E-ST-70-11C monotonic time) and how flight software avoids it; (3) holdover duration before a 1 s error; (4) design the event payload for a clock jump; (5) a time tag computed while the clock reads 2000; (6) S11 behaviour when the clock is stepped back 5 s.

**Sources.** CCSDS-301, ECSS-PUS, ECSS-E-70-11; `manual/12_time_and_clocks.md`.

---

## Chapter 8 — On-Board Autonomy: Monitoring, Event-Action and OBCPs (`08_autonomy.md`, ~6 500 words)

**Learning outcomes.**
1. Implement S12 parameter monitoring with absolute and delta checks, repetition counts and validity conditions.
2. Implement S19 event-action and analyse cascades and conflicts between rules.
3. Design an OBCP engine to ECSS-E-ST-70-01C and validate on-board procedures as software.
4. Choose between schedule, OBCP and event-action for an autonomous function, from the software side.

**Sections.**
- 8.1 Autonomy levels and the OBSW
- 8.2 S12 on-board monitoring
  - 8.2.1 Check types and transitions
  - 8.2.2 Repetition and validity (EOSAT-1 EPS-05)
- 8.3 S19 event-action
  - 8.3.1 Triggers in two namespaces (defect #70)
  - 8.3.2 Cascades, loops and rule conflicts
- 8.4 OBCPs
  - 8.4.1 ECSS-E-ST-70-01C engine and language concepts
  - 8.4.2 EOSAT-1's linear timed OBCPs
  - 8.4.3 Validating an OBCP
- 8.5 Mode management

**Worked examples.**
- WE8.1 Battery-critical chain: inputs `s12_definitions.yaml` SoC < 10 % ALARM, `s19_rules.yaml` ea 1001–1003, event 0x0102; method: trace from sample to action; result: actions and latency in ticks; check: simulator scenario.
- WE8.2 OBCP 4 orbit manoeuvre timing: inputs `obcp/04_orbit_manoeuvre.yaml` (1200 s bed-heat wait); method: sum delays; check: interlock behaviour if bed cold.
- WE8.3 Rule-conflict analysis across the 30 rules: method: build trigger-action graph and search for cycles; result: list; check: no cycle reaches a reboot from the boot loader (`04_obdh.md` boot-loader rule).

**Figures.** Fig 8.1 S12/S5/S19 data flow (`fig_s7_08_1_chain.py`); Fig 8.2 Trigger–action graph of EOSAT-1's rules (`fig_s7_08_2_rulegraph.py`, data `s19_rules.yaml`, `event_catalog.yaml`); Fig 8.3 OBCP engine state machine (`fig_s7_08_3_obcp.py`).

**Analysis scripts.** `08_obcp_timing.py`, `08_rule_graph.py`.

**Problems.** (1) Choose repetition counts for a noisy sensor sampled at 1 Hz; (2) write an S12 definition with a validity condition; (3) add a conditional step to the OBCP language and state the extra validation; (4) find the rule that interferes with a burn; (5) write OBCP 5 for a payload calibration and load it in the simulator; (6) when is an event-action rule unsafe?

**Sources.** ECSS-PUS, ECSS-OBCP, ECSS-E-70-11; `sim/docs/OBCP_GUIDE.md`; O1 Ch. 3 §3.7 (by title).

---

## Chapter 9 — FDIR in software (`09_fdir.md`, ~7 000 words)

**Learning outcomes.**
1. Derive FDIR rules from an FMECA and a software FMECA, with detection, isolation and recovery for each.
2. Design the FDIR hierarchy, watchdogs and the safe-mode chain so that safe mode always works.
3. Compute detection-to-safe latencies and false-alarm rates from monitoring parameters.
4. Gate FDIR by mission phase without disarming hardware protection.

**Sections.**
- 9.1 FDIR as a software function
- 9.2 From FMECA to rules
  - 9.2.1 System FMECA (ECSS-Q-ST-30-02C)
  - 9.2.2 Software FMECA (ECSS-Q-HB-80-03A)
- 9.3 The hierarchy on EOSAT-1
  - 9.3.1 Unit, subsystem, system, ground
  - 9.3.2 Watchdogs: software and independent (E-5, E-1)
- 9.4 Safe mode as software
  - 9.4.1 The safe-mode sequence
  - 9.4.2 Testing safe mode from every mode
- 9.5 Fault propagation models
- 9.6 Phase gating and its traps
- 9.7 Latency and false alarms

**Worked examples.**
- WE9.1 Detection-to-safe latency for bus undervoltage: inputs bus monitor 27.7 V ALARM, repetition 1, 1 Hz tick, OBCP 2 delays (0,1,1,1,1 s); result: latency; check: simulator injection.
- WE9.2 Watchdog recovery timeline: inputs H5a 30 s, three-reset rule, auto-boot 10 s; result: worst time to boot-loader lock-up; check: model trace.
- WE9.3 SFMECA of the S19 dispatcher: method per ECSS-Q-HB-80-03A; result: failure modes including namespace ambiguity (defect #70) and misrouted actions (`KNOWN_MISROUTED`).

**Figures.** Fig 9.1 FDIR hierarchy with EOSAT-1 examples (`fig_s7_09_1_hierarchy.py`, data `08_fdir.md` §2.1); Fig 9.2 Safe-mode sequence timeline (`fig_s7_09_2_safe.py`); Fig 9.3 Latency vs repetition count and false-alarm probability (`fig_s7_09_3_latency.py`).

**Analysis scripts.** `09_fdir_latency.py`.

**Problems.** (1) Write three FDIR rules from FMECA rows; (2) pick a repetition count for a 2 % per-sample false-alarm rate; (3) why phase-gate the wheel rule but not the battery rule (`08_fdir.md` §10.1)?; (4) a failure that safe mode cannot handle; (5) Hitomi-style wrong isolation: design a plausibility check; (6) list what the ground must see to diagnose an FDIR action (GOLD rules).

**Sources.** ECSS-E-70-11, ECSS-Q-30-02, ECSS-Q-HB-80-03, GOLD, NASA-FM-HB (draft), SOHO, SCHIAPARELLI; D1 Ch. 18 (by title).

---

## Chapter 10 — Storage, files and memory (`10_storage_memory.md`, ~6 500 words)

**Learning outcomes.**
1. Design packet stores (S15) and large-data transfer (S13) for a given generation rate and contact plan.
2. Compare packet-store and file-based (CFDP) data management.
3. Implement memory management (S6): load, dump, check and region protection.
4. Size EDAC and scrubbing for a given upset rate and justify the design.

**Sections.**
- 10.1 Memories on board (RAM, flash, payload mass memory)
- 10.2 Packet stores (S15)
  - 10.2.1 Circular and linear stores
  - 10.2.2 Dump pacing and the rung
- 10.3 Large data (S13) and EOSAT-1's ground-driven blocks
- 10.4 Files and CFDP
- 10.5 Memory management (S6)
  - 10.5.1 The memory map as a single declaration
  - 10.5.2 Live-bound regions (AOCS gains)
- 10.6 EDAC, scrubbing and upsets

**Worked examples.**
- WE10.1 HK store endurance: inputs `pus_services.yaml` 18 000 packets, H1a structures; result H2 2.17 h = 1.38 orbits; check: byte capacity.
- WE10.2 EDAC double-upset probability between scrubs: inputs E-6 (1/day, 20 min scrub), 256 MB in 64-bit words; method: Poisson; check: limiting case with scrub disabled; repeat with the simulator's training rate (H5c).
- WE10.3 Patch the AOCS gain region via S6: inputs `memory_map.yaml` `aocs_gains` 12 octets float32; method: build TC[6,2], verify with TC[6,9]; check: simulator effect on pointing.

**Figures.** Fig 10.1 EOSAT-1 memory map (`fig_s7_10_1_memmap.py`, data `memory_map.yaml`); Fig 10.2 Store fill vs time over a day of passes (`fig_s7_10_2_storefill.py`, contact windows from `smo_common` propagator); Fig 10.3 Double-upset probability vs scrub period (`fig_s7_10_3_scrub.py`).

**Analysis scripts.** `10_edac_scrub.py`, `10_store_fill.py`.

**Problems.** (1) Store sizes for a two-pass gap; (2) dump at LOW instead of HIGH: time and data loss (O1 link); (3) CFDP class 1 vs class 2 for an image; (4) why `max_dump_bytes` and `max_check_bytes` were tied (memory_map comment); (5) upset rate that would require a 1 min scrub; (6) design read-back verification for a live-bound region.

**Sources.** ECSS-PUS, CCSDS-727, ECSS-E-HB-20-40, ECSS-E-10-12, ECSS-Q-60-15, SOA-2026 §8.2.1; D1 Ch. 12 (by title).

---

## Chapter 11 — Software maintenance in flight (`11_maintenance.md`, ~6 500 words)

**Learning outcomes.**
1. Plan an in-flight software update from build to activation, with verification at each step.
2. Compute the uplink time and pass count for a patch or full image.
3. Design the image-management scheme (two images, CRC, select, fallback).
4. Control in-flight changes under configuration management with a ground reference copy.

**Sections.**
- 11.1 Why spacecraft software changes after launch
- 11.2 Kinds of change: parameters, tables, patches, images
- 11.3 The upload chain
  - 11.3.1 Segmenting into MEM_LOAD or CFDP
  - 11.3.2 Reliable uplink with COP-1
  - 11.3.3 Check, compare, activate
- 11.4 Image management (E-7)
- 11.5 Ground reference and configuration control
- 11.6 Lessons from flight (Pathfinder patch, OPS-SAT)

**Worked examples.**
- WE11.1 Full-image upload: inputs `memory_map.yaml` 524 288 B, 512 B limit, 4 kbit/s; results H4a–H4c (1024 TCs, 626-octet CLTUs, 1282 s, 2.49 max passes); check: line-rate bound.
- WE11.2 Realistic pass count using the simulator's contact statistics (O1 NUMBER_LOG 42.5 passes/day ≥ 10°) and S1 round trips; method `11_patch_uplink.py`.
- WE11.3 Patch procedure as an ops card skeleton (load to `app_b`, TC[6,9], compare, OBC_SELECT_IMAGE [EXTENSION], boot).

**Figures.** Fig 11.1 Upload chain flow (`fig_s7_11_1_chain.py`); Fig 11.2 Upload time vs segment size with overhead (`fig_s7_11_2_segment.py`); Fig 11.3 Image-selection state machine (`fig_s7_11_3_images.py`).

**Analysis scripts.** `11_patch_uplink.py`.

**Problems.** (1) Best MEM_LOAD size given the 1024-octet frame limit; (2) a patch of 4 kB across two passes: plan the checks; (3) recovery when the new image will not boot; (4) why a critical load needs a separate execute command (ECSS-E-ST-70-11C); (5) compare MEM_LOAD and CFDP for a 512 kB image; (6) a SOHO-style modified sequence: what reviews would have caught it?

**Sources.** ECSS-PUS, ECSS-E-70-11, CCSDS-232.1, CCSDS-727, GOLD, PATHFINDER, OPSSAT, SOHO.

---

## Chapter 12 — FPGA functions and HDL design (`12_fpga_hdl.md`, ~7 500 words)

**Learning outcomes.**
1. Decide which functions belong in an FPGA and specify them for HDL implementation.
2. Write synchronous VHDL (and read Verilog) for datapaths and finite-state machines.
3. Handle resets, clock-domain crossings and processor register interfaces correctly.
4. Implement the CCSDS TM encoder and TC decoder functions of EOSAT-1 (E-1).
5. Follow the ECSS-E-ST-20-40C development flow and produce its main documents.

**Sections.**
- 12.1 Why logic instead of code
- 12.2 FPGA technologies for space (SRAM, flash, antifuse; SOA-2026 Table 8-4)
- 12.3 HDL for software engineers
  - 12.3.1 Concurrency, signals and processes
  - 12.3.2 Synchronous design rules
  - 12.3.3 Finite-state machines
  - 12.3.4 VHDL and Verilog side by side
- 12.4 Clocks, resets and domain crossings
- 12.5 The processor interface: registers and interrupts
- 12.6 Reference designs for EOSAT-1
  - 12.6.1 CRC-16
  - 12.6.2 Randomiser and ASM
  - 12.6.3 RS(255,223) encoder
  - 12.6.4 BCH decoder and CLTU search
  - 12.6.5 TM frame generator with VCs
  - 12.6.6 Independent watchdog
- 12.7 The ECSS-E-ST-20-40C flow and ECSS-Q-ST-60-03C assurance

**Worked examples.**
- WE12.1 Throughput and clock check for the TM encoder: inputs HIGH rung 128 kbit/s, frame 1115 octets, 20 MHz clock [E-1 assumption]; result: cycles per bit available; check: limiting case at a 1 Mbit/s rung.
- WE12.2 CRC-16 as LFSR in VHDL: inputs polynomial of `ecss_packet.crc16_ccitt`; check: standard check value and the Python function.
- WE12.3 RS encoder resource estimate (registers, GF multipliers): check against the GRLIB-style coding guidance.

**Figures.** Fig 12.1 FPGA block diagram for E-1 (`fig_s7_12_1_fpga.py`); Fig 12.2 RS encoder LFSR structure (`fig_s7_12_2_rs.py`, from CCSDS-131 generator definition, redrawn); Fig 12.3 Two-flop synchroniser and handshake CDC (`fig_s7_12_3_cdc.py`); Fig 12.4 Watchdog FSM (`fig_s7_12_4_wdfsm.py`).

**Analysis scripts.** `12_encoder_timing.py`.

**Problems.** (1) Write the randomiser in VHDL; (2) find the bug in a latch-inferring process; (3) design a register map for the TC decoder; (4) CDC for a multi-bit counter; (5) when should RS be done in software on EOSAT-1? (6) Verilog translation of the CRC design; (7) documents required at FPGA PDR under E-20-40.

**Sources.** ECSS-E-20-40, ECSS-Q-60-03, CCSDS-131, CCSDS-132, CCSDS-231, GRLIB, GHDL, SOA-2026.

---

## Chapter 13 — HDL verification and radiation mitigation (`13_hdl_verification.md`, ~6 500 words)

**Learning outcomes.**
1. Write self-checking testbenches with reference models, in VHDL and in Python (cocotb).
2. Measure and close code and functional coverage for an FPGA design.
3. Prove safety properties of FSMs with formal tools.
4. Apply TMR, EDAC, safe FSM encoding and scrubbing per ECSS-E-HB-20-40A, and estimate their benefit.

**Sections.**
- 13.1 Verification planning for FPGAs
- 13.2 Testbenches and reference models
  - 13.2.1 VHDL testbenches with GHDL
  - 13.2.2 cocotb with the simulator's CCSDS code as golden model
- 13.3 Coverage
- 13.4 Formal property checking (SymbiYosys)
- 13.5 Static timing and lint
- 13.6 Radiation effects in FPGAs
  - 13.6.1 Configuration and user-logic upsets
  - 13.6.2 TMR and its costs
  - 13.6.3 Safe state machines
  - 13.6.4 Scrubbing
- 13.7 From simulation to board

**Worked examples.**
- WE13.1 cocotb test of the BCH decoder against `smo_rfsim.ccsds.bch` with random single-bit errors; check: bit-exact match.
- WE13.2 Formal proof that the watchdog FSM always reaches reset within the timeout; check: induction depth vs counter width.
- WE13.3 TMR reliability benefit: inputs per-flop upset rate [estimate from E-6 basis], voter overhead; method: Markov/closed form; check: limiting case without voting (`13_tmr_reliability.py`).

**Figures.** Fig 13.1 cocotb test architecture (`fig_s7_13_1_cocotb.py`); Fig 13.2 Coverage closure curve from the hdlkit test run (`fig_s7_13_2_coverage.py`); Fig 13.3 TMR reliability vs time (`fig_s7_13_3_tmr.py`).

**Analysis scripts.** `13_tmr_reliability.py`.

**Problems.** (1) Write a cocotb test for the randomiser; (2) a property for the frame generator's VC sequence; (3) coverage hole in an FSM; (4) TMR on a 16-bit counter: area and benefit; (5) when is TMR unnecessary on a flash FPGA?; (6) design a scrubbing schedule.

**Sources.** ECSS-E-HB-20-40, ECSS-Q-60-03, ECSS-E-20-40, GHDL, COCOTB, SBY, VERILATOR, CCSDS-231.

---

## Chapter 14 — Fault-tolerant and safe software (`14_fault_tolerance.md`, ~6 000 words)

**Learning outcomes.**
1. Apply defensive design: input validation, bounded resources, assertion and error-handling policies.
2. Choose and apply a coding standard and justify its rules.
3. Apply software fault-tolerance techniques (checkpoints, recovery blocks, N-version) and judge their cost.
4. Analyse flight-software failures and derive design rules from them.

**Sections.**
- 14.1 Faults, errors, failures in software
- 14.2 Defensive design
- 14.3 Coding standards (Power of Ten; ECSS-Q-ST-80C requirements)
- 14.4 Memory protection, stacks and heaps
- 14.5 Software fault tolerance (Torres-Pomales)
- 14.6 Case studies
  - 14.6.1 Ariane 501: reuse and an unprotected conversion
  - 14.6.2 Mars Pathfinder: inversion and a patch
  - 14.6.3 Schiaparelli: saturation and plausibility
  - 14.6.4 Mars Climate Orbiter: units at an interface
- 14.7 EOSAT-1 defects as lessons (simulator `DEFECTS.md`: memory map #71, S19 namespaces #70, failure notices #87)

**Worked examples.**
- WE14.1 Saturation in HK packing (0x0217 attitude error, `tm_builder.py` comment): method: range analysis; check: test vector.
- WE14.2 Plausibility check design for a GPS time jump > 5 s (`12_time_and_clocks.md` §7): method; check: injection.
- WE14.3 Review of the S6 dispatcher against Power-of-Ten rules (findings table).

**Figures.** Fig 14.1 Fault-error-failure chain with EOSAT-1 example (`fig_s7_14_1_chain.py`); Fig 14.2 Recovery-block structure (`fig_s7_14_2_rb.py`); Fig 14.3 Case-study timeline comparison (`fig_s7_14_3_cases.py`).

**Analysis scripts.** None new.

**Problems.** (1) Find three violations in a code fragment; (2) add bounds to an S11 insert; (3) when does N-version programming fail?; (4) redesign the Ariane conversion; (5) write assertions for the S12 state machine; (6) review one simulator defect and state the rule that prevents it.

**Sources.** P10, SFT, ECSS-Q-80, ECSS-Q-HB-80-03, ARIANE501, PATHFINDER, SCHIAPARELLI, MCO.

---

## Chapter 15 — Software verification and validation (`15_vv.md`, ~7 500 words)

**Learning outcomes.**
1. Write a software verification plan meeting ECSS-E-ST-40C Rev.1 / ECSS-Q-ST-80C Rev.2 for the classified OBSW.
2. Design unit tests and achieve statement, decision and MC/DC coverage as the category requires.
3. Plan integration, software-in-the-loop (SIL) and hardware-in-the-loop (HIL) testing with the open simulator.
4. Run regression and acceptance test campaigns and report results and non-conformances.
5. Plan independent software verification and validation.

**Sections.**
- 15.1 Verification and validation of software
- 15.2 The verification plan and traceability
- 15.3 Unit testing and coverage
  - 15.3.1 Statement and decision coverage
  - 15.3.2 MC/DC (Hayhurst)
- 15.4 Static analysis and reviews
- 15.5 Integration testing
- 15.6 Software-in-the-loop with the simulator
  - 15.6.1 The simulator as the environment
  - 15.6.2 Running a framework against it (`tools/fswlab`)
  - 15.6.3 Procedures as test cases
- 15.7 Hardware-in-the-loop and the flatsat
- 15.8 Qualification, acceptance and regression
- 15.9 Independence: ISVV and IV&V

**Worked examples.**
- WE15.1 MC/DC test set for the S12 decision (enabled ∧ valid ∧ (value < low ∨ value > high) ∧ count ≥ repetition); check: minimal set size n+1 for n conditions.
- WE15.2 Test pyramid of the simulator suite: inputs `sim/tests/` (358 files) by layer; method: classify; result: proportions; check: count.
- WE15.3 SIL run: F Prime Ref deployment bridged to the simulator executes NOM-008-like steps; check: acceptance tests pass unchanged.

**Figures.** Fig 15.1 Software V&V V-model with test levels (`fig_s7_15_1_levels.py`); Fig 15.2 SIL/HIL configurations (`fig_s7_15_2_sil.py`); Fig 15.3 Coverage by category requirement chart (`fig_s7_15_3_cov.py`).

**Analysis scripts.** `15_coverage_example.py`, `15_test_inventory.py`.

**Problems.** (1) MC/DC set for a four-condition FDIR decision; (2) trace a requirement through test levels; (3) what SIL cannot verify; (4) design a flatsat for EOSAT-1; (5) regression selection after an S11 change; (6) write a test report entry with an NCR; (7) independence options for a university team.

**Sources.** ECSS-E-40, ECSS-Q-80, ECSS-Q-HB-80-04, ECSS-E-10-02, ECSS-SMP, NPR-7150, NASA-8739.8, NASA-SWEHB, MCDC, RENODE, FPRIME-UM.

---

## Chapter 16 — Security basics (`16_security.md`, ~5 500 words)

**Learning outcomes.**
1. Build a threat model for a small spacecraft from CCSDS 350.1-G-3.
2. Explain SDLS services and frame formats, and specify TC authentication for EOSAT-1.
3. Compute the bandwidth cost of SDLS on commanding.
4. Place security requirements in the life cycle (ECSS-E-ST-80C), including key management and secure boot.

**Sections.**
- 16.1 Why small spacecraft need security
- 16.2 Threats and the threat model
- 16.3 Space Data Link Security
  - 16.3.1 Authentication, encryption, authenticated encryption
  - 16.3.2 Security header and trailer
  - 16.3.3 Anti-replay
- 16.4 Securing commanding on EOSAT-1 (E-8)
- 16.5 Keys, boot and recovery
- 16.6 Security in the life cycle

**Worked examples.**
- WE16.1 Threat model table for EOSAT-1 (assets, threats, mitigations); check: every TC path covered.
- WE16.2 SDLS overhead on H4c with the header/trailer lengths fixed in Ch. 16 (`16_sdls_overhead.py`); check: frame stays ≤ 1024 octets.
- WE16.3 Recovery when keys are lost: the boot-loader channel argument.

**Figures.** Fig 16.1 Threat model diagram (`fig_s7_16_1_threats.py`); Fig 16.2 TC frame with SDLS fields (`fig_s7_16_2_sdls.py`).

**Analysis scripts.** `16_sdls_overhead.py`.

**Problems.** (1) STRIDE on the S6 service; (2) replay attack and the sequence-number window; (3) authentication vs encryption for TM; (4) key-change procedure; (5) cost of authenticating every TC on uplink time; (6) is leaving the boot loader unauthenticated defensible?

**Sources.** CCSDS-355, CCSDS-350.1, ECSS-E-80, CCSDS-232.

---

## Appendices

- **A — EOSAT-1 PUS-C service reference** (`91_appendix_a_pus.md`, ~2 000 words). Generated from `tc_catalog.yaml`, `mcs/pus_services.yaml` and `event_catalog.yaml` by a script (`figures/scripts/gen_appendix_a.py`); one table per service with subtypes, fields and failure codes. Complements O1 Appendix B (operator view) with the implementer's view.
- **B — CCSDS field reference** (`92_appendix_b_ccsds.md`, ~1 500 words). Packet, TM/TC frame and CLTU field tables with EOSAT-1 values.
- **C — Tool validation cases** (`93_appendix_c_tools.md`, ~2 000 words). The benchmark cases of `linkbudget-fsw`, `rtsched`, `hdlkit`, `fswlab` with results.
- **D — Glossary** (`94_appendix_d_glossary.md`, ~1 500 words), ECSS terms with NASA equivalents.
- **E — Laboratory exercises with F Prime and cFS** (`95_appendix_e_labs.md`, ~3 000 words). Six labs: build and run a framework; add a PUS-like housekeeping component; connect to the simulator via `fswlab`; implement an S12-style monitor; load a patch; run a SIL regression.

- **F — Register of design-review findings** (`96_appendix_f_findings.md`, added during drafting). Tables F.1 (31 findings with class, evidence, options, recommendation, other volumes) and F.2 (provisional-to-final identifiers).

## Back matter (`99_back_matter.md`, ~1 500 words)

About This Book, Licence, Acknowledgement of Generative AI, Colophon, adapted from O1 (facts that differ: no ops
cards; HDL sources under MIT in `tools/hdlkit`; simulator GPL-3.0 as in O1).

## Word estimate

| Item | Words |
|---|---|
| Front matter | 2 500 |
| Ch. 1–16 | 6 000 + 6 500 + 7 000 + 7 000 + 6 500 + 7 500 + 6 000 + 6 500 + 7 000 + 6 500 + 6 500 + 7 500 + 6 500 + 6 000 + 7 500 + 5 500 = 106 000 |
| Appendices A–E | 10 000 |
| Back matter | 1 500 |
| **Total** | **≈ 120 000** |

---

## Interfaces with other volumes

| Volume | S7 takes | S7 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | OBDH sizing, FSW function list (Ch. 12), FDIR hierarchy and rules (Ch. 18), SEU range | Detailed method behind D1's OBDH and FDIR sections |
| D2 *Space Systems Engineering* | Life-cycle reviews, requirements and CM processes | Software-specific review content and traceability examples |
| D3 *Space Environment* | Radiation environment, SEE rates for the EOSAT-1 orbit (to replace estimate E-6) | Software/FPGA mitigation needs that set required rates |
| D4 *Product Assurance and Reliability* | FMECA method, dependability, PA organisation | Software FMECA, software PA (ECSS-Q-ST-80C), FPGA PA |
| S1 *Structures* | — (none significant) | — |
| S2 *Thermal Control* | Heater control laws, OBC thermal limits | Thermal control loop scheduling (RG-S), heater FDIR implementation |
| S3 *Power Systems* | Load-shed logic and thresholds | Implementation and timing of EPS FDIR chains |
| S4 *Attitude Determination and Control* | Control laws, rates, mode logic | Rate-group design, AOCS software integration, gain patching via S6 |
| S5 *Orbit Determination, Control and Propulsion* | Manoeuvre sequence, GPS time | OBCP manoeuvre engine, time discipline |
| S6 *On-board Computers and FPGAs* | Processor, memory, FPGA device and board (E-1, E-2) | HDL design and verification, OBSW resource budgets; boundary agreed in Q1 |
| S8 *Spacecraft Communications* | Rung ladder, coding choices, radio interfaces | Packet/frame layers in software and FPGA; SDLS; shared overhead tool |
| P1 *Optical Payloads* | Image size and rate, compression needs | S13/CFDP data management, payload control software |
| P2 *RF Payloads* | SDR processing needs | FPGA development and verification methods |
| V1 *Assembly, Integration and Test* | Flatsat, EGSE, HIL facilities | Software qualification and acceptance test content, SIL harness |
| V2 *Launch Interfaces and Procurement* | Separation timers, inhibits | Boot behaviour after separation (phases 1–4) |
| O1 *Spacecraft Mission Operations* | Operator's view of every service, cards, NUMBER_LOG | Implementer's view; reasons behind service behaviour operators see |
| O2 *Signals from Orbit* | Coding and frame decoding on the ground | On-board encoder implementations matching O2's decoders |
| O3 *Space Situational Awareness Analysis* | — (GPS/time context only) | — |
| L1 *Space Law, Licensing and Export* | Export control of cryptography and FPGA IP | Inventory of controlled items in OBSW and logic |
| L2 *Space Sustainability* | Passivation and disposal requirements | Software for end-of-life passivation commands |

## Open questions for the author

1. **S6/S7 boundary.** Confirm that S6 owns the processor, memory, FPGA device and board, and S7 owns OBSW, HDL design and HDL verification; and which FPGA family S6 will name for EOSAT-1 (E-1, E-2).
2. **Configuration discrepancies found.** HK generation is 1755.4 bit/s from `hk_structures.yaml` (checked two ways), while comments in `simulation.yaml` and `ttc.yaml` still say 1378.5 bit/s; the watchdog is 30 s in `obdh.yaml` but 10 s in `manual/04_obdh.md`; that manual also says clock drift is "< 1 ms/day" against 12 ppm in the config. Should the simulator comments and manual be corrected before S7 drafts, and does O1 need a note?
3. **SEU rate.** The OBDH model's 12.96 upsets/day is 5–52× above D1's LEO range for 256 MB. Is it a deliberate training acceleration? S7 proposes to describe it as such and use 1/day for analysis (E-6).
4. **Image select.** May S7 propose an `OBC_SELECT_IMAGE` function and CRC fallback for the simulator (E-7), or should Ch. 11 treat it as a design exercise only?
5. **Lab framework and target.** F Prime, cFS or both for Appendix E; host Linux only, or also an emulated LEON3/RISC-V target (Renode support for LEON3 is unconfirmed)?
6. **Software category.** Accept ECSS category B for the boot loader, TC path and safe-mode chain and C for the rest (E-4)? It sets the coverage targets in Ch. 15.
7. **Security.** Adopt SDLS TC authentication for EOSAT-1 as an extension (E-8), or keep the simulator's CRC-only commanding and treat SDLS as a design study?
8. **HDL language.** VHDL-2008 as the primary language with Verilog shown side by side for two designs, as planned?
