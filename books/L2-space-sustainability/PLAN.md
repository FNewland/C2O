# L2 *Space Sustainability* — chapter plan

Volume L2 of the open space book series (strand L, law and sustainability). Author and editor
Franz Newland; CC BY 4.0. Plan drafted 2026-12-01 under `books/kit/DRAFTING_BRIEF.md`.
Companion files: `SOURCES.md` (keys used below), `NUMBERS.md` (H1–H6, S1),
`EOSAT1_EXTENSIONS.md` (X-1 to X-9), `TOOLS.md` (T1–T5).

## Purpose and audience

*Space Sustainability* teaches an engineer to design, operate and dispose of a spacecraft so
that it leaves the orbital environment, the Earth's atmosphere and the night and radio sky in
a state that others can still use, and to show that it has done so to a regulator, an agency
and the public. It is written for final-year undergraduates, graduate students and
early-career engineers who know basic spacecraft design (D1) and want to do the sustainability
work of a mission: size the disposal, write the debris mitigation plan, verify compliance,
estimate re-entry risk, plan collision avoidance, put a number on the mission's environmental
footprint and its life-cycle impacts, and answer to the rules and ratings that now apply.

The method throughout is that of a working engineer: state the requirement and where it comes
from, derive the physics behind it, compute it for EOSAT-1, check the result by a second
route, and say how it is verified (analysis, test, review). EOSAT-1's disposal and footprint
run through every chapter, from the natural-decay problem of Chapter 3 to the full
sustainability case of Chapter 15.

**Boundaries with neighbouring volumes.** L2 takes the debris population and its modelling,
conjunction mathematics, drag physics and re-entry prediction from O3 and teaches them only to
the depth the design and compliance work needs; it takes the end-of-life cards and their
operation from O1; it leaves treaty law, licensing procedure and export control to L1. Where a
topic is shared, L2 owns the *requirement and its verification*: what a sustainable design must
achieve and how one proves it.

**Length.** 15 chapters and 6 appendices; as written about 109 826 words in total (see "As written" below).

**Recurring numbers** (NUMBERS.md): natural lifetime 4.95 yr (mean) and 14.15 yr (solar
minimum) from 513 km; disposal 34.32 m/s to a 513 × 390 km orbit; residual lifetime 1.46 and
4.17 yr; disposal takes 51 % of the Δv capability; area-time product reduced 2.0–2.6 times by
disposal.

---

## As written (reviewer's update, 2026-12-03)

The chapters were drafted in parallel and reviewed as one book. Where this plan and a chapter
disagree, the chapter wins; the plan below has been corrected where a difference matters to a
reader of the plan, and the deviations each drafting agent recorded are listed in CHANGES.md.

| Chapter | File | Words (approx.) |
|---|---|---|
| 00 | `chapters/00_front_matter.md` | 2 103 |
| 01 | `chapters/01_shared_environment.md` | 6 241 |
| 02 | `chapters/02_debris_environment.md` | 6 401 |
| 03 | `chapters/03_orbital_lifetime.md` | 5 833 |
| 04 | `chapters/04_mitigation_rules.md` | 6 593 |
| 05 | `chapters/05_sdmp_compliance.md` | 7 388 |
| 06 | `chapters/06_design_for_disposal.md` | 6 579 |
| 07 | `chapters/07_passivation.md` | 5 952 |
| 08 | `chapters/08_reentry_casualty.md` | 5 522 |
| 09 | `chapters/09_collision_avoidance.md` | 8 785 |
| 10 | `chapters/10_capacity_footprint.md` | 5 564 |
| 11 | `chapters/11_dark_quiet_skies.md` | 5 354 |
| 12 | `chapters/12_lifecycle_impacts.md` | 5 104 |
| 13 | `chapters/13_responsible_space_governance.md` | 7 848 |
| 14 | `chapters/14_rating_reporting.md` | 5 354 |
| 15 | `chapters/15_sustainability_case.md` | 6 306 |
| 91 | `chapters/91_appendix_a_datasheet.md` | 1 510 |
| 92 | `chapters/92_appendix_b_sdmp.md` | 2 520 |
| 93 | `chapters/93_appendix_c_tools.md` | 1 884 |
| 94 | `chapters/94_appendix_d_notation.md` | 1 223 |
| 95 | `chapters/95_appendix_e_glossary.md` | 1 621 |
| 96 | `chapters/96_appendix_f_findings_register.md` | 2 325 |
| 99 | `chapters/99_back_matter.md` | 1 816 |

Totals: chapters 1–15 about 94,824 words, appendices A–F and back matter about 12,899 words,
front matter about 2,103 words.

**Deviations from the plan, as written.**
- Six appendices (A–F): Appendix F, the design-review findings register (L2-DR-01 to L2-DR-13),
  was added.
- No C2O tool (T1–T5) was built; every chapter uses its own analysis script in `analysis/`
  (Appendix C lists the benchmarks each future tool must pass). Orrery was not available, so
  shell densities come from GCAT (Chapter 2) and O3's published values (Chapter 9).
- Chapter 3: WE 3.3 does not reproduce prop.yaml's NRLMSIS figures (4.7/33/7.2 yr); L2 obtains
  5.45/29.24/6.59 yr and the difference is an author item (NUMBERS.md N-3). WE 3.4 is a dated,
  schedule-conditional ensemble; ESA's full-cycle method is in Chapter 5 (WE 5.2).
- Chapter 5: Figure 5.1 is the verification flow (§5.3) and Figure 5.2 the deliverables against the
  review gates (§5.4), in order of first reference; Figure 5.3 (lifetime against cycle phase) added;
  §5.7 (reading an SDMR critically) added.
- Chapter 7: planned Figure 7.1 (fragmentation causes) dropped; the figures are the stored-energy
  chart, the battery discharge and the passivation sequence.
- Chapter 9: Figure 9.4 (descent through the dense shells) added.
- Chapter 10: Figure 10.1 is the index against altitude (line plot, in place of the planned
  contour) and Figure 10.2 the footprint of four end-of-life options, in order of first
  reference; WE 10.4 added.
- Chapter 11: the governing brightness limit at 513 km is 7.0 Vmag (ESA and DQS floor); the
  formula alone gives 6.92 (NUMBERS.md N-4 corrected). Figure 11.2 is a yearly histogram.
- Chapter 12: launcher fixed to the series baseline (Falcon 9 Transporter rideshare) pending V2;
  manufacturing not quantified.
- Chapter 14: the Mission Index uses an area-time proxy with a stated capacity share in place of T3.
- Chapter 15: WE 15.2 and the successor table (Table 15.3) as written; extension X-13 (launch
  date = TLE epoch) added for the timelines of Chapters 13 and 15.

---

## Part I — The problem

### Chapter 1 — Space as a shared environment

**Learning outcomes.** The reader will be able to:
1. Define space sustainability in the terms of the UN Long-term Sustainability Guidelines and
   distinguish its three engineering dimensions: the orbital environment, the Earth's
   environment (launch and re-entry), and the sky and spectrum.
2. Explain why orbital space behaves as a common-pool resource and identify the externality a
   single mission imposes on others.
3. Map the actors (operators, agencies, regulators, insurers, astronomers, the public) and the
   instruments that bind each (guidelines, standards, licences, ratings).
4. List EOSAT-1's sustainability-relevant design facts and locate each in the configuration.

**Outline.**
- 1.1 What "sustainable" means for space activities
  - 1.1.1 The UN definition and the 2019 guidelines
  - 1.1.2 Three dimensions: orbit, Earth, sky and spectrum
  - 1.1.3 Sustainability, safety and security: overlaps and differences
