# D4 — Product Assurance and Reliability: chapter plan

Planning pass of 2026-12-01; chapters drafted 2026-12-01 and reviewed 2026-12-03 (see “As written” below, which takes precedence over the planning detail). Source keys refer to `SOURCES.md`; numbers marked H1–H6 are computed by `analysis/00_baseline_check.py` and logged in `NUMBERS.md`; values marked X1–X9 are proposed in `EOSAT1_EXTENSIONS.md`.

## As written (editorial review, 2026-12-03)

This section records the volume as drafted and reviewed. Where the planning-pass detail further down differs (figure order, script names, worked examples, problems), the chapters and this section win, as the drafting brief requires; the per-chapter deviations are logged in `CHANGES.md`.

**Table P.1** — Chapter files as written: title, approximate word count (Markdown, including tables and problems), figures, tables and problems.

| File | Title | Words | Figures | Tables | Problems |
|---|---|---|---|---|---|
| `00_front_matter.md` | Product Assurance and Reliability | 2 156 | 0 | 0 | – |
| `01_what_pa_is_for.md` | Chapter 1 — What Product Assurance Is For | 7 384 | 3 | 3 | 8 |
| `02_reliability_functions.md` | Chapter 2 — Probability of Failure: the Reliability Functions | 5 134 | 3 | 1 | 8 |
| `03_rbd_redundancy.md` | Chapter 3 — Reliability Block Diagrams and Redundancy | 7 077 | 4 | 5 | 10 |
| `04_reliability_prediction.md` | Chapter 4 — Reliability Prediction and Its Limits | 6 392 | 3 | 2 | 8 |
| `05_fmeca.md` | Chapter 5 — Failure Modes, Effects and Criticality Analysis | 8 056 | 3 | 6 | 10 |
| `06_fault_tree_analysis.md` | Chapter 6 — Fault Tree Analysis and Common-Cause Failure | 5 893 | 3 | 2 | 9 |
| `07_life_testing.md` | Chapter 7 — Life Testing, Weibull Analysis and Reliability Demonstration | 5 219 | 3 | 2 | 9 |
| `08_safety.md` | Chapter 8 — Safety and Launch Safety for CubeSats | 5 865 | 3 | 3 | 8 |
| `09_eee_parts.md` | Chapter 9 — EEE Parts: Selection, Grades and COTS | 6 177 | 2 | 2 | 8 |
| `10_derating_wca.md` | Chapter 10 — Derating, Part Stress and Worst-Case Analysis | 6 380 | 3 | 2 | 8 |
| `11_radiation_hardness_assurance.md` | Chapter 11 — Radiation Hardness Assurance | 6 386 | 2 | 1 | 8 |
| `12_materials_processes.md` | Chapter 12 — Materials, Mechanical Parts and Processes | 5 452 | 2 | 1 | 8 |
| `13_workmanship.md` | Chapter 13 — Workmanship: Soldering, Crimping and Harness | 7 731 | 3 | 5 | 10 |
| `14_software_pa.md` | Chapter 14 — Software Product Assurance | 6 649 | 3 | 3 | 8 |
| `15_nonconformances_records.md` | Chapter 15 — Nonconformances, Alerts, Critical Items and Records | 6 538 | 2 | 3 | 8 |
| `16_tailoring_cubesats.md` | Chapter 16 — Tailoring Product Assurance for CubeSats | 5 830 | 2 | 4 | 8 |
| `91_appendix_a_reliability_math.md` | Appendix A — Reliability Mathematics Reference | 1 377 | 0 | 4 | – |
| `92_appendix_b_fmeca_cil.md` | Appendix B — EOSAT-1 FMECA and Critical-Item List | 1 546 | 0 | 2 | – |
| `93_appendix_c_validation.md` | Appendix C — Validation Cases for the Dependability Calculations | 943 | 0 | 1 | – |
| `94_appendix_d_templates.md` | Appendix D — Product Assurance Document Templates | 1 184 | 0 | 2 | – |
| `95_appendix_e_glossary.md` | Appendix E — Glossary and Acronyms | 1 433 | 0 | 0 | – |
| `96_appendix_f_findings.md` | Appendix F — Register of Design-Review Findings | 1 943 | 0 | 3 | – |
| `99_back_matter.md` | About This Book | 1 579 | 0 | 0 | – |
| | **Total** | 114 324 | | | |

**Figures as written** (script `figures/scripts/<name>.py` writes `figures/out/<name>.png`):

1.1 `fig_d4_01_1_q_branch`; 1.2 `fig_d4_01_2_pa_reviews`; 1.3 `fig_d4_01_3_pa_org`; 2.1 `fig_d4_02_1_reliability_functions`; 2.2 `fig_d4_02_2_bathtub`; 2.3 `fig_d4_02_3_obc_rt`; 3.1 `fig_d4_03_1_rbd_eosat1`; 3.2 `fig_d4_03_2_standby`; 3.3 `fig_d4_03_3_coverage_ccf`; 3.4 `fig_d4_03_4_pareto`; 4.1 `fig_d4_04_1_allocation`; 4.2 `fig_d4_04_2_jacklin`; 4.3 `fig_d4_04_3_prediction_vs_field`; 5.1 `fig_d4_05_1_fmeca_flow`; 5.2 `fig_d4_05_2_cascade`; 5.3 `fig_d4_05_3_crit_matrix`; 6.1 `fig_d4_06_1_ft_cmd_link`; 6.2 `fig_d4_06_2_rare_event`; 6.3 `fig_d4_06_3_ccf_coverage`; 7.1 `fig_d4_07_1_success_run`; 7.2 `fig_d4_07_2_weibull_plot`; 7.3 `fig_d4_07_3_test_hours`; 8.1 `fig_d4_08_1_precedence`; 8.2 `fig_d4_08_2_tank_energy`; 8.3 `fig_d4_08_3_inhibits`; 9.1 `fig_d4_09_1_part_levels`; 9.2 `fig_d4_09_2_cots_flow`; 10.1 `fig_d4_10_1_derating_curves`; 10.2 `fig_d4_10_2_bus_envelope`; 10.3 `fig_d4_10_3_wca`; 11.1 `fig_d4_11_1_rha_flow`; 11.2 `fig_d4_11_2_dose_depth`; 12.1 `fig_d4_12_1_galvanic`; 12.2 `fig_d4_12_2_outgassing`; 13.1 `fig_d4_13_1_joints`; 13.2 `fig_d4_13_2_crimp`; 13.3 `fig_d4_13_3_trip_coordination`; 14.1 `fig_d4_14_1_sw_category`; 14.2 `fig_d4_14_2_upload_chain`; 14.3 `fig_d4_14_3_s19_history`; 15.1 `fig_d4_15_1_ncr_lifecycle`; 15.2 `fig_d4_15_2_cil_burndown`; 16.1 `fig_d4_16_1_census`; 16.2 `fig_d4_16_2_redundancy_vs_test`.

**Analysis scripts as written** (`analysis/`): `00_baseline_check.py` (H1–H6), `ch01_pa_plan.py`, `ch02_distributions.py`, `ch03_rbd_eosat1.py`, `ch03_one_wing_power.py`, `ch04_prediction.py`, `ch05_fmeca.py`, `ch06_fta.py`, `ch07_life_test.py`, `ch08_safety.py`, `ch09_parts.py`, `ch10_derating.py`, `ch10_wca.py`, `ch11_rha.py`, `ch12_materials.py`, `ch13_harness.py`, `ch14_sw_audit.py`, `ch15_ncr_cil.py`, `ch16_redundancy_vs_test.py`, `chA_tables.py`, `chB_fmeca_table.py`, `chC_validation.py`, and the review's `review_independent_checks.py`. Data in `analysis/data/`.

**Main deviations from the planning pass.**

- Appendices are A–F: Appendix F (register of design-review findings D4-DR-01 to D4-DR-15) was added; Appendix C validates the chapter scripts (20 cases) because the proposed C2O tools (`c2o-rbd`, `c2o-fmeca`, `c2o-derate`) were not built.
- Script names follow the `chNN_<topic>.py` pattern instead of the plan's `NN_<topic>.py`; several planned scripts were merged (for example `ch07_life_test.py` for the plan's three Chapter 7 scripts) and worksheet data are embedded in `ch05_fmeca.py` instead of `analysis/data/eosat1_fmeca.yaml`.
- Figure order was changed in Chapters 1, 3, 4, 5, 7, 8, 11 and 12 to follow first reference in the text; figures were added in Chapters 6 (6.3), 13 (13.3) and 14 (14.3).
- Chapter 4 replaces the planned parts-stress example with an Arrhenius temperature adjustment of the planning rates (MIL-HDBK-217F factor tables not read; FIDES not verified), and the failure-attribution figure with an allocation figure.
- Chapter 7's test-time example uses the book's own conditional-Weibull model with a stated test effectiveness; the Langer et al. (2017) method is cited for existence only.
- Chapter 11 uses the series-baseline shielding of 2.5 mm (X9 superseded) and brackets the dose (SpaceCDF screening model, ALENA2022, STEINER2025) because D3's dose–depth table did not exist.
- Chapter 2 adds §2.1.3 (events on demand) and a transmitter duty-cycle example; Chapter 15 builds the CIL from the Chapter 5 worksheet in the script instead of a separate YAML file.
- Chapter titles of Chapters 9–12 were put in title case to match the rest of the book.

