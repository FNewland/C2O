# P1 Optical Payloads — Changes

## 2026-12-01 — Pass 0: research plan

- Read `books/kit/DRAFTING_BRIEF.md`, `books/README.md`, O1 front and back matter, D1 Ch. 4 and 8,
  O1 Ch. 8 (planning), 15.4 (payload commissioning) and 16.4.2 (imaging session); the EOSAT-1
  payload, mission, orbit, geometry, EPS, TCS, AOCS, TTC and planner configs; `manual/06_payload.md`;
  O1 `NUMBER_LOG.md`; `payload_basic.py`; SpaceCDF `payload_sizing.py`.
- Loaded the systems-engineering, aerospace-PhD and aerospace-final-year skills and read
  `methods/verification-validation.md`, `methods/trade-studies.md`, `spacecraft-systems-engineering.md`
  and `frontier-research.md`.
- Wrote `PLAN.md`: 14 chapters in four parts plus five appendices (about 117 500 words), each chapter
  with learning outcomes, outline to ### level, EOSAT-1 worked examples with inputs, figures with
  scripts, analysis scripts, problems and source keys; interfaces with all other volumes; eight open
  questions.
- Wrote `SOURCES.md`: 59 references, each fetched and confirmed on 2026-12-01, plus a list of sources
  sought but not verified (the shared web-search budget ran out during this pass), none of which is
  used.
- Wrote `TOOLS.md`: existing sim/design modules used; proposed `tools/eo_imager/` (geometry,
  radiometry, MTF, slanted-edge, data volume) and optional `tools/ccsds123_lab/`, each with open
  validation benchmarks. `tools/TOOL_MAP.md` does not exist yet, so these are proposals.
- Wrote `EOSAT1_EXTENSIONS.md`: X-01 to X-09 (optical form, F/2.8 and 30.2 mm aperture, four-line
  detector, detector noise parameters, transmittance, band-width and integration-time
  reconciliations, saturation policy, on-board calibration set) and analysis assumptions A-01, A-02.
- Wrote and ran `analysis/00_baseline_check.py` (output in `analysis/00_baseline_check.out` and
  `.json`); recorded six headline numbers with independent checks and nine configuration
  discrepancies in `NUMBERS.md`.
- No chapters written. Nothing outside `books/P1-optical-payloads/` was changed; no git commit.


## 2026-12-01/02 — Pass 1: chapter drafts (merged from `analysis/CHANGES_chNN.md` at review)


The chapter logs are appended as written, so they keep the provisional finding identifiers that the chapters carried at the time; Appendix F maps them to the final P1-DR numbers.


### Chapter 1 (from `analysis/CHANGES_ch01.md`)

### P1 Chapter 1 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/01_optical_payload_in_mission.md` (≈6 300 words): STM, requirement families, verification
  methods (ECSS-E-ST-10-02), comparator instruments, platform flow-down, RSSSA licensing, fixed vs designed.
  WE 1.1 (EOSAT-1 requirement set PLR-01…12 with verification methods) and WE 1.2 (SpaceCDF first cut);
  8 problems with answers.
- Script `analysis/ch01_requirements.py` (+ `.out`, `.json`); numbers in `analysis/NUMBERS_ch01.md`.
- Figures: `fig_P1_01_1_stm`, `fig_P1_01_2_gsd_swath`, `fig_P1_01_3_flowdown` (scripts in `figures/scripts/`).
- Comparator values re-read by WebFetch on 2026-12-01 from sources already in SOURCES.md (HAWKEYE: 8 bands
  412–867 nm, ~120 m, 575 km, scene 200 × 600 km, 9-day repeat, 10:30; KNIGHT2014: 185 km, 30/15 m, 886 mm
  EFL, 14 FPMs × 494 detectors, 3.6 ms, 14→12 bit, SNR 130/130/90; GASCON2017: 295 km, 786 km, 20.6°, TMA,
  13 bands; PLANET-SPECS Table 1-A; SIMERA-TS100; OCI). No new references; the editor may widen the
  "Supports" fields of those entries.

**Design-review finding P1-DR-02 (provisional number).** SpaceCDF `size_optical_imager` overstates swath
(280.2 vs 273.5 km: full angle inside a half-angle tangent) and data rate (1920 Mbit/s from a fixed 40 MHz
read rate, against 95.9 Mbit/s at 244 Hz); its aperture rule (max of f/8 and 1.22λh/GSD) ignores SNR, and its
mass relation is unsourced. Options: correct the function (use `camera_geometry` geometry and the
velocity-matched line rate; add an SNR-based aperture criterion); or document its limits in D1. Owner:
SpaceCDF / D1. Text: Ch. 1 WE 1.2, Ch. 3 §3.1.

**Plan deviations.** Script named `ch01_requirements.py` (task naming) instead of `01_requirements.py`. STM
and comparator data are embedded in the figure scripts / analysis JSON instead of `figures/data/*.yaml|csv`.
OCI is not plotted in Fig. 1.2: its swath is not stated in the verified source. PLR numbering and values are
a P1 proposal (PLR-04 0.5 % out-of-band, PLR-06 2 × Ltyp, PLR-08 MTF ≥ 0.2) for the author's review.


### Chapter 2 (from `analysis/CHANGES_ch02.md`)

### P1 Chapter 2 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/02_imaging_geometry.md` (≈5 900 words): acquisition modes, flat/spherical ground sampling,
  pushbroom timing with Earth rotation and crab, coverage-fraction and simulated revisit, cloud, solar zenith
  and glint, geolocation (control vs knowledge). WE 2.1–2.5; 8 problems with answers.