- 1.2 Orbital space as a commons
  - 1.2.1 Rivalry without exclusion: why debris is an externality
  - 1.2.2 Lessons and limits of the planetary-boundary analogy
- 1.3 Who acts and what binds them
  - 1.3.1 Voluntary guidelines, standards, licence conditions, agency requirements
  - 1.3.2 Market and reputational instruments: charters and ratings
- 1.4 EOSAT-1 as the flight example
  - 1.4.1 The spacecraft and its orbit
  - 1.4.2 EOSAT-1's sustainability data sheet (pointer to Appendix A)
- 1.5 How to use this book with D1, O1, O3 and L1

**Worked examples.**
- WE 1.1 *EOSAT-1's sustainability data sheet.* Inputs: orbit.yaml `altitude_km` 513,
  `inclination_deg` 97.39; prop.yaml masses 12.0/0.400 kg, Isp 220/196 s; geometry.yaml bus
  0.100 × 0.226 × 0.366 m; B = 77.9 kg/m²; NOM-014 disposal. Method: tabulate and cite each
  value to its file. Result: Table 1.2. Check: cross-check against O1 number log.

**Figures.**
- Fig 1.1 Three dimensions of space sustainability and the instruments acting on each (block
  diagram; `figures/scripts/fig_l2_1_1_dimensions.py`, matplotlib boxes, no data).
- Fig 1.2 EOSAT-1 lifecycle with the sustainability decision points marked, Phase 0 to F
  (timeline; `fig_l2_1_2_lifecycle.py`; data: D1/O1 phase names, ECSS review names).

**Analysis scripts.** None new (uses `00_baseline_check.py` for the data sheet).

**Problems (ideas).**
1. Classify ten listed activities (a rideshare launch, a drag sail, a radar satellite's
   sidelobes, an ASAT test, a mega-constellation filing) by dimension and instrument.
2. Write a one-paragraph externality argument for one conjunction between two operators.
3. Find three EOSAT-1 configuration values that a regulator would ask for and cite their files.
4. Compare the UN LTS definition with a Doughnut-style "floor and ceiling" framing; where does
   the analogy break?
5. Identify which volume of the series owns each of five listed questions.

**Sources.** UNLTS2019, UNSDMG2010, IADC2025, ESAIPOL2023, Rockstrom2009, ESASER2026, D1, O1.
**Estimated words.** 5 000.

---

### Chapter 2 — The debris environment and its growth

**Learning outcomes.**
1. Describe the catalogued and estimated population by size class and orbital regime, with
   dated values from ESA's statistics, and explain how each class is known (tracked vs
   modelled).
2. Compute spatial density, flux and expected collisions for a spacecraft in a shell from a
   population table.
3. Derive the simple source–sink balance of a shell and explain critical density and the
   cascade argument.
4. Interpret the ESA environment report's trend indicators (launch traffic, fragmentation
   events, compliance).
5. Place EOSAT-1's 513 km shell in the population and estimate its collision exposure.

**Outline.**
- 2.1 What is up there
  - 2.1.1 Catalogued objects and the size–detectability limit
  - 2.1.2 Estimated populations: 10 cm, 1 cm, 1 mm
  - 2.1.3 Regimes and families: LEO shells, SSO, constellations, GEO
- 2.2 Where debris comes from
  - 2.2.1 Mission-related objects, fragmentations, collisions, solid-motor slag, ejecta
  - 2.2.2 Fragmentation statistics and their causes
- 2.3 Density, flux and collision rate
  - 2.3.1 Spatial density in a shell
  - 2.3.2 Flux through a cross-section and the kinetic theory estimate
  - 2.3.3 Expected collisions and the Poisson probability
- 2.4 Growth and stability
  - 2.4.1 A one-shell source–sink model
  - 2.4.2 Critical and runaway densities
  - 2.4.3 What the evolutionary models say, and what they cannot
- 2.5 EOSAT-1 in its shell

**Worked examples.**
- WE 2.1 *Collision expectation for EOSAT-1 against catalogued objects.* Inputs: altitude
  513 km [C]; tumbling cross-section 0.214 m² [X-1]; mean relative speed ~10 km/s [E, O3 Ch 6];
  shell density from Orrery `orbits_data.build_shell_model` (live snapshot aggregate, dated);
  exposure 2 yr + 14.15 yr (H1b) vs 2 + 4.17 yr (H3b). Method: N = S·v_rel·A·t,
  P = 1 − e^{−N}. Check: order of magnitude against the D1 rule-of-thumb flux and dimensional
  check. Script `01_population_shells.py`.
- WE 2.2 *One-shell balance.* Inputs: illustrative source rates and the residence time at
  513 km from H1a. Method: dN/dt = S − N/τ + k N². Check: k = 0 limit gives N = Sτ.

**Figures.**
- Fig 2.1 Population by size class and status, dated (bar chart; `fig_l2_2_1_population.py`;
  data DISCOS2026, ESASER2026 values typed with date).
- Fig 2.2 Spatial density vs altitude for catalogued objects with EOSAT-1's shell and the
  disposal orbit marked (line; `fig_l2_2_2_density.py`; data: Orrery aggregate snapshot).
- Fig 2.3 Phase plane of the one-shell model: stable, unstable and runaway regions (curves;
  `fig_l2_2_3_sourcesink.py`; analytic).

**Analysis scripts.** `01_population_shells.py`.

**Problems.**
1. From a given density profile compute the flux on EOSAT-1 at 513 km and at 390 km.
2. Show that the residence time in a shell is roughly H·B/(ρ√(μa)) and evaluate it for 400,
   513 and 800 km.
3. Derive the critical density condition of the one-shell model.
4. Read the ESA report and describe the trend in fragmentation events per year; what cannot
   the trend tell you?
5. Estimate the 1 cm impact probability on EOSAT-1's wings over two years from a stated flux.
6. Discuss why tracked-object density understates collision risk for a CubeSat.
7. Repeat WE 2.1 with the 0.07 m² flight area; when is each area the right one?

**Sources.** DISCOS2026, ESASER2026, ESASER2025, KesslerAnzMeador2001, Kessler1978 (further
reading), Lewis2020 (further reading), DAmbrosio2023 (further reading), ECSSE100004, O3.
**Estimated words.** 7 000.

---

### Chapter 3 — Orbital lifetime and natural cleansing

**Learning outcomes.**
1. Derive the circular-orbit decay equation and the orbit-averaged equations for a and e
   under drag, and state their assumptions.
2. Evaluate lifetime with an exponential atmosphere and with an empirical model, and explain
   the role of solar and geomagnetic activity.
3. Express a lifetime as a distribution (percentiles) rather than a single value, and choose
   the percentile a rule asks for.
4. Quantify the sensitivity of lifetime to B, attitude and solar activity for EOSAT-1.
5. Explain how long-term thermospheric cooling changes lifetimes and capacity.

**Outline.**
- 3.1 Why things come down
  - 3.1.1 Drag acceleration and the ballistic coefficient
  - 3.1.2 Decay of a circular orbit
  - 3.1.3 Decay of an eccentric orbit: perigee first, then circularisation
- 3.2 The upper atmosphere
  - 3.2.1 Exponential models and scale height
  - 3.2.2 Empirical models: CIRA, NRLMSIS, JB2008 (overview)
  - 3.2.3 Solar flux and geomagnetic drivers; the solar cycle
- 3.3 Lifetime as a distribution
  - 3.3.1 Uncertain inputs: activity, B, attitude
  - 3.3.2 Percentiles and what the rules ask for
