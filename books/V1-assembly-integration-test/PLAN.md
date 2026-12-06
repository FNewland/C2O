# V1 — *Assembly, Integration and Test* — Research plan

Volume V1 of the open space book series. Author and editor: Franz Newland. Licence: CC BY 4.0.
Plan drafted 2026-12-01 against C2O commit 77a9368 (`sim/configs/eosat1/` unmodified).
Companion files: `SOURCES.md` (67 verified references, keys used below), `NUMBERS.md`, `EOSAT1_EXTENSIONS.md`
(`V1-Xnn`), `TOOLS.md`, `analysis/00_baseline_check.py`.

**Status 2026-12-04.** EOSAT-1's propulsion moved to an NPT30-I2-class iodine gridded-ion thruster
(`docs/compliance/EOSAT1_IODINE_BASELINE.md`). The chapters carry the new baseline (wet 12.378 kg, 0.82 kg unit, 0.378 kg
solid iodine, 1.10 kg unallocated, no pressure system, no loading operation); where this plan still names the former
monopropellant module, its propellant loading or its leak and proof tests, the chapters win (CHANGES.md 2026-12-04).

## Purpose and audience

The book teaches how a spacecraft that has passed its critical design review becomes a spacecraft that can be handed
to a launch provider and an operations team: how the verification is planned, how the hardware is assembled and
integrated, how it is tested against its environments, how anomalies and nonconformances are handled, and how the
evidence is reviewed and shipped. It is written for final-year undergraduates, graduate students and early-career
engineers who know basic spacecraft design (D1, *Concurrent Spacecraft Design*) and will work on, or lead, the AIT of a
small spacecraft, typically a university or start-up CubeSat.

It follows one spacecraft, EOSAT-1, from a box of qualified units to a spacecraft in its dispenser at the launch site,
and hands it to O1, *Spacecraft Mission Operations*, at separation. Each chapter teaches the method and the standard
behind it (ECSS first, with NASA equivalents named once), derives the numbers a test engineer uses, works an EOSAT-1
example from the frozen configuration, shows how the result is checked, and ends with problems. Volumes S1 and S2 own
the structural and thermal analyses; V1 owns the campaign, the facilities, the flow, and the derivation of test
levels that it shares with them.

The book makes one argument that a reader should be able to state at the end: the evidence that a spacecraft is ready
comes from a planned chain (requirement → method → model → test level → procedure → result → nonconformance → review),
and the software that runs the tests should be the software that will fly the mission, so that the chain does not
break at the hand-over to operations. The open simulator and MCS in `sim/` are used to show that reuse concretely.

**Structure.** Fifteen chapters in five parts plus six appendices, about 118 000 words as written (see "The book as written" below).

| Part | Chapters |
|---|---|
| I — Planning the evidence | 1 AIT in the life cycle · 2 Verification planning · 3 Model philosophy and test levels |
| II — The integration environment | 4 AIT flow and facilities · 5 Cleanliness, contamination and ESD · 6 Handling, storage and transport · 7 EGSE and test software |
| III — Testing the spacecraft | 8 Electrical integration and functional tests · 9 Mechanical tests · 10 Thermal vacuum, cycling and balance · 11 EMC, RF self-compatibility and magnetics · 12 Deployments, mass properties and alignment |
| IV — Proving the system and closing the loop | 13 End-to-end and system validation tests · 14 Anomalies, nonconformances, documentation and reviews |
| V — To the launch site | 15 Shipping, launch-site operations and hand-over |
| Appendices | A Test-level tool and its validation · B EOSAT-1 verification control document · C Test procedure and report templates · D Derivations · E Glossary (ECSS/NASA term pairs) · F Register of design-review findings (added in drafting) |

Each chapter file opens with a short paragraph and learning objectives and closes with a summary, problems and
references, as in O1.

---

## The book as written (review 2026-12-03)

The chapters win where they and this plan differ (drafting brief §9). The plan sections below are kept as the research
plan; this section records what was written.

| File | Title | Words |
|---|---|---|
| `00_front_matter.md` | Front matter: title page, how to use the book, EOSAT-1, numbers, findings, C2O tools, conventions | 1 674 |
| `01_ait_life_cycle.md` | 1 AIT in the Life Cycle | 6 449 |
| `02_verification_planning.md` | 2 Verification Planning | 6 977 |
| `03_model_philosophy_test_levels.md` | 3 Model Philosophy and Test Levels | 7 257 |
| `04_ait_flow_facilities.md` | 4 The AIT Flow and Facilities | 5 798 |
| `05_cleanliness_contamination_esd.md` | 5 Cleanliness, Contamination Control and ESD | 6 808 |
| `06_handling_storage_transport.md` | 6 Handling, Storage and Transport | 6 127 |
| `07_egse_test_software.md` | 7 EGSE and Test Software | 6 052 |
| `08_electrical_integration_functional_tests.md` | 8 Electrical Integration and Functional Tests | 6 798 |
| `09_mechanical_tests.md` | 9 Mechanical Test Campaign | 7 623 |
| `10_thermal_vacuum.md` | 10 Thermal Vacuum, Thermal Cycling and Thermal Balance | 7 548 |
| `11_emc_magnetics.md` | 11 EMC, RF Self-Compatibility and Magnetic Cleanliness | 6 145 |
| `12_deployments_mass_alignment.md` | 12 Deployments, Mass Properties and Alignment | 6 387 |
| `13_end_to_end_validation.md` | 13 End-to-End and System Validation Tests | 7 655 |
| `14_anomalies_nonconformances_reviews.md` | 14 Anomalies, Nonconformances, Documentation and Reviews | 7 031 |
| `15_shipping_launch_site_handover.md` | 15 Shipping, Launch-Site Operations and Hand-Over | 5 986 |
| `91_appendix_a_test_level_tool.md` | A The Test-Level Tool and Its Validation | 1 703 |
| `92_appendix_b_vcd.md` | B EOSAT-1 Verification Control Document | 1 827 |
| `93_appendix_c_templates.md` | C Templates for Test Documents | 1 984 |
| `94_appendix_d_derivations.md` | D Derivations (adds Doppler, BER demonstration, timer setting, SoC without charging) | 1 877 |
| `95_appendix_e_glossary.md` | E Glossary: ECSS Terms and Their NASA Equivalents | 2 290 |
| `96_appendix_f_design_review_register.md` | F Register of Design-Review Findings (V1-DR-01 to V1-DR-18) | 2 855 |
| `99_back_matter.md` | About This Book, Licence, Acknowledgement of Generative AI, Colophon | 1 566 |

**Deviations from the plan, as written.**

- Mass roll-up: 11.23 kg identified, 0.77 kg unallocated (series baseline) in place of 11.29 / 0.71 kg (NUMBERS H6.3,
  which adds a 0.06 kg catbed estimate); V1-DR-01.
- Ch. 1 outcome 4: no published small-mission AIT schedule share could be verified; the chapter uses the EOSAT-1
  schedule of Ch. 4 (22 of 85 working days environmental). Fig. 1.2 is the review chain on the Ch. 4 schedule and
  Fig. 1.3 the unit view (renumbered in review to follow first reference).
- Ch. 2: requirements held in `analysis/ch02_vcd_eosat1.py`, not a YAML data file; Table 2.1 (analysis–test pairs)
  added; Fig. 2.2 is the method tree and Fig. 2.3 the VCD matrix.
- Ch. 3: TVAC temperatures shown first with the V1-X06 ±10 °C rule, then corrected by V1-DR-04 and Ch. 10; OBC
  allowable range from S2 X1 (+65 °C), not the assumed +85 °C.
- Ch. 4: shaker result refined (6.02 kN 3σ random governs; 25.4 mm stroke limits the sine below 6.06 Hz). TVAC
  activity uses the Ch. 10 chamber time (144 h) since the review.
- Ch. 5: three worked examples (molecular budget, bake-out, ESD-test decision); bake-out amended to 60 °C battery-out
  (V1-DR-05).
- Ch. 6: GSE lifting treated separately from flight-structure KQ; propellant module assumed loaded and sealed by its
  supplier; V1-X18 battery storage SoC 50 %.
- Ch. 7: §7.4 added (procedure conversion); SVF and configuration control renumbered §7.5–7.6; Yamcs/COSMOS §7.7.
  The procedure was converted and audited statically, not run on the simulator.
