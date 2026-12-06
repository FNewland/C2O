# S5 — Orbit Determination, Orbit Control and Propulsion: chapter plan

> **Iodine baseline (2026-12-04).** EOSAT-1's propulsion is now an NPT30-I2-class iodine gridded-ion thruster; the chapters were revised on that date (see CHANGES.md). Where this plan describes EOSAT-1's monopropellant module, read it as the former baseline that Chapters 9–16 keep as a worked example. Open question 3 (re-anchoring the generic LMP-103S thruster on the ECAPS 1 N unit) has lapsed.

Plan dated 2026-12-01; updated in the editorial review of 2026-12-03 to match the chapters as written (see "As written" below, which takes precedence over the per-chapter plans where they differ). Source keys refer to `SOURCES.md`, numbers H1–H6 to `NUMBERS.md`, extensions
X1–X7 to `EOSAT1_EXTENSIONS.md`, tools to `TOOLS.md`.

## Purpose and audience

S5 is the open textbook for the engineer who owns a small spacecraft's orbit: who designs it, determines
where the spacecraft is, plans and sizes every manoeuvre, chooses and verifies the propulsion system and
plans the disposal. Readers are final-year undergraduates, graduate students and early-career engineers
who know D1's orbit chapter (Keplerian elements, Hohmann transfer, first-order lifetime) and its
propulsion section (rocket equation, technology families). S5 takes them from those first estimates to the
methods used in a flight dynamics team and a propulsion design review: perturbation theory and numerical
propagation, estimation, manoeuvre targeting, Δv budgets with margins, collision-avoidance design,
propulsion system design and test, and compliance with the disposal rules.

EOSAT-1 carries the book: 513 km mean altitude, 97.39° SSO, LTAN about 10:00, 12.0 kg dry and 12.40 kg wet,
a zenith GPS receiver and a 1U LMP-103S blowdown module with one 0.33 N thruster, 0.400 kg of propellant,
66.9 m/s of capability against 64.1 m/s required (H2, H5). Every worked example uses the frozen
configuration; where a value is missing, an extension is defined once. The simulator's flight dynamics
(SGP4, TLE re-fit after burns, GPS model, propulsion model, manoeuvre planner) is the running tool, and four
new C2O tools (orbitdyn, odkit, deltav, lifetime) cover what the simulator does not.

Operations of manoeuvres and conjunctions (who decides, ops cards NOM-004/013/014) stay in O1; catalogue
OD, population-level collision risk and re-entry risk stay in O3. S5 is the engineering between them.

**Length.** As written (wc, 3 December 2026): 16 chapters about 98 000 words, six appendices A–F about 9 750, front matter 1 850 and back matter 1 550: about 111 000 words. Planned: 16 chapters, five appendices, about 120 000 words.

**Parts.**
Part I — Orbits and their perturbations (Ch 1–5).
Part II — Knowing where the spacecraft is (Ch 6–8).
Part III — Moving the spacecraft (Ch 9–11).
Part IV — Propulsion (Ch 12–14).
Part V — End of life, verification and safety (Ch 15–16).
Appendices A–F (F, the design-review findings register, added during drafting).

Each chapter: opening paragraph, learning outcomes, sections, at least one EOSAT-1 worked example with
inputs/method/result/check, verification note (how the result would be verified: analysis, test,
inspection, review), summary, problems, references.


## As written (editorial review, 3 December 2026)

| Chapter | File | Words | Figures | Tables | Worked examples | Problems |
|---|---|---|---|---|---|---|
| Front matter | `00_front_matter.md` | 1 840 | – | – | – | – |
| 1 The orbit engineer's job and the EOSAT-1 baseline | `01_orbit_engineers_job.md` | 6 270 | 2 | 3 | 2 | 8 |
| 2 Two-body motion, reference frames and time | `02_two_body_frames_time.md` | 5 600 | 3 | 2 | 2 | 8 |
| 3 Perturbations | `03_perturbations.md` | 6 100 | 3 | 3 | 3 | 8 |
| 4 Orbit design for Earth observation | `04_orbit_design_eo.md` | 6 900 | 5 | 4 | 6 | 8 |
| 5 Atmospheric drag, solar activity and orbital lifetime | `05_drag_and_lifetime.md` | 6 350 | 4 | 3 | 3 | 8 |
| 6 Measurements for orbit determination | `06_od_measurements.md` | 5 800 | 2 | 2 | 2 | 8 |
| 7 Estimation: batch least squares and the Kalman filter | `07_estimation.md` | 6 500 | 4 | 3 | 5 | 10 |
| 8 Orbit products: TLEs, SGP4 and ephemeris exchange | `08_orbit_products.md` | 5 700 | 2 | 1 | 4 | 8 |
| 9 Manoeuvre design | `09_manoeuvre_design.md` | 7 250 | 3 | 5 | 4 | 9 |
| 10 Δv budgets and station-keeping | `10_dv_budgets_station_keeping.md` | 5 600 | 3 | 5 | 4 | 8 |
| 11 Conjunction assessment and collision-avoidance manoeuvres | `11_conjunction_assessment.md` | 6 050 | 4 | 4 | 4 | 9 |
| 12 Propulsion fundamentals | `12_propulsion_fundamentals.md` | 5 200 | 2 | 3 | 2 | 8 |
| 13 Chemical propulsion systems for small spacecraft | `13_chemical_propulsion_systems.md` | 7 400 | 3 | 4 | 5 | 9 |
| 14 Electric propulsion | `14_electric_propulsion.md` | 5 450 | 2 | 3 | 2 | 8 |
| 15 End of life: disposal rules, propulsive disposal and drag sails | `15_end_of_life_disposal.md` | 6 050 | 3 | 5 | 4 | 9 |
| 16 Propulsion verification, test and safety | `16_propulsion_verification_safety.md` | 6 000 | 2 | 3 | 5 | 7 |
| Appendix A Constants, conventions and notation | `91_appendix_a_constants.md` | 1 200 | – | 3 | – | – |
| Appendix B Derivations | `92_appendix_b_derivations.md` | 1 750 | – | – | – | – |
| Appendix C Tool validation cases | `93_appendix_c_tool_validation.md` | 1 500 | – | 5 | – | – |
| Appendix D EOSAT-1 flight dynamics and propulsion data sheet | `94_appendix_d_datasheet.md` | 1 800 | – | 7 | – | – |
| Appendix E Glossary | `95_appendix_e_glossary.md` | 1 350 | – | – | – | – |
| Appendix F Design-review findings register | `96_appendix_f_findings_register.md` | 2 200 | – | 3 | – | – |
| Back matter (About, Licence, AI acknowledgement, Colophon) | `99_back_matter.md` | 1 550 | – | – | – | – |

**Deviations from the per-chapter plans below** (detail in `CHANGES.md` and `analysis/CHANGES_chNN.md`):

