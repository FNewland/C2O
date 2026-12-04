# P1 — *Optical Payloads*: chapter plan

Volume P1 of the open space book series (CC BY 4.0). Author and editor: Franz Newland. Plan drafted
2026-12-01 (pass 0). Sources are keyed to `SOURCES.md`, numbers to `NUMBERS.md`, extensions to
`EOSAT1_EXTENSIONS.md`, software to `TOOLS.md`.

## Purpose and audience

*Optical Payloads* teaches a reader who knows basic spacecraft design (D1, *Concurrent Spacecraft
Design*) to specify, design, analyse, calibrate, test and hand over a visible/near-infrared imaging
instrument for a small satellite. It is written for final-year undergraduates, graduate students and
early-career engineers joining a payload team, and for systems engineers who must judge a payload
supplier's numbers.

The book follows one instrument from mission need to operations: EOSAT-1's four-band ocean-colour
pushbroom imager (443/560/665/865 nm; 8192 px × 5.5 µm on an 84.5 mm focal length; 33.4 m GSD and a
273 km swath at 513 km). The simulator fixes the instrument's geometry, power, thermal behaviour,
modes and data handling; the book designs the rest (aperture, optical form, detector, filters,
calibration, image-quality budget) as declared extensions, so the reader sees a complete instrument
whose every number can be rerun.

Each chapter derives the equations a payload engineer uses, works them on EOSAT-1, states how the
result is verified, and ends with problems. Wide-field multispectral imaging in the VNIR is the
core; high-resolution telescopes, hyperspectral spectrometers and thermal-infrared instruments are
treated where they change a method, so the reader can carry the methods to them.

**Scope boundaries.** RF and SAR payloads are P2. Detailed attitude control (S4), thermal design (S2),
structures (S1), data handling (S6/S7) and the downlink (S8, O2) are taken as interfaces. Ground
processing to geophysical products is covered as far as the instrument must support it (atmospheric
correction, calibration, aggregation); ocean science is not taught.

**Shape.** 14 chapters in four parts plus six appendices (A–F), about 117 500 words in the pass-0 estimate; the edition as written has about 102 000 words (see "The plan as written" at the end).

- Part I — From mission need to instrument requirements (Ch. 1–2)
- Part II — Designing the instrument (Ch. 3–9)
- Part III — Calibration and data (Ch. 10–11)
- Part IV — Building, testing and flying it (Ch. 12–14)
- Appendices A–F

Figures: `figures/scripts/fig_P1_<ch>_<n>_<slug>.py` writes `figures/out/fig_P1_<ch>_<n>_<slug>.png`.
Analysis: `analysis/<ch>_<topic>.py`, each writing its numbers to `NUMBERS.md` tables via JSON.

---

## Part I — From mission need to instrument requirements

### Chapter 1 — The optical payload in the mission

Estimated 6 500 words.

**Learning outcomes.** The reader will be able to:
1. Trace an Earth-observation need through a science traceability matrix to instrument requirements on GSD, swath, revisit, bands, SNR, MTF and radiometric accuracy.
2. Write verifiable instrument requirements with their verification method (ECSS-E-ST-10-02 I/A/R/T).
3. Place an instrument in the space of flown imagers (HawkEye, Dove/SuperDove, OLI, MSI, OCI) by GSD, swath, bands and SNR and explain the trade each made.
4. Identify which payload numbers drive which platform budgets (pointing, power, thermal, data).

**Outline.**
- 1.1 What an optical payload has to deliver
  - 1.1.1 From user need to measurement
  - 1.1.2 Spatial, spectral, radiometric and temporal resolution
  - 1.1.3 The instrument as a measuring device: accuracy, precision, stability
- 1.2 The science traceability matrix
  - 1.2.1 Objectives, measurements, instrument requirements
  - 1.2.2 EOSAT-1's ocean-current objective as an STM
- 1.3 The requirements an imager carries
  - 1.3.1 Geometric: GSD, swath, revisit, geolocation
  - 1.3.2 Spectral: centres, widths, out-of-band, registration
  - 1.3.3 Radiometric: SNR at reference radiance, dynamic range, absolute and relative accuracy
  - 1.3.4 Image quality: MTF at Nyquist, stray light
  - 1.3.5 Writing them so they can be verified
- 1.4 Flown instruments as reference points
  - 1.4.1 Large ocean-colour sensors (OCI) and their requirements
  - 1.4.2 Land imagers (OLI, MSI)
  - 1.4.3 CubeSat imagers (HawkEye, Dove, SuperDove, TriScape100)
- 1.5 What the payload asks of the platform
  - 1.5.1 Pointing and stability
  - 1.5.2 Power, thermal and mass
  - 1.5.3 Data volume and downlink
  - 1.5.4 Licensing of an imaging system (Canada)
- 1.6 EOSAT-1's imager: what is fixed and what this book designs

**Worked examples.**
- WE 1.1 EOSAT-1 instrument requirement set. Inputs: `mission.yaml: payload.bands = [443, 560, 665, 865]`; `payload.yaml` geometry (8192, 5.5 µm, 84.5 mm); `orbit.yaml: altitude_km = 513`; IOCCG-13 Table 4.1 SNR-spec and §4.8.2.2 resolution targets. Method: build the STM row by row; assign verification methods. Check: every requirement has a method and a source.
- WE 1.2 SpaceCDF first cut against the configured instrument. Inputs: `spacecdf_common.physics.payload_sizing.native_gsd_m(513, 5.5, 84.5)` and `camera_geometry`. Method: compare to H1 (33.39 m, 273.5 km). Check: identical, because 2h·tan(atan(Np/2f)) = N·GSD exactly; both differ from the spherical-Earth 274.3 km.

**Figures.**
- Fig 1.1 STM for EOSAT-1 — table-figure drawn by `fig_P1_01_1_stm.py` from a YAML STM in `figures/data/stm_eosat1.yaml`.
- Fig 1.2 GSD versus swath of flown imagers (log–log) with EOSAT-1 marked — `fig_P1_01_2_gsd_swath.py`, data from SOURCES entries HAWKEYE, OCI, PLANET-SPECS, SIMERA-TS100, KNIGHT2014, GASCON2017 in `figures/data/flown_imagers.csv` (each row cited).
- Fig 1.3 Payload-to-platform requirement flow (block diagram) — `fig_P1_01_3_flowdown.py` (matplotlib boxes).

**Analysis scripts.** `analysis/01_requirements.py` (STM numbers, comparator table).

**Problems (ideas).**
1. Write five verifiable requirements for EOSAT-1's 865 nm band and give each a verification method.
2. Convert HawkEye's GSD and EOSAT-1's GSD into the pixel count needed for a 1 km product.
3. Which flown imager in Fig. 1.2 would meet the IOCCG coastal 300 m target with the fewest pixels, and why?
4. A user asks for 10 m GSD over the same swath; compute the pixel count and comment on feasibility in 6U.
5. Identify three platform requirements that follow from a 33 m GSD and 0.1 px jitter allocation.
6. Read the RSSSA table of contents and list which instrument facts a licence application would need.

**Sources.** IOCCG-1, IOCCG-13, PACE-SDT, OCI, HAWKEYE, PLANET-SPECS, SIMERA-TS100, KNIGHT2014, GASCON2017, ECSS-E-ST-10, ECSS-E-ST-10-02, NASA-SEH, NASA-SOA2026, CDS-R14.1, RSSSA.

### Chapter 2 — Imaging geometry, coverage and revisit

Estimated 7 000 words.

**Learning outcomes.**
1. Derive nadir and off-nadir GSD and swath on a spherical Earth and quantify the flat-Earth error.
2. Compute the velocity-matched line rate of a pushbroom, including Earth rotation, and the along-track sampling that follows from a fixed line rate.
3. Compute revisit and access for a swath from a Sun-synchronous orbit, analytically and by ground-track simulation, and explain repeat cycles.
4. Compute solar zenith and sun-glint geometry along the track and turn them into imaging constraints.
5. Compare pushbroom, whiskbroom and framing (step-stare) acquisition geometries.

**Outline.**
- 2.1 Acquisition geometries
  - 2.1.1 Framing (step-and-stare)
  - 2.1.2 Pushbroom
  - 2.1.3 Whiskbroom and scanners
- 2.2 Ground sampling
  - 2.2.1 IFOV, GSD and the flat-Earth approximation
  - 2.2.2 Spherical Earth: swath, edge GSD, slant range
  - 2.2.3 Off-nadir viewing and the bow-tie
- 2.3 The pushbroom in motion
  - 2.3.1 Ground speed and line rate
  - 2.3.2 Earth rotation, yaw steering and band-to-band timing
  - 2.3.3 Square pixels, oversampling and EOSAT-1's 244 Hz
- 2.4 Coverage and revisit
  - 2.4.1 Coverage fraction and mean revisit
  - 2.4.2 Repeat cycles and sub-cycles
  - 2.4.3 Ground-track simulation
  - 2.4.4 Cloud and the effective revisit
- 2.5 Illumination geometry
  - 2.5.1 Solar zenith along a Sun-synchronous orbit
  - 2.5.2 Sun glint
  - 2.5.3 Imaging windows and the planner's solar-elevation gate
- 2.6 Geolocation and pointing knowledge