Open questions 3, 5 and 8 below are partly answered by the chapters: GPS is outside and the magnetometer inside the mission-success chain (Chapter 3); the hardware inhibit chain X8 is defined in D4 with finding D4-DR-07 on the UHF beacon (since 15 December 2026 X8 is the series chain of V2: three switches, one in the return); MIL-HDBK-217F Notice 2 is verified as a document (factor tables not used) and FIDES is not cited.

---

## Purpose and audience

*Product Assurance and Reliability* teaches the work of the product assurance (PA) and dependability engineer on a small spacecraft: setting up PA for a project, predicting and analysing reliability, running FMECA and fault trees, writing the safety case for launch, selecting, derating and radiation-qualifying EEE parts, controlling materials and workmanship, assuring flight software, and running the nonconformance and alert systems that keep the flight build honest. It is written for final-year undergraduates, graduate students and early-career engineers who have read D1, *Concurrent Spacecraft Design* (where FMECA, single-point failures and series/parallel reliability appear in one chapter), and who now have to do PA work on a real project or a capstone CubeSat.

The book's argument, carried by EOSAT-1 from the first chapter to the last, is quantitative. A standard reliability prediction for EOSAT-1 gives about 0.93 at one year and 0.83 at its three-year design life (H1), while the open record of launched CubeSats shows roughly one in four surviving a year after a successful launch (H3) and four in ten small satellites of 2009–2016 failing in whole or in part (H4). Most of the volume is about closing that gap with the tools PA actually has: analysis that changes the design while it can still change, parts and process discipline, functional test time, and records that let a team learn.

Each chapter teaches the method, derives the equations, works an EOSAT-1 example from `sim/configs/eosat1/`, shows how the result is verified, and ends with problems. ECSS-Q terminology is used throughout, with the NASA equivalent given once (for example "nonconformance report (NCR); NASA: discrepancy report or problem report").

**Shape.** 16 chapters in five parts plus six appendices (A–F) and front and back matter; about 117 000 words as written (Table P.1).

| Part | Chapters | Words (est.) |
|---|---|---|
| I — Product assurance in a space project | 1 | 6 000 |
| II — Dependability | 2–7 | 42 000 |
| III — Safety | 8 | 7 000 |
| IV — Parts, materials, processes and software | 9–14 | 37 000 |
| V — Control, records and tailoring | 15–16 | 14 000 |
| Appendices A–E | | 9 000 (B and C partly online) |
| Front and back matter | | 3 000 |

## Conventions for the worked examples

- Design life $T$ = 3.0 years = 26 298 h, from `subsystems/eps.yaml: array_losses.design_life_years` (the EOL sizing case); proposed as the mission-success horizon in X1.
- Unit failure rates: C2O planning rates in `design/configs/reliability_rates.yaml` (FIT; order-of-magnitude, explicitly not MIL-HDBK-217F values) with `dormant_ratio: 0.1` for cold spares (X2, X3). Chapter 4 replaces some of them with parts-stress estimates and shows the difference.
- Redundancy architecture: flight manual `manual/00_mission_overview.md` §4.3 (OBC A/B cold, transponder primary/redundant cold, PDM A/B cold, magnetometer single string, star cameras ST1/ST2), `manual/02_aocs.md` §2.1 (4 wheels in 3+1, 3 FOGs, 6 CSS heads, 1 GPS), `subsystems/aocs.yaml: reaction_wheels.count = 4` (pyramid, any three span R³), `subsystems/ttc.yaml` (two burn-wire-released S-band patches, separate UHF beacon on the non-switchable `ttc_rx` line).
- FDIR: `subsystems/fdir.yaml` (threshold rules), `fdir/fault_propagation.yaml` (cascades), `fdir/procedures/*.yaml` (load-shed stages, safe-mode entry, TTC switch).

---

## Part I — Product assurance in a space project

### Chapter 1 — What product assurance is for

**Learning outcomes.** The reader will be able to:
1. Describe the ECSS-Q branch (Q-10 to Q-80) and state which discipline each standard governs.
2. Explain the independence of the PA function from the project and engineering lines, and draw a PA organisation for a 10-person CubeSat team.
3. List the contents of a PA plan and map each PA activity to the review at which its output is due (SRR to AR/LRR).
4. Distinguish quality assurance, dependability and safety, and explain how each feeds the risk register of ECSS-M-ST-80C.
5. Write a one-page PA plan outline for EOSAT-1.

**Sections.**
- 1.1 Why space hardware needs product assurance
  - 1.1.1 No repair after launch: what that does to the cost of a defect
  - 1.1.2 Hitomi: a quality-management failure read through its investigation report
- 1.2 The ECSS-Q branch
  - 1.2.1 Q-10 PA management, Q-20 quality assurance, Q-30 dependability, Q-40 safety
  - 1.2.2 Q-60 EEE components, Q-70 materials and processes, Q-80 software PA
  - 1.2.3 NASA equivalents: NPD/NPR 8730 and 8739 families, GSFC and MSFC centre documents
- 1.3 Organising PA
  - 1.3.1 Independence and the reporting line
  - 1.3.2 The PA plan and its document requirement definition
  - 1.3.3 PA at the reviews: what is due at SRR, PDR, CDR, QR, AR and LRR
- 1.4 PA on a small team
  - 1.4.1 One person, several hats: separating the roles when the people cannot be separated
  - 1.4.2 Quality records and the end item data package
- 1.5 EOSAT-1: the PA plan outline

**EOSAT-1 worked example.** PA plan outline for EOSAT-1: product tree from the subsystem list of `manual/00_mission_overview.md` §4 (EPS, AOCS, OBDH, TCS, TTC, PLD, plus the propulsion module of `subsystems/prop.yaml`); the critical-item candidates (single-string magnetometer, battery, propulsion pressure vessel, burn-wire releases); the review-by-review deliverable list. Method: tabulation against ECSS-Q-ST-10C Rev.1 clauses; check by cross-reference to the review descriptions in ECSS-E-ST-10C (via D2).

**Figures.**
- Fig 1.1 The ECSS-Q branch tree with the standards cited in this book — `figures/scripts/fig_d4_01_1_q_branch.py`, data: a YAML list of identifiers and revisions from SOURCES.md.
- Fig 1.2 PA organisation for a 10-person CubeSat team, with the independence line — `fig_d4_01_2_pa_org.py` (matplotlib boxes).
- Fig 1.3 PA deliverables against the ECSS review sequence (Gantt-style) — `fig_d4_01_3_pa_reviews.py`, data `analysis/data/pa_deliverables.yaml` (new).

**Analysis scripts.** None (tabular chapter).

**Problems.** (1) Assign each of 15 listed activities to a Q-branch standard. (2) Draw the PA organisation for a 5-person team where the PA manager is also the AIT lead and state the conflict and its control. (3) For Hitomi, list which PA activities in Chapters 5, 14 and 15 would have caught each of the four mechanisms in the JAXA report. (4) Write the PA section of a CubeSat proposal in 400 words. (5) Map EOSAT-1's open PA items to the review that must close each. (6) Compare the scope of ECSS-Q-ST-10C Rev.1 and NASA-STD-8739.10 for a parts question.

**Sources.** ECSS-Q-ST-10C-R1, ECSS-Q-ST-20C-R2, ECSS-L2-Q30-2023, JAXA-HITOMI-2016, NASA-STD-8739.10, ECSS-Q-ST-10-04C.

**Estimated words.** 6 000.

---

## Part II — Dependability

### Chapter 2 — Probability of failure: the reliability functions

**Learning outcomes.**
1. Define reliability, unreliability, failure density and hazard rate, and derive each from the others.
2. Use the exponential, Weibull and lognormal distributions and say which failure mechanisms each describes.
3. Explain why MTBF is a parameter and not a lifetime, and compute the probability of surviving one MTBF.
4. Interpret the bathtub curve and relate a Weibull shape parameter below 1 to infant mortality.
5. Convert between FIT, failures per 10⁶ h and MTBF, and between operating and calendar time with duty cycle.

**Sections.**
- 2.1 Reliability as a probability
  - 2.1.1 $R(t)$, $F(t)$, $f(t)$ and $h(t)$
  - 2.1.2 Mission time, operating time and duty cycle
- 2.2 The exponential model
  - 2.2.1 Constant hazard and memorylessness
  - 2.2.2 MTBF, FIT and what $R(\mathrm{MTBF}) = e^{-1}$ means
- 2.3 The Weibull model
  - 2.3.1 Shape and scale; $\beta<1$, $=1$, $>1$
  - 2.3.2 Median life and characteristic life