- 3.4 EOSAT-1's natural lifetime
  - 3.4.1 Mean and solar-minimum cases
  - 3.4.2 Sensitivity to area and attitude
- 3.5 A cooling thermosphere
- 3.6 Verifying a lifetime claim

**Worked examples.**
- WE 3.1 *Natural lifetime from 513 km.* Inputs: altitude 513 km (orbit.yaml), B = 77.9 kg/m²
  (prop.yaml), CIRA-72 exponential table, ×1 and ×0.35. Method: integrate
  da/dt = −ρ√(μa)/B to 120 km. Result 4.95 and 14.15 yr (H1). Check: quadrature, and the 1/k
  scaling.
- WE 3.2 *Tumbling vs controlled.* Inputs: X-1 (0.214 m², B 25.5 kg/m²). Result 4.63 yr at
  solar minimum (S1c). Discussion: why this cannot be credited (N-2).
- WE 3.3 *NRLMSIS cross-check.* Inputs: prop.yaml F10.7 cases 140 and 70. Method: T1 or
  `03_lifetime_uncertainty.py` with `pymsis`. Target: reproduce prop.yaml's 4.7 and 33 yr
  before quoting them (NUMBERS.md N-3).
- WE 3.4 *Percentile lifetime.* Inputs: ensemble over five activity scales and five B
  multipliers (method as O3 §9 and ESSBHBU002 §5.1.5). Result: p10/p50/p90; compare p50 with
  5 yr.

**Figures.**
- Fig 3.1 Altitude vs time for natural decay from 513 km, mean and solar minimum
  (`fig_l2_3_1_decay.py`; data `00_baseline_check.py` integrator).
- Fig 3.2 Lifetime vs initial altitude for B = 25.5, 77.9 and 150 kg/m², with 5 and 25 yr
  lines (`fig_l2_3_2_lifetime_map.py`; T1 or analysis script).
- Fig 3.3 Lifetime distribution for EOSAT-1 (histogram with p50/p90; `fig_l2_3_3_ensemble.py`).

**Analysis scripts.** `00_baseline_check.py` (exists), `03_lifetime_uncertainty.py`; tool T1.

**Problems.**
1. Derive da/dt for a circular orbit from the energy loss per orbit.
2. Show that scaling density by k scales lifetime by 1/k in the circular case.
3. Compute the lifetime of a 3U CubeSat from 400 and 550 km and compare with D1 §7.3.3.
4. Explain why the eccentric disposal orbit lives longer than a circular orbit at its
   perigee and shorter than one at its mean altitude (use H3 brackets).
5. With a 30 % log-normal uncertainty in B, what percentile of EOSAT-1's natural lifetime
   meets 5 yr at mean activity?
6. Using Brown2021's conclusions qualitatively, argue the direction of the effect on a
   25-year compliance case made today for 2050.
7. Fly the simulator for ten days and compare GPS altitude decay with WE 3.1 (comment on
   why the simulator's SGP4 orbit is not a drag model).

**Sources.** ECSSE100004, Picone2002 (further reading), Emmert2021, ESSBHBU002, Brown2021,
Johnson2011, D1, O3.
**Estimated words.** 7 500.

---

## Part II — The rules

### Chapter 4 — Mitigation guidelines, standards and national rules

**Learning outcomes.**
1. State the core measures common to the IADC and UN guidelines and the numerical thresholds
   of each current instrument (IADC Rev. 4, ISO 24113 via ECSS-U-AS-10C, ESA ESSB-ST-U-007,
   NASA-STD-8719.14, FCC 22-74, ISED SMSE-009-26).
2. Distinguish guideline, standard, agency requirement and licence condition, and explain how
   each becomes binding on a project.
3. Build a compliance matrix for a mission against several instruments and identify the
   governing (most demanding) requirement for each measure.
4. Explain ESA's Zero Debris approach and what it changes relative to the 25-year practice.

**Outline.**
- 4.1 From guidelines to requirements
  - 4.1.1 The IADC and the UN guidelines
  - 4.1.2 ISO 24113 and its ECSS adoption
  - 4.1.3 Agency requirements: ESA, NASA
  - 4.1.4 Licence conditions: FCC, ISED and others
- 4.2 The measures, one by one
  - 4.2.1 Limiting release during normal operations
  - 4.2.2 Preventing break-ups
  - 4.2.3 Avoiding collisions
  - 4.2.4 Post-mission disposal from LEO and GEO
  - 4.2.5 Re-entry safety
  - 4.2.6 Trackability and information sharing
- 4.3 Protected regions and disposal orbits
  - 4.3.1 LEO and GEO protected regions
  - 4.3.2 The GEO re-orbit formula
- 4.4 Zero Debris: what changed in 2023
- 4.5 The compliance matrix
- 4.6 EOSAT-1 against six instruments

**Worked examples.**
- WE 4.1 *GEO re-orbit altitude.* Inputs: IADC2025 §5.3.1.1 formula, C_R 1.2–1.5, A/m for a
  generic GEO satellite [A]. Check: limiting case A/m → 0 gives 235 km. (Contrast case; EOSAT-1
  is LEO.)
- WE 4.2 *EOSAT-1 compliance matrix.* Inputs: H1, H3, X-6, residual pressurant 9.33 bar
  (prop.yaml `tank_pressure_eol_bar`), trackability (bus 0.366 m, X-7). Method: row per measure,
  column per instrument, governing value highlighted. Result: Table 4.4. Check: review against
  O1 Table 19.2.

**Figures.**
- Fig 4.1 Genealogy of the instruments, from the first IADC guidelines to 2026 (timeline; `fig_l2_4_1_genealogy.py`;
  dates from SOURCES).
- Fig 4.2 LEO and GEO protected regions to scale with EOSAT-1's orbit (`fig_l2_4_2_regions.py`;
  IADC2025 dimensions).
- Fig 4.3 Disposal lifetime limits by instrument against EOSAT-1's natural and disposal
  lifetimes (bar; `fig_l2_4_3_limits.py`; H1, H3).

**Analysis scripts.** `04_rules_matrix.py`.

**Problems.**
1. For a 300 kg Earth-observation satellite at 700 km, which instrument governs disposal?
2. Compute the GEO re-orbit perigee increase for A/m = 0.02 m²/kg and C_R = 1.3.
3. Explain how an ESA project's 5-year requirement differs in its percentile from a simple
   "5 years at mean activity" claim.
4. Draft the compliance-matrix rows for passivation for EOSAT-1.
5. A Canadian operator launches in 2027 and another in 2029: which ISED conditions apply to
   each? (Check D19 in the source.)
6. Which instrument has a requirement on brightness? Quote its clause number.
7. Discuss the difference between "as soon as practicable" and a numerical limit.

**Sources.** IADC2025, UNSDMG2010, ISO24113 (further reading), ECSSUAS10C, ESSBSTU007,
ESAIPOL2023, NASASTD871914C, FCC2274, ISEDSMSE00926, ESAZeroDebris2023, ESASER2026, O1.
**Estimated words.** 7 500.

---

### Chapter 5 — The debris mitigation plan and compliance verification

**Learning outcomes.**
1. Structure a space debris mitigation plan (SDMP) and report (SDMR) following the ESA
   template and the ECSS requirement set.
2. Select a verification method (analysis, review of design, test, inspection) for each
   requirement and name the open tool that supports it.
3. Perform and document a probabilistic lifetime assessment to the standard asked by ESA's
   verification guidelines.
4. Trace each SDMP commitment into the design baseline and into the operations cards.
5. Plan when each part of the SDMP is due across the ECSS reviews (MDR to ELR).

