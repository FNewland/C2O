# L1 — Space Law, Licensing and Export Control: chapter plan

Plan version 1, 2026-12-01; updated by the integrating review of 2026-12-03 to match the chapters as written. Where the per-chapter plans below (version 1) and the section "The volume as written" disagree, the chapters and that section govern. Sources are cited by the keys in `SOURCES.md`; keys marked (T) are still to be verified and may not be cited until they are. Computed numbers come from `analysis/` and are logged in `NUMBERS.md`; extensions to EOSAT-1 are in `EOSAT1_EXTENSIONS.md` (E-1 … E-6).

## Purpose and audience

L1 teaches an engineer to carry a small spacecraft through the authorisations it needs and to keep it compliant from Phase 0 to disposal. The reader is the final-year student, graduate student or early-career engineer of the series (D1 assumed) who will be the person in a university or small-company team that owns the licensing and export file, or who has to design a spacecraft that a regulator will accept. It is written as an engineering guide: what each instrument requires, what evidence satisfies it, how to compute the numbers the regulator asks for, when each filing must be made, and what the obligations mean for the design and for operations. It is not legal advice, and it says so where a decision belongs to counsel or a compliance office.

Three rules govern the text.

1. **Every regulatory statement is dated** ("as of 1 December 2026") and cites the primary source by its identifier and version. Secondary commentary (law-firm notes, news) may point the reader to a development but never carries a requirement.
2. **Canada is the main case**, with the US and the UK (and the EU as it develops) as comparisons, because EOSAT-1 is a Canadian-operated mission and the series is written in Canada.
3. **Each chapter turns obligations into engineering artefacts**: a requirement in "shall" form, a number with its calculation, a filing with its date, a card or procedure, a line in the compliance register.

The book corrects and extends D1 Chapters 2 and 3, which survey the same ground in a few pages each. Where L1 differs from D1 (for example, the full ECL group list, the five-year ISED disposal rule, the status of Bill C-28, the Article 21 PFD limit), L1 states the dated position and the editor reconciles D1 at its next edition.

## Structure at a glance

| Part | Chapters | Words (planned) | Words (as written, 2026-12-03) |
|---|---|---|---|
| I Foundations | 1 Regulation as an engineering input; 2 International space law; 3 Registration | 19 000 | 22 900 |
| II The radio spectrum | 4 Radio regulations for spacecraft engineers; 5 Filing and licensing a space station; 6 Amateur, experimental and developmental routes | 22 500 | 23 200 |
| III Authorisations beyond spectrum | 7 Remote sensing licensing; 8 Export control; 9 Launch licensing and national regimes compared | 27 000 | 19 100 |
| IV Responsibility over the mission life | 10 Liability and insurance; 11 University compliance; 12 Debris mitigation as a licence condition; 13 Operating under licence and closing out | 25 500 | 26 700 |
| V Synthesis | 14 The EOSAT-1 compliance case | 6 000 | 5 200 |
| Appendices | A Reading primary sources; B EOSAT-1 compliance register; C Computation reference and validation (the analysis scripts, since `tools/compliance` was not built); D Bilingual glossary; E Specimen filings; F Design-review findings register (added) | 9 000 | 8 200 |
| Front and back matter | | — | 3 600 |
| | **Total** | **≈ 109 000** | **≈ 108 900** |

Front matter (title page, preface, "Using this book with the C2O tools") and back matter (About This Book, Licence, Acknowledgement of Generative AI, Colophon) follow O1's model.

Common chapter frame (as O1 and D1): opening paragraph, learning outcomes, sections, worked examples, verification ("how you know you are compliant"), summary, problems, references.

---

## The volume as written (review, 2026-12-03)

### Deviations from plan version 1

- **Scripts.** The plan's shared scripts (`01_launching_states.py`, `02_pfd_sweep.py`, `03_reg_calendar.py`, `04_insurance_mpl.py`, `05_footprint_jurisdiction.py`) were implemented as one script per chapter, `analysis/chNN_*.py`, plus `00_baseline_check.py`; Appendix C lists them. `tools/compliance` (TOOLS.md) was not built; the chapter scripts stand in for it. The review added `analysis/review_independent_checks.py` (25 independent recomputations).
- **Appendix F** (design-review findings register, L1-DR-01 to L1-DR-20) was added; Appendix C became the computation reference and validation appendix for the scripts.
- **Figures added** beyond the plan: 3.2 (altitude routes), 4.3 (PFD with a patch pattern), 7.4 (footprint by jurisdiction), 12.2 (model spread). Chapter 2's figures were renumbered in review so that the launching-State tree (first cited) is Figure 2.1 and the treaty timeline Figure 2.2; Chapter 12's model-spread figure is Figure 12.2 and the disposal decay histories Figure 12.3.
- **Lifetime integrator corrected in review.** The fixed-step Euler integrator of `00_baseline_check.py` and `ch12_debris.py` overstated lifetimes by 1.3 %; with an adaptive Runge–Kutta solver the H4 values are 4.95 / 14.15 yr natural and 1.46 / 4.17 yr after disposal (margin 0.83 yr), equal to L2's. The plan's Chapter 12 numbers (5.01 / 14.22, 1.51 / 4.23) are superseded.
- **Article 21 caps.** The chapters carry both the exact caps (6.6 / 60.4 / 120.5 mW) and the whole-dB steps from NOMINAL (25 / 16 / 13 dB, giving 6.3 / 50.2 / 100.2 mW and 23.5 / 20.5 / 13.0 dB of 5° margin at the worst station); the plan's "≥ 13.8 dB" is the exact-cap figure.
- **Filing plan.** Chapter 1 sets out plans A, B and a hybrid; Chapters 5 and 14 draw plan B for illustration. The choice is open for the author (L1-DR-01).
- **Extension X11-1** (team composition scenario for Chapter 11) was added; see EOSAT1_EXTENSIONS.md.
- **Words.** Part III came in about 8 000 words under plan (Chapter 9 at about 8 500 words carries the comparison; Chapters 7 and 8 are near plan). The total is on plan.

### Chapter record

### Space Law, Licensing and Export Control

- File `chapters/00_front_matter.md`, about 1 800 words.
- Scripts: `ch12_debris.py`.

### Chapter 1 — Regulation as an Engineering Input

- File `chapters/01_regulation_engineering_input.md`, about 9 000 words.
- Sections: 1.1 Why an engineer needs regulation; 1.2 The legal hierarchy; 1.3 Reading a regulatory document; 1.4 Obligations as requirements; 1.5 Regulation across the lifecycle; 1.6 Worked example: the EOSAT-1 authorisation map and calendar; 1.7 Limits of an engineering guide; 1.8 How you know you are compliant.
- Figures: 1.1 (`fig_L1_01_1_hierarchy`); 1.2 (`fig_L1_01_2_phase_map`).
- Tables: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6.
- Scripts: `ch01_authorisation_map.py`.
- Findings raised or used: L1-DR-01, L1-DR-03.

### Chapter 2 — International Space Law for Engineers

- File `chapters/02_international_space_law.md`, about 7 600 words.
- Sections: 2.1 The UN system for outer space; 2.2 The Outer Space Treaty; 2.3 The Liability Convention; 2.4 The Rescue Agreement and the return of objects; 2.5 The Registration Convention, in brief; 2.6 The Moon Agreement, and why it matters little for low Earth orbit; 2.7 Resolutions and guidelines; 2.8 Who the treaties bind: parties and status; 2.9 Worked example: launching States and liability for EOSAT-1; 2.10 How you know you are compliant.
- Figures: 2.1 (`fig_L1_02_1_launching_state`); 2.2 (`fig_L1_02_2_treaties`).
- Tables: 2.1, 2.2, 2.3, 2.4.
- Scripts: `ch02_launching_states.py`.

### Chapter 3 — Registration and the State of Registry

- File `chapters/03_registration.md`, about 6 300 words.
- Sections: 3.1 Why register; 3.2 The UN Register and national registries; 3.3 Canada's registration practice; 3.4 One satellite, one State of registry; 3.5 Changes over the life of a mission; 3.6 Registration and the ITU: two different databases; 3.7 Worked example: the EOSAT-1 registration record; 3.8 How you know you are compliant.
- Figures: 3.1 (`fig_L1_03_1_registration_flow`); 3.2 (`fig_L1_03_2_altitude_routes`).
- Tables: 3.1, 3.2.
- Scripts: `ch03_registration.py`.
- Findings raised or used: L1-DR-02.