- 2.4 Lognormal and wear-out mechanisms
- 2.5 The bathtub curve, and the evidence for its first part in CubeSats
- 2.6 EOSAT-1: from FIT to three-year reliability

**EOSAT-1 worked examples.**
- (a) OBC single unit: `obc` FIT 1500 (reliability_rates.yaml) over $T$ = 26 298 h → $R = 0.9613$ (H2 R_single). Check: $\lambda T = 0.0394$, $R \approx 1-\lambda T$ to 0.1 %.
- (b) GSFC Weibull fit of launched CubeSats (Kaminskiy 2015: β = 0.54, η = 200.25 d): first-year survival 0.251, median 101.6 d against the reported Kaplan–Meier median of 110 d, hazard at 30 d 3.2 times the hazard at 365 d (H3).

**Figures.**
- Fig 2.1 $f$, $F$, $R$, $h$ for exponential and Weibull (β = 0.5, 1, 3) — `fig_d4_02_1_reliability_functions.py`, analytic.
- Fig 2.2 Bathtub curve with the GSFC CubeSat Weibull hazard overlaid on the infant-mortality branch — `fig_d4_02_2_bathtub.py`, data: β, η from H3.
- Fig 2.3 $R(t)$ for EOSAT-1 OBC over 0–5 years, single and cold pair — `fig_d4_02_3_obc_rt.py`, imports `analysis/00_baseline_check.py`.

**Analysis scripts.** `analysis/02_distributions.py` (unit conversions, Weibull median/mean, duty-cycle conversion; checks by numerical integration of $f(t)$).

**Problems.** (1) Show $h(t) = f(t)/R(t)$ and derive $R(t)$ for constant $h$. (2) A wheel quotes MTBF 120 000 h; compute $R$ at 1, 3, 5 years. (3) Probability of surviving one MTBF; why quoting MTBF to a manager misleads. (4) Weibull median and mean for β = 0.54, η = 200.25 d. (5) Convert the C2O FIT table to MTBF and to $R(3\,\mathrm{y})$. (6) A unit at 25 % duty: compare calendar and operating-time reliability, with and without a dormant rate. (7) Fit a straight line to $\ln(-\ln R)$ vs $\ln t$ for supplied points and recover β.

**Sources.** KAMINSKIY-GSFC-2015, LANGER-BOUWMEESTER-2016, ECSS-Q-ST-30C-R1, ECSS-L2-Q30-2023.

**Estimated words.** 6 000.

### Chapter 3 — Reliability block diagrams and redundancy

**Learning outcomes.**
1. Build a reliability block diagram (RBD) from a product tree and an FDIR description.
2. Compute series, parallel, k-of-n, cold-standby (with dormant failure rate) and one-shot-event reliabilities, and check each against a limiting case.
3. Include switching coverage and common-cause failure in a redundant pair and show their effect on the benefit of redundancy.
4. Rank blocks by contribution to unreliability and use the ranking to argue a redundancy decision.
5. Check a closed-form system reliability with a Monte Carlo simulation.

**Sections.**
- 3.1 From product tree to block diagram
  - 3.1.1 Mission-success function and what is outside it
  - 3.1.2 Blocks, arrangements and the FDIR that implements them
- 3.2 Series and parallel
- 3.3 k-of-n systems
  - 3.3.1 The binomial formula
  - 3.3.2 Reaction wheels in a pyramid: why 3-of-4 is a geometric statement as well as a statistical one
- 3.4 Standby redundancy
  - 3.4.1 Cold standby with a dormant failure rate: derivation
  - 3.4.2 Limiting cases: dormant rate → 0 and dormant rate → operating rate
  - 3.4.3 Switching coverage
- 3.5 One-shot events: deployments and releases
- 3.6 Common-cause failure and the β-factor
- 3.7 Monte Carlo as a check
- 3.8 EOSAT-1: the mission-success RBD

**EOSAT-1 worked examples.**
- (a) Cold-standby OBC A/B: λ = 1500 FIT, d = 0.1, $T$ = 26 298 h, $R = e^{-\lambda T}[1 + (1-e^{-d\lambda T})/d]$ = 0.99917; Monte Carlo 0.99917 ± 0.00001; limits 0.99924 (d = 0) and 0.99850 (d = 1, equals hot parallel) (H2).
- (b) Full mission-success RBD, 18 blocks (see `analysis/00_baseline_check.py: BLOCKS`): $R(3\,\mathrm{y})$ = 0.830, $R(1\,\mathrm{y})$ = 0.930, single-string 0.629; Monte Carlo 0.8300 ± 0.0006 (H1). Largest contributors: magnetometer, gyro unit and payload (each 0.026), S-band patch release (0.023), battery (0.021).
- (c) Solar wings as 1-of-2: one wing is 0.40 of the 88.6 W BOL peak (2 × 0.120 m² × 292 W/m², `eps.yaml`); scaling the 45.1 W worst-case EOL orbit average (NUMBER_LOG) gives about 27 W against the 22.9 W nominal load, so the mission survives a wing loss in the nominal profile but not in `imaging_continuous` (46.1 W). Estimated, to be replaced by a `sim/tools/power_budget.py` run with one wing (Chapter 3 script).
- (d) Common cause on the S-band pair: β = 0.05 [ASSUMPTION, Chapter 3 sensitivity] reduces the benefit of the redundant transponder; computed in `analysis/03_rbd_eosat1.py`.

**Figures.**
- Fig 3.1 EOSAT-1 mission-success RBD — `fig_d4_03_1_rbd_eosat1.py`, data: the BLOCKS table (shared module `analysis/eosat1_rbd.py`, to be split out of the baseline script).
- Fig 3.2 Cold standby vs hot parallel vs single over 0–10 years for d = 0, 0.1, 1 — `fig_d4_03_2_standby.py`, analytic.
- Fig 3.3 Unreliability contribution by block (Pareto bar) — `fig_d4_03_3_pareto.py`, data from H1.
- Fig 3.4 Benefit of redundancy against coverage $c$ and β-factor (contour) — `fig_d4_03_4_coverage_ccf.py`, analytic.

**Analysis scripts.** `analysis/03_rbd_eosat1.py` (RBD, coverage and CCF sensitivities, MC check); `analysis/03_one_wing_power.py` (calls `sim/tools/power_budget.py` with one wing area set to zero; replaces the estimate in (c)).

**Problems.** (1) Derive the cold-standby formula by conditioning on the primary's failure time. (2) Prove the d = 1 limit equals hot parallel. (3) Compute 3-of-4 wheels at 1, 3, 5 years with 1500 FIT. (4) Add switching coverage 0.95 to the OBC pair; at what coverage is the pair worse than one OBC with half the failure rate? (5) Re-rank the EOSAT-1 blocks if the magnetometer were duplicated; what is the mass and power cost? (6) Write the RBD for the UHF beacon as a lifeline function and compute the probability of hearing the spacecraft after 3 years. (7) Simulate the EOSAT-1 RBD with 10⁴, 10⁵, 10⁶ trials and plot the convergence. (8) A one-shot release has R = 0.98; how many qualification deployments without failure demonstrate it at 90 % confidence? (links to Chapter 7).

**Sources.** ECSS-Q-ST-30C-R1, ECSS-Q-ST-30-09C, ECSS-L2-Q30-2023, KAMINSKIY-GSFC-2015, SSRI-KB.

**Estimated words.** 8 000.

### Chapter 4 — Reliability prediction and its limits

**Learning outcomes.**
1. Describe parts-count and parts-stress prediction, and the data sources available (handbook models, supplier data, field data).
2. Carry out a parts-stress prediction for one EOSAT-1 board and compare it with the planning rate.
3. Explain the documented limits of handbook prediction: dated models, unmodelled workmanship and design faults, and the absence of infant mortality from constant-rate models.
4. Compare predicted reliability with open field data for small satellites, with confidence intervals.
5. State when a prediction is still worth doing (comparison of architectures, derating, allocation) and when it is not (absolute mission success).

**Sections.**
- 4.1 Why predict at all
- 4.2 Data sources
  - 4.2.1 Handbook models (MIL-HDBK-217F; FIDES) [both pending verification, see SOURCES.md]
  - 4.2.2 Supplier data, heritage and field returns
  - 4.2.3 ECSS-Q-HB-30-08A and its withdrawal from use
- 4.3 Parts count and parts stress
  - 4.3.1 Base rate and π-factors
  - 4.3.2 Temperature, electrical stress and quality factors
- 4.4 Allocation of a reliability requirement
- 4.5 Prediction against the record
  - 4.5.1 Small-satellite failure fractions, 2000–2016
  - 4.5.2 CubeSat survival after launch
  - 4.5.3 Where the failures come from
- 4.6 EOSAT-1: prediction, allocation and the field-data gap