**Worked examples.**
- WE 2.1 EOSAT-1 GSD and swath at 503/513/530 km. Inputs: `payload.yaml` (8192, 5.5 µm, 84.5 mm), `orbit.yaml` altitude range 503–530 km (comment), `earth_radius_km = 6371`. Method: flat and spherical formulae. Result (513 km): 33.39 m, 273.5 / 274.3 km, edge GSD 36.1 m (H1). Check: manual 06 §2.2 values.
- WE 2.2 Line rate and sampling. Inputs: GM, r = 6884 km, `line_rate_hz = 244`. Method: v_g = √(GM/r)·Re/r; f_line = v_g/GSD. Result: 210.9 Hz matched, oversampling 1.157, 28.9 m along-track samples (H2). Check: Earth-rotation correction 1.1 % at the equator.
- WE 2.3 Equatorial revisit. Inputs: swath 274.3 km, 15.24 rev/day (`orbit.yaml: tle_line2`), 97.39°. Method: coverage fraction and simulation. Result: 9.40 d / 9.39 d mean, 4 d median, 21 d longest gap, 25-day repeat (H5). Check: two methods agree; 4 + 21 = 25.
- WE 2.4 Glint-free window. Inputs: LTAN ≈ 10:01 (O1 NUMBER_LOG), `planner.yaml: default_min_solar_elevation_deg = 10`. Method: specular angle along the ascending pass. Result: computed in `analysis/02_geometry.py`. Check: glint centre lies on the solar principal plane, west of nadir for a 10:00 LTAN pass in the northern hemisphere summer (sign check).
- WE 2.5 Geolocation from pointing. Inputs: `aocs.yaml FINE_POINT pointing_sigma_deg = 0.007`. Result: 62.7 m (1.88 GSD) (H6). Check: small angle vs tangent.

**Figures.**
- Fig 2.1 Pushbroom, framing and whiskbroom sketches — `fig_P1_02_1_acquisition_modes.py` (schematic).
- Fig 2.2 Spherical-Earth swath geometry with EOSAT-1 numbers — `fig_P1_02_2_swath_geometry.py`.
- Fig 2.3 Cross-track GSD across the swath (flat vs spherical) — `fig_P1_02_3_gsd_across.py`, data from `analysis/02_geometry.py`.
- Fig 2.4 Revisit-gap histogram at the equator and mean revisit vs latitude — `fig_P1_02_4_revisit.py`, data from `analysis/02_revisit.py` (extends H5).
- Fig 2.5 Solar zenith and glint angle along one day pass, solstices and equinox — `fig_P1_02_5_sun_glint.py`, orbit from `sim/tools/orbit_tools.py` at the `orbit.yaml` TLE.

**Analysis scripts.** `analysis/02_geometry.py`, `analysis/02_revisit.py`, `analysis/02_sun_glint.py`.

**Problems.**
1. Derive the edge-of-swath GSD formula and evaluate it for a 40° FOV at 513 km.
2. At what altitude would EOSAT-1's 244 Hz give square pixels?
3. Show that the band-to-band delay of a four-line focal plane causes a cross-track offset through Earth rotation; size it for 100 µm line spacing.
4. Compute the revisit at 45° N with the simulation and explain the change from the equator.
5. With 70 % cloud cover, independent day to day, estimate the expected wait for a clear view at the equator.
6. Find the roll angle that would halve the equatorial revisit and the GSD at the far edge of the rolled swath.
7. Express a 1 km geolocation requirement as a pointing-knowledge requirement.

**Sources.** OPENSTAX-UP3, KAY2009, HAWKEYE, ECSS-E-ST-60-10 (error indices for geolocation); O1 NUMBER_LOG (LTAN); `orbit.yaml`, `planner.yaml`.

---

## Part II — Designing the instrument

### Chapter 3 — First-order optical design

Estimated 7 500 words.

**Learning outcomes.**
1. Size a telescope from GSD, swath and SNR: focal length, f-number, aperture, field and image size.
2. Use paraxial optics (thin lens, matrices, stops and pupils, telecentricity) to lay out an imager.
3. Compare refractive, catadioptric and reflective (Cassegrain, TMA) forms for a given field and focal length.
4. Run a weighted trade with sensitivity analysis and record the decision.

**Outline.**
- 3.1 From requirements to first-order parameters
  - 3.1.1 Focal length from GSD and pixel pitch
  - 3.1.2 Field of view from swath
  - 3.1.3 f-number from SNR, diffraction and depth of focus
- 3.2 Paraxial optics for instrument engineers
  - 3.2.1 Thin lenses and ray-transfer matrices
  - 3.2.2 Aperture stop, entrance and exit pupils
  - 3.2.3 Chief rays, telecentricity and filter incidence
  - 3.2.4 Vignetting and relative illumination (cos⁴)
- 3.3 Telescope forms
  - 3.3.1 Refractive lenses and their field
  - 3.3.2 Two-mirror telescopes and their field limit
  - 3.3.3 Three-mirror anastigmats
  - 3.3.4 Catadioptric options
- 3.4 The EOSAT-1 lens trade
  - 3.4.1 Candidates and criteria
  - 3.4.2 Scoring and sensitivity
  - 3.4.3 The selected form [X-01]
- 3.5 The f-number trade [X-02]
- 3.6 Packaging in the 6U envelope

**Worked examples.**
- WE 3.1 First-order EOSAT-1 lens. Inputs: f = 84.5 mm, image line 45.056 mm (`payload.yaml`), N = 2.8 [X-02]. Result: D = 30.2 mm, FOV 29.856°. Check: FOV matches `geometry.yaml`.
- WE 3.2 Relative illumination at the swath edge (cos⁴ of 14.93° plus pupil effects). Method: paraxial; then RAYOPTICS model. Check: two methods within the vignetting allowance.
- WE 3.3 Weighted trade refractive / off-axis TMA / catadioptric with ±20 % weight sensitivity (method of D1 Ch. 4). Inputs: envelope 98.3 × 98.3 × 176.5 mm [SIMERA-TS100], mass 1.1 kg (`tcs.yaml` payload node), field 29.856°.
- WE 3.4 f-number sweep N = 2.0–5.6: SNR at 865 nm, diffraction MTF, depth of focus, aperture. Script `analysis/03_fnumber_trade.py`.

**Figures.**
- Fig 3.1 Paraxial layout of the EOSAT-1 lens (stop, pupils, chief and marginal rays) — `fig_P1_03_1_paraxial_layout.py` using RAYOPTICS.
- Fig 3.2 Telescope forms compared (sketches, field vs focal length map) — `fig_P1_03_2_telescope_forms.py`.
- Fig 3.3 f-number trade: SNR(865), MTF(Nyquist) and D vs N — `fig_P1_03_3_fnumber_trade.py` from `analysis/03_fnumber_trade.py`.
- Fig 3.4 Trade matrix with sensitivity bars — `fig_P1_03_4_trade_matrix.py`.

**Analysis scripts.** `analysis/03_first_order.py`, `analysis/03_fnumber_trade.py`, `analysis/03_trade.py`.

**Problems.**
1. Design the first-order parameters of a 10 m GSD imager at 513 km with 5.5 µm pixels and find the aperture for diffraction-limited Q = 1 at 665 nm.
2. Explain why an on-axis Cassegrain cannot cover EOSAT-1's field.
3. Compute the incidence-angle shift of a 665 nm interference filter at a 10° chief-ray angle.
4. Redo the EOSAT-1 trade with mass weighted twice as heavily and report whether the decision changes.
5. Use ray-transfer matrices to find the back focal distance of a two-lens system.
6. Show that the image-plane irradiance falls as cos⁴ for a non-telecentric thin lens.
7. Compare the TriScape100's published optics to EOSAT-1's: GSD, swath, f-number.

**Sources.** MIT-2.71, OPENSTAX-UP3, RAYOPTICS, KNIGHT2014, SIMERA-TS100, ECSS-E-HB-11, IOCCG-13; D1 Ch. 4 (trade method).

### Chapter 4 — Image quality: aberrations and diffraction

Estimated 7 000 words.

**Learning outcomes.**
1. Describe the five Seidel aberrations and chromatic aberration and estimate their size to first order.
2. Relate wavefront error to Strehl ratio and MTF loss, and set a wavefront-error budget.
3. Compute the diffraction PSF and MTF of a circular and an obscured pupil and the sampling parameter Q.
4. Model defocus and its tolerance (depth of focus) and relate it to thermal and launch stability.
5. Evaluate a lens design's MTF across field and wavelength with open tools.

**Outline.**
- 4.1 Rays and wavefronts
- 4.2 Third-order aberrations
  - 4.2.1 Spherical, coma, astigmatism, field curvature, distortion
  - 4.2.2 Longitudinal and lateral colour across 443–865 nm
  - 4.2.3 Distortion and its effect on geolocation
- 4.3 Wavefront error and its budget
  - 4.3.1 RMS wavefront error, Strehl and the Maréchal approximation
  - 4.3.2 Design, fabrication, alignment and environment allocations
- 4.4 Diffraction
  - 4.4.1 Airy pattern and the Rayleigh criterion
  - 4.4.2 The optical transfer function of a circular pupil
  - 4.4.3 Central obscuration
  - 4.4.4 Sampling: Q = λN/p and aliasing