- Scripts `ch02_geometry.py`, `ch02_revisit.py` (extends H5 to 0–75° latitude; reproduces H5 at the
  equator), `ch02_sun_glint.py`; numbers in `NUMBERS_ch02.md`; assumptions A-03, A-04 in `EXTENSIONS_ch02.md`.
- Figures `fig_P1_02_1` … `fig_P1_02_5`. Fig 2.5 computed in a Sun-fixed frame with the O1 LTAN (10:01)
  rather than with `sim/tools/orbit_tools.py` (local solar time is independent of Earth rotation for an SSO);
  results are equivalent for this purpose.

**Design-review finding P1-DR-01 (provisional).** Sun glint in the eastern swath: a ≈35°-wide latitude band in
every season has glint angles < 20° (illustrative limit) at the east edge, minima 6.2–12.8°; `planner.yaml`
has a solar-elevation gate but no glint constraint. Options: (a) mask on ground; (b) add a glint-angle field
to planner opportunities; (c) roll west for ocean targets (limited by `max_off_nadir_deg`); (d) along-track
tilt of the instrument. Proposed (a)+(b). Owners: P1 Ch. 9 (limit), O1/planner.

**Design-review finding P1-DR-03 (provisional).** Band-to-band offset from Earth rotation: 1.18 px per 100 µm
of line spacing at the equator (crab 3.71°), varying with latitude, against PLR-09's 0.2 px. Options:
(a) minimum line spacing + ground correction; (b) yaw steering in S4; (c) apply PLR-09 after ground
correction. Proposed (a)+(c). Owners: P1 Ch. 8, S4.

**Plan deviations / corrections.** WE 2.4's sign check in PLAN.md ("glint west of nadir") is wrong for a
morning (10:01 LTAN) pass; the minimum glint lies east, on the Sun side. Corrected in the text.
WE 2.3 now reports 9.40 d (2 s sampling) where H5 printed 9.39 d (coarser sampling); both are stated.
Chapter length 5 900 words against the plan's 7 000 estimate.


### Chapter 3 (from `analysis/CHANGES_ch03.md`)

### P1 Chapter 3 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/03_first_order_design.md` (≈5 600 words): focal length, field, f-number drivers;
  ray-transfer matrices, stops and pupils, telecentricity and filter shift, cos⁴ relative illumination;
  telescope forms with the on-axis Cassegrain obscuration and focal-plane-width argument; weighted trade with
  sensitivity; f-number sweep; packaging. WE 3.1–3.4; 8 problems with answers.
- Scripts `ch03_first_order.py`, `ch03_fnumber_trade.py` (asserts that N = 2.8 reproduces H3/H4),
  `ch03_trade.py`; numbers in `NUMBERS_ch03.md`; refinements of X-01/X-02 in `EXTENSIONS_ch03.md`.
- Figures `fig_P1_03_1_paraxial_layout`, `fig_P1_03_2_telescope_forms`, `fig_P1_03_3_trade_matrix`,
  `fig_P1_03_4_fnumber_trade`.

**Results to note.** X-02 (N = 2.8) now has a stated lower bound: PLR-06 (no saturation below 2 × Ltyp)
requires N ≥ 2.65 at 4.098 ms. Telecentricity does not change the cos⁴ fall-off (12.8 % at the edge); the
text says so explicitly.

**Plan deviations.** RayOptics is not installed in this environment: Fig. 3.1 is a ray-transfer-matrix model
drawn by its own script, and WE 3.2's second method is an exact projected-solid-angle integration instead of a
RayOptics model. Figure numbers 3.3 and 3.4 are swapped relative to PLAN.md (trade matrix is 3.3, f-number
trade is 3.4) to follow order of appearance; scripts renamed to match. `tools/optpay` (T15) does not exist,
so all numbers come from the chapter scripts. Trade scores are engineering judgement with written evidence
(Table 3.3); the author should review them.


### Chapter 4 (from `analysis/CHANGES_ch04.md`)

### P1 Chapter 4 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/04_image_quality.md` (≈5 100 words): wave aberration and ray error, Seidel terms with
  spot sizes, longitudinal/lateral colour, distortion, RMS WFE/Strehl/Maréchal, WFE budget, Airy/OTF,
  obscuration (exact circle-overlap formula), sampling and aliasing, depth of focus by two criteria,
  thermal defocus, MTF across the field for the allocation. WE 4.1–4.4; 8 problems with answers.
- Scripts `ch04_diffraction.py`, `ch04_wfe_budget.py`, `ch04_focus.py`; numbers in `NUMBERS_ch04.md`;
  refinements in `EXTENSIONS_ch04.md`.
- Figures `fig_P1_04_1_seidel_spots`, `fig_P1_04_2_psf_mtf`, `fig_P1_04_3_defocus`, `fig_P1_04_4_mtf_field`.

**A-01.** Kept at 0.75 (not replaced): a 60.4 nm RMS allocation gives mean factors 0.82–0.88 and ≥ 0.757 at
the field edge in the allocation model, so 0.75 is a conservative, budget-backed value.

**Design-review finding P1-DR-04 (provisional).** Colour correction: a crown/flint achromat corrected at 443
and 865 nm leaves a 235 µm secondary spectrum (560 nm), 34 × the 443 nm quarter-wave DOF. Options:
(a) apochromatic lens (anomalous-dispersion glasses) as the supplier requirement; (b) per-band strip-filter
substrate thickness (≈745 µm difference); (c) stepped focal plane (incompatible with X-03). Proposed (a) with
(b) as fallback. Owners: P1 Ch. 4/8, lens supplier. Note: computed with assumed Sellmeier coefficients.