**EOSAT-1 worked examples.**
- (a) Gap between prediction and record: H1 $R(1\,\mathrm{y})$ = 0.930 vs H3 first-year survival 0.251 of launched CubeSats; Jacklin 2009–2016 failure fraction 0.426 (163/383) with Wilson 95 % interval [0.377, 0.476] and Clopper–Pearson [0.376, 0.477] (H4).
- (b) Allocation of the X1 requirement $R(3\,\mathrm{y}) \ge 0.80$ to subsystems by the equal-apportionment and weighted (ARINC-type) methods, starting from the H1 block values.
- (c) Parts-stress estimate for the EPS distribution board, once the handbook source is verified (inputs: board temperature from `tcs.yaml` OBC/EPS node bands, bus voltage 28.8 V nominal / 34.0 V flag).

**Figures.**
- Fig 4.1 Predicted $R(t)$ of EOSAT-1 against the GSFC CubeSat Weibull survival curve — `fig_d4_04_1_prediction_vs_field.py`, data H1, H3.
- Fig 4.2 Small-satellite failure fractions by period with binomial intervals — `fig_d4_04_2_jacklin.py`, data: Jacklin 2019 counts (2000–2008: 28.6 % of 139; 2009–2016: 42.6 % of 383).
- Fig 4.3 Mission-ending failure attribution by subsystem from open studies — `fig_d4_04_3_attribution.py`, data from the open papers (values to be extracted in the chapter pass).

**Analysis scripts.** `analysis/04_prediction.py` (parts stress, once the model source is verified); `analysis/04_field_data.py` (binomial intervals, Weibull curves, Bayesian update of a planning rate with field data).

**Problems.** (1) Compute the binomial intervals for 2000–2008 (28.6 % of 139) and test whether the rise to 2009–2016 is significant. (2) Show that a constant-rate model cannot reproduce a Kaplan–Meier median of 110 d with a 1-year survival of 0.25. (3) Allocate $R$ = 0.80 among six subsystems by equal apportionment. (4) Bayesian update: a FIT of 2000 for transceivers with a gamma prior; one failure in 40 unit-years. (5) Explain in 300 words why handbook predictions are still required at PDR. (6) Use the Alanazi and Straub survey results to discuss what a statistical test with 13 successes can show. (7) Re-run H1 replacing three planning rates with supplier MTBFs and discuss the result.

**Sources.** ECSS-Q-HB-30-08A, ECSS-L2-Q30-2023, JACKLIN-2019, KAMINSKIY-GSFC-2015, SWARTWOUT-2013, VILLELA-2019, LANGER-BOUWMEESTER-2016, ALANAZI-STRAUB-2018, NASA-TM-2014-218261; pending: MIL-HDBK-217F, FIDES-2022.

**Estimated words.** 7 000.

### Chapter 5 — Failure modes, effects and criticality analysis

**Learning outcomes.**
1. Run a functional and a hardware FMEA per ECSS-Q-ST-30-02C at the right level of the product tree, and a process FMECA for one assembly step.
2. Assign severity categories (1–4) and probability levels, compute the criticality number and identify critical items and single-point failures.
3. Trace each failure mode to its detection (telemetry, on-board monitor) and to its compensating provision, using EOSAT-1's FDIR rules.
4. Carry out a hardware–software interaction analysis (HSIA) on one FDIR chain.
5. Feed FMECA results into the critical-item list and the risk register.

**Sections.**
- 5.1 Purpose and timing of FMEA/FMECA
- 5.2 The ECSS-Q-ST-30-02C worksheet
  - 5.2.1 Severity categories and their safety anchoring
  - 5.2.2 Probability levels and the criticality number
  - 5.2.3 Critical items and single-point failures
- 5.3 Functional, hardware and process FMEA
- 5.4 Detection and compensation: FMECA meets FDIR
  - 5.4.1 From failure mode to monitored parameter
  - 5.4.2 Failure propagation and cascades
- 5.5 Hardware–software interaction analysis
- 5.6 RPN and why ECSS does not use it
- 5.7 EOSAT-1: FMECA of the power and command chains

**EOSAT-1 worked examples.**
- (a) Battery FMECA rows with their detection from `subsystems/fdir.yaml`: SoC < 20 % → payload off (level 1); SoC < 15 % → EPS safe; bus < 27.7 V (`threshold_ref: eps.bus_protection.eps_safe_v`) → EPS safe; battery > 42 °C → heater off with `on_clear` back to thermostat; > 50 °C → payload off.
- (b) Command chain: transponder failure mode "no TC accepted" detected by the 24 h command-loss timer (`ttc.yaml: cmd_loss_switch_timeout_s: 86400`) → S19 ea 4003 `TTC_SWITCH_OTHER`; HSIA of that chain (blind toggle, both units dead → harmless 24 h toggling).
- (c) Single-string magnetometer (`manual/02_aocs.md` §2.1.1): severity of loss for B-dot detumble and magnetic desaturation; critical-item entry.
- (d) Cascade check against `fdir/fault_propagation.yaml: eps_undervoltage` (25.9 V, persist 3 s → AOCS safe, payload off, heaters standby).
Method: worksheet built with the C2O FMECA tool (TOOLS.md) from the EOSAT-1 product tree; criticality numbers computed with planning rates; check that every severity-1/2 row has a detection mechanism that exists in `fdir.yaml` or the S12 monitoring tables.

**Figures.**
- Fig 5.1 FMECA process flow (ECSS-Q-ST-30-02C steps redrawn) — `fig_d4_05_1_fmeca_flow.py`.
- Fig 5.2 Criticality matrix (severity × probability) with the EOSAT-1 rows plotted — `fig_d4_05_2_crit_matrix.py`, data: `analysis/data/eosat1_fmeca.yaml` (new).
- Fig 5.3 Failure propagation from `eps_undervoltage` drawn from `fault_propagation.yaml` — `fig_d4_05_3_cascade.py`, reads the YAML directly.

**Analysis scripts.** `analysis/05_fmeca_eosat1.py` (worksheet, criticality numbers, critical-item list, check that each detection maps to a config rule).

**Problems.** (1) Write FMECA rows for the burn-wire patch release. (2) Score the four D1 example rows on the ECSS scale and compare with D1's simplified scale. (3) HSIA of the `obdh.reboot_count > 4` emergency rule. (4) Process FMECA for crimping a harness contact. (5) Find a failure mode in EOSAT-1 that has no detection in `fdir.yaml` and propose the monitor. (6) Compute RPN and the ECSS criticality number for ten rows and find where they rank differently. (7) Reconstruct the Hitomi chain as FMECA rows with HSIA entries. (8) Decide which EOSAT-1 rows go to the critical-item list.

**Sources.** ECSS-Q-ST-30-02C, ECSS-Q-ST-30C-R1, ECSS-Q-ST-10-04C, ECSS-L2-Q30-2023, JAXA-HITOMI-2016.

**Estimated words.** 8 000.

### Chapter 6 — Fault tree analysis and common-cause failure

**Learning outcomes.**
1. Construct a fault tree for a top event per ECSS-Q-ST-40-12C (IEC 61025), using AND, OR and k-of-n gates.
2. Find minimal cut sets and compute the top-event probability by the rare-event approximation and exactly.
3. Show that the fault tree and the RBD of the same function give the same answer.
4. Model common-cause failure in a redundant pair with the β-factor and read its effect from the cut sets.
5. Use FTA to check an FDIR design for a hidden single-point failure.

**Sections.**
- 6.1 Top-down analysis
- 6.2 Gates, events and construction rules
- 6.3 Minimal cut sets
  - 6.3.1 Boolean reduction
  - 6.3.2 Rare-event approximation and its error
- 6.4 Fault tree and RBD: two views of one function
- 6.5 Common-cause failure
- 6.6 FTA for safety and for FDIR verification
- 6.7 EOSAT-1: loss of the command link

**EOSAT-1 worked example.** Top event "no telecommand can be accepted for longer than 48 h" (two `cmd_loss_switch_timeout_s` periods): basic events = transponder P, transponder R (cold, d = 0.1), S-band patches release, PDM path for `ttc_rx` (non-switchable line), OBC A/B, plus a β-factor common cause on the transponders. Inputs from `ttc.yaml`, `eps.yaml: power_lines`, the C2O FIT table. Method: minimal cut sets by hand and by the C2O tool; check: equals $1 - R$ of the equivalent RBD branch from Chapter 3 to 4 significant figures.

**Figures.**
- Fig 6.1 Fault tree for loss of the command link — `fig_d4_06_1_ft_cmd_link.py`, data: tree in `analysis/data/ft_cmd_link.yaml`.
- Fig 6.2 Rare-event approximation error against basic-event probability — `fig_d4_06_2_rare_event.py`, analytic.

**Analysis scripts.** `analysis/06_fta_cmd_link.py` (cut sets, exact and approximate, RBD cross-check).