**Outline.**
- 5.1 What the plan is for
- 5.2 Structure of the SDMP and SDMR
  - 5.2.1 Mission description and debris-relevant design features
  - 5.2.2 Measures and their verification
  - 5.2.3 Risk assessments: lifetime, casualty, collision
- 5.3 Verification methods and tools
  - 5.3.1 Analysis: DRAMA, DAS, the C2O tools
  - 5.3.2 Review of design and test
  - 5.3.3 Assumptions and their documentation
- 5.4 The plan through the life cycle
  - 5.4.1 Review gates and what is due at each
  - 5.4.2 Mission extension and reassessment
- 5.5 EOSAT-1's SDMP, section by section

**Worked examples.**
- WE 5.1 *EOSAT-1 SDMP outline.* Inputs: the ESA template ESA-TECQI-RP-2026-002391 (listed in
  ESACAP); EOSAT-1 values from WE 4.2. Result: Appendix B skeleton. Check: every row of the
  Chapter 4 matrix has an SDMP section.
- WE 5.2 *Probabilistic lifetime to ESA's verification standard.* Inputs: WE 3.4 ensemble; end
  of mission at 2 yr. Method: compare p50 with 5 yr (ESACubeSatSDM2025). Result: compliance
  class with and without disposal.

**Figures.**
- Fig 5.1 Verification flow from requirement to evidence (diagram; `fig_l2_5_1_vflow.py`).
- Fig 5.2 SDMP content mapped to ECSS reviews (matrix chart; `fig_l2_5_2_sdmp_reviews.py`).

**Analysis scripts.** `04_rules_matrix.py` (shared); T1 for WE 5.2.

**Problems.**
1. Write the verification method for five listed requirements.
2. Draft the "assumptions" section of EOSAT-1's lifetime analysis.
3. A mission extension of one year is proposed at end of life: list what the SDMP update must
   reassess (cite ESSBSTU007 and ESAIPOL2023).
4. Identify the review at which the casualty-risk budget must first exist.
5. Critique a fictional SDMR extract that quotes a single lifetime with no activity case.
6. List three lessons from Letizia2025SDC9 that apply to a university CubeSat.

**Sources.** ECSSUAS10C, ESSBSTU007, ESSBHBU002, ESACubeSatSDM2025, ESACAP, ESAIPOL2023,
Letizia2025SDC9, O1.
**Estimated words.** 6 500.

---

## Part III — Design for sustainability

### Chapter 6 — Design for disposal

**Learning outcomes.**
1. Size a propulsive disposal (perigee lowering, direct re-entry) and derive the Δv and
   propellant for a target lifetime.
2. Size a passive disposal device (drag sail, boom, tether) and compare it with propulsion in
   a trade study.
3. Allocate and verify the probability of successful disposal, including reserves and the
   failure modes that remove the capability.
4. Explain how the disposal reserve shapes the whole mission's Δv budget and operations.
5. Specify design-for-removal features and judge when they are justified for a small mission.

**Outline.**
- 6.1 Disposal options
  - 6.1.1 Natural decay
  - 6.1.2 Propulsive perigee lowering and direct re-entry
  - 6.1.3 Drag augmentation and electrodynamic tethers
  - 6.1.4 Removal by a servicer
- 6.2 Sizing a propulsive disposal
  - 6.2.1 Δv for a target perigee
  - 6.2.2 Target perigee for a target lifetime (the inverse problem)
  - 6.2.3 Burn splitting and operational constraints
- 6.3 Sizing a drag device
  - 6.3.1 Area for a target lifetime
  - 6.3.2 Deployment reliability and attitude
- 6.4 Probability of successful disposal
  - 6.4.1 The disposal chain as a reliability block diagram
  - 6.4.2 Reserves, end-of-life triggers and mission extensions
- 6.5 Design for removal
- 6.6 EOSAT-1's disposal design and trade

**Worked examples.**
- WE 6.1 *Disposal Δv.* Inputs: r₁ = R_E + 513 km, r_p = R_E + 390 km, μ (prop.yaml).
  Result 34.32 m/s (H2). Check: linearised 33.94 m/s; sensitivity 3.58 km per m/s.
- WE 6.2 *Residual lifetime.* Inputs: 513 × 390 km, B 77.9. Result 1.46 / 4.17 yr (H3). Check:
  brackets 0.54 and 1.71 yr.
- WE 6.3 *Disposal share of the budget.* Inputs: prop.yaml Isp, masses, 64.1 m/s required.
  Result 51.3 % of capability, 0.207–0.217 kg propellant, 38 m/s reserve (H4).
- WE 6.4 *Trade: propulsion vs drag sail.* Inputs: SSTSOA2026 classes (≈0.25 kg / 1 m² and
  ≈0.29 kg / 2.2 m² devices; datasheets to be fetched before naming products); EOSAT-1 mass
  12.0 kg. Method: B with sail, lifetime from 513 km (T1), mass and volume penalty, failure
  modes, effect on collision cross-section (area-time product, H6 method). Result: weighted
  decision matrix.
- WE 6.5 *Disposal reliability.* Inputs: X-6 series model; unit reliabilities [A, D4 to
  supply]. Result 0.92 vs 0.90 floor; sensitivity to a one-year extension.

**Figures.**
- Fig 6.1 Δv vs target perigee and residual lifetime for EOSAT-1 (`fig_l2_6_1_dv_perigee.py`;
  `06_disposal_trade.py`).
- Fig 6.2 Perigee after each of the six NOM-014 burns (step; `fig_l2_6_2_burns.py`; prop.yaml,
  NOM-014; recomputed by script).
- Fig 6.3 Lifetime vs drag-sail area from 513 km, mean and solar minimum
  (`fig_l2_6_3_sail.py`; T1).
- Fig 6.4 Disposal-chain reliability block diagram (`fig_l2_6_4_rbd.py`).

**Analysis scripts.** `06_disposal_trade.py`; T1.

**Problems.**
1. Compute the Δv to lower EOSAT-1's perigee to 200 km and compare the lifetime.
2. Find the perigee that gives 5.0 yr at solar minimum; compare with prop.yaml's 405 km /
   30.1 m/s.
3. Size a drag sail that meets 5 yr at solar minimum from 513 km for a 12 kg spacecraft.
4. List failure modes that leave EOSAT-1 unable to dispose and the card that responds
   (O1 CTG-028).
5. Compute how much of the reserve a 20 % drag-make-up overrun (H5) would consume over 2 yr.
6. A one-year extension is proposed: recompute disposal propellant and probability.
7. Should a 6U carry design-for-removal markers? Argue with ESAD4R2026's scope note.
8. Use the simulator's `prop_underperformance` scenario to re-plan the disposal.

**Sources.** IADC2025, ESSBSTU007, ESSBHBU002, ESACubeSatSDM2025, SSTSOA2026, ESAD4R2026,
ISEDSMSE00926, O1, D1.
**Estimated words.** 8 000.

---

### Chapter 7 — Passivation and break-up prevention

**Learning outcomes.**
1. Inventory the stored energy of a spacecraft (chemical, pressure, electrical, kinetic) and
   compute each.
2. Explain the break-up mechanisms of each store and the evidence from fragmentation
   statistics.
3. Design passivation provisions and their verification, including the "safe level"
   alternative for small batteries.
4. Plan the passivation sequence so that autonomy cannot undo it.
5. Report residues that cannot be removed.

**Outline.**
- 7.1 Why spacecraft break up
- 7.2 Stores of energy
  - 7.2.1 Propellant and pressurant
  - 7.2.2 Batteries
  - 7.2.3 Momentum wheels and other rotating parts
  - 7.2.4 Pyrotechnics and residual heat