- Analysis scripts are named `analysis/chNN_<topic>.py` (not `NN_<topic>.py`); shared libraries `ch02_astro.py`, `ch03_forces.py`, `ch07_odlib.py` and `ch09_common.py` stand in for the proposed tools `orbitdyn`, `odkit` and `deltav`, none of which exists yet; lifetime uses the MIT `spacecdf-common` disposal model and local pymsis. The editor's independent checks are in `analysis/review_independent_checks.py`.
- Figures as written: Ch 2 osculating elements is Figure 2.1 and the frames diagram Figure 2.2 (renumbered in order of first reference); Ch 3 RSW/Gauss schematic 3.1, node and inclination drift 3.2 (node and perigee drift replaced, perigee being ill-defined at e ≈ 0.001), magnitude ladder 3.3; Ch 4 adds Figure 4.5 (eccentricity vector), with β-angle 4.2 and LTAN drift 4.3; Ch 5 projected area 5.2 and decay curves 5.3; Ch 6 PN-code schematic omitted and PDOP from an idealised Walker constellation; Ch 13 trade figure replaced by Table 13.4 and a thrust-offset momentum figure (13.3); Ch 15 adds the rule timeline (15.3).
- Worked examples added beyond the plan: Ch 4 (third-body inclination drift, frozen eccentricity, coverage), Ch 7 (station count, burn calibration), Ch 8 (B* and drag, OEM with covariance), Ch 10 (unusable-propellant floor, ground-track deadband, propellant in mission order), Ch 11 (commitment point), Ch 13 (adiabatic blowdown, MEOP against temperature, thrust-offset momentum), Ch 15 (partial disposal and success probability, CanX-7 reproduction), Ch 16 (leak allowances, inhibit probability, leak detection time). Ch 12 example (b) runs the ECAPS datasheet backwards for c* because no open source gives LMP-103S chamber conditions.
- Ch 14 computes the electric disposal as a spiral to a circular 442.7–442.8 km orbit with the same residual lifetime as the 513 × 390 km ellipse (39.1 m/s), since a low-thrust system cannot lower only the perigee.
- Appendix F (findings register, S5-DR-01 to S5-DR-14) added; Appendix C reports what the stand-in scripts achieve against each proposed tool's benchmarks.
- Extensions: X1–X7 as planned, X3 backed by analysis, X6 filled from ECSS-E-ST-32-02C Rev.2 and its inhibit mapping superseded (S5-DR-14), X8 (tank diaphragm) added (`EOSAT1_EXTENSIONS.md`).

**Status of the open questions below:** Q1 (drag area) open, now finding S5-DR-04, with S5-DR-01 and S5-DR-06 on the same drag model; Q2 (tools) open, no tool built, Orrery not on disk so Pc was computed by the volume's own script; Q3 (thruster identity) kept generic per X4; Q4 (MEOP) answered by analysis as neither 22 nor 24 bar but the hot-case pressure, 24.76 bar at 50 °C, pending S2 (S5-DR-11); Q5 (ranging) range-only per X2, still to agree with S8 and O2; Q6 (drag sail) the X7 what-if is used; Q7 (OD requirement) X3 accepted and backed by the Ch 7–8 analysis, failing with the geometric B; Q8 (electric propulsion) kept as a full chapter.

---

## Chapter 1 — The orbit engineer's job and the EOSAT-1 baseline

**Learning outcomes.** The reader can (1) list the products of orbit determination, orbit control and
propulsion engineering through ECSS phases A–F and name the reviews that consume them; (2) extract the
EOSAT-1 orbit and propulsion baseline from the configuration files and explain each value; (3) state the
altitude, frame and time conventions used in the book and convert between mean geodetic altitude and
semi-major axis; (4) explain how the volume divides work with D1, O1 and O3.

**Sections.**
- 1.1 What the discipline delivers
  - 1.1.1 From mission requirement to orbit requirement
  - 1.1.2 Flight dynamics products in operations (handover to O1)
  - 1.1.3 Propulsion as a subsystem and as a hazard
- 1.2 The work through the lifecycle
  - 1.2.1 Phase A–B: orbit selection, Δv first estimate, propulsion trade
  - 1.2.2 Phase C–D: detailed budgets, OD design, propulsion qualification
  - 1.2.3 Phase E–F: routine flight dynamics, conjunctions, disposal
- 1.3 EOSAT-1's orbit and propulsion baseline
  - 1.3.1 The TLE as truth and what it implies (ruling of 2026-08)
  - 1.3.2 The propulsion module and its budget
  - 1.3.3 What the simulator models and what it leaves out
- 1.4 Conventions
  - 1.4.1 Altitude: geodetic, above the equatorial radius, and r = R_E + h
  - 1.4.2 Frames and time systems used in the book (detail in Ch 2)
  - 1.4.3 Units, constants (Appendix A) and ECSS/NASA terms
- 1.5 How to use the book with the tools

**Worked examples.** (a) Read `orbit.yaml` tle_line2: n = 15.24 rev/day → a = 6871.9 km, T = 94.49 min
(H1a, H1b), and contrast with the 513 km mean geodetic altitude (NUMBERS "altitude convention").
(b) Read `prop.yaml`: m_dry 12.0 kg, m_p 0.400 kg, Isp 220/196 s → capability bounds 63.0–70.7 m/s and
mean 66.9 m/s (H2a).

**Figures.** 1.1 Lifecycle map of orbit/propulsion products against ECSS reviews (schematic,
`fig_s5_01_1_lifecycle.py`, data: table in script). 1.2 EOSAT-1 orbit at a glance: ground track for one day
with the five stations (`fig_s5_01_2_groundtrack.py`, data: `orbit.yaml` via `smo_common` propagator).

**Analysis scripts.** `analysis/00_baseline_check.py` (exists).

**Problems (6).** Convert a TLE to a and T; explain the 19 km difference between a − R_E and mean altitude;
list the configuration values a burn depends on; classify five mission requirements as orbit or propulsion
requirements; draw the data flow from GPS to a burn command; identify which volume answers five given
questions.

**Sources.** ECSS-E-35, NASA-CA-HB, KELSO-GP, SGP4-PY, ESA-SER-2025.
**Estimated words.** 4 500.

---

## Chapter 2 — Two-body motion, reference frames and time

**Learning outcomes.** (1) Convert between Cartesian state and classical/equinoctial elements, including
near-circular and near-polar singularities; (2) define TEME, GCRF and ITRF and transform a state between
them; (3) convert between UTC, TAI, GPS time, TT and UT1 and state which each system uses; (4) distinguish
osculating from mean elements and explain why a TLE cannot be compared directly with a GPS fix.

**Sections.**
- 2.1 The two-body problem revisited (brief; D1 Ch 7 and [WEBER-OM] for the refresher)
  - 2.1.1 Integrals of motion and the vis-viva equation
  - 2.1.2 Kepler's equation and its solution
- 2.2 Element sets
  - 2.2.1 Classical elements and their singularities
  - 2.2.2 Equinoctial and other non-singular sets for near-circular orbits
  - 2.2.3 Mean and osculating elements
- 2.3 Reference frames
  - 2.3.1 Inertial: GCRF and the TEME frame of SGP4
  - 2.3.2 Earth-fixed: ITRF, WGS 84, geodetic coordinates
  - 2.3.3 Local orbital frames: RSW/RIC and LVLH (link to S4)
- 2.4 Time
  - 2.4.1 UTC, TAI, GPS time, TT, UT1, and leap seconds
  - 2.4.2 Time tags on board: GPS-disciplined OBC clock and CUC (link to S6/S7)
- 2.5 Numerical propagation of the two-body problem as a test case

**Worked examples.** (a) EOSAT-1 state at T-0 (`orbit.yaml` t0_epoch 2026-08-20T12:00:00Z) from SGP4 in
TEME, converted to ITRF and geodetic latitude/longitude/altitude, compared with `smo_common`'s
`_eci_to_lla` (which uses a spherical 6371 km Earth; the example shows the difference). (b) Osculating
semi-major axis of EOSAT-1 over one orbit against the TLE mean value (6868.9 km Brouwer, 6871.9 km Kepler).

**Figures.** 2.1 Frames diagram (`fig_s5_02_1_frames.py`, schematic). 2.2 Osculating a, e over one orbit
from SGP4 (`fig_s5_02_2_osculating.py`, data: `orbit.yaml` TLE). 2.3 Time-scale offsets 1972–2026
(`fig_s5_02_3_timescales.py`, data: leap-second table, public IERS bulletin values typed into the script).