- 4.5 Focus
  - 4.5.1 Depth of focus
  - 4.5.2 Thermal defocus and athermalisation
- 4.6 Evaluating a design: MTF versus field and band

**Worked examples.**
- WE 4.1 Diffraction MTF and Q per band. Inputs: N = 2.8 [X-02], p = 5.5 µm, bands. Result: 0.857/0.819/0.786/0.722, Q = 0.23–0.44 (H4). Check: numerical autocorrelation to 1 × 10⁻⁴.
- WE 4.2 Depth of focus per band. Result: ±6.9 to ±13.6 µm (H4). Check: quarter-wave defocus criterion vs MTF drop computed with DUBE2019.
- WE 4.3 Wavefront-error budget producing A-01 (0.75 at Nyquist). Method: RSS allocations; Maréchal; replace A-01 with design result.
- WE 4.4 Thermal defocus of an aluminium vs titanium barrel over the TCS payload-node range (`tcs.yaml` payload node; S2 interface). Check: sign and order against glass dn/dT data from an open catalogue (to be verified).

**Figures.**
- Fig 4.1 Seidel aberration spot patterns — `fig_P1_04_1_seidel_spots.py` (RAYOPTICS).
- Fig 4.2 PSF and MTF at 443 and 865 nm with the detector Nyquist marked — `fig_P1_04_2_psf_mtf.py` (prysm and closed form).
- Fig 4.3 MTF vs defocus — `fig_P1_04_3_defocus.py`.
- Fig 4.4 Polychromatic MTF across the field for the EOSAT-1 lens model — `fig_P1_04_4_mtf_field.py`.

**Analysis scripts.** `analysis/04_diffraction.py`, `analysis/04_wfe_budget.py`, `analysis/04_focus.py`.

**Problems.**
1. Find the wavefront error that halves the MTF at Nyquist relative to diffraction.
2. Compute the MTF of a pupil with 30 % central obscuration at 0.5 cutoff and compare to unobscured.
3. Evaluate lateral colour between 443 and 865 nm that would exceed 0.2 px band-to-band registration.
4. Show that Q = 2 is Nyquist sampling of the diffraction cutoff.
5. A 5 K bulk temperature change shifts focus by 8 µm; is that tolerable at 443 nm?
6. Estimate the distortion that would cause a 1 GSD geolocation error at the swath edge.

**Sources.** MIT-2.71, OPENSTAX-UP3, DUBE2019, POPPY, RAYOPTICS, ECSS-E-ST-31.

### Chapter 5 — Detectors

Estimated 8 000 words.

**Learning outcomes.**
1. Explain photo-detection in silicon and compute QE limits from absorption depth.
2. Compare CCD and CMOS architectures, linear, multi-line, area and TDI formats, and select one for a requirement.
3. Build a detector noise model (shot, dark, read, quantisation, fixed-pattern) and compute SNR.
4. Predict dark-current change with temperature and radiation and size the cooling need.
5. Define detector requirements and the photon-transfer tests that verify them.

**Outline.**
- 5.1 Silicon photodetection
  - 5.1.1 Absorption depth and quantum efficiency
  - 5.1.2 Front- and back-illuminated sensors
- 5.2 Architectures
  - 5.2.1 CCD: charge transfer, CTE, readout
  - 5.2.2 CMOS: pixel amplifiers, rolling and global shutter
  - 5.2.3 Linear, multi-line and area arrays
  - 5.2.4 Time-delay integration
- 5.3 Noise and the linear camera model
  - 5.3.1 Shot, dark, read and quantisation noise
  - 5.3.2 Photo-response and dark-signal non-uniformity
  - 5.3.3 The EMVA 1288 linear model
- 5.4 Temperature and dark current
  - 5.4.1 Dark-current doubling and the EOSAT-1 FPA setpoint
  - 5.4.2 Thermo-electric cooling and its power
- 5.5 Radiation effects
  - 5.5.1 Ionising dose and displacement damage
  - 5.5.2 Hot pixels, CTE loss and random telegraph signal
- 5.6 Readout electronics and the ADC
- 5.7 EOSAT-1's focal plane [X-03, X-04]

**Worked examples.**
- WE 5.1 Noise budget of EOSAT-1's detector at Ltyp. Inputs: X-04 (QE, 25 e⁻, 40 000 e⁻, 200 e⁻/s), t = 4.098 ms. Result: SNR 103.8/131.7/88.0/39.5 (H3); read-noise share at 865 nm. Check: shot-limit √S.
- WE 5.2 Why cool to −15 °C. Inputs: `payload.yaml fpa_cooler_target_c = -15`, `fpa_ambient_c = 5`, `tcs.yaml fpa_cooler_power_w = 15`, uncooled rest ≈ +11.5 °C (manual 06 §6.1), X-04 dark signal, doubling temperature [ASSUMPTION to state]. Method: dark-signal and DSNU vs temperature. Check: dark noise vs read noise at both temperatures.
- WE 5.3 TDI or not. Inputs: H3 at 865 nm, smear 0.864 px. Method: SNR gain √M vs synchronisation error MTF. Check: M = 1 reproduces H3.
- WE 5.4 End-of-life dark current from displacement damage at 513 km (dose/NIEL from D3 interface; ECSS-E-ST-10-12 method).

**Figures.**
- Fig 5.1 Silicon absorption depth and QE vs wavelength, EOSAT-1 bands marked — `fig_P1_05_1_si_qe.py` (absorption data from an open source to be verified; QE from X-04).
- Fig 5.2 CCD vs CMOS readout chains — `fig_P1_05_2_ccd_cmos.py`.
- Fig 5.3 Photon-transfer curve of the EOSAT-1 model detector — `fig_P1_05_3_ptc.py` (synthetic data from the X-04 model, method EMVA1288-L).
- Fig 5.4 SNR vs signal with noise regimes — `fig_P1_05_4_snr_regimes.py`.
- Fig 5.5 Dark signal vs temperature with the FPA readiness band — `fig_P1_05_5_dark_vs_T.py`.

**Analysis scripts.** `analysis/05_detector_noise.py`, `analysis/05_dark_current.py`, `analysis/05_tdi.py`.

**Problems.**
1. Compute the QE limit of a 5 µm epitaxial layer at 865 nm.
2. From a synthetic photon-transfer data set, recover K, σd and η (EMVA 1288 method).
3. Size the TDI stages needed to reach SNR 100 at 865 nm at full resolution.
4. Show how much of EOSAT-1's 15 W cooler is justified by dark current alone at 4.1 ms.
5. Compute the CTE needed for < 1 % charge loss across 8192 transfers.
6. Estimate the hot-pixel rate after two years from a stated NIEL dose.
7. Compare HawkEye's 10 µm CCD pixel with EOSAT-1's 5.5 µm on signal per pixel at the same f-number.

**Sources.** EMVA1288-G, EMVA1288-L, KNIGHT2014, HAWKEYE, PLANET-SPECS, ECSS-E-ST-10-04, ECSS-E-ST-10-12, ECSS-E-HB-10-12, ECSS-E-HB-31-01-14.

### Chapter 6 — Radiometry and the signal chain

Estimated 8 000 words.

**Learning outcomes.**
1. Use radiance, irradiance, intensity and etendue correctly and convert between unit systems.
2. Compute top-of-atmosphere radiance for a scene from reflectance and solar geometry, and use reference radiances (Ltyp, Lmax).
3. Derive the signal electrons per pixel by two routes and the SNR, NEΔL and dynamic range of an instrument.
4. Set integration time, gain and quantisation for a mission's radiance range.
5. Budget transmittance and identify the signal-chain terms that dominate uncertainty.

**Outline.**
- 6.1 Radiometric quantities
  - 6.1.1 Radiance, irradiance, intensity, spectral quantities
  - 6.1.2 Etendue and conservation of radiance
  - 6.1.3 Units: W m⁻² µm⁻¹ sr⁻¹ and mW cm⁻² µm⁻¹ sr⁻¹
- 6.2 The scene
  - 6.2.1 Solar irradiance and reflectance
  - 6.2.2 Top-of-atmosphere radiance over ocean: Rayleigh, aerosol, water-leaving
  - 6.2.3 Reference radiances Ltyp and Lmax
- 6.3 From radiance to electrons
  - 6.3.1 The camera equation (etendue route)
  - 6.3.2 The irradiance route and the exact cone factor
  - 6.3.3 Transmittance budget [X-05]
- 6.4 SNR, NEΔL and dynamic range
  - 6.4.1 SNR at Ltyp and its specification
  - 6.4.2 Aggregation and binning
  - 6.4.3 Saturation and Lmax [X-08]
  - 6.4.4 Quantisation and gain setting
- 6.5 SNR versus solar zenith and season
- 6.6 Radiometric accuracy: the uncertainty budget

**Worked examples.**
- WE 6.1 Signal electrons at Ltyp, two routes. Inputs: IOCCG-13 Ltyp, X-02, X-04, X-05, t = 4.098 ms. Result: 11 374/17 946/8 334/2 044 e⁻; cone ratio 0.9691 (H3). Check: hand calculation 11 375 e⁻ at 443 nm.
- WE 6.2 SNR full-resolution, 300 m, 1 km vs IOCCG spec (H3). Check: aggregation √n with n = 81, 897.
- WE 6.3 Saturation at Lmax: 2.7–8.5 × full well (H3) and the integration-time/gain options to avoid it.
- WE 6.4 Units check: IOCCG-13 vs PACE-SDT Ltyp (×0.1 conversion).
- WE 6.5 SNR at the simulator's 2.0 ms default: 70.6/90.4/59.3/24.7 (H3), and what an operator gains by commanding the full dwell.