- 7.3 Designing for passivation
  - 7.3.1 Venting, depletion, disconnects
  - 7.3.2 Inhibits and autonomy
  - 7.3.3 The safe-level argument for small cells
- 7.4 Verifying and reporting passivation
- 7.5 EOSAT-1's passivation

**Worked examples.**
- WE 7.1 *EOSAT-1 stored energy.* Inputs: residual pressurant 9.33 bar in 560 cm³
  (prop.yaml), propellant residue below 5 g (prop.yaml `interlocks.prop_min_g`), battery
  100 Wh (eps.yaml), wheels 4 × rotor inertia 5.2 × 10⁻⁵ kg·m² at 1 200 rpm bias
  (aocs.yaml). Method: E = pV ln(p/p₀) for isothermal gas (and pV/(γ−1) bound), ½Iω²,
  battery energy. Check: compare each with the energy of the LMP-103S residue.
- WE 7.2 *Battery discharge after the charge path opens.* Inputs: OBC 6 W, receiver 1.5 W,
  heaters by thermostat (O1 number log), 100 Wh. Method: `sim/tools/power_budget.py` profile
  or hand budget. Result: hours to depletion.

**Figures.**
- Fig 7.1 Fragmentation events by cause (bar; `fig_l2_7_1_causes.py`; ESASER2026 values, dated).
- Fig 7.2 Stored energy of EOSAT-1 by source, log scale (`fig_l2_7_2_energy.py`;
  `07_passivation.py`).
- Fig 7.3 Passivation sequence and the autonomy that must be disabled first (diagram; O1 cards).

**Analysis scripts.** `07_passivation.py`.

**Problems.**
1. Compute the stored energy of the pressurant at BOL (22 bar) and at depletion (9.33 bar).
2. Why does EOSAT-1 have no venting path, and what would one cost in mass and risk?
3. Write the verification statement for "battery charge path opened".
4. A colleague proposes stopping the wheels before disabling autonomy: what can go wrong?
5. Estimate the time for the battery to self-discharge to a safe level, with a stated rate.
6. Draft the residue paragraph of EOSAT-1's disposal report.

**Sources.** IADC2025, ESSBSTU007, ESACubeSatSDM2025, ESASER2026, UNSDMG2010, O1.
**Estimated words.** 6 000.

---

### Chapter 8 — Re-entry, demise and casualty risk

**Learning outcomes.**
1. Explain uncontrolled and controlled re-entry, break-up altitude and the physics of demise.
2. Compute casualty area and casualty expectation for a list of surviving fragments and judge
   them against the 10⁻⁴ requirement.
3. Apply design-for-demise techniques and identify the components that drive risk.
4. Weigh design for demise against atmospheric deposition of re-entry products.
5. Show EOSAT-1's demise screening and its residual risk.

**Outline.**
- 8.1 Coming home
  - 8.1.1 Entry, heating and break-up
  - 8.1.2 Controlled and uncontrolled re-entry
- 8.2 Will it survive?
  - 8.2.1 Lumped-mass heating and ablation
  - 8.2.2 Materials and shapes that survive
- 8.3 Casualty risk
  - 8.3.1 Casualty area and the 15 J criterion
  - 8.3.2 Population exposure and latitude weighting
  - 8.3.3 Requirements: 10⁻⁴ and stricter constellation limits
- 8.4 Design for demise
  - 8.4.1 Material substitution, early break-up, containment
  - 8.4.2 The casualty-risk budget from Phase 0
- 8.5 What re-entry puts into the atmosphere (pointer to Chapter 12)
- 8.6 EOSAT-1's re-entry

**Worked examples.**
- WE 8.1 *Casualty area of a fragment set.* Inputs: a three-fragment illustrative set;
  A_c = Σ(0.6 + √A_i)² (ESSBSTU004 definition of casualty area with 0.36 m²). Check: single
  fragment limit.
- WE 8.2 *EOSAT-1 demise screen.* Inputs: X-3 tank (Al, 0.18 kg), X-4 optics (0.30 kg glass),
  X-5 flywheels (4 × 0.10 kg steel), magnetorquers (aocs.yaml), break-up 78 km
  (ESSBHBU003). Method: T2. Result: survivor list and casualty expectation with latitude
  weights for i = 97.39° (Orrery `risk.ground.casualty`).
- WE 8.3 *Trade: titanium vs aluminium tank.* Inputs: X-3 variant. Result: change in
  casualty area.

**Figures.**
- Fig 8.1 Heating and demise altitude vs size for aluminium, steel and titanium spheres
  (`fig_l2_8_1_demise.py`; T2).
- Fig 8.2 Population fraction under the ground track by latitude for i = 97.39°
  (`fig_l2_8_2_latitude.py`; Orrery weights).
- Fig 8.3 EOSAT-1 casualty-risk budget by component (bar; `08_demise_screen.py`).

**Analysis scripts.** `08_demise_screen.py`; T2.

**Problems.**
1. Compute the casualty area of a 1 kg steel flywheel of given size if it survives.
2. Why does inclination change casualty expectation for the same casualty area?
3. List EOSAT-1 parts that ESSBHBU003 would flag and justify each verdict.
4. Explain the tension between design for demise and atmospheric deposition (Ferreira2024,
   Murphy2023).
5. When would a controlled re-entry be required for a constellation spacecraft?
6. Estimate the casualty expectation of a 1 000 kg spacecraft with 20 % surviving mass,
   with stated assumptions.

**Sources.** ESSBSTU004, ESSBHBU003, ESSBSTU007, IADC2025, NASASTD871914C, ESSBHBU002,
Ferreira2024, Murphy2023, O3.
**Estimated words.** 7 000.

---

### Chapter 9 — Collision avoidance as a shared responsibility

**Learning outcomes.**
1. Explain conjunction screening, the collision probability and the action thresholds used
   by agencies and operators.
2. Size the manoeuvre capability, response time and data a spacecraft needs to take part in
   collision avoidance, and verify it against ESSB-ST-U-007.
3. Explain trackability, identification and ephemeris sharing as obligations to others.
4. Describe the civil and military screening services and how an operator registers.
5. Estimate EOSAT-1's lifetime collision exposure to untracked debris and its CA burden.

**Outline.**
- 9.1 Two kinds of collision risk: tracked and untracked
- 9.2 Conjunction assessment in brief (pointer to O3 for the mathematics)
  - 9.2.1 Screening and the conjunction data message
  - 9.2.2 Collision probability and thresholds
- 9.3 What a spacecraft must provide
  - 9.3.1 Manoeuvre capability and response time
  - 9.3.2 Orbit knowledge and ephemeris sharing
  - 9.3.3 Trackability and identification
- 9.4 Coordination between operators
  - 9.4.1 Who moves: rules of the road, and their absence
  - 9.4.2 Screening services (TraCSS, Space-Track) and registration
- 9.5 Small debris and shielding
- 9.6 EOSAT-1's collision-avoidance capability

**Worked examples.**
- WE 9.1 *Pc of a sample conjunction.* Inputs: miss distance and covariance [A, from O3's
  example], hard-body radius 0.5 m (X-2). Method: 2-D Pc (Orrery `conjunction.pc_circle_2d`).
  Check: small-HBR limit Pc ≈ πR²·f(0).