**Problems.** (1) Draw the fault tree for "battery cannot be charged". (2) Minimal cut sets for a 2-of-3 voting system. (3) Show the RBD–FT equivalence for a series–parallel system. (4) Add β = 0.1 to the reaction wheels and recompute the 3-of-4 unreliability. (5) Fault tree for "inadvertent RF transmission before deployment" with the three CDS inhibits. (6) Does the UHF beacon on the non-switchable line remove a cut set from the command-link tree? Explain. (7) Quantify the Hitomi tree with assumed probabilities and find the cheapest cut.

**Sources.** ECSS-Q-ST-40-12C, ECSS-Q-ST-30C-R1, CDS-R14.1, ECSS-L2-Q30-2023; pending: NASA-FTH-2002.

**Estimated words.** 6 000.

### Chapter 7 — Life testing, Weibull analysis and reliability demonstration

**Learning outcomes.**
1. Plan a zero-failure reliability demonstration test and compute the test time for a target reliability and confidence.
2. Fit Weibull parameters to complete and censored life data by rank regression and by maximum likelihood.
3. Use the Arrhenius model to plan an accelerated test and state its assumptions.
4. Explain burn-in and functional test time as defences against infant mortality, with the CubeSat evidence.
5. Estimate the functional test hours EOSAT-1 needs to demonstrate a first-month survival target.

**Sections.**
- 7.1 What a test can and cannot demonstrate
- 7.2 Demonstration tests
  - 7.2.1 Zero-failure (success-run) tests
  - 7.2.2 χ² bounds for time-terminated tests
- 7.3 Weibull analysis
  - 7.3.1 Median ranks and probability plots
  - 7.3.2 Maximum likelihood with censoring
  - 7.3.3 Confidence on β and η
- 7.4 Accelerated life testing
- 7.5 Burn-in, run-in and system-level functional test
- 7.6 EOSAT-1: how many hours on the flatsat

**EOSAT-1 worked examples.**
- (a) Success-run: deployment one-shot $R$ = 0.98 (C2O `antenna.one_shot`) at 90 % confidence needs $n = \ln(0.10)/\ln(0.98)$ ≈ 114 deployments; compare with the burn-wire qualification budget.
- (b) Re-derive the GSFC fit form: generate synthetic censored data from β = 0.54, η = 200.25 d, fit by MLE and rank regression, compare.
- (c) Functional test time: with the H3 Weibull as a prior for infant mortality, hours of powered system test needed to move first-month survival to 0.95, following the Bayesian approach of Langer et al. (2017).

**Figures.**
- Fig 7.1 Weibull probability plot with MLE and regression fits — `fig_d4_07_1_weibull_plot.py`, synthetic data seeded in the script.
- Fig 7.2 Success-run sample size against $R$ and confidence — `fig_d4_07_2_success_run.py`, analytic.
- Fig 7.3 First-month survival against hours of system functional test — `fig_d4_07_3_test_hours.py`, model from `analysis/07_test_time.py`.

**Analysis scripts.** `analysis/07_weibull_fit.py` (MLE with censoring; check: recovers seeded parameters within their confidence bounds; check against scipy.stats.weibull_min fit); `analysis/07_demo_test.py`; `analysis/07_test_time.py`.

**Problems.** (1) Test time for a zero-failure demonstration of $R(3\,\mathrm{y})$ = 0.98 at 60 % confidence for a constant-rate unit. (2) Fit Weibull to a given data set by hand on a probability plot. (3) Arrhenius acceleration factor for 0.7 eV from 25 °C to 85 °C. (4) Why does a test at 85 °C not accelerate a mechanical wear-out? (5) MLE with three suspensions. (6) Plan the EOSAT-1 flatsat burn-in in calendar weeks. (7) Critique a claim of "MTBF 1 000 000 h demonstrated" from 10 units × 1000 h without failure.

**Sources.** KAMINSKIY-GSFC-2015, LANGER-ET-AL-2017, LANGER-BOUWMEESTER-2016, ECSS-Q-ST-30C-R1; pending: NIST-SEMATECH, RELIABILITY-PY.

**Estimated words.** 7 000.

---

## Part III — Safety

### Chapter 8 — Safety and launch safety for CubeSats

**Learning outcomes.**
1. Run a hazard analysis per ECSS-Q-ST-40-02C and classify hazards by severity.
2. Apply the hazard-reduction precedence (eliminate, minimise, control by inhibits, warn, procedure).
3. Verify the CubeSat Design Specification safety requirements: three RF inhibits, three deployable inhibits, deployment switch, RBF pin, battery protection, hazardous materials.
4. Compute the stored energies of a CubeSat battery and pressure vessel and use them in the safety data package.
5. Write the safety data package summary for EOSAT-1 for its launch provider.

**Sections.**
- 8.1 ECSS-Q-ST-40C: the safety programme
- 8.2 Hazard analysis
  - 8.2.1 Identification: checklists, energy sources
  - 8.2.2 Severity and the hazard-reduction precedence
  - 8.2.3 Hazard reports and their verification
- 8.3 Inhibits and fault tolerance
  - 8.3.1 Independent inhibits; RF and deployables
  - 8.3.2 Deployment switches and the remove-before-flight pin
- 8.4 Batteries
  - 8.4.1 Lithium-ion failure modes and thermal runaway
  - 8.4.2 Cell screening, protection circuits and the 100 Wh line
- 8.5 Pressure vessels and propellants
  - 8.5.1 Stored energy
  - 8.5.2 Green monopropellant handling
- 8.6 Hazardous materials and the range-safety documents
- 8.7 EOSAT-1: the safety data package

**EOSAT-1 worked examples.**
- (a) Stored energy: battery 100 Wh = 360 kJ (`eps.yaml: battery.capacity_wh`); pressurant ullage 237.4 cm³ (`prop.yaml`: 560 cm³ tank − 0.400 kg / 1240 kg/m³) at 22.0 bar BOL; pneumatic energy 764 J (adiabatic, N₂, X7) to 1608 J (isothermal); check: isothermal ullage law reproduces the configured 9.33 bar depletion pressure (H6).
- (b) Inhibit audit: EOSAT-1 starts in the bootloader with all deployables stowed (`mission.yaml: start_in_bootloader: true`), `power_lines` defaults (`ttc_tx: false`, `payload: false`, `prop: false`), and the two-step propulsion arm (`prop.yaml: arm_code`, `arm_window_s: 300`) — map to CDS 2.3.7 (three RF inhibits) and 2.3.8 (three deployable inhibits) and find what hardware inhibits EOSAT-1 must still define (X8).
- (c) Battery: 100 Wh BPX pack against the CDS 2.1.5 note (100 Wh FAA guidance) and CDS 2.3.6 (charge/discharge protection).

**Figures.**
- Fig 8.1 Hazard-reduction precedence — `fig_d4_08_1_precedence.py`.
- Fig 8.2 EOSAT-1 inhibit schematic: battery → RBF → deployment switches → bus → TX/deployables/propulsion — `fig_d4_08_2_inhibits.py`, data from `eps.yaml: power_lines` and X8.
- Fig 8.3 Stored-energy bracket for the propellant tank against pressure over the blowdown — `fig_d4_08_3_tank_energy.py`, inputs from `prop.yaml`.

**Analysis scripts.** `analysis/08_stored_energy.py` (extends H6 over the blowdown curve; check: energy → 0 at ambient pressure, dimensional check).

**Problems.** (1) Hazard list for EOSAT-1 ground processing. (2) Show that three inhibits in series give two-fault tolerance to inadvertent transmission. (3) Stored energy of a 2 L tank at 10 bar of helium. (4) Thermal runaway propagation in an 8-cell pack: what test evidence would a range accept? (5) Write the hazard report for the ADN monopropellant. (6) Map each CDS safety requirement to a verification method (A/T/I/R). (7) What changes if EOSAT-1 flies from the ISS instead of a free-flyer dispenser?

**Sources.** ECSS-Q-ST-40C-R1, ECSS-Q-ST-40-02C, ECSS-L2-Q40-2023, CDS-R14.1; pending: AFSPCMAN-91-710-V3, UN-38.3. JSC-20793 (Rev D) and LSP-REQ-317 (.01 Rev B) were read for the GenCube launch survey of December 2026 and are cited from it in §8.4.2; both are still to be re-verified by this volume.

**Estimated words.** 7 000.

---

## Part IV — Parts, materials, processes and software

### Chapter 9 — EEE parts: selection, grades and COTS

**Learning outcomes.**
1. Describe the ECSS-Q-ST-60C component classes and the NASA EEE-INST-002 part levels, and choose a level from mission duration and risk class.
2. Write a parts policy for a CubeSat that uses commercial parts under ECSS-Q-ST-60-13C.
3. Specify upscreening, lot acceptance, destructive physical analysis and counterfeit avoidance for a COTS part.
4. Explain tin whiskers, BME capacitors and PEMs as COTS-specific failure mechanisms and their controls.
5. Build a declared components list for one EOSAT-1 unit.