**Figures.**
- Fig 6.1 Radiometric chain block diagram (scene → atmosphere → optics → detector → ADC) — `fig_P1_06_1_signal_chain.py`.
- Fig 6.2 Ltyp and Lmax spectra (IOCCG-13) with EOSAT-1 bands — `fig_P1_06_2_ltyp.py`, data transcribed from IOCCG-13 Table 4.1 (values only; figure redrawn).
- Fig 6.3 SNR vs aggregation size per band with IOCCG specs — `fig_P1_06_3_snr_aggregation.py` from `analysis/00_baseline_check.json`.
- Fig 6.4 Well fill vs radiance with saturation — `fig_P1_06_4_well_fill.py`.

**Analysis scripts.** `analysis/06_radiometry.py` (supersedes the H3 block), `analysis/06_snr_vs_sza.py`, `analysis/06_uncertainty.py`.

**Problems.**
1. Derive the camera equation from etendue conservation.
2. Convert PACE-SDT Ltyp at 865 nm into photons s⁻¹ per EOSAT-1 pixel.
3. Choose the integration time that puts Lmax(443) at 90 % of full well and compute the SNR penalty at Ltyp.
4. Compute NEΔL for a 2 × 2 binned product and compare to IOCCG-1's NEΔL target.
5. At what solar zenith does SNR(865) at 1 km fall below 600?
6. Set the ADC gain (e⁻/DN) so that read noise is sampled by at least 1 DN; what happens to the dynamic range?
7. Build a 1σ radiometric uncertainty budget whose total meets 5 %.

**Sources.** IOCCG-1, IOCCG-13, PACE-SDT, OOWB, EMVA1288-L, EMDE2016, S2-RAD, KNIGHT2014, MEISTER2011.

### Chapter 7 — The MTF and the image-quality budget

Estimated 7 500 words.

**Learning outcomes.**
1. Build a system MTF from optics, detector, smear, jitter, defocus and electronics terms.
2. Convert pointing-performance indices (ECSS-E-ST-60-10) into jitter and smear MTF and geolocation error.
3. Allocate an image-quality budget and pass requirements to AOCS, structures and thermal.
4. Relate MTF and SNR to interpretability and to ocean-colour product quality.
5. Estimate MTF on orbit from edges.

**Outline.**
- 7.1 Linear systems view of an imager
- 7.2 Component MTFs
  - 7.2.1 Optics (diffraction and aberrations)
  - 7.2.2 Detector aperture and diffusion
  - 7.2.3 Linear motion smear
  - 7.2.4 Jitter: Gaussian and sinusoidal
  - 7.2.5 Defocus and electronics
- 7.3 Pointing performance as image quality
  - 7.3.1 ECSS error indices: APE, RPE, windowed errors
  - 7.3.2 Pointing error vs stability vs knowledge
  - 7.3.3 EOSAT-1's attitude-quality table re-expressed
- 7.4 The EOSAT-1 image-quality budget
  - 7.4.1 Across- and along-track MTF at Nyquist
  - 7.4.2 Allocations to S4, S1, S2
- 7.5 MTF, SNR and image usefulness
- 7.6 Measuring MTF from edges

**Worked examples.**
- WE 7.1 System MTF at Nyquist (H4): across 0.389–0.328, along 0.280–0.236. Inputs: X-02, A-01, A-02, t = 4.098 ms. Check: component limits (2/π; smear → 1).
- WE 7.2 Jitter allocation to S4: 0.1 px = 6.5 µrad rms within 4.1 ms [A-02]; compare with gyro ARW and star-tracker NEA in `aocs.yaml` (scale check, not derivation).
- WE 7.3 Re-expressing manual 06 §2.4: 0.1° pointing = 895 m (27 GSD) geolocation (H6); stability needed for "full quality".
- WE 7.4 Slanted-edge estimate on a synthetic EOSAT-1 image with the H4 MTF (method KOHM2004; tool `eo_imager.edge_mtf`).

**Figures.**
- Fig 7.1 Component and system MTF curves to Nyquist, across and along track — `fig_P1_07_1_mtf_budget.py` from `analysis/07_mtf_budget.py`.
- Fig 7.2 Jitter MTF vs rms jitter with the allocation marked — `fig_P1_07_2_jitter.py`.
- Fig 7.3 Error-index timeline (APE/RPE/windowed) for one acquisition — `fig_P1_07_3_error_indices.py` (synthetic attitude history from `aocs_basic`).
- Fig 7.4 Slanted-edge ESF → LSF → MTF — `fig_P1_07_4_slanted_edge.py`.

**Analysis scripts.** `analysis/07_mtf_budget.py`, `analysis/07_pointing_to_mtf.py`, `analysis/07_edge_mtf_demo.py`.

**Problems.**
1. Derive the MTF of linear smear and evaluate it for 0.5, 1 and 2 px.
2. A reaction wheel causes 50 Hz sinusoidal jitter of 0.2 px amplitude; compute its MTF at Nyquist for a 4.1 ms dwell.
3. Re-allocate the budget so that along-track MTF reaches 0.3 at 865 nm; which term moves?
4. Show why oversampling along track by 1.157 changes the along-track Nyquist frequency.
5. Write the jitter requirement P1 passes to S4 in ECSS-E-ST-60-10 terms.
6. Recover the MTF from a noisy synthetic edge and estimate its uncertainty.

**Sources.** ECSS-E-ST-60-10, ECSS-E-HB-60-10, KOHM2004, DUBE2019, OPENSTAX-UP3.

### Chapter 8 — Spectral design: bands and filters

Estimated 6 500 words.

**Learning outcomes.**
1. Select band centres and widths from the absorption and reflectance features of a target and from atmospheric windows.
2. Compare filter technologies (strip/butcher-block interference filters, filter wheels, dispersive and tunable options).
3. Compute angle-of-incidence shift, out-of-band leakage and its radiometric error.
4. Specify spectral response functions, band-to-band registration and polarisation sensitivity.

**Outline.**
- 8.1 Why these four bands
  - 8.1.1 Chlorophyll absorption at 443 nm
  - 8.1.2 Water-leaving radiance at 555–560 nm
  - 8.1.3 665 nm: sediment and fluorescence neighbour
  - 8.1.4 865 nm: atmospheric correction and land–sea
- 8.2 Filter technologies
  - 8.2.1 Interference filters and their angular shift
  - 8.2.2 Strip and butcher-block filters on the die [X-03]
  - 8.2.3 Filter wheels and sequential bands
  - 8.2.4 Dispersive spectrometers (hyperspectral contrast)
- 8.3 The spectral response function
  - 8.3.1 Centre, FWHM, out-of-band
  - 8.3.2 Out-of-band leakage error for an ocean spectrum
- 8.4 Band-to-band registration
  - 8.4.1 Line spacing and timing
  - 8.4.2 Registration budget
- 8.5 Polarisation sensitivity
- 8.6 Reconciling EOSAT-1's band widths [X-06]

**Worked examples.**
- WE 8.1 EOSAT-1 band set vs IOCCG-1 C1–C3 sets and IOCCG-13 Table 4.1 widths (`mission.yaml` bands; manual widths).
- WE 8.2 Filter angular shift across a near-telecentric field (chief-ray angle from Ch. 3 model; effective index assumed and stated).
- WE 8.3 Out-of-band leakage at 865 nm: 0.1 % leakage over 400–700 nm vs Ltyp(865) = 4.5 — error in percent.
- WE 8.4 Line spacing and band delay for a four-line die; cross-track offset from Earth rotation (Ch. 2 tie-in).

**Figures.**
- Fig 8.1 Band set over a representative clear-ocean TOA radiance spectrum with Ltyp points — `fig_P1_08_1_bands.py` (IOCCG-13 Ltyp values).
- Fig 8.2 Filter transmittance shift vs incidence angle — `fig_P1_08_2_filter_shift.py`.
- Fig 8.3 Four-line focal plane layout with strip filters — `fig_P1_08_3_fpa_layout.py`.
- Fig 8.4 Comparison of filter arrangements: EOSAT-1, Dove split-frame, SuperDove butcher-block, HawkEye — `fig_P1_08_4_filter_layouts.py` (from PLANET-SPECS, HAWKEYE).

**Analysis scripts.** `analysis/08_band_design.py`, `analysis/08_oob.py`, `analysis/08_registration.py`.

**Problems.**
1. Why is a 20 nm width at 443 nm a compromise between SNR and spectral purity?
2. Compute the out-of-band leakage that produces a 1 % error at 865 nm for a cloud-adjacent pixel.
3. Choose a line spacing that keeps band delay below 1 line period.
4. Compare sequential (filter wheel) and simultaneous band capture for a moving pushbroom.
5. Estimate the polarisation sensitivity that would produce a 0.5 % error over glint-free ocean.