- WE 9.2 *CAM capability.* Inputs: prop.yaml CAM allocation 0.6 m/s for 6 events, thrust
  0.33 N, mass 12.4 kg; contact gaps from `pass_gap_analysis.py` (median 33 min, max 79 min,
  orbit.yaml comment). Method: along-track displacement after time Δt for a small Δv
  (Δs ≈ 3Δv·Δt). Result: displacement achievable within 2 days; verification of ESSBSTU007
  5.3.3.3 h.
- WE 9.3 *Untracked-debris exposure.* Inputs: 1 cm flux [E, from a stated source to be
  fixed with O3], X-1 area, H1/H3 exposure times. Result: impact probability with and without
  disposal.

**Figures.**
- Fig 9.1 Encounter-plane geometry and Pc vs miss distance (`fig_l2_9_1_pc.py`).
- Fig 9.2 Along-track displacement vs Δv and lead time for EOSAT-1 (`fig_l2_9_2_cam.py`).
- Fig 9.3 Operator obligations in a conjunction, swimlane (diagram; NASACAHB2026, TraCSSFAQ).

**Analysis scripts.** `09_collision.py`.

**Problems.**
1. Compute the along-track miss created by 0.1 m/s applied one day before TCA.
2. Show why a maneuverable spacecraft that shares no ephemeris shifts burden to others.
3. Run the `prop_burn_eclipse_power` scenario and document the CAM decision.
4. What accuracy does EOSAT-1's GPS orbit need to meet ESSBSTU007's 100 m?
5. Explain dilution of probability and why a low Pc can hide high uncertainty.
6. Estimate how many CAMs per year EOSAT-1 would face at a 10⁻⁴ threshold, given a stated
   conjunction rate.
7. The `debris_impact_hermes3` scenario: what in the design would have changed the outcome?

**Sources.** NASACAHB2026, TraCSSFAQ, ESSBSTU007, IADC2025, UNLTS2019, ISEDSMSE00926,
Braun2016 (further reading), Krag2017 (further reading), O1, O3.
**Estimated words.** 7 000.

---

## Part IV — Capacity and footprint

### Chapter 10 — Orbital capacity and the space environmental footprint

**Learning outcomes.**
1. Define orbital (environmental) capacity and explain how it is derived from an evolutionary
   model and a sustainability threshold.
2. Compute a mission's footprint with the area-time product and a simplified environmental
   index, and compare disposal options.
3. Interpret ESA's environment health index and its threshold.
4. Explain how constellations, altitude and disposal reliability scale a footprint.
5. Critique footprint metrics: what they include, what they leave out, and how they can be
   gamed.

**Outline.**
- 10.1 From risk per mission to a limit for everyone
  - 10.1.1 Capacity as a budget
  - 10.1.2 Thresholds and reference missions
- 10.2 Footprint metrics
  - 10.2.1 Area-time product
  - 10.2.2 Fragmentation probability × consequence × time: an environmental index
  - 10.2.3 The ESA health index
- 10.3 Scaling: altitude, number, reliability
- 10.4 Using footprints in design trades
- 10.5 Limits of the metrics
- 10.6 EOSAT-1's footprint

**Worked examples.**
- WE 10.1 *Area-time product.* Inputs: A = 0.07 m², active phase 2 yr, H1/H3. Result 0.487 →
  0.242 m²·yr (mean), 1.130 → 0.432 m²·yr (solar minimum); factor 2.0–2.6 (H6). Check: hand.
- WE 10.2 *Simplified index.* Inputs: shell density (Ch 2), X-6 disposal probability, X-1
  area. Method: T3. Result: index with and without disposal; effect of P_disposal 0.90 vs 0.99.
- WE 10.3 *Constellation scaling.* Inputs: 100 EOSAT-1 copies at 513 km [A]. Method: T3.
  Result: fraction of a capacity share.

**Figures.**
- Fig 10.1 Index against altitude and disposal probability (line plot; `fig_l2_10_1_index.py`).
- Fig 10.2 Footprint of EOSAT-1 for four end-of-life options (bar; `fig_l2_10_2_footprint.py`).

**Analysis scripts.** `10_footprint.py`; T3.

**Problems.**
1. Compute the area-time product for EOSAT-1 if it tumbles after passivation (X-1, S1d).
2. Show how a 0.90 vs 0.99 disposal probability changes the expected footprint of 1 000
   spacecraft.
3. Why does the same mission at 800 km have a far larger footprint than at 500 km?
4. Design an index that cannot be improved by splitting one satellite into two.
5. Explain what "health index 4" means and what it does not.
6. Discuss Brown2021's implication for capacity estimates made today.

**Sources.** ESAHealthIndex2025, ESASER2026, SSR2021, Letizia2019 (further reading),
DAmbrosio2023 (further reading), Rockstrom2009 (further reading), Brown2021, O3.
**Estimated words.** 6 500.

---

### Chapter 11 — Dark and quiet skies

**Learning outcomes.**
1. Explain how satellites affect optical and radio astronomy and the non-scientific night sky.
2. Compute a satellite's apparent magnitude from its geometry, reflectance and viewing
   geometry, and compare it with the recommended limit.
3. Identify radio-astronomy protection measures and the ITU recommendations behind them.
4. State the operator recommendations of the Dark and Quiet Skies process and ESA's
   verification approach.
5. Assess EOSAT-1's brightness and its S-band and UHF emissions over radio-quiet zones.

**Outline.**
- 11.1 The sky as a shared resource
- 11.2 Brightness
  - 11.2.1 Reflection models: diffuse, specular, phase functions
  - 11.2.2 Apparent magnitude and the 7th-magnitude recommendation
  - 11.2.3 Mitigation: altitude, attitude, coatings, visors
- 11.3 Radio quiet
  - 11.3.1 Sidelobes, main-beam illumination and radio-quiet zones
  - 11.3.2 Protection thresholds
- 11.4 Recommendations and requirements
  - 11.4.1 The Dark and Quiet Skies reports
  - 11.4.2 ESA's requirement and its verification
- 11.5 EOSAT-1's sky footprint

**Worked examples.**
- WE 11.1 *Brightness limit at 513 km.* 7.0 + 2.5 log₁₀(513/550) = 6.92 Vmag by the formula;
  with the 7 Vmag floor of DQSCRP17 and ESSB-ST-U-007 5.6 the governing limit is 7.0 Vmag
  (NUMBERS.md N-4).
- WE 11.2 *EOSAT-1's magnitude.* Inputs: geometry.yaml faces and wings; tcs.yaml α; X-8
  specular fraction; observer at a stated observatory. Method: T4. Result: magnitude vs phase
  angle; fraction of samples brighter than 7.0.
- WE 11.3 *Radio emissions.* Inputs: ttc.yaml S-band and UHF frequencies and powers. Method:
  check against the protection-threshold approach of ESADQS2026 (ITU-R values to be fetched).

**Figures.**
- Fig 11.1 Magnitude vs altitude for a diffuse 6U and a large constellation satellite with the
  recommendation curve (`fig_l2_11_1_mag_alt.py`; T4).
- Fig 11.2 EOSAT-1 magnitude over one night's passes (`fig_l2_11_2_passes.py`; T4 + sim geometry).

**Analysis scripts.** `11_brightness.py`; T4.

**Problems.**
1. Derive the apparent magnitude of a diffuse sphere at a given range and phase angle.
2. Why does the recommendation relax with altitude in the formula, and why does the
   impact on astronomy still grow with altitude?
3. Which EOSAT-1 face dominates its brightness, and how could a coating change it?
4. Identify the radio-quiet zones EOSAT-1 overflies with its S-band on.
5. Write the information-distribution statement ESA's 5.6.d asks for.

**Sources.** DQS2022, DQSCRP17, DQS2-2022, ESADQS2026, ESSBSTU007.
**Estimated words.** 6 000.