- Ch. 8: power-on check against `power_budget.py` 22.6 W orbit average (not the 28.8 W sizing load); notional
  connector pin-out; V1-X19 bonding and isolation criteria.
- Ch. 9: one script `ch09_mechanical.py`; sine test returns to the baseline (V1-DR-12).
- Ch. 10: ±15 °C capped at allowable ranges, two-zone chamber, 22.0 h cycle from the network transient, 144 h for four
  cycles; supersedes NUMBERS H3.2, H4.7, H4.8 (V1-DR-04, 13, 14, 15).
- Ch. 11: uplink budget uses the configured cosecant atmospheric loss (39.7 dB margin, equal to S8 N3 and Ch. 13).
- Ch. 12: four worked examples; off-loading rig required (gravity torque nine times an illustrative spring).
- Ch. 13: software-upload worked example and script added; SVT coverage by per-step classification.
- Ch. 14: teaching anomaly is a constructed case and says so.
- Ch. 15: SoC figure and launch-timeline script added.
- Appendix F added (finding register); Appendix D extended to ten derivations.
- `tools/testlevels/` exists (built outside V1); Appendix A documents it and cross-checks it. `tools/vcd` and
  `tools/aitplan` are not built; the chapter scripts are their prototypes.

---

## Chapter 1 — AIT in the life cycle

**Learning outcomes.** The reader will be able to:
1. Place AIT in the ECSS Phase D and NASA Phase D, and on the right-hand side of the V-model, naming the reviews that
   open and close it (CDR, TRR, QR, AR, FRR/LRR, ORR).
2. State the outputs AIT owes to the launch provider (compliance data, inhibits, safety data) and to operations
   (validated database, procedures, baselines, as-built configuration).
3. Distinguish assembly, integration, verification, testing and validation, with the ECSS definitions.
4. Estimate the share of schedule and cost a small mission spends in AIT from published cases, and explain why
   compressing it moves risk into LEOP.

**Sections.**
- 1.1 From a qualified design to a flight-ready spacecraft
  - 1.1.1 What CDR hands over: the product baseline
  - 1.1.2 What AIT must produce
  - 1.1.3 What operations receives
- 1.2 Words that matter: assembly, integration, verification, validation, testing
- 1.3 Phase D in ECSS and NASA
  - 1.3.1 The review chain QR, AR, ORR, FRR, LRR
  - 1.3.2 Who decides: customer, launch provider, project
- 1.4 EOSAT-1 meets AIT
  - 1.4.1 The flight example in one page
  - 1.4.2 The units on the bench
  - 1.4.3 What was never tested on the simulator
- 1.5 Why AIT is where schedules slip

**EOSAT-1 worked example.** *The EOSAT-1 equipment list as an AIT inventory.* Inputs: every unit and its mass,
power and source in `subsystems/eps.yaml` (BPX 100 Wh, wings 2 × 0.120 m² cells, S-band 5/11 W), `payload.yaml`
(TriScape100 envelope, 5.5/2.4 W), `aocs.yaml` (4 × RW-0.03 class, magnetorquers 1.6 A·m², two star trackers),
`prop.yaml` (1.15 kg dry, 0.400 kg propellant), `tcs.yaml` network masses. Method: tabulate unit, supplier
document, heritage category (V1-X01), interfaces, first integration step. Check: masses sum against the 12.0 kg dry
budget (finds the 0.71 kg unallocated difference, NUMBERS H6.3; as written: 0.77 kg against 11.23 kg, the series baseline).

**Figures.**
- Fig. 1.1 V-model with the AIT half highlighted and the V1 chapter numbers on it. `figures/scripts/fig_v1_01_1_vmodel.py` (matplotlib boxes and arrows; no data).
- Fig. 1.2 EOSAT-1 exploded block view with unit callouts. `fig_v1_01_2_eosat1_units.py`, data from `geometry.yaml` (bus, panels, wings, antennas, star trackers, thruster positions).
- Fig. 1.3 Review chain timeline from CDR to ORR, with the documents each review needs. `fig_v1_01_3_reviews.py` (static data table in the script, sourced from ECSS-M-ST-10 and O1 Table 12.3).

**Analysis scripts.** `analysis/01_equipment_inventory.py` (reads subsystem YAMLs, writes the inventory table and mass roll-up).

**Problems (ideas).**
1. Classify ten activities from a real CubeSat log as assembly, integration, verification, validation or test.
2. For the EOSAT-1 unit list, mark which units the simulator can stand in for during AIT and which it cannot.
3. Using Klesh et al. on MarCO, list three AIT decisions that bought schedule and the risk each carried into flight.
4. Map the O1 ORR checklist (O1 Table 12.4) items to the AIT activity that produces each record.
5. Draft the AIT section of a Phase D plan for EOSAT-1 in 300 words, naming every review.
6. Explain, with the EOSAT-1 mass roll-up, why the mass-properties test cannot be planned until the unallocated mass is resolved.

**Sources.** ECSS-E-ST-10, ECSS-E-ST-10-02, ECSS-M-ST-10, NASA-SEH, NASA-SST-GUIDE, KLESH-2019, CDS-14.1.
**Words.** 5 500.

---

## Chapter 2 — Verification planning

**Learning outcomes.**
1. Assign a verification method (test, analysis, review of design, inspection; demonstration as a NASA method) to a
   requirement with written rationale, and choose the level and stage at which it is closed.
2. Build a verification control document (VCD) to the ECSS-E-ST-10-02 Annex B content and keep it as data.
3. Derive a verification matrix for a spacecraft from its requirements and identify coverage gaps.
4. Write the verification plan sections that a CDR and a TRR will check.
5. Explain how verification by similarity and heritage is argued and when it fails.

**Sections.**
- 2.1 Verification as a process
  - 2.1.1 Methods and their order of confidence
  - 2.1.2 Levels: equipment, subsystem, element, system
  - 2.1.3 Stages: qualification, acceptance, pre-launch, in-orbit
- 2.2 Choosing the method
  - 2.2.1 Decision logic and its pitfalls
  - 2.2.2 Similarity and heritage arguments
  - 2.2.3 When analysis needs a test to validate the model
- 2.3 The verification control document
  - 2.3.1 Fields and status codes
  - 2.3.2 The verification control board
  - 2.3.3 Close-out evidence
- 2.4 The verification plan and the AIT plan
- 2.5 EOSAT-1 verification matrix
  - 2.5.1 Thirty system requirements and their methods
  - 2.5.2 Coverage and gaps
- 2.6 Verification that continues in orbit: commissioning as the last stage

**EOSAT-1 worked example.** *VCD for 30 EOSAT-1 system requirements.* Inputs: requirements written from configured
values: wet mass ≤ 12.40 kg (`prop.yaml`); CDS envelope 100 × 226 × 366 mm (`geometry.yaml`); battery 100 Wh
(`eps.yaml`); EOL orbit-average generation > 28.8 W load (`eps.yaml` comment, `power_budget.py`); downlink rates 1/16/128
kbit/s (`ttc.yaml tm_rate_tiers`); S-band 2025.0/2200.0 MHz (`ttc.yaml`); FPA −15 °C held (`tcs.yaml fpa_envelope`);
wheel momentum 30 mN·m·s (`aocs.yaml`); separation timer 1800 s (`simulation.yaml`); residual dipole (`aocs.yaml`);
73 procedures validated (`procedure_index.yaml`). Method: `tools/vcd/`; assign method, level, stage, model (V1-X01);
coverage report. Check: every requirement has ≥ 1 method; every planned test traces to ≥ 1 requirement; reproduce D1
Ch. 14 UniSat-1 matrix as the tool's benchmark.

**Figures.**
- Fig. 2.1 Requirement → method → model → test → evidence chain, drawn as a flow. `fig_v1_02_1_chain.py`.
- Fig. 2.2 EOSAT-1 VCD coverage heat map (requirements × verification events). `fig_v1_02_2_vcd_matrix.py`, data `analysis/data/eosat1_requirements.yaml` via `tools/vcd`.
- Fig. 2.3 Method decision tree. `fig_v1_02_3_method_tree.py`.

**Analysis scripts.** `analysis/02_vcd_eosat1.py` (calls `tools/vcd`, writes the matrix and coverage numbers).