**Sources.** IOCCG-1, IOCCG-13, PLANET-SPECS, HAWKEYE, OCI, OOWB, KNIGHT2014.

### Chapter 9 — Ocean colour from a small satellite

Estimated 7 000 words.

**Learning outcomes.**
1. Explain why water-leaving radiance is a small fraction of TOA radiance and what that demands of SNR and calibration.
2. Describe NIR-based atmospheric correction and its dependence on the 865 nm band.
3. Quantify sun-glint, adjacency and stray-light errors near coasts and clouds.
4. Design an aggregation strategy that trades resolution for SNR and state what products a 33 m ocean imager can deliver.
5. Process a CubeSat ocean-colour scene with open tools.

**Outline.**
- 9.1 The ocean-colour signal
  - 9.1.1 Water-leaving fraction of TOA radiance
  - 9.1.2 Remote-sensing reflectance
- 9.2 Atmospheric correction
  - 9.2.1 Rayleigh correction
  - 9.2.2 Aerosol from the NIR
  - 9.2.3 Error propagation from NIR noise
- 9.3 Glint, adjacency and stray light
- 9.4 Resolution versus SNR: aggregation by product
- 9.5 Products and their requirements
- 9.6 HawkEye as a precedent
- 9.7 Processing EOSAT-1-like data with SeaDAS

**Worked examples.**
- WE 9.1 Water-leaving fraction and the SNR it implies for a 5 % Rrs uncertainty at 443 nm (IOCCG-13 Ltyp; OOWB).
- WE 9.2 Propagating 865 nm noise (SNR 39.5 at full resolution, 1183 at 1 km, H3) through a single-band aerosol correction to 443 nm.
- WE 9.3 Aggregation choices for current-boundary mapping: 33 m, 100 m, 300 m, 1 km (H3).
- WE 9.4 Glint avoidance window for EOSAT-1's 10:00 LTAN (from Ch. 2).

**Figures.**
- Fig 9.1 TOA radiance components over ocean (schematic bar per band) — `fig_P1_09_1_toa_components.py` (values from IOCCG-10/OOWB, to be transcribed with citation).
- Fig 9.2 Noise propagation from NIR to blue vs aggregation — `fig_P1_09_2_ac_noise.py`.
- Fig 9.3 Product resolution vs SNR map with IOCCG targets and EOSAT-1 curve — `fig_P1_09_3_resolution_snr.py`.
- Fig 9.4 HawkEye Level-2 example processed with SeaDAS (open data) — `fig_P1_09_4_hawkeye_l2.py` (data download script documented; image redistributed only if licence allows).

**Analysis scripts.** `analysis/09_ac_noise.py`, `analysis/09_aggregation.py`.

**Problems.**
1. Estimate the TOA radiance change for a 10 % change in chlorophyll-driven Rrs at 443 nm.
2. Show why an NIR SNR shortfall is amplified in the blue by atmospheric correction.
3. Choose the aggregation that meets SNR 600 at 865 nm with the least resolution loss.
4. Estimate the stray-light requirement that limits adjacency error to 1 % at 3 km from a cloud.
5. Plan a HawkEye processing exercise: which SeaDAS steps, which inputs.

**Sources.** IOCCG-1, IOCCG-10, IOCCG-13, IOCCG-14, OOWB, KAY2009, HAWKEYE, SEADAS, OCI, PACE-SDT, EMDE2016.

---

## Part III — Calibration and data

### Chapter 10 — Calibration: pre-flight, on-board and vicarious

Estimated 8 000 words.

**Learning outcomes.**
1. Write the radiometric calibration equation of a pushbroom imager and identify each term's measurement.
2. Plan pre-flight radiometric, spectral and geometric calibration and estimate its uncertainty.
3. Design an on-board calibration scheme (dark, lamp, diffuser, lunar) for a given envelope and justify omissions.
4. Use vicarious calibration (RadCalNet, ocean sites) and estimate the achievable accuracy.
5. Plan calibration operations and trending through the mission.

**Outline.**
- 10.1 The calibration equation
- 10.2 Pre-flight calibration
  - 10.2.1 Radiometric: integrating sphere, linearity, photon transfer
  - 10.2.2 Spectral: monochromator scans, SRF
  - 10.2.3 Geometric: focal length, distortion, line-of-sight
  - 10.2.4 Traceability and uncertainty
- 10.3 On-board calibration
  - 10.3.1 Dark frames and shutters
  - 10.3.2 Lamps
  - 10.3.3 Solar diffusers
  - 10.3.4 The Moon
  - 10.3.5 EOSAT-1's set [X-09]
- 10.4 Vicarious calibration
  - 10.4.1 Instrumented land sites (RadCalNet)
  - 10.4.2 Pseudo-invariant sites
  - 10.4.3 Ocean vicarious calibration
- 10.5 Calibration in operations and trending
- 10.6 The calibration uncertainty budget

**Worked examples.**
- WE 10.1 Dark-frame statistics: frames needed to reach DSNU knowledge of 1 e⁻ at 25 e⁻ read noise (X-04).
- WE 10.2 EOSAT-1 calibration sequence from the simulator: `PAYLOAD_START_CALIBRATION` modes 0/1/2, shutter/lamp preconditions in `payload_basic.py`, 30 s duration; COM-011 in O1 Ch. 15.
- WE 10.3 Lunar calibration geometry: INERTIAL pointing, Moon angular size vs IFOV, pixels on the Moon.
- WE 10.4 Uncertainty budget meeting 5 % absolute pre-flight and 0.5 % after vicarious (IOCCG-13; MEISTER2011 component split).

**Figures.**
- Fig 10.1 Calibration equation flow (DN → radiance) — `fig_P1_10_1_cal_equation.py`.
- Fig 10.2 Pre-flight radiometric set-up (sphere, monochromator) — `fig_P1_10_2_preflight_setup.py`.
- Fig 10.3 EOSAT-1 calibration state machine (from `payload_basic.py`) — `fig_P1_10_3_cal_state_machine.py`.
- Fig 10.4 Uncertainty budget bar chart — `fig_P1_10_4_uncertainty.py`.

**Analysis scripts.** `analysis/10_dark_stats.py`, `analysis/10_lunar.py`, `analysis/10_uncertainty.py`.

**Problems.**
1. Derive the gain uncertainty from n lamp frames with given noise.
2. How many lunar views per year detect a 0.5 % per year degradation at 2σ?
3. Design a flat-field procedure using the lamp and estimate its residual non-uniformity.
4. Explain why a full-field diffuser is hard in 6U and what the lunar method cannot provide.
5. Use RadCalNet data format to plan a match-up with EOSAT-1 overpasses.
6. Write an end-state list for a calibration card (cf. COM-011).

**Sources.** IOCCG-14, MARKHAM2014, GASCON2017, BOUVET2019, MEISTER2011, IOCCG-13, EMVA1288-L, KNIGHT2014.

### Chapter 11 — The payload data chain and compression

Estimated 7 500 words.