---

### Chapter 12 — Launch and life-cycle environmental impacts

**Learning outcomes.**
1. Apply the four phases of life-cycle assessment (goal and scope, inventory, impact
   assessment, interpretation) to a space mission following the ESA LCA handbook.
2. Choose a functional unit, system boundary and allocation rule for a rideshare small
   satellite and justify them.
3. Explain the atmospheric effects of launch emissions (black carbon, alumina, water) and of
   re-entry (metals, NOx) and the current uncertainty.
4. Produce a screening LCA of EOSAT-1 with open data and interpret it honestly.
5. Identify design levers that reduce life-cycle impacts and their trade-offs.

**Outline.**
- 12.1 Why the ground and the atmosphere matter too
- 12.2 Life-cycle assessment for space
  - 12.2.1 Goal, scope, functional unit and boundary
  - 12.2.2 Inventory: what is counted and with what data
  - 12.2.3 Impact categories and the EF method
  - 12.2.4 Interpretation, uncertainty and greenwashing
- 12.3 Launch emissions in the atmosphere
- 12.4 Re-entry deposition
- 12.5 The ground segment
- 12.6 Design levers
- 12.7 EOSAT-1's screening LCA

**Worked examples.**
- WE 12.1 *Scope and functional unit.* Inputs: X-9 allocation; 2-yr imaging mission. Result:
  scope statement.
- WE 12.2 *Launch share.* Inputs: Barker2024 open emission inventory for one vehicle [to be
  chosen with V2]; EOSAT-1 12.4 kg + dispenser share [A]. Method: T5 mass allocation. Check:
  allocation by mass vs by volume.
- WE 12.3 *Ground segment energy.* Inputs: five stations (orbit.yaml), passes per day
  (pass_gap_analysis 103 passes in 48 h), assumed station power [A]. Method: energy × grid
  factor. Comparison with Zabeo2025's ground-terminal case (qualitative).

**Figures.**
- Fig 12.1 LCA phases and boundary for EOSAT-1 (diagram).
- Fig 12.2 Screening results by life-cycle phase with ranges (bar; T5).

**Analysis scripts.** `12_lca_screen.py`; T5.

**Problems.**
1. Choose and defend a functional unit for an Earth-observation mission.
2. Compare mass and volume allocation for a 6U on a rideshare.
3. Explain why re-entry of demisable spacecraft adds to atmospheric loading (Ferreira2024).
4. Identify which data in your inventory are least certain and how you would show it.
5. Rewrite a greenwashed sustainability claim as a verifiable requirement.
6. Discuss LMP-103S vs hydrazine in an LCA (handling, toxicity categories) without numbers you
   cannot source.

**Sources.** ESALCAHB, Affentranger2025, Zabeo2025, Gainska2026, DeOliveira2026, Ryan2022,
Barker2024, Murphy2023, Ferreira2024, RossSheaffer2014.
**Estimated words.** 7 000.

---

## Part V — Governance, rating and the whole case

### Chapter 13 — Responsible space and governance

**Learning outcomes.**
1. Explain how treaty obligations (registration, responsibility, due regard) reach an
   engineering team through national licences.
2. Compare national approaches to debris licensing (Canada, the United States, ESA as an
   agency) and the direction of change.
3. Describe voluntary and community instruments (Zero Debris Charter, UN LTS guidelines) and
   their effect.
4. Discuss equity, new actors and access as sustainability questions.
5. Draft the sustainability commitments a university mission should make and publish.

**Outline.**
- 13.1 From treaty to licence condition (pointer to L1 for the law)
- 13.2 National rules compared
- 13.3 Agencies as rule-makers: ESA's policy and board
- 13.4 Voluntary instruments
  - 13.4.1 The Zero Debris Charter
  - 13.4.2 The UN LTS guidelines in practice
- 13.5 Equity, new actors and access
- 13.6 Responsibility for a university mission

**Worked examples.**
- WE 13.1 *Canadian obligations at end of life for EOSAT-1.* Inputs: ISEDSMSE00926 D4, D5,
  D10, D11; O1 Table 19.2. Result: obligations timeline.
- WE 13.2 *EOSAT-1's published commitments.* Inputs: Chapters 4–12 results. Result: one-page
  statement.

**Figures.**
- Fig 13.1 How a treaty article becomes a design requirement (flow diagram).
- Fig 13.2 National disposal limits over time (`fig_l2_13_2_limits.py`; dates from sources).

**Analysis scripts.** None.

**Problems.**
1. Trace Registration Convention Art. IV(3) to an EOSAT-1 operations step.
2. Compare FCC and ISED five-year rules: start of clock, applicability, probability.
3. Argue for or against binding the Zero Debris Charter's targets into licences.
4. A new spacefaring nation asks why it should accept limits set by early actors: respond.
5. Draft the SSA registration paragraph for EOSAT-1 (ISED D4–D5).

**Sources.** RegConv1975, UNLTS2019, UNSDMG2010, ISEDSMSE00926, FCC2274, ESAIPOL2023,
ZeroDebrisCharter2024, ESAZeroDebris2023, Letizia2025SDC9, O1.
**Estimated words.** 6 000.

---

### Chapter 14 — Rating and reporting sustainability

**Learning outcomes.**
1. Describe the Space Sustainability Rating's modules, weights, verifiability factors and
   tiers.
2. Perform an explicitly unofficial self-assessment of a mission against the published
   framework.
3. Explain how verifiability changes a score and what evidence raises it.
4. Compare the rating with ESA's mission-level index and with regulatory compliance.
5. Write a sustainability report a reviewer could audit.

**Outline.**
- 14.1 Why rate
- 14.2 The SSR framework
  - 14.2.1 Mission Index
  - 14.2.2 Detectability, identification and tracking
  - 14.2.3 Collision avoidance and data sharing
  - 14.2.4 Standards and external services
  - 14.2.5 Verifiability and tiers
- 14.3 Ratings, indices and compliance compared
- 14.4 Writing a sustainability report
- 14.5 EOSAT-1's self-assessment

**Worked examples.**
- WE 14.1 *EOSAT-1 SSR self-assessment.* Inputs: SSR2021 weights (50/15/15/15/5) and factors
  (0.5/0.6/0.8/1.0); EOSAT-1 answers from Chapters 6–11 (X-7 no retroreflector). Method: T3.
  Result: module scores and a tier, labelled unofficial. Check: recompute by hand.
- WE 14.2 *Raising verifiability.* Inputs: same; change evidence level. Result: score change.

**Figures.**
- Fig 14.1 SSR modules and weights (`fig_l2_14_1_ssr.py`; SSR2021).
- Fig 14.2 EOSAT-1 module scores at two verifiability levels (`14_ssr_self_assessment.py`).

**Analysis scripts.** `14_ssr_self_assessment.py`; T3.

**Problems.**
1. Which single change to EOSAT-1 would raise its Mission Index most?
2. What evidence moves a data-sharing answer from 0.6 to 0.8?
3. Can a mission be compliant with every regulation and still rate poorly? Construct one.
4. Design a rating module for dark and quiet skies.
5. Critique the weights: who chose them and what values do they encode?

**Sources.** SSR2021, SSR2025 (further reading), ESAHealthIndex2025, ESSBSTU007, IADC2025.
**Estimated words.** 5 500.

---

### Chapter 15 — EOSAT-1's sustainability case, end to end

**Learning outcomes.**
1. Assemble a complete sustainability case for a small mission: requirements, design
   features, analyses, verification evidence, operations and reporting.