**Unresolved.** Glass data (Sellmeier, dn/dT, CTE) and metal CTEs are labelled assumptions: the open
catalogue page could not be fetched (approval unavailable). The next pass should verify them and add the
catalogue to SOURCES. prysm, POPPY and RayOptics are not installed; the pupil-function calculations are done
directly in NumPy and Fig. 4.4 evaluates the WFE allocation (a model lens), not a ray-traced prescription.


### Chapter 5 (from `analysis/CHANGES_ch05.md`)

### P1 Ch. 5 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/05_detectors.md` (about 7 500 words): silicon absorption and QE limits; FI/BI; CCD (CTE),
  CMOS, linear/multi-line/area formats, TDI; EMVA 1288 linear model and photon-transfer method; dark current
  vs temperature and the cooler; displacement damage, hot pixels, CTE loss; readout and ADC; detector
  requirement set (Table 5.5, DET-01 to DET-10). Worked examples 5.1–5.4; 8 problems with answers.
- Script `analysis/ch05_detector.py` (blocks D1–D9), output `.out`/`.json`; results in `NUMBERS_ch05.md`.
  The script asserts that its SNR and signals equal `00_baseline_check.json` H3.
- Figures: `fig_P1_05_1_si_qe`, `fig_P1_05_2_ccd_cmos`, `fig_P1_05_3_ptc`, `fig_P1_05_4_snr_regimes`,
  `fig_P1_05_5_dark_vs_T` (200 dpi, Montserrat from `design/docs/assets/fonts`, falls back to DejaVu Sans).
- New sources (in `SOURCES_ch05.md`): PVEDU-SI (silicon absorption, Green & Keevers data), EMBERGER2024
  (proton damage rate, arXiv:2406.19942). Both fetched and confirmed 2026-12-01.
- Interface values taken from D3 (`books/D3-space-environment/analysis/NUMBERS_ch08.md` 8-17, 8-19): 10 MeV-eq
  fluence 4.63 × 10⁹ cm⁻² and DDD 4.45 × 10⁷ MeV/g (3 yr, 2.5 mm Al).
- Doubling temperature 7 K adopted as an ASSUMPTION (checked against the generation law: 6.71 K at 258 K,
  8.11 K at 285 K); Chapter 12 uses the same value.

##### Plan deviations

- §5.4.2 discusses thermoelectric and Stirling coolers; the configuration classifies the EOSAT-1 cooler as
  Stirling-class (`tcs.yaml`), so the chapter follows it. The 15 W allocation question is left to Ch. 12
  (finding P1-DR-12a) to avoid a duplicate finding; Ch. 5 computes the input power the configured law needs
  per setpoint (11.14 W at −15 °C) and cross-refers.
- Problem 6 (hot-pixel rate from NIEL) replaced by the mean dark-current growth (no verified open hot-pixel
  model was available); hot pixels are treated qualitatively. A problem 8 (doubling temperature) was added.
- Worked example 5.4 uses an open current-related damage rate (EMBERGER2024) and a 1 MeV neutron NIEL taken as an
  ASSUMPTION (2.04 × 10⁻³ MeV cm²/g), because the Srour universal damage factor could not be verified openly.

##### Design-review findings (provisional IDs)

- **P1-DR-05a** — Detector technology and the long serial register. A single-port 8192-pixel CCD register needs
  CTI ≤ 1.23 × 10⁻⁶ for < 1 % charge loss; CTI 10⁻⁵ (plausible after displacement damage, to be tested) loses
  7.9 %. Options: four-port CCD with charge injection and proton test; CMOS multi-line (recommended unless a
  qualified CCD with published EOL CTI is found); extra shielding. Linked to open question Q4.

##### Cross-volume notes for the editor

- D3 §8.3.1 calls the EOSAT-1 FPA cooler "thermoelectric"; `tcs.yaml` (2026-08b) reclassified it as a
  Stirling-class machine at 23 % of Carnot. P1 follows the configuration.

No files outside `books/P1-optical-payloads/` were changed; no git commit. Housekeeping note: a shared scratch
directory (`/tmp/figgen`) used by another agent caused six stray `fig_S2_*.py` files to be generated in
`figures/scripts/` during this pass; they were deleted at once and no other volume's files were touched.


### Chapter 6 (from `analysis/CHANGES_ch06.md`)

### P1 Ch. 6 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/06_radiometry.md` (about 5 300 words): radiometric quantities, etendue, units; scene and TOA
  decomposition; reference radiances (Ltyp, Lhigh, Lmin, Lmax from IOCCG-13 Table 4.1, refetched and confirmed
  2026-12-01); camera equation by etendue and exact-cone routes; transmittance budget behind X-05; SNR,
  aggregation, NEΔL (IOCCG-1 targets); saturation and the short-dwell alternative; ADC gain; SNR vs solar
  zenith and latitude; 1σ uncertainty budget (Table 6.6). Worked examples 6.1–6.5; 7 problems with answers.
- Script `analysis/ch06_radiometry.py` (R1–R8), asserting equality with H3; `NUMBERS_ch06.md`.
- Figures: `fig_P1_06_1_signal_chain`, `fig_P1_06_2_ltyp`, `fig_P1_06_3_snr_aggregation`, `fig_P1_06_4_well_fill`.
- Chapter is below the plan's 8 000-word estimate (the plan itself suggested trimming Ch. 6 toward 7 000).

