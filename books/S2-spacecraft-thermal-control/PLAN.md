# S2 — *Spacecraft Thermal Control: Design, Analysis and Test* — chapter plan

Volume S2 of the open space book series, CC BY 4.0. Author and editor: Franz Newland. Plan pass 0, 2026-12-01.
Companion files: `SOURCES.md` (keys used below), `NUMBERS.md`, `EOSAT1_EXTENSIONS.md` (X1–X7; X8 proposed), `TOOLS.md`.

## Purpose and audience

The book teaches a final-year undergraduate, a graduate student or an early-career engineer who has met spacecraft
design in D1, *Concurrent Spacecraft Design*, to do the work of a thermal engineer on a small spacecraft: set the
thermal requirements, predict the orbital environment, build and solve a thermal mathematical model, choose and
size coatings, insulation, radiators, heaters and the occasional variable device, set uncertainty and margins, plan
and run thermal-balance and thermal-vacuum tests, correlate the model to the test, and hand the operations team the
limits, heater logic and predictions it will fly with (O1, *Spacecraft Mission Operations*).

One spacecraft carries the book: EOSAT-1, the 6U Earth-observation CubeSat of the series (513 km SSO, 97.39°,
LTAN ≈ 10:00, β −20.8° to −31.2° all year, eclipse 33–35 min every orbit), whose 16-node thermal network, three
heaters and cooled imager already fly on the open simulator. The author's OBC thermal study
(`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`), which took the simulator from a fixed-sink zone model to a physical
network and moved the OBC limits towards hardware, is the first worked case and returns as the end-to-end study of
Chapter 12.

The method throughout: derive the equation, check it by a second route, compute EOSAT-1's number with a script in
`analysis/`, compare it with the simulator, and say how it is verified. Every chapter ends with problems; many use
the C2O thermal network tool (`tools/thermnet/`, TOOLS.md) or the simulator.

**Length.** 15 chapters and 6 appendices (A–F); about 118 500 words planned, 105 363 words as drafted (see *Plan as written*).

**Parts.**
- Part I — The problem and its physics (Ch. 1–6)
- Part II — Thermal hardware (Ch. 7–10)
- Part III — Design cases, margins and a full study (Ch. 11–12)
- Part IV — Verification and operations (Ch. 13–15)
- Part V — Reference (App. A–F)