**Sections.**
- 9.1 What can go wrong with a part
- 9.2 Component classes and part levels
  - 9.2.1 ECSS-Q-ST-60C classes
  - 9.2.2 EEE-INST-002 levels 1–3 and NASA mission classes
  - 9.2.3 MSFC grades 1–4: a second NASA view
- 9.3 Commercial parts
  - 9.3.1 ECSS-Q-ST-60-13C
  - 9.3.2 The NESC view of COTS risk
  - 9.3.3 Small-mission practice: the NASA SSRI lessons
- 9.4 Screening, lot acceptance and DPA
- 9.5 Counterfeits, traceability and obsolescence
- 9.6 COTS-specific mechanisms: whiskers, BME capacitors, PEMs
- 9.7 EOSAT-1: parts policy and declared components list

**EOSAT-1 worked example.** Parts policy: design life 3 years falls in EEE-INST-002 Level 2 (1–5 years) and MSFC mission class B/C boundary; proposed policy X5 (Level 2 for OBC, PDM and battery protection; Level 3 with upscreening elsewhere). Declared components list for the PDM board, with grade, screening and derating columns. Inputs: `manual/04_obdh.md` §2.1 (LEON3-FT, 80 MHz, EDAC RAM), `manual/01_eps.md` (PDM A/B, nine lines). Check: every part grade consistent with X5.

**Figures.**
- Fig 9.1 Part level against mission duration and risk class — `fig_d4_09_1_part_levels.py`, data from EEE-INST-002 level definitions and the NEPP small-missions classes.
- Fig 9.2 COTS part assurance flow (selection → screening → lot acceptance → DPA → kitting) — `fig_d4_09_2_cots_flow.py`.

**Analysis scripts.** `analysis/09_dcl_check.py` (checks a declared components list YAML against the policy).

**Problems.** (1) Choose a part level for a 9-month IOD mission and justify. (2) Write the upscreening flow for a plastic microcontroller. (3) List the counterfeit-avoidance steps for an obsolete part bought from a broker. (4) Explain why redundancy may not protect against a COTS lot defect. (5) Compare the cost of Level 2 and Level 3 for the PDM. (6) Draft a DCL for the UHF beacon from its public datasheet.

**Sources.** ECSS-Q-ST-60C-R4, ECSS-Q-ST-60-13C-R2, EEE-INST-002, NASA-STD-8739.10, MSFC-STD-3012A, MIL-HDBK-978B, MIL-STD-1580, NASA-TM-2014-218261, DUGAN-NEPP, SSRI-KB.

**Estimated words.** 7 000.

### Chapter 10 — Derating, part stress and worst-case analysis

**Learning outcomes.**
1. Apply a derating table (ECSS-Q-ST-30-11C Rev.2, EEE-INST-002) to voltage, current, power and junction temperature.
2. Carry out a part stress analysis for a board from its worst-case electrical and thermal environment.
3. Perform a worst-case circuit analysis for one parameter, combining tolerance, temperature, ageing and radiation drift.
4. Identify the operating extremes of EOSAT-1 from its configuration (bus voltage, thermal limits) and use them as derating inputs.
5. Use a derating checker to flag overstressed parts and document waivers.

**Sections.**
- 10.1 Why derate
- 10.2 Derating rules
  - 10.2.1 ECSS-Q-ST-30-11C Rev.2
  - 10.2.2 EEE-INST-002 tables
  - 10.2.3 Where the two disagree
- 10.3 Part stress analysis
- 10.4 Worst-case analysis
- 10.5 Thermal inputs: from unit temperature to junction temperature
- 10.6 EOSAT-1: derating on an unregulated 28.8 V bus

**EOSAT-1 worked examples.**
- (a) Ceramic capacitor on the bus: highest configured bus voltage max(`soc_100_v` 33.6 V, `bus_protection.ov_v` 34.0 V) = 34.0 V; EEE-INST-002 factor 0.60 → minimum rating 56.7 V → 63 V part, stress ratio 0.54 (H5).
- (b) Junction temperature: OBC unit band from `tcs.yaml: event_thresholds` (warning −10/+50 °C, alarm −20/+60 °C) plus $\theta_{JC}$ and dissipation from a datasheet → derated limit check.
- (c) Battery heater circuit: 8 W at 28.8 V nominal (`tcs.yaml: heaters[0]`) → current, wire gauge and switch derating.

**Figures.**
- Fig 10.1 Derating curves (stress ratio vs temperature) for a resistor and a ceramic capacitor — `fig_d4_10_1_derating_curves.py`, data from the verified tables.
- Fig 10.2 EOSAT-1 bus voltage envelope: OCV range, protection ladder, OV flag, with the derated rating line — `fig_d4_10_2_bus_envelope.py`, inputs `eps.yaml`, `simulation.yaml: eps.bus_protection`.
- Fig 10.3 Worst-case Monte Carlo distribution of a divider output — `fig_d4_10_3_wca.py`.

**Analysis scripts.** `analysis/10_derating_eosat1.py` (calls the C2O derating checker on a sample parts list); `analysis/10_wca.py` (extreme-value and RSS vs Monte Carlo).

**Problems.** (1) Derate a tantalum capacitor on the 28.8 V bus. (2) Part stress for a MOSFET switching the `fpa_cooler` line (15 W). (3) WCA of the bus-voltage telemetry divider over −20 to +60 °C. (4) Why is the 33.4 V bus cap not the right derating input? (5) Compare ECSS and EEE-INST-002 factors for one part type. (6) Write a derating waiver and its risk justification.

**Sources.** ECSS-Q-ST-30-11C-R2, EEE-INST-002, MSFC-STD-3012A, DUGAN-NEPP, ECSS-L2-Q30-2023.

**Estimated words.** 6 000.

### Chapter 11 — Radiation hardness assurance

**Learning outcomes.**
1. Describe TID, displacement damage and single-event effects and the part technologies sensitive to each.
2. Follow the RHA process of ECSS-Q-ST-60-15C Rev.1: environment, shielding, part data, radiation design margin.
3. Compute a radiation design margin from a dose–depth curve (from D3) and a part's test data.
4. Specify single-event latch-up protection and EDAC/scrubbing, and estimate an upset rate.
5. Decide a test or analysis route for a COTS part with no radiation data.

**Sections.**
- 11.1 Effects and mechanisms
- 11.2 The RHA process
  - 11.2.1 Environment and shielding (taken from D3)
  - 11.2.2 Part data and testing
  - 11.2.3 Radiation design margin
- 11.3 Single-event effects: rates and mitigation
- 11.4 COTS parts with no data
- 11.5 EOSAT-1: RHA of the OBC and the PDM

**EOSAT-1 worked example.** OBC: LEON3-FT with EDAC RAM (`manual/04_obdh.md`); RDM for a COTS PDM controller against the D3 three-year dose at 513 km, 97.39° (`orbit.yaml`) behind the shielding of X9. Watchdog/reset path as the SEFI mitigation (`obdh.yaml: watchdog_period_ticks`; reboot ladder in `fdir.yaml: obdh.reboot_count > 4`). Values depend on D3; computed in `analysis/11_rdm.py` once D3's dose–depth table is available.

**Figures.**
- Fig 11.1 RHA decision flow for a part — `fig_d4_11_1_rha_flow.py`.
- Fig 11.2 Dose against shielding for EOSAT-1 (bracket pending D3) with part TID levels — `fig_d4_11_2_dose_depth.py`.

**Analysis scripts.** `analysis/11_rdm.py`, `analysis/11_see_rate.py` (figure-of-merit estimate; check against a published rate once sourced).

**Problems.** (1) RDM for three parts at two shielding thicknesses. (2) Upset rate of 256 MB of EDAC RAM and the scrub period needed. (3) Design a latch-up current limiter for a 3.3 V rail. (4) Choose between testing and shielding for a COTS ADC. (5) Why is TID rarely the driver for a 3-year LEO CubeSat while SEL is?

**Sources.** ECSS-Q-ST-60-15C-R1, ECSS-E-ST-10-12C, SSRI-KB, DUGAN-NEPP; D3 for environment.

**Estimated words.** 6 000.

### Chapter 12 — Materials, mechanical parts and processes

**Learning outcomes.**
1. Apply ECSS-Q-ST-70C Rev.2 to select materials and maintain a declared materials list and declared processes list.
2. Explain outgassing (TML, CVCM) and its test, and screen materials against the CDS limits using the GSFC database.
3. Identify contamination-sensitive surfaces (cooled detector, optics, radiator) and set a contamination budget.
4. Recognise stress-corrosion, galvanic and fastener issues in material selection.
5. Build the declared materials list for EOSAT-1's payload compartment.

**Sections.**
- 12.1 The materials and processes programme
- 12.2 Declared lists: materials, mechanical parts, processes
- 12.3 Outgassing
  - 12.3.1 The test (ECSS-Q-ST-70-02C; ASTM E595)
  - 12.3.2 Screening limits and the GSFC database
- 12.4 Contamination control for cold and optical surfaces
- 12.5 Corrosion, galvanic couples and fasteners
- 12.6 EOSAT-1: declared materials list and the cooled focal plane