2. Trace each sustainability requirement from source to design to card to report.
3. Run an end-of-life review with the sustainability data and decide whether to extend or
   dispose.
4. Identify the weakest elements of the case and propose design changes for a successor.

**Outline.**
- 15.1 The case as a document
- 15.2 Requirements to evidence: the trace
- 15.3 Operations: from NOM-014 to EOL-003
- 15.4 The end-of-life review revisited
- 15.5 What the next EOSAT should do differently
- 15.6 Closing the long tail

**Worked examples.**
- WE 15.1 *Trace table.* Inputs: Chapters 4–14 results; O1 cards. Result: full trace matrix.
- WE 15.2 *Extend or dispose?* Inputs: H4 reserve 38 m/s; a scenario with 41 m/s remaining
  and a request for one more year [A]; drag make-up H5. Method: recompute reserve, P_disposal
  and footprint for both options. Result: recommendation.

**Figures.**
- Fig 15.1 The sustainability case on one page (diagram).
- Fig 15.2 EOSAT-1's lifetime from launch to re-entry, both cases, with the obligations
  timeline (`fig_l2_15_2_timeline.py`; H1, H3, O1 Table 19.2).

**Analysis scripts.** Re-uses all; T1, T3.

**Problems.**
1. Write the sustainability case summary for EOSAT-1 in 500 words.
2. Repeat WE 15.2 with 36 m/s remaining.
3. Propose three design changes for EOSAT-2 and estimate their effect on H3 and H6.
4. Run an end-of-life review role-play with the cards of O1 Chapter 19.
5. Identify which numbers in the case would change if B were corrected (NUMBERS.md N-1).

**Sources.** All chapter sources; O1.
**Estimated words.** 5 500.

---

## Appendices

- **A — EOSAT-1 sustainability data sheet.** Every configuration value and extension used in
  the book, with file and key. (≈1 500 words; table generated by a script from the YAML.)
- **B — Space debris mitigation plan for EOSAT-1.** Skeleton following the ESA template, filled
  with the book's results. (≈3 000 words.)
- **C — Tool reference and validation cases.** T1–T5: installation, inputs, the benchmark cases
  and their results. (≈3 000 words.)
- **D — Notation and constants.** (≈1 000 words.)
- **E — Glossary.** English with French equivalents, as O1 Appendix D. (≈1 500 words.)
- **F — Design-review findings register.** L2-DR-01 to L2-DR-13 with analysis, options, owner
  and severity; findings of other volumes that L2 uses. (Added in drafting.)

**Estimated total.** Chapters ≈ 98 500 words; appendices ≈ 10 000 words.

---

## Interfaces with other volumes

| Volume | L2 takes from it | L2 gives to it |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Orbit selection, lifetime first estimate (§7.3), debris rules table (§7.3.2), deorbit Δv (§7.5), EOSat-3U contrast case | Updated rule set (ESA 2023, ISED 2026), the probabilistic-lifetime method, design-for-demise checklist for the next edition |
| D2 *Space Systems Engineering* | Requirements engineering, review gates (MDR–ELR), verification methods, trade-study method | SDMP as a worked document set; sustainability requirements as a requirements class |
| D3 *Space Environment* | Atmosphere models, solar-cycle forecasts, debris and meteoroid models | Lifetime tool T1 (shared); the compliance use of the environment models |
| D4 *Product Assurance and Reliability* | Unit reliabilities and the reliability method for P_disposal (X-6) | The disposal chain as a reliability case; passivation as a safety requirement |
| S1 *Structures* | Materials data and joint design for early break-up | Demise criteria for materials (X-3 to X-5) |
| S2 *Thermal Control* | Surface optical properties (tcs.yaml) | Brightness constraint on coatings (Chapter 11) |
| S3 *Power Systems* | Battery chemistry, disconnect options, discharge behaviour | Passivation requirements for batteries; safe-level argument |
| S4 *Attitude Determination and Control* | Attitude after loss of control; wheel data | Wheel passivation and demise; attitude needs during disposal burns |
| S5 *Orbit Determination, Control and Propulsion* | Δv budget, blowdown model, burn planning | Disposal-sizing method and T1 (shared); passivation of propellant and pressurant |
| S6 *On-board Computers and FPGAs* | Autonomy and memory that could undo passivation | Requirement that autonomy can be disabled verifiably |
| S7 *Flight Software* | Event-action and schedule services | Passivation sequence requirements on software |
| S8 *Spacecraft Communications* | Frequencies, powers, antenna patterns (ttc.yaml) | Radio-quiet-zone and cessation-of-emissions requirements |
| P1 *Optical Payloads* | Imager optics mass and material (X-4) | Demise of optics; brightness of payload apertures |
| P2 *RF Payloads* | Sidelobe and main-beam behaviour of active RF payloads | Radio-astronomy protection requirements |
| V1 *Assembly, Integration and Test* | Test evidence for passivation devices and deployables | Verification items from the SDMP |
| V2 *Launch Interfaces and Procurement* | Launcher choice, dispenser, upper-stage disposal | LCA allocation method (X-9); launch-segment debris rules |
| O1 *Spacecraft Mission Operations* | End-of-life cards NOM-014, EOL-001 to EOL-003; the operations view of disposal | Design rationale behind those cards; the sustainability case the operations team executes |
| O2 *Signals from Orbit* | RF chain and emissions | Cessation-of-emissions and radio-quiet requirements |
| O3 *Space Situational Awareness Analysis* | Population, conjunction mathematics, drag, re-entry prediction, casualty method, Orrery | Compliance framing of those analyses; footprint and rating chapters; one EOSAT-1 hard-body radius (X-2) |
| L1 *Space Law, Licensing and Export* | Treaty law, licensing procedure, liability | The technical content of debris and sustainability licence conditions |

---

## Open questions for the author (at most 8)

1. **Drag area and B.** geometry.yaml's ram-facing bus face is 0.0827 m² (wings add up to
   0.286 m²), larger than the 0.07 m² behind B = 77.9 kg/m², and aocs.yaml says 0.06 m².
   Should L2 keep B = 77.9 kg/m² (conservative for disposal, optimistic for drag make-up) and
   teach the discrepancy, or should the configuration be corrected first? (NUMBERS.md N-1.)
2. **Lifetime tool ownership.** Should `tools/lifetime/` (T1) be a new C2O package owned by
   L2 and shared with S5 and D3, or should L2 call Orrery's `drag` and `lifetime` modules? And
   which decayed CubeSat should be the public benchmark?
3. **Regulatory frame.** Keep ISED (Canada) as the governing licence for EOSAT-1, as O1 does,
   with FCC and ESA as comparators? How far into law should Chapter 13 go before handing to L1?
4. **Extensions X-3 to X-5.** Accept the assumed tank, optics and flywheel values, or name a
   real 1U ADN propulsion module and wheel whose public datasheets give the materials?
5. **LCA data.** No open life-cycle inventory database exists for space hardware. Is a
   screening LCA with open emission factors only (Barker2024 and literature) acceptable, and
   may the ESA LCA handbook (available on request) be cited as open?
6. **Night sky beyond astronomy.** Should Chapter 11 include cultural and Indigenous
   relationships with the night sky? If so, it needs community-authored sources and possibly
   a contributor; the plan currently leaves it out.
7. **SSR self-assessment.** The rating is awarded by its operator; may the book publish an
   unofficial EOSAT-1 score built from the 2021 framework, clearly labelled, or only describe
   the method?
8. **Orrery API.** Orrery is not checked out on this machine; the module names in TOOLS.md
   come from O3's text. Confirm they are stable enough to cite in L2.