**Analysis scripts.** `analysis/02_frames_time.py`, `analysis/02_osculating_vs_mean.py`.

**Problems (8).** Element conversions with stated numbers; singular cases (e = 0, i = 90°); TEME→ITRF by
hand at a given GMST; GPS time to UTC on a given date; explain why the sim's spherical (6371 km) LLA differs from
WGS 84 by up to about 14 km in altitude; propagate two-body with an RK4 step and check energy drift; compare a
GPS fix with a TLE position and explain the residual; derive vis-viva from energy.

**Sources.** GMAT-MATH, VALLADO-2006, WEBER-OM, GPS-SPS-PS (GPS time), SGP4-PY.
**Estimated words.** 6 500.

---

## Chapter 3 — Perturbations

**Learning outcomes.** (1) Derive the secular J₂ rates of node, perigee and mean anomaly; (2) write the
Gauss variational equations and use them to find element rates under any perturbing acceleration;
(3) estimate the magnitudes of geopotential, drag, SRP, Sun and Moon accelerations for a given orbit and
spacecraft; (4) choose a force model for a stated accuracy and justify it.

**Sections.**
- 3.1 The perturbed two-body problem
  - 3.1.1 Cowell, Encke and variation of parameters
  - 3.1.2 Gauss variational equations in the RSW frame
- 3.2 Geopotential
  - 3.2.1 Spherical harmonics and the zonal terms J₂, J₃, J₄
  - 3.2.2 Secular, long-period and short-period effects
  - 3.2.3 Tesseral terms and resonance (brief)
- 3.3 Atmospheric drag (density detail in Ch 5)
  - 3.3.1 Drag acceleration, ballistic coefficient, co-rotating atmosphere
  - 3.3.2 Effect on a, e and the along-track position
- 3.4 Solar radiation pressure
  - 3.4.1 Flat-plate and cannonball models, shadow functions
  - 3.4.2 Eccentricity forcing in Sun-synchronous orbits
- 3.5 Third-body perturbations from the Sun and Moon
- 3.6 The magnitude ladder for EOSAT-1 and choosing a force model

**Worked examples.** (a) EOSAT-1 J₂ node rate: n from TLE, i = 97.39°, e = 0.00012 → 0.987 °/day with
Kepler a; SGP4 60-day measured 0.98554 °/day (H1d); the difference explained by J₄ and Brouwer a.
(b) Acceleration ladder at 513 km: J₂ ≈ 1e-2 m/s², drag (ρ = 6.45e-13, B = 77.9 kg/m², H3a) 2.4e-7 m/s²,
SRP (A = 0.34 m², C_R = 1.5 from `aocs.yaml`, m = 12.4 kg) ≈ 1.9e-7 m/s², Sun and Moon of order 1e-6 m/s²
(computed by `analysis/03_magnitude_ladder.py`).

**Figures.** 3.1 Acceleration magnitude against altitude for EOSAT-1's area-to-mass ratio, 300–1500 km
(`fig_s5_03_1_ladder.py`, data: tools/orbitdyn force models). 3.2 Node and perigee drift from tools/orbitdyn
over 30 days with J₂ only, J₂–J₄, full model (`fig_s5_03_2_drifts.py`). 3.3 RSW frame and Gauss-equation
geometry (schematic).

**Analysis scripts.** `analysis/03_j2_rates.py`, `analysis/03_magnitude_ladder.py`,
`analysis/03_force_model_errors.py` (position error after 1 day for each omitted force).

**Problems (8).** Derive dΩ/dt from the Gauss equation; critical inclination; drag Δa per orbit; SRP versus
drag crossover altitude for EOSAT-1 and for a sail; frozen-eccentricity value for EOSAT-1 from J₂/J₃;
force-model selection for three accuracy requirements; Encke versus Cowell step count; sensitivity of
the node rate to a 1 km error in a.

**Sources.** GMAT-MATH, GMAT-SW, MSIS-2.0, ECSS-E-10-04, VALLADO-2006.
**Estimated words.** 7 000.

---

## Chapter 4 — Orbit design for Earth observation

**Learning outcomes.** (1) Size a Sun-synchronous orbit for a given altitude and compute the inclination
from mean elements; (2) relate LTAN to illumination, β-angle and eclipse, and compute LTAN drift from an
inclination error; (3) design a repeat-ground-track orbit and compute its ground-track spacing and
revisit; (4) choose a frozen eccentricity and explain why it matters to altitude-dependent payloads.

**Sections.**
- 4.1 Sun-synchronous orbits
  - 4.1.1 The condition and its mean-element form
  - 4.1.2 LTAN, β-angle and seasonal eclipse
  - 4.1.3 Inclination errors and LTAN drift
- 4.2 Repeat ground tracks
  - 4.2.1 The repeat condition with J₂
  - 4.2.2 Grid spacing, sub-cycles and revisit
  - 4.2.3 Case: Sentinel-2's 10-day, 143-orbit repeat ([S2-MISSION])
- 4.3 Frozen orbits and altitude profiles
- 4.4 Launch dispersion, injection errors and orbit acquisition
- 4.5 EOSAT-1's orbit choice
  - 4.5.1 Why 97.39°: the 2026-10-30 ruling and its derivation
  - 4.5.2 Coverage of the ocean-current target regions

**Worked examples.** (a) SSO inclination for EOSAT-1 by J₂ with Kepler a: 97.378° (H1c), against the ruling
97.39° (SGP4, J₂+J₄, Brouwer a); LTAN drift over the 2-year mission: −0.15 min/yr (H1d) versus about 2 h/yr
for the retired 98.0° (orbit.yaml history). (b) Nearest repeat ground track to 15.24 rev/day (e.g. a
16-day cycle) and the altitude change and Δv to acquire it (tools/deltav). (c) β-angle range −31.2° to
−20.8° and eclipse 33.2–35.2 min reproduced from NUMBER_LOG with tools/orbitdyn.

**Figures.** 4.1 SSO inclination against altitude with EOSAT-1 and Sentinel-2 marked
(`fig_s5_04_1_sso.py`, analytic). 4.2 LTAN drift for inclination errors of ±0.01–0.6°
(`fig_s5_04_2_ltan_drift.py`). 4.3 β-angle over a year for LTAN 10:00 (`fig_s5_04_3_beta.py`, data:
`orbit.yaml`, tools/orbitdyn). 4.4 Repeat-ground-track solutions near EOSAT-1's altitude
(`fig_s5_04_4_rgt.py`).

**Analysis scripts.** `analysis/04_sso.py`, `analysis/04_rgt_search.py`, `analysis/04_beta_eclipse.py`.

**Problems (8).** SSO inclination at 400/600/800 km; LTAN drift from a launcher's ±0.1° dispersion; repeat
cycle search; Sentinel-2 check; frozen e for EOSAT-1; β-angle and eclipse-free season limit; Δv to correct
a 0.05° inclination error (and why EOSAT-1 cannot); revisit of a 20 km swath at 45° latitude.

**Sources.** S2-MISSION, GMAT-MATH, WEBER-OM.
**Estimated words.** 7 000.

---

## Chapter 5 — Atmospheric drag, solar activity and orbital lifetime

**Learning outcomes.** (1) Explain how solar EUV and geomagnetic activity drive thermospheric density and
use F10.7 and Ap in a density model; (2) compute natural lifetime by orbit-averaged integration and state
its uncertainty band; (3) estimate the ballistic coefficient of a spacecraft from its geometry and attitude
profile; (4) quantify how density uncertainty propagates into along-track prediction error.