**EOSAT-1 worked example.** Contamination risk at the cooled FPA: setpoint range −20 to 0 °C, cooler target −15 °C (`tcs.yaml: fpa_cooler_target_c`, `setpoint_min_c/max_c`), decontamination mode flag (`tcs.yaml: param_ids.decontamination_active`); DML entries screened to CDS 2.1.7.1/2.1.7.2 (TML ≤ 1.0 %, CVCM ≤ 0.1 %). Check: every DML entry has a database or test reference.

**Figures.**
- Fig 12.1 TML–CVCM screening plot with the CDS limits and the EOSAT-1 DML entries — `fig_d4_12_1_outgassing.py`, data: values transcribed from the GSFC database into `analysis/data/eosat1_dml.yaml` (open data; record IDs kept).
- Fig 12.2 Galvanic series chart for common spacecraft metals — `fig_d4_12_2_galvanic.py` (data source to be verified in the chapter pass).

**Analysis scripts.** `analysis/12_dml_check.py`.

**Problems.** (1) Screen ten materials against CDS outgassing limits from the database. (2) Bake-out plan for a potted magnetic. (3) Why does a −15 °C detector need a decontamination heater? (4) Pick a fastener and insert combination for an aluminium panel. (5) Write a declared process entry for conformal coating.

**Sources.** ECSS-Q-ST-70C-R2, ECSS-Q-ST-70-02C, GSFC-OUTGASSING-DB, CDS-R14.1, DUGAN-NEPP.

**Estimated words.** 6 000.

### Chapter 13 — Workmanship: soldering, crimping and harness

**Learning outcomes.**
1. State the high-reliability soldering requirements for surface-mount and through-hole joints (ECSS-Q-ST-70-61C) and the inspection criteria.
2. Specify a crimp process, tool control and pull test (ECSS-Q-ST-70-26C Rev.1, NASA-STD-8739.4A).
3. Apply ESD control and polymeric application (conformal coat, staking) rules.
4. Set up operator training and certification for a university cleanroom.
5. Write an inspection checklist for an EOSAT-1 harness.

**Sections.**
- 13.1 Workmanship as a reliability driver
- 13.2 Soldering
  - 13.2.1 Joint design and process qualification
  - 13.2.2 Inspection and defects
- 13.3 Crimping and harness manufacture
- 13.4 Polymerics: coating, staking, bonding
- 13.5 ESD control
- 13.6 Training, certification and the small team
- 13.7 EOSAT-1: harness inspection

**EOSAT-1 worked example.** Harness for the nine PDM lines (`eps.yaml: power_lines`, `manual/01_eps.md`) and the 24 AWG guidance (Dugan): current per line from unit powers (`eps.yaml`: payload 5.5 W, cooler 15 W, transponder 11 W HIGH, heaters 8/4/12 W) at 24.0 V minimum OCV → crimp contact size and derated current; inspection checklist.

**Figures.**
- Fig 13.1 Solder joint acceptance features (redrawn schematic, no copied figures) — `fig_d4_13_1_joints.py`.
- Fig 13.2 Crimp pull-force acceptance vs wire gauge (data source to be verified) — `fig_d4_13_2_crimp.py`.

**Analysis scripts.** `analysis/13_harness_currents.py` (line currents at minimum bus voltage, derated contact current).

**Problems.** (1) Line current for each PDM line at 24.0 V and 33.6 V. (2) Inspection plan for 40 crimps. (3) Root-cause a cracked ceramic capacitor after hand soldering. (4) ESD plan for a teaching lab. (5) Write a process FMECA row for conformal coating.

**Sources.** ECSS-Q-ST-70-61C, ECSS-Q-ST-70-26C-R1C1, NASA-STD-8739.4A, NASA-STD-8739.1, SSRI-KB, DUGAN-NEPP; IPC J-STD-001 as further reading (closed).

**Estimated words.** 6 000.

### Chapter 14 — Software product assurance

**Learning outcomes.**
1. Assign software criticality categories (ECSS-Q-ST-80C Rev.2) from the system FMECA and hazard analysis.
2. Plan software PA activities per category: reviews, verification, static analysis, coverage, independent validation.
3. Define software quality metrics and the software nonconformance process.
4. Treat parameter and configuration uploads as software products, using Hitomi as the case.
5. Write the software PA plan summary for EOSAT-1's on-board software and OBCPs.

**Sections.**
- 14.1 Software as a failure source
- 14.2 ECSS-Q-ST-80C Rev.2 and ECSS-E-ST-40C Rev.1
- 14.3 Criticality categories and the activities they require
- 14.4 Verification evidence: reviews, tests, coverage, static analysis
- 14.5 Configuration data and parameter uploads
- 14.6 Software nonconformances and metrics
- 14.7 EOSAT-1: software PA for the OBSW, FDIR tables and OBCPs

**EOSAT-1 worked example.** Category assignment (X6): FDIR rule table (`fdir.yaml`) and safe-mode logic category B; OBCPs (`configs/eosat1/obcp/`) and payload processing category C; ground tools category D. Parameter-table upload control derived from the `threshold_ref` single-source pattern in `fdir.yaml` (one named level, readable copy checked by the engine). Check: every category-B item has a verification method and coverage target.

**Figures.**
- Fig 14.1 Criticality category derivation from FMECA severity — `fig_d4_14_1_sw_category.py`.
- Fig 14.2 Upload verification chain for a parameter table — `fig_d4_14_2_upload_chain.py`.

**Analysis scripts.** None numerical; `analysis/14_fdir_table_audit.py` audits `fdir.yaml` (every rule has threshold, level, action; every `threshold_ref` resolves in `simulation.yaml`).

**Problems.** (1) Categorise five EOSAT-1 software items. (2) Write the verification matrix for the safe-mode software. (3) Design the upload-verification procedure that would have stopped the Hitomi thruster parameters. (4) Metrics for a student flight-software team. (5) Software NCR for a wrong threshold found in test.

**Sources.** ECSS-Q-ST-80C-R2, ECSS-E-ST-40C-R1, JAXA-HITOMI-2016, ECSS-Q-ST-30-02C (HSIA); pending: NASA-STD-8739.8.

**Estimated words.** 6 000.

---

## Part V — Control, records and tailoring

### Chapter 15 — Nonconformances, alerts, critical items and records

**Learning outcomes.**
1. Run the nonconformance process of ECSS-Q-ST-10-09C Rev.1: detection, recording, review board, disposition, corrective action, closure.
2. Classify a nonconformance as major or minor and choose a disposition (use as is, rework, repair, return, scrap).
3. Maintain a critical-item list (ECSS-Q-ST-10-04C) and track each item to closure.
4. Use alerts and lessons-learned systems, and explain why databases alone do not produce learning.
5. Specify the quality records and end item data package for a CubeSat flight model, including off-the-shelf items (ECSS-Q-ST-20-10C).

**Sections.**
- 15.1 Nonconformance control
  - 15.1.1 Recording and the NCR
  - 15.1.2 The nonconformance review board
  - 15.1.3 Dispositions and corrective action
  - 15.1.4 Tools: NCTS as an example
- 15.2 Critical items
- 15.3 Alerts
- 15.4 Lessons learned
- 15.5 Off-the-shelf items
- 15.6 Quality records and the end item data package
- 15.7 From test anomaly to operations anomaly: the link to O1
- 15.8 EOSAT-1: an NCR from the flatsat

**EOSAT-1 worked example.** NCR: the battery heater thermostat band found unable to fire in test (the real history recorded in `tcs.yaml` comments: ON +1 °C sat below the coldest reachable battery temperature; reconciled to ON +5 / OFF +10 °C) written up as an NCR with root cause, disposition (rework of configuration), corrective action and the lessons entry. Second NCR: the FDIR rule that latched SAFE on tick 1 because `aocs.wheels_enabled` is legitimately 0 before commissioning (`fdir.yaml` comment; fix: `min_phase: 6`). Method: ECSS-Q-ST-10-09C Rev.1 NCR fields; check: each NCR closed by verification evidence that exists in the configuration.

**Figures.**
- Fig 15.1 NCR lifecycle state diagram — `fig_d4_15_1_ncr_lifecycle.py`.
- Fig 15.2 Critical-item list burn-down to AR for EOSAT-1 — `fig_d4_15_2_cil_burndown.py`, data `analysis/data/eosat1_cil.yaml` (new, from Chapter 5).

**Analysis scripts.** None numerical.

**Problems.** (1) Write an NCR for a solder joint found cracked after vibration. (2) Disposition three NCRs and justify. (3) Design a lessons-learned practice for a 6-person team that avoids the problems in the NASA OIG review. (4) EIDP contents for a bought-in transceiver. (5) When does a test anomaly become an NCR? (6) Trace an NCR closed by "use as is" to the operations constraint it creates in O1's card set.