##### Corrections and findings

- **X-08 correction** (`EXTENSIONS_ch06.md`): the "2.7 × Ltyp(443)" saturation multiple is the Lmax fill in full
  wells; computed saturation is 3.52/2.23/4.80/19.57 × Ltyp. All bands stay linear above IOCCG-13 Lhigh
  (margin ≥ 1.45), which meets IOCCG-13 §4.8.1's no-saturation-below-Lhigh rule. Not raised as a DR because it
  is an internal correction of this volume's own extension.
- At 300 m the 443 nm NEΔL (0.075) misses even IOCCG-1's 0.05 minimum; at 1 km all bands meet the targets.
  Reported in text; no DR (consistent with the 1 km open-ocean requirement).
- The 560 nm band uses the 555 nm Ltyp; interpolation gives 3.1 % less (carried to Ch. 8).

##### Assumptions

- θref = 30° for Ltyp (Ch. 2 gives SZA 29.7° at the equator at equinox) with cos θs scaling; constant local
  time for the latitude band. Transmittance-budget terms and most uncertainty-budget terms are assumptions,
  labelled as such in the tables.

No new references; no files outside the volume changed; no git commit.


### Chapter 7 (from `analysis/CHANGES_ch07.md`)

### P1 Ch. 7 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/07_mtf_image_quality.md` (about 5 600 words): linear-systems view; component MTFs (diffraction,
  aberration allocation, detector, smear, Gaussian and sinusoidal jitter, defocus, electronics); ECSS-E-ST-60-10
  error indices; pointing error vs stability vs knowledge; the manual's attitude-quality table re-expressed;
  EOSAT-1 budget across/along at Nyquist; along-track oversampling; aliasing; allocations to S4/S1/S2
  (Table 7.3); MTF–SNR trade; slanted-edge method; verification through the life cycle. Worked examples
  7.1–7.5 (7.5 added: re-allocation for along-track 0.3); 8 problems with answers.
- Script `analysis/ch07_mtf_budget.py` (M1–M10), asserting equality with H4; `NUMBERS_ch07.md`.
- Figures: `fig_P1_07_1_mtf_budget`, `fig_P1_07_2_jitter`, `fig_P1_07_3_error_indices` (synthetic attitude
  history generated in the script rather than from `aocs_basic`, stated in the caption), `fig_P1_07_4_slanted_edge`.
- `tools/eo_imager` (`optpay` in TOOL_MAP) does not exist; the slanted-edge estimator is in the script and is
  the prototype for the tool's `edge_mtf` (validation case: 40-trial bias −0.020 on a known MTF of 0.328).
- A-01 kept at 0.75: Chapter 4's WFE budget (60 nm rms) gives mean ratios 0.82–0.88 and worst 0.725.

##### Design-review findings (provisional IDs)

- **P1-DR-07a** — Manual 06 §2.4 grades image quality by absolute attitude error but describes smear; 0.1° is
  895 m (26.8 GSD) displacement and no blur (blur needs ~0.09 °/s within a dwell). Options: replace with a
  stability criterion (≤ 0.01 °/s) plus a knowledge criterion (≤ 0.01°, 2.68 GSD) (recommended); relabel as
  geolocation grades; or annotate in O1 cards. This formalises `NUMBERS.md` discrepancy 9 / H6 finding.

No new references; no files outside the volume changed; no git commit.


### Chapter 8 (from `analysis/CHANGES_ch08.md`)

### P1 Ch. 8 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/08_spectral_design.md` (about 5 500 words): band rationale; EOSAT-1 vs IOCCG-1 channels and
  IOCCG-13 widths (IOCCG-1 band sets refetched and confirmed 2026-12-01); interference-filter angular shift with
  cone averaging; strip/butcher-block filters and the line-spacing derivation; filter wheels; dispersive
  spectrometers; spectral response and out-of-band leakage; band-to-band registration and its budget;
  polarisation sensitivity (IOCCG-13 §4.7.8, §4.8.4.2); band-width reconciliation. Worked examples 8.1–8.4;
  8 problems with answers.
- Script `analysis/ch08_spectral.py` (S1–S6, Sx); `NUMBERS_ch08.md`.
- Figures: `fig_P1_08_1_bands`, `fig_P1_08_2_filter_shift`, `fig_P1_08_3_fpa_layout`, `fig_P1_08_4_filter_layouts`.
- New EOSAT-1 values in `EXTENSIONS_ch08.md`: line spacing 165 µm (30 px), filter gap 0.30 mm, dead zone 50 µm,
  edge CRA ≤ 5°, 865 nm blocking ≤ 1.3 × 10⁻⁴ over 400–700 nm.

##### Plan deviations

- Fig 8.4 compares EOSAT-1 strip filters, a Dove-class split frame, a SuperDove-class butcher block and a
  filter wheel; HawkEye is not drawn because its focal-plane filter arrangement was not verified in an open
  source this pass (HawkEye appears in the text only with its verified band range and GSD).
- WE 8.2 uses a 5° edge CRA allowance (assumed) alongside Ch. 3's telecentric model (0°) and the
  non-telecentric 14.93° case. Cone-mean shifts differ from Ch. 3's script by ≤ 0.2 nm (different pupil sampling).

##### Findings

