# S3 — *Spacecraft Power Systems*: research plan

Volume S3 of the open space book series. Author and editor: Franz Newland. Licence CC BY 4.0.
Plan pass 0, 2026-12-01. Companion files: SOURCES.md (63 verified references), NUMBERS.md (headline numbers and
checks), EOSAT1_EXTENSIONS.md (8 proposed extensions, 7 findings), TOOLS.md (simulator use, two new C2O tools),
CHANGES.md.

## Purpose and audience

*Spacecraft Power Systems* teaches a final-year undergraduate, graduate student or early-career engineer who knows the
basics of spacecraft design (D1) to design, analyse, build, test and hand over to operations the electrical power
system (EPS) of a small spacecraft. One spacecraft carries the book: EOSAT-1, the 6U Earth-observation CubeSat of the
series, with five body-mounted panels and two SADA-tracked deployable wings of triple-junction GaAs cells, a
GomSpace NanoPower BPX 8S-1P 100 Wh Li-ion battery on an unregulated 24.0–33.6 V bus behind an MPPT, and a
cold-redundant power distribution module with nine lines, over-current trips and a tiered under-voltage load shed.

The book follows the structure of ECSS-E-ST-20C Rev.2 §5 (budgets, generation, storage, conditioning,
distribution and protection, verification), gives the NASA equivalent once where it differs (GSFC-STD-1000I, JSC-20793,
GEVS), and works every method on EOSAT-1 with numbers taken from `sim/configs/eosat1/` or computed by scripts in
`analysis/`. Each chapter cross-checks the open simulator's EPS model against an independent calculation, so a reader
learns both the physics and how far a mission simulator can be trusted.

Reading paths: chapters 1–2 for everyone; 3–5 (generation), 6–7 (storage), 8–10 (conditioning, distribution,
protection) can be read in any order after chapter 2; 11–13 bring the system together; 14–15 cover verification and
the hand-over to operations (O1).

**Target (pass 0):** 15 chapters + 4 appendices, about 114 000 words. **As written:** 15 chapters + 5 appendices; see the next section.

## Volume as written (review pass, 2026-12-01)

This section records the chapters as drafted and reviewed. Where it and the chapter plan below disagree, this section and the chapters are right; the chapter plan is kept as the pass-0 record of intent (DRAFTING_BRIEF §9).