**Learning outcomes.**
1. Size raw data rate, frame size and daily volume from the imaging geometry.
2. Explain and apply CCSDS 121, 122 and 123 compression and choose between lossless, near-lossless and lossy.
3. Packetise and transfer image products (CCSDS 133, CFDP) and size the overheads.
4. Close a data-volume budget against storage and contact capacity.
5. Reconcile a courseware abstraction (EOSAT-1's 4 MB image) with the physical product.

**Outline.**
- 11.1 From focal plane to mass memory
  - 11.1.1 Readout, ADC and formatting
  - 11.1.2 Payload data interfaces (SpaceWire)
- 11.2 Data rate and volume
  - 11.2.1 Raw rate and frame size
  - 11.2.2 EOSAT-1's 4 MB image and the 100.7 MB frame
- 11.3 Compression
  - 11.3.1 Entropy, prediction and transforms
  - 11.3.2 CCSDS 121: Rice coding
  - 11.3.3 CCSDS 122: wavelet image coding
  - 11.3.4 CCSDS 123: multispectral prediction, near-lossless error limits
  - 11.3.5 What ratio to expect over ocean, coast and cloud
- 11.4 Packets and files
  - 11.4.1 Space packets
  - 11.4.2 CFDP and large-data transfer
- 11.5 Closing the data budget
- 11.6 Data policy and licensing constraints

**Worked examples.**
- WE 11.1 Raw rate and frame (H2): 82.9 / 95.9 Mbit/s; 100.66 MB per 2048 lines; 59.1 km strip.
- WE 11.2 Downlink: 100.66 MB at 128 kbit/s × 0.8 = 2.18 h vs 327.7 s for 4 MiB (H2); what product sizes fit one 10° pass (O1 Ch. 8 statistics).
- WE 11.3 CCSDS 121 on a synthetic or HawkEye scene with `libaec`; CCSDS 123 ratios from BLANES2019 and from `ccsds123_lab` if built.
- WE 11.4 Choosing products: region-of-interest crops, 300 m aggregates, near-lossless error limits — which close the budget.

**Figures.**
- Fig 11.1 EOSAT-1 payload data chain block diagram — `fig_P1_11_1_data_chain.py`.
- Fig 11.2 Rate–distortion of CCSDS 122/123 on an ocean scene — `fig_P1_11_2_rate_distortion.py`.
- Fig 11.3 Daily data budget: generated vs downlinkable — `fig_P1_11_3_data_budget.py` (contact numbers from O1 NUMBER_LOG).
- Fig 11.4 Packet and file structure of an image product — `fig_P1_11_4_packets.py`.

**Analysis scripts.** `analysis/11_data_volume.py`, `analysis/11_compression.py`, `analysis/11_budget.py`.

**Problems.**
1. Derive the frame size of a 1000-line capture at 300 m aggregation.
2. Compare lossless CCSDS 121 on raw samples vs CCSDS 123 on the same scene; explain the difference.
3. Set a near-lossless error limit equal to 0.5 × read noise in DN and estimate the ratio gain.
4. How many 59 km strips per day can EOSAT-1 return at the HIGH rung?
5. Compute CFDP and packet overhead for a 25 MB product.
6. Recommend whether EOSAT-1's `image_size_mb` should change; argue from both the payload and the downlink lesson.

**Sources.** CCSDS-121, CCSDS-122, CCSDS-123, CCSDS-120.2G, CCSDS-133, CCSDS-727, KIELY2018, BLANES2019, LIBAEC, ECSS-E-ST-50-12, RSSSA; O1 NUMBER_LOG.

---

## Part IV — Building, testing and flying it

### Chapter 12 — Thermal, structural and contamination interfaces

Estimated 7 000 words.

**Learning outcomes.**
1. Define the thermal interface of a cooled focal plane and its effect on dark signal and focus.
2. Specify the mechanical interface (mounting, first mode, alignment stability) of an optical instrument.
3. Set contamination and outgassing controls for optics and cold surfaces.
4. Design baffling and estimate stray light from Sun, Earth limb and clouds.

**Outline.**
- 12.1 Thermal interfaces
  - 12.1.1 FPA cooling: TEC, cold finger, radiator path (EOSAT-1's chain)
  - 12.1.2 Lens barrel gradients and focus
  - 12.1.3 Thermal requirements and verification
- 12.2 Structural interfaces
  - 12.2.1 Kinematic and bipod mounts
  - 12.2.2 First mode and launch loads
  - 12.2.3 Alignment stability and line-of-sight
- 12.3 Contamination
  - 12.3.1 Particulate and molecular budgets
  - 12.3.2 Cold-surface condensation and decontamination heating
- 12.4 Stray light and baffles
- 12.5 The payload ICD

**Worked examples.**
- WE 12.1 EOSAT-1 FPA thermal chain: bracket → cold finger (−0.5 K) → die (+0.5 K) (`tcs.yaml fpa_envelope`), cooler 15 W, max lift 40 K, Carnot fraction 0.23, imaging load 2.0 W; readiness −1/+5 K and ≤ −3 °C (manual 06). Check against `tcs_basic` behaviour.
- WE 12.2 Thermal defocus budget vs depth of focus (±6.9 µm at 443 nm, H4).
- WE 12.3 Molecular contamination: transmittance loss vs deposit thickness at 443 nm; decontamination heater (manual 06 §6.1, 0x0418).
- WE 12.4 First-mode and alignment requirement for the instrument mount (S1 interface).

**Figures.**
- Fig 12.1 EOSAT-1 FPA thermal chain — `fig_P1_12_1_fpa_chain.py` from `tcs.yaml`.
- Fig 12.2 Focus shift vs bulk temperature for two barrel materials — `fig_P1_12_2_defocus_T.py`.
- Fig 12.3 Baffle geometry and Sun/Earth exclusion angles — `fig_P1_12_3_baffle.py`.
- Fig 12.4 Payload ICD summary table-figure — `fig_P1_12_4_icd.py`.

**Analysis scripts.** `analysis/12_thermal_interface.py`, `analysis/12_defocus.py`, `analysis/12_contamination.py`, `analysis/12_baffle.py`.

**Problems.**
1. Compute the cooler COP needed for a 27 K lift with 2 W load and compare with 15 W input.
2. Size a baffle to keep the Sun 30° off-axis from illuminating the first lens.
3. Estimate the allowable molecular deposit for 1 % transmittance loss at 443 nm.
4. Derive a first-mode requirement from a sine-sweep input and a Q factor.
5. Write five ICD entries between payload and TCS.

**Sources.** ECSS-E-ST-31, ECSS-E-HB-31-01-14, ECSS-E-ST-32, ECSS-Q-ST-70-01, ECSS-Q-ST-70-02, ECSS-Q-ST-70-71, GEVS, SIMERA-TS100, CDS-R14.1.

### Chapter 13 — Optical assembly, integration and test

Estimated 7 000 words.

**Learning outcomes.**
1. Plan the assembly, alignment and focus of a small refractive imager.
2. Specify and run MTF, radiometric, spectral and geometric tests with their uncertainties.
3. Plan environmental tests (vibration, TVAC) with optical performance checks before, during and after.
4. Build a verification matrix linking each instrument requirement to its method and evidence.

**Outline.**
- 13.1 Assembly and alignment
  - 13.1.1 Lens assembly and centring
  - 13.1.2 Focusing the focal plane
- 13.2 Optical performance tests
  - 13.2.1 MTF: knife-edge, slanted-edge and bar targets
  - 13.2.2 Radiometric: sphere, linearity, photon transfer (EMVA 1288)
  - 13.2.3 Spectral response
  - 13.2.4 Geometric calibration and line-of-sight
- 13.3 Environmental testing
  - 13.3.1 Vibration and post-vibration focus check
  - 13.3.2 Thermal vacuum: focus through temperature
  - 13.3.3 Contamination control during test
- 13.4 The verification matrix and test reports
- 13.5 Test facilities for a university team

**Worked examples.**
- WE 13.1 Focus test through TVAC: required focus-measurement resolution vs depth of focus (H4).
- WE 13.2 Photon-transfer test plan meeting EMVA1288-L (number of exposure levels, frames).
- WE 13.3 Verification matrix for the EOSAT-1 requirement set of WE 1.1 (ECSS-E-ST-10-02 methods; ECSS-E-ST-10-03 tests; GEVS equivalents).
- WE 13.4 Slanted-edge bench MTF with a collimator: collimator MTF and its removal.

**Figures.**
- Fig 13.1 Test flow from unit to instrument to spacecraft — `fig_P1_13_1_test_flow.py`.
- Fig 13.2 MTF bench set-up — `fig_P1_13_2_mtf_bench.py`.
- Fig 13.3 Focus vs temperature measured (synthetic) with depth-of-focus band — `fig_P1_13_3_tvac_focus.py`.
- Fig 13.4 Verification matrix excerpt — `fig_P1_13_4_vmatrix.py`.

**Analysis scripts.** `analysis/13_test_uncertainty.py`, `analysis/13_ptc_plan.py`.

**Problems.**
1. Compute the collimator focal length needed to image a 5.5 µm pixel's worth of target detail.
2. Plan TVAC focus checkpoints and justify their temperatures.
3. Write the pass/fail criterion for the MTF test, including measurement uncertainty.
4. Choose verification methods for ten EOSAT-1 requirements.
5. Estimate the integrating-sphere radiance stability needed for a 0.5 % linearity test.

**Sources.** ECSS-E-ST-10-02, ECSS-E-ST-10-03, ECSS-E-HB-10-03, GEVS, EMVA1288-L, KOHM2004, ECSS-Q-ST-70-01, NASA-SEH.

### Chapter 14 — Commissioning, in-flight performance and hand-over to operations

Estimated 6 500 words.

**Learning outcomes.**
1. Plan payload commissioning: power-on, cooler, first light, calibration, image-quality assessment.
2. Measure on-orbit MTF, SNR, geolocation and band registration from flight data.
3. Set up trending of radiometric stability and detector health.
4. Write the payload operations constraints, limits and FDIR inputs that operations needs.

**Outline.**
- 14.1 From launch to first light
  - 14.1.1 Power-on and outgassing period
  - 14.1.2 Cooler start and thermal stabilisation
  - 14.1.3 First light as an end-to-end test
- 14.2 In-flight characterisation
  - 14.2.1 Dark and noise on orbit
  - 14.2.2 MTF from edges
  - 14.2.3 Geolocation with ground control points
  - 14.2.4 Band-to-band registration
  - 14.2.5 Radiometric checks over calibration sites
- 14.3 Trending and degradation
- 14.4 What operations needs from the payload team
  - 14.4.1 Constraints, limits and readiness gates
  - 14.4.2 Imaging planning rules
  - 14.4.3 FDIR
- 14.5 Lessons from flown small imagers

**Worked examples.**
- WE 14.1 EOSAT-1 commissioning sequence COM-009 → COM-010 → COM-012 → COM-011 (O1 Ch. 15) with the payload engineer's acceptance criteria (0.05° first-light pointing gate; FPA readiness band; dark-frame statistics).
- WE 14.2 On-orbit SNR from uniform ocean patches (aggregation and spatial-variance method).
- WE 14.3 Geolocation residual budget vs H6 (62.7 m from FINE_POINT).
- WE 14.4 Imaging constraints handed to planning: 30 min/orbit thermal limit, 77 % power duty, 10° solar elevation, cooler 480 s lead (manual 06; O1 Ch. 8).

**Figures.**
- Fig 14.1 Commissioning timeline for the payload — `fig_P1_14_1_commissioning.py` (card durations from O1 procedures).
- Fig 14.2 Simulated degradation trend with lunar and RadCalNet points — `fig_P1_14_2_trend.py`.
- Fig 14.3 Operations constraint map (power, thermal, Sun, pointing) — `fig_P1_14_3_constraints.py`.

**Analysis scripts.** `analysis/14_onorbit_snr.py`, `analysis/14_geolocation.py`.

**Problems.**
1. Write acceptance criteria for first light that a non-specialist operator can check.
2. Design an on-orbit SNR estimate from an ocean scene and state its bias.
3. How long must the payload outgas before cooling, and why?
4. Propose a payload FDIR rule for loss of FPA regulation and give its threshold and response.
5. From a year of lunar data with stated noise, estimate degradation and its uncertainty.

**Sources.** ECSS-E-ST-70, KOHM2004, GASCON2017, MARKHAM2014, BOUVET2019, HAWKEYE, IOCCG-14; O1 Ch. 15, 16.

---

## Appendices

- **Appendix A — The EOSAT-1 imager baseline** (3 000 words). All config values with paths; all extensions X-01–X-09 and assumptions A-01–A-02; the configuration discrepancies list. Source: `NUMBERS.md`, `EOSAT1_EXTENSIONS.md`.
- **Appendix B — Derivations** (4 000 words). Camera equation and cone factor; diffraction MTF of a circular pupil; smear and jitter MTFs; spherical-Earth swath; coverage-fraction revisit; EMVA 1288 SNR. Each with its check from `NUMBERS.md`.
- **Appendix C — Using the C2O imager tools** (3 000 words). `tools/eo_imager` CLI and YAML; validation cases from `TOOLS.md` §2.1 with results; `ccsds123_lab` if built.
- **Appendix D — Symbols, units and glossary** (2 000 words). ECSS terms with NASA equivalents given once.
- **Appendix E — Open data and software** (1 500 words). HawkEye, Landsat, Sentinel-2, RadCalNet, SeaDAS, libRadtran, prysm, POPPY, RayOptics, libaec: where to get them and what licence applies.

Front matter (title page, preface, "Using this book with the C2O tools") and back matter (About This
Book, Licence, Acknowledgement of Generative AI, Colophon) follow O1's model, adapted.

**Word estimate.** Chapters 101 000; appendices 13 500; front and back matter 3 000; about 117 500
words in total, inside the brief's 70 000–120 000 range. Pass 1 should aim to trim Ch. 5, 6 and 10
toward 7 000 each if the total runs high.

---

## Interfaces with other volumes

| Volume | P1 takes | P1 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Requirements method, trade-study method (Ch. 4), margin policy (Table 8.4), budget conventions (Ch. 8), SpaceCDF payload sizing | A worked instrument behind D1's payload box; corrected first-order sizing equations |
| D2 *Space Systems Engineering* | Verification and requirements processes, TPMs | Instrument STM and verification matrix as an example |
| D3 *Space Environment* | Radiation dose, NIEL and contamination environment at 513 km | Detector sensitivities (dark-current growth, CTE) as an effects case |
| D4 *Product Assurance and Reliability* | EEE and materials policy, cleanliness PA | Optical-instrument FMECA items (cooler, shutter, lamp, filter wheel) |
| S1 *Spacecraft Structures* | Mount design, modal and load analysis | First-mode and alignment-stability requirements on the instrument interface |
| S2 *Spacecraft Thermal Control* | Thermal model of FPA, radiator and lens barrel | FPA setpoint, readiness band, focus-stability temperature limits |
| S3 *Spacecraft Power Systems* | Bus power and imaging duty limits (77 %) | Payload power modes (5.5 / 2.4 W + 15 W cooler) and their rationale |
| S4 *Attitude Determination and Control* | Pointing, knowledge and jitter predictions | Jitter (0.1 px = 6.5 µrad within 4.1 ms) and smear allocations; pointing-for-geolocation requirement; re-expressed attitude-quality table |
| S5 *Orbit Determination, Control and Propulsion* | Orbit knowledge for geolocation; altitude band 503–530 km | Sensitivity of GSD/swath and line rate to altitude |
| S6 *Onboard Computers and FPGAs* | Compression hardware, mass-memory interfaces | CCSDS-123 throughput need (raw 82.9–95.9 Mbit/s) |
| S7 *Flight Software* | Payload application software, packet services | Payload mode/calibration logic requirements and image catalogue |
| S8 *Spacecraft Communications* | HIGH-rung capacity, CFDP practice | Product sizes and the data budget |
| P2 *RF Payloads* | Shared payload chapter structure | Shared methods: requirement flow, calibration, data chain |
| V1 *Assembly, Integration and Test* | Spacecraft-level test flow, facilities | Instrument-level optical tests and their spacecraft-level checks |
| V2 *Launch Interfaces and Procurement* | Launch environment, procurement of COTS optics | Instrument mass/envelope; the 6U mass-limit discrepancy (CDS 12.00 kg vs 12.40 kg wet) for V2 to resolve |
| O1 *Spacecraft Mission Operations* | Payload cards (COM-009–012, NOM-002), planning constraints, NUMBER_LOG | Engineering reasons behind the cards; acceptance criteria; trending items |
| O2 *Signals from Orbit* | Downlink signal chain | Payload data products the link carries |
| O3 *Space Situational Awareness Analysis* | Orbit propagation and geometry tools | Optical sensor model (IFOV, SNR) reusable for space-object imaging |
| L1 *Space Law, Licensing and Export* | Canadian RSSSA licensing, export control of imaging hardware | Instrument facts a licence needs (GSD, swath, data handling) |
| L2 *Space Sustainability* | Mission-design sustainability criteria | None beyond end-of-life passivation of the cooler and payload |

---

## Open questions for the author (at most 8)

1. **Swath at 513 km.** The FOV was sized for 240 km at 450 km; at 513 km it gives 273–274 km. P1 uses the config as it stands (273 km). Do you want P1 to keep this, or wait for a re-derived FOV (focal length or pixel count change) before drafting Ch. 2–3?
2. **Optical form and envelope.** P1 proposes a refractive F/2.8, 30.2 mm aperture lens inside the TriScape100 envelope [X-01, X-02]. Is a refractive design acceptable as the EOSAT-1 baseline, and is the TriScape100 envelope the binding volume?
3. **Saturation policy.** At the nominal 4.1 ms dwell the detector saturates at IOCCG Lmax in all bands (2.7–8.5 × full well). Accept saturation on clouds and bright land (proposed), or require a dual-gain/short-dwell mode, which would add a commandable setting to the simulator?
4. **CCD or CMOS.** The manual says CCD linear array; current small-satellite multi-line sensors are mostly CMOS. Keep CCD (and teach CTE, smear and readout accordingly) or change to CMOS? Either way, may P1 name a real sensor once a public datasheet is verified?
5. **Line rate and integration time.** Keep 244 Hz and the 2.0 ms commanded default as the simulator's values, with P1 treating 4.098 ms as nominal (X-07), or re-derive the line rate (210.9 Hz) for 513 km?
6. **The 4 MB image.** P1 Ch. 11 will explain the 24× gap between the courseware image and the 100.7 MB physical frame. Present the 4 MB as a region-of-interest/aggregated product definition (suggested), or leave it as an acknowledged abstraction?
7. **CCSDS-123 teaching tool.** Build `tools/ccsds123_lab/` (a readable Python implementation) or rely on published results and `libaec`? This depends on whether an open, verifiable CCSDS 123 implementation can serve as its bit-exact benchmark.
8. **Discrepancies in `sim/`.** NUMBERS.md lists nine (raw rate 40 vs 96 Mbit/s, compression 2–8:1 vs 1.5–4, band widths, SNR "dB" label, TriScape100 datasheet values, a stale downlink comment, the attitude-quality table, the 6U mass limit). Should P1 wait for rulings, or draft against the manual and flag each in the text?

---

## The plan as written (updated at review, 2026-12-03)

The chapters win where they and the pass-0 plan above disagree (brief §9). This section records the
book as written; the pass-0 text above is kept as the record of intent.

**Chapters.**

- **Chapter 1 — The Optical Payload in the Mission** (6,470 words). Sections: 1.1 What an optical payload has to deliver; 1.2 The science traceability matrix; 1.3 The requirements an imager carries; 1.4 Flown instruments as reference points; 1.5 What the payload asks of the platform; 1.6 EOSAT-1's imager: what is fixed and what this book designs. Worked examples: 1.1 EOSAT-1 instrument requirement set; 1.2 SpaceCDF's first cut against the configured instrument. Figures 3, tables 3, problems 8 with answers.
- **Chapter 2 — Imaging Geometry, Coverage and Revisit** (6,069 words). Sections: 2.1 Acquisition geometries; 2.2 Ground sampling; 2.3 The pushbroom in motion; 2.4 Coverage and revisit; 2.5 Illumination geometry; 2.6 Geolocation and pointing knowledge. Worked examples: 2.1 EOSAT-1 GSD and swath at 503, 513 and 530 km; 2.2 Line rate and along-track sampling; 2.3 Revisit at the equator and with latitude; 2.4 Solar zenith and glint along the day pass; 2.5 Geolocation from pointing control and from knowledge. Figures 5, tables 5, problems 8 with answers.
- **Chapter 3 — First-Order Optical Design** (5,740 words). Sections: 3.1 From requirements to first-order parameters; 3.2 Paraxial optics for instrument engineers; 3.3 Telescope forms; 3.4 The EOSAT-1 lens trade; 3.5 The f-number trade; 3.6 Packaging in the 6U envelope. Worked examples: 3.1 First-order EOSAT-1 lens; 3.2 Relative illumination at the swath edge; 3.3 Weighted trade of the telescope form; 3.4 f-number sweep from 2.0 to 5.6. Figures 4, tables 4, problems 8 with answers.
- **Chapter 4 — Image Quality: Aberrations and Diffraction** (5,251 words). Sections: 4.1 Rays and wavefronts; 4.2 Third-order aberrations; 4.3 Wavefront error and its budget; 4.4 Diffraction; 4.5 Focus; 4.6 Evaluating a design: MTF versus field and band. Worked examples: 4.1 The wavefront-error budget behind A-01; 4.2 Diffraction MTF and sampling per band; 4.3 Depth of focus per band; 4.4 Thermal defocus in an aluminium or titanium barrel. Figures 4, tables 5, problems 8 with answers.
- **Chapter 5 — Detectors** (7,620 words). Sections: 5.1 Silicon photodetection; 5.2 Architectures; 5.3 Noise and the linear camera model; 5.4 Temperature and dark current; 5.5 Radiation effects; 5.6 Readout electronics and the ADC; 5.7 EOSAT-1's focal plane. Worked examples: 5.1 Noise budget of EOSAT-1's detector at the typical radiance; 5.2 Why cool to −15 °C?; 5.3 End-of-life dark current; 5.4 TDI or not?. Figures 5, tables 5, problems 8 with answers.
- **Chapter 6 — Radiometry and the Signal Chain** (5,446 words). Sections: 6.1 Radiometric quantities; 6.2 The scene; 6.3 From radiance to electrons; 6.4 SNR, NEΔL and dynamic range; 6.5 SNR versus solar zenith and season; 6.6 Radiometric accuracy: the uncertainty budget. Worked examples: 6.1 Two reports, one radiance; 6.2 Signal electrons at $L_\mathrm{typ}$, two routes; 6.3 SNR at full resolution, 300 m and 1 km; 6.4 The 2.0 ms default and the full dwell; 6.5 Saturation at $L_\mathrm{max}$. Figures 4, tables 6, problems 7 with answers.
- **Chapter 7 — The MTF and the Image-Quality Budget** (5,763 words). Sections: 7.1 Linear systems view of an imager; 7.2 Component MTFs; 7.3 Pointing performance as image quality; 7.4 The EOSAT-1 image-quality budget; 7.5 MTF, SNR and image usefulness; 7.6 Measuring MTF from edges. Worked examples: 7.1 The attitude-quality table in pixels; 7.2 System MTF at Nyquist; 7.3 Is a 6.5 µrad jitter allocation plausible?; 7.4 Reallocating for along-track MTF 0.3 at 865 nm; 7.5 Slanted-edge MTF on a synthetic EOSAT-1 image. Figures 4, tables 3, problems 8 with answers.
- **Chapter 8 — Spectral Design: Bands and Filters** (5,580 words). Sections: 8.1 Why these four bands; 8.2 Filter technologies; 8.3 The spectral response function; 8.4 Band-to-band registration; 8.5 Polarisation sensitivity; 8.6 Reconciling EOSAT-1's band widths. Worked examples: 8.1 EOSAT-1's bands against the IOCCG band sets; 8.2 Filter shift across a near-telecentric field; 8.3 Out-of-band leakage at 865 nm; 8.4 Line spacing, band delay and the registration budget. Figures 4, tables 3, problems 8 with answers.
- **Chapter 9 — Ocean Colour from a Small Satellite** (7,281 words). Sections: 9.1 The ocean-colour signal; 9.2 Atmospheric correction; 9.3 Glint, adjacency and stray light; 9.4 Resolution versus SNR: aggregation by product; 9.5 Products and their requirements; 9.6 HawkEye as a precedent; 9.7 Processing EOSAT-1-like data with SeaDAS. Worked examples: 9.1 NIR noise carried into the blue water-leaving radiance; 9.2 How much of the swath glint takes; 9.3 Aggregation for front detection at 443 nm. Figures 4, tables 3, problems 9 with answers.
- **Chapter 10 — Calibration: Pre-Flight, On-Board and Vicarious** (6,913 words). Sections: 10.1 The calibration equation; 10.2 Pre-flight calibration; 10.3 On-board calibration; 10.4 Vicarious calibration; 10.5 Calibration in operations and trending; 10.6 The calibration uncertainty budget. Worked examples: 10.1 Dark-frame statistics and the COM-011 acceptance limits; 10.2 Lunar calibration geometry; 10.3 Walking through the simulator's calibration sequence; 10.4 Well fill over a bright desert site; 10.5 Match-ups needed to reach 0.5 %; 10.6 Pre-flight absolute uncertainty budget. Figures 5, tables 2, problems 9 with answers.
- **Chapter 11 — The Payload Data Chain and Compression** (5,720 words). Sections: 11.1 From focal plane to mass memory; 11.2 Data rate and volume; 11.3 Compression; 11.4 Packets and files; 11.5 Closing the data budget; 11.6 Data policy and licensing constraints. Worked examples: 11.1 Compression ratios of synthetic EOSAT-1 scenes; 11.2 Packet and CFDP overhead for a 25 MB product; 11.3 How many strips a day can EOSAT-1 return?; 11.4 A product set that closes the budget. Figures 4, tables 3, problems 8 with answers.
- **Chapter 12 — Thermal, Structural and Contamination Interfaces** (8,500 words). Sections: 12.1 Thermal interfaces; 12.2 Structural interfaces; 12.3 Contamination; 12.4 Stray light and baffles; 12.5 The payload ICD. Worked examples: 12.1 EOSAT-1 focal-plane chain and cooler margin; 12.2 Thermal defocus budget against the depth of focus; 12.3 First mode and loads for the instrument mount; 12.4 Molecular contamination at 443 nm and the decontamination heater. Figures 4, tables 5, problems 8 with answers.
- **Chapter 13 — Optical Assembly, Integration and Test** (6,358 words). Sections: 13.1 Assembly and alignment; 13.2 Optical performance tests; 13.3 Environmental testing; 13.4 The verification matrix and test reports; 13.5 Test facilities for a university team. Worked examples: 13.1 Bench MTF with a collimator, and removing the collimator; 13.2 A photon-transfer test plan that meets EMVA 1288; 13.3 Focus test through thermal vacuum; 13.4 A verification matrix for the EOSAT-1 instrument. Figures 4, tables 2, problems 8 with answers.
- **Chapter 14 — Commissioning, In-Flight Performance and Hand-Over to Operations** (6,862 words). Sections: 14.1 From launch to first light; 14.2 In-flight characterisation; 14.3 Trending and degradation; 14.4 What operations needs from the payload team; 14.5 Lessons from flown small imagers. Worked examples: 14.1 Acceptance criteria for the payload commissioning sequence; 14.2 On-orbit SNR from uniform ocean patches; 14.3 Geolocation residual budget after commissioning; 14.4 Imaging constraints handed to planning. Figures 3, tables 3, problems 8 with answers.

**Appendices.** Six, where the plan had five:

- Appendix A — The EOSAT-1 imager baseline (1,997 words)
- Appendix B — Derivations (2,666 words)
- Appendix C — Using the C2O imager tools (1,294 words)
- Appendix D — Symbols, units and glossary (1,845 words)
- Appendix E — Open data and software (970 words)
- Appendix F — Design-review findings register (1,948 words)

Front matter (`00_front_matter.md`: How to Use This Book; Using This Book with the C2O Tools) and back
matter (`99_back_matter.md`: About This Book, Licence, Acknowledgement of Generative AI, Colophon) as
planned. Total as written: about 103,530 words including front and back matter.

**Deviations from the pass-0 plan.**

- Analysis scripts are named `analysis/chNN_<topic>.py` (the plan wrote `NN_<topic>.py`); several
  planned scripts were merged (for example Chapter 5's noise, dark-current and TDI scripts into
  `ch05_detector.py`; Chapter 6's SNR-versus-zenith and uncertainty scripts into `ch06_radiometry.py`) and
  Chapters 12–14 added `chNN_problems.py` scripts for their problem answers.
- Figure numbering and some figure subjects changed with the text: for example Figure 3.3 is the trade
  matrix and Figure 3.4 the f-number trade (the plan had them the other way round), and Figures 9.1–9.4,
  10.1–10.5, 11.1–11.4, 12.1–12.4, 13.1–13.4 and 14.1–14.3 follow the chapters as written.
- Appendix F, the register of design-review findings P1-DR-01 to P1-DR-17, was added. The chapters
  were drafted with provisional finding numbers; the final numbers were applied at review.
- Worked examples were renumbered at review in order of appearance in Chapters 4–7 (REVIEW.md §3).
- The new extensions X-10 to X-16 and assumptions A-03 to A-05 (Appendix A, Table A.2) were added by
  the chapter passes.
- Open questions Q1–Q8 below are unchanged and still await the author; the chapters state which
  findings bear on each (Appendix F, column "Plan Q").