**Problems.**
1. Assign methods, levels and stages to twelve EOSAT-1 requirements and justify each in one sentence.
2. The thermal model has not been correlated: which TVAC verification items change status, and to what?
3. Write the similarity argument for the BPX battery on EOSAT-1's launch and identify the missing evidence.
4. Find the three coverage gaps planted in a supplied VCD extract.
5. Rewrite a vague requirement ("the spacecraft shall survive launch") so it can be verified, and give its method.
6. Decide which EOSAT-1 requirements close only in commissioning and name the O1 card that closes each.
7. Estimate the verification effort (person-days) by method for the 30 requirements using stated unit rates.

**Sources.** ECSS-E-ST-10-02, ECSS-E-HB-10-02, NASA-SEH, ECSS-E-ST-10-24, GSFC-STD-1000, CDS-14.1.
**Words.** 6 500.

---

## Chapter 3 — Model philosophy and test levels

**Learning outcomes.**
1. Choose a model philosophy (EM, STM, QM, PFM, FM, FlatSat, software validation facility) for a mission and justify
   it against cost, schedule and heritage category.
2. Derive qualification, acceptance and protoflight levels from a maximum predicted environment using ECSS-E-ST-10-03,
   GEVS and a launch provider's guide, and compute their grms, sweep times and margins.
3. Explain the statistical basis of a maximum predicted environment (P95/50) and of the +3 dB and 1.25 factors.
4. Use the test-level tool to produce an EOSAT-1 test specification and check it against published benchmarks.
5. Reconcile conflicting requirements from two standards and a launch provider and record the choice.

**Sections.**
- 3.1 Models and what each retires
  - 3.1.1 Development, engineering, qualification and flight models
  - 3.1.2 Protoflight: the CubeSat default
  - 3.1.3 The FlatSat and the software validation facility
  - 3.1.4 Heritage categories A–D
- 3.2 From environment to test level
  - 3.2.1 Maximum predicted environment and its statistics
  - 3.2.2 Qualification and acceptance margins
  - 3.2.3 Protoflight levels and durations
  - 3.2.4 Workmanship minimums
- 3.3 Three rule books for one spacecraft: ECSS-E-ST-10-03, GEVS, the launch provider
- 3.4 EOSAT-1 test specification
  - 3.4.1 Random vibration
  - 3.4.2 Sine and quasi-static
  - 3.4.3 Thermal vacuum and cycling
  - 3.4.4 What is not tested and why
- 3.5 The test-level tool

**EOSAT-1 worked examples.**
1. *Protoflight random level.* Inputs: SPX-RPUG Table 4-6 MPE (5.57 grms), GEVS Table 2.4-4 (6.8 grms), GEVS App. B
   envelope rule. Method: log-log PSD integration and envelope (`00_baseline_check.py` H1). Result 8.19 grms
   (V1-X03). Checks: published benchmarks 6.8/14.1/10.0/5.57 grms reproduced; envelope bounded by its parents
   (7.87–10.40 grms); comparison with D1's 9.6 grms teaching value.
2. *Model philosophy trade.* Inputs: unit heritage categories (V1-X01), schedule and cost assumptions stated in the
   chapter. Method: weighted trade of PFM-only, EM + PFM, QM + FM. Check: sensitivity of the ranking to the weights.

**Figures.**
- Fig. 3.1 Model philosophy options as model-flow diagrams. `fig_v1_03_1_models.py`.
- Fig. 3.2 Random PSDs on log-log axes: SpaceX MPE, MPE + 3 dB, GEVS workmanship, GEVS generalised qualification, EOSAT-1 envelope. `fig_v1_03_2_random_psd.py`, data from `tools/testlevels` YAMLs (break points in NUMBERS H1).
- Fig. 3.3 Temperature-range ladder: calculated → predicted → design → acceptance → qualification (drawn afresh from the definitions in ECSS-E-ST-31 §3.2). `fig_v1_03_3_temp_ladder.py`.

**Analysis scripts.** `analysis/00_baseline_check.py` (H1, H2); `analysis/03_test_spec_eosat1.py` (full specification table via `tools/testlevels`).

**Problems.**
1. Compute the grms of the GEVS generalised acceptance profile by hand and check against 10.0 grms.
2. A provider gives MPE at P95/50 from three flights; explain what P95/50 means and what the +3 dB covers.
3. Derive the EOSAT-1 level if the launch moved to a vehicle whose MPE is 7.0 grms flat 20–2000 Hz.
4. Show that +3 dB on a PSD multiplies grms by √2.
5. Compare the protoflight durations of GEVS, LSP-317 and SpaceX and state the fatigue argument for 1 min.
6. Build the model philosophy for a three-satellite constellation using GEVS App. B's advice.
7. For a unit qualified at 14.1 grms (TriScape100 datasheet), what information is missing to accept it on EOSAT-1 by similarity?

**Sources.** ECSS-E-ST-10-03, ECSS-E-HB-10-03, ECSS-E-ST-10-02, ECSS-E-ST-31, ECSS-E-ST-32-10, GEVS, NASA-STD-7001, NASA-STD-7002, NASA-HDBK-7005, NASA-STD-5001, SMC-S-016, MIL-STD-1540C, LSP-317, SPX-RPUG, SIMERA-TS100.
**Words.** 8 000.

---

## Chapter 4 — The AIT flow and facilities

**Learning outcomes.**
1. Draw an integration tree and an AIT flow for a CubeSat, with functional tests bracketing every environmental test.
2. Justify the order of environmental tests from the failure modes each reveals.
3. Compute an AIT schedule with a critical path and identify the facility bookings that drive it.
4. Specify the facilities (cleanroom, shaker, TVAC chamber, RF and magnetic facilities) by their required
   capabilities, and size a shaker from the test level and moving mass.
5. Plan the test team, roles (test conductor, quality, witness) and shift pattern for a campaign.

**Sections.**
- 4.1 Integration strategy
  - 4.1.1 Bottom-up, interface-risk first
  - 4.1.2 The integration tree for EOSAT-1
- 4.2 The test sequence and why it is in that order
- 4.3 Facilities
  - 4.3.1 Cleanroom and ESD-controlled area
  - 4.3.2 Vibration: shakers, slip tables, fixtures, test pods
  - 4.3.3 Thermal vacuum chambers
  - 4.3.4 RF, EMC and magnetic facilities
  - 4.3.5 Choosing an external test centre
- 4.4 People and roles in a test
- 4.5 Scheduling the campaign
  - 4.5.1 Durations and dependencies
  - 4.5.2 Critical path and float
  - 4.5.3 Margin in the schedule

**EOSAT-1 worked examples.**
1. *Shaker sizing.* Inputs: 3σ input 24.6 g (H1.8), moving mass 25 kg [ASSUMPTION in V1-X14], displacement 18.6 mm at
   5 Hz if sine is needed (H2.2). Method: F = m·a; stroke check. Result ≥ 6 kN, ≥ 25.4 mm p-p. Check: sine and random
   force demands computed separately; the larger governs.
2. *Campaign schedule.* Inputs: activity durations (stated assumptions), TVAC 4.4 days (H4.8). Method: CPM
   (`tools/aitplan` or `tools/vcd`). Check: forward and backward pass agree; total float of critical activities zero.

**Figures.**
- Fig. 4.1 EOSAT-1 integration tree. `fig_v1_04_1_integration_tree.py` (data `analysis/data/eosat1_integration.yaml`).
- Fig. 4.2 AIT flow with functional-test brackets (redrawn and EOSAT-1-specific; extends D1 Fig. 14.1). `fig_v1_04_2_ait_flow.py`.
- Fig. 4.3 Gantt chart with critical path. `fig_v1_04_3_gantt.py`.

**Analysis scripts.** `analysis/04_shaker_sizing.py`; `analysis/04_ait_schedule.py`.

**Problems.**
1. Reorder a supplied test sequence and justify each move by the failure mode it exposes.
2. Size a shaker for a 12U at 24 kg with a 9 kg dispenser at the EOSAT-1 level.
3. The TVAC chamber slips two weeks: recompute the critical path and propose a recovery.
4. Write the role card for a test conductor and for a quality witness.
5. List the facility capabilities to request from an external test centre for EOSAT-1, with numbers.
6. Estimate the cost of a two-week external campaign from stated day rates and compare with doing it in-house.