### Chapter 4 — Radio Regulations for Spacecraft Engineers

- File `chapters/04_radio_regulations.md`, about 8 000 words.
- Sections: 4.1 The ITU and the Radio Regulations; 4.2 Services and allocations; 4.3 Power flux-density limits (Article 21, Section V); 4.4 Article 22: cessation of emissions; 4.5 Emission designators and necessary bandwidth (Appendix 1); 4.6 Interference and the protection of others; 4.7 Worked example 2: EOSAT-1's S-band downlink against Article 21; 4.8 How you know you are compliant.
- Figures: 4.1 (`fig_L1_04_1_allocation`); 4.2 (`fig_L1_04_2_pfd`); 4.3 (`fig_L1_04_3_pfd_pattern`).
- Tables: 4.1, 4.2, 4.3, 4.4.
- Scripts: `ch04_radio.py`.
- Findings raised or used: L1-DR-01, L1-DR-03.

### Chapter 5 — Filing and Licensing a Space Station

- File `chapters/05_filing_licensing_space_station.md`, about 8 800 words.
- Sections: 5.1 Two levels: the administration and the ITU; 5.2 The ITU procedures; 5.3 Licensing in Canada (ISED); 5.4 Conditions of licence (N2) and the switch to operational; 5.5 Filing for EOSAT-1 (worked examples); 5.6 How you know you are compliant.
- Figures: 5.1 (`fig_L1_05_1_itu_flow`); 5.2 (`fig_L1_05_2_calendar`).
- Tables: 5.1, 5.2, 5.3.
- Scripts: `ch05_filing.py`.
- Findings raised or used: L1-DR-01, L1-DR-04.

### Chapter 6 — Amateur, Experimental and Developmental Routes

- File `chapters/06_amateur_experimental_developmental.md`, about 6 400 words.
- Sections: 6.1 The amateur services in the Radio Regulations; 6.2 IARU frequency coordination; 6.3 When a university mission is not amateur; 6.4 ISED routes for experimental work; 6.5 Transmitter control and the positive-command rule; 6.6 Launch-provider RF requirements; 6.7 Worked example: the UHF beacon problem; 6.8 Two further findings on the beacon's transmitter control; 6.9 How you know you are compliant.
- Figures: 6.1 (`fig_L1_06_1_route_tree`); 6.2 (`fig_L1_06_2_shutdown`).
- Tables: 6.1, 6.2, 6.3.
- Scripts: `ch06_beacon.py`.
- Findings raised or used: L1-DR-05, L1-DR-06, L1-DR-07.

### Chapter 7 — Remote Sensing Licensing (RSSSA)

- File `chapters/07_remote_sensing_licensing.md`, about 7 200 words.
- Sections: 7.1 Purpose and scope of the RSSSA; 7.2 Who needs a licence; 7.3 The application; 7.4 Licence conditions and ministerial powers; 7.5 Reporting, records and penalties; 7.6 Ground stations abroad and System Participants; 7.7 The US comparison: NOAA's tiers; 7.8 EOSAT-1 worked examples; 7.9 How you know you are compliant.
- Figures: 7.1 (`fig_L1_07_1_rsssa_flow`); 7.2 (`fig_L1_07_2_ground_segment`); 7.3 (`fig_L1_07_3_swath_gsd`); 7.4 (`fig_L1_07_4_footprint`).
- Tables: 7.1, 7.2, 7.3, 7.4, 7.5.
- Scripts: `ch07_rsssa.py`.
- Findings raised or used: L1-DR-08, L1-DR-09.

### Chapter 8 — Export Control

- File `chapters/08_export_control.md`, about 7 600 words.
- Sections: 8.1 Why space items are controlled; 8.2 The multilateral regimes; 8.3 Canada; 8.4 The United States; 8.5 Classification method and records; 8.6 Export events in a CubeSat project; 8.7 EOSAT-1 worked examples; 8.8 How you know you are compliant.
- Figures: 8.1 (`fig_L1_08_1_regimes`); 8.2 (`fig_L1_08_2_classification_tree`); 8.3 (`fig_L1_08_3_export_events`).
- Tables: 8.1, 8.2.
- Scripts: `ch08_export.py`.
- Findings raised or used: L1-DR-10, L1-DR-11.

### Chapter 9 — Launch Licensing and National Regimes Compared

- File `chapters/09_launch_licensing_national_regimes.md`, about 4 300 words.
- Sections: 9.1 Launch from Canada; 9.2 The United States; 9.3 The United Kingdom; 9.4 The European Union and its member states; 9.5 Comparing regimes and choosing where to license; 9.6 What the launch provider asks of the payload; 9.7 Worked example: EOSAT-1 licensed elsewhere; 9.8 How you know you are compliant.
- Figures: 9.1 (`fig_L1_09_1_c28_timeline`); 9.2 (`fig_L1_09_2_regime_matrix`).
- Tables: 9.1, 9.2, 9.3, 9.4, 9.5.
- Scripts: `ch09_regimes.py`.
- Findings raised or used: L1-DR-12.

### Chapter 10 — Liability and Insurance

- File `chapters/10_liability_insurance.md`, about 3 300 words.
- Sections: 10.1 From State liability to operator liability; 10.2 Insurance products for a small-satellite mission; 10.3 Expected loss and maximum probable loss; 10.4 Worked example: EOSAT-1's third-party loss at re-entry; 10.5 Cross-waivers in launch contracts; 10.6 The Cosmos 954 settlement; 10.7 What to flag in a launch services agreement; 10.8 How you know you are compliant.
- Figures: 10.1 (`fig_L1_10_1_liability_chain`); 10.2 (`fig_L1_10_2_expected_loss`).
- Tables: 10.1, 10.2.
- Scripts: `ch10_insurance_mpl.py`, `ch12_debris.py`.
- Findings raised or used: L1-DR-13.

### Chapter 11 — University Compliance Processes

- File `chapters/11_university_compliance.md`, about 6 900 words.
- Sections: 11.1 Who owns compliance in a university; 11.2 Export control in teaching and research; 11.3 Students, visitors and international partners; 11.4 Publishing and open source; 11.5 Records and audits; 11.6 Integrating compliance with design reviews; 11.7 Worked example: the EOSAT-1 project compliance plan; 11.8 How you know you are compliant.
- Figures: 11.1 (`fig_L1_11_1_raci`); 11.2 (`fig_L1_11_2_release_review`).
- Tables: 11.1, 11.2.
- Scripts: `ch11_compliance.py`.
- Findings raised or used: L1-DR-13, L1-DR-14.

### Chapter 12 — Debris Mitigation as a Licence Condition

- File `chapters/12_debris_licence_condition.md`, about 9 600 words.
- Sections: 12.1 From guideline to condition; 12.2 ISED's 2026 decision, decision by decision; 12.3 The RSSSA disposal plan; 12.4 Orbital lifetime and the five-year rule; 12.5 Collision probability and SSA registration; 12.6 Re-entry casualty risk; 12.7 International comparison; 12.8 Design-review findings; 12.9 How you know you are compliant.
- Figures: 12.1 (`fig_L1_12_1_lifetime`); 12.2 (`fig_L1_12_2_model_spread`); 12.3 (`fig_L1_12_3_disposal_decay`).
- Tables: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7.
- Scripts: `00_baseline_check.py`, `ch12_debris.py`.
- Findings raised or used: L1-DR-15, L1-DR-16, L1-DR-17, L1-DR-18.

### Chapter 13 — Operating Under Licence and Closing Out

- File `chapters/13_operating_under_licence.md`, about 6 900 words.
- Sections: 13.1 From licence to flight rules; 13.2 The reporting calendar; 13.3 Amendments; 13.4 Interference: receiving and answering a complaint; 13.5 End of life and close-out; 13.6 Design-review findings; 13.7 How you know you are compliant in operations.
- Figures: 13.1 (`fig_L1_13_1_ops_calendar`).
- Tables: 13.1, 13.2, 13.3, 13.4.
- Scripts: `ch13_ops_calendar.py`.
- Findings raised or used: L1-DR-03, L1-DR-15, L1-DR-19, L1-DR-20.