- **P1-DR-08a** — Band widths: manual 20/35/30/40 nm vs `payload_basic.py` 20/20/20/40 nm; with 35 nm the green
  band reaches 10.5 nm into the 567–637 nm water-vapour band (IOCCG-1). Options: adopt manual widths in the
  simulator; adopt model widths in the manual (SNR 1 km 2943 / 2115, still ≥ spec); 20 nm green with 30 nm red
  (recommended). Formalises `NUMBERS.md` discrepancy 3 / X-06.
- Design result (not a baseline problem): a 0.1 % visible leak in the 865 nm filter gives a 6.4 % ocean
  radiance error while meeting IOCCG-13's "< 1 % of total response" metric; blocking requirement added.
- Registration needs GPS altitude in processing (TLE-only altitude gives 0.213 px > 0.2 px goal).

No files outside the volume changed; no git commit.


### Chapter 9 (from `analysis/CHANGES_ch09.md`)

### CHANGES — Chapter 9 (Ocean colour from a small satellite)

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/09_ocean_colour.md` (about 7 200 words): learning objectives, §9.1–9.7 per PLAN.md, three
  worked examples (WE 9.1 NIR noise through atmospheric correction; WE 9.2 glint fraction of the swath; WE 9.3
  aggregation for front detection), three tables, four figures, summary, nine problems with answers.
- Scripts: `analysis/ch09_instrument.py` (shared EOSAT-1 instrument model for Ch. 9–11; reproduces H1–H3
  exactly), `analysis/ch09_ocean_colour.py`, `analysis/ch09_glint.py`. Numbers in `analysis/NUMBERS_ch09.md`.
- Figures: `fig_P1_09_1_lw_noise_vs_snr`, `fig_P1_09_2_ac_noise`, `fig_P1_09_3_glint`, `fig_P1_09_4_resolution_snr` (glint and resolution swapped from the plan order to follow the text).
- Plan deviations: Fig 9.1 is a noise-versus-SNR chart in place of the TOA-components bar chart (no verified open
  source for per-component TOA radiances was available; IOCCG-13 gives only the water-leaving share). Fig 9.3 is a
  glint map in place of a HawkEye Level-2 image (redistribution not cleared; the SeaDAS exercise in §9.7 uses the
  data from NASA directly). WE 9.4 (glint window) is merged into WE 9.2. Script names follow the `chNN_` pattern.
- No new references; Cox–Munk glint statistics are attributed through the KAY2009 review. The solar irradiance ratio
  uses a 5772 K blackbody (stated as an assumption; the TSIS-1 spectrum remains unverified).
- Cross-check with Chapter 2: `ch02_sun_glint.out` gives the same minimum glint angles (12.1, 12.8, 6.2 deg, east
  side). Note for the Chapter 2 author: PLAN.md WE 2.4 expected the glint "west of nadir"; both scripts place it east
  of the track for the 10:01 ascending node.

##### Design-review findings (provisional numbers; the last agent renumbers)

- **P1-DR-31** Single NIR band for atmospheric correction (IOCCG-13 §4.8.1 requires two). Aerosol exponent error
  0.5 gives a 30.7 % error in Lw(443). Options: fifth band; external aerosol type; restrict claims to fronts and
  relative indices. Recommended: relative/front products as baseline, external aerosol for absolute products, fifth
  band as a change request.
- **P1-DR-32** Glint covers 37–54 % of the daylit swath at 5 m/s (east side) with no imaging roll and a 10:01 node.
  Options: westward roll; flag and NIR-based deglint; seasonal/latitude target planning. Recommended: flag + planning;
  roll to be assessed with S4.
- **P1-DR-33** Diffraction alone puts 1.53 % of Lw(443) into water 3 km from a cloud at Lmax; 1 % reached at 4.59 km;
  correction hampered by cloud saturation (X-08, Q3). Recommended: 5 km cloud buffer; carry into Q3.


### Chapter 10 (from `analysis/CHANGES_ch10.md`)

### CHANGES — Chapter 10 (Calibration: pre-flight, on-board and vicarious)

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/10_calibration.md` (about 6 800 words): §10.1–10.6 per PLAN.md, six worked examples (dark
  statistics and COM-011 limits; lunar geometry; simulator calibration sequence; desert well fill; vicarious
  match-ups; pre-flight budget), two tables, five figures, summary, nine problems with answers.
- Script `analysis/ch10_calibration.py`; numbers in `analysis/NUMBERS_ch10.md`; proposed extensions in
  `analysis/EXTENSIONS_ch10.md` (X-09a–d).
- Figures: `fig_P1_10_1_cal_equation`, `fig_P1_10_2_preflight_setup`, `fig_P1_10_3_cal_state_machine`,
  `fig_P1_10_4_desert_fill` (additional to the plan), `fig_P1_10_5_uncertainty`.
- Plan deviations: WE numbering expanded from four to six; the trend-detection problem is worked in §10.5.1.
  Lunar irradiance models (ROLO) are not cited because the reference is unverified; IOCCG-14 carries the method.
- Consistent with Chapter 5: dark doubling temperature 7 K, dark shot noise 0.9 e⁻ (ch05 D4). Uses Chapter 8's
  band-line spacing (30 px, 34.7 lines, 1.94 px cross-track offset per band step).

##### Design-review findings (provisional numbers)

- **P1-DR-34** COM-011 Step 8 linearity set (1/2/4 ms) saturates over a 0.40-reflectance desert: 560 and 665 nm at
  2 ms, three bands at 4 ms. Options: 0.35/0.7/1.4 ms; ND filter (0.36); lamp steps; darker site. Recommended:
  0.35/0.7/1.4 ms plus lamp-step linearity in flight. Supports Q3.