**Sources.** GEVS, ECSS-E-ST-10-03, ECSS-Q-ST-20-07, NASA-CUBESAT101, NASA-SST-GUIDE, SPX-RPUG.
**Words.** 6 500.

---

## Chapter 5 — Cleanliness, contamination control and ESD

**Learning outcomes.**
1. Write a contamination control plan for a small spacecraft with a cold optical payload, including budgets for
   particulate and molecular contamination.
2. Select materials using outgassing data (TML, CVCM) and explain the ECSS-Q-ST-70-02 and CDS limits.
3. Specify cleanroom class, garments, monitoring and access rules, and interpret particle fallout data.
4. Design an ESD control programme for integration (grounding, ionisation, humidity, packaging) and know when ECSS
   lets ESD testing be omitted.
5. Plan a bake-out and resolve conflicts with unit temperature limits.

**Sections.**
- 5.1 Why contamination matters to EOSAT-1
  - 5.1.1 The ocean-colour imager and its cold focal plane
  - 5.1.2 Molecular and particulate contamination
- 5.2 Materials and outgassing
- 5.3 Cleanrooms
  - 5.3.1 Classes and what they measure
  - 5.3.2 Behaviour, garments and access
  - 5.3.3 Monitoring and witness samples
- 5.4 The contamination control plan and budget
- 5.5 Bake-out
  - 5.5.1 Purpose and end criteria
  - 5.5.2 EOSAT-1: the battery problem
- 5.6 Electrostatic discharge
  - 5.6.1 How ESD damages electronics
  - 5.6.2 ESD-protected areas and handling
  - 5.6.3 ESD in the test chamber and on the launch pad

**EOSAT-1 worked examples.**
1. *Bake-out plan.* Inputs: LSP-317 70 °C ≥ 3 h (alt. 60 °C, 6 h); battery red-high 45 °C (`mcs/limits.yaml`);
   BPX discharge max 60 °C, charge max 45 °C [GS-BPX]. Method: margin table (H5). Result: −25 K against the red
   limit; battery-out bake plus separate battery bake (V1-X08). Check: same conclusion from the datasheet route and
   the MCS-limit route.
2. *Molecular deposit on the FPA window.* Inputs: FPA −15 °C (`tcs.yaml`), assumed outgassing source and view factor
   (stated). Method: first-order deposition estimate and comparison with an allowable transmission loss at 443 nm
   (`mission.yaml` band). Check: limiting case of zero view factor; dimensional check. Values labelled assumptions;
   P1 owns the optical allowable.

**Figures.**
- Fig. 5.1 Contamination sources and transport paths to the imager. `fig_v1_05_1_contam_paths.py`.
- Fig. 5.2 Bake-out temperature against unit limits (bar chart of limits vs 70/60 °C). `fig_v1_05_2_bakeout.py`, data from H5 JSON.
- Fig. 5.3 ESD-protected area layout. `fig_v1_05_3_epa.py`.

**Analysis scripts.** `analysis/05_bakeout_margins.py`; `analysis/05_molecular_deposit.py`.

**Problems.**
1. From the NASA outgassing database values supplied, accept or reject five materials against CDS 2.1.7.
2. Estimate how many particles of ≥ 5 µm settle on the aperture during 40 days in an ISO class 8 hangar, using a stated fallout rate.
3. Propose a bake-out for a spacecraft whose propellant tank is limited to 50 °C.
4. Explain why a cold focal plane is the last item to cool and the first to warm in a TVAC cycle.
5. Write the access rules for the integration room in eight lines.
6. Decide whether EOSAT-1 needs an ESD test under ECSS-E-ST-20 and justify it from the bus voltage.

**Sources.** ECSS-Q-ST-70-01, ECSS-Q-ST-70-02, ECSS-Q-ST-70-50, ECSS-E-ST-20, ECSS-E-ST-20-06, ECSS-Q-ST-20-08, CDS-14.1, LSP-317, GEVS (App. B §2.8), SPX-RPUG, GS-BPX; ISO 14644-1 further reading.
**Words.** 6 500.

---

## Chapter 6 — Handling, storage and transport

**Learning outcomes.**
1. Design and proof-load lifting and handling equipment using the ECSS hoisting factor.
2. Specify a transport container and its monitoring (temperature, humidity, shock) for a spacecraft with a lithium-ion
   battery and a propellant system.
3. Plan safe states and inhibits during handling (RBF pin, deployment switches, battery state of charge).
4. Explain from a published mishap why handling procedures need configuration checks and sign-offs.
5. Write a handling procedure for a hazardous operation.

**Sections.**
- 6.1 Mechanical ground support equipment
  - 6.1.1 Handling fixtures, dollies and rotation fixtures
  - 6.1.2 Lifting factors and proof tests
- 6.2 Safe states during AIT
  - 6.2.1 RBF pin and deployment switches
  - 6.2.2 Battery state of charge and storage
  - 6.2.3 Propellant and pressure systems
- 6.3 Storage
- 6.4 Transport
  - 6.4.1 Containers, purge and monitoring
  - 6.4.2 Lithium-ion batteries in transport
- 6.5 When handling goes wrong

**EOSAT-1 worked examples.**
1. *Lifting fixture proof load.* Inputs: wet mass 12.40 kg plus fixture (stated), hoisting factor 2 (ECSS-E-ST-32-10
   Table 4-2). Method: limit load × factor; bolt sizing check. Check: fail-safe case (factor 1 on sling-loss load).
2. *Transport loads.* Inputs: ECSS-E-ST-32-10 transport factors (2 local, 1.4 other), a stated container shock
   environment. Method: compare with the qualification random level. Check: transport is enveloped by test or not.

**Figures.**
- Fig. 6.1 Safe-state diagram (inhibits and their order) for EOSAT-1. `fig_v1_06_1_inhibits.py`, data from `simulation.yaml` separation timer and CDS 2.3.
- Fig. 6.2 Container monitoring trace (synthetic, labelled as such). `fig_v1_06_2_transport_log.py`.

**Analysis scripts.** `analysis/06_lifting_and_transport.py`.

**Problems.**
1. Size the proof load for a two-point lift of EOSAT-1 in a fixture of 6 kg.
2. Set the battery state of charge for three months' storage and justify it with the ECSS battery handbook.
3. Write a transport specification for a road trip of 600 km.
4. Draw the inhibit chain for EOSAT-1 with three RF inhibits (LSP-317).
5. Analyse a supplied handling-incident narrative for the missing configuration check.

**Sources.** ECSS-Q-ST-20-08, ECSS-E-ST-32-10, ECSS-E-HB-20-02, ECSS-E-ST-35, CDS-14.1, LSP-317, GS-BPX. (NOAA-N Prime mishap report to be verified before use; SOURCES.md "Not yet verified".)
**Words.** 5 000.

---

## Chapter 7 — EGSE and test software

**Learning outcomes.**
1. Describe the EGSE of a small spacecraft (power and battery SCOE, umbilical, RF SCOE, check-out terminal, special
   checkout equipment) and draw its block diagram.
2. Explain why the test database and procedures should be the operations database and procedures, and what it takes
   to make that true.
3. Configure the open MCS of `sim/` as a check-out terminal: database, limit sets, procedure runner, archive.
4. Write an automated test procedure with step verification and generate a test report from the archive.
5. Put test software under configuration control and validate it before it is used on flight hardware.

**Sections.**
- 7.1 What EGSE does
  - 7.1.1 Power, umbilical and RF special check-out equipment
  - 7.1.2 The check-out terminal
- 7.2 One database, one language
  - 7.2.1 ECSS-E-ST-70-32 and test-as-you-fly
  - 7.2.2 XTCE and moving a database between tools
- 7.3 The open MCS as EGSE
  - 7.3.1 Commanding and verification
  - 7.3.2 Monitoring, limits and the AIT limit set
  - 7.3.3 The procedure runner
  - 7.3.4 Archive and test reports
- 7.4 The simulator as software validation facility
- 7.5 Configuration control of test software
- 7.6 Other open tools: Yamcs and COSMOS

**EOSAT-1 worked examples.**
1. *A functional test as a procedure.* Inputs: commissioning procedure `procedures/commissioning/eps_checkout.md`
   (COM-001), TC catalogue entries it uses, HK structures. Method: convert to `procedure_runner` steps, run on the
   simulator, generate the report with `tm_report.py`. Check: `procedure_audit.py` returns no unresolved TC/TM.