### Chapter 14 — The EOSAT-1 Compliance Case

- File `chapters/14_eosat1_compliance_case.md`, about 5 200 words.
- Sections: 14.1 The register; 14.2 The calendar and the critical path; 14.3 The evidence index; 14.4 Open issues and design changes; 14.5 Presenting the case at a review; 14.6 How you know the case is complete.
- Figures: 14.1 (`fig_L1_14_1_gantt`).
- Tables: 14.1, 14.2, 14.3, 14.4, 14.5, 14.6.
- Scripts: `ch01_authorisation_map.py`, `ch05_filing.py`, `ch14_compliance_case.py`.

### Appendix A — Reading Primary Sources

- File `chapters/91_appendix_a_primary_sources.md`, about 1 200 words.
- Sections: A.1 What counts as a primary source; A.2 Where each regime publishes; A.3 Dating a statement; A.4 When a source contradicts itself; A.5 Tracking changes.
- Tables: A.1.

### Appendix B — EOSAT-1 Compliance Register

- File `chapters/92_appendix_b_compliance_register.md`, about 1 800 words.
- Tables: B.1.
- Scripts: `ch14_compliance_case.py`.

### Appendix C — Computation Reference and Validation Cases

- File `chapters/93_appendix_c_computation_reference.md`, about 1 200 words.
- Sections: C.1 The scripts; C.2 Validation cases; C.3 What the scripts do not do.
- Tables: C.1, C.2.

### Appendix D — Bilingual Glossary (English / French)

- File `chapters/94_appendix_d_glossary.md`, about 1 400 words.
- Sections: D.1 Treaties and international law; D.2 Radio regulation and spectrum licensing; D.3 Remote sensing; D.4 Export control; D.5 Launch, liability and debris.

### Appendix E — Specimen Filings

- File `chapters/95_appendix_e_specimen_filings.md`, about 1 200 words.
- Sections: E.1 Advance publication information (API) data sheet; E.2 RSSSA operating-licence application outline.
- Tables: E.1, E.2.
- Scripts: `ch14_compliance_case.py`.

### Appendix F — Design-Review Findings Register

- File `chapters/96_appendix_f_design_review_findings.md`, about 1 400 words.
- Tables: F.1.

### About This Book

- File `chapters/99_back_matter.md`, about 1 900 words.


---

## Chapter 1 — Regulation as an engineering input

**Learning outcomes.** By the end the reader can:
1. Place any obligation in the hierarchy treaty → statute → regulation → policy or circular → licence condition → standard, and say who can change it and how.
2. Find, cite and date a primary source, and distinguish it from guidance and commentary.
3. Translate an obligation into a verifiable requirement with an owner, evidence and a review gate.
4. Map the authorisations a Canadian LEO Earth-observation CubeSat needs onto the ECSS phases 0–F.
5. Explain what "not legal advice" means in practice: which decisions an engineer may take and which go to counsel or a compliance office.