- **P1-DR-35** COM-011 Step 4 dark limits (std < 10 DN = 97.7 e⁻, 3.9 × read noise; mean < 100 DN tests an undefined
  pedestal) do not test the detector. Recommended: relative limits from pre-flight PTC values, fixed limits kept as
  gross screens. Card change belongs to O1.
- **P1-DR-36** One ocean vicarious site at 5 % per match-up gives 0.85 % after 3 years; 0.5 % needs 8.6 years.
  Recommended: cross-calibration with a large mission plus a stated ~1 % absolute specification; more sites where
  possible.
- **P1-DR-37** Lunar scan needs a constant-rate manoeuvre that `aocs.yaml` does not list (INERTIAL holds attitude,
  SLEW is not rate-regulated across a target). Recommended: interface requirement to S4.


### Chapter 11 (from `analysis/CHANGES_ch11.md`)

### CHANGES — Chapter 11 (The payload data chain and compression)

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/11_data_chain.md` (about 5 800 words): §11.1–11.6 per PLAN.md, four worked examples
  (compression of synthetic scenes; packet/CFDP overhead; strips per day; a product set that closes the budget),
  three tables, four figures, summary, eight problems with answers.
- Script `analysis/ch11_data_chain.py` (fixed seed); numbers in `analysis/NUMBERS_ch11.md`; proposed extensions in
  `analysis/EXTENSIONS_ch11.md` (X-10 4 MiB product definition for Q6, X-11 default near-lossless m = 1, X-12
  SpaceWire rate, A-11 packet assumption).
- Figures: `fig_P1_11_1_data_chain`, `fig_P1_11_2_rate_distortion`, `fig_P1_11_3_packets`, `fig_P1_11_4_data_budget` (order follows the text).
- Plan deviations: compression ratios are computed with an own simplified CCSDS 121 coder and entropy estimates on
  synthetic scenes from the instrument model, because `libaec` is not installed and `tools/eo_imager` and
  `tools/ccsds123_lab` do not exist (TOOL_MAP.md is a plan only). No ratio is taken from BLANES2019. A §11.1.3 on time
  tags and ancillary data was added.
- Uses the series baseline clock drift (12 ppm) and O1 contact statistics (5.6 h/day, 42.5 passes ≥ 10°, standard day).

##### Design-review findings (provisional numbers)

- **P1-DR-38** Stated compression ratios (manual 6:1–8:1 over ocean; simulator 3.5) exceed lossless capability
  (ocean ≈ 2.0–2.2, land 1.6–1.7, saturated cloud ≤ 3.4). 3.5 implies a near-lossless limit of 2–4 DN; 6–8 needs
  ≈ 8 DN (26.5 % SNR loss at 865 nm). Recommended: default near-lossless m = 1 (ratio 2.8, 0.26 % SNR loss at 443 nm),
  correct the manual table; larger limits for quick-looks only.
- Proposal for open question Q6 (not a finding): define the 4 MiB image as a 300 m four-band aggregate of
  150 km × 273 km (X-10).


### Chapter 12 (from `analysis/CHANGES_ch12.md`)

### P1 Ch. 12 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/12_thermal_structural_contamination.md` (about 8 100 words): thermal interface of the cooled FPA
  (chain, readiness vs limits, dark signal vs temperature, cooler authority law, physical cold stage), lens-barrel
  thermal defocus and athermalisation, mount architecture, first mode and loads (with `tools/testlevels`),
  line-of-sight stability, contamination (film model, outgassing screening, decontamination), stray light and
  baffle sizing, payload ICD (Table 12.5, 17 entries). Worked examples 12.1–12.4; 8 problems with answers.
- Scripts: `ch12_thermal_interface.py`, `ch12_defocus.py`, `ch12_contamination.py`, `ch12_baffle.py`,
  `ch12_structure.py`, `ch12_problems.py`; results in `NUMBERS_ch12.md`.
- Figures: `fig_P1_12_1_fpa_chain`, `fig_P1_12_2_cooler_authority`, `fig_P1_12_3_defocus_T`, `fig_P1_12_4_baffle`.
- Plan deviations: Fig 12.4 is the cooler-authority curve instead of an ICD table-figure (the ICD is a Markdown
  table, Table 12.5, which is easier to read and maintain); worked examples renumbered in order of appearance
  (WE 12.3 first mode, WE 12.4 contamination); figures renumbered in order of first mention.
- Doubling temperature aligned with Ch. 5 (7 K). Imager temperatures taken from S2 NUMBERS_ch08 (I3–I5): if S2
  changes them, rerun `ch12_thermal_interface.py` and `ch12_defocus.py`.
- Extensions proposed in `EXTENSIONS_ch12.md` (X-01 refinement, X-12a to X-12d).

##### Design-review findings (provisional IDs; final IDs in Appendix F)

- **P1-DR-12a** — The 15 W cooler allocation and its Stirling classification rest on the FPA zone's lumped
  parasitic conductance UA = C/τ = 0.833 W/K. A physically isolated cold stage leaks ~2.3 × 10⁻³ W/K (0.05 W/K
  with ×22 allowance); a thermoelectric cooler then needs 4.81 W with driver. Options: keep as teaching
  abstraction (recommended for the simulator), re-derive the FPA zone and reduce the allocation to ~5 W (hardware
  baseline), or keep 15 W as an EOL allocation. Related: S2-DR-07 (lifted heat not routed).