**Sections.**
- 5.1 The thermosphere and its drivers (summary; full treatment in D3)
- 5.2 Density models: exponential, NRLMSIS 2.x, JB2008 (described, not used)
- 5.3 The ballistic coefficient
  - 5.3.1 Drag coefficient in free-molecular flow
  - 5.3.2 Projected area against attitude and array pointing
- 5.4 Orbit-averaged decay and lifetime
  - 5.4.1 Circular orbits
  - 5.4.2 Eccentric orbits after a perigee-lowering burn
- 5.5 Uncertainty: solar cycle, storms and the lifetime band
- 5.6 Drag and prediction error (link to Ch 7–8 and O3 Ch 9)

**Worked examples.** (a) EOSAT-1 natural lifetime from 513 km with B = 77.9 kg/m²: prop.yaml quotes 5.0 yr
(mean) and 14.2 yr (solar minimum); reproduced by tools/lifetime with the same density scaling, cross-checked
with NRLMSIS 2.1 at F10.7 = 140 (prop.yaml quotes 4.7 yr). (b) EOSAT-1 projected area from `geometry.yaml`
with the array tracking the Sun: 0.265 m² orbit mean, against 0.07 m² in the configuration (NUMBERS
consistency item 1; presented after the author's ruling, Q1). (c) Along-track error after 24 h from a 20 %
density error.

**Figures.** 5.1 Density against altitude for low/mean/high activity from NRLMSIS 2.1 and the exponential
model (`fig_s5_05_1_density.py`, data: pymsis runtime download or tabulated output committed with the
script). 5.2 EOSAT-1 decay curves for three solar scenarios (`fig_s5_05_2_decay.py`, tools/lifetime).
5.3 Projected area over one orbit (`fig_s5_05_3_area.py`, data: `geometry.yaml`, `eps.yaml` drive axis).
5.4 Lifetime band from Monte Carlo (`fig_s5_05_4_band.py`).

**Analysis scripts.** `analysis/05_lifetime.py`, `analysis/05_projected_area.py`,
`analysis/05_density_error_alongtrack.py`.

**Problems (8).** Scale-height lifetime estimate; lifetime for B doubled; effect of a storm (Ap 100 for 2 days)
on a; along-track error growth; C_D sensitivity; differential drag phasing time for two CubeSats
([FOSTER-2015]); feathering the array to extend lifetime; explain why NRLMSIS with sustained F10.7 = 70 is an
upper bound.

**Sources.** MSIS-2.0, MSIS-2.1, PYMSIS, ECSS-E-10-04, FOSTER-2015, SST-SOA-13, DAS.
**Estimated words.** 7 000.

---

## Chapter 6 — Measurements for orbit determination

**Learning outcomes.** (1) Write measurement models for GNSS PVT and pseudorange, two-way range,
range-rate and angles, with their partial derivatives; (2) build an error budget for each measurement;
(3) choose GNSS receiver, antenna and tracking configuration for a small satellite; (4) explain what TLEs
are and are not as a measurement.

**Sections.**
- 6.1 What OD needs from measurements: observability and geometry
- 6.2 GNSS on a small satellite
  - 6.2.1 Pseudorange, carrier phase and the navigation solution
  - 6.2.2 Errors: ephemeris and clock (URE), ionosphere above the satellite, multipath, receiver noise
  - 6.2.3 Receivers for CubeSats and their specifications ([SST-SOA-5] Table 5-10)
  - 6.2.4 Antenna placement, TTFF, high-dynamics settings, export-control limits (link to L1)
- 6.3 Radiometric tracking from the ground
  - 6.3.1 Ranging: tone, PN and their ambiguities ([DSN-214])
  - 6.3.2 Doppler and range-rate
  - 6.3.3 Station calibration and media corrections
- 6.4 Angles and optical tracking (brief)
- 6.5 TLEs and catalogue products as pseudo-measurements
- 6.6 EOSAT-1's measurement set
  - 6.6.1 The GPS receiver model in the simulator
  - 6.6.2 Range from the five stations

**Worked examples.** (a) EOSAT-1 GPS noise: σ = 5 m × PDOP = 9 m, 0.09 m/s (aocs_basic; X1); compare with
GPS SIS URE from [GPS-SPS-PS] and a 10 m-class receiver. (b) Tracking geometry: number of range passes per
day from the five stations (NUMBER_LOG: 51.5 passes/day) and the observability of the orbit from
high-latitude stations only (X2).

**Figures.** 6.1 GNSS geometry and PDOP over one orbit for a zenith antenna (`fig_s5_06_1_pdop.py`, data:
GPS almanac snapshot committed as open data with source line). 6.2 Range measurement timeline over 48 h
for the five stations (`fig_s5_06_2_tracking.py`, data: `orbit.yaml`, `smo_common` contact windows).
6.3 PN ranging code structure (schematic after [DSN-214], redrawn).

**Analysis scripts.** `analysis/06_gps_error_budget.py`, `analysis/06_tracking_geometry.py`.

**Problems (8).** Pseudorange linearisation; PDOP from four given satellites; range ambiguity for a given
clock; one-way versus two-way Doppler; ionospheric delay at S-band; receiver selection matrix from
Table 5-10; TTFF after a reboot and its effect on the clock; why a TLE is not a measurement.

**Sources.** GPS-SPS-PS, SST-SOA-5, DSN-214, CCSDS-TDM, KELSO-GP.
**Estimated words.** 7 000.

---

## Chapter 7 — Estimation: batch least squares and the Kalman filter

**Learning outcomes.** (1) Derive the weighted batch least-squares solution and its covariance;
(2) implement an EKF with process noise and explain SNC and DMC models; (3) test filter consistency with
residuals, NEES and NIS; (4) perform a covariance analysis to set tracking requirements; (5) choose between
on-board and ground OD for a mission.

**Sections.**
- 7.1 The estimation problem
  - 7.1.1 State, dynamics and the state-transition matrix
  - 7.1.2 Linearisation and the normal equations
- 7.2 Batch weighted least squares
  - 7.2.1 Solution, covariance and a priori information
  - 7.2.2 Estimating C_D, B and biases; consider parameters
- 7.3 Sequential estimation
  - 7.3.1 Kalman and extended Kalman filters
  - 7.3.2 Process noise: state noise compensation and dynamic model compensation
  - 7.3.3 Smoothing
- 7.4 Is the filter telling the truth? Residuals and consistency tests ([NAV-BP])
- 7.5 Covariance analysis and tracking requirements
- 7.6 On-board navigation for small satellites
- 7.7 EOSAT-1 orbit determination
  - 7.7.1 From GPS telemetry
  - 7.7.2 Range-only, GPS-denied
  - 7.7.3 After a burn: re-estimating the orbit and calibrating the thruster

**Worked examples.** (a) Batch LSQ on 6 h of EOSAT-1 GPS PVT from the simulator (HK SID GPS_NAV,
0x0231–0x0236; σ = 9 m) with tools/odkit: definitive accuracy and covariance against X3. (b) EKF on the same
data with SNC; NEES test. (c) Range-only OD from the five stations with σ = 10 m, 5 m bias (X2): position
accuracy after 1 and 3 days. (d) Post-burn estimation: recover the Δv of a 0.85 m/s burn (the
`orbit_manoeuvre` activity default in `planning/activity_types.yaml`) and the thrust scale factor.

**Figures.** 7.1 Estimation flow (schematic). 7.2 Residuals and 3σ bounds for the batch fit
(`fig_s5_07_2_residuals.py`, data: simulator telemetry export, committed). 7.3 EKF position error with 3σ
envelope (`fig_s5_07_3_ekf.py`). 7.4 Covariance-analysis trade: position accuracy against number of passes
per day (`fig_s5_07_4_covariance.py`).

**Analysis scripts.** `analysis/07_batch_gps.py`, `analysis/07_ekf_gps.py`, `analysis/07_range_only.py`,
`analysis/07_burn_calibration.py`.

**Problems (10).** Derive the normal equations; 1D batch example by hand; effect of a priori weighting;
observability of C_D from 1 day of GPS; tune SNC for a given drag error; NEES with given numbers; covariance
growth over 24 h without tracking; on-board versus ground OD trade; burn calibration from two OD solutions;
why Planet could do without GPS ([FOSTER-2015]).

**Sources.** NAV-BP, GMAT-SW, GMAT-MATH, CCSDS-TDM, FOSTER-2015.
**Estimated words.** 8 000.

---

## Chapter 8 — Orbit products: TLEs, SGP4 and ephemeris exchange

**Learning outcomes.** (1) Explain SGP4's theory, its mean elements and its accuracy limits; (2) fit a TLE to
a precise ephemeris by differential correction; (3) produce and read CCSDS OPM, OMM, OEM and OCM;
(4) specify the ephemeris an operator must share with a screening service.

**Sections.**
- 8.1 SGP4 and the general-perturbations catalogue
  - 8.1.1 Theory and the TEME frame ([VALLADO-2006])
  - 8.1.2 B* and what it absorbs
  - 8.1.3 Accuracy and how it degrades with age
- 8.2 The TLE format and its end ([KELSO-GP], [TraCSS-OMM])
- 8.3 Fitting mean elements: differential correction
  - 8.3.1 The simulator's burn re-fit (`apply_delta_v`, `_fit_satrec`)
- 8.4 CCSDS orbit data messages ([CCSDS-ODM], [CCSDS-NDMXML])
- 8.5 Ephemerides for screening and for the ground segment
- 8.6 Up-linking an orbit to the spacecraft (`sim/tools/orbit_tools.py`)

**Worked examples.** (a) SGP4 against tools/orbitdyn for EOSAT-1 over 7 days: along-track divergence.
(b) Re-fit after a 0.85 m/s burn using the simulator's `apply_delta_v`: fit residual (guard 1 m), Δa, new
TLE; compare with tools/orbitdyn truth. (c) Write EOSAT-1's 72-h OEM with covariance for the screening
service.

**Figures.** 8.1 SGP4 minus numerical position, RIC components, 7 days (`fig_s5_08_1_sgp4_error.py`).
8.2 Message-flow diagram between operator, screening service and ground segment (schematic).

**Analysis scripts.** `analysis/08_sgp4_vs_numerical.py`, `analysis/08_tle_fit.py`, `analysis/08_write_oem.py`.

**Problems (7).** Decode a TLE; B* to ballistic coefficient; mean versus osculating a; TLE age and error;
OMM field mapping; write an OPM for a burn; Alpha-5 catalogue numbers.

**Sources.** VALLADO-2006, KELSO-GP, TraCSS-OMM, CCSDS-ODM, CCSDS-NDMXML, SGP4-PY, 18SDS-SFS.
**Estimated words.** 6 000.

---

## Chapter 9 — Manoeuvre design

**Learning outcomes.** (1) Compute impulsive Δv for in-plane changes of a and e and out-of-plane changes of i
and Ω; (2) use Gauss equations to place burns optimally; (3) model finite burns and their losses and size
burn duration, attitude and timing constraints; (4) estimate low-thrust transfer Δv with Edelbaum's result;
(5) plan burn calibration and execution error budgets.

**Sections.**
- 9.1 Impulsive manoeuvres
  - 9.1.1 Tangential burns: a and e
  - 9.1.2 Normal burns: i and Ω, and why plane changes are expensive
  - 9.1.3 Combined manoeuvres
- 9.2 Where to burn: Gauss equations as a design tool
- 9.3 Finite burns
  - 9.3.1 Gravity loss and the impulsive approximation
  - 9.3.2 Burn arcs, attitude and pointing error
- 9.4 Low-thrust manoeuvres and Edelbaum's approximation
- 9.5 Execution errors and calibration
- 9.6 EOSAT-1's manoeuvre constraints
  - 9.6.1 One thruster along +X and the 180° yaw for retrograde burns
  - 9.6.2 Catalyst-bed preheat, daylight, SoC and attitude interlocks (`prop.yaml` interlocks)
  - 9.6.3 The planner's manoeuvre activity and the burn cards in O1

**Worked examples.** (a) Δv to raise a by 1 km at 513 km (≈ 0.55 m/s) and burn time at BOL and EOL thrust.
(b) Gravity loss for a 32 s burn (prop.yaml: 0.005 %), verified by finite-burn integration. (c) Out-of-plane
error from 0.5° misalignment (X4) on a 5.72 m/s disposal burn. (d) What a 0.05° inclination change would cost
(≈ 6.6 m/s) against the 66.9 m/s capability.

**Figures.** 9.1 Burn geometry in RSW (schematic). 9.2 Finite-burn loss against burn arc
(`fig_s5_09_2_finite_burn.py`, tools/orbitdyn). 9.3 EOSAT-1 manoeuvre timeline: preheat, arm, burn, OD
(`fig_s5_09_3_timeline.py`, data: `planning/activity_types.yaml` orbit_manoeuvre durations).

**Analysis scripts.** `analysis/09_impulsive.py`, `analysis/09_finite_burn.py`, `analysis/09_execution_error.py`.

**Problems (9).** Δa from a tangential burn; eccentricity correction with two burns; plane change at the node;
Edelbaum transfer for an FEEP-equipped 6U; gravity loss for a 1 h burn; misalignment error ellipse; the
180° yaw and its attitude-error abort (2°); burn split into six 5.72 m/s parts; daylight-window scheduling.

**Sources.** GMAT-MATH, WEBER-OM, EP-GOEBEL, ECAPS-1N.
**Estimated words.** 7 500.

---

## Chapter 10 — Δv budgets and station-keeping

**Learning outcomes.** (1) Build a Δv budget with deterministic lines, ECSS margins and reserves and close
it against capability; (2) size drag make-up for a solar-cycle scenario; (3) design an altitude or
ground-track deadband control strategy and its burn frequency; (4) assess budget sensitivity and decide
what a shortfall costs.

**Sections.**
- 10.1 Anatomy of a Δv budget
  - 10.1.1 Lines, margins and reserves by phase
  - 10.1.2 Capability: rocket equation, blowdown, residuals
- 10.2 Drag make-up and altitude maintenance
- 10.3 Ground-track and LTAN maintenance
- 10.4 Station-keeping strategies: deadbands, burn frequency, operations load
- 10.5 Sensitivity and what to do when the budget does not close
- 10.6 EOSAT-1's budget, line by line

**Worked examples.** (a) EOSAT-1's budget reproduced: drag 2 × 7.56, SMA/LTAN 3.0, CAM 0.6, commissioning
1.0, e-control 1.5, disposal 34.32; subtotal 55.5; +5 %; +10 % → 64.1 m/s against 66.9/65.8 m/s (H2, H3, H5).
(b) Sensitivity: drag make-up at 1.5× design density and with the geometry-based B (NUMBERS item 1:
27.6 m/s/yr). (c) An altitude deadband of ±1 km: burn size and interval at 513 km.

**Figures.** 10.1 Budget waterfall (`fig_s5_10_1_waterfall.py`, data: `prop.yaml` via tools/deltav).
10.2 Margin against density scale factor and B (`fig_s5_10_2_sensitivity.py`). 10.3 Altitude history under
deadband control over 2 years (`fig_s5_10_3_deadband.py`, tools/orbitdyn + tools/deltav).

**Analysis scripts.** `analysis/10_budget.py`, `analysis/10_sensitivity.py`, `analysis/10_deadband.py`.

**Problems (8).** Close a budget for a 3U with cold gas; ECSS margin application; drag make-up across a solar
cycle; deadband sizing; the 38 m/s disposal reserve policy; trade propellant for lifetime; differential-drag
alternative; budget for a 12U at 450 km.

**Sources.** ECSS-E-35, S2-MISSION, FOSTER-2015, BUSEK-BGTX5.
**Estimated words.** 6 500.

---

## Chapter 11 — Conjunction assessment and collision-avoidance manoeuvres

**Learning outcomes.** (1) Read a CDM and identify the quantities that drive risk; (2) compute the
short-encounter Pc from the conjunction-plane geometry and covariance; (3) design an along-track or radial
avoidance burn that meets a target Pc reduction, and compute lead-time requirements; (4) explain covariance
realism and how it changes decisions; (5) specify what EOSAT-1 must share with the screening service.

**Sections.**
- 11.1 The conjunction problem (environment summary from [ESA-SER-2025]; population analysis in O3)
- 11.2 The CDM ([CCSDS-CDM], [18SDS-SFS])
- 11.3 Probability of collision
  - 11.3.1 Encounter frame and the short-encounter assumption
  - 11.3.2 2D Pc and its evaluation
  - 11.3.3 Hard-body radius and covariance realism
- 11.4 Designing an avoidance manoeuvre
  - 11.4.1 Along-track displacement from a small burn (the 3Δv·t rule and its derivation)
  - 11.4.2 Radial and normal options
  - 11.4.3 Screening the manoeuvre and the new orbit
- 11.5 Thresholds and decisions ([NASA-CA-HB], [ESA-AEOLUS]); hand-off to O1 Ch 9
- 11.6 EOSAT-1's avoidance capability

**Worked examples.** (a) 500 m along-track separation one orbit ahead: 29.4 mm/s, 1.1 s of thrust; checked by
numerical integration (H6a). (b) A synthetic CDM for EOSAT-1 (HBR 0.6 m, X5): Pc before and after a 29 mm/s
burn as a function of lead time (CARA-SDK test-case method). (c) Commitment point: preheat 20 min + daylight
+ pass for upload; minimum effective lead time one orbit (O1 NOM-004).

**Figures.** 11.1 Encounter-plane geometry (schematic). 11.2 Pc against miss distance and covariance size
(`fig_s5_11_2_pc_map.py`). 11.3 Along-track separation against lead time for burns of 10–100 mm/s
(`fig_s5_11_3_separation.py`, tools/orbitdyn). 11.4 Pc reduction against Δv and lead time for the synthetic
CDM (`fig_s5_11_4_cam_trade.py`).

**Analysis scripts.** `analysis/11_pc.py`, `analysis/11_cam_sizing.py`, `analysis/11_commitment_point.py`.

**Problems (9).** Read a CDM; 2D Pc by hand for a circular covariance; HBR sensitivity; along-track versus
radial burn; lead-time minimum for EOSAT-1; Pc dilution; Aeolus case numbers; screening the post-burn orbit;
what a non-manoeuvrable CubeSat should do.

**Sources.** CCSDS-CDM, 18SDS-SFS, NASA-CA-HB, CARA-SDK, ESA-AEOLUS, ESA-SER-2025, TraCSS-OMM.
**Estimated words.** 7 000.

---

## Chapter 12 — Propulsion fundamentals

**Learning outcomes.** (1) Derive the rocket equation and thrust equation and relate Isp, c* and C_F;
(2) compute ideal nozzle performance from isentropic flow and correct for real effects; (3) compute total
impulse, impulse bit and propellant mass for a manoeuvre set; (4) compare propellants on Isp, density-Isp,
storability and hazard.

**Sections.**
- 12.1 Momentum, thrust and specific impulse
- 12.2 The rocket equation and staging-free small-Δv forms
- 12.3 Nozzle theory: isentropic flow, area ratio, C_F, c*
- 12.4 Real effects: divergence, boundary layers, low Reynolds number in micro-nozzles
- 12.5 Pulsed operation, impulse bit and duty cycle
- 12.6 Propellant selection and density-specific impulse
- 12.7 EOSAT-1's numbers from first principles

**Worked examples.** (a) EOSAT-1 capability by rocket equation at BOL, EOL and mean Isp (63.0 / 66.9 /
70.7 m/s, H2a) and total impulse 816 N s (H2c). (b) Ideal Isp of LMP-103S decomposition products from a
stated chamber temperature and molecular mass (inputs from an open source to be found; else labelled as
assumption) compared with [ECAPS-1N]'s 204–231 s. (c) Impulse bit at 0.10 s minimum on-time (X4).

**Figures.** 12.1 Δv against propellant fraction for Isp 40–3000 s with EOSAT-1 marked
(`fig_s5_12_1_rocket_eq.py`). 12.2 Isp against thrust map of CubeSat units from the datasheets in SOURCES
§E and [SST-SOA-4] (`fig_s5_12_2_isp_thrust.py`, data: table in script with source per row).

**Analysis scripts.** `analysis/12_rocket_eq.py`, `analysis/12_nozzle.py`.

**Problems (8).** Derive the rocket equation; Isp from thrust and flow; C_F for given area ratio; density-Isp
comparison of LMP-103S, ASCENT, butane, R134a, water; impulse bit; total impulse of the datasheet units;
wet/dry mass trap; micro-nozzle Reynolds number.

**Sources.** EP-GOEBEL, MIT-16.522, SST-SOA-4, TUMMALA-2017, ECAPS-1N, BUSEK-BGTX5, VACCO-MIPS.
**Estimated words.** 6 500.

---

## Chapter 13 — Chemical propulsion systems for small spacecraft

**Learning outcomes.** (1) Design a blowdown or regulated feed system and size tank, ullage and pressurant;
(2) predict thrust and Isp through a blowdown; (3) compare cold gas, warm gas, monopropellant and green
propellants for a mission; (4) define thermal, power and interlock interfaces of a monopropellant module;
(5) draw a propulsion schematic with inhibits.

**Sections.**
- 13.1 System architecture: tank, pressurant, valves, filters, thrusters
- 13.2 Feed systems
  - 13.2.1 Blowdown: isothermal and adiabatic, blowdown ratio
  - 13.2.2 Regulated and pump-fed (brief)
  - 13.2.3 Propellant management: diaphragms, PMDs, slosh
- 13.3 Cold and warm gas systems
- 13.4 Monopropellants
  - 13.4.1 Hydrazine and its catalyst
  - 13.4.2 Green propellants: LMP-103S (ADN) and ASCENT (HAN) ([SPORES-2014], [MASSE-2015], [GPIM])
  - 13.4.3 Catalyst-bed preheat, thermal and power interfaces
- 13.5 Valves, inhibits and the propulsion schematic
- 13.6 EOSAT-1's blowdown module
  - 13.6.1 Tank, ullage and the 2.36 blowdown ratio
  - 13.6.2 Thrust and Isp through life
  - 13.6.3 Interfaces: 12 W catbed heater, 2 W valves, interlocks, thrust offset torque

**Worked examples.** (a) EOSAT-1 blowdown: 560 cm³ tank, 0.400 kg at 1240 kg/m³ (323 cm³), ullage 237 cm³,
22.0 → 9.33 bar; F 0.33 → 0.14 N; Isp 220 → 196 s; integrated capability 65.8 m/s and 4055 s total firing
(H2b, H2c), checked against the simulator's `prop_basic`. (b) Trade for EOSAT-1's 64.1 m/s requirement:
VACCO MiPS cold gas, Busek BGT-X5, ECAPS 1N HPGP, ENPULSION NANO (datasheets in SOURCES §E). (c) Preheat
energy: 12 W × 20 min = 4 Wh per burn against the 100 Wh battery (`eps.yaml`, NUMBER_LOG).

**Figures.** 13.1 EOSAT-1 propulsion schematic with latch valves A/B, FCV, filter, pressure transducer,
catbed heater and inhibits (`fig_s5_13_1_schematic.py`, data: `prop.yaml`). 13.2 Pressure, thrust and Isp
against propellant used (`fig_s5_13_2_blowdown.py`, data: `prop.yaml`). 13.3 Trade radar or table figure
(`fig_s5_13_3_trade.py`).

**Analysis scripts.** `analysis/13_blowdown.py`, `analysis/13_trade.py`, `analysis/13_preheat_energy.py`.

**Problems (9).** Size a tank for a given blowdown ratio; adiabatic versus isothermal blowdown; cold-gas
system mass for 64 m/s; green versus hydrazine handling; preheat energy budget; three-inhibit schematic;
slosh frequency estimate; thrust offset torque against wheel capacity (1.65 mN m, 2 mN m wheels); end-of-life
residuals.

**Sources.** ECSS-E-35, ECSS-E-35-01, ECSS-E-32-02, SPORES-2014, MASSE-2015, GPIM, ECAPS-1N, ECAPS-100mN,
BUSEK-BGTX5, VACCO-MIPS, CDS-14.1, TUMMALA-2017.
**Estimated words.** 7 000.

---

## Chapter 14 — Electric propulsion

**Learning outcomes.** (1) Relate thrust, Isp, power and efficiency and size a power-limited electric
system; (2) describe the physics of resistojets, gridded ion, Hall and electrospray/FEEP thrusters;
(3) plan a low-thrust manoeuvre with eclipse and power constraints; (4) assess EP integration issues:
neutralisation, plume, EMC, propellant storage.

**Sections.**
- 14.1 Power-limited propulsion: P = F v_e /(2η) and thrust per kilowatt ([SST-SOA-4])
- 14.2 Electrothermal thrusters
- 14.3 Gridded ion thrusters ([EP-GOEBEL]); iodine ([RAFALSKYI-2021])
- 14.4 Hall-effect thrusters
- 14.5 Electrospray and FEEP ([ENPULSION-NANO])
- 14.6 Low-thrust operations: duty cycles, eclipse, attitude
- 14.7 Integration: plume, contamination, EMC, charging
- 14.8 What-if: EOSAT-1 with an FEEP thruster

**Worked examples.** (a) EOSAT-1 with ENPULSION NANO R3 (350 µN, 2500 s, 45 W): firing time and energy for
the 64.1 m/s budget and for the 34.3 m/s disposal, against the power budget (NUMBER_LOG: 100 Wh battery,
sustainable duty figures). (b) Edelbaum-limit check that a spiral transfer costs the circular-velocity
difference.

**Figures.** 14.1 Thrust against power for EP types with the 75 mN/kW line (`fig_s5_14_1_thrust_power.py`).
14.2 Schematics of the four thruster types (schematic, redrawn from first principles).

**Analysis scripts.** `analysis/14_ep_sizing.py`.

**Problems (8).** Power for a given thrust and Isp; optimum Isp for a fixed mission time; iodine versus xenon
storage; FEEP firing time with eclipse; neutraliser failure consequence; Hall thruster for a 12U; EP
disposal time from 513 km; plume impingement on a wing.

**Sources.** EP-GOEBEL, RAFALSKYI-2021, SST-SOA-4, ENPULSION-NANO, MIT-16.522, TUMMALA-2017.
**Estimated words.** 6 500.

---

## Chapter 15 — End of life: disposal rules, propulsive disposal and drag sails

**Learning outcomes.** (1) State the LEO disposal requirements of IADC, ISO 24113/ECSS, FCC and ISED and
their definitions of end of mission; (2) design a perigee-lowering disposal and verify residual lifetime
across solar scenarios; (3) size a drag sail for a lifetime target and compare it with a propulsive
disposal; (4) plan passivation of a propulsion system; (5) prepare the disposal analysis for a licence
application.

**Sections.**
- 15.1 The rules ([IADC-2025], [ECSS-U-AS-10], [FCC-22-74], [ISED-SMSE-009-26], [NASA-STD-8719.14])
- 15.2 Disposal options in LEO: direct re-entry, decay orbit, drag augmentation
- 15.3 Propulsive disposal design
  - 15.3.1 Perigee lowering and its Δv
  - 15.3.2 Residual lifetime of an eccentric orbit
  - 15.3.3 Reliability: disposal success probability ≥ 90 %
- 15.4 Drag sails and passive devices ([SST-SOA-13]: CanX-7, InflateSail, Icarus, ARTICA, dragNET)
- 15.5 Passivation of propulsion and pressurant systems
- 15.6 Compliance tools: DAS, DRAMA, tools/lifetime
- 15.7 EOSAT-1's disposal (O1 Ch 19 for the cards)

**Worked examples.** (a) EOSAT-1 disposal 513 → 390 km perigee: 34.32 m/s (H4a), six 5.72 m/s burns,
residual lifetime 1.5 yr mean / 4.2 yr solar minimum (prop.yaml) reproduced with tools/lifetime; the NRLMSIS
sustained-F10.7-70 case of 7.2 yr as the model-uncertainty lesson. (b) What-if 2 m² sail (X7) deployed at
513 km: lifetime and comparison table. (c) CanX-7 lifetime reproduced as validation.

**Figures.** 15.1 Disposal Δv against target perigee with lifetime bands (`fig_s5_15_1_disposal.py`,
tools/deltav + tools/lifetime). 15.2 Lifetime against sail area for EOSAT-1 (`fig_s5_15_2_sail.py`).
15.3 Rule timeline (schematic).

**Analysis scripts.** `analysis/15_disposal.py`, `analysis/15_sail_sizing.py`, `analysis/15_canx7_validation.py`.

**Problems (9).** Disposal Δv to 350/390/420 km; lifetime band; FCC "end of mission" definition applied to
EOSAT-1; sail sizing for 5 years from 600 km; reliability of a three-burn disposal; passivation steps;
compare DAS and tools/lifetime; sail versus burn for a 3U; the 38 m/s reserve policy.

**Sources.** IADC-2025, ECSS-U-AS-10, FCC-22-74, ISED-SMSE-009-26, NASA-STD-8719.14, SST-SOA-13, DAS,
ESA-SDUP, ESA-ZDC, ESA-SER-2025, MSIS-2.1.
**Estimated words.** 7 500.

---

## Chapter 16 — Propulsion verification, test and safety

**Learning outcomes.** (1) Build a propulsion verification matrix (analysis, test, inspection, review)
against ECSS-E-ST-35; (2) define proof, burst and leak test levels for pressurised hardware; (3) plan
component and system tests (valve cycling, catbed hot fire, flow, functional) and acceptance; (4) apply
launch-provider safety requirements and inhibit design; (5) prepare the propulsion handover to operations.

**Sections.**
- 16.1 Verification approach and model philosophy for a propulsion module (link to V1)
- 16.2 Pressurised hardware: MEOP, proof, burst, leak-before-burst ([ECSS-E-32-02])
- 16.3 Tests
  - 16.3.1 Component tests: valves, transducers, filters
  - 16.3.2 Thruster hot-fire and catbed life
  - 16.3.3 Leak and functional tests at system level
  - 16.3.4 Environmental tests with propellant or simulant
- 16.4 Safety
  - 16.4.1 Inhibits and the CubeSat specification ([CDS-14.1])
  - 16.4.2 Handling green propellants and loading
  - 16.4.3 Range safety documentation
- 16.5 Flight software and FDIR for propulsion (link to S7)
- 16.6 Handover to operations: calibrations, limits, cards (O1)
- 16.7 EOSAT-1's propulsion verification plan

**Worked examples.** (a) EOSAT-1 verification matrix built from `prop.yaml` requirements (interlocks,
aborts, capability) with method per line. (b) Proof and burst pressures for MEOP 22 bar using the factors
read from ECSS-E-ST-32-02C Rev.2 (X6). (c) Three inhibits mapped to latch A, latch B, FCV with arming code.

**Figures.** 16.1 Verification flow from requirement to evidence (schematic). 16.2 Test sequence for the
module (schematic).

**Analysis scripts.** `analysis/16_pressure_levels.py`, `analysis/16_verification_matrix.py`.

**Problems (7).** Verification method per requirement; proof factor application; leak-rate to propellant loss
over 2 years; inhibit fault tree; test with simulant versus propellant; FDIR for a stuck-open valve; handover
checklist.

**Sources.** ECSS-E-35, ECSS-E-35-01, ECSS-E-32-02, CDS-14.1, SPORES-2014, IADC-2025.
**Estimated words.** 6 000.

---

## Appendices

- **A. Constants, conventions and notation** (μ, R_E, J₂–J₄, ω_E, g₀, solar flux; frames; time). 1 500 words.
- **B. Derivations** (Gauss equations, J₂ rates, CW equations and the 3Δv·t rule, 2D Pc integral, blowdown
  relations). 3 000 words.
- **C. Tool validation cases** (orbitdyn, odkit, deltav, lifetime: inputs, benchmark, result, tolerance).
  2 500 words.
- **D. EOSAT-1 flight dynamics and propulsion data sheet** (all values with config path, extension or
  NUMBERS id). 1 500 words.
- **E. Glossary** (EN; FR later). 1 500 words.
- **F. Design-review findings register** (added during drafting): the fourteen findings S5-DR-01 to S5-DR-14 with analysis, options, owners and severity, the provisional-to-final number map, their interactions and the observations for other owners. 2 200 words.

**Front and back matter.** As the brief §7: preface and "Using this book with the C2O tools"; back matter
adapted from O1 (About, Licence, AI acknowledgement, Colophon). 3 000 words.

**Total estimate.** Chapters about 107 500 words, appendices 10 000, front and back matter 3 000: about
120 000 words, at the top of the brief's range. Ch 14 (open question 8) is the first place to cut.

---

## Interfaces with other volumes

| Volume | S5 takes | S5 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | First-order orbit selection, lifetime and propulsion trade (Ch 7, 12); Northern Fire and Ice drag-sail design example | Methods behind D1's Δv and lifetime estimates; tools/deltav and tools/lifetime for SpaceCDF's propulsion seat |
| D2 *Space Systems Engineering* | Margin policy, budget management, review content | Δv/propellant budget as a worked technical budget |
| D3 *Space Environment* | Thermosphere physics, solar-cycle and space-weather scenarios | Drag and lifetime methods; tools/lifetime (shared) |
| D4 *Product Assurance and Reliability* | Pressure-vessel and propellant safety in the PA frame, FMECA format | Propulsion failure modes and inhibit design for FMECA |
| S1 *Spacecraft Structures* | Tank mounting, launch loads on the propulsion module | Pressurised-hardware requirements, tank mass and CG shift |
| S2 *Spacecraft Thermal Control* | Catbed heater and tank thermal environment, propellant freezing limits | Heater duty (12 W, 20 min per burn), tank temperature limits |
| S3 *Spacecraft Power Systems* | Battery SoC limits (45 % arm interlock), energy for preheat and EP | Propulsion power profiles; EP what-if loads |
| S4 *Attitude Determination and Control* | Attitude error during burns, 180° yaw, wheel capacity; GNSS hardware (shared X1) | Thrust offset torque (1.65 mN m), burn attitude requirements, orbit/ephemeris for attitude references |
| S5 | — | — |
| S6 *On-board Computers* | GPS time discipline of the OBC clock | GNSS time-tag requirements |
| S7 *Flight Software* | Propulsion FDIR and on-board orbit propagator implementation | Burn sequencing, interlock and abort logic as requirements |
| S8 *Spacecraft Communications* | Transponder ranging capability (X2) | Ranging/Doppler accuracy needs for OD |
| P1 *Optical Payloads* | Geolocation accuracy needs | Definitive-orbit accuracy (X3) and LTAN stability |
| P2 *RF Payloads* | — (EOSAT-1 has none) | Orbit knowledge needs for RF geolocation |
| V1 *Assembly, Integration and Test* | Test facilities and model philosophy | Propulsion test sequence and levels (Ch 16) |
| V2 *Launch Interfaces and Procurement* | Injection dispersions, launcher propulsion restrictions | Orbit acquisition Δv and dispersion handling; propulsion safety data package |
| O1 *Spacecraft Mission Operations* | Operational process for manoeuvres and conjunctions; cards NOM-004/013/014; decision authority | Engineering behind those cards: Δv sizing, lead times, disposal design |
| O2 *Signals from Orbit* | Ranging and Doppler signal processing | Measurement accuracy requirements |
| O3 *Space Situational Awareness Analysis* | Catalogue OD, Pc counting, population and re-entry risk; Orrery Pc code | Own-spacecraft OD, covariance realism from the operator's side, CAM design |
| L1 *Space Law, Licensing and Export* | Licence conditions, export limits on GNSS receivers | Disposal analysis content for ISED applications |
| L2 *Space Sustainability* | Zero Debris and sustainability context | Disposal design and lifetime results; tools/lifetime (shared) |

## Open questions for the author (8)

1. **Drag area.** The configured B = 77.9 kg/m² implies 0.07 m², less than the 0.083 m² body face, while the
   Sun-tracking wings give an orbit-mean 0.265 m² (B ≈ 21 kg/m²) and drag make-up of about 27.6 m/s per
   year, which breaks the 64.1 m/s budget. Rule: keep 77.9 (and state an attitude/array policy that
   justifies it), or re-baseline B and the Δv budget (NUMBERS consistency items 1–2)?
2. **Tool ownership.** Should S5 own `tools/orbitdyn`, `tools/odkit`, `tools/deltav` and lead the shared
   `tools/lifetime` with D3 and L2? And where is Orrery on disk for the conjunction chapter?
3. **Thruster identity.** Keep EOSAT-1's 0.33 N thruster as a generic scaled LMP-103S unit (X4), or
   re-anchor `prop.yaml` on the Bradford ECAPS 1N HPGP (1 N at 22 bar inlet), which would change burn
   times but not the capability?
4. **MEOP.** Is MEOP 22 bar (BOL) or 24 bar (the arm-interlock ceiling in `prop.yaml`)? It sets the proof
   and burst levels in Ch 16.
5. **Ranging.** Does EOSAT-1's S-band radio support coherent two-way ranging and Doppler, or range only
   (X2)? To be agreed with S8 and O2.
6. **Drag-sail what-if.** Use a what-if sail on EOSAT-1 (X7) for Ch 15, or bring in the Northern Fire and
   Ice sail from D1 as the second example?
7. **OD requirement.** Accept the proposed definitive 20 m (1σ) and 24 h prediction 1 km along-track
   requirements (X3)?
8. **Depth of electric propulsion.** EOSAT-1 has no EP; keep Ch 14 as a full chapter (about 6 500 words)
   or fold it into Ch 13 and use the words for estimation (Ch 7)?