2. *AIT limit set.* Inputs: `mcs/limits.yaml` battery and OBC bands; TVAC plateaus (H3). Method: derive a test-mode
   limit set (V1-X15). Check: every TVAC plateau value lies inside the test-mode red band and outside the flight band
   only where intended.

**Figures.**
- Fig. 7.1 EGSE block diagram for EOSAT-1 (SCOEs, umbilical, MCS, simulator, `smo-link`). `fig_v1_07_1_egse.py`.
- Fig. 7.2 Data flow from TC to report (MCS modules named). `fig_v1_07_2_dataflow.py`.
- Fig. 7.3 Screenshot-free procedure listing rendered from the YAML/Markdown procedure. `fig_v1_07_3_procedure.py`.

**Analysis scripts.** `analysis/07_procedure_conversion.py` (wraps `procedure_audit.py` and the runner in dry-run mode); `analysis/07_ait_limits.py`.

**Problems.**
1. Draw the EGSE for a spacecraft without an umbilical, testing only over RF.
2. Export the EOSAT-1 database to XTCE and list three fields another tool would need that XTCE does not carry.
3. Write a procedure that checks the wheel speed response to a commanded torque and define its pass criteria.
4. Explain how a test result can be invalidated by an unrecorded change to the test software.
5. Compare the MCS of `sim/` with Yamcs and COSMOS as EGSE for a university team.
6. Propose the archive retention and naming rules for a TVAC campaign.

**Sources.** ECSS-E-ST-70, ECSS-E-ST-70-32, ECSS-E-ST-70-41, ECSS-M-ST-40, CCSDS-133, CCSDS-132, CCSDS-660, YAMCS-MDB, OPENC3-DOCS, GSFC-STD-1000.
**Words.** 7 500.

---

## Chapter 8 — Electrical integration and functional tests

**Learning outcomes.**
1. Plan and perform safe-to-mate checks (pin-by-pin resistance, isolation, signal levels) with a break-out box.
2. Run bonding, isolation and power-on tests and interpret their results against the design.
3. Design a comprehensive performance test (CPT) and a reduced functional test, and decide when each is run.
4. Reuse commissioning procedures as system functional tests and show what each verifies.
5. Plan FDIR tests and failure-free operating hours for a CubeSat.

**Sections.**
- 8.1 Before the first mate
  - 8.1.1 Harness checks
  - 8.1.2 Safe-to-mate
- 8.2 Bonding, grounding and isolation
- 8.3 First power-on and sequential power-up
- 8.4 Functional and performance tests
  - 8.4.1 CPT, LPT and RFT
  - 8.4.2 From commissioning cards to system tests
  - 8.4.3 Performance tests by subsystem
- 8.5 FDIR and fault-injection tests
- 8.6 Flight software loading and configuration
- 8.7 Operating hours and burn-in

**EOSAT-1 worked examples.**
1. *Power-on current profile.* Inputs: line powers in `eps.yaml` (OBC 6 W, RX 1.5 W, TX 5/11 W, payload 2.4/5.5 W,
   cooler 15 W), AOCS mode powers (`aocs.yaml` modes), bus 28.8 V nominal. Method: sequential power-on as in LEOP-007,
   expected current steps; compare with simulator telemetry. Check: sum against `power_budget.py` nominal load 28.8 W.
2. *CPT design.* Inputs: the 13 commissioning procedures and their verification parameters. Method: map each step to a
   requirement in the VCD (Ch. 2) and to a test duration. Check: coverage report from `tools/vcd`.

**Figures.**
- Fig. 8.1 Safe-to-mate break-out box set-up. `fig_v1_08_1_safe_to_mate.py`.
- Fig. 8.2 Expected bus current steps during sequential power-on. `fig_v1_08_2_power_on.py`, data `eps.yaml`, `aocs.yaml`.
- Fig. 8.3 CPT coverage matrix. `fig_v1_08_3_cpt.py`, data from `tools/vcd`.

**Analysis scripts.** `analysis/08_power_on_profile.py`; `analysis/08_cpt_coverage.py`.

**Problems.**
1. Write the safe-to-mate table for the S-band radio connector from a supplied pin-out.
2. Predict the bus current after each LEOP-007 step and the tolerance band for pass/fail.
3. Choose which commissioning steps cannot be run on the ground and say why.
4. Design a fault-injection test for the under-voltage load shed and state what it may not do to flight hardware.
5. Estimate operating hours accumulated across the campaign and compare with the GEVS App. B suggestion.
6. A CPT takes 9 h; design an LPT under 2 h that still detects a broken harness.

**Sources.** GEVS (2.3, App. B), GSFC-STD-1000, ECSS-E-ST-20, ECSS-E-ST-10-03, ECSS-E-ST-10-24, ECSS-E-ST-70-41, ECSS-E-ST-35.
**Words.** 7 000.

---

## Chapter 9 — Mechanical test campaign

**Learning outcomes.**
1. Specify and run sine, random and (if needed) shock tests on a CubeSat in its dispenser, including control strategy,
   accelerometer locations, abort limits and notching.
2. Compute grms, displacement and force demands, and SDOF responses by Miles' equation.
3. Use low-level signature sweeps to detect damage (frequency and amplitude shift criteria).
4. Verify power and RF inhibits during vibration, as launch providers require.
5. Decide when a vibration failure requires rework and what retest the rework triggers.

**Sections.**
- 9.1 The launch environment as a test
- 9.2 Test set-up
  - 9.2.1 Fixture, test pod and dispenser
  - 9.2.2 Control and response accelerometers
  - 9.2.3 Abort and notching rules
- 9.3 Low-level signature sweeps
- 9.4 Sine vibration
- 9.5 Random vibration
  - 9.5.1 Running the profile
  - 9.5.2 Responses and Miles' equation
- 9.6 Quasi-static and shock
- 9.7 Inhibits under vibration
- 9.8 After a failure: rework and retest