**Sources.** ECSS-Q-ST-10-09C-R1, ECSS-Q-ST-10-04C, ECSS-Q-ST-20C-R2, ECSS-Q-ST-20-10C, ESA-NCTS, NASA-OIG-IG-12-012.

**Estimated words.** 7 000.

### Chapter 16 — Tailoring product assurance for CubeSats

**Learning outcomes.**
1. Summarise the open evidence on CubeSat and small-satellite failure rates, its sources and its statistical limits.
2. Relate the dominant failure causes (power, communications, dead on arrival, insufficient system test) to PA activities.
3. Tailor the ECSS-Q branch for a CubeSat, keeping the activities whose evidence is strongest and stating what is dropped.
4. Compare redundancy and test time as ways of buying reliability, with numbers.
5. Write EOSAT-1's tailored PA requirements and defend them at a review.

**Sections.**
- 16.1 What the record shows
  - 16.1.1 Census studies: 2013 to 2019
  - 16.1.2 Survival analyses
  - 16.1.3 Causes and the dead-on-arrival problem
- 16.2 Limits of the evidence
- 16.3 What to keep, what to drop
- 16.4 Redundancy or test time?
- 16.5 The NASA small-satellite reliability initiative
- 16.6 EOSAT-1: tailored PA requirements

**EOSAT-1 worked example.** Redundancy vs test: the redundant architecture raises $R(3\,\mathrm{y})$ from 0.629 to 0.830 (H1) in the constant-rate model; the field data put most losses in the first months (H3). Compare (i) adding a second magnetometer (H1 contribution 0.026) and (ii) adding flatsat functional hours (Chapter 7 model) for the same cost. Tailoring matrix: each ECSS-Q standard in SOURCES.md → kept, tailored or dropped for EOSAT-1, with the evidence.

**Figures.**
- Fig 16.1 Census results over time (success fraction with intervals) from the open studies — `fig_d4_16_1_census.py`, data transcribed with source per point.
- Fig 16.2 Reliability bought per unit cost: redundancy vs test hours — `fig_d4_16_2_redundancy_vs_test.py`, inputs H1 and Chapter 7.

**Analysis scripts.** `analysis/16_redundancy_vs_test.py`.

**Problems.** (1) Reproduce the binomial analysis of Villela et al. for a supplied data set. (2) Write a tailoring matrix for a 1U educational CubeSat. (3) Argue for or against a redundant EPS on EOSAT-1 using H1 and H3. (4) What would a statistically meaningful study of reference-model use need, given Alanazi and Straub's sample? (5) Defend EOSAT-1's PA tailoring at a mock PDR. (6) Use the SSRI knowledge base to list three practices and the failure each addresses.

**Sources.** SWARTWOUT-2013, LANGER-BOUWMEESTER-2016, LANGER-ET-AL-2017, JACKLIN-2019, VILLELA-2019, KAMINSKIY-GSFC-2015, ALANAZI-STRAUB-2018, SSRI-KB, SSRI-TIM4, NASA-TM-2014-218261, ECSS-Q-ST-10C-R1.

**Estimated words.** 7 000.

---

## Appendices

- **A — Reliability mathematics reference** (distributions, χ² and binomial tables generated by script, cold-standby and k-of-n derivations). Script `analysis/A_tables.py`. 2 500 words.
- **B — EOSAT-1 FMECA and critical-item list** (full worksheet generated from `analysis/data/eosat1_fmeca.yaml`; printed summary, full table online). 2 000 words.
- **C — C2O tool validation cases** (RBD calculator, FMECA worksheet, derating checker: benchmark inputs, expected outputs, pass/fail). 2 000 words.
- **D — PA document templates** (PA plan outline, NCR form, DCL/DML/DPL headers, critical-item sheet), all original. 1 500 words.
- **E — Glossary and acronyms** (ECSS terms with NASA equivalents). 1 000 words.
- **F — Register of design-review findings** (added in drafting): D4-DR-01 to D4-DR-15 with analysis, options, recommendation and owner; findings of other volumes cited; provisional-to-final identifier map.

## Interfaces with other volumes

| Volume | D4 takes | D4 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Ch. 13 BOM and make/buy, Ch. 14 verification methods, Ch. 15 FMECA introduction, series/parallel/k-of-n, SPF list; UniSat-1 risk register | The full ECSS FMECA method, cold standby, prediction limits; reconciles D1's simplified severity scale with ECSS-Q-ST-30-02C |
| D2 *Space Systems Engineering* | Lifecycle, reviews, risk management (ECSS-M-ST-80C), requirements and allocation | Dependability and safety requirements, PA deliverables per review, reliability allocation |
| D3 *Space Environment* | Dose–depth curves, SEE environment, atomic oxygen and UV for materials | RHA process and radiation design margins applied to parts |
| D4 (this volume) | — | — |
| S1 *Structures* | Pressure-vessel and fracture-control practice, fastener data | Materials and process control (Q-70), stored-energy hazard |
| S2 *Thermal Control* | Unit temperature predictions and limits | Junction-temperature derating, outgassing and contamination limits |
| S3 *Power Systems* | Battery and cell design, protection circuits | Battery safety and screening requirements, PDM derating, EPS FMECA |
| S4 *Attitude Determination and Control* | Wheel and sensor architecture, single-string magnetometer rationale | Wheel/sensor reliability models, 3-of-4 and coverage, AOCS FMECA |
| S5 *Orbit Determination, Control and Propulsion* | Propulsion module design, propellant data | Pressure-vessel and propellant hazard analysis, inhibit design for propulsion |
| S6 *Onboard Computers and FPGAs* | OBC architecture, EDAC, watchdog | SEE mitigation requirements, cold-redundant OBC model, parts policy |
| S7 *Flight Software* | Software lifecycle (E-ST-40) | Software PA (Q-ST-80), criticality categories, upload control |
| S8 *Spacecraft Communications* | Transponder and antenna design | Command-link fault tree, RF inhibit requirements |
| P1 *Optical Payloads* | Cooled detector and optics contamination sensitivity | Contamination budget method, DML for the payload bay |
| P2 *RF Payloads* | High-power RF breakdown concerns | Parts derating for RF power devices |
| V1 *Assembly, Integration and Test* | Test campaign, anomaly handling in AIT | Workmanship standards, NCR process, burn-in and functional-test-time argument, EIDP |
| V2 *Launch Interfaces and Procurement* | Launch provider requirements, procurement contracts | Safety data package, CDS safety compliance, PA clauses for procurement |
| O1 *Spacecraft Mission Operations* | Anomaly reports, ARB (Ch. 11, 17), FDIR from the operator's side | FMECA-to-FDIR traceability, NCR-to-operations-constraint link, design lessons |
| O2 *Signals from Orbit* | — (no direct dependency) | — |
| O3 *Space Situational Awareness Analysis* | Disposal and collision context | Reliability of the disposal function (propulsion outside the mission-success chain) |
| L1 *Space Law, Licensing and Export* | Export control of rad-hard parts (ITAR/EAR) | Parts policy that avoids controlled parts where possible |
| L2 *Space Sustainability* | Passivation and disposal reliability requirements | Battery and pressurant passivation hazards, disposal-function reliability |

## Open questions for the author

1. **Reliability requirement.** Adopt $R(3\,\mathrm{y}) \ge 0.80$ (prediction basis, X1) as an EOSAT-1 requirement? H1 gives 0.830, so it closes with 0.03 margin on planning rates.
2. **Planning failure rates.** Use the C2O table in `design/configs/reliability_rates.yaml` (unverified by design) as the book's baseline, replacing rates with supplier or handbook values only in Chapter 4, or replace them throughout once MIL-HDBK-217F/FIDES are verified?
3. **Mission-success chain.** Is GPS outside the mission-success function (degradation to ground orbit determination and an undisciplined clock), and is the magnetometer inside it (loss ends magnetic desaturation)? Each choice moves H1 by about 0.02 (magnetometer out: 0.852; GPS in: 0.809).
4. **Parts policy.** Agree X5: EEE-INST-002 Level 2 for OBC, PDM and battery protection, Level 3 with upscreening elsewhere, for a 3-year mission?
5. **Hardware inhibits.** The configs model software inhibits (bootloader start, line defaults, propulsion arm code). Define the hardware inhibit chain (X8) here in D4, or in S3/S8?
6. **Pressurant and propellant.** `prop.yaml` names LMP-103S/ADN but no pressurant; adopt nitrogen (X7)?
7. **Tool ownership.** No `tools/TOOL_MAP.md` exists yet. Should D4 own `tools/c2o-rbd`, `tools/c2o-fmeca` and `tools/c2o-derate`, or should these be extracted from SpaceCDF's existing `reliability_model.py` and `fmeca.py` so that SpaceCDF and the book share one implementation?
8. **Handbook sources.** MIL-HDBK-217F Notice 2 and the FIDES guide could not be verified in this pass (search budget exhausted). Chapter 4 depends on them; confirm both may be cited as open (public-domain DoD handbook; FIDES free after registration) and allow a verification pass before drafting.