**Size:** 15 chapters, 5 appendices (A–E), front and back matter; about 110 000 words in `chapters/` (whitespace-separated tokens, including tables and equations) (the plan's ≈114 000 assumed longer chapters; every planned section is present).

| File | Heading | Words | Sections | Figures | Tables |
|---|---|---|---|---|---|
| `00_front_matter.md` | How to Use This Book | 1809 | — | — | — |
| `01_eps_requirements.md` | Chapter 1 — The electrical power system and its requirements | 7288 | 1.1; 1.2; 1.3; 1.4; 1.5 | 1.1, 1.2, 1.3 | 1.1, 1.2, 1.3, 1.4 |
| `02_sunlight_orbit_eclipse.md` | Chapter 2 — Sunlight, orbit and eclipse | 5696 | 2.1; 2.2; 2.3; 2.4; 2.5 | 2.1, 2.2, 2.3, 2.4 | 2.1, 2.2 |
| `03_solar_cells.md` | Chapter 3 — Solar cells: physics, I–V curves and temperature | 5529 | 3.1; 3.2; 3.3; 3.4; 3.5 | 3.1, 3.2, 3.3, 3.4 | 3.1, 3.2, 3.3 |
| `04_array_degradation.md` | Chapter 4 — Radiation and environmental degradation of solar arrays | 6564 | 4.1; 4.2; 4.3; 4.4; 4.5; 4.6 | 4.1, 4.2, 4.3, 4.4 | 4.1, 4.2, 4.3, 4.4, 4.5, 4.6 |
| `05_solar_array_design.md` | Chapter 5 — Solar array design and sizing | 7032 | 5.1; 5.2; 5.3; 5.4; 5.5 | 5.1, 5.2, 5.3, 5.4 | 5.1, 5.2, 5.3 |
| `06_lithium_ion_cells.md` | Chapter 6 — Lithium-ion cells | 6162 | 6.1; 6.2; 6.3; 6.4; 6.5 | 6.1, 6.2, 6.3, 6.4 | 6.1, 6.2 |
| `07_battery_design_safety.md` | Chapter 7 — Battery design, sizing and safety | 5757 | 7.1; 7.2; 7.3; 7.4; 7.5; 7.6 | 7.1, 7.2, 7.3, 7.4 | 7.1, 7.2 |
| `08_power_architectures.md` | Chapter 8 — Power architectures: DET, MPPT and the bus | 5445 | 8.1; 8.2; 8.3; 8.4 | 8.1, 8.2, 8.3, 8.4 | 8.1, 8.2, 8.3 |
| `09_power_conditioning.md` | Chapter 9 — Power conditioning and charge control | 7674 | 9.1; 9.2; 9.3; 9.4 | 9.1, 9.2, 9.3, 9.4 | 9.1, 9.2, 9.3, 9.4 |
| `10_distribution_protection_emc.md` | Chapter 10 — Power distribution, protection, grounding and EMC | 6593 | 10.1; 10.2; 10.3; 10.4; 10.5; 10.6 | 10.1, 10.2, 10.3, 10.4 | 10.1, 10.2, 10.3 |
| `11_fault_management.md` | Chapter 11 — Fault management: under-voltage, load shed and safe mode | 7013 | 11.1; 11.2; 11.3; 11.4; 11.5 | 11.1, 11.2, 11.3, 11.4 | 11.1, 11.2, 11.3, 11.4, 11.5 |
| `12_energy_budgets.md` | Chapter 12 — Energy balance and power budgets through the mission | 5477 | 12.1; 12.2; 12.3; 12.4; 12.5 | 12.1, 12.2, 12.3, 12.4 | 12.1, 12.2, 12.3, 12.4, 12.5 |
| `13_modelling_simulation.md` | Chapter 13 — Modelling and simulating the power system | 7207 | 13.1; 13.2; 13.3; 13.4; 13.5 | 13.1, 13.2, 13.3, 13.4 | 13.1, 13.2, 13.3, 13.4, 13.5 |
| `14_verification_test.md` | Chapter 14 — Verifying the power system: analysis, inspection and test | 7399 | 14.1; 14.2; 14.3; 14.4; 14.5; 14.6 | 14.1, 14.2, 14.3, 14.4 | 14.1, 14.2, 14.3, 14.4 |
| `15_design_to_operations.md` | Chapter 15 — From design to operations: in-orbit power management and trending | 5935 | 15.1; 15.2; 15.3; 15.4; 15.5 | 15.1, 15.2, 15.3 | 15.1, 15.2, 15.3, 15.4 |
| `91_appendix_a_derivations.md` | Appendix A — Derivations | 1814 | A.1; A.2; A.3; A.4; A.5; A.6; A.7; A.8 | — | — |
| `92_appendix_b_datasheet.md` | Appendix B — EOSAT-1 EPS data sheet | 1408 | B.1 | — | B.1 |
| `93_appendix_c_tool_validation.md` | Appendix C — Tool validation cases | 1517 | C.1; C.2; C.3 | — | C.1 |
| `94_appendix_d_glossary.md` | Appendix D — Glossary and symbols | 1841 | D.1; D.2; D.3 | — | — |
| `95_appendix_e_findings.md` | Appendix E — Design-review findings | 3573 | E.1; E.2; E.3; E.4 | — | E.1 |
| `99_back_matter.md` | About This Book | 1508 | — | — | — |

**Deviations from the chapter plan below** (from the drafting logs in `analysis/CHANGES_*.md` and the review):

- Appendix E, *Design-review findings*, added: one register of findings used throughout the chapters, S3-DR-01 to S3-DR-26 at the review of 3 December 2026 and S3-DR-01 to S3-DR-30 since 15 December 2026.
- Script names follow `analysis/chNN_<topic>.py` (and `A_`, `B_`, `C_` for the appendices) instead of the plan's `NN_<topic>.py`; `R_review_checks.py` holds the reviewer's independent recomputations.
- Figures renumbered in the review so that each chapter's figures are numbered in order of first reference: 1.2 failures / 1.3 topology; 3.2 cell comparison / 3.4 I–V curves; 4.2 coverglass / 4.3 arcing / 4.4 remaining factors; 5.3 nomograph / 5.4 SADA cases; 6.2 ECM response / 6.3 OCV. File names follow the new numbers.
- Figure 2.1 uses the Willson (1985) AM0 composite as tabulated in Anspaugh (1996) instead of the ASTM E-490 file; Figure 2.4 overlays the simulator's orbit averages, not a time trace.
- Figure 4.1 shows fluence against altitude from the JPL tables (AE8/AP8) instead of AE9/AP9 spectra; open question 7 stays open. Figure 4.4 (formerly 4.2) redraws the JPL fits.
- Chapter 2 worked examples renumbered (WE2.1 generation, WE2.2 LEOP); the β/eclipse sweep is in §2.2.3/§2.3.1.
- Chapter 6: the planned 3 % capacity check of a transferred OCV curve fails, and the chapter shows the failure and builds the EOSAT-1 curve from the datasheet; temperature sensitivity of cycle life is qualitative only.
- Chapter 7: the LEOP case is a time limit (16.6 h / 6.2 h to the 50 % abort rule), not a battery size.
- Chapter 8: five architectures in the trade (buck-boost added).
- Chapters 9–11: added WE9.4 (input filter), WE10.4 (POL conducted emission), WE10.5 (loop magnetic moments); Chapter 11 worked examples renumbered to follow the sections.
- The planned C2O tools (`tools/eps_sizing/`, `tools/battery_cycling/`, tool T7 `powerbal` in the front matter) are not built; Appendix C lists their validation cases as open, with interim checks by the volume's scripts.
- Open question 1 (architecture) is answered provisionally in Chapters 5 and 8: series buck MPPT on the battery-clamped bus with 18-cell strings (EXT-S3-03, EXT-S3-10).
- Extensions EXT-S3-09 (Voc and Isc temperature coefficients) and EXT-S3-10 (body-face strings and MPPT channel types) added by Chapter 5; merged into EOSAT1_EXTENSIONS.md.

## Chapter plan (pass 0)

Conventions in this plan. *Inputs* give the config path and key (relative to `sim/configs/eosat1/`) or the extension
ID. Every figure is drawn by `figures/scripts/fig_s3_<ch>_<n>_<slug>.py` writing `figures/out/fig_s3_<ch>_<n>_<slug>.png`;
data come from the named analysis script or tool. Source keys refer to SOURCES.md.

---

### Chapter 1 — The electrical power system and its requirements (≈5 500 words)

**Learning outcomes.** The reader will be able to:
1. State the functions of a spacecraft EPS (generate, store, condition, distribute, monitor, protect) and map them to
   the clauses of ECSS-E-ST-20C Rev.2 §5.
2. Derive EPS requirements from mission, ConOps and other subsystems, and write three verifiable power requirements.
3. Draw EOSAT-1's EPS block diagram with every line, sensor and telemetry point.
4. Explain, with failure statistics, why the EPS dominates early small-satellite losses.

**Sections.**
- 1.1 What the power system must do
  - 1.1.1 Functions and boundaries · 1.1.2 Power, energy and the difference between them · 1.1.3 The EPS in the
    system: interfaces with AOCS, thermal, OBDH, TT&C and payload
- 1.2 Standards and practice
  - 1.2.1 The ECSS E-20 family · 1.2.2 NASA and US practice (GSFC-STD-1000, JSC-20793, CDS) · 1.2.3 Margins and how
    each standard defines them
- 1.3 From mission needs to power requirements
  - 1.3.1 Requirement sources · 1.3.2 Writing verifiable power requirements · 1.3.3 Requirement-to-verification matrix
- 1.4 Why power systems fail
  - 1.4.1 Small-satellite failure data · 1.4.2 Failure classes in the EPS
- 1.5 EOSAT-1's power system
  - 1.5.1 Configuration · 1.5.2 Telemetry and commands · 1.5.3 How the simulator models it
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE1.1 *EOSAT-1 EPS top-level requirement set.* Inputs: `mission.yaml` (lifetime), `orbit.yaml`, eps.yaml (all),
  O1 NUMBER_LOG power profiles. Method: derive 8 requirements (EOL orbit-average energy balance with ≥ 5 % margin at
  AR, battery DoD limit, bus window, single-fault tolerance, safe-mode survival). Output: requirement table with
  verification method (T/A/R/I per ECSS-E-ST-10-02).

**Figures.** 1.1 EPS functional block diagram (fig_s3_01_1_eps_blocks.py, hand-coded schematic, matplotlib patches);
1.2 EOSAT-1 power topology with line indices and OC trips (fig_s3_01_3_eosat1_topology.py, data: eps.yaml
`power_lines`, eps_basic `OC_THRESHOLDS`); 1.3 EPS share of small-satellite failures (fig_s3_01_2_failures.py, data:
Langer2016 and Jacklin2019 published values, redrawn).

**Analysis scripts.** `analysis/01_requirements_table.py` (builds the requirement/verification table from config).

**Problems (6).** Classify ten statements as power or energy requirements; rewrite three untestable requirements;
build the EOSAT-1 N² row for the EPS; compare ECSS and GSFC margin definitions on the same numbers; list the
telemetry needed to verify each requirement in flight; identify which O1 card protects each requirement.

**Sources.** ECSS-E-ST-20, ECSS-E-ST-10, ECSS-E-ST-10-02, GSFC-STD-1000I, CDS14.1, Langer2016, Jacklin2019,
Venturini2017, SoA2026, D1, O1, Zhu-CubeSat.

---

### Chapter 2 — Sunlight, orbit and eclipse (≈7 000 words)

**Learning outcomes.**
1. Compute solar irradiance at any Sun distance and explain the AM0 spectrum and its uncertainty.
2. Derive the β angle of a Sun-synchronous orbit over a year and the eclipse fraction for cylindrical and conical
   shadow models.
3. Compute the projected area of each spacecraft face for nadir, Sun-pointing and tumbling attitudes, including a
   single-axis tracked wing.
4. Derive the closed-form orbit-average generation of a body-panel plus tracked-wing spacecraft and check it against
   numerical integration.
5. Explain penumbra, albedo and Earth infrared and when they matter to power.

**Sections.**
- 2.1 The Sun as a power source
  - 2.1.1 Total solar irradiance and its variation · 2.1.2 The AM0 spectrum · 2.1.3 Sun–Earth distance through the year
- 2.2 Orbit geometry for power
  - 2.2.1 Sun-synchronous orbits and LTAN · 2.2.2 The β angle · 2.2.3 β over a year for EOSAT-1
- 2.3 Eclipses
  - 2.3.1 Cylindrical shadow · 2.3.2 Conical shadow and penumbra · 2.3.3 Eclipse seasons and their absence on EOSAT-1
- 2.4 Attitude and projected area
  - 2.4.1 Body faces in nadir pointing · 2.4.2 Single-axis tracked wings · 2.4.3 Sun-pointing and safe attitudes ·
    2.4.4 Tumbling: Cauchy's mean projected area
- 2.5 Orbit-average generation
  - 2.5.1 Closed form · 2.5.2 Numerical integration · 2.5.3 Albedo contribution
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE2.1 *β and eclipse over a year.* Inputs: orbit.yaml `tle_line2` (i 97.39°, RAAN 120°, 15.24 rev/day), `t0_epoch`.
  Method: J2 nodal rate, low-precision solar ephemeris, cylindrical shadow. Result: |β| 20.6–30.7°, β < 0 all year,
  eclipse 0.358–0.370 (33.8–34.9 min) [NUMBERS H1.4–H1.7]. Check: simulator 20.8–31.2°, 0.351–0.372.
- WE2.2 *Orbit-average generation in NOMINAL.* Inputs: eps.yaml `solar_panels.*`, `cell_efficiency`, `array_losses`;
  K = 291.2 W/m² BOL, 267.2 W/m² EOL. Method: closed form per face (wings cos β (1 − f); −Y face |sin β|(1 − f);
  zenith cos β/π; ram/wake cos β (1 − cos φs)/2π). Result: 49.8 W BOL / 45.7 W EOL at worst β, 52.0/47.7 W at longest
  eclipse [H3.1–H3.4]. Check: numeric quadrature, simulator 49.1/45.1/51.2/47.0 W.
- WE2.3 *LEOP before wing deployment.* Inputs: body areas 0.198 m²; `TUMBLING_PROJECTION_FACTOR` 0.25. Method: Cauchy
  mean projection. Result (to compute): tumbling body-only orbit-average power vs OBC + RX load 7.5 W.

**Figures.** 2.1 AM0 spectrum with junction bandgaps (fig_s3_02_1_am0.py, data: ASTM-E490-NREL); 2.2 β and eclipse
fraction over a year, analytic vs simulator (fig_s3_02_2_beta_year.py, data: analysis/02_beta_eclipse.py and a
power_budget.py JSON export); 2.3 projected area per face over one orbit at worst β (fig_s3_02_3_faces.py,
analysis/02_projected_area.py); 2.4 generation over one orbit, BOL and EOL, closed form vs simulator trace
(fig_s3_02_4_gen_orbit.py).

**Analysis scripts.** `02_beta_eclipse.py`, `02_projected_area.py`, `02_tumbling_leop.py` (all extend
00_baseline_check.py).

**Problems (8).** Irradiance at aphelion/perihelion; β for dawn–dusk and noon SSOs; eclipse-free season threshold;
derive the zenith-face average; tumbling with wings deployed; penumbra duration at 513 km; generation if the SADA is
parked; generation sensitivity to LTAN 10:00 → 10:30.

**Sources.** KoppLean2011, ASTM-E490-NREL, ECSS-E-ST-10-04, ECSS-E-ST-20 §5.2.2.2, Rauschenbach1976, D1, O1.

---

### Chapter 3 — Solar cells: physics, I–V curves and temperature (≈7 500 words)

**Learning outcomes.**
1. Explain photogeneration, the p–n junction and the origin of Voc, Isc and fill factor.
2. Fit a single-diode model to datasheet points and compute the I–V and P–V curves.
3. Explain current matching in multi-junction cells and the effect of spectrum and temperature on each junction.
4. Compute cell output at any temperature from temperature coefficients and check against the config's power
   coefficient.
5. Describe ECSS-E-ST-20-08 cell measurements and what a cell datasheet guarantees.

**Sections.**
- 3.1 How a solar cell works
  - 3.1.1 Absorption and bandgap · 3.1.2 The junction and the diode equation · 3.1.3 Losses: thermalisation,
    recombination, series and shunt resistance
- 3.2 The I–V curve
  - 3.2.1 Single-diode model · 3.2.2 Fitting to datasheet points · 3.2.3 Fill factor and efficiency · 3.2.4 Reverse
    bias behaviour
- 3.3 Multi-junction cells
  - 3.3.1 Stack and current matching · 3.3.2 Spectral sensitivity · 3.3.3 Why triple-junction GaAs flies
- 3.4 Temperature
  - 3.4.1 Coefficients of Voc, Isc and Pmp · 3.4.2 Cell operating temperature · 3.4.3 Low-temperature effects
- 3.5 Cell qualification and measurement
  - 3.5.1 ECSS-E-ST-20-08 and AIAA-S-111 · 3.5.2 Calibration to AM0 · 3.5.3 What to read on a datasheet
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE3.1 *I–V curve of the EOSAT-1 cell.* Inputs: EXT-S3-01 (3G30-Adv: Voc 2.700 V, Vmp 2.411 V, Jsc 17.2, Jmp 16.71
  mA/cm²), EXT-S3-02 area 30.18 cm² [ASSUMPTION]. Method: single-diode fit (Rs, Rsh, n, I0). Result: curve, FF 0.868,
  η 29.6 %. Check: pvlib singlediode; Pmp/S vs `cell_efficiency` 0.295.
- WE3.2 *Hot-case derating.* Inputs: eps.yaml `temp_coeff_per_c` −0.0020, `array_temp_sunlit_c` 65, `temp_ref_c` 28.
  Result: factor 0.926 on power; Vmp per cell at 65 °C ≈ 2.18 V [EXT-S3-02]. Check: power coefficient implied by the
  voltage and current coefficients equals the config value.

**Figures.** 3.1 junction band diagram (fig_s3_03_1_band.py, schematic); 3.2 I–V and P–V curves of the cell at 28/65/−60
°C (fig_s3_03_4_iv_temp.py, tool eps_sizing); 3.3 current matching of three junctions against AM0 (fig_s3_03_3_matching.py,
ASTM-E490 data, illustrative quantum efficiency); 3.4 cell parameter comparison from SoA Table 3-1 (fig_s3_03_2_cells.py).

**Analysis scripts.** `03_cell_fit.py`, `03_temperature.py`.

**Problems (7).** Derive Voc from the diode equation; fit Rs from two points; effect of 10 % shunt-resistance drop;
current mismatch under blue-rich spectrum; FF from table values for three cells; temperature at which Pmp falls 10 %;
compare silicon and TJ for a 1U.

**Sources.** SoA2026, ECSS-E-ST-20-08, ECSS-E-ST-20 §5.5, Rauschenbach1976, ASTM-E490-NREL, pvlib, Scheiman2002,
GSFC-STD-1000I rule 2.24.

---

### Chapter 4 — Radiation and environmental degradation of solar arrays (≈7 000 words)

**Learning outcomes.**
1. Explain displacement damage in solar cells and why it lowers Isc, Voc and Pmp differently.
2. Compute a 1 MeV electron-equivalent fluence behind coverglass with the JPL method, and describe the NRL
   displacement-damage-dose method.
3. Combine radiation, UV darkening, contamination, thermal cycling and micrometeoroid losses into a BOL→EOL factor
   and compare linear and compounded ageing laws.
4. Explain charging and secondary arcing on arrays and the design rules against them.

**Sections.**
- 4.1 The radiation environment seen by an array
  - 4.1.1 Trapped protons and electrons in LEO · 4.1.2 Solar particle events · 4.1.3 Models (AE9/AP9, AE8/AP8,
    SPENVIS)
- 4.2 Damage mechanisms
  - 4.2.1 Displacement damage and minority-carrier lifetime · 4.2.2 Effect on each junction · 4.2.3 Annealing
- 4.3 Predicting degradation
  - 4.3.1 Equivalent 1 MeV fluence (JPL) · 4.3.2 Displacement damage dose (NRL) · 4.3.3 Coverglass shielding ·
    4.3.4 Remaining factors and EOL I–V
- 4.4 Other losses
  - 4.4.1 UV and coverglass/adhesive darkening · 4.4.2 Contamination and atomic oxygen · 4.4.3 Thermal cycling and
    interconnect fatigue · 4.4.4 Micrometeoroids
- 4.5 Charging and arcing
  - 4.5.1 Surface charging in LEO and polar orbits · 4.5.2 Secondary arcs between strings · 4.5.3 Design rules
- 4.6 The EOL factor for EOSAT-1
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE4.1 *Equivalent fluence and remaining factor.* Inputs: orbit 513 km, 97.39°, 3 years (eps.yaml
  `design_life_years`); coverglass 100 µm [EXTENSION EXT-S3-06]; spectra from AE9/AP9. Method: JPL equivalent fluence
  with GaAs damage coefficients (Anspaugh1996). Result: Pmp remaining factor (to compute). Check: compare with
  config's 2.75 %/yr (0.9175 at 3 yr); NRL DDD route as second method.
- WE4.2 *Linear vs compounded ageing.* Inputs: `annual_degradation` 0.0275. Result: 0.9175 vs 0.9197 at 3 yr [H2.2];
  generation difference 0.1 W.

**Figures.** 4.1 trapped electron and proton spectra for EOSAT-1 (fig_s3_04_1_spectra.py, AE9/AP9 output CSV);
4.2 Pmp, Voc, Isc remaining factor vs 1 MeV fluence (fig_s3_04_4_remaining.py, data digitised from open JPL handbook
tables, redrawn); 4.3 coverglass thickness vs equivalent fluence (fig_s3_04_2_coverglass.py); 4.4 secondary-arc
geometry between adjacent strings (fig_s3_04_3_arc.py, schematic).

**Analysis scripts.** `04_array_fluence.py`, `04_ageing_laws.py`.

**Problems (7).** Fluence scaling with altitude 400/513/800 km; coverglass trade 50/100/150 µm (mass vs power); EOL
I–V from remaining factors; DDD conversion for 10 MeV protons; string-to-string voltage limit for arcing; effect of
one solar-particle event; compare 3- and 5-year EOL areas.

**Sources.** Tada1982, Anspaugh1989, Anspaugh1996, Summers1994, ECSS-E-ST-10-12, ECSS-E-HB-10-12, ECSS-E-ST-10-04,
ECSS-E-ST-20-06, NASA-HDBK-4002B, Garrett2006, AE9AP9, SPENVIS, ECSS-E-ST-20-08.

---

### Chapter 5 — Solar array design and sizing (≈7 500 words)

**Learning outcomes.**
1. Lay out cells into strings and sections to meet a voltage window and a fault-tolerance rule.
2. Size bypass and blocking diodes and predict the I–V curve under partial shading.
3. Size an array from mission energy demand (D1 chain) and check it against the EOSAT-1 configuration.
4. Trade body-mounted, fixed deployable and tracked deployable arrays, including SADA failure modes.
5. Compute array mass and specific power and compare with flight products.

**Sections.**
- 5.1 From cell to array
  - 5.1.1 Strings, sections, wings · 5.1.2 Interconnects and substrates · 5.1.3 Packing factor
- 5.2 Electrical layout
  - 5.2.1 String voltage and the bus window · 5.2.2 Bypass diodes and shading · 5.2.3 Blocking diodes and string
    isolation · 5.2.4 Cold-array over-voltage
- 5.3 Mechanical configurations
  - 5.3.1 Body-mounted · 5.3.2 Deployable wings and hold-down/release · 5.3.3 Solar array drives
- 5.4 Sizing
  - 5.4.1 The sizing chain · 5.4.2 Worst-case selection (β, season, ageing, temperature) · 5.4.3 String-loss
    allowance (ECSS one-string rule)
- 5.5 EOSAT-1's array
  - 5.5.1 Faces, wings and strings A/B · 5.5.2 SADA tracking and the stuck-drive case · 5.5.3 Mass and specific power
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE5.1 *String design.* Inputs: EXT-S3-01/02/03 (18 cells per string), eps.yaml `battery.soc_100_v` 33.6, MPPT type
  (open question 1). Method: hot-EOL Vmp ≥ bus max + headroom; cold Voc ≤ converter rating. Result: 43.4 V BOL 28 °C,
  ≈ 37 V hot EOL. Check: compare with simulator constant `_SA_MPP_V` 32.4 V (finding F6).
- WE5.2 *Inverse sizing.* Inputs: nominal_imaging load 26.5 W, eclipse 34.9 min, K_EOL 267.2 W/m². Method: D1 chain
  Steps 1–5 with the tracked-wing cos β. Result: required wing area (to compute) vs configured 0.240 m². Check: forward
  generation of WE2.2.
- WE5.3 *One string lost, stuck SADA.* Inputs: string A/B mapping (eps_basic), `sada_tracking`. Method: closed form;
  simulator failure injection `solar_array_partial` and SADA stuck. Result: generation and margin with one string
  out (ECSS §5.2.2.2e) and with the |sin φ| frozen-wing law (manual: ~36 % loss).
- WE5.4 *Mass.* Inputs: manual wing assembly 1.07 kg each, wings 69.9 W BOL at normal incidence [H3.5]. Result:
  33 W/kg. Check: POWER_SIZING.md and SoA2026 product ranges.

**Figures.** 5.1 cell→string→wing hierarchy for EOSAT-1 (fig_s3_05_1_layout.py, schematic from EXT-S3-03); 5.2 string
I–V with one shaded cell, with and without bypass diodes (fig_s3_05_2_shading.py, tool eps_sizing); 5.3 generation
over an orbit: tracking, stuck at 0°, stuck at 90° (fig_s3_05_4_sada.py); 5.4 sizing nomograph for 6U tracked wings
(fig_s3_05_3_nomograph.py).

**Analysis scripts.** `05_string_design.py`, `05_inverse_sizing.py`, `05_string_loss_sada.py`.

**Problems (8).** Strings for a 14.4 V bus; bypass-diode dissipation; hot-spot temperature of a reverse-biased cell;
body-only 6U power; SADA rate requirement; wing count for a 50 W payload; array mass for flexible vs rigid; effect
of wing shadow on the ±Y body faces.

**Sources.** Rauschenbach1976, ECSS-E-ST-20 §5.5.2–5.5.4, ECSS-E-ST-20-08, SoA2026, ES-6Uarray, GSFC-STD-1000I, D1,
MIT-16.851.

---

### Chapter 6 — Lithium-ion cells (≈7 000 words)

**Learning outcomes.**
1. Explain Li-ion electrochemistry, the main cathode chemistries and the OCV–SoC relation.
2. Build and parameterise an equivalent-circuit cell model (R0 + RC) and predict voltage under a load profile.
3. Explain capacity fade and resistance growth from calendar and cycle ageing and their dependence on DoD,
   temperature, rate and end-of-charge voltage.
4. Estimate cycle life from open test data and judge how far laboratory data transfer to orbit.

**Sections.**
- 6.1 How a Li-ion cell works
  - 6.1.1 Electrodes, electrolyte, separator · 6.1.2 Chemistries for space (NMC, NCA, LCO, LFP) · 6.1.3 Form factors
- 6.2 Electrical behaviour
  - 6.2.1 OCV and hysteresis · 6.2.2 Internal resistance and polarisation · 6.2.3 Equivalent-circuit models ·
    6.2.4 Capacity, energy and rate
- 6.3 Thermal behaviour
  - 6.3.1 Heat generation · 6.3.2 Operating windows · 6.3.3 Low-temperature charging and lithium plating
- 6.4 Ageing
  - 6.4.1 SEI growth and calendar fade · 6.4.2 Cycle fade · 6.4.3 Models and their limits · 6.4.4 Open datasets
- 6.5 The EOSAT-1 cell
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE6.1 *Cell model from datasheet and open data.* Inputs: GS-cell (3.6 V nominal, 3500 mAh at 2.5 V, 3100 mAh at
  2.95 V, < 40 mΩ at 1 kHz), PCoE-battery data, EXT-S3-05. Method: fit OCV table and R0/RC. Result: parameter set.
  Check: discharge capacities to the two cut-offs within 3 %.
- WE6.2 *Linear OCV of the simulator vs the fitted OCV.* Inputs: eps.yaml `soc_0_v` 24.0, `soc_100_v` 33.6. Result:
  SoC error of the linear model across the range; effect on the UV-flag SoC (45.8 %) [H7.4].
- WE6.3 *Cycle life.* Inputs: DoD 13.3 % [H5.2], 5566 cycles/yr [H5.4]. Method: D1 power-law fit to Preger2020 and
  GomSpace's 5500 cycles/yr projection. Result: ≈ 27 300 cycles vs 16 700 required (ratio 1.63) [H5.5]. Check:
  sensitivity to temperature (10/25/35 °C datasets).

**Figures.** 6.1 cell cross-section (schematic); 6.2 OCV–SoC: fitted vs linear simulator model (fig_s3_06_3_ocv.py);
6.3 voltage response to a load step, measured vs ECM (fig_s3_06_2_ecm.py, PCoE data); 6.4 cycle life vs DoD with the
EOSAT-1 point (fig_s3_06_4_cycle_life.py, Preger2020 data).

**Analysis scripts.** `06_cell_fit.py`, `06_ocv_compare.py`, `06_cycle_life.py`.

**Problems (8).** Energy from capacity and voltage curve; R0 from a pulse; heat at 1C; charge limit at 0 °C;
calendar vs cycle fade over 3 years; DoD for a 5-year mission; effect of 4.0 vs 4.2 V EOCV; compare LFP and NMC packs
for EOSAT-1.

**Sources.** McKissock2009, Ang2021, ECSS-E-HB-20-02, Preger2020, PCoE-battery, PyBaMM, GS-cell, SoA2026, D1.

---

### Chapter 7 — Battery design, sizing and safety (≈7 500 words)

**Learning outcomes.**
1. Size a battery from eclipse energy, DoD limit, cycle life, safe-mode endurance and launch-phase needs.
2. Choose series/parallel configuration from bus voltage and fault tolerance, and analyse open- and short-circuit
   cell failures.
3. Apply the safety requirements of JSC-20793, the CubeSat Design Specification and launch-provider documents
   (inhibits, protection, venting, thermal-runaway propagation).
4. Specify battery thermal control and heater power.
5. Plan battery handling, storage and the logbook from acceptance to launch.

**Sections.**
- 7.1 Battery sizing
  - 7.1.1 Eclipse energy and DoD · 7.1.2 Cycle life · 7.1.3 Survival and safe mode · 7.1.4 LEOP before wing
    deployment
- 7.2 Pack configuration
  - 7.2.1 Series, parallel and voltage window · 7.2.2 Cell matching · 7.2.3 Single cell failure: open, short, bypass
- 7.3 Battery management
  - 7.3.1 Monitoring · 7.3.2 Balancing · 7.3.3 Protection functions and where they live
- 7.4 Safety
  - 7.4.1 Hazards · 7.4.2 JSC-20793 · 7.4.3 CubeSat inhibits and RBF · 7.4.4 Thermal-runaway propagation
- 7.5 Thermal design of the battery
  - 7.5.1 Heat balance · 7.5.2 Heater sizing and thermostat
- 7.6 From acceptance to launch: storage, charge state, logbook
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE7.1 *Is 100 Wh the right battery?* Inputs: eclipse energy 13.3 Wh [H5.1], DoD limit 35 % (manual), 87 Wh window
  [EXT-S3-04], safe-mode load (manual SAFE ~20 W; to recompute from aocs.yaml COARSE_SUN 4 W + OBC 6 + RX 1.5 +
  heaters), LEOP tumbling generation (WE2.3). Method: four sizing cases. Result: governing case (to compute).
- WE7.2 *One cell failed.* Inputs: 8S-1P, cell 2.5–4.2 V, bus ladder (simulation.yaml `bus_protection`). Method: OCV
  with 7 cells; capacity with an open cell (pack lost, 1P). Result: 29.4 V max with a shorted cell, 1.0 V above UV flag;
  open cell loses the whole 1P string [H7.2–H7.3]. Check: simulator `bat_cell_failure` injection (−3.7 V).
- WE7.3 *Battery heater.* Inputs: tcs.yaml battery node (C = 540 J/K, couplings 0.25 and 0.05 W/K), heater 8 W ON 5 /
  OFF 10 °C, BPX heater 6 W. Method: lumped transient through eclipse at cold case. Result: duty and orbit-average
  heater power. Check: simulator orbit-average `htr_bat` 0.37–0.64 W.

**Figures.** 7.1 battery sizing cases bar chart (fig_s3_07_1_sizing.py); 7.2 pack voltage window healthy vs one cell
shorted against the protection ladder (fig_s3_07_2_cell_failure.py, simulation.yaml); 7.3 inhibit scheme from
deployment switches to loads (schematic, CDS14.1); 7.4 battery temperature through an eclipse with heater
(fig_s3_07_4_heater.py).

**Analysis scripts.** `07_battery_sizing.py`, `07_cell_failure.py`, `07_heater.py`.

**Problems (8).** 4S-2P vs 8S-1P for EOSAT-1; cell bypass device trade; balancing current needed; venting path
design; heater with 30 % lower coupling; storage SoC and self-discharge over 6 months on the shelf; inhibit count for
a propulsive CubeSat; whether the 100 Wh airline note matters.

**Sources.** ECSS-E-ST-20 §5.6, JSC-20793D, Jeevarajan2014, Darcy2018, McKissock2009, Ang2021, CDS14.1,
LSP-REQ-317, GS-BPX, GS-cell, ECSS-Q-ST-40, D1.

---

### Chapter 8 — Power architectures: DET, MPPT and the bus (≈7 000 words)

**Learning outcomes.**
1. Describe direct-energy-transfer (shunt-regulated) and peak-power-tracking architectures and derive the power each
   delivers over an orbit.
2. Compare regulated, semi-regulated and unregulated (battery-clamped) buses for efficiency, mass, user design and
   fault behaviour.
3. Run a weighted trade study for a CubeSat EPS architecture with an explicit evaluation matrix.
4. Identify EOSAT-1's architecture and the consequences of its choices.

**Sections.**
- 8.1 Getting array power to the bus
  - 8.1.1 Direct energy transfer and shunt regulation · 8.1.2 Series MPPT · 8.1.3 Where DET loses and where MPPT loses
- 8.2 Bus types
  - 8.2.1 Fully regulated · 8.2.2 Sun-regulated · 8.2.3 Battery-clamped · 8.2.4 Distributed point-of-load rails
- 8.3 Architecture trade
  - 8.3.1 Criteria · 8.3.2 Evaluation matrix · 8.3.3 Sensitivity
- 8.4 EOSAT-1's architecture
  - 8.4.1 Series MPPT onto a 24–33.6 V battery bus · 8.4.2 String voltage and converter topology · 8.4.3 What the
    simulator models
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE8.1 *DET vs MPPT over one EOSAT-1 orbit.* Inputs: EXT-S3-01/02/03, battery OCV line, array temperature 65 °C and
  eclipse-exit −60 °C [EXT-S3-07]. Method: operating point at battery voltage (DET) vs MPP × 0.97 (MPPT). Result:
  orbit-average energy gain of MPPT (to compute). Check: Rojas2020 trends.
- WE8.2 *Architecture trade matrix.* Criteria: delivered energy, mass, part count, fault tolerance, user rail
  complexity, EMC. Options: DET + clamped bus; buck MPPT + clamped bus; boost MPPT + clamped bus; regulated 28 V bus.
  Result: weighted matrix with sensitivity on weights.

**Figures.** 8.1 DET and MPPT block diagrams (schematic); 8.2 operating point on the array I–V as battery voltage
moves through an orbit (fig_s3_08_2_det_point.py); 8.3 delivered power over an orbit, DET vs MPPT
(fig_s3_08_3_det_vs_mppt.py); 8.4 trade-study matrix (fig_s3_08_4_trade.py as table image or Markdown table).

**Analysis scripts.** `08_det_vs_mppt.py`, `08_trade.py`.

**Problems (7).** Shunt dissipation at BOL; MPPT gain at cold eclipse exit; bus regulation requirement for a user;
battery-clamped bus at 4S; boost vs buck losses; DET with a 6-cell-short string; sensitivity of the trade to weights.

**Sources.** Rojas2020, ECSS-E-ST-20 §5.7, ECSS-E-ST-20-20, ECSS-E-HB-20-20, SoA2026 §3.6, D1.

---

### Chapter 9 — Power conditioning and charge control (≈6 500 words)

**Learning outcomes.**
1. Analyse buck, boost and buck-boost converters in continuous conduction and compute efficiency from loss terms.
2. Explain and simulate MPPT algorithms (perturb-and-observe, incremental conductance) and their tracking losses.
3. Design CC–CV charge control with temperature and voltage limits and explain the CV taper.
4. Check converter stability against a constant-power load and bus impedance requirements.

**Sections.**
- 9.1 Switching converters
  - 9.1.1 Buck · 9.1.2 Boost · 9.1.3 Losses and efficiency · 9.1.4 Point-of-load converters
- 9.2 Maximum power point tracking
  - 9.2.1 Perturb and observe · 9.2.2 Incremental conductance · 9.2.3 Multiple maxima under partial illumination
    (ECSS §5.2.2.2f)
- 9.3 Charge control
  - 9.3.1 CC–CV · 9.3.2 Temperature compensation and inhibits · 9.3.3 End-of-charge voltage and life
- 9.4 Bus stability and impedance
  - 9.4.1 Negative incremental resistance of constant-power loads · 9.4.2 Output impedance requirement ·
    9.4.3 Bus capacitance and ripple
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE9.1 *MPPT converter.* Inputs: string Vmp 37–43 V [EXT-S3-03], bus 24–33.6 V, wing current at MPP. Method: buck
  design (duty, inductor, losses). Result: efficiency at three operating points vs 0.97 in eps_basic.
- WE9.2 *P&O tracking at eclipse exit.* Inputs: cold-array I–V [EXT-S3-07], step size. Method: time simulation.
  Result: energy lost in tracking per orbit.
- WE9.3 *The CV taper.* Inputs: eps.yaml `cv_taper_start_soc_pct` 90, `charge_efficiency` 0.94, charge limit 3.4 A
  [EXT-S3-04]. Method: compare simulator taper (linear in SoC) with CC–CV of the ECM. Result: time to full charge
  after a 13.3 % DoD eclipse.

**Figures.** 9.1 buck converter waveforms (fig_s3_09_1_buck.py); 9.2 P&O trajectory on the P–V curve
(fig_s3_09_2_po.py); 9.3 CC–CV charge after eclipse: ECM vs simulator taper (fig_s3_09_3_cccv.py); 9.4 bus impedance
mask vs converter output impedance (fig_s3_09_4_impedance.py).

**Analysis scripts.** `09_buck_design.py`, `09_mppt_sim.py`, `09_cccv.py`, `09_stability.py`.

**Problems (7).** Inductor ripple; conduction vs switching loss balance; P&O step-size trade; charge current at 0 °C;
CV voltage for 4.0 V/cell; input filter design; efficiency map for the EOSAT-1 POL rails [EXT-S3-08].

**Sources.** ECSS-E-ST-20 §5.7.2–5.7.5, ECSS-E-ST-20-20, ECSS-E-HB-20-20, Rojas2020, Ang2021, GS-BPX.

---

### Chapter 10 — Power distribution, protection, grounding and EMC (≈7 500 words)

**Learning outcomes.**
1. Design a power distribution unit: switched and unswitched lines, switches, current limiters and fuses.
2. Set over-current trip levels and coordinate protection so that a load fault does not propagate to the bus.
3. Size harness conductors and connector pins with derating (ECSS-Q-ST-30-11) and compute line drops.
4. Choose a grounding and bonding scheme and explain its EMC consequences for the power system.
5. Apply ECSS-E-ST-20-07 conducted emission and susceptibility requirements to converters and loads.

**Sections.**
- 10.1 Distribution architecture
  - 10.1.1 Unswitched lifelines · 10.1.2 Switched lines · 10.1.3 Redundant distribution paths
- 10.2 Protection devices
  - 10.2.1 Fuses · 10.2.2 Latching current limiters · 10.2.3 Trip curves and coordination · 10.2.4 Inrush
- 10.3 Harness
  - 10.3.1 Conductor sizing and derating · 10.3.2 Voltage drop and power loss · 10.3.3 Connectors
- 10.4 Grounding and bonding
  - 10.4.1 Single-point and distributed returns · 10.4.2 Chassis isolation · 10.4.3 Bonding
- 10.5 EMC of the power system
  - 10.5.1 Conducted emissions from converters · 10.5.2 Susceptibility of users · 10.5.3 Magnetic moment of current loops
- 10.6 EOSAT-1's PDM
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE10.1 *Trip levels.* Inputs: eps_basic `OC_THRESHOLDS` (obc 2.0 A … prop 0.8 A), line powers from eps.yaml and
  aocs.yaml at 24.0 V minimum bus. Method: nominal current at minimum bus × margin. Result: check that each trip
  exceeds the worst nominal current (e.g. FPA cooler 15 W / 24 V = 0.63 A vs 1.0 A; AOCS FINE 15 W / 24 V = 0.63 A vs
  0.8 A). Check: simulator OC events in the worst profile (none expected).
- WE10.2 *Harness loss.* Inputs: `harness_efficiency` 0.95 (array side), line lengths `[ASSUMPTION]`. Method: AWG
  sizing with derating. Result: drop and loss per line.
- WE10.3 *Battery pins.* Inputs: GS-BPX (6 A pins derated per ECSS-Q-ST-30-11, no internal over-current protection).
  Method: worst-case discharge current incl. `bus_short` injection (80 W). Result: where the battery fault protection
  must sit.

**Figures.** 10.1 EOSAT-1 PDM schematic with LCLs and trip levels (fig_s3_10_1_pdm.py); 10.2 LCL trip curve vs fuse
curve with inrush profile (fig_s3_10_2_trip.py); 10.3 grounding schemes (schematic); 10.4 converter conducted
emission spectrum vs a limit line (fig_s3_10_4_ce.py, illustrative; limit from ECSS-E-ST-20-07 if quotable).

**Analysis scripts.** `10_trip_levels.py`, `10_harness.py`, `10_battery_fault.py`.

**Problems (8).** Fuse vs LCL for a heater line; inrush of a 100 µF input; voltage drop budget; trip coordination
with two levels; magnetic moment of a battery loop; bonding resistance check; conducted emission filter; redundant
PDM path switching transient.

**Sources.** ECSS-E-ST-20 §5.8, ECSS-E-ST-20-20, ECSS-E-ST-20-07, ECSS-E-HB-20-07, ECSS-Q-ST-30-11, NASA-HDBK-4001A,
NASA-STD-4003A, NASA-HDBK-4002B, GS-BPX, CDS14.1.

---

### Chapter 11 — Fault management: under-voltage, load shed and safe mode (≈7 000 words)

**Learning outcomes.**
1. Perform an FMECA of a CubeSat EPS and identify single-point failures.
2. Design a voltage- or SoC-based protection ladder (UV flag, load shed levels, safe modes) and check that it
   separates nominal operation from failure cases.
3. Analyse the energy balance in safe mode and the time to recover after a deep discharge.
4. Trace each EPS protection to the operations card that responds to it (O1).
5. Evaluate a design against ECSS one-string-lost and one-cell-failed rules.

**Sections.**
- 11.1 What can go wrong
  - 11.1.1 EPS FMECA · 11.1.2 Failure propagation · 11.1.3 Detection: what telemetry sees
- 11.2 Protection ladders
  - 11.2.1 Voltage vs state of charge as the trigger · 11.2.2 Shed order and levels · 11.2.3 Hysteresis and restore
- 11.3 Safe mode and survival
  - 11.3.1 Safe-mode energy balance · 11.3.2 Recovery from deep discharge · 11.3.3 Negative energy balance in sunlight
- 11.4 Fault tolerance rules
  - 11.4.1 One string lost · 11.4.2 One cell failed · 11.4.3 Over-consumption of a load
- 11.5 EOSAT-1's ladder and its cards
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE11.1 *The ladder in SoC terms.* Inputs: simulation.yaml `bus_protection` (28.4/27.7/26.1/25.9 V, OV 34.0 V),
  `load_shed.levels_v`, linear OCV. Result: 45.8/38.5/21.9/19.8 % SoC; distance from the nominal eclipse minimum (≈ 86 %
  SoC) [H7.4, H5.2]. Check: simulator worst profile shed events (37–38 per 12 orbits).
- WE11.2 *One cell shorted.* Inputs: WE7.2. Result: ladder triggers at full charge; proposed cell-count-aware ladder
  (EXTENSION candidate, open question 3).
- WE11.3 *Safe-mode survival.* Inputs: SAFE loads (aocs.yaml COARSE_SUN 4 W, OBC 6, RX 1.5, heaters), tumbling or
  Sun-pointing generation. Result: energy balance and recovery time from 20 % SoC. Check: simulator run with
  `EPS_SET_MODE` safe.
- WE11.4 *Card trace.* Map CTG-001, CTG-005, CTG-009, CTG-012, CTG-013, CTG-023, CTG-024, EMG-002 to the protections
  they back up.

**Figures.** 11.1 EPS FMECA criticality matrix (fig_s3_11_1_fmeca.py); 11.2 protection ladder in volts and SoC with
nominal eclipse band (fig_s3_11_2_ladder.py, simulation.yaml); 11.3 simulated deep-discharge and recovery trace
(fig_s3_11_3_recovery.py, simulator run); 11.4 protection-to-card map (schematic).

**Analysis scripts.** `11_ladder.py`, `11_safe_mode.py`, `11_sim_failure_runs.py` (drives the simulator models with
failure injections; reads only).

**Problems (8).** Shed order for a mission with propulsion priority; hysteresis width; SoC vs voltage trigger with
cold battery; bus short detection time; lost body panel (CTG-024) budget; string-yield monitor threshold choice;
ladder for 7S operation; time to EMG-002 with arrays lost.

**Sources.** ECSS-E-ST-20 §5.2.2.2, §5.3, §5.6.2, §5.7.4, ECSS-Q-ST-30, Jacklin2019, Langer2016, O1, simulator configs.

---

### Chapter 12 — Energy balance and power budgets through the mission (≈8 000 words)

**Learning outcomes.**
1. Build mode-based power and energy budgets that meet ECSS-E-ST-20 §5.2 and apply phase-dependent margins (ECSS,
   GSFC-STD-1000I, D1 Table 8.4).
2. Compute the energy balance per orbit for each mission phase (LEOP, commissioning, routine, manoeuvre, safe, EOL).
3. Derive the sustainable duty cycle of a power-hungry mode.
4. Track budget evolution through ageing and β seasons and identify the sizing case.
5. Reconcile a spreadsheet budget, a closed-form model and a time-stepped simulation.

**Sections.**
- 12.1 Power and energy budgets
  - 12.1.1 Peak and average · 12.1.2 Mode tables · 12.1.3 Margins and their definitions
- 12.2 Budgets through the mission
  - 12.2.1 Launch and LEOP · 12.2.2 Commissioning · 12.2.3 Routine operations and imaging · 12.2.4 Manoeuvres ·
    12.2.5 Safe mode · 12.2.6 End of life and passivation
- 12.3 Sustainable duty cycles
- 12.4 Seasons and ageing
- 12.5 Three ways to the same answer
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE12.1 *Nominal budget.* Inputs: unit powers (eps.yaml, aocs.yaml, tcs.yaml), TX duty 0.499 [H4.2]. Result: 22.9 W
  load, 45.7 W EOL generation at worst β, margin 35.9 Wh/orbit, GSFC margin 49.9 % [H4.3, H6.1, H6.3]. Check:
  power_budget.py 22.9 W / 45.1 W / 35.0 Wh.
- WE12.2 *Imaging duty.* Inputs: imaging increment (payload 5.5 W, FPA cooler 15 W, AOCS FINE 15 W vs 9 W). Result:
  break-even and 10 %-margin duty (simulator: 96 % / 78 % at worst β). Check: thermal limit 32 % binds first (manual).
- WE12.3 *LEOP.* Inputs: body-only areas, tumbling factor 0.25, LEOP loads, initial SoC 90 % (simulation.yaml).
  Result: battery clock before wing deployment. Check: O1 ch. 14 LEOP abort rules (SoC < 50 %).
- WE12.4 *Manoeuvre.* Inputs: prop.yaml catbed 12 W, valves 2 W, 20 min preheat, 32 s burn. Result: per-orbit cost
  (simulator 25.8 W load). 
- WE12.5 *Budget with ECSS failures.* Inputs: one string lost (WE5.3), one cell failed (WE7.2). Result: margin vs the
  ≥ 5 % at AR rule.

**Figures.** 12.1 stacked load by line over one orbit, nominal and imaging (fig_s3_12_1_load_stack.py, simulator
export); 12.2 per-orbit energy balance by mission phase (fig_s3_12_2_phases.py); 12.3 margin vs phase against GSFC
and ECSS thresholds (fig_s3_12_3_margins.py); 12.4 sustainable imaging duty vs β and age (fig_s3_12_4_duty.py).

**Analysis scripts.** `12_budget.py`, `12_phases.py`, `12_duty_cycle.py`, `12_sim_export.py` (runs
`sim/tools/power_budget.py --report json` and stores the output under analysis/out/).

**Problems (9).** Budget at Phase A with 20 % margin; GSFC vs ECSS margin on one budget; add a 10 W payload;
dawn–dusk orbit budget; imaging duty at BOL; budget with the AOCS at the iADCS400 figure (2 W nominal); passivation
sequence energy; manoeuvre every orbit vs once a day; commanding duty sensitivity.

**Sources.** ECSS-E-ST-20 §5.2, ECSS-E-ST-10, GSFC-STD-1000I, D1, O1, Zhu-CubeSat, SoA2026.

---

### Chapter 13 — Modelling and simulating the power system (≈6 500 words)

**Learning outcomes.**
1. Choose model fidelity for each EPS element (array, converter, battery, loads) for design, verification and
   operations.
2. Describe the EOSAT-1 simulator's EPS model, its assumptions and its validated range.
3. Validate a model against independent analysis and open data, with stated uncertainty (ECSS-E-ST-10-02 analysis as
   a verification method).
4. Use the simulator and the C2O tools to answer a design question and judge where they disagree.

**Sections.**
- 13.1 Why model the EPS
  - 13.1.1 Design, verification, training · 13.1.2 Fidelity levels
- 13.2 Element models
  - 13.2.1 Array: K-constant vs I–V · 13.2.2 Converter: efficiency vs switching · 13.2.3 Battery: energy bucket vs ECM
    vs physics · 13.2.4 Loads
- 13.3 The EOSAT-1 simulator model
  - 13.3.1 Structure of eps_basic · 13.3.2 Illumination authority · 13.3.3 Failure injection · 13.3.4 Known limits
- 13.4 Validation
  - 13.4.1 Closed form vs simulation · 13.4.2 Against open data · 13.4.3 Configuration control and tests
- 13.5 Using the C2O tools
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE13.1 *Closed form vs simulator.* Inputs: NUMBERS H3. Result: +1.3 to +1.6 % difference; attribution (penumbra,
  noise, SADA slew). 
- WE13.2 *Battery model comparison.* Inputs: simulator battery (linear OCV, R 0.05 Ω, η 0.94) vs tools/battery_cycling
  ECM (EXT-S3-05). Result: SoC and voltage traces for one nominal orbit and one worst-profile day.

**Figures.** 13.1 fidelity ladder (schematic); 13.2 eps_basic data flow (schematic from the source); 13.3 closed form
vs simulator generation over a year (fig_s3_13_3_validation.py); 13.4 battery voltage: simulator vs ECM
(fig_s3_13_4_battery_models.py).

**Analysis scripts.** `13_validation.py`, `13_battery_models.py`.

**Problems (6).** Add penumbra to the closed form; error budget of K; effect of noise on margin estimates; design a
regression test for the K constant; when a K-constant model fails (partial shading); propose a simulator upgrade
and its validation case.

**Sources.** ECSS-E-ST-10-02, ECSS-E-ST-20 §5.5.3b, pvlib, PyBaMM, PCoE-battery, Preger2020, simulator source.

---

### Chapter 14 — Verifying the power system: analysis, inspection and test (≈7 500 words)

**Learning outcomes.**
1. Build an EPS verification matrix and plan the test sequence from cell to spacecraft.
2. Specify solar-cell, panel and array tests (lot acceptance, flasher and steady-state simulators, calibrated I–V,
   electroluminescence) and judge simulator classification and calibration.
3. Specify battery cell screening and battery acceptance (capacity, impedance, self-discharge, matching, vibration,
   thermal vacuum) to JSC-20793 and ECSS-E-HB-20-02.
4. Plan end-to-end tests: power-on, load profiles, eclipse simulation with a solar-array simulator, protection tests.
5. Define pass/fail criteria and the data needed for the in-orbit baseline.

**Sections.**
- 14.1 Verification planning
  - 14.1.1 Verification matrix · 14.1.2 Model philosophy (EM, QM, PFM) · 14.1.3 Test sequence
- 14.2 Solar cells and arrays
  - 14.2.1 Lot acceptance · 14.2.2 Solar simulators and AM0 calibration · 14.2.3 Panel and wing tests ·
    14.2.4 Deployment tests
- 14.3 Batteries
  - 14.3.1 Cell screening · 14.3.2 Battery acceptance · 14.3.3 Safety tests · 14.3.4 Storage and handling during AIT
- 14.4 Power conditioning and distribution
  - 14.4.1 Unit tests · 14.4.2 Protection tests
- 14.5 System-level tests
  - 14.5.1 Solar-array simulators and battery simulators · 14.5.2 End-to-end and day-in-the-life tests ·
    14.5.3 EMC tests · 14.5.4 Environmental test sequence and electrical performance between tests
- 14.6 Test as you fly
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE14.1 *Verification matrix.* Inputs: WE1.1 requirements. Result: method and level for each.
- WE14.2 *Flasher measurement to orbit power.* Inputs: EXT-S3-01, simulator irradiance class, measurement at 25 °C,
  calibration uncertainty. Method: translate to 28 °C AM0, then to 65 °C EOL. Result: predicted wing power with
  uncertainty band. Check: H3.5.
- WE14.3 *Battery acceptance criteria.* Inputs: GS-cell, GS-BPX. Result: capacity ≥ x, impedance ≤ y, matching ≤ z
  (to define with ECSS-E-HB-20-02/Ang2021).
- WE14.4 *Day-in-the-life profile.* Inputs: power_budget.py nominal timeline. Result: SAS current profile for a
  ground test.

**Figures.** 14.1 test flow cell→spacecraft (schematic); 14.2 calibrated I–V with uncertainty envelope
(fig_s3_14_2_iv_cal.py); 14.3 battery acceptance capacity/impedance scatter with limits (fig_s3_14_3_acceptance.py,
illustrative from PCoE data); 14.4 SAS profile for a day-in-the-life test (fig_s3_14_4_sas.py).

**Analysis scripts.** `14_iv_translation.py`, `14_acceptance.py`, `14_ditl_profile.py`.

**Problems (7).** Simulator spectral mismatch correction; calibration uncertainty budget; acceptance criteria from
datasheet spread; test sequence for a proto-flight model; protection test without damaging the battery; EMC test
configuration with a SAS; what to measure before shipment for the in-orbit baseline.

**Sources.** ECSS-E-ST-10-02, ECSS-E-ST-10-03, ECSS-E-ST-20 §5.11, ECSS-E-ST-20-08, ECSS-E-HB-20-02, ECSS-E-ST-20-07,
GEVS, GSFC-STD-1000I rule 2.24, JSC-20793D, Ang2021, Scheiman2002, Myers2018, Venturini2017, CDS14.1.

---

### Chapter 15 — From design to operations: in-orbit power management and trending (≈6 000 words)

**Learning outcomes.**
1. Plan the in-orbit power checkout (O1 COM-001) and turn its measurements into a flight baseline.
2. Estimate array degradation and battery capacity from housekeeping telemetry.
3. Write power constraints for mission planning (imaging duty, eclipse-exit SoC) from the design analysis.
4. Plan end-of-life passivation of the EPS.

**Sections.**
- 15.1 Handing the EPS to operations
  - 15.1.1 What operations need from design · 15.1.2 Limits and monitoring definitions
- 15.2 Commissioning the power system
  - 15.2.1 The power checkout · 15.2.2 Measured vs predicted
- 15.3 Trending
  - 15.3.1 Array yield and degradation · 15.3.2 Battery capacity and resistance estimation · 15.3.3 Seasonal effects
- 15.4 Power in planning
  - 15.4.1 Constraints · 15.4.2 Eclipse-exit SoC check
- 15.5 End of life
  - 15.5.1 Passivation of batteries and arrays · 15.5.2 Disposal constraints
- Summary · Problems · References

**EOSAT-1 worked examples.**
- WE15.1 *Commissioning baseline.* Inputs: simulated COM-001 run (string currents 0x012B–0x0130, bus voltage, SoC).
  Method: least-squares fit of K and load. Result: measured margin vs 35.9 Wh/orbit predicted.
- WE15.2 *Capacity estimation.* Inputs: simulator SoC/current telemetry with injected 10 % fade (tools/battery_cycling).
  Method: coulomb counting between two OCV rest points. Result: capacity estimate and uncertainty.
- WE15.3 *Planner constraint.* Inputs: sustainable imaging duty (WE12.2), planner.yaml warning at 77 %. Result: the
  derivation behind the planner number.

**Figures.** 15.1 commissioning measured vs predicted generation (fig_s3_15_1_commissioning.py); 15.2 string-yield
trend over a simulated year (fig_s3_15_2_yield.py); 15.3 capacity estimate convergence (fig_s3_15_3_capacity.py).

**Analysis scripts.** `15_baseline_fit.py`, `15_capacity_estimation.py`.

**Problems (6).** Detect a 5 % string loss in noise; capacity with a cold battery; seasonal β effect on trend;
eclipse-exit SoC rule for planners; passivation sequence for a battery-clamped bus; what a design team should do with a
measured margin 30 % below prediction.

**Sources.** O1, ECSS-E-ST-20 §5.2, ECSS-E-ST-10-02, McKissock2009, Ang2021, PCoE-battery, CDS14.1.

---

### Appendices (≈7 000 words in total)

- **Appendix A — Derivations.** Eclipse fraction (cylindrical and conical); orbit-average projected area per face;
  single-diode fit equations; buck converter ripple and losses; ECM step response; rainflow counting. Each derivation
  with its numerical check script (`analysis/A_*.py`).
- **Appendix B — EOSAT-1 EPS data sheet.** Every EPS value in the volume with its source (config path, extension ID,
  NUMBERS row), generated by `analysis/B_datasheet.py` from the configs, so the table cannot drift.
- **Appendix C — Tool validation cases.** The benchmark cases of tools/eps_sizing and tools/battery_cycling (TOOLS.md
  §2) with results.
- **Appendix D — Glossary and symbols** (English; French added after the author's review), with ECSS/NASA term pairs.

Front matter (`00_front_matter.md`) and back matter (`99_back_matter.md`) follow O1's model: How to use this book, the
flight example, numbers, conventions, Using this book with the C2O tools; About this book, Licence, Acknowledgement of
generative AI (AIA label), Colophon.

### Word count

| Chapter | Words |
|---|---|
| 1 Requirements | 5 500 |
| 2 Sunlight, orbit, eclipse | 7 000 |
| 3 Solar cells | 7 500 |
| 4 Degradation | 7 000 |
| 5 Array design | 7 500 |
| 6 Li-ion cells | 7 000 |
| 7 Battery design and safety | 7 500 |
| 8 Architectures | 7 000 |
| 9 Conditioning | 6 500 |
| 10 Distribution, protection, EMC | 7 500 |
| 11 Fault management | 7 000 |
| 12 Budgets | 8 000 |
| 13 Modelling | 6 500 |
| 14 Verification and test | 7 500 |
| 15 Operations hand-over | 6 000 |
| Appendices A–D | 7 000 |
| Front and back matter | 3 000 |
| **Total** | **≈ 114 000** |

## Interfaces with other volumes

| Volume | S3 takes | S3 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Sizing chain (§9.2–9.3), margin policy Table 8.4, mode budget method (§8.4), Preger cycle-life fit, EOSat-3U example for regression | Full derivation and validation behind D1's power chapter; EOSAT-1 power numbers for D1's next edition |
| D2 *Space Systems Engineering* | Requirement, verification-matrix and review conventions; margin philosophy | EPS as a worked subsystem example of budgets and margins |
| D3 *Space Environment* | Trapped-particle and solar-proton spectra for 513 km SSO, charging environment | Solar-cell response (equivalent fluence, DDD) as an applied example |
| D4 *Product Assurance and Reliability* | FMECA method, derating policy (ECSS-Q-ST-30-11), reliability data | EPS FMECA (Ch. 11), battery safety hazard analysis (Ch. 7) |
| S1 *Spacecraft Structures* | Wing and HDRM mass, deployment loads, battery mounting | Masses: wings 1.07 kg each, BPX 0.5 kg; battery venting and mounting needs |
| S2 *Spacecraft Thermal Control* | Wing and body-panel temperatures (EXT-S3-07), battery node and heater model | Dissipation per line, battery heat (I²R + charge loss), heater power budget |
| S4 *Attitude Determination and Control* | AOCS mode powers, sun vector, safe attitudes, SADA as an actuator | Power-optimal attitudes, power limits on FINE_POINT duty, SADA failure cases |
| S5 *Orbit Determination, Control and Propulsion* | Orbit (note N1 on altitude vs mean motion), manoeuvre power profile (catbed 12 W, valves 2 W) | Manoeuvre energy cost and constraints; prop line shed priority |
| S6 *Onboard Computers and FPGAs* | OBC power, PDU housekeeping split (3 W + 3 W), latch-up and reset behaviour | Bus quality (ripple, transients, UV) the OBC must tolerate; reset on power cycling |
| S7 *Flight Software* | FDIR implementation (S12/S19, load shed, safe mode) | Protection ladder logic and thresholds, string-yield monitors |
| S8 *Spacecraft Communications* | TX DC power by tier (5/11 W), RX 1.5 W, beacon 1.8 W | TX duty limits from the energy balance |
| P1 *Optical Payloads* | Payload imaging/standby powers (5.5/2.4 W), FPA cooler 15 W | Sustainable imaging duty (Ch. 12) |
| P2 *RF Payloads* | Power profiles of RF payloads (as an alternative example) | Sizing method for high-peak RF loads |
| V1 *Assembly, Integration and Test* | Test facility conventions, environmental sequence | EPS test chapter content: SAS, battery handling, end-to-end tests (Ch. 14) |
| V2 *Launch Interfaces and Procurement* | Dispenser rules (inhibits, RBF, battery state at launch), procurement of COTS cells and packs | Battery and inhibit design (Ch. 7, 10), launch-phase SoC and storage |
| O1 *Spacecraft Mission Operations* | Number log, power cards (CTG-001/005/009/012/013/023/024, EMG-002, COM-001, LEOP-007) | Design rationale behind every power card threshold; corrections S3-DR-01 to S3-DR-05 and S3-DR-25/26 for the next O1 edition |
| O2 *Signals from Orbit* | — (no direct dependency) | TX power availability for link experiments |
| O3 *Space Situational Awareness Analysis* | — | Array area and attitude for drag/SRP area estimates |
| L1 *Space Law, Licensing and Export* | Battery transport and launch-safety regulation context | — |
| L2 *Space Sustainability* | Passivation requirements | EPS passivation design (Ch. 15) |

## Open questions for the author (8)

1. **Array-to-bus architecture.** The manual describes an MPPT feeding an unregulated battery bus; eps_basic calls the
   bus "direct-energy transfer" yet applies a 0.97 MPPT efficiency and publishes a string MPP of 32.4 V, below the
   33.6 V maximum bus. Which is EOSAT-1: buck MPPT with longer strings (proposed EXT-S3-03, 18 cells), boost MPPT, or
   DET? The answer fixes Ch. 5, 8 and 9.
2. **Battery parameters.** Keep the config's 100 Wh, 0.05 Ω and 33.6 V end of charge, or move toward the BPX datasheet
   (87 Wh usable window, about 0.3 Ω, 32.0 V recommended)? The book can use config values and show the datasheet case
   as a sensitivity (current plan), or the config can change first.
3. **Single-cell failure.** With 8S-1P and a ladder fixed in volts, one shorted cell leaves the bus 1.0 V above the UV
   flag at full charge (H7.2–H7.3), against ECSS one-cell-failure tolerance. Teach it as a design finding with a
   proposed cell-count-aware ladder, or change EOSAT-1's design (e.g. bypass device, 4S-2P)?
4. **Nominal load figure.** Confirm 22.9 W (power_budget.py, O1 log) as the book's nominal load; the manual's mode
   table (~29 W) and an eps.yaml comment (28.8 W) are stale.
5. **New tools.** Approve `tools/eps_sizing/` and `tools/battery_cycling/` as S3-owned C2O tools (no TOOL_MAP.md
   exists yet), or fold them into SpaceCDF's power module in `design/`?
6. **Simulator upgrades.** Should the book ask for an I–V/string model and TCS-coupled array temperature in eps_basic
   (so Ch. 5 and 8 can be flown), or document the K-constant model as a deliberate simplification?
7. **Radiation tool.** SPENVIS (registration) or AE9/AP9 (free download) as the series' standard for the Ch. 4
   fluence calculation, shared with D3?
8. **Named cell.** Accept AZUR 3G30-Advanced (EXT-S3-01, parameters from the NASA SoA table) as EOSAT-1's cell for
   the whole series, and the 30.18 cm² area pending a datasheet?