**Sections.**
- 1.1 Why an engineer needs regulation
  - 1.1.1 Authorisations on the critical path (D1's Figure 2.3, revisited with dated rules)
  - 1.1.2 Who regulates what in Canada: ISED, GAC, PSPC, Transport Canada, CSA
- 1.2 The legal hierarchy
  - 1.2.1 Treaties and how they reach operators (OST Art. VI)
  - 1.2.2 Statutes, regulations, incorporated documents ("as amended from time to time")
  - 1.2.3 Circulars, decisions and conditions of licence (ISED's CPC/SMSE/N2 family)
  - 1.2.4 Standards and guidelines: voluntary until invoked
- 1.3 Reading a regulatory document
  - 1.3.1 Consultation, decision, effective date, applicability date (SMSE-013-24 → SMSE-009-26)
  - 1.3.2 Version control and dating; when a source contradicts itself (the SMSE-005/009-26 numbering)
- 1.4 Obligations as requirements
  - 1.4.1 Writing "shall" statements from licence text
  - 1.4.2 Verification of a regulatory requirement: analysis, inspection, filing, record
  - 1.4.3 The compliance register and its owner (D1's Compliance Engineer position)
- 1.5 Regulation across the lifecycle
- 1.6 Limits of an engineering guide

**EOSAT-1 worked example.** *The authorisation map.* Inputs: `mission.yaml` (EO imager, SSO 513 km), `subsystems/ttc.yaml` (S-band 2025/2200 MHz; UHF beacon 437.5 MHz), `orbit.yaml` (five stations in three jurisdictions), E-2 (operator, launch), E-3 (data policy). Method: walk the applicability rules of each regime; output the list of authorisations with lead time and ECSS gate. Result: ISED space station licence and ITU filings; earth station authorisations; RSSSA operating licence; export review of the bill of materials and of the simulator software; launch-provider and FAA payload review; UN registration through Canada.

**Figures.**
- Fig 1.1 Regulatory hierarchy pyramid with Canadian examples. Script `figures/scripts/fig_L1_01_1_hierarchy.py`; data: hand-coded YAML of instruments with SOURCES keys.
- Fig 1.2 Authorisations against ECSS phases 0–F for EOSAT-1. Script `fig_L1_01_2_phase_map.py`; data `analysis/03_reg_calendar.py` output.

**Analysis scripts.** `03_reg_calendar.py` (shared with Ch 14).

**Problems (ideas).**
1. Classify ten given texts (an RR provision, CPC-2-6-02, ISO 24113, an N2 condition, the IADC guidelines, a law-firm bulletin …) by place in the hierarchy and bindingness.
2. Rewrite three licence conditions from N2 as verifiable requirements with verification method and gate.
3. From SMSE-013-24 and SMSE-009-26, list two proposals that changed between consultation and decision and state the design consequence of each.
4. A source gives two different document numbers for the same decision. Write the citation you would use and the note you would add.
5. Build the authorisation map for UniSat-1 (D1's 1U, no camera, UHF) and compare with EOSAT-1.
6. Identify which EOSAT-1 decisions an engineer can take alone and which need a compliance office or counsel.

**Sources.** UN-OST, UN-NATFW-25, ISED-CPC-2-6-02, ISED-SMSE-009-26, ISED-SMSE-013-24, ISED-N2, GAC-RSSSA-GUIDE, CA-EIPA, PSPC-CGP, TC-2023, CA-C28.

**Words.** 6 000.

---

## Chapter 2 — International space law for engineers

**Learning outcomes.**
1. State the operative provisions of the Outer Space Treaty that reach an operator (Arts I–IV, VI–IX) and the engineering obligations that follow.
2. Determine the launching States for a launch scenario and the liability regime (absolute or fault) for a given damage case.
3. Explain the Rescue Agreement duties for recovered space objects.
4. Describe the status and use of UN resolutions and COPUOS guidelines (LTS 2019) and their entry into national law.
5. Use treaty status data correctly (parties, dates) with a dated source.

**Sections.**
- 2.1 The UN system: COPUOS, its subcommittees, UNOOSA
- 2.2 The Outer Space Treaty
  - 2.2.1 Freedom of use and non-appropriation
  - 2.2.2 Article VI: responsibility, authorisation and continuing supervision
  - 2.2.3 Article VII and VIII: liability, jurisdiction and control
  - 2.2.4 Article IX: due regard and harmful contamination
- 2.3 The Liability Convention
  - 2.3.1 Launching State, four ways (Art. I)
  - 2.3.2 Absolute and fault liability (Arts II–IV)
  - 2.3.3 Joint launches and claims procedure (Arts V, VIII–XII)
- 2.4 The Rescue Agreement and the return of objects (Art. 5)
- 2.5 The Registration Convention (summary; detail in Ch 3)
- 2.6 The Moon Agreement and why it matters little for LEO
- 2.7 Resolutions and guidelines: launching-State resolution (T), national legislation resolution (T), remote-sensing principles (T), LTS guidelines
- 2.8 Who the treaties bind: parties and status

**EOSAT-1 worked example.** *Launching States and liability.* Inputs: E-2 (Canadian university procures a rideshare from a US launch site through a broker), alternative scenarios (Indian launch; launch from a future Canadian site under Bill C-28). Method: apply Liability Convention Art. I to each scenario; then two damage cases: (a) a surviving fragment strikes property on the ground (Art. II), (b) EOSAT-1 collides with another State's satellite (Art. III). Output: table of launching States and regime per case. Check: compare with D1 Problem 3.8 and correct its framing where needed.

**Figures.**
- Fig 2.1 Timeline of the five treaties and key resolutions with party counts (UN-STATUS-25; update to 2026). Script `fig_L1_02_2_treaties.py`; data YAML from UN-STATUS-25.
- Fig 2.2 Launching-State decision tree. Script `fig_L1_02_1_launching_state.py` (graphviz-free matplotlib boxes); data: the Art. I criteria.

**Analysis scripts.** `01_launching_states.py`.

**Problems.**
1. For four launch arrangements, list the launching States and the State that should register.
2. A fragment of an upper stage damages a farm building in Canada; identify the claimant, respondent(s), channel and time limit.
3. Two satellites collide; explain what Canada would have to prove under Art. III.
4. Write the Article VI chain from the Government of Canada to a university mission team, naming each instrument that implements it.
5. Compare treaty participation of three countries from the dated status table.
6. Argue whether the LTS guidelines are binding on a Canadian licensee, with reference to ISED's SSA conditions.
7. Cosmos 954 (T): reconstruct the claim from primary documents and compute nothing; identify which articles were used.

**Sources.** UN-OST, UN-LIAB, UN-RESCUE, UN-REG, UN-STATUS-25, UN-LTS, UNOOSA-SMALLSAT, UN-RES59-115 (T), UN-RES68-74 (T), UN-RES41-65 (T), CA-COSMOS954 (T).

**Words.** 8 000.

---

## Chapter 3 — Registration and the state of registry

**Learning outcomes.**
1. Describe the information the Registration Convention and resolution 62/101 ask for, and who submits it.
2. Prepare a registration record for a satellite on the UNOOSA form.
3. Explain the single-State-of-registry principle and how it is agreed for multinational missions.
4. Plan the registration updates over a mission life, including the Art. IV(3) notice after re-entry.

**Sections.**
- 3.1 Why register: jurisdiction, control, identification
- 3.2 The UN register and national registries
  - 3.2.1 What is submitted, by whom (Permanent Mission only)
  - 3.2.2 Resolution 62/101 additional information
- 3.3 Canada's registry practice (CA-REGISTRY (T))
- 3.4 One satellite, one State of registry: rideshares and multinational teams
- 3.5 Changes over life: change of supervision, operator transfer, end of life
- 3.6 Registration and the ITU: two different databases

**EOSAT-1 worked example.** *The registration record.* Inputs: `orbit.yaml` TLE (period 94.49 min from mean motion 15.24 rev/day, inclination 97.39°, apogee/perigee from the 503–530 km altitude range in the config comment), T-0 2026-08-20, E-2 (launch site, launching States). Method: fill Parts A–D of the UNOOSA form; compute nodal period and apogee/perigee heights. Check: period from mean motion against O1 NUMBER_LOG (94.49 min).

**Figures.** Fig 3.1 Information flow from operator to national registry to UN register to public catalogue. Script `fig_L1_03_1_registration_flow.py`; data: hand-coded.

**Problems.**
1. Complete the registration form for UniSat-1.
2. Decide the State of registry for a satellite built in Canada, owned by a Danish university and operated from Denmark.
3. Compute the registration orbital parameters from a TLE (period, apogee, perigee, inclination).
4. Draft the registry update after EOSAT-1's disposal burn and after re-entry.
5. Explain why a satellite can be in the ITU MIFR but not in the UN register, and the consequences.

**Sources.** UN-REG, UN-RES62-101, UN-REGFORM, UNOOSA-SMALLSAT, GCAT, CA-REGISTRY (T).

**Words.** 5 000.

---

## Chapter 4 — Radio regulations for spacecraft engineers

**Learning outcomes.**
1. Navigate the Radio Regulations: services, allocations, footnotes, Articles 5, 9, 11, 21, 22, 25 and Appendices 1 and 4.
2. Determine whether a band can be used for a mission and on what status (primary, secondary, non-interference).
3. Compute the power flux-density at the Earth's surface from a space station and compare it with Table 21-4.
4. Derive a per-mode transmit power cap and its effect on link margin.
5. Specify the emission-cessation function required by No. 22.1 as a design requirement.

**Sections.**
- 4.1 The ITU and the Radio Regulations (2024 edition; WRC cycle)
- 4.2 Services and allocations
  - 4.2.1 Space operation, space research, EESS, amateur-satellite: definitions
  - 4.2.2 Reading the Table of Frequency Allocations and its footnotes (2 200-2 290 MHz, 435-438 MHz with No. 5.282)
  - 4.2.3 Primary, secondary and non-interference status
- 4.3 Power flux-density limits (Article 21, Section V)
  - 4.3.1 No. 21.16 and Table 21-4
  - 4.3.2 Derivation: EIRP, slant range, reference bandwidth
  - 4.3.3 Spectrum shape and the worst 4 kHz
  - 4.3.4 Design responses: back-off, spreading, antenna shaping
- 4.4 Article 22: cessation of emissions; telecommand security
- 4.5 Emission designators and necessary bandwidth (Appendix 1)
- 4.6 Interference and the protection of others (frequency tolerance, out-of-band)

**EOSAT-1 worked examples.**
1. *Emission designators.* Inputs: `ttc.yaml tm_rate_tiers` (1/16/128 kbit/s; BPSK/QPSK; CONV_RS/RS), frame overhead 1115/1107 and α = 0.35 from the ttc.yaml comment. Method: symbol-rate chain, (1+α)Rs, Appendix 1 formatting. Result: 3K11G1D, 49K8G1D, 99K5G1D (NUMBERS H2). Check: 99 % power bandwidth by integration; Appendix 1 examples.
2. *Article 21 PFD.* Inputs: `ttc.yaml pa_*_power_w` 1/2/5 W, `sc_gain_dbi` 3.0, altitude 513 km. Method: PFD per 4 kHz versus elevation. Result: exceeds Table 21-4 by 12.2–24.8 dB at NOMINAL (NUMBERS H3); compliant caps 6.6/60.4/120.5 mW leave ≥13.8 dB margin. Check: hand nadir case; Rs-ratio limiting case. Proposed extension E-5.

**Figures.**
- Fig 4.1 Excerpt-style diagram of the 2 170-2 520 MHz allocation (redrawn from the RR table in the series style). Script `fig_L1_04_1_allocation.py`; data: allocation rows typed from RR 2024.
- Fig 4.2 PFD versus elevation for the three rungs against the Table 21-4 mask. Script `fig_L1_04_2_pfd.py`; data `analysis/00_baseline_check.json` (H3) then `02_pfd_sweep.py`.
- Fig 4.3 PFD with a patch antenna pattern and nadir attitude. Script `fig_L1_04_3_pfd_pattern.py`; data `02_pfd_sweep.py` [assumed cosine-power pattern, labelled].

**Analysis scripts.** `00_baseline_check.py` (H2, H3), `02_pfd_sweep.py`.

**Problems.**
1. Look up the allocations around 8 025-8 400 MHz and decide whether an X-band payload downlink for EOSAT-1 is possible and on what status.
2. Compute the PFD of a 1 W, 0 dBi UHF beacon at 437.5 MHz at nadir and discuss whether Article 21 limits apply in that band.
3. Find the minimum symbol rate at which a 2 W S-band carrier at 513 km meets −144 dB(W/m²)/4 kHz at nadir.
4. Write the designator for a 9.6 kbit/s GMSK UHF link.
5. Show that for Rs < 4 kHz the excess is independent of bit rate; explain the design consequence for a beacon mode.
6. Size a fixed attenuator step that brings the LOW rung into compliance and recompute the margin at 5°.
7. Write the No. 22.1 requirement and its verification for EOSAT-1, using the TC catalogue commands.

**Sources.** ITU-RR-24, ITU-SA2312, ITU-CR420, IARU-CTRL, ISED-CPC-2-6-02; SM.1138 (T); SFCG-HB (T).

**Words.** 8 000.

---

## Chapter 5 — Filing and licensing a space station

**Learning outcomes.**
1. Choose the ITU procedure for a small LEO satellite (API under No. 9.1; coordination under No. 9.30 where required; short-duration mission under Resolution 32) and justify it.
2. Prepare the content of an API and of a notification (Appendix 4 data) and the earth-station data.
3. Plan ITU milestones (Nos. 9.1, 11.25, 11.44, and No. 11.44C where it applies) against a launch date.
4. Prepare an ISED space station licence application under CPC-2-6-02, including the Article 5/21/22 compliance demonstration and the debris plan.
5. Explain licence conditions (N2) and the duties between licence grant and launch.

**Sections.**
- 5.1 Two levels: the administration and the ITU
- 5.2 The ITU procedures
  - 5.2.1 Advance publication (No. 9.1) and comments (No. 9.3; CR/420)
  - 5.2.2 Coordination (No. 9.30) and when it applies to non-GSO
  - 5.2.3 Notification and recording (Art. 11), bringing into use (Nos. 11.44, 11.44C)
  - 5.2.4 Resolution 32 short-duration missions
  - 5.2.5 Cost recovery
  - 5.2.6 Tools: SpaceCap, SpaceVal, GIMS, e-Submission
- 5.3 Licensing in Canada (ISED)
  - 5.3.1 Eligibility and Canadian direction and control
  - 5.3.2 Application content (CPC-2-6-02)
  - 5.3.3 Developmental licences
  - 5.3.4 Earth stations at home and abroad (CPC-2-6-01; foreign administrations)
  - 5.3.5 Fees and service standards
- 5.4 Conditions of licence (N2) and the pre-operational to operational switch
- 5.5 Filing for EOSAT-1 (worked example)

**EOSAT-1 worked examples.**
1. *Procedure choice.* Inputs: `ttc.yaml` bands; 2-year active phase (prop.yaml comment); E-3 data policy. Method: RR Art. 5 and CR/420 (2 GHz bands not subject to Section II for non-GSO) → API route; test against Res. 32 eligibility (≤3 years, ≤10 satellites). Result and discussion.
2. *ITU and ISED calendar.* Inputs: T-0 2026-08-20; rules from NUMBERS H5. Result: API preferably by 2024-08-20; ISED application by 2026-02-15; ITU filing via ISED after 2025-08-16 if filed in the same campaign; operational licence by 2026-06-21. Check: date arithmetic.
3. *API data sheet.* Inputs: orbit (TLE), frequencies, designators (H2), EIRP/PFD (H3), earth stations (`orbit.yaml`, `planning/ground_stations.yaml`). Output: Appendix E specimen.

**Figures.**
- Fig 5.1 ITU filing flow for a non-GSO network not subject to coordination, with RR numbers. Script `fig_L1_05_1_itu_flow.py`; data: hand-coded.
- Fig 5.2 EOSAT-1 ITU/ISED calendar (Gantt). Script `fig_L1_05_2_calendar.py`; data `03_reg_calendar.py`.

**Analysis scripts.** `00_baseline_check.py` (H5), `03_reg_calendar.py`.

**Problems.**
1. Decide the ITU procedure for three missions (UHF amateur 1U; S-band EO 6U; Ku-band 50-satellite constellation).
2. Compute the latest API date and earliest notification date for a launch on a given date.
3. List the Appendix 4 items an API for EOSAT-1 needs and find each value in the configuration.
4. Write the ISED "Canadian direction and control" description for EOSAT-1 with its foreign stations.
5. Explain whether EOSAT-1 can use a developmental licence under E-3, and what changes if the data are sold.
6. Draft the debris section of the ISED application using Ch 12 numbers.
7. A launch slips by 18 months. Re-plan the filings and check No. 11.44.

**Sources.** ITU-RR-24, ITU-NGSO, ITU-RES32, ITU-SMALLSAT-WEB, ITU-HDB65, ITU-CR420, UNOOSA-SMALLSAT, ISED-CPC-2-6-02, ISED-N2, ISED-SMSE-009-26, CA-RADIO-ACT, CA-RADIO-REGS (T), ISED-SMSE-001-23 (T).

**Words.** 8 500.

---

## Chapter 6 — Amateur, experimental and developmental routes

**Learning outcomes.**
1. Apply the RR definition of the amateur and amateur-satellite services to a mission and decide whether it qualifies.
2. Prepare an IARU frequency coordination request and know its prerequisites (licensed amateur, open telemetry, command stations under No. 25.11).
3. Choose between amateur, developmental (ISED) and regular licensing, and between amateur and space-operation bands for a beacon.
4. Specify transmitter control requirements (IARU-CTRL; No. 22.1) and verify them on the simulator.

**Sections.**
- 6.1 The amateur service in the RR (Nos. 1.56–1.57, 25.11, 5.282)
- 6.2 IARU coordination: process, criteria, timing
- 6.3 When a university mission is not amateur
  - 6.3.1 Pecuniary interest and data policy
  - 6.3.2 One service per link: no mixing
  - 6.3.3 Experimental use in amateur bands only on an administration's direction
- 6.4 ISED routes for experimental work: developmental licences; amateur station authorisation (T)
- 6.5 Transmitter control and the "positive command" rule
- 6.6 Launch-provider RF requirements (CDS inhibits and timers)

**EOSAT-1 worked example.** *The UHF beacon problem.* Inputs: `ttc.yaml beacon` (437.5 MHz, 435-438 MHz segment, 1 W, 1 kbit/s, comment "IARU-coordinated"), `mission.yaml` (ocean-current monitoring), E-3. Method: test against RR 1.56, IARU-INFO criteria (no mixing of amateur and other services on one mission's links; open telemetry; amateur component). Result: as an integral TT&C function of an EO mission whose other links are space operation/EESS, the beacon fails the amateur tests unless ISED directs experimental use in the band; options are (a) an administration-directed experimental assignment in 435-438 MHz, (b) a space-operation assignment at 400.15-402 MHz, (c) an amateur payload with its own amateur purpose. Trade table on licensing risk, link margin, ground-network impact (SatNOGS listening in O1 Ch 10), schedule. The choice is put to the author (Q3).

**Figures.** Fig 6.1 Decision tree: amateur, developmental or regular licence. Script `fig_L1_06_1_route_tree.py`. Fig 6.2 EOSAT-1 shutdown chain: S-band PA off → transmitter off → beacon off, with verification at each step (from O1 Ch 19 and the TC catalogue). Script `fig_L1_06_2_shutdown.py`.

**Problems.**
1. Decide whether each of five missions qualifies for the amateur-satellite service.
2. Fill in the IARU coordination request fields for UniSat-1.
3. Compute the UHF beacon link margin at 401.5 MHz versus 437.5 MHz (free-space difference) and the ground antenna consequence.
4. Write the requirements that implement IARU-CTRL for EOSAT-1 and identify the simulator procedure that verifies each.
5. Explain why a power reset must not re-enable a transmitter, with a failure scenario.
6. Argue for or against keeping the EOSAT-1 beacon in the amateur band.

**Sources.** ITU-RR-24, IARU-INFO, IARU-COORD, IARU-CTRL, ITU-SMALLSAT-WEB, ITU-SA2312, ISED-CPC-2-6-02, CDS-14.1, ISED-AMATEUR (T), US-FCC-PART5/97 (T).

**Words.** 6 000.

---

## Chapter 7 — Remote sensing licensing (RSSSA)

**Learning outcomes.**
1. Determine whether a system needs an RSSSA operating licence and which activities are controlled.
2. Assemble an RSSSA application: system disposal, command protection and data protection plans; design review reports; ground segment; System Participant agreements.
3. Compute and state the spatial-resolution figures and geolocation accuracy the Schedule asks for, with method.
4. Explain the licence conditions (priority access, interruption of service, disposal plan review, reporting) and their operational effects.
5. Compare the Canadian regime with NOAA's tiered licensing.

**Sections.**
- 7.1 Purpose and scope of the RSSSA
- 7.2 Who needs a licence; controlled activities; reach outside Canada
- 7.3 The application (GAC guide v2.1)
  - 7.3.1 The full and multi-stage routes (eligibility threshold under review)
  - 7.3.2 Plans: disposal, command protection, data protection
  - 7.3.3 Satellite and ground-segment information
  - 7.3.4 People: reliability status for the contact person
- 7.4 Licence conditions and powers (priority access, interruption)
- 7.5 Reporting and penalties (21-day reports; Schedule 2)
- 7.6 Ground stations abroad and System Participants
- 7.7 The US comparison (NOAA 15 CFR 960 tiers)

**EOSAT-1 worked examples.**
1. *Resolution and coverage for Schedule 1 item 13(f).* Inputs: `payload.yaml` pitch 5.5 µm, focal length 84.5 mm, 8192 px; altitude 513 km. Result: GSD 33.39 m, swath 273.5 km (flat) / 274.3 km (spherical) (NUMBERS H1). Check: IFOV route; spherical geometry.
2. *Data protection plan skeleton.* Inputs: five stations (`orbit.yaml`), payload store 20 000 MB, image 4 MB, E-3. Output: data flow and protection measures per station and link.
3. *Imaging opportunities by jurisdiction.* Inputs: orbit; swath. Method: `05_footprint_jurisdiction.py`. Output: daily imaging time over Canada and over others' territory (supports the shutter-control discussion).

**Figures.** Fig 7.1 RSSSA licensing flow and review periods. Fig 7.2 EOSAT-1 ground segment and data flows across jurisdictions (stations from `orbit.yaml`). Fig 7.3 Swath and GSD geometry. Scripts `fig_L1_07_*`; data H1 and `orbit.yaml`.

**Analysis scripts.** `00_baseline_check.py` (H1), `05_footprint_jurisdiction.py`.

**Problems.**
1. Decide RSSSA applicability for four systems (D1 Problem 2.2 revisited with the guide's FAQ).
2. Compute GSD and swath for EOSAT-1 at 450 km and 600 km and state the calculation as the application requires.
3. Draft the command protection plan headings for EOSAT-1's TC link.
4. List the System Participant agreements EOSAT-1 needs for its stations.
5. Plan the operational response to an interruption-of-service order.
6. Place EOSAT-1 in NOAA's tier system if it were US-licensed and explain the reasoning.

**Sources.** CA-RSSSA, CA-RSSSR, GAC-RSSSA-GUIDE, GAC-SPACE, US-NOAA-2020, UN-RES41-65 (T), CA-RSSSA-REVIEW-22 (T).

**Words.** 8 000.

---

## Chapter 8 — Export control

**Learning outcomes.**
1. Explain the multilateral regimes (Wassenaar, MTCR) and how Canada's ECL and the US USML/CCL implement them.
2. Classify a spacecraft, its subsystems, ground equipment, software and technology against ECL items 1-9.A.4 and 5504 and against USML XV / ECCN 9A515, using a documented decision process.
3. Identify transfers that are exports (shipment, email, cloud, visitor access, conference presentations) and the releases for public-domain information, basic scientific research and published software.
4. Apply the Canadian rules for US-origin items (§126.5 Canadian exemption and its limits; re-export approval) and the Controlled Goods Program.
5. Plan permits and licences for a foreign launch campaign.

**Sections.**
- 8.1 Why space items are controlled
- 8.2 The multilateral regimes
- 8.3 Canada
  - 8.3.1 EIPA, ECL and the Guide (January 2026)
  - 8.3.2 Group 1 Category 9: 1-9.A.4 spacecraft, buses, mission equipment, on-board systems, terrestrial equipment, simulators
  - 8.3.3 Group 5: 5504 strategic goods; 5505 catch-all
  - 8.3.4 Group 2 and the Controlled Goods Program
  - 8.3.5 Permits, general export permits, advisory opinions
  - 8.3.6 Technology and software: General Technology and Software Notes
- 8.4 The United States
  - 8.4.1 ITAR: USML Category XV and §126.5
  - 8.4.2 EAR: 9A515 and 9A004, licence exceptions, published information
  - 8.4.3 Re-export and de minimis (T for detail)
- 8.5 Classification method and records
- 8.6 Export events in a CubeSat project

**EOSAT-1 worked examples.**
1. *Classifying EOSAT-1.* Inputs: `mission.yaml` bands 443–865 nm (VNIR only); E-1 aperture 30 mm; `prop.yaml` thrust 0.33 N; reference parts and their origin (E-4). Method: decision tree USML XV(a)(1)–(13) → 9A515.a.1–a.5; ECL 1-9.A.4.b; payload against 1-9.A.4.d list and 5504.2.d. Result (the book's own reasoning, which a compliance office would have to confirm): not XV; 9A515.a.5 if US-origin; ECL 1-9.A.4.b and 5504.2.a.ii for the spacecraft as a Canadian export; thruster 9A515.h if US-origin.
2. *The simulator as a controlled item.* Inputs: `sim/` (open source, published), its operational-procedure verification and training functions. Method: ECL 1-9.A.4.f.2 technical note (command-sequence confirmation, training, rehearsals, operational analysis) and 9A515.b; then the General Software Note and EAR published-software provisions. Result: the published simulator is released by publication; unpublished configurations specific to a controlled spacecraft would need review. Discussion of what the series may publish.
3. *Launch campaign.* Inputs: E-2 (US launch site). Method: list shipments and technical-data exchanges with the launch provider and broker; check §126.5, EAR licence exceptions (STA limits), ECL permits to the US (handbook D.5). Output: permit plan.

**Figures.** Fig 8.1 Regimes to national lists map. Fig 8.2 Classification decision tree for a small EO spacecraft. Fig 8.3 Export events on the EOSAT-1 timeline. Scripts `fig_L1_08_*`; data: hand-coded from US-ITAR, US-EAR, GAC-ECL-GUIDE-26.

**Problems.**
1. Classify five components (GNSS receiver, star tracker, rad-hard FPGA, S-band transceiver, cold-gas thruster) under ECL and CCL with reasons.
2. A visiting researcher from a non-listed country joins the team; list the controls engaged and the measures.
3. Decide whether presenting EOSAT-1's AOCS design at a conference is an export, and under what release.
4. EOSAT-1's imager is replaced by a 0.40 m aperture SWIR imager; reclassify.
5. Draft the classification record format for a project bill of materials.
6. Plan the export permits for launching from India instead of the US.
7. Explain how 5504.2.i reaches US-origin items in Canada.

**Sources.** CA-EIPA, CA-ECL, GAC-ECL-GUIDE-26, GAC-EBC-HB, GAC-EIC, PSPC-CGP, CA-CGR (T), US-ITAR, US-EAR, WA-LIST-25, MTCR-ANNEX (T), US-ITAR-FR (T).

**Words.** 10 000.

---

## Chapter 9 — Launch licensing and national regimes compared

**Learning outcomes.**
1. Describe how launch is authorised in Canada today (Aeronautics Act, interim case-by-case approach) and what Bill C-28 would change, with dates.
2. Describe the US regime for a small satellite: FAA (Part 450 and payload review), FCC (Part 25 streamlined, Parts 5/97), NOAA (Part 960).
3. Describe the UK regime (SIA 2018, OSA 1986, CAA licences, fees, timelines) and the EU's developing framework.
4. Compare regimes on scope, lead time, cost, debris and insurance requirements, and pick a licensing jurisdiction for a mission scenario.

**Sections.**
- 9.1 Launch from Canada
  - 9.1.1 Authority under the Aeronautics Act and the 2023 interim approach
  - 9.1.2 Transport Canada application requirements (draft v0.4)
  - 9.1.3 Bill C-28: permits, sites, liability provisions; status at 1 December 2026
- 9.2 The United States
  - 9.2.1 FAA launch and re-entry licensing; payload review
  - 9.2.2 FCC: streamlined small satellites and the five-year rule
  - 9.2.3 NOAA remote sensing tiers
- 9.3 The United Kingdom: SIA, OSA and the CAA
- 9.4 The European Union and member-state laws (EU-SPACE-ACT (T), FR-LOS (T))
- 9.5 Choosing where to license
- 9.6 What the launch provider asks of the payload (licensing evidence package)

**EOSAT-1 worked example.** *EOSAT-1 licensed elsewhere.* Inputs: EOSAT-1 parameters (513 km, 12.4 kg, propulsion, disposal 4.2 yr at solar minimum, PFD H3), E-2. Method: test EOSAT-1 against FCC §25.122 criteria and FCC 22-74, UK CAP2602 process and €60 m insurance baseline, NOAA tiers. Output: comparison table with dated sources. Check: each criterion cited to its section.

**Figures.** Fig 9.1 Regime comparison matrix (heat table, text-labelled). Fig 9.2 Bill C-28 legislative timeline. Scripts `fig_L1_09_*`; data YAML with source keys.

**Problems.**
1. Check EOSAT-1 against every §25.122 criterion and identify what evidence it lacks.
2. Compute the UK application fees for a two-satellite mission where operator and launch procurer differ.
3. Explain the TC payload review's carve-out for ISED and GAC matters and why it exists.
4. Trace Bill C-28 to the stage reached and list what still must happen before a Canadian launch licence exists.
5. Choose a licensing jurisdiction for a Canadian-UK student mission and defend it.

**Sources.** TC-2023, TC-LAUNCH-REQ, CA-C28, LOP-C28, US-14CFR450, US-47CFR25, US-FCC-22-74, US-NOAA-2020, UK-SIA, UK-OSA, UK-CAA-SPACE, UK-CAA-CAP2602, UK-CAA-INS, UN-NATFW-25, ESA-SDM-REQ, US-FAA-440 (T), US-51USC (T), EU-SPACE-ACT (T), FR-LOS (T).

**Words.** 9 000.

---

## Chapter 10 — Liability and insurance

**Learning outcomes.**
1. Trace liability from the Liability Convention through national indemnity provisions to the operator.
2. Identify the insurance a small-satellite mission may need (launch third-party, in-orbit third-party, property) and who requires each.
3. Estimate an expected third-party loss for re-entry and compare with regime insurance requirements.
4. Draft the liability and indemnity clauses a university should look for in a launch services agreement (with counsel).

**Sections.**
- 10.1 From State liability to operator liability
- 10.2 Indemnities and caps: UK SIA s. 34–36, OSA s. 10; Bill C-28 powers; TC requirements; US Part 440 (T)
- 10.3 Insurance products and the market for small satellites
- 10.4 Expected loss and maximum probable loss
- 10.5 Cross-waivers in launch contracts
- 10.6 Cases: Cosmos 954 (T); a re-entry fragment case (T)

**EOSAT-1 worked example.** *Expected third-party loss at re-entry.* Inputs: casualty expectation from L2/SpaceCDF (E-6), [ASSUMPTION: value of a statistical casualty and property loss per casualty area, from an open government source to be verified (T)]. Method: E[L] = E_c × V. Output: compare with €60 m UK baseline and TC's requirement logic. Check: order of magnitude against the 1:10 000 casualty criterion.

**Figures.** Fig 10.1 Liability chain from claimant State to operator. Fig 10.2 Expected-loss versus insurance requirement across regimes. Scripts `fig_L1_10_*`; data `04_insurance_mpl.py`.

**Analysis scripts.** `04_insurance_mpl.py`.

**Problems.**
1. Map the liability chain for EOSAT-1 under the E-2 launch.
2. Compute expected loss for casualty expectations of 1:10 000 and 1:100 000 with a stated value per casualty.
3. Compare insurance requirements for EOSAT-1 in the UK and Canada.
4. Identify the cross-waiver parties in a rideshare.
5. Discuss why insurance may be waived for low-risk missions while the indemnity remains.

**Sources.** UN-LIAB, UN-OST, UK-SIA, UK-OSA, UK-CAA-INS, TC-LAUNCH-REQ, LOP-C28, US-14CFR450, NASA-STD-8719.14, US-FAA-440 (T), CA-COSMOS954 (T).

**Words.** 6 500.

---

## Chapter 11 — University compliance processes

**Learning outcomes.**
1. Design a compliance organisation for a university space project (roles, records, review points) that interfaces with the institution's research, export-control and legal offices.
2. Run an export screening for team members, visitors and partners, and set up controlled-information handling.
3. Plan publication and open-source release of mission material consistent with export rules.
4. Build and maintain the compliance register through the project lifecycle.

**Sections.**
- 11.1 Who owns compliance in a university
- 11.2 Export control in teaching and research: basic research and public-domain releases; controlled goods registration
- 11.3 Students, visitors and international partners
- 11.4 Publishing and open source: theses, papers, code, simulators
- 11.5 Records and audits
- 11.6 Integrating compliance with design reviews

**EOSAT-1 worked example.** *The EOSAT-1 project compliance plan.* Inputs: team composition scenario [ASSUMPTION: mixed domestic and international students], E-2, E-4, the open simulator. Method: register generation with `tools/compliance register`; release review of the simulator configuration. Output: compliance plan outline and review checklist.

**Figures.** Fig 11.1 Compliance roles and interfaces (RACI). Fig 11.2 Release review flow for a paper or code. Scripts `fig_L1_11_*`.

**Problems.**
1. Draft the RACI for EOSAT-1's compliance tasks.
2. Screen three publication drafts against the General Technology Note.
3. Plan the onboarding of a foreign exchange student to the AOCS subteam.
4. Write the records-retention requirement for export documents.
5. Design the compliance gate items for PDR and CDR.

**Sources.** GAC-EBC-HB, GAC-ECL-GUIDE-26, PSPC-CGP, US-EAR, US-ITAR, UNI-EXPORT (T), SSC-PAPERS (T).

**Words.** 6 500.

---

## Chapter 12 — Debris mitigation as a licence condition

**Learning outcomes.**
1. List the debris and space-safety obligations attached to a Canadian space station licence (SMSE-009-26 D1–D19) and an RSSSA licence (Schedule 1 item 12, s. 12(d)), and their international bases (IADC, ISO 24113, LTS).
2. Compute post-mission lifetime and disposal Δv and show compliance with a five-year rule under stated solar-activity assumptions.
3. Prepare the debris section of a licence application (environment assessment, collision probability, disposal reliability, casualty risk) using accepted tools.
4. Explain the SSA registration and data-sharing duties.

**Sections.**
- 12.1 From guideline to condition
- 12.2 ISED's 2026 decision, decision by decision
- 12.3 The RSSSA disposal plan
- 12.4 Orbital lifetime and the five-year rule
  - 12.4.1 Decay method and atmosphere models
  - 12.4.2 Solar activity as the dominant uncertainty
  - 12.4.3 Disposal manoeuvre sizing
- 12.5 Collision probability and SSA registration
- 12.6 Re-entry casualty risk (from L2)
- 12.7 International comparison: FCC 22-74, IADC, ESA, UK

**EOSAT-1 worked example.** *The debris plan.* Inputs: `prop.yaml` (B = 77.9 kg/m², 0.400 kg propellant, Isp 220–196 s), altitude 513 km, disposal perigee 390 km. Method: Gauss decay with CIRA-72 mean and 0.35× (config method). Result (as written, after the review's integrator correction): natural decay 4.95 / 14.15 yr; disposal Δv 34.32 m/s; residual 1.46 / 4.17 yr; D19 not binding for T-0 2026-08-20 (NUMBERS H4, H5). Check: linearised Δv; reproduction of config values; NRLMSIS cross-check quoted from prop.yaml.

**Figures.** Fig 12.1 Lifetime versus altitude with five- and 25-year lines and EOSAT-1 points. Fig 12.2 Disposal orbit decay histories (mean, solar min). Scripts `fig_L1_12_*`; data from the H4 integrator (extended).

**Problems.**
1. Compute the disposal Δv to reach a 4.0-year residual life at solar minimum.
2. Show which ISED decisions apply to EOSAT-1 as launched and which would apply if launched in 2029.
3. Write the SSA registration procedure as an operations card outline.
4. Assess disposal reliability for a single-thruster system from a given component reliability.
5. Compare the FCC and ISED wording of the disposal requirement and its operational meaning.

**Sources.** ISED-SMSE-009-26, ISED-SMSE-013-24, ISED-CPC-2-6-02, CA-RSSSR, IADC-R4, ISO-24113, ECSS-U-AS-10C, NASA-STD-8719.14, ESA-SDM-REQ, ESA-SDM-CVG, US-FCC-22-74, US-47CFR25, NASA-CA-HB, NASA-SSTSOA-DEORBIT, UN-LTS, UN-SDMG (T).

**Words.** 7 000.

---

## Chapter 13 — Operating under licence and closing out

**Learning outcomes.**
1. Turn licence conditions into operations procedures, flight rules and reporting tasks.
2. Handle licence events in operations: anomalies that trigger reports, changes that need amendment, interference complaints.
3. Plan end-of-life notifications and the long tail (registry update, removal notice).

**Sections.**
- 13.1 From licence to flight rules
- 13.2 Reporting calendar (ISED annual report and fees; RSSSA reports)
- 13.3 Amendments: frequency, orbit, ground station or ownership changes
- 13.4 Interference: receiving and answering a complaint
- 13.5 End of life and close-out (builds on O1 Ch 19)

**EOSAT-1 worked example.** *The licence-driven operations calendar.* Inputs: O1 cards EOL-001…003, NOM-014; N2, CA-RSSSR. Output: annual reporting calendar and close-out checklist, cross-referenced to O1 Table 19.2.

**Figures.** Fig 13.1 Licence obligations over the mission timeline. Script `fig_L1_13_1_ops_calendar.py`.

**Problems.** (1) Write the flight rule that implements the PFD cap (E-5). (2) Decide which events require a 21-day RSSSA report. (3) Plan the amendment for adding a sixth ground station abroad. (4) Draft the response to an interference complaint from a foreign administration. (5) Assign owners for the removal notice years after operations end.

**Sources.** ISED-N2, ISED-CPC-2-6-02, CA-RSSSR, ITU-RR-24, UN-REG, IARU-CTRL.

**Words.** 5 500.

---

## Chapter 14 — The EOSAT-1 compliance case

**Learning outcomes.**
1. Assemble a complete compliance case for a mission: register, calendar, evidence index and residual issues.
2. Present the case at a design review and defend open items.
3. Judge when a regulatory issue should change the design.

**Sections.** 14.1 The register; 14.2 The calendar and critical path; 14.3 The evidence index; 14.4 Open issues and design changes (PFD, beacon service, D19 applicability, launch arrangement); 14.5 Review presentation.

**EOSAT-1 worked example.** The integrated case, generated with `tools/compliance register` and `calendar` from the EOSAT-1 YAML and E-1…E-6, with Appendix B as the full output.

**Figures.** Fig 14.1 EOSAT-1 regulatory Gantt from Phase 0 to close-out. Script `fig_L1_14_1_gantt.py`; data `03_reg_calendar.py`.

**Problems.** (1) Build the case for UniSat-1. (2) Re-plan for a launch from a Canadian site after Bill C-28. (3) Redo the case with an X-band payload added. (4) Present a two-slide review summary of open items. (5) Audit a peer's register.

**Sources.** All chapter keys.

**Words.** 6 000.

---

## Appendices

- **A Reading primary sources** — where each regime publishes (laws-lois, ISED SMT, GAC, eCFR, legislation.gov.uk, ITU, UNOOSA), how to cite and date, how to track changes. 2 000 words.
- **B EOSAT-1 compliance register** — generated table with sources and dates. 2 500 words.
- **C `tools/compliance` reference and validation cases** (as written: computation reference for the `analysis/` scripts and their validation cases, since the tool was not built) — commands, YAML schema, validation results (RR Appendix 1 examples, Table 21-4 transcription test, O1 Table 19.2 reproduction). 2 000 words.
- **D Bilingual glossary (EN/FR)** — legal and regulatory terms with the official French of Canadian statutes. 1 500 words.
- **E Specimen filings** — an API data sheet and an RSSSA application outline for EOSAT-1, clearly labelled as teaching specimens. 1 000 words.
- **F Design-review findings register** (added in drafting) — L1-DR-01 to L1-DR-20 with analysis, options, recommendation, owner, resolution class and register entry. About 1 600 words.

---

## Interfaces with other volumes

| Volume | L1 takes | L1 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Lifecycle phases, Compliance Engineer position, Ch 2–3 survey | Dated corrections for D1 Ch 2–3 (ECL groups; five-year ISED rule; Bill C-28 status; Article 21 PFD; amateur-band criteria); register format |
| D2 *Space Systems Engineering* | Requirements and review-gate method | Regulatory requirements as a requirement class with verification by filing/record |
| D3 *Space Environment* | Atmosphere and solar-activity models | Why the solar-activity assumption is a licensing issue |
| D4 *Product Assurance and Reliability* | Disposal reliability (≥90 %) method | The reliability numbers regulators ask for |
| S1 *Structures* | — | CDS/launch-provider documentation needs |
| S2 *Thermal Control* | — | — |
| S3 *Power Systems* | Battery passivation design | Passivation as a licence condition |
| S4 *Attitude Determination and Control* | Attitude for antenna pattern in PFD | Export classification of AOCS items |
| S5 *Orbit Determination, Control and Propulsion* | Disposal Δv and lifetime methods | Five-year rule and D15 (propulsion above 600 km) as design inputs; thruster classification (9A515.h) |
| S6 *Onboard Computers and FPGAs* | Rad-hard part data | ECL 5504.2.g / 9A515.d–e thresholds |
| S7 *Flight Software* | Transmitter-control logic | RR 22.1 and IARU-CTRL requirements; encryption export notes |
| S8 *Spacecraft Communications* | Link budgets, modulation, spectra | Article 21 PFD caps (E-5), designators, filing data |
| P1 *Optical Payloads* | Aperture and spectral design (E-1) | RSSSA resolution statement; USML/CCL thresholds |
| P2 *RF Payloads* | RF payload characteristics | Allocation and filing method for payload bands |
| V1 *Assembly, Integration and Test* | Test evidence for RF inhibits | Regulatory verification items in the AIT plan |
| V2 *Launch Interfaces and Procurement* | Launch services agreement structure | Export permits for the launch campaign; liability/insurance clauses; launch-provider licensing evidence |
| O1 *Spacecraft Mission Operations* | EOL cards, Table 19.2, link indicators | Operations calendar of licence obligations; PFD flight rule |
| O2 *Signals from Orbit* | Ground-station receive chain | Earth-station licensing; PFD background |
| O3 *Space Situational Awareness Analysis* | Conjunction and SSA practice | SSA registration duties (ISED D4–D8) |
| L2 *Space Sustainability* | Debris environment, re-entry casualty (E-6), LTS depth | Legal framing of sustainability obligations; licence-condition text |

## Open questions for the author (8)

Status at the review of 2026-12-03: all eight remain open. The chapters treat each as stated below and say so where it matters; Q2 and Q3 are carried as findings L1-DR-03 and L1-DR-05, and the filing-plan choice of Chapters 1, 5 and 14 is finding L1-DR-01.

1. **Operator and launch (E-2).** May EOSAT-1 be described as operated by a Canadian university from Ottawa and launched on a US rideshare? The launching-State, ITAR/EAR and FAA examples depend on it.
2. **Article 21 PFD (E-5).** As configured, the S-band downlink exceeds Table 21-4 by 12–25 dB at NOMINAL power. Should EOSAT-1 get a design fix (attenuator step or spread low-rate modes) recorded in the configs, or should L1 teach it as a finding with the fix left as an exercise?
3. **UHF beacon service.** Keep 437.5 MHz with an assumed ISED direction for experimental use in the amateur-satellite band, move the beacon to 400.15–402 MHz (space operation), or make it a genuine amateur payload? O1 Ch 10 and 19 cite the IARU framing.
4. **Data policy (E-3).** Is open, no-revenue data the intended policy? It decides developmental-licence eligibility and the amateur question.
5. **Imager aperture (E-1).** Accept 30 mm (f/2.8) and pass it to P1?
6. **Depth of the comparison chapter.** Is the US + UK + EU comparison at the planned depth (9 000 words) right, or should Denmark/ESA be added for ORBIT NORTH use?
7. **The simulator and export control.** May the book discuss the open simulator as a worked example of ECL 1-9.A.4.f.2 / ECCN 9A515.b and the publication release, and should the repository carry a short export statement?
8. **Legal review.** Will a lawyer or a university export-control officer review L1 before publication, and should the preface name that review?