- **P1-DR-12b** — A titanium barrel (Ch. 4's choice) does not hold focus over S2's predicted imager range
  +10.9…+37.9 °C: 0.405 µm/K, 5.46 µm at ±13.5 K vs a 5.31 µm thermal remainder (Ch. 12 budget) or ±8.6 K allowed by
  Ch. 4's half-DoF allocation. Options: lens–barrel residual ≤ 4.66 ppm/K as a supplier requirement (recommended);
  narrow the imager range (S2); focus mechanism (not recommended). κ aligned with Ch. 4 WE 4.4 (3.81 ppm/K).
- Cross-volume, not raised here: the imager-node limit for cooler margin (+16.5 °C imaging) and hot-case loss of
  FPA regulation are owned by S2 (S2-DR-11, S2-DR-17); Chapter 12 cites them.

No new references; no files outside the volume changed; no git commit.


### Chapter 13 (from `analysis/CHANGES_ch13.md`)

### P1 Ch. 13 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/13_optical_ait.md` (about 6 400 words): lens assembly and centring, focusing and the depth of
  focus; MTF, radiometric (EMVA 1288 photon transfer), spectral and geometric tests; vibration and TVAC with
  optical checks (levels from `tools/testlevels`); contamination control during test; verification matrix tied
  to Ch. 1 PLR-01…12 and the Ch. 12 ICD; test reports; university test facilities. Worked examples 13.1 (bench
  MTF and collimator removal), 13.2 (photon-transfer plan), 13.3 (focus through TVAC), 13.4 (verification
  matrix); 8 problems with answers.
- Scripts: `ch13_test_uncertainty.py`, `ch13_ptc_plan.py`, `ch13_problems.py`; results in `NUMBERS_ch13.md`.
- Figures: `fig_P1_13_1_through_focus`, `fig_P1_13_2_mtf_bench`, `fig_P1_13_3_tvac_focus`, `fig_P1_13_4_test_flow`.
- Plan deviations: Fig 13.4 (verification matrix excerpt) replaced by the test-flow figure and the matrix is a
  Markdown table (Table 13.2); Fig 13.1 is the through-focus MTF curve; worked examples renumbered in order of
  appearance. The bench MTF requirement is derived from PLR-08 (0.2 incl. smear and jitter) as 0.2919 static.
- EMVA 1288 R4.0 Linear clauses (≥ 50 exposure steps, image pairs, 0–70 % gain regression, 5–95 % linearity)
  confirmed by WebFetch of the document already in SOURCES.md (no new reference).
- No design-review findings raised. No files outside the volume changed; no git commit.


### Chapter 14 (from `analysis/CHANGES_ch14.md`)

### P1 Ch. 14 — Changes

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/14_commissioning_handover.md` (about 6 800 words): power-on and outgassing period, cooler start
  and margin baseline, first light as an end-to-end test, acceptance criteria for COM-009/010/012/011; on-orbit
  dark, SNR, MTF, geolocation, registration and site radiometry; trending; readiness gates and limits, imaging
  planning rules, a proposed FDIR rule for loss of FPA regulation; lessons from HawkEye, OLI and MSI. Worked
  examples 14.1–14.4; 8 problems with answers.
- Scripts: `ch14_onorbit_snr.py`, `ch14_geolocation.py`, `ch14_constraints.py`, `ch14_problems.py`; results in
  `NUMBERS_ch14.md`. Trend statistics agree with Ch. 10 §10.5.1 (31 months, 0.193 %/yr after 3 years).
- Figures: `fig_P1_14_1_commissioning`, `fig_P1_14_2_trend`, `fig_P1_14_3_constraints`.
- Ch. 10 findings on COM-011 (dark limits, desert saturation, lunar scan) are cited, not duplicated.

##### Design-review findings (provisional IDs; final IDs in Appendix F)

- **P1-DR-14a** — Manual 06 §3.2/§7.1 allow imaging in AOCS NOMINAL or FINE with attitude error < 0.5°
  (4476.9 m, 134 GSD); the payload model refuses a capture unless FINE_POINT with total error < 0.05° (447.7 m),
  as COM-012 states. Recommendation: align the manual with the capture gate. Related to P1-DR-07a (Ch. 7).

No new references; no files outside the volume changed; no git commit.

#### 2026-12-01 — Pass 1 (last agent of the volume): front matter, appendices, back matter, register

- Waited for all chapter files (01–14) and read every `CHANGES_ch*.md` and `EXTENSIONS_ch*.md`.
- Wrote `chapters/00_front_matter.md` (title page, How to Use This Book, EOSAT-1 and its imager, numbers,
  conventions, Using This Book with the C2O Tools), `91_appendix_a_baseline.md` (configuration values,
  series values, extensions with final IDs X-10…X-16 and A-03…A-05, 13 inconsistencies),
  `92_appendix_b_derivations.md` (14 derivations with checks), `93_appendix_c_tools.md` (software used,
  `testlevels`, validation cases for the unbuilt T15/eo_imager tool with this volume's script results),
  `94_appendix_d_glossary.md`, `95_appendix_e_open_data.md`, `96_appendix_f_design_review_register.md`
  (plan deviation: a sixth appendix, as S2 did, for the register), `99_back_matter.md` (modelled on O1).
- Register: 17 final findings P1-DR-01…17; Ch. 2's P1-DR-01 and Ch. 9's P1-DR-32 (glint) merged as P1-DR-03.
  Chapter texts keep provisional IDs; Appendix F gives the mapping and the safe replacement order for a global
  editor pass (not applied to other agents' chapters, which this agent may not edit).
- Reconciliations made in Ch. 12–13: doubling temperature 7 K (Ch. 5); lens focal coefficient 3.81 ppm/K from
  Ch. 4's singlet (new finding P1-DR-12b → P1-DR-16: titanium barrel narrowly fails S2's imager range; Ch. 4's
  ±8.6 K lens requirement against S2's ±13.5 K); front element 56.3 mm from Ch. 3's layout (baffle lengths
  updated); bench MTF requirement derived from Ch. 1 PLR-08 and Ch. 7 smear/jitter (0.2919); verification
  matrix rows keyed to PLR-01…12; on-orbit trend 31 months matches Ch. 10.
- Open for the editor: chapter-title capitalisation differs between chapters (Ch. 1–8 title case, Ch. 9–14
  sentence case); provisional DR IDs in chapter texts; extension IDs to merge into EOSAT1_EXTENSIONS.md.

## 2026-12-03 — Independent review and integration

See `REVIEW.md`. All 47 analysis and 57 figure scripts rerun from a clean shell (all pass, outputs identical);
`sys.dont_write_bytecode` added to scripts that import from outside the volume; 17 independent recomputations
agree; final finding IDs P1-DR-01…17 applied in all chapters; worked examples renumbered in Chapters 4–7; figures
6.1 and 7.1 moved to their first reference; headings, worked-example, problem and finding formats harmonised;
"Sources cited" sections added to every chapter; three sources added (RD50-NIEL, IAU-B3, ECSS-E-ST-70-41);
per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES merged; PLAN.md updated to the book as written; style scan
59 → 41 hits (remainder factual counts and proper names); technical corrections listed in REVIEW.md §8.

## 2026-12-04 — Cooler technology specified (closes L1-DR-10)

`sim/configs/eosat1/subsystems/payload.yaml` now states `fpa_cooler_type: thermoelectric` (edit E8 of `docs/compliance/CGP_EXPORT_REVIEW.md`). This adopts the cooler class of P1-DR-15 option (b) for the hardware and keeps the 15 W, 23 %-of-Carnot law of `tcs.yaml` as the simulator's teaching abstraction. A US-origin mechanical cryocooler would have been USML XV(e)(4) and so a controlled good in Canada. Edited: Chapter 5 §5.4.2 (one paragraph), Chapter 12 P1-DR-15 (status line), Appendix A (new row), Appendix F (P1-DR-15 status). No number changed; `book.md` was not rebuilt.

## 2026-12-15 — GenCube review, findings P1-101 to P1-106 and the shared legal notice

Applied from `research/15d_books_V1_V2_L1_L2_P1_P2_O1.md` under the change brief of 15 December 2026. English only (no French copy of this draft volume exists).

- **Notice (P1-105, ruling 2).** Front matter: new "Regulatory statements" paragraph with the shared legal notice between `<!-- legal-notice:v1 -->` markers.
- **P1-105, P1-106.** §1.5.4 extended: no size or resolution threshold, 180 days, dependence on the ITU and ISED filings, the question of any Earth-sensing camera put to GAC; the payload's own export entry (ECL 5504.2.d) and what it means for datasheets and shipments, with pointers to L1 Chapters 7 and 8.
- **P1-101 (missing).** New §1.5.5 "The camera as a purchased unit": supply, control, data and mounting interfaces, document status, no vendor pin table.
- **P1-102 (check, taught as a finding).** `eps.yaml` and `payload.yaml` state no voltage for the payload line. New finding **P1-DR-18** (§1.5.5, Appendix F): the imager's supply rail is not defined. The 5 V figure comes from a sister product's 2020 datasheet and is marked to be confirmed for the TriScape100. Configuration unchanged.
- **P1-103 (check).** §11.1.2: SpaceWire no longer called the usual choice for this class; LVDS as the catalogue default and the camera-and-sink pairing rule added.
- **P1-104 (missing).** §2.6: the star tracker accuracy assumption stated with its export status (ECL 1-7.A.4; L1-DR-11); new Table 2.6 with a 30/200 arcsec tracker and with no tracker; registration to ground control as the alternative; caution on vendors' pointing figures. `analysis/ch02_geometry.py` gains the variants block; rerun (existing values unchanged apart from last-digit floating-point differences in the JSON). NUMBERS.md and `analysis/NUMBERS_ch02.md` updated.

To be confirmed: the TriScape100's supply voltage and interface options against its own datasheet; the sigma level and axis convention of any tracker figure used in place of the Table 2.6 assumptions. Not done: Chapter 7's stability budget for a bought attitude unit; the Chapter 12 ICD has no supply-rail row yet (P1-DR-18 points to it); the second, GenCube-built example (ruling 8).
- **Second pass, 15 December: the supply-rail row.** Table 12.5 gains ICD-EL-01 (payload to EPS: the regulated 5 V rail the camera of the reference family asks for, to be confirmed for the TriScape100, against a configuration that defines no payload rail), with a paragraph after the table that explains the open entry and names the two parallel findings of the series taught under ruling 1 (S-band transceiver 11 to 28 V, thruster 12 to 28 V, against the 24.0 to 33.6 V bus; S8-DR-24, S3-DR-28, S3-DR-29). Appendix F row P1-DR-18 points to the entry. No number added; no script changed.

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **P1-DR-19.** Appendix F: D2 carries a 5.0 V imager rail as a registered interface value while P1-DR-18 finds none defined (with D2-DR-24). Chapter text unchanged.