Conventions for this plan: config paths are relative to `sim/configs/eosat1/`; "NUMBERS Hn" points to the pass-0
result; figure files are `figures/out/fig_S2_<ch>_<n>_<slug>.png` drawn by `figures/scripts/fig_S2_<ch>_<n>_<slug>.py`
(matplotlib, data from the named analysis script's JSON). Analysis scripts are numbered by chapter.


## Plan as written (updated by the volume review, 2026-12-03)

The chapters win where they and the plan below differ (brief §9). This section records the volume as drafted; the
per-chapter plans that follow are the pass-0 intentions and are kept for the record.

**Files, words, figures and tables.** Total 105 363 words including front and back matter.

| File | Title | Words | Figures | Tables |
|---|---|---|---|---|
| `00_front_matter.md` | How to Use This Book | 1 321 | 0 | 0 |
| `01_thermal_control_lifecycle.md` | Chapter 1 — Thermal control in the spacecraft lifecycle | 6 955 | 3 | 2 |
| `02_orbital_thermal_environment.md` | Chapter 2 — The orbital thermal environment | 7 990 | 6 | 5 |
| `03_surfaces_coatings.md` | Chapter 3 — Surfaces: absorptance, emittance and coatings | 6 179 | 3 | 3 |
| `04_view_factors_radiative_exchange.md` | Chapter 4 — View factors and radiative exchange | 5 791 | 4 | 2 |
| `05_conduction_contact.md` | Chapter 5 — Conduction and contact conductance | 6 248 | 3 | 2 |
| `06_thermal_models.md` | Chapter 6 — Thermal mathematical models | 6 266 | 4 | 1 |
| `07_insulation_mli.md` | Chapter 7 — Insulation: MLI and low-emittance finishes | 5 301 | 3 | 1 |
| `08_radiators_heat_transport.md` | Chapter 8 — Radiators and heat transport | 6 093 | 3 | 1 |
| `09_heaters_thermostats.md` | Chapter 9 — Heaters, thermostats and thermal control software | 7 120 | 3 | 5 |
| `10_variable_storage_devices.md` | Chapter 10 — Variable and storage devices for small spacecraft | 5 536 | 3 | 3 |
| `11_worst_cases_margins.md` | Chapter 11 — Worst cases, uncertainty and margins | 5 933 | 4 | 4 |
| `12_obc_thermal_case.md` | Chapter 12 — The OBC thermal case: an end-to-end study | 6 182 | 3 | 3 |
| `13_thermal_testing.md` | Chapter 13 — Thermal testing: thermal balance and thermal vacuum | 7 726 | 3 | 7 |
| `14_correlation.md` | Chapter 14 — Test–model correlation and the flight model | 5 065 | 3 | 2 |
| `15_operations.md` | Chapter 15 — Thermal control in operations | 5 939 | 3 | 4 |
| `91_appendix_a_constants.md` | Appendix A — Constants, units and property tables | 1 051 | 0 | 6 |
| `92_appendix_b_derivations.md` | Appendix B — Derivations | 1 482 | 0 | 0 |
| `93_appendix_c_tools.md` | Appendix C — The C2O thermal tools: user guide and validation cases | 1 256 | 0 | 3 |
| `94_appendix_d_eosat1_model.md` | Appendix D — The EOSAT-1 thermal model | 1 451 | 0 | 6 |
| `95_appendix_e_glossary.md` | Appendix E — Glossary | 850 | 0 | 0 |
| `96_appendix_f_design_review_register.md` | Appendix F — Design-review findings register | 2 114 | 0 | 1 |
| `99_back_matter.md` | About This Book | 1 514 | 0 | 0 |

**Sections as written (## level).**

- **Chapter 1 — Thermal control in the spacecraft lifecycle**: Learning objectives; 1.1 What thermal control is for; 1.2 Requirements and temperature definitions; 1.3 Thermal work across the lifecycle; 1.4 EOSAT-1: the spacecraft this book designs; 1.5 How to use this book with the C2O tools and the simulator; Summary; Problems
- **Chapter 2 — The orbital thermal environment**: Learning objectives; 2.1 Direct sunlight; 2.2 Earth's reflected and emitted radiation; 2.3 Orbit geometry; 2.4 Fluxes on a spacecraft; 2.5 Design environments; Summary; Problems
- **Chapter 3 — Surfaces: absorptance, emittance and coatings**: Learning objectives; 3.1 Radiative properties of real surfaces; 3.2 Equilibrium temperature of a surface; 3.3 Coatings used on small spacecraft; 3.4 Degradation in orbit; 3.5 Measuring α and ε; outgassing and contamination control; 3.6 Worked example 3.3: the deployable wings as two-sided plates; Summary; Problems
- **Chapter 4 — View factors and radiative exchange**: Learning objectives; 4.1 Configuration factors; 4.2 The Earth as seen from a plate; 4.3 Radiative exchange in enclosures; 4.4 Numerical view factors; 4.5 EOSAT-1's internal radiation and its wings; Summary; Problems
- **Chapter 5 — Conduction and contact conductance**: Learning outcomes; 5.1 Fourier conduction in spacecraft structures; 5.2 Radiating fins and panels; 5.3 Interfaces; 5.4 Capacitance and time constants; 5.5 EOSAT-1's conductances, joint by joint; 5.6 Summary; 5.7 Problems
- **Chapter 6 — Thermal mathematical models**: Learning outcomes; 6.1 From spacecraft to nodes; 6.2 Steady state; 6.3 Transient solution; 6.4 Model checking; 6.5 Industrial practice: GMM/TMM, data exchange, model reports; 6.6 The EOSAT-1 network in the book's solver; 6.7 Summary; 6.8 Problems
- **Chapter 7 — Insulation: MLI and low-emittance finishes**: Learning outcomes; 7.1 Radiation shields in series; 7.2 Real blankets: seams, penetrations, edges, compression; 7.3 Construction and handling: materials, venting, grounding, attachment; 7.4 Insulation on CubeSats: deployer constraints and internal alternatives; 7.5 EOSAT-1: no external MLI; the battery and imager trade; 7.6 Summary; 7.7 Problems
- **Chapter 8 — Radiators and heat transport**: Learning outcomes; 8.1 Radiator sizing; 8.2 Getting heat to the radiator: conduction paths and straps; 8.3 Heat pipes; 8.4 Deployable radiators and surface-area limits; 8.5 EOSAT-1's −Z imager radiator: an instrument thermal island; 8.6 Summary; 8.7 Problems
- **Chapter 9 — Heaters, thermostats and thermal control software**: Learning objectives; 9.1 Heater sizing; 9.2 Thermostats and setpoints; 9.3 Software control, redundancy and FDIR; 9.4 Heater hardware: Kapton foils, thermostats and power lines; 9.5 EOSAT-1's three heaters; Summary; Problems
- **Chapter 10 — Variable and storage devices for small spacecraft**: Learning objectives; 10.1 Phase-change thermal storage; 10.2 Louvres and variable-emittance radiators; 10.3 Thermal switches; 10.4 Active cooling: thermoelectric coolers and miniature cryocoolers; 10.5 Trade: devices for EOSAT-1's imager; Summary; Problems
- **Chapter 11 — Worst cases, uncertainty and margins**: Learning objectives; 11.1 Building the cases; 11.2 Uncertainty; 11.3 Margins: the ECSS chain and GEVS margins; 11.4 EOSAT-1 hot, cold and survival cases and the margin table; Summary; Problems
- **Chapter 12 — The OBC thermal case: an end-to-end study**: Learning objectives; 12.1 The question: how cold can the OBC get?; 12.2 The zone model and its fixed sink; 12.3 A first-order bus balance by mode; 12.4 The physical network and its calibration; 12.5 New limits and the survival heater; 12.6 Cold soak and heater authority; 12.7 Operations consequences; 12.8 Lessons for model fidelity in simulators; Summary; Problems
- **Chapter 13 — Thermal testing: thermal balance and thermal vacuum**: 13.1 Why test: thermal balance and thermal vacuum; 13.2 Requirements and levels; 13.3 Simulating the orbital environment in a chamber; 13.4 Instrumentation and data; 13.5 Test procedure, stabilisation and duration; 13.6 Materials and outgassing: bakeout, TML and CVCM; 13.7 EOSAT-1's thermal test campaign; 13.8 Summary; Problems; Answers; References
- **Chapter 14 — Test–model correlation and the flight model**: 14.1 What correlation means and what it does not prove; 14.2 Criteria: GEVS §2.6.4.5 and ECSS practice; 14.3 Method; 14.4 From test model to flight model; 14.5 In-orbit correlation from telemetry; 14.6 EOSAT-1: what a real correlation campaign needs; 14.7 Summary; Problems; Answers; References
- **Chapter 15 — Thermal control in operations**: 15.1 From allowables to monitoring limits; 15.2 Thermal constraints in planning; 15.3 Heaters and thermal FDIR in flight; 15.4 Anomalies: stuck heaters, cold soak, runaway; 15.5 Seasonal trends and end-of-life; 15.6 The thermal hand-over package; 15.7 Summary; Problems; Answers; References

**Deviations from the pass-0 plan.**

- Appendices: six, not five. Appendix F, *Design-review findings register*, was added to hold the eighteen findings
  S2-DR-01 to S2-DR-18 (series convention `<VOL>-DR-nn`); front matter and back matter are separate files.
- Analysis scripts are named `chNN_*.py` (not `NN_*.py`), and Appendix D's generator is `appD_model_tables.py`;
  Appendix B's checks are `appB_checks.py`. Scripts as written: `appB_checks.py`, `appD_model_tables.py`, `ch01_aft_bands.py`, `ch02_eclipse_models.py`, `ch02_environment_cases.py`, `ch02_orbit_flux.py`, `ch02_solar_spectrum.py`, `ch03_face_properties.py`, `ch03_wing_plate.py`, `ch04_internal_exchange.py`, `ch04_viewfactors.py`, `ch04_wing_body_vf.py`, `ch05_conductance.py`, `ch05_fin_panel.py`, `ch06_network.py`, `ch06_problems.py`, `ch06_slab_benchmark.py`, `ch06_stiffness.py`, `ch07_mli.py`, `ch08_imager_radiator.py`, `ch09_harness.py`, `ch09_heater_duty.py`, `ch10_cooler.py`, `ch10_pcm.py`, `ch10_vardevice.py`, `ch11_cases.py`, `ch11_margins.py`, `ch11_monte_carlo.py`, `ch12_obc_modes.py`, `ch12_obc_soak.py`, `ch12_obc_zone.py`, `ch13_chamber.py`, `ch13_netlib.py`, `ch13_problems.py`, `ch13_stabilisation.py`, `ch13_test_levels.py`, `ch14_correlation.py`, `ch14_inflight.py`, `ch14_problems.py`, `ch14_simarticle.py`, `ch15_fpa_duty.py`, `ch15_limits_audit.py`, `ch15_problems.py`, `ch15_stuck_heater.py`, `ch15_trends.py`, `review_independent_checks.py`.
  `review_independent_checks.py` is the reviewer's independent recomputation (REVIEW.md §2).
- Chapter 2's spectrum figure uses a 5772 K blackbody, not the NREL E-490 data file, which could not be downloaded.
- The planned C2O tools `tools/thermnet` and `tools/viewfactor` were not built; their roles are played by
  `ch06_network.py`, `ch13_netlib.py` and `ch04_viewfactors.py`, and Appendix C lists the validation cases the tools
  must pass.
- One further extension was proposed while drafting, X8 (battery exterior emittance, Chapter 7, S2-DR-06); it awaits
  the author's ruling and is not used as a baseline value.
- Open questions Q1–Q8 below are carried into Appendix F as findings where they are design issues (Q1 → S2-DR-03,
  Q2 → S2-DR-09 and S2-DR-06, Q3 → S2-DR-01, Q4 → S2-DR-02, Q7 → S2-DR-04, -05, -07, -12); Q5, Q6 and Q8 remain
  questions for the author.

---

---

## Chapter 1 — Thermal control in the spacecraft lifecycle

**Learning outcomes.** The reader can:
1. State the thermal control function and derive the temperature-definition chain (predicted, uncertainty, design,
   acceptance, qualification) of ECSS-E-ST-31C, and map it to GEVS's allowable flight temperature (AFT) terms.
2. Write verifiable TCS requirements for a CubeSat unit, with verification method (analysis, test, inspection,
   review) per ECSS-E-ST-10-02C.
3. Place each thermal activity (environment, model, design, test, correlation, operations hand-over) in ECSS
   phases 0–F and against the review gates (PDR, CDR, QR/AR).
4. Describe EOSAT-1's thermal architecture and its unit temperature ranges.

**Sections.**
- 1.1 What thermal control is for
  - 1.1.1 Temperature limits and why units have them
  - 1.1.2 No convection: radiation and conduction only
  - 1.1.3 The thermal engineer's products
- 1.2 Requirements and temperature definitions
  - 1.2.1 The ECSS-E-ST-31C chain from prediction to qualification
  - 1.2.2 GEVS: allowable flight temperature and test margins (NASA equivalent, given once)
  - 1.2.3 Writing a thermal requirement
- 1.3 Thermal work across the lifecycle
  - 1.3.1 Phase A–B: environment, single-node and budget
  - 1.3.2 Phase C: the detailed model and the design
  - 1.3.3 Phase D: test and correlation
  - 1.3.4 Phase E: flight predictions, limits and trending
- 1.4 EOSAT-1: the spacecraft this book designs
  - 1.4.1 Orbit, attitude and the never-sunlit +Y face
  - 1.4.2 Thermal architecture: no external MLI, cells on five faces, the imager island, three heaters
  - 1.4.3 Unit allowable ranges [EXTENSION X1]
- 1.5 How to use this book with the C2O tools and the simulator

**EOSAT-1 worked examples.**
- WE1.1 *AFT table and design ranges.* Inputs: X1 AFTs (BPX charge 0…+45 °C, discharge −20…+60 °C; iOBC −25…+65 °C;
  TriScape100 −10…+50 °C operating, −25…+65 °C survivable); X2 uncertainty 10 K pre-correlation. Method: subtract
  uncertainty and acceptance margin to get the allowable prediction band per unit. Script `analysis/01_aft_bands.py`.
- WE1.2 *Requirement and verification matrix for the battery.* Inputs: `mcs/limits.yaml` battery limits (yellow +2/+40,
  red 0/+45 °C), heater 8 W ON +5/OFF +10 °C (`subsystems/tcs.yaml heaters[0]`). Method: write requirement, assign
  A/T/I/R, link to Chapters 9, 13, 14.

**Figures.**
- Fig 1.1 Temperature-definition chain, ECSS and GEVS side by side (schematic; `fig_S2_01_1_temperature_chain.py`,
  values from X2).
- Fig 1.2 EOSAT-1 thermal architecture: body frame, faces, units, heaters, the −Z island (schematic from
  `geometry.yaml` and `tcs.yaml`; `fig_S2_01_2_architecture.py`).
- Fig 1.3 Thermal activities against ECSS phases and reviews (Gantt-style schematic; `fig_S2_01_3_lifecycle.py`).

**Analysis scripts.** `01_aft_bands.py`.

**Problems.** (1) Build the design band for the TriScape100 with 10 K and 5 K uncertainty. (2) Rewrite three badly
formed thermal requirements. (3) Assign verification methods to six TCS requirements and justify. (4) Show where the
OBC red-high limit sits against the iOBC AFT and propose a fix. (5) Compare ECSS acceptance/qualification temperatures
with GEVS protoflight temperatures for the battery. (6) List the thermal deliverables at PDR and at CDR.

**Sources.** ECSS-E-ST-31C, ECSS-E-ST-10-02C, ECSS-E-ST-10-03C, GEVS, GSFC-STD-1000, BPX, iOBC, TriScape100,
OCW-16.851. **Words.** 6 000.

---

## Chapter 2 — The orbital thermal environment

**Learning outcomes.** The reader can:
1. Compute solar flux over the year from the solar constant and Earth's orbital eccentricity, and explain the AM0
   spectrum's role in α.
2. Explain albedo and outgoing longwave radiation (OLR), their variability with latitude, season and averaging time,
   and choose values matched to a node's time constant.
3. Compute the β angle of a Sun-synchronous orbit over a year and the eclipse fraction for cylindrical and conical
   shadow models.
4. Compute per-face orbit-average and instantaneous absorbed fluxes for a given attitude.
5. Define hot and cold environment cases for a LEO CubeSat with stated sources.

**Sections.**
- 2.1 Direct sunlight
  - 2.1.1 Solar constant, distance and the annual cycle
  - 2.1.2 The AM0 spectrum and solar absorptance
- 2.2 Earth's reflected and emitted radiation
  - 2.2.1 Albedo: definition, cloud and surface, solar-zenith dependence
  - 2.2.2 Outgoing longwave radiation
  - 2.2.3 Averaging time and node time constant
  - 2.2.4 Open data: CERES fields
- 2.3 Orbit geometry
  - 2.3.1 The β angle and Sun-synchronous orbits
  - 2.3.2 Eclipse: cylindrical shadow, conical umbra and penumbra
  - 2.3.3 EOSAT-1's year
- 2.4 Fluxes on a spacecraft
  - 2.4.1 Sun on a face of a body-pointed spacecraft
  - 2.4.2 Albedo and Earth IR through the flat-plate Earth view factor (derivation in App. B)
  - 2.4.3 Orbit-average and peak loads
- 2.5 Design environments
  - 2.5.1 Hot and cold case parameter sets [EXTENSION X4]
  - 2.5.2 Seasons, β extremes and attitude modes

**EOSAT-1 worked examples.**
- WE2.1 *β and eclipse over the year.* Inputs: `orbit.yaml` TLE (i 97.39°, RAAN 120° at 2026-08-20T12:00Z, n 15.24 rev/day),
  altitude 513 km. Method: Sun ephemeris + SSO node rate; D1 eq. V.5; compare with the simulator's conical model
  (`smo_common/orbit/eclipse.py`) and NUMBER_LOG. Results NUMBERS H1 (β −31.2 to −20.8°; f 0.354–0.367 cylindrical,
  0.351–0.372 propagator). Scripts `00_baseline_check.py`, `02_eclipse_models.py`.
- WE2.2 *Per-face absorbed heat, nominal attitude.* Inputs: `tcs.yaml network.surfaces` (areas, coatings), `eps.yaml`
  cell areas and loss stack, `simulation.yaml tcs.environment`. Method: orbit integration with the flat-plate view
  factor; closed-form check on +Z and −Y. Results NUMBERS H3 (body total 62.7 W at β −31.2°, 61.9 W at −20.8°; −Y
  351 W/m² at β −31.2°). Script `00_baseline_check.py`.
- WE2.3 *Environment cases matched to time constant.* Inputs: TM-2001-211221 tables (high inclination), node C/G from
  `tcs.yaml` (panel_py τ ≈ 171/(1.0 + 4σεAT³) s vs structure). Method: X4. Script `02_environment_cases.py`.

**Figures.**
- Fig 2.1 Solar flux over a year (1/r² from 1361 W/m²) (`fig_S2_02_1_solar_year.py`, analytic).
- Fig 2.2 AM0 spectrum with blackbody curves at 5772 K and 290 K, solar and IR bands shaded (`fig_S2_02_2_spectra.py`,
  NREL-E490 data downloaded at build; Planck curves computed).
- Fig 2.3 Albedo and OLR extremes against averaging time (`fig_S2_02_3_averaging.py`, values from TM-2001-211221 tables,
  replotted).
- Fig 2.4 EOSAT-1 β over the year and eclipse fraction, cylindrical vs propagator (`fig_S2_02_4_beta_year.py`,
  `02_eclipse_models.json`).
- Fig 2.5 Flat-plate Earth view factor against tilt from nadir at 513 km, with the three regimes
  (`fig_S2_02_5_viewfactor.py`, closed form + quadrature points from H2).
- Fig 2.6 Absorbed heat on each EOSAT-1 face around one orbit, β −31.2° (`fig_S2_02_6_face_flux.py`, `00_baseline_check`
  orbit arrays).

**Analysis scripts.** `00_baseline_check.py` (exists), `02_eclipse_models.py`, `02_environment_cases.py`.

**Problems.** (1) Solar flux at perihelion and aphelion; percentage swing. (2) β range of a dawn–dusk orbit at 513 km;
when is it eclipse-free? (3) Derive the eclipse fraction at β = 0 and show it equals β*/π. (4) Compute F for a plate
tilted 60° from nadir by the closed form and by numerical integration. (5) Orbit-average solar input to the +Y face if
EOSAT-1 flew with positive β. (6) Pull a month of CERES OLR and find the extreme 1°-cell values along a 97° ground
track. (7) Pick hot and cold albedo/OLR for a node with τ = 300 s and for one with τ = 1 orbit, and justify.
(8) Quantify the penumbra duration at 513 km.

**Sources.** TM-2001-211221, TFAWS-2023, TFAWS-2014, ECSS-E-ST-10-04C, NREL-E490, CERES, KOPP-2011 (re-verify),
HB31-P3. **Words.** 8 500.

---

## Chapter 3 — Surfaces: absorptance, emittance and coatings

**Learning outcomes.** The reader can:
1. Define spectral, hemispherical and normal α and ε, Kirchhoff's law and the grey-body approximation, and compute
   solar-weighted α from spectral data.
2. Compute a plate's equilibrium temperature from α/ε and absorbed environment, and choose coatings for radiators,
   insulators and structure.
3. Account for the electricity a solar cell removes from its absorbed sunlight.
4. Explain degradation (UV, atomic oxygen, contamination) and select BOL/EOL properties per case.
5. Describe how α and ε are measured (ECSS-Q-ST-70-09C).

**Sections.**
- 3.1 Radiative properties of real surfaces
  - 3.1.1 Spectral and total properties; Kirchhoff's law
  - 3.1.2 Solar absorptance and infrared emittance as separate design variables
- 3.2 Equilibrium temperature of a surface
  - 3.2.1 Flat plate in sun, insulated back
  - 3.2.2 Two-sided plates and deployable arrays
- 3.3 Coatings used on small spacecraft
  - 3.3.1 White and black paints, anodise, metallised tapes, OSRs
  - 3.3.2 Solar cells as a thermal surface: cell absorptance and electrical extraction
  - 3.3.3 Area-weighted properties of a mixed face
- 3.4 Degradation in orbit
  - 3.4.1 Mechanisms and data
  - 3.4.2 BOL for cold cases, EOL for hot cases [EXTENSION X3]
- 3.5 Measuring α and ε; outgassing and contamination control (CDS TML/CVCM)

**EOSAT-1 worked examples.**
- WE3.1 *Face properties.* Inputs: `tcs.yaml network.surfaces` coatings (cells α 0.91/ε 0.85; Z-93 0.17/0.92; black
  0.90/0.88) and fractions. Method: area weighting; compare with THERMAL_MODEL.md table (±X 0.71/0.87 etc.). Script
  `03_face_properties.py`.
- WE3.2 *Cell electrical extraction.* Inputs: `eps.yaml` cell_efficiency 0.295, loss stack K 292 W/m² BOL. Method: effective
  α of a loaded cell face = α − K/S; result ≈ 0.91 − 0.21 (matches manual 03 "about a fifth"). Script `03_face_properties.py`.
- WE3.3 *Wing equilibrium.* Inputs: wing front 0.143 m², 84 % cells, back α 0.75/ε 0.85 (`tcs.yaml`), SADA tracking
  (`eps.yaml sada_tracking: true`, cos β). Method: two-sided plate in sun and eclipse, then transient with C = 963 J/K;
  compare with the simulator's −52…+63 °C wing swing (OBC_THERMAL_ANALYSIS §8.1). Script `03_wing_plate.py`.
- WE3.4 *EOL radiator.* Inputs: X3 Δα; −Z face. Method: hot-case shift of the imager radiator. Script `03_face_properties.py`.

**Figures.**
- Fig 3.1 Spectral reflectance sketch of white paint vs metal against the AM0 and 290 K curves (`fig_S2_03_1_spectral.py`;
  idealised step spectra, labelled as such).
- Fig 3.2 Plate equilibrium temperature vs α/ε for sunlit and Earth-facing plates at 513 km, EOSAT-1 coatings marked
  (`fig_S2_03_2_alpha_eps.py`, closed form; RP-1121 values).
- Fig 3.3 Wing temperature around an orbit, analytic plate vs simulator (`fig_S2_03_3_wing.py`, `03_wing_plate.json`).

**Analysis scripts.** `03_face_properties.py`, `03_wing_plate.py`.

**Problems.** (1) Solar-weighted α from a two-band spectrum. (2) Equilibrium of a Z-93 radiator facing nadir at 513 km.
(3) What α/ε keeps a sun-facing plate at 20 °C? (4) Effect of an MPPT outage on the ±X panel temperatures. (5) Choose
a finish for the +Y battery wall and justify. (6) EOL vs BOL radiator capacity. (7) Sensitivity of the wing minimum
to back-face ε. (8) Outgassing: does a given adhesive pass CDS limits?

**Sources.** RP-1121, TP-2005-212792, HB31-P6, ECSS-Q-ST-70-09C, AZUR-3G30A, SPECTROLAB-ITJ, CDS-14.1, NREL-E490,
HB31-P3. **Words.** 7 000.

---

## Chapter 4 — View factors and radiative exchange

**Learning outcomes.** The reader can:
1. Define the configuration factor, apply reciprocity, summation and decomposition, and use a catalogue.
2. Derive the differential-plate-to-sphere view factor in its three regimes and evaluate it numerically.
3. Solve grey-enclosure exchange by radiosity and by Gebhart factors, and reduce it to radiative couplings (εA)_eff.
4. Compute view factors by Monte Carlo ray tracing and estimate their statistical error.
5. Judge when the simulator's direct (εA)_eff couplings are adequate.

**Sections.**
- 4.1 Configuration factors
  - 4.1.1 Definition and the double-area integral
  - 4.1.2 Reciprocity, summation, decomposition; catalogues
- 4.2 The Earth as seen from a plate
  - 4.2.1 Full, partial and no view
  - 4.2.2 Orientation average and the sphere
- 4.3 Radiative exchange in enclosures
  - 4.3.1 Radiosity network for grey diffuse surfaces
  - 4.3.2 Gebhart factors and radiative conductors
  - 4.3.3 Linearised radiative conductance 4σεAT³
- 4.4 Numerical view factors
  - 4.4.1 Monte Carlo ray tracing
  - 4.4.2 Hemicube and other methods
- 4.5 EOSAT-1's internal radiation and its wings

**EOSAT-1 worked examples.**
- WE4.1 *Earth view factors.* Inputs: h 513 km, R 6371 km (`orbit.yaml`). Results NUMBERS H2 (nadir 0.8565, side 0.2647,
  sphere 0.3106). Script `00_baseline_check.py`.
- WE4.2 *Internal enclosure.* Inputs: 6U envelope 100 × 226 × 366 mm (`geometry.yaml bus.size_m`), panel inner ε
  (assumed black-anodised 0.85 [ASSUMPTION, stated]), OBC box. Method: radiosity/Gebhart → (εA)_eff panel–structure;
  compare with configured 0.03/0.015/0.01 m² (`tcs.yaml network.radiative`). Script `04_internal_exchange.py`.
- WE4.3 *Wing–body exchange.* Inputs: wing 209 × 342 mm panels on ±Y (`geometry.yaml wings`), SADA angle. Method:
  perpendicular-rectangle view factor vs SADA angle; heat exchanged; quantifies the simulator's "no wing–body
  radiation" limitation (THERMAL_MODEL.md §7). Script `04_wing_body_vf.py` (uses `tools/viewfactor`).

**Figures.**
- Fig 4.1 Geometry of the plate–sphere view factor (schematic; `fig_S2_04_1_plate_sphere.py`).
- Fig 4.2 Monte Carlo convergence for perpendicular rectangles against Howell's closed form (`fig_S2_04_2_mc_conv.py`).
- Fig 4.3 Radiosity network for a three-surface enclosure (schematic; `fig_S2_04_3_radiosity.py`).
- Fig 4.4 Wing–body view factor vs SADA angle (`fig_S2_04_4_wing_body.py`).

**Analysis scripts.** `04_internal_exchange.py`, `04_wing_body_vf.py`.

**Problems.** (1) Use reciprocity to find a cavity's factor to the opening. (2) Parallel-rectangle factor by catalogue
and by Monte Carlo. (3) Effective emittance of a cavity (blackbody aperture). (4) Gebhart factors for a 3-surface
box. (5) Error of the linearised radiative conductance at 250 and 330 K. (6) Does wing–body exchange change the +Y
panel temperature by more than 1 K? (7) Monte Carlo rays needed for ±0.005 at 95 %.

**Sources.** HB31-P1, HOWELL, TFAWS-2014, SSC18-Gulde. **Words.** 7 000.

---

## Chapter 5 — Conduction and contact conductance

**Learning outcomes.** The reader can:
1. Compute conductances of bars, plates and PCBs (in-plane and through-thickness) and combine them in series and
   parallel.
2. Compute fin efficiency of a radiating panel and decide when a panel can be one node.
3. Estimate bolted-joint and interface conductance from contact coefficient and area, and the effect of fillers.
4. Decompose a measured or configured conductance into joints and paths.
5. Estimate thermal capacitance and time constants of units and assemblies.

**Sections.**
- 5.1 Fourier conduction in spacecraft structures
  - 5.1.1 Conductance and resistance networks
  - 5.1.2 Plates, honeycomb and PCB copper planes
- 5.2 Radiating fins and panels
  - 5.2.1 Fin equation and efficiency
  - 5.2.2 When is a panel isothermal? Biot-type criteria for radiating plates
- 5.3 Interfaces
  - 5.3.1 Contact conductance: pressure, flatness, materials
  - 5.3.2 Bolted joints and fillers
  - 5.3.3 Isolating mounts (titanium, G10)
- 5.4 Capacitance and time constants
- 5.5 EOSAT-1's conductances, joint by joint [EXTENSION X6]

**EOSAT-1 worked examples.**
- WE5.1 *Panel conductance budget.* Inputs: panel_px–structure 1.5 W/K, panel_py 1.0, panel_pz 0.6 (`tcs.yaml conductors`).
  Method: X6 decomposition; check against per-joint range. Script `05_conductance.py`.
- WE5.2 *The imager island.* Inputs: panel_mz–structure 0.04 W/K, payload–panel_mz 1.5, payload–structure 0.02
  (`tcs.yaml`). Method: titanium/G10 standoff conductance from geometry to reproduce 0.04 W/K; effect on FPA sink.
  Script `05_conductance.py`.
- WE5.3 *Panel fin efficiency.* Inputs: ±X face 366 × 226 mm, ~5 kg/m² (`tcs.yaml` node note), assumed Al skin 1 mm
  [ASSUMPTION]. Method: radiating fin efficiency; verdict on one node per face. Script `05_fin_panel.py`.
- WE5.4 *Time constants.* Inputs: node C and G sums (`tcs.yaml`). Method: τ = C/(ΣG + 4σεAT³); results include OBC 481 s,
  battery 1800 s (NUMBERS H5). Script `05_conductance.py`.

**Figures.**
- Fig 5.1 EOSAT-1 conduction network graph, edge width ∝ G (`fig_S2_05_1_network_graph.py`, from `tcs.yaml`).
- Fig 5.2 Radiating fin efficiency vs fin parameter, ±X panel marked (`fig_S2_05_2_fin.py`).
- Fig 5.3 Node time constants of EOSAT-1, log scale (`fig_S2_05_3_tau.py`).

**Analysis scripts.** `05_conductance.py`, `05_fin_panel.py`.

**Problems.** (1) Conductance of an M3 titanium standoff. (2) Copper-plane in-plane conductance of a PC/104 board.
(3) Battery bracket: find the joint count that gives 0.25 W/K. (4) Fin efficiency of the wing at its cold extreme.
(5) Effect of a filler doubling joint conductance on the OBC's self-heating rise. (6) Time constant of the
thruster node and what it means for preheat time. (7) Series/parallel reduction of a three-path mount.

**Sources.** HB31-P4, SOA-2022-TH (§7.2.4, §7.2.5), HB31-P9, THERMAL_MODEL.md. **Words.** 6 500.

---

## Chapter 6 — Thermal mathematical models

**Learning outcomes.** The reader can:
1. Write the node equations of a lumped-parameter network and the matrix form of the steady and transient problems.
2. Solve the steady state by Newton–Raphson and the transient by explicit and implicit schemes, stating the explicit
   stability limit and the stiffness ratio.
3. Choose node breakdown and check a model by energy conservation, limiting cases and mesh refinement.
4. Describe industrial practice (geometric and thermal models, ECSS-E-ST-31-04C data exchange) and build the EOSAT-1
   model in the C2O tool.
5. Reproduce simulator node temperatures with an independent solver.

**Sections.**
- 6.1 From spacecraft to nodes
  - 6.1.1 Node equation and assumptions
  - 6.1.2 Node breakdown and what a node hides
- 6.2 Steady state
  - 6.2.1 Newton–Raphson with radiative Jacobian
  - 6.2.2 Single-node and two-node closed forms as checks
- 6.3 Transient solution
  - 6.3.1 Explicit Euler and its stability limit
  - 6.3.2 Implicit methods for stiff networks
  - 6.3.3 Periodic orbital steady state
- 6.4 Model checking
  - 6.4.1 Energy closure
  - 6.4.2 Discretisation convergence (slab benchmark)
  - 6.4.3 Comparing two solvers
- 6.5 Industrial practice: GMM/TMM, data exchange, model reports
- 6.6 The EOSAT-1 network in `tools/thermnet`

**EOSAT-1 worked examples.**
- WE6.1 *Single-node body.* Inputs: body C 9013 J/K, ΣεA 0.2470 m², environment cases, P_int (NUMBERS H4). Results:
  hot +23.7, nominal +7.1, cold −11.2 °C orbit average; transient swing ±5 K. Script `00_baseline_check.py`.
- WE6.2 *Explicit stability.* Inputs: smallest node τ (thruster 50 J/K on 0.0417 W/K; FPA; panel_pz 108 J/K). Method:
  Δt_max = τ_min·0.4 (simulator rule, `tcs.yaml network.integration`); stiffness ratio τ_max/τ_min. Script `06_stiffness.py`.
- WE6.3 *Full network, independent solver.* Inputs: whole `tcs.yaml network:` + dissipation of OBC_THERMAL_ANALYSIS §8.1
  cases. Method: `tools/thermnet` implicit transient; compare every node's mean/min/max with the simulator's
  `network_summary.json`; target 0.5 K. Script `06_network_vs_sim.py`.

**Figures.**
- Fig 6.1 Node-equation schematic for one node with all terms (`fig_S2_06_1_node.py`).
- Fig 6.2 Explicit Euler instability vs step size on a two-node problem (`fig_S2_06_2_stability.py`).
- Fig 6.3 Slab benchmark: k-node error vs analytic solution (`fig_S2_06_3_slab.py`).
- Fig 6.4 EOSAT-1 node temperatures over one orbit: tool vs simulator (`fig_S2_06_4_vs_sim.py`, `06_network_vs_sim.json`).

**Analysis scripts.** `06_stiffness.py`, `06_slab_benchmark.py`, `06_network_vs_sim.py`.

**Problems.** (1) Derive the explicit stability limit for one node. (2) Newton iteration by hand for a two-node
radiator. (3) Converge a 1-D slab to 1 % with the fewest nodes. (4) Energy-closure check on a supplied model with a
planted error. (5) Merge the four ±X/±Y panels into the structure: what changes? (6) Run the network with the
payload cooler on and explain the bus rise. (7) Implicit vs explicit run time for the EOSAT-1 network.

**Sources.** ECSS-E-ST-31C, ECSS-E-ST-31-04C, SCIPY-IVP, SSC18-Gulde, HB31-P4. **Words.** 8 500.

---

## Chapter 7 — Insulation: MLI and low-emittance finishes

**Learning outcomes.** The reader can:
1. Derive the effective emittance of an ideal N-shield blanket and explain why real blankets are worse.
2. Use the layer-density correlation of NASA-CR-134477 and an effective-emittance model for design.
3. Design an MLI blanket (layers, separators, venting, grounding, seams) to NASA/TP-1999-209263 practice.
4. Explain why most LEO CubeSats fly no external MLI and when internal blankets or low-ε tapes help.
5. Evaluate an insulated battery or detector against its heater budget.

**Sections.**
- 7.1 Radiation shields in series
  - 7.1.1 Ideal N-layer result (derivation; D1 interface note)
  - 7.1.2 Conduction through spacers and the layer-density correlation
- 7.2 Real blankets: seams, penetrations, edges, compression
- 7.3 Construction and handling: materials, venting, grounding, attachment
- 7.4 Insulation on CubeSats: deployer constraints and internal alternatives
- 7.5 EOSAT-1: no external MLI; the battery and imager trade

**EOSAT-1 worked examples.**
- WE7.1 *Ideal vs real ε_eff.* Inputs: N 20, ε 0.03. Results NUMBERS H7 (7.25e-4 ideal). Script `00_baseline_check.py`,
  extended in `07_mli.py` with CR-134477 correlation.
- WE7.2 *Why no external MLI.* Inputs: body ΣεA 0.247 m², nominal P_int 23.7 W (NUMBERS H4). Method: blanket all but
  the radiator; required radiator area at +20 °C; show it exceeds the −Z face. Script `07_mli.py`.
- WE7.3 *Blanketing the battery.* Inputs: battery C 540 J/K, G 0.25 + 0.05 W/K, heater 8 W (`tcs.yaml`). Method:
  wrap with ε_eff 0.02 (radiative only; conduction unchanged) and recompute duty in the cold-season load shed
  (simulator 49 %). Script `07_mli.py`.

**Figures.**
- Fig 7.1 Blanket cross-section (schematic; `fig_S2_07_1_blanket.py`).
- Fig 7.2 ε_eff vs N, ideal and with spacer conduction (`fig_S2_07_2_eps_eff.py`).
- Fig 7.3 Heater duty of the battery with and without a blanket (`fig_S2_07_3_battery_duty.py`).

**Analysis scripts.** `07_mli.py`.

**Problems.** (1) Derive ε_eff for N shields with different inner and outer ε. (2) Heat leak through a 0.01 m²
blanket at 250 K/290 K. (3) Effect of a 5 % seam area at ε 0.8. (4) Vent area for a blanket on ascent. (5) Low-ε tape
on the battery bracket vs a blanket. (6) Why compression ruins a blanket: estimate with a conduction path.

**Sources.** TP-1999-209263, CR-134477, HB31-P7, SOA-2022-TH (§7.2.2), SOA-2026. **Words.** 6 000.

---

## Chapter 8 — Radiators and heat transport

**Learning outcomes.** The reader can:
1. Size a radiator for a given rejected power, sink environment and allowable temperature, including fin efficiency
   and EOL properties.
2. Design conductive paths and straps from source to radiator and compute the temperature drop.
3. Explain heat-pipe operating limits (capillary, entrainment, boiling, sonic) and select a pipe for a small spacecraft.
4. Evaluate deployable and body-mounted radiators against the CubeSat surface-area limit.
5. Design an isolated instrument radiator and check the instrument's operating and survival limits.

**Sections.**
- 8.1 Radiator sizing
  - 8.1.1 Net rejection with environmental back-load
  - 8.1.2 Fin efficiency and EOL margin
- 8.2 Getting heat to the radiator: conduction paths and straps
- 8.3 Heat pipes
  - 8.3.1 Operating principle and limits
  - 8.3.2 Small-spacecraft heat pipes and testing orientation (ECSS-E-ST-31-02C)
- 8.4 Deployable radiators and surface-area limits
- 8.5 EOSAT-1's −Z imager radiator: an instrument thermal island

**EOSAT-1 worked examples.**
- WE8.1 *Imager radiator capacity.* Inputs: −Z face 0.0226 m², 85 % Z-93 + 15 % black (`tcs.yaml`), nadir F 0.8565, OLR
  237/261 W/m², payload dissipation idle 2.4 W / imaging 5.5 W (`eps.yaml`), FPA heat 2 W (`tcs.yaml fpa_imaging_load_w`).
  Method: steady radiator temperature for each mode; compare with simulator imager +16.4 °C (cooler on) and +37.9 °C
  (hot, imaging all orbit). Script `08_imager_radiator.py`.
- WE8.2 *Survival of the uncooled imager.* Inputs: same, payload off, cold environment. Method: predict the minimum vs
  TriScape100 survivable −25 °C [X1]; simulator −26.7 °C in the cold-season load shed. Script `08_imager_radiator.py`.
- WE8.3 *Bus heat rejection.* Inputs: body ΣεA, nominal and hot P_int. Method: orbit-average radiator margin; what
  happens with the cooler running in STANDBY (38.5 W case). Script `08_imager_radiator.py`.

**Figures.**
- Fig 8.1 Radiator rejection per m² vs temperature for nadir and zenith views (`fig_S2_08_1_radiator.py`).
- Fig 8.2 Heat-pipe operating envelope (schematic with analytic capillary limit; `fig_S2_08_2_hp_limits.py`).
- Fig 8.3 EOSAT-1 imager island: network detail and temperatures per mode (`fig_S2_08_3_island.py`, `08_imager_radiator.json`).

**Analysis scripts.** `08_imager_radiator.py`.

**Problems.** (1) Radiator area for 10 W at 20 °C facing zenith and nadir. (2) Strap length and section for 3 W with
2 K drop. (3) Capillary limit of a grooved pipe (given data). (4) EOL penalty on the −Z radiator (X3). (5) Could a
deployable radiator restore 5 K of FPA margin? (6) Choose: imager survival heater, blanket, or tolerate; size each.
(7) Effect of doubling payload–structure isolation conductance.

**Sources.** HB31-P8, HB31-P9, ECSS-E-ST-31-02C, SOA-2026 (§7.2.8), SOA-2022-TH (§7.2.3, §7.2.8), SSC21-P2-20,
TriScape100. **Words.** 7 000.

---

## Chapter 9 — Heaters, thermostats and thermal control software

**Learning outcomes.** The reader can:
1. Size a heater from a cold-case balance, express its authority as P/G and its response time as C/G.
2. Choose thermostat setpoints and hysteresis against AFT, sensor accuracy and battery charge limits.
3. Predict duty cycle and check it against the 70 % worst-cold rule; budget heater energy in eclipse.
4. Compare mechanical thermostats with software control, and design the FDIR and safe-mode behaviour of heaters.
5. Diagnose stuck-on and open-circuit heater failures from telemetry.

**Sections.**
- 9.1 Heater sizing
  - 9.1.1 Steady-state balance and authority P/G
  - 9.1.2 Transient recovery and time constant
- 9.2 Thermostats and setpoints
  - 9.2.1 Hysteresis, sensor error and limit placement
  - 9.2.2 Duty cycle and energy
- 9.3 Software control, redundancy and FDIR
  - 9.3.1 Mechanical backup to software loops
  - 9.3.2 Heaters in safe mode and load shed
- 9.4 Heater hardware: Kapton foils, thermostats, power lines
- 9.5 EOSAT-1's three heaters

**EOSAT-1 worked examples.**
- WE9.1 *Authority.* Inputs: battery 8 W, G 0.30 W/K; OBC 4 W, G 0.654 W/K (`tcs.yaml`). Results NUMBERS H5 (26.7 K, 6.1 K).
- WE9.2 *Battery duty in the cold-season load shed.* Inputs: battery thermostat +5/+10 °C, network cold case.
  Method: `tools/thermnet` with thermostat events; compare with simulator 49 % (OBC_THERMAL_ANALYSIS §8.1) and the
  70 % rule (X2). Script `09_heater_duty.py`.
- WE9.3 *BPX integrated heater vs the configured battery heater.* Inputs: BPX datasheet 6 W integrated heaters
  (manual default) vs `tcs.yaml` 8 W. Method: authority and duty for both; open question Q2. Script `09_heater_duty.py`.
- WE9.4 *Catbed preheat.* Inputs: thruster C 50 J/K, G 0.0417 W/K, 12 W, hold 190/230 °C (`tcs.yaml`). Method:
  time to 190 °C from +10 °C; authority 288 K. Script `09_heater_duty.py`.

**Figures.**
- Fig 9.1 Thermostat cycling: battery temperature and heater state over two orbits (`fig_S2_09_1_thermostat.py`).
- Fig 9.2 Required heater power vs target temperature for battery and OBC (`fig_S2_09_2_sizing.py`).
- Fig 9.3 Catbed preheat curve (`fig_S2_09_3_catbed.py`).

**Analysis scripts.** `09_heater_duty.py`.

**Problems.** (1) Size a heater for a −10 °C minimum on a 0.2 W/K unit in a −30 °C sink. (2) Hysteresis needed with
±0.5 K sensors and 60 s sampling. (3) Heater energy per eclipse in the cold season as a share of the battery's
100 Wh. (4) A stuck-on 8 W battery heater: time to the +45 °C limit. (5) Open-circuit heater: what telemetry shows
it? (6) Software loop with a mechanical backup at −5 °C: set both. (7) Should the OBC heater be on line 6 with the
battery heater in the load-shed order?

**Sources.** HB31-P11, GEVS, SOA-2026 (§7.3.1), SSC19-WP2-25, BPX, ECSS-E-ST-31C. **Words.** 7 000.

---

## Chapter 10 — Variable and storage devices for small spacecraft

**Learning outcomes.** The reader can:
1. Size a phase-change capacitor for a duty-cycled load, including the housing and conductivity enhancer.
2. Explain louvres, variable-emittance surfaces and thermal switches and judge them for CubeSats.
3. Compute the COP a cooler needs for a given lift and compare it with Carnot and with thermoelectric limits.
4. Select a variable device from a trade with mass, power, TRL and verification cost.

**Sections.**
- 10.1 Phase-change thermal storage
  - 10.1.1 Energy balance and melt fraction
  - 10.1.2 Conductivity enhancement and cycling life
- 10.2 Louvres and variable-emittance radiators
- 10.3 Thermal switches
- 10.4 Active cooling: thermoelectric coolers and miniature cryocoolers
  - 10.4.1 COP, Carnot fraction and rejection
  - 10.4.2 EOSAT-1's FPA cooler
- 10.5 Trade: devices for EOSAT-1's imager

**EOSAT-1 worked examples.**
- WE10.1 *FPA cooler COP.* Inputs: zone fpa C 100 J/K, τ 120 s; setpoint −15 °C; 15 W (`tcs.yaml`). Results NUMBERS H6
  (COP 1.50, 15.7 % of Carnot). Script `00_baseline_check.py`, extended in `10_cooler.py` with lift vs sink.
- WE10.2 *PCM for an imaging pass.* Inputs: imaging 5.5 W vs idle 2.4 W (`eps.yaml`), capture 120 s (OBC_THERMAL_ANALYSIS
  §8.1 "short captures cost 0.3 K"), eicosane properties from SSC21-P2-06. Method: mass of PCM to absorb the pulse vs
  the imager's own capacitance. Script `10_pcm.py`.
- WE10.3 *Variable-emittance −Z radiator.* Inputs: switching near 25 °C (SSC19-Carvey), −Z face. Method: survival
  minimum with low-ε state. Script `10_vardevice.py`.

**Figures.**
- Fig 10.1 Cooler achievable floor vs sink temperature (`fig_S2_10_1_cooler.py`, from `tcs_basic` relation re-derived).
- Fig 10.2 PCM melt fraction through an imaging pass (`fig_S2_10_2_pcm.py`).
- Fig 10.3 Trade matrix for imager devices (table figure; `fig_S2_10_3_trade.py`).

**Analysis scripts.** `10_cooler.py`, `10_pcm.py`, `10_vardevice.py`.

**Problems.** (1) PCM mass for 20 W over 10 min. (2) TEC COP at a 27 K lift with ZT 0.7. (3) Cooler margin in the hot
case. (4) Louvre effective emittance range needed for a ±10 K band. (5) Thermal switch conductance ratio for a
battery. (6) Weighted trade for a 6U imager.

**Sources.** HB31-P10, HB31-P12, SOA-2026 (§7.2.9–7.3.3), SOA-2022-TH (§7.2.7), SSC21-P2-06, SSC19-Carvey.
**Words.** 6 000.

---

## Chapter 11 — Worst cases, uncertainty and margins

**Learning outcomes.** The reader can:
1. Define hot and cold design cases by stacking environment, attitude, dissipation, properties and season, and
   justify each choice.
2. Apply the ECSS uncertainty and margin chain and the GEVS equivalent to EOSAT-1 units [X2].
3. Run sensitivity and Monte Carlo analyses and separate uncertainty from margin.
4. Produce a margin table for a design review.

**Sections.**
- 11.1 Building the cases
  - 11.1.1 Environment and season
  - 11.1.2 Attitude and mode
  - 11.1.3 Dissipation
  - 11.1.4 BOL and EOL properties
- 11.2 Uncertainty
  - 11.2.1 Sources and size before and after correlation
  - 11.2.2 Sensitivity and Monte Carlo
- 11.3 Margins: ECSS chain and GEVS margins
- 11.4 EOSAT-1 hot, cold and survival cases and margin table

**EOSAT-1 worked examples.**
- WE11.1 *Case definitions.* Inputs: β −31.2° (hot body) and −20.8° (cold), X4 environments, dissipation by mode from
  the EPS lines (`eps.yaml`, `simulation.yaml` line loads), EOL α (X3). Script `11_cases.py`.
- WE11.2 *Margin table.* Inputs: case results (network), X1 AFTs, X2 uncertainty. Method: margin = AFT − (prediction ±
  uncertainty) per unit and case. Script `11_margins.py`.
- WE11.3 *Monte Carlo.* Inputs: ±20 % on conductances, ±0.02 on α/ε, environment ranges. Method: 2000 runs of
  `tools/thermnet`; 95th percentile vs deterministic stack. Script `11_monte_carlo.py`.

**Figures.**
- Fig 11.1 Case matrix (table figure; `fig_S2_11_1_cases.py`).
- Fig 11.2 Predicted ranges, uncertainty bands and AFTs per unit (bar chart; `fig_S2_11_2_margins.py`).
- Fig 11.3 Tornado chart of sensitivities for the OBC and battery (`fig_S2_11_3_tornado.py`).
- Fig 11.4 Monte Carlo distributions vs deterministic stack (`fig_S2_11_4_mc.py`).

**Analysis scripts.** `11_cases.py`, `11_margins.py`, `11_monte_carlo.py`.

**Problems.** (1) Which β is the battery's cold case and why? (2) Effect of safe-mode Sun pointing on the cold case.
(3) Margin of the TriScape100 in the hot imaging case. (4) Deterministic stack vs 95th percentile: explain the gap.
(5) Rank the top three uncertain parameters for the FPA. (6) Prepare the CDR margin slide for EOSAT-1.

**Sources.** ECSS-E-ST-31C, ECSS-E-ST-10-03C, GEVS, GSFC-STD-1000, TM-2001-211221, TP-2005-212792. **Words.** 7 500.

---

## Chapter 12 — The OBC thermal case: an end-to-end study

The author's November 2026 study, written as a design story a student can repeat: a fixed-sink model that could not
make a powered-down spacecraft colder, an analysis that showed why, a decision to build a physical network, limits
moved towards hardware, and the operations consequences.

**Learning outcomes.** The reader can:
1. Diagnose a thermal model's structural limitation from its equations and hand checks.
2. Show how internal dissipation sets the bus temperature (about 1 K/W for EOSAT-1) and what that means for modes.
3. Re-base unit limits on hardware AFTs with a stated margin and propagate the change to monitoring and heaters.
4. Size a survival heater against authority and a cold soak, and decide what not to fix with heater power.
5. Present a thermal analysis with labelled numbers and a reproducible script.

**Sections.**
- 12.1 The question: how cold can the OBC get?
- 12.2 The zone model and its fixed sink
  - 12.2.1 Equations and hand checks
  - 12.2.2 What the model could not show
- 12.3 A first-order bus balance by mode
- 12.4 The physical network and its calibration
- 12.5 New limits and the survival heater
- 12.6 Cold soak and heater authority
- 12.7 Operations consequences: safe mode, load shed, the FPA monitors
- 12.8 Lessons for model fidelity in simulators

**EOSAT-1 worked examples.**
- WE12.1 *Zone-model steady state.* Inputs: OBC C 800 J/K, τ 900 s, G 0.1 W/K to battery, sink +10/+12 °C (OBC_THERMAL_ANALYSIS
  §2). Method: T_ss formula; six cases within 0.25 K of the simulator (§4.1). Script `12_obc_zone.py` (reproduces §4.1).
- WE12.2 *Mode dependence.* Inputs: body single node (NUMBERS H4); P_int 7.7–41.6 W. Method: dT/dP ≈ 0.8 K/W; compare with
  the network's 1 K/W (§8.1). Script `12_obc_modes.py`.
- WE12.3 *Limits and heater.* Inputs: iOBC AFT −25 °C, X2; heater 4 W ON −10/OFF −5 °C; G 0.6 W/K. Method: authority;
  recovery from the −20 K default soak (§8.2: −13.6 °C passive, −8.6 °C with heater). Script `12_obc_soak.py`.
- WE12.4 *What not to fix with heater power.* Inputs: §6 R2 (17.9 W needed in the old model). Method: recompute on the
  network.

**Figures.**
- Fig 12.1 OBC node: zone model vs network over one orbit, nominal and load shed (`fig_S2_12_1_obc_models.py`, data from
  `obc_thermal/network_summary.json` and `summary.json`).
- Fig 12.2 Structure and OBC orbit-average temperature vs internal dissipation (`fig_S2_12_2_k_per_w.py`).
- Fig 12.3 Cold-soak recovery with and without heater (`fig_S2_12_3_soak.py`).

**Analysis scripts.** `12_obc_zone.py`, `12_obc_modes.py`, `12_obc_soak.py`.

**Problems.** (1) Reproduce the six-case hand check. (2) Find the deepest soak the 4 W heater recovers to green.
(3) Should safe mode point +X or −Y at the Sun for a warmer OBC? (4) Move the OBC to the +Y wall: predict. (5) Write
the change request for the OBC red-high limit (X1). (6) Explain why the simulator gates the FPA monitors in survival.
(7) Design an instructor exercise that teaches heater authority.

**Sources.** OBC_THERMAL_ANALYSIS.md, THERMAL_MODEL.md, iOBC, A3200, GEVS, ECSS-E-ST-31C, SSC21-P2-20. **Words.** 7 500.

---

## Chapter 13 — Thermal testing: thermal balance and thermal vacuum

**Learning outcomes.** The reader can:
1. Distinguish thermal-balance and thermal-vacuum tests by purpose, configuration and success criteria.
2. Set test levels, cycles, plateaus, rates and stabilisation criteria from ECSS-E-ST-10-03C and GEVS §2.6, with
   CubeSat tailoring argued.
3. Plan a test: chamber, shroud and environment simulation (IR plates, lamps, heater plates), instrumentation,
   test heaters and the pre-test prediction.
4. Estimate test duration and chamber time.
5. Plan EOSAT-1's protoflight thermal campaign [X7].

**Sections.**
- 13.1 Why test: thermal balance vs thermal vacuum
- 13.2 Requirements and levels
  - 13.2.1 ECSS-E-ST-10-03C
  - 13.2.2 GEVS §2.6 and App. B for CubeSats
  - 13.2.3 Unit, subsystem and system level
- 13.3 Simulating the orbital environment in a chamber
  - 13.3.1 Shrouds, cold plates and heater plates
  - 13.3.2 Infrared and solar simulation
  - 13.3.3 Interfaces and zero-Q guard heaters
- 13.4 Instrumentation and data
- 13.5 Test procedure, stabilisation and duration
- 13.6 Materials and outgassing: bakeout, TML/CVCM
- 13.7 EOSAT-1's thermal test campaign

**EOSAT-1 worked examples.**
- WE13.1 *Test temperatures per unit.* Inputs: X1, X2, X7. Method: protoflight levels; conflicts where the AFT is unknown.
  Script `13_test_levels.py`.
- WE13.2 *Stabilisation time.* Inputs: node τ (NUMBERS H5; structure C 2867 J/K), criterion < 0.1 °C/h (GEVS §2.6.4.2.5).
  Method: exponential approach; time from 5 K off to the criterion. Script `13_stabilisation.py`.
- WE13.3 *Campaign duration.* Inputs: ramp ≤ 1 °C/min, plateaus, cycles (4 tailored vs 12 GEVS goal). Method: D1
  §14.3.4 formula extended with stabilisation. Script `13_stabilisation.py`.

**Figures.**
- Fig 13.1 Notional TB and TVAC profiles for EOSAT-1 (`fig_S2_13_1_profiles.py`).
- Fig 13.2 Chamber configuration with heater plates for a 6U (schematic; `fig_S2_13_2_chamber.py`).
- Fig 13.3 Approach to stability for structure, battery and OBC (`fig_S2_13_3_stability.py`).

**Analysis scripts.** `13_test_levels.py`, `13_stabilisation.py`.

**Problems.** (1) TVAC levels for the OBC by ECSS and GEVS. (2) Hours to stabilise the structure from 5 K off.
(3) Test plan for a heater-controlled battery with a fixed setpoint (5 °C margin rule). (4) Why are skin heaters no
substitute for environment simulation? (5) Total chamber time with 4 and 12 cycles. (6) Thermocouple count and
placement for a 6U. (7) Bakeout plan meeting the CDS limits.

**Sources.** ECSS-E-ST-10-03C, ECSS-E-HB-10-03A, GEVS, GSFC-STD-1000, ECSS-Q-ST-70-04C, CDS-14.1, SSC19-Carvey. **Words.** 8 000.

---

## Chapter 14 — Test–model correlation and the flight model

**Learning outcomes.** The reader can:
1. State correlation criteria (mean error, standard deviation, heater duty) and compute them from test and model data.
2. Choose correlation parameters by sensitivity and adjust them by least squares without over-fitting.
3. Carry a correlated model to flight predictions with reduced uncertainty.
4. Correlate in flight from housekeeping telemetry and trend the thermal design over the mission.

**Sections.**
- 14.1 What correlation means and what it does not prove
- 14.2 Criteria: GEVS §2.6.4.5 and ECSS practice
- 14.3 Method
  - 14.3.1 Sensitivity-guided parameter choice
  - 14.3.2 Least-squares adjustment and identifiability
  - 14.3.3 Transient correlation
- 14.4 From test model to flight model
- 14.5 In-orbit correlation from telemetry
- 14.6 EOSAT-1: a correlation exercise against the simulator

**EOSAT-1 worked examples.**
- WE14.1 *Synthetic test.* Inputs: simulator as "test article" (`thermal_network_runs.py`, chamber-like environment),
  book model with perturbed G and ε (starting errors ±30 %). Method: correlate with `tools/thermnet`; report GEVS
  statistics before/after. Script `14_correlation.py`.
- WE14.2 *In-orbit correlation.* Inputs: simulated housekeeping 0x0400–0x0409 at 60 s with X5 sensor accuracy.
  Method: fit structure–panel conductances from eclipse transients. Script `14_inflight.py`.

**Figures.**
- Fig 14.1 Predicted vs measured scatter before and after correlation (`fig_S2_14_1_scatter.py`).
- Fig 14.2 Parameter sensitivity matrix (heat map; `fig_S2_14_2_sensitivity.py`).
- Fig 14.3 Eclipse transient fit from telemetry (`fig_S2_14_3_inflight.py`).

**Analysis scripts.** `14_correlation.py`, `14_inflight.py`.

**Problems.** (1) Compute the GEVS statistics for a supplied data set. (2) Show two parameter sets fitting equally
well; propose a test case that separates them. (3) Correlate battery mount conductance from heater duty. (4) Flight
prediction uncertainty after correlation. (5) Trend a six-month panel temperature and detect coating degradation.

**Sources.** GEVS, GSFC-STD-1000, ECSS-E-ST-31C, ECSS-E-ST-10-02C, ECSS-E-ST-31-04C. **Words.** 7 000.

---

## Chapter 15 — Thermal control in operations

**Learning outcomes.** The reader can:
1. Derive operational limits (yellow, red) and heater thermostat settings from AFTs and predictions, and write them
   into the monitoring configuration.
2. Predict the thermal effect of operations (imaging duty, safe mode, load shed, manoeuvre preheat, decontamination)
   and plan around it.
3. Read thermal telemetry and diagnose heater and coating anomalies.
4. Hand over a thermal design to an operations team (the O1 interface).

**Sections.**
- 15.1 From allowables to monitoring limits
- 15.2 Thermal constraints in planning
- 15.3 Heaters and thermal FDIR in flight
- 15.4 Anomalies: stuck heaters, cold soak, runaway
- 15.5 Seasonal trends and end-of-life
- 15.6 The thermal hand-over package

**EOSAT-1 worked examples.**
- WE15.1 *Limits audit.* Inputs: `mcs/limits.yaml` thermal rows (NUMBER_LOG), X1. Method: check each limit against AFT ± margin;
  flags OBC red-high. Script `15_limits_audit.py`.
- WE15.2 *Imaging duty and FPA margin.* Inputs: hot case, cooler model (`tcs.yaml`), imaging duty from O1 power profiles
  (sustainable 77.9–83.7 %, NUMBER_LOG). Method: maximum imaging duty that keeps FPA readiness. Script `15_fpa_duty.py`.
- WE15.3 *Cards.* CTG-004 Thermal Exceedance and EMG-006 Thermal Runaway (O1 cards): thermal reasoning behind each step.

**Figures.**
- Fig 15.1 Limit bands vs AFTs for EOSAT-1 units (`fig_S2_15_1_limits.py`).
- Fig 15.2 FPA temperature vs imaging duty in the hot case (`fig_S2_15_2_fpa_duty.py`).

**Analysis scripts.** `15_limits_audit.py`, `15_fpa_duty.py`.

**Problems.** (1) Set yellow/red for the imager. (2) A stuck-on battery heater in sunlight: timeline to red. (3) Plan
a manoeuvre with catbed preheat in eclipse. (4) Write the thermal section of a handover document. (5) Diagnose a slow
rise in −Y panel temperature over a year.

**Sources.** ECSS-E-ST-31C, GEVS, SSC19-WP2-25, O1 (cards CTG-004, EMG-006), NUMBER_LOG. **Words.** 5 500.

---

## Appendices

- **App. A — Constants, units and property tables** (σ CODATA 2018, solar constant, Earth radius conventions; coating
  α/ε from RP-1121 and the datasheets; material k and c_p from ECSS-E-HB-31-01 Parts 4–5). Words 2 500.
- **App. B — Derivations** (plate–sphere view factor; eclipse fraction; radiative cooling of a node; N-shield MLI;
  radiating fin; explicit stability; Newton Jacobian). Words 4 000.
- **App. C — The C2O thermal tools: user guide and validation cases** (`tools/thermnet`, `tools/viewfactor`; the seven
  benchmarks of TOOLS.md with results). Words 3 500.
- **App. D — The EOSAT-1 thermal model** (nodes, surfaces, conductors, radiative couplings, dissipation map, heaters, as in
  `tcs.yaml`, generated by `analysis/appD_model_tables.py`). Words 2 000.
- **App. E — Glossary** (ECSS terms with NASA equivalents). Words 1 500.
- **App. F — Design-review findings register** (added while drafting; S2-DR-01 to S2-DR-18, with provisional-to-final mapping).

**Word total.** Chapters 105 000 (6 000 + 8 500 + 7 000 + 7 000 + 6 500 + 8 500 + 6 000 + 7 000 + 7 000 + 6 000 + 7 500 +
7 500 + 8 000 + 7 000 + 5 500) + appendices 13 500 = 118 500 words, inside the series' 70 000–120 000 range;
front and back matter add about 3 000.

---

## Interfaces with other volumes

| Volume | S2 takes | S2 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Single-node method, α/ε table, D1 §7.1.2 eclipse formula, §14.3.4 TVAC profile | Network method beyond screening. **Three items for the editor:** (a) D1 §9.4.7 ideal-MLI formula and its 0.002 value disagree (NUMBERS H7: 7.25e-4 for N 20, ε 0.03); (b) D1 TVAC "predicted ± 10 °C" vs GEVS "10 °C beyond the AFT" (X7); (c) D1's ±5/10/15 °C convention vs the ECSS chain (X2) |
| D2 *Space Systems Engineering* | Requirements, verification matrices, review gates | TCS requirement and verification examples |
| D3 *Space Environment* | Solar and Earth radiation data, atomic oxygen and UV degradation | Thermal design environments (X4); agreement on who owns the orbit-flux code (TOOLS §2.3) |
| D4 *Product Assurance and Reliability* | Derating rules (temperature), FMECA of heaters and thermostats | Unit temperature predictions for derating and reliability |
| S1 *Structures* | Panel construction, joints, materials | Thermal gradients and temperature ranges for thermo-elastic analysis; joint conductances (X6) |
| S3 *Power Systems* | Line loads by mode, battery heat (I²R, charge inefficiency), array temperatures | Heater power and duty; cell and battery temperatures (the EPS still uses a fixed 65 °C cell temperature) |
| S4 *Attitude Determination and Control* | Attitude modes (nadir, COARSE_SUN), wheel dissipation | Sun-pointing thermal effects; star-tracker and wheel temperature ranges |
| S5 *Orbit Determination, Control and Propulsion* | Catbed heater and propellant limits | Preheat times, propellant temperature predictions |
| S6 *Onboard Computers and FPGAs* | OBC dissipation, board-level limits | OBC thermal case (Ch. 12), board vs box node guidance |
| S7 *Flight Software* | Heater control loops, TCS FDIR | Thermostat logic, software control requirements |
| S8 *Spacecraft Communications* | Transponder dissipation (15 % leaves as RF) | PA temperature predictions |
| P1 *Optical Payloads* | Detector and optics limits, cooler | Imager island, FPA cooler margins, survival finding (Q4) |
| P2 *RF Payloads* | — (EOSAT-1 has none) | Method only |
| V1 *Assembly, Integration and Test* | Test facilities and campaign logistics | TB/TVAC levels and plan (X7), correlation tool |
| V2 *Launch Interfaces and Procurement* | Launch and deployer thermal environment, bakeout requirements | Pre-launch and ascent thermal predictions |
| O1 *Spacecraft Mission Operations* | Cards CTG-004, EMG-006, NOM-013 preheat; limits; housekeeping rates | Limits audit, thermal reasoning behind cards, flight prediction method |
| O2 *Signals from Orbit* | — | — |
| O3 *Space Situational Awareness Analysis* | — | — |
| L1 *Space Law, Licensing and Export* | Export status of thermal software and coolers | — |
| L2 *Space Sustainability* | End-of-life passivation (heaters off, battery) | Thermal state at passivation |

## Open questions for the author (at most 8)

1. **Environment sources.** May the book replace the hot and cold sets (1414/0.35/261, 1322/0.25/218), taken from a
   closed handbook, with values extracted from NASA/TM-2001-211221 matched to node time constants (X4), even where they
   differ from what the simulator runs?
2. **Battery heater.** The BPX datasheet describes four integrated 6 W heating elements (software default manual);
   `tcs.yaml` models an 8 W battery heater. Is the 8 W heater the BPX's own heaters at a different bus voltage, a
   separate heater, or should the configuration follow the datasheet?
3. **OBC high limits.** Red-high +70 °C and yellow-high +60 °C sit above or close to the iOBC's +65 °C maximum. Change
   the limits, or name the OBC part whose rating supports them?
4. **Imager survival.** The simulator's own cold-season load shed takes the unpowered TriScape100-class imager to
   −26.7 °C, below its −25 °C survivable limit. Treat this in the book as a finding (survival heater, design change,
   or an operational rule), and should the configuration change?
5. **Margin convention.** Teach the ECSS chain (prediction + 10 K pre-correlation uncertainty, +5 K acceptance, +5 K
   qualification) as the book's convention, with GEVS once, and ask D1 to align its ±5/10/15 °C convention?
6. **Tool ownership.** Agree that S2 owns `tools/thermnet` (including correlation) and `tools/viewfactor`, with β and
   shadow taken from `smo_common.orbit`, and that D3 and V1 use them?
7. **Simulator fidelity changes.** The book will quantify three simulator simplifications (no wing–body radiation,
   hand-set internal (εA)_eff, fixed 65 °C cell temperature in the EPS). Should findings feed back into `sim/`, or stay
   as teaching material only?
8. **Real thermal test data.** Is there a uOttawa or partner CubeSat thermal-vacuum data set (for example from the
   CUBICS work) that could be published as the correlation case, in place of the simulator-as-test-article exercise?