**EOSAT-1 worked examples.**
1. *EOSAT-1 random test.* Inputs: 8.19 grms envelope (H1.5), test duration 1 min/axis, S1's first mode `[EXTENSION
   placeholder until S1]`. Method: profile, control tolerances, Miles' response at the first mode with Q = 10. Check:
   numerical SDOF integration against Miles.
2. *Signature sweep acceptance.* Inputs: SPX-RPUG Table 6-3 criteria (< 10 % frequency, < 30 % amplitude). Method:
   compare synthetic pre/post transfer functions (labelled synthetic). Check: criteria applied to a known 8 % shift.
3. *Sine displacement limit.* Inputs: 1.5 g lateral × 1.25, stroke 12.7 mm (H2.2, H2.3). Method: crossover.
   Check: v/ω route.

**Figures.**
- Fig. 9.1 Test configuration on a slip table with accelerometer map. `fig_v1_09_1_setup.py`.
- Fig. 9.2 Random profile with tolerance bands and abort lines. `fig_v1_09_2_random_tol.py`, data H1.
- Fig. 9.3 Pre/post signature overlay (synthetic SDOF). `fig_v1_09_3_signature.py`.
- Fig. 9.4 Sine profile with displacement-limited segment. `fig_v1_09_4_sine.py`, data H2.

**Analysis scripts.** `analysis/09_random_response.py` (Miles and numerical SDOF); `analysis/09_signature_shift.py`.

**Problems.**
1. Compute the response grms of a 200 Hz, Q = 10 mode under the EOSAT-1 envelope.
2. Decide whether EOSAT-1 needs a sine test if S1 reports f₁ = 135 Hz.
3. The post-test sweep shows f₁ down 12 %: list the investigation steps and the retest.
4. Explain why force limiting rarely helps CubeSats (GEVS App. B) with an impedance argument.
5. Derive the SRS check that lets LSP-317 waive the shock test.
6. Design the power-inhibit monitoring for a vibration test of a spacecraft that is powered off.

**Sources.** GEVS, ECSS-E-ST-10-03, ECSS-E-HB-32-26, ECSS-E-HB-32-25, ECSS-E-ST-32-11, ECSS-E-ST-32-10, NASA-STD-7001, NASA-STD-7003, NASA-HDBK-7004, NASA-HDBK-7005, GORDON-KERN-2015, KOLAINI-2023, NASA-PT-TE-1413, NASA-PT-TE-1408A, LSP-317, SPX-RPUG, CDS-14.1.
**Words.** 8 000.

---

## Chapter 10 — Thermal vacuum, thermal cycling and thermal balance

**Learning outcomes.**
1. Derive TVAC test temperatures per unit from predicted ranges and margins (ECSS-E-ST-31, ECSS-E-ST-10-03, GEVS) and
   identify the unit that governs each plateau.
2. Plan cycles, transition rates, dwell and stabilisation criteria, and estimate chamber time.
3. Estimate the spacecraft's thermal time constant in a chamber and choose shroud and baseplate strategies.
4. Plan a thermal balance test that gives S2 the data to correlate its model.
5. Combine bake-out, balance and cycling into one chamber run.

**Sections.**
- 10.1 What TVAC finds that nothing else does
- 10.2 Test temperatures
  - 10.2.1 From calculated to qualification ranges
  - 10.2.2 Governing units and plateau targets
  - 10.2.3 Non-operating and switch-on tests
- 10.3 Cycles, rates and dwell
- 10.4 The chamber
  - 10.4.1 Shroud, baseplate and heaters
  - 10.4.2 Instrumentation
  - 10.4.3 Time constants
- 10.5 Thermal balance
- 10.6 A single chamber run for EOSAT-1

**EOSAT-1 worked examples.**
1. *Plateaus.* Inputs: predicted ranges battery +5…+22, OBC −12.6…+33 °C (V1-X06); BPX limits; MCS limits; heater
   set points (`tcs.yaml`). Method: GEVS ± 10 °C; margin tables (H3). Results: battery −5…+32 °C (cold below charge
   limit by 5 K), OBC −22.6…+43 °C (2.6 K below MCS red). Check: ECSS route (acceptance ± 5, qualification ± 5) gives
   the same plateaus.
2. *Time constant and chamber time.* Inputs: `tcs.yaml` nodes and surfaces. Method: τ = C/(4σεAT³) = 2.15 h; ODE
   settling 4.57 h (H4.4, H4.5); campaign 4.4 days (H4.8). Check: linear estimate within 3 % of the nonlinear ODE.
3. *Pre-test prediction on the simulator.* Inputs: thermal network, chamber boundary conditions replacing orbit
   fluxes `[proposed simulator feature]`. Method: run `thermal_network.py` with fixed shroud/baseplate temperatures.
   Check: steady state against hand balance.

**Figures.**
- Fig. 10.1 TVAC profile with plateaus, functional tests and the governing unit at each. `fig_v1_10_1_profile.py`, data H3/H4.
- Fig. 10.2 Unit ranges and test temperatures (horizontal bars). `fig_v1_10_2_unit_ranges.py`.
- Fig. 10.3 Radiative settling curve, nonlinear vs linear. `fig_v1_10_3_settling.py`.

**Analysis scripts.** `analysis/00_baseline_check.py` (H3, H4); `analysis/10_tvac_plan.py` (per-unit table for all published thermistors 0x0400–0x0409).

**Problems.**
1. Derive the imager plateaus from the TriScape100 ratings and a predicted range you justify.
2. Compute the cycle time with a 3 °C/min chamber and say what limits the rate in practice.
3. The battery heater fails open at the cold plateau: what do you do, and what does the procedure say?
4. Design a two-case thermal balance test and list the measurements S2 needs.
5. Show the effect of a conductive baseplate (G = 2 W/K) on the time constant.
6. Combine bake-out, balance and four cycles into a run under five days.

**Sources.** ECSS-E-ST-31, ECSS-E-ST-10-03, ECSS-E-HB-10-03, GEVS (2.6, App. B), LSP-317, SPX-RPUG, GS-BPX, SIMERA-TS100, HENNINGER-1984.
**Words.** 7 500.

---

## Chapter 11 — EMC, RF self-compatibility and magnetic cleanliness

**Learning outcomes.**
1. Select the EMC tests a CubeSat needs (card-level ripple, self-compatibility, receiver desense) from GEVS App. B and
   ECSS-E-ST-20-07, and explain why most MIL-STD-461 tests apply at card level.
2. Plan and evaluate a receiver desensitisation test against the uplink threshold from the link budget.
3. Measure a spacecraft's magnetic dipole and relate it to attitude disturbance torques.
4. Interpret conducted and radiated emission measurements against tailored limits.

**Sections.**
- 11.1 EMC for a small spacecraft
- 11.2 Card-level measurements
- 11.3 Self-compatibility
  - 11.3.1 Receiver desensitisation
  - 11.3.2 Transmitter-on susceptibility
- 11.4 Launch-provider EMC requirements
- 11.5 Magnetic cleanliness
  - 11.5.1 Sources of spacecraft magnetism
  - 11.5.2 Dipole measurement
  - 11.5.3 From dipole to disturbance torque

**EOSAT-1 worked examples.**
1. *Receiver desense margin.* Inputs: uplink 2025.0 MHz (`ttc.yaml`), receiver threshold and station EIRP from the link
   budget (`link_budget_ladder.py`, `planning/ground_stations.yaml`). Method: allowable in-band noise at the antenna
   port. Check: margin reproduces the configured link margin when the noise is zero.
2. *Dipole.* Inputs: residual dipole 0.0112 A·m² (`aocs.yaml`). Method: field at 1 m, 2.24 nT (H6.5); torque at 30 and
   50 µT. Check: equatorial value half the axial; torque against `aocs.yaml` disturbance comment.

**Figures.**
- Fig. 11.1 Self-compatibility test set-up. `fig_v1_11_1_desense.py`.
- Fig. 11.2 Dipole field vs distance with a facility noise floor. `fig_v1_11_2_dipole.py`, data H6.
- Fig. 11.3 Ripple measurement example (synthetic). `fig_v1_11_3_ripple.py`.

**Analysis scripts.** `analysis/11_desense_margin.py`; `analysis/11_dipole.py`.

**Problems.**
1. Scale the GEVS 200 mV ripple recommendation to a 28.8 V bus and argue for or against the scaling.
2. Compute the minimum distance at which a 1 nT magnetometer resolves EOSAT-1's dipole.
3. Identify the most emissive modes of EOSAT-1 from its power lines.
4. A launch provider asks for 6 dB EMISM by test: what does that mean for EOSAT-1, which launches unpowered?
5. Design a dipole compensation using a small permanent magnet and state its risks.

**Sources.** ECSS-E-ST-20-07, ECSS-E-HB-20-07, ECSS-E-ST-20, MIL-STD-461G, GEVS (2.5, App. B), CDS-14.1, SPX-RPUG, ENDUROSAT-SBAND.
**Words.** 6 000.

---

## Chapter 12 — Deployments, mass properties and alignment

**Learning outcomes.**
1. Plan deployment tests with gravity off-loading and define pass criteria from the mechanism requirements.
2. Measure mass, centre of gravity and inertia, and compare with dispenser limits.
3. Plan alignment measurements for star trackers and the imager and track alignment through the campaign.
4. Verify deployment timers and inhibits against the CubeSat Design Specification.

**Sections.**
- 12.1 Deployments
  - 12.1.1 Wings, antennas and their release devices
  - 12.1.2 Off-loading and the limits of ground tests
  - 12.1.3 Timers and inhibits
- 12.2 Mass properties
  - 12.2.1 Mass, CG and inertia measurement
  - 12.2.2 Dispenser limits and the EOSAT-1 mass case
- 12.3 Alignment
- 12.4 Physical configuration audit

**EOSAT-1 worked examples.**
1. *Mass case.* Inputs: wet 12.40 kg, CDS 6U 12.00 kg (H6.1, H6.2), thermal-network roll-up 11.29 kg (H6.3).
   Method: compare; propose actions (V1-X12). Check: independent bookkeeping routes disagree by 0.71 kg, which is the
   finding.
2. *Wing deployment test.* Inputs: `eps.yaml wing_deploy_time_s` 30 s, `eps.wing_status` bits (`geometry.yaml`),
   `simulation.yaml` separation timer 1800 s. Method: test sequence and pass criteria (V1-X13). Check: sequence
   against CDS 2.4.4 (≥ 30 min).

**Figures.**
- Fig. 12.1 Off-loading rig concept for a two-panel wing. `fig_v1_12_1_offload.py`.
- Fig. 12.2 CG box in CDS axes with EOSAT-1 axis mapping. `fig_v1_12_2_cg_box.py`, data CDS Table 2, `geometry.yaml`.
- Fig. 12.3 Alignment chain: cube mirror to star tracker to imager boresight. `fig_v1_12_3_alignment.py`, data `geometry.yaml`.

**Analysis scripts.** `analysis/12_mass_properties.py`; `analysis/12_deployment_timeline.py`.

**Problems.**
1. Compute the CG shift if the propellant (0.400 kg) sits at the thruster end of the module.
2. Design an off-loading rig and estimate its residual friction torque.
3. Plan the alignment measurement points and their required accuracy for a 0.02° pointing sigma (`aocs.yaml` NOMINAL).
4. Write the inhibit verification procedure for the 30 min deployment timer.
5. Explain why inertia is measured in launch configuration and how the deployed value is then derived.

**Sources.** ECSS-E-ST-33-01, ECSS-E-ST-10-09, ECSS-Q-ST-20, CDS-14.1, CDS-6U, GEVS (2.4.5, 2.4.7, App. B), ENDUROSAT-6UDSA.
**Words.** 6 000.

---

## Chapter 13 — End-to-end and system validation tests

**Learning outcomes.**
1. Plan an RF compatibility test between the spacecraft and a ground station (frequencies, modulation, rates,
   Doppler, levels) using CCSDS RF standards.
2. Run a system validation test in which the operations team commands the flight spacecraft with its own procedures.
3. Design mission simulations ("day in the life") on the flight hardware and on the simulator, and know what each
   validates.
4. State what remains unvalidated at launch and plan its first in-orbit check with O1.

**Sections.**
- 13.1 What end-to-end means
- 13.2 RF compatibility with the ground segment
  - 13.2.1 Test configuration and levels
  - 13.2.2 Rate ladder and modulation
  - 13.2.3 Doppler and acquisition
- 13.3 System validation tests with the operations team
- 13.4 Mission simulations on hardware
- 13.5 Software upload rehearsal
- 13.6 What only orbit can validate

**EOSAT-1 worked examples.**
1. *RF compatibility test matrix.* Inputs: 2025.0/2200.0 MHz, rates 1/16/128 kbit/s and modulations (`ttc.yaml
   tm_rate_tiers`), station G/T values (`planning/ground_stations.yaml`), Doppler range from orbit (`orbit.yaml`).
   Method: test points across rate × level × Doppler offset; expected BER via `smo-rfsim`. Check: maximum Doppler
   against v·f/c with v from 513 km circular orbit.
2. *System validation test.* Inputs: LEOP cards LEOP-001 to LEOP-007, the silent-pass rule (O1 Ch. 14). Method: run
   the cards against the PFM through the MCS and `smo-link`. Check: the O1 ORR checklist lines 2 and 5 are closed.

**Figures.**
- Fig. 13.1 End-to-end test configuration (spacecraft, RF SCOE or station, MCS, archive). `fig_v1_13_1_e2e.py`.
- Fig. 13.2 Doppler profile for a pass and the test offsets. `fig_v1_13_2_doppler.py`, data `orbit.yaml` via `smo_common.orbit`.

**Analysis scripts.** `analysis/13_rf_test_matrix.py`; `analysis/13_doppler.py`.

**Problems.**
1. Compute the maximum Doppler shift and rate on the 2200 MHz downlink for a pass at Svalbard.
2. Design the test points to show the 128 kbit/s rung closes at 10° elevation.
3. List the products the operations team validates in an SVT and the evidence for each.
4. Explain three faults an end-to-end test finds that unit tests cannot (O1 §13.2.2 gives examples).
5. Plan the software-upload rehearsal and its abort criteria.

**Sources.** CCSDS-401, CCSDS-132, CCSDS-133, ECSS-E-ST-50-05, ECSS-E-ST-70, GSFC-STD-1000, GEVS (2.9, App. B), ENDUROSAT-SBAND.
**Words.** 6 500.

---

## Chapter 14 — Anomalies, nonconformances, documentation and reviews

**Learning outcomes.**
1. Raise, investigate and disposition a test anomaly and a nonconformance under ECSS-Q-ST-10-09, including root
   cause and corrective action.
2. Apply retest rules after rework (GEVS 2.4.2.8 and the TVAC rework table).
3. Write test specifications, procedures and reports to the ECSS DRDs, and assemble an end-item data package.
4. Prepare and run a test readiness review, a qualification review and an acceptance review for a CubeSat.
5. Keep the as-built configuration and explain the physical and functional configuration audits.

**Sections.**
- 14.1 Anomalies during test
  - 14.1.1 Stop, safe, record
  - 14.1.2 Investigation and root cause
- 14.2 Nonconformance control
  - 14.2.1 Review boards and dispositions
  - 14.2.2 Rework and retest
- 14.3 Test documentation
  - 14.3.1 Specification, procedure, report
  - 14.3.2 As-run records and deviations
- 14.4 Configuration and the as-built record
- 14.5 Reviews
  - 14.5.1 Test readiness review
  - 14.5.2 Post-test review
  - 14.5.3 Qualification and acceptance reviews
- 14.6 Reviews for a small team

**EOSAT-1 worked examples.**
1. *A TVAC anomaly.* Inputs: an injected OBC watchdog reset at the cold plateau, replayed on the simulator
   (`failure_manager`, instructor recorder) with telemetry from the archive. Method: anomaly report, fault tree, NCR,
   disposition, retest per the GEVS TVAC rework rule (unit removed from the system, repaired, at least 6 unit cycles,
   then at least 2 further system cycles). Check: the
   retest restores the 12-cycle workmanship count (GEVS Table 2.6-1 note 1) or the shortfall is waived explicitly.
2. *TRR package.* Inputs: VCD status (Ch. 2), procedure audit report, facility certificates. Method: checklist.
   Check: every TRR item answered with a record.

**Figures.**
- Fig. 14.1 Anomaly and NCR flow with decision points. `fig_v1_14_1_ncr_flow.py`.
- Fig. 14.2 Fault tree for the example anomaly. `fig_v1_14_2_fault_tree.py`.
- Fig. 14.3 Document tree for AIT (spec, plan, procedure, report, EIDP). `fig_v1_14_3_documents.py`.

**Analysis scripts.** `analysis/14_retest_cycles.py` (applies the GEVS rework rules to a test history).

**Problems.**
1. Write the NCR for a connector found with a bent pin after vibration and propose a disposition.
2. A unit is reworked after system TVAC: compute the cycles it needs before reinstallation.
3. Review a supplied test report and list the missing DRD content.
4. Prepare a TRR agenda and pass criteria for the EOSAT-1 random vibration test.
5. Explain why "it passed on retest" does not close an anomaly.
6. Decide which open NCRs may remain at acceptance and who must sign.

**Sources.** ECSS-Q-ST-10-09, ECSS-Q-ST-20, ECSS-M-ST-40, ECSS-M-ST-10, ECSS-M-ST-10-01, ECSS-E-ST-10-02, ECSS-E-ST-10-03, ECSS-Q-ST-20-07, GEVS, NASA-SST-GUIDE, KLESH-2019.
**Words.** 7 000.

---

## Chapter 15 — Shipping, launch-site operations and hand-over

**Learning outcomes.**
1. Plan the shipment of a CubeSat with a lithium-ion battery and a propellant system.
2. Integrate a CubeSat into its dispenser and run the final checks (RBF, switches, state of charge, inhibits).
3. Write the launch-site timeline and identify hazardous operations.
4. Prepare the hand-over package to operations and close the AIT phase.

**Sections.**
- 15.1 Pre-shipment review
- 15.2 Shipping
- 15.3 Launch-site operations
  - 15.3.1 Receiving inspection and functional check
  - 15.3.2 Battery charge and final configuration
  - 15.3.3 Dispenser integration
  - 15.3.4 Propellant and pressurant (if loaded at the site)
- 15.4 Inhibits and the last look
- 15.5 Hand-over to operations
  - 15.5.1 The configuration that flies
  - 15.5.2 Baselines for commissioning
  - 15.5.3 What the operations team should know about the tests

**EOSAT-1 worked examples.**
1. *Battery state of charge at launch.* Inputs: BPX 100 Wh (`eps.yaml`), simulator LEOP initial SoC 90 %
   (`simulation.yaml eps.initial.soc_pct`, O1 Ch. 14), stated self-discharge and time from integration to launch.
   Method: SoC budget to separation. Check: against the minimum SoC for LEOP from O1.
2. *Launch-site timeline.* Inputs: SPX-RPUG processing environments (Table 4-12, 45 days facility phase), integration
   steps. Method: timeline with hold points. Check: every hazardous step has a procedure and a safe state.

**Figures.**
- Fig. 15.1 Launch-site timeline. `fig_v1_15_1_launch_site.py`.
- Fig. 15.2 Hand-over contents mapped to O1 chapters. `fig_v1_15_2_handover.py`.

**Analysis scripts.** `analysis/15_soc_budget.py`.

**Problems.**
1. Compute the SoC at separation after 60 days in the dispenser with a stated quiescent drain.
2. Write the dispenser integration checklist from CDS-6U Appendix C topics.
3. Identify the inhibits that are verified at the site and those only by analysis.
4. Prepare the AIT-to-operations hand-over list and map each item to an O1 chapter.
5. Explain how the CDS RF timing deviation (V1-X16) is closed before shipment.

**Sources.** ECSS-Q-ST-20-08, ECSS-E-HB-20-02, ECSS-E-ST-35, CDS-14.1, CDS-6U, LSP-317, SPX-RPUG, NASA-CUBESAT101, GS-BPX.
**Words.** 5 500.

---

## Appendices

- **A. The test-level tool and its validation** (`tools/testlevels`): CLI, input files, and the benchmark cases (GEVS
  Tables 2.4-3/2.4-4, SPX-RPUG Table 4-6, D1 Ch. 14 values) with results. 2 500 words.
- **B. EOSAT-1 verification control document** (`tools/vcd` output): 30 system requirements with methods, levels,
  stages, events and status at AR. 1 500 words + table.
- **C. Templates**: test procedure, test report, NCR, TRR checklist, as-run log, adapted from ECSS DRD content (not
  copied). 2 000 words.
- **D. Derivations**: PSD integration on log-log segments; +3 dB = ×2 PSD = ×√2 grms; Miles' equation; sine
  crossover; radiative time constant and settling; dipole field and torque. 3 000 words.
- **E. Glossary**: ECSS terms with NASA equivalents (e.g. protoflight; acceptance margin; comprehensive performance
  test vs full functional test; reduced functional test vs limited performance test). 2 000 words.
- **F. Register of design-review findings** (added in drafting): the eighteen findings V1-DR-01 to V1-DR-18 with
  owners, options and recommendations, and the chapters that develop each.

Front and back matter: as in the drafting brief §7, modelled on O1. ≈ 2 500 words.

**Estimated total.** Chapters 99 000 words (sum of chapter estimates) + appendices 11 000 + front/back 2 500 ≈ 112 500;
target after editing 100 000–115 000.

---

## Interfaces with other volumes

| Vol. | V1 takes | V1 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | V-model, ATIR(D) methods, representative test levels (Ch. 14), BOM and make/buy (Ch. 13), FMECA (Ch. 15) | Launcher-derived EOSAT-1 levels (8.19 grms vs D1's 9.6 grms teaching value); a fuller test sequence; note for D1's next edition |
| D2 *Space Systems Engineering* | Requirements, configuration management, review process | Verification planning practice and VCD tool; review evidence for QR/AR |
| D3 *Space Environment* | Launch, thermal and contamination environments in orbit | How the environment becomes a test level |
| D4 *Product Assurance and Reliability* | PA plan, parts and materials policy, FMECA, reliability targets | NCR and anomaly statistics from the campaign; workmanship screening evidence; burn-in hours |
| S1 *Spacecraft Structures* | First-mode frequency, FEM, structural margins, launch-configuration inertia, unit responses | Test levels and factors (shared tool), test-verified model data, signature-sweep results, fixture requirements |
| S2 *Spacecraft Thermal Control* | Predicted temperature ranges per unit (replacing V1's interim simulator values), thermal balance cases | TVAC/TB test plan, plateau rules, chamber time constant, test data for correlation |
| S3 *Spacecraft Power Systems* | Battery handling and charge rules, bus ripple limit for 28.8 V, power-on sequence | Battery test and storage plan; measured power-on profile |
| S4 *Attitude Determination and Control* | Magnetic dipole allocation, sensor alignment needs, polarity test requirements | Measured dipole, alignment data, polarity test method |
| S5 *Orbit Determination, Control and Propulsion* | Propulsion module test rules (proof, leak), propellant loading, tank limits | Integration of the module, leak-test placement in the flow, loading at the launch site |
| S6 *Onboard Computers and FPGAs* | OBC ratings (high-temperature rating assumed 85 °C), watchdog behaviour | TVAC plateaus for the OBC; burn-in data |
| S7 *Flight Software* | Software verification stages, flight software load procedure | System-level software tests in AIT; software upload rehearsal |
| S8 *Spacecraft Communications* | Link budget, receiver threshold, radio settings | RF self-compatibility and RF compatibility test results |
| P1 *Optical Payloads* | Imager contamination allowable, alignment and focus checks, FPA cooler test needs | Cleanliness programme for the imager; system-level imager tests |
| P2 *RF Payloads* | (EOSAT-1 has none) generic RF payload test needs | Method for RF payload compatibility tests |
| V2 *Launch Interfaces and Procurement* | Launch vehicle and dispenser choice, ICDs, mass/CG limits, environments, safety data package | Test compliance data, inhibit verification, mass-properties report |
| O1 *Spacecraft Mission Operations* | Procedures and cards (as functional tests), LEOP flow, ORR checklist | Validated database and procedures (SVT), as-built configuration, test baselines for commissioning, list of what was not tested |
| O2 *Signals from Orbit* | RF chain and receiver behaviour | Pre-launch RF measurements of the flight radio |
| O3 *Space Situational Awareness Analysis* | — | Measured mass, area for the post-launch orbit determination and identification |
| L1 *Space Law, Licensing and Export* | Radio licence conditions before radiating in test; export control of test data and shipping | RF test radiation in shielded rooms; shipping documents |
| L2 *Space Sustainability* | Passivation and disposal requirements to verify on the ground | Ground verification of passivation functions |

---

## Open questions for the author

1. **Model philosophy.** Is EOSAT-1's baseline a protoflight model with a FlatSat engineering model and the simulator
   as software validation facility (V1-X01), or do you want a QM + FM case taught on EOSAT-1 as well?
2. **Reference launch.** May V1 use the SpaceX Rideshare Payload User's Guide v11 as EOSAT-1's launch environment
   (V1-X02) until V2 decides, given that it is a free download but all rights reserved (values cited, tables
   redrawn from numbers only)?
3. **Mass.** EOSAT-1's 12.40 kg wet mass is 0.40 kg above the CDS 6U typical maximum, and the thermal-network masses
   sum to 11.29 kg dry against 12.0 kg. Should V1 treat this as a teaching case (dispenser waiver and mass
   reconciliation) or should the configuration be adjusted?
4. **Bake-out.** The LSP-style 70 °C bake is 25 K above the battery's 45 °C red limit. Is "battery-out system bake plus
   separate battery bake" (V1-X08) acceptable as the EOSAT-1 answer?
5. **Propellant.** Is the green monopropellant loaded before environmental testing (fuelled tests) or at the launch
   site? This changes Chapters 6, 9 and 15. *Settled 2026-12-04 by the iodine baseline: the unit arrives loaded with
   solid iodine and there is no loading operation (Chapters 6, 15).*
6. **CDS RF timing.** The UHF beacon starts at about 31 min, before the CDS 45 min rule (carried from O1). Should V1
   verify a modified configuration with a ≥ 45 min inhibit, or teach the waiver route?
7. **Named facilities.** May V1 name real test facilities (for example a Canadian national test centre or your own
   laboratories) with open descriptions, or keep facilities generic (V1-X14)?
8. **Tool ownership.** Should V1 own `tools/testlevels/` (shared with S1 and S2) and `tools/vcd/`, and should the
   simulator owner be asked for the three EGSE features in TOOLS.md Part A (AIT limit set, hardware-in-the-loop link
   profile, procedure test-report export)?
