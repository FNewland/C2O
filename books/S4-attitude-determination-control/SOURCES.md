# S4 — Attitude Determination and Control: sources

Every entry below was looked up on 2026-12-01 with WebSearch or WebFetch and the title, authors, year and identifier were confirmed against the page named in the URL column, unless the entry says otherwise. "Open" means a student can read it free (ECSS documents are free after registration at ecss.nl and are cited as open, as in D1 and O1). Closed sources appear at the end as further reading only; no content, table or figure is drawn from them.

Format per entry: **key** — full citation. URL. Open/closed. Checked 2026-12-01. What it supports in S4.

**Status after the review of 2026-12-03: every entry in sections 1–10, 12 and 13 is verified** (existence, title, authors, year and identifier confirmed against the URL given), and every key cited in a chapter is one of them. Entries without an explicit **Verified** mark were confirmed in the drafting pass of 2026-12-01; the review re-fetched the ones that carried a marker.

Notes on the drafting pass:

- The shared WebSearch budget for the session ran out part-way through the research. Items found before that point were confirmed by search results and by fetching the page; later items were confirmed by fetching pages directly. Entries whose issue date could not be confirmed are marked **[date to confirm]** and must be rechecked before a chapter cites a date.
- The ecss.nl site redirected to an ESA maintenance page during part of the pass. The ECSS entries marked "listed in ECSS-TREES-2025" are confirmed to exist with the stated identifier and title from that official tree; their issue dates are to be confirmed.
- SmallSat Conference (DigitalCommons@USU) records were opened individually. Where the record page says the full text is not held there, the entry says so; such papers support only "this has been done" statements, never technical content.

## 1. ECSS standards and handbooks

**ECSS-E-ST-60-10C** — ECSS Secretariat, *Space engineering: Control performance*, ECSS-E-ST-60-10C, ESA-ESTEC Requirements and Standards Division, 15 November 2008. https://ecss.nl/standard/ecss-e-st-60-10c-control-performance/ (PDF: https://ecss.nl/wp-content/uploads/2008/11/ECSS-E-ST-60-10C(15November2008).pdf). Open. Checked 2026-12-01. Performance and knowledge error indices (APE, MPE, RPE, PDE, PRE, AKE…), statistical interpretations, requirement formulation; Chapter 11 throughout.

**ECSS-E-HB-60-10A** — ECSS Secretariat, *Space engineering: Control performance guidelines*, ECSS-E-HB-60-10A, 14 December 2010. https://ecss.nl/hbstms/ecss-e-hb-60-10a-control-performance-guidelines/ (PDF: https://ecss.nl/wp-content/uploads/handbooks/ecss-e-hb/ECSS-E-HB-60-10A14Dec2010.pdf). Open. Checked 2026-12-01. Worked budget method and examples behind ECSS-E-ST-60-10C; Chapter 11; validation cases for `tools/pointing_budget`.

**ECSS-E-ST-60-30C** — ECSS Secretariat, *Space engineering: Satellite attitude and orbit control system (AOCS) requirements*, ECSS-E-ST-60-30C, 30 August 2013. https://ecss.nl/standard/ecss-e-st-60-30c-satellite-attitude-and-orbit-control-system-aocs-requirements/ (PDF: https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-60-30C30August2013.pdf). Open. Checked 2026-12-01. AOCS requirement structure, modes, FDIR and verification requirements; Chapters 1, 12, 13.

**ECSS-E-ST-60-20C-R2** — ECSS Secretariat, *Space engineering: Star sensor terminology and performance specification*, ECSS-E-ST-60-20C Rev.2, 15 May 2019. https://ecss.nl/standard/ecss-e-st-60-20c-rev-2-star-sensor-terminology-and-performance-specification-15-may-2019/. Open. Checked 2026-12-01. Star tracker error terms (NEA, low-frequency error, bias), Chapter 5 and the star-tracker lines of the Chapter 11 budget.

**ECSS-E-ST-60-21C** — ECSS Secretariat, *Space engineering: Gyro terminology and performance specification*, ECSS-E-ST-60-21C. Listed in ECSS-TREES-2025 ("Gyros terminology and performance"). Open. Checked 2026-12-01 (identifier and title rechecked 2026-12-03 against ECSS-TREES-2025; the tree gives no issue date, and no chapter cites one, so the entry is cited without a date) **Verified.**. Gyro error terms (ARW, bias instability, rate random walk, scale factor); Chapters 5 and 8.

**ECSS-E-HB-60A** — ECSS Secretariat, *Space engineering: Control engineering handbook*, ECSS-E-HB-60A, 14 December 2010. https://ecss.nl/hbstms/ecss-e-hb-60a-control-engineering-handbook/. Open. Checked 2026-12-01. Control engineering process, robustness and verification of control systems; Chapters 10 and 13.

**ECSS-E-ST-10-02C-R1** — ECSS Secretariat, *Space engineering: Verification*, ECSS-E-ST-10-02C Rev.1. Listed in ECSS-TREES-2025. Open. Checked 2026-12-01 (identifier and title rechecked 2026-12-03 against ECSS-TREES-2025; the tree gives no issue date, and no chapter cites one, so the entry is cited without a date) **Verified.**. Verification methods and levels for the AOCS V&V matrix; Chapters 13–14.

**ECSS-E-ST-10-03C-R1** — ECSS Secretariat, *Space engineering: Testing*, ECSS-E-ST-10-03C Rev.1. Listed in ECSS-TREES-2025. Open. Checked 2026-12-01 (identifier and title rechecked 2026-12-03 against ECSS-TREES-2025; the tree gives no issue date, and no chapter cites one, so the entry is cited without a date) **Verified.**. Functional and polarity tests, test levels; Chapter 14.

**ECSS-E-ST-10-04C-R1** — ECSS Secretariat, *Space engineering: Space environment*, ECSS-E-ST-10-04C Rev.1. Listed in ECSS-TREES-2025. Open. Checked 2026-12-01 (identifier and title rechecked 2026-12-03 against ECSS-TREES-2025; the tree gives no issue date, and no chapter cites one, so the entry is cited without a date) **Verified.**. Recommended geomagnetic and atmosphere models for disturbance analysis; Chapter 4.

**ECSS-E-ST-40C** — ECSS Secretariat, *Space engineering: Software general requirements*, ECSS-E-ST-40C. Listed in ECSS-TREES-2025 (Rev.1 marked as an ongoing update). Open. Checked 2026-12-01 (identifier and title rechecked 2026-12-03 against ECSS-TREES-2025; the tree gives no issue date, and no chapter cites one, so the entry is cited without a date) **Verified.**. Software life cycle and verification for AOCS software; Chapter 13.

**ECSS-E-ST-70-11C** — ECSS Secretariat, *Space engineering: Space segment operability*, ECSS-E-ST-70-11C. Listed in ECSS-TREES-2025. Open. Checked 2026-12-01 (identifier and title rechecked 2026-12-03 against ECSS-TREES-2025; the tree gives no issue date, and no chapter cites one, so the entry is cited without a date) **Verified.**. Operability requirements on AOCS modes, observability and commandability; Chapters 12 and 15.

**ECSS-TREES-2025** — ECSS Secretariat, *ECSS Trees (March 2025)*, ECSS document tree. https://ecss.nl/wp-content/uploads/2025/04/ECSS-Trees(March2025).pdf. Open. Checked 2026-12-01. Confirms the existence and titles of the E-60 branch (E-ST-60-10C, -20C Rev.2, -21C, -30C, E-HB-60A, E-HB-60-10A) and the E-10 entries above.

**ECSS-TRN-E60-CP** — ECSS Standardization Training Programme, *E60 Control engineering: Control performance (with PEET)*, training slides dated 22 September 2021, posted 2023. https://ecss.nl/wp-content/uploads/2023/10/03-ECSS-E-60-Control-Engineering-Control-Performance_with_PEET_2023-ESTEC.pdf. Open. Checked 2026-12-01. Plain summary of APE = MPE + RPE, the temporal, ensemble and mixed interpretations, and the relation of PEET to ESSB-HB-E-003; Chapter 11.

**ECSS-TRN-E60-AOCS** — ECSS Standardization Training Programme, *E60 Control engineering: Satellite AOCS*, training slides dated 13 June 2019. https://ecss.nl/wp-content/uploads/2023/10/06-ECSS-E-60-Control-Engineering-Satellite-AOCS-2019-06-13-ESTEC.pdf. Open. Checked 2026-12-01 (title and file confirmed from the ecss.nl listing; not opened). Overview of ECSS-E-ST-60-30C; Chapter 1.

**ECSS-TRN-E60-ST** — ECSS Standardization Training Programme, *E60 Control engineering: Star tracker*, training slides dated 13 June 2019. https://ecss.nl/wp-content/uploads/2023/10/04-ECSS-E-60-Control-Engineering-Star-Tracker-2019-06-13-ESTEC.pdf. Open. Checked 2026-12-01 (title and file confirmed from the ecss.nl listing; not opened). Overview of ECSS-E-ST-60-20C; Chapter 5.

## 2. ESA documents and tools

**ESSB-HB-E-003** — ESA, *ESA Pointing Error Engineering Handbook*, ESSB-HB-E-003, Issue 1 Rev. 0, 19 July 2011. https://everyspec.com/ESA/ESSB-HB-E-003_19JUL2011_48282/. Open. Checked 2026-12-01. Step-by-step pointing error budget method (analysis steps AST-1 to AST-4), error source classes and combination rules; Chapter 11 and `tools/pointing_budget`.

**ESA-PEET-2017** — ESA, "Pointing Error Engineering Software Framework", ESA Space Engineering and Technology, 21 April 2017. https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Shaping_the_Future/Pointing_Error_Engineering_Software_Framework. Open. Checked 2026-12-01. PEET (Astos Solutions and Airbus DS under GSTP) implements ECSS-E-ST-60-10C and ESSB-HB-E-003; Chapter 11 tool survey; benchmark source for `tools/pointing_budget`.

**COURIE-2021** — Courie, I., Sanfedino, F. and Alazard, D., "Worst-Case Pointing Performance Analysis for Large Flexible Spacecraft", arXiv:2106.01893, 2021. https://arxiv.org/abs/2106.01893. Open. Checked 2026-12-01. PELIB, an open MATLAB/Simulink extension for ECSS pointing analysis with uncertainty; Chapter 11 (worst-case versus statistical budgets).

## 3. NASA space vehicle design criteria monographs (US government works)

**NASA-SP-8024** — NASA, *Spacecraft Gravitational Torques*, NASA SP-8024, Space Vehicle Design Criteria (Guidance and Control), May 1969. https://ntrs.nasa.gov/citations/19700014113. Open. Checked 2026-12-01. Gravity-gradient torque model and design practice; Chapter 4.

**NASA-SP-8058** — NASA, *Spacecraft Aerodynamic Torques*, NASA SP-8058, January 1971. https://ntrs.nasa.gov/citations/19710016459. Open. Checked 2026-12-01. Free-molecular aerodynamic torque modelling; Chapter 4.

**NASA-SP-8027** — NASA, *Spacecraft Radiation Torques*, NASA SP-8027, October 1969. https://ntrs.nasa.gov/citations/19710014836. Open. Checked 2026-12-01. Solar radiation pressure torque modelling; Chapter 4.

**NASA-SP-8018** — NASA, *Spacecraft Magnetic Torques*, NASA SP-8018, March 1969. https://ntrs.nasa.gov/citations/19690020961. Open. Checked 2026-12-01. Residual dipole torques, magnetic control and magnetic cleanliness; Chapters 4, 6, 9.

**NASA-SP-8026** — NASA, *Spacecraft Star Trackers*, NASA SP-8026, July 1970. https://ntrs.nasa.gov/citations/19700029405. Open. Checked 2026-12-01. Star tracker design criteria and error sources; Chapter 5.

**NASA-SP-8047** — NASA, *Spacecraft Sun Sensors*, NASA SP-8047, June 1970. https://ntrs.nasa.gov/citations/19710008281. Open. Checked 2026-12-01. Sun sensor types and error sources; Chapter 5.

## 4. NASA reports and standards

**NASA-SOA-2026** — Yost, B. D., Kempa, B. C., Burkhard, C. D., Santos Soto, L., Steinfeld, D. E., Pedrotty, S. M., Benavides, G. F. and Weston, S. V., *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, NASA Ames Research Center, May 2026; Chapter 5, Guidance, Navigation, and Control, pp. 140–167. https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf. Open (US government work). Checked 2026-12-01 (title, number, authors, chapter page range; chapter tables not yet read). Survey values for small-spacecraft sensors and actuators; Chapters 5–6. Table and page numbers must be read before a chapter cites them.

**NASA-SEH-2016** — NASA, *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, February 2017. https://ntrs.nasa.gov/citations/20170001761. Open. Checked 2026-12-01. Verification and validation terminology, NASA equivalents of ECSS terms; Chapters 13–14.

**GSFC-STD-7000B** — NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000 Revision B, 28 April 2021. https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000. Open. Checked 2026-12-01. Functional, polarity and magnetic test practice; Chapter 14.

**MARKLEY-2007** — Markley, F. L., Cheng, Y., Crassidis, J. L. and Oshman, Y., "Quaternion Averaging", NASA Goddard preprint, NTRS 20070017872, 2007. https://ntrs.nasa.gov/citations/20070017872. Open. Checked 2026-12-01. Optimal averaging of attitude quaternions (eigenvector method), the same algebra as the q-method; Chapters 7 and 8 (dual star tracker fusion).

**GURRISI-2010** — Gurrisi, C., Seidel, R., Dickerson, S., Didziulis, S., Frantz, P. and Ferguson, K., "Space Station Control Moment Gyroscope Lessons Learned", *Proceedings of the 40th Aerospace Mechanisms Symposium*, NASA, 2010. https://ntrs.nasa.gov/citations/20100021932. Open. Checked 2026-12-01. Bearing failures and lessons for momentum devices; Chapter 6 (wheel bearing degradation, linked to the simulator's bearing-degradation failure).

## 5. Environment models

**ALKEN-2021** — Alken, P., Thébault, E., Beggan, C. D., Amit, H., Aubert, J. et al., "International Geomagnetic Reference Field: the thirteenth generation", *Earth, Planets and Space*, 73, 49, 2021. doi:10.1186/s40623-020-01288-x. https://link.springer.com/article/10.1186/s40623-020-01288-x. Open access. Checked 2026-12-01. IGRF spherical-harmonic model; Chapter 4, magnetometer reference in Chapters 5, 7–9; validation values for `tools/adcs_sizing`.

**NOAA-IGRF14** — NOAA National Centers for Environmental Information, "International Geomagnetic Reference Field" (14th generation release; coefficients finalised by the IAGA task force, November 2024). https://www.ncei.noaa.gov/products/international-geomagnetic-reference-field. Open. Checked 2026-12-01. Current IGRF generation and model health warning; Chapter 4.

**CHULLIAT-2025** — Chulliat, A., Brown, W., Nair, M., Gomez Perez, N., Young, L.-Y., Watson, C., Boneh, N., Beggan, C., Meyer, B. and Paniccia, M., *The US/UK World Magnetic Model for 2025–2030: Technical Report*, NOAA National Centers for Environmental Information, 2025, doi:10.25923/prbc-s316. Landing page: https://www.ncei.noaa.gov/products/world-magnetic-model. Open. Checked 2026-12-01 (metadata from the NOAA page; the DOI resolver was not followed). WMM2025, valid to 31 December 2029; Chapter 4 (comparison with IGRF and with the simulator's tilted dipole).

**EMMERT-2021** — Emmert, J. T., Drob, D. P., Picone, J. M., Siskind, D. E., Jones Jr., M., Mlynczak, M. G. et al., "NRLMSIS 2.0: A Whole-Atmosphere Empirical Model of Temperature and Neutral Species Densities", *Earth and Space Science*, 8(3), e2020EA001321, 2021 (first published online 17 September 2020). https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2020EA001321. Open access. Checked 2026-12-01. Thermospheric density for the aerodynamic torque at 513 km across the solar cycle; Chapter 4, EOSAT1_EXTENSIONS E3.

## 6. Open papers (SmallSat Conference, DigitalCommons@USU; arXiv)

**PONG-2018** — Pong, C., "On-Orbit Performance & Operation of the Attitude & Pointing Control Subsystems on ASTERIA", Small Satellite Conference, Utah State University, 2018. https://digitalcommons.usu.edu/smallsat/2018/all2018/361. Open. Checked 2026-12-01. 6U arcsecond-class pointing with reaction wheels plus a focal-plane stage; Chapters 1, 10, 11.

**LEUNG-2018** — Leung, L., Beukelaers, V., Chesi, S., Yoon, H., Walker, D. and Egbert, J., "ADCS at Scale: Calibrating and Monitoring the Dove Constellation", Small Satellite Conference, 2018. https://digitalcommons.usu.edu/smallsat/2018/all2018/427. Open. Checked 2026-12-01. Automated calibration, trending and fault detection of ADCS across about 190 CubeSats; Chapter 15.

**EAGLESON-2018** — Eagleson, S. (Magellan Aerospace), Abbasi, V. and Jackson, N. (Canadian Space Agency), Scott, R. and Thorsteinson, S. (DRDC), "Single GPS Antenna Attitude Vector Pair — NEOSSat Recovery", Small Satellite Conference, 2018 (the repository metadata lists S. Thorsteinson only; the presenter list names all five). https://digitalcommons.usu.edu/smallsat/2018/all2018/424. Open. Checked 2026-12-01. Recovery of a Canadian microsatellite after loss of its single-string magnetometer, by using the GPS antenna look direction as a reference vector; Chapter 12 case study for EOSAT-1's single-string magnetometer.

**HONG-2018** — Hong, M.-Y., "In-Flight Magnetometer Calibration with Temperature Compensation for PHOENIX CubeSat", Small Satellite Conference, 2018. https://digitalcommons.usu.edu/smallsat/2018/all2018/402. Open. Checked 2026-12-01. In-flight magnetometer calibration against IGRF with temperature terms; Chapters 5 and 15.

**PHADNIS-2018** — Phadnis, M., "Attitude Dynamics Modeling of Nanosatellites with Flexible Deployable Structures", Small Satellite Conference, 2018. https://digitalcommons.usu.edu/smallsat/2018/all2018/303. Open. Checked 2026-12-01. Deployables as tip masses with stiffness and damping, and the resulting limits on controller gain; Chapters 3 and 10 (EOSAT-1 wings).

**DIGREGORIO-2018** — DiGregorio, N., "Improved Model for Low Cost Sun Sensor Attitude Filtering", Small Satellite Conference, 2018. https://digitalcommons.usu.edu/smallsat/2018/all2018/302. Open. Checked 2026-12-01. Coarse-sun-sensor measurement models in a UKF; Chapters 5 and 8.

**FOWEE-2018** — Fowee, K., Mathur, D., Franks, N. and Alexeenko, A., "Characterizing COTS IMU Performance in High Vacuum", Small Satellite Conference, 2018. https://digitalcommons.usu.edu/smallsat/2018/all2018/430. Open. Checked 2026-12-01. Thermally induced gyro and magnetometer bias of a COTS IMU in vacuum; Chapters 5 and 14.

**DEBOIS-2017** — Debois, S. and Viaud, F., "A Comparative Analysis of All-Magnetic Attitude Control Techniques for Nanosatellites Sun Acquisition", Small Satellite Conference, 2017 (CNES). https://digitalcommons.usu.edu/smallsat/2017/all2017/176. Open. Checked 2026-12-01. Three magnetic-only sun-acquisition strategies compared; Chapter 9 (EOSAT-1 COARSE_SUN on rods alone).

**FRESE-2019** — Frese, W., Renner, U., Brieß, K. and Yoon, Z., "Design and On-Orbit Experience of Reaction Wheels for Small Satellites", Small Satellite Conference, 2019 (TU Berlin). https://digitalcommons.usu.edu/smallsat/2019/all2019/58. Open. Checked 2026-12-01. COTS-based wheel design, friction and in-orbit behaviour; Chapter 6.

**VERBRYKE-2019** — Verbryke, M., Roll, J., Rosin, M., Rechtin, M., Herrmann, A., Pandley, H., McGhan, C. and Ma, O., "An Open-Source Helmholtz Cage Design with Air-Bearing Table for 1U and 3U CubeSat Testing", Small Satellite Conference, 2019 (University of Cincinnati). https://digitalcommons.usu.edu/smallsat/2019/all2019/12. Open listing; the record states the full text is not held there. Checked 2026-12-01. Existence of an open Helmholtz-cage plus air-bearing design; Chapter 14 (survey statement only).

**BOSNAK-2017** — Bosnak, M., "Building an Affordable Helmholtz Magnetic Simulator for CubeSat Satellites", Small Satellite Conference, 2017 (University of Ljubljana). https://digitalcommons.usu.edu/smallsat/2017/all2017/189. Open listing (no abstract on the record). Checked 2026-12-01. Survey statement on low-cost Helmholtz simulators; Chapter 14.

**ANG-2017** — Ang, J., Ben Gershom, Y., Onodera, B., Rayno, M., Nunes, M. A. and Trimble, A. Z., "Design and Development of a 3U CubeSat ADCS Testing Assembly with Matching Inertia Tensor", Small Satellite Conference, 2017 (University of Hawaii at Mānoa). https://digitalcommons.usu.edu/smallsat/2017/all2017/211. Open listing (no abstract on the record). Checked 2026-12-01. Survey statement on air-bearing test articles that match flight inertia; Chapter 14.

**BROWN-2017** — Brown, J., Stubis, K. and Cahoy, K., "TETRA: Star Identification with Hash Tables", Small Satellite Conference, 2017. https://digitalcommons.usu.edu/smallsat/2017/all2017/73. Open listing; the record states the full text is not held there. Checked 2026-12-01. Lost-in-space star identification; Chapter 5 (survey statement only).

**SOLA-2017** — Solà, J., "Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508 [cs.RO], 2017. https://arxiv.org/abs/1711.02508. Open. Checked 2026-12-01. Quaternion conventions (Hamilton versus JPL), error-state propagation and reset; Chapters 2 and 8; equations for `tools/attitude_estimation`.

## 7. Open course material

**MIT-16851-2003** — Miller, D. and Keesee, J., *16.851 Satellite Engineering*, MIT OpenCourseWare, Fall 2003, Lecture 9 "Attitude Determination and Control (ADCS)". https://ocw.mit.edu/courses/16-851-satellite-engineering-fall-2003/pages/lecture-notes/. Open (CC BY-NC-SA). Checked 2026-12-01. Graduate-level ADCS overview; Chapter 1 reading.

**MIT-1607-2009** — Widnall, S., Deyst, J. and Greitzer, E., *16.07 Dynamics*, MIT OpenCourseWare, Fall 2009, Lectures 25–31 (3D rigid body kinematics and dynamics, Euler's equations, tops and gyroscopes, inertial instruments). https://ocw.mit.edu/courses/16-07-dynamics-fall-2009/pages/lecture-notes/. Open (CC BY-NC-SA). Checked 2026-12-01. Background for Chapter 3.

## 8. Open-source software documentation

**BASILISK** — University of Colorado AVS Lab and LASP, *Basilisk astrodynamics simulation framework*, documentation for Basilisk 2.4.0, ISC licence. https://hanspeterschaub.info/basilisk/ ; attitude control modules (mrpFeedback, mrpPD, mtbMomentumManagement, mtbFeedforward, rateServoFullNonlinear, …): https://hanspeterschaub.info/basilisk/Documentation/fswAlgorithms/attControl/index.html ; attitude determination modules (InertialUKF, sunlineEKF, CSSEst, …): https://hanspeterschaub.info/basilisk/Documentation/fswAlgorithms/attDetermination/index.html ; sensor models (coarseSunSensor, imuSensor, magnetometer, starTracker): https://hanspeterschaub.info/basilisk/Documentation/simulation/sensors/index.html. Open. Checked 2026-12-01. Independent open simulator for cross-checks in Chapters 9, 10, 13 and for tool validation.

**BASILISK-MTB** — Basilisk documentation, module `mtbMomentumManagement` (wheel-speed biasing with torque-rod momentum dumping; gain `cGain` in s⁻¹; warns that convergence is not guaranteed with fewer than three orthonormal rods). https://hanspeterschaub.info/basilisk/Documentation/fswAlgorithms/attControl/mtbMomentumManagement/mtbMomentumManagement.html. Open. Checked 2026-12-01. Cross-check of the EOSAT-1 desaturation law; Chapter 9.

**KENNEALLY-2020** — Kenneally, P. W., Piggott, S. and Schaub, H., "Basilisk: A Flexible, Scalable and Modular Astrodynamics Simulation Framework", *Journal of Aerospace Information Systems* 17(9), 496–507, 2020, doi:10.2514/1.I010762. https://doi.org/10.2514/1.I010762. Closed (AIAA journal); an open conference version (Kenneally et al., ICATT 2018, ESA indico) exists. Checked 2026-12-01; volume, pages and DOI confirmed 2026-12-03 from the University of Colorado Experts record (experts.colorado.edu, pubid 248430). **Verified.** Cited in Chapter 13 only to identify the framework; no content is drawn from it.

**STONEKING-42** — Stoneking, E., *42: Simulation for spacecraft attitude control system analysis and design*, source repository. https://github.com/ericstoneking/42. Open source (licence in the repository's License folder, to be named in the chapter). Checked 2026-12-01. Multi-body rigid and flexible attitude and orbit simulation; Chapter 13 tool survey.

## 9. Public datasheets (representative hardware)

**MDA-NST** — MDA Space (formerly Blue Canyon Technologies), *Nano Star Tracker (NST)* product page and datasheet NST-2027. https://mdaspaceusa.com/components/nano-star-trackers/ ; https://mdaspaceusa.com/wp-content/uploads/NST-2027.pdf. Open. Checked 2026-12-01. Standard NST: 6″ cross-boresight / 40″ about-boresight (1σ, Gen 2), 10° × 12° field of view, 5 Hz, 0.35 kg, sun exclusion 45° with the standard baffle; anchors aocs.yaml `sensors.star_tracker`; EOSAT1_EXTENSIONS E4.

**MDA-RW** — MDA Space, *Reaction Wheels* product page and *Reaction Wheel Product Data Sheet* (RW_Combo_2027.pdf). https://mdaspaceusa.com/components/reaction-wheels/. Open. Checked 2026-12-01 (page read; datasheet not opened); momentum, torque and mass of RWp015/050/100 re-read from the product page 2026-12-03. **Verified.** RWp015 / RWp050 / RWp100: 0.015 / 0.050 / 0.100 N m s, 0.004 / 0.007 / 0.007 N m, 0.13 / 0.24 / 0.33 kg; wheel class comparison in Chapter 6. (The Rocket Lab RW-0.03 page named in aocs.yaml could not be fetched on this pass; see open question 4.)

**EPSON-G370** — Seiko Epson, *M-G370PDG0 IMU brief sheet*, Rev 1.1, August 2022. https://www.epsondevice.com/sensing/en/pdf/m-g370pdg0_briefsheet_e_rev11.pdf ; family page https://www.epsondevice.com/sensing/en/products/imu/feature/. Open. Checked 2026-12-01. ±450 °/s, bias instability 0.8 °/h, ARW 0.06 °/√h, 10 g; anchors aocs.yaml `sensors.gyro` (ARW and range agree; bias figure differs, see EOSAT1_EXTENSIONS E5).

**NSS-MTQ** — NewSpace Systems, *Magnetorquer rods* product page. https://www.newspacesystems.com/portfolio/magnetorquer-rod/. Open. Checked 2026-12-01. Product family and heritage (TRL 9, first flown 2014); the page gives no model data, so the NCTR-M016 1.6 A m² figure in aocs.yaml still needs a datasheet (open question 4).

**CUBESPACE** — CubeSpace Satellite Systems, *Products* (turn-key ADCS, reaction wheels, magnetorquer rods, magnetometers, fine sun sensor, Earth horizon sensor, star trackers). https://www.cubespace.co.za/products/. Open. Checked 2026-12-01. Representative CubeSat ADCS product classes; Chapters 5–6 (no specifications drawn from it yet).

## 10. Series volumes and EOSAT-1 baseline (internal, open)

**D1** — Newland, F., *Concurrent Spacecraft Design*, open space book series volume D1, CC BY 4.0; Chapter 10 (AOCS) and Chapter 7 (orbit and environment). `books/D1-concurrent-spacecraft-design/chapters/`. Open. Checked 2026-12-01. Starting point that S4 deepens.

**O1** — Newland, F., *Spacecraft Mission Operations*, open space book series volume O1, CC BY 4.0, with `NUMBER_LOG.md` and cards LEOP-005, COM-003/004/005, CTG-002/007/008/025/029, EMG-005. `books/O1-spacecraft-mission-operations/`. Open. Checked 2026-12-01. Operations side of the AOCS; Chapter 15.

**EOSAT1-CFG** — EOSAT-1 simulator configuration: `sim/configs/eosat1/subsystems/aocs.yaml`, `aocs/aocs_mode_codes.yaml`, `geometry.yaml`, `orbit.yaml`, `subsystems/fdir.yaml`, `subsystems/payload.yaml`, `subsystems/eps.yaml`, `planning/activity_types.yaml`, `manual/02_aocs.md` (EOSAT1-UM-AOCS-003 Issue 2.0). Open (GPL-3.0 software; content CC BY 4.0 where printed). Checked 2026-12-01. All EOSAT-1 values.

**EOSAT1-SIM** — EOSAT-1 simulator AOCS source: `sim/packages/smo-simulator/src/smo_simulator/models/aocs_basic.py` (AOCSBasicModel), `aocs_estimator.py` (MEKF6), `sim/packages/smo-common/src/smo_common/attitude.py`, tests `sim/tests/test_simulator/test_aocs_*.py`. Open. Checked 2026-12-01. The model the volume uses and documents.

## 11. Further reading only (closed; no content drawn from them)

These are the standard closed texts and papers of the field. D1 already cites the first four (with DOIs or catalogue links) as further reading. Fetches of the publisher pages failed on this pass (Springer and AIAA returned client errors) and the search budget had run out, so none is counted towards the verified total. The review of 2026-12-03 verified the two that the chapters name (Markley and Crassidis; Schwartz, Peck and Hall) and removed the unverified Lefferts et al. and "original papers" mentions from the Chapter 7 and 8 reference lists; the rest may not be named in a chapter until checked.

- Markley, F. L. and Crassidis, J. L., *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014, doi:10.1007/978-1-4939-0802-8. **Verified 2026-12-03** (library catalogue records under ISBN 978-1-4939-0802-8 and Springer's ISBN page). Named as further reading in Chapters 7 and 8.
- Sidi, M. J., *Spacecraft Dynamics and Control: A Practical Engineering Approach*, Cambridge University Press, 1997 (D1 gives doi:10.1017/CBO9780511815652).
- Hughes, P. C., *Spacecraft Attitude Dynamics*, Wiley, 1986; Dover reprint 2004.
- Wertz, J. R. (ed.), *Spacecraft Attitude Determination and Control*, D. Reidel, 1978.
- Wahba, G., "A least squares estimate of satellite attitude", *SIAM Review*, 1965 (problem statement).
- Black, H. D., "A passive system for determining the attitude of a satellite", *AIAA Journal*, 1964 (TRIAD).
- Shuster, M. D. and Oh, S. D., "Three-axis attitude determination from vector observations", *Journal of Guidance and Control*, 1981 (QUEST).
- Lefferts, E. J., Markley, F. L. and Shuster, M. D., "Kalman filtering for spacecraft attitude estimation", *Journal of Guidance, Control, and Dynamics*, 1982 (MEKF).
- Wie, B., Weiss, H. and Arapostathis, A., "Quaternion feedback regulator for spacecraft eigenaxis rotations", *Journal of Guidance, Control, and Dynamics*, 1989.
- Stickler, A. C. and Alfriend, K. T., "Elementary magnetic attitude control system", *Journal of Spacecraft and Rockets*, 1976 (B-dot).
- Schwartz, J. L., Peck, M. A. and Hall, C. D., "Historical review of air-bearing spacecraft simulators", *Journal of Guidance, Control, and Dynamics* 26(4), 513–522, 2003, doi:10.2514/2.5085. **Verified 2026-12-03** (Scilit record of the DOI; author list from the search record). Named as further reading in Chapter 14.

Verified total (sections 1–9): 58 external references, all verified after the review of 2026-12-03 (the seven **[to confirm]** markers are resolved above), plus the series and baseline entries of section 10, the three entries merged from the chapter files in section 12 and PETERS-2023 in section 13.

## 12. Entries merged from the chapter source files (review 2026-12-03)

The per-chapter files `analysis/SOURCES_ch02.md` and `analysis/SOURCES_ch04.md` are kept in place; their entries are copied here unchanged.

### From `analysis/SOURCES_ch02.md`

**SGP4-PY** — Rhodes, B., *sgp4*: Python implementation of the SGP4 satellite propagator, version 2.27, MIT licence; a port of D. A. Vallado's C++ reference code from "Revisiting Spacetrack Report #3" (AIAA 2006-6753), 2023-05-09 release. https://pypi.org/project/sgp4/. Open. Checked 2026-12-01 (PyPI page fetched: author, licence, version, reference implementation confirmed). Orbit propagation in the Chapter 2 and 4 scripts (the same library the simulator uses); `gstime` as the independent GMST check in Chapter 2. Used also in Chapters 1, 3, 4.
**EOSAT1-BASELINE** — Newland, F. (editor), *EOSAT-1 series baseline: decisions shared by all new volumes*, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026. Internal, open (CC BY 4.0 with the series). Checked 2026-12-01 (file read). Clock drift 12 ppm (Chapter 2); solar-activity cases F10.7 70/140/200, drag-area finding, deployed-inertia finding and the 505.8 km mean altitude note (Chapters 3, 4); finding identifiers.

### From `analysis/SOURCES_ch04.md`

**PYMSIS** — Lucas, G., *pymsis*: a minimal Python wrapper of the NRLMSIS models (MSISE-00, NRLMSIS 2.0, NRLMSIS 2.1), version 0.13.0 (released 8 September 2026), University of Colorado SWx TREC; MIT licence for the wrapper, the NRLMSIS 2.x code under NRL's terms (no commercial use without contacting NRL). https://pypi.org/project/pymsis/. Open. Checked 2026-12-01 (PyPI page fetched: maintainer, licence, wrapped versions and version number confirmed). Density at 513 km for the three solar cases (Chapter 4, E3); run with `version=2.0` so that it implements EMMERT-2021.
**NOAA-IGRF14 (coefficient file)** — addition to the existing NOAA-IGRF14 entry: IAGA Working Group V-MOD / NOAA NCEI, *14th Generation International Geomagnetic Reference Field Schmidt semi-normalised spherical harmonic coefficients, degree n = 1, 13*, file `igrf14coeffs.txt`. https://www.ngdc.noaa.gov/IAGA/vmod/coeffs/igrf14coeffs.txt. Open. Checked 2026-12-01 (file downloaded; header and degree-1 values g₁⁰ = −29350.0 nT, g₁¹ = −1410.3 nT, h₁¹ = 4545.5 nT at 2025.0 read). The 2025.0 main-field and 2025–30 secular-variation columns are transcribed in `analysis/ch04_igrf14_coeffs.py` for WE4.2.

## 13. Back matter

**PETERS-2023** — Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, © 2023 Martine Peters, CC BY-NC-SA 4.0. https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/. Open. Checked 2026-12-03 (page fetched: author, title, year and licence confirmed; the page holds the NAI, AIG and AIA logo files). **Verified.** The AIA label in the back matter (Acknowledgement of Generative AI), as in D1 and O1.

## 14. Sources added on 2026-12-15 from the GenCube research pass

These entries support Chapter 6 §6.6, Chapter 5 §5.6.3 and the additions to Chapters 1, 4 and 14 made on 15 December 2026. They were read by text extraction during the research for the series' design tools and were **not re-opened in this pass**; every value drawn from them is marked "to be confirmed" where it is used. No vendor pin table and no command set is reproduced from any of them. The status line at the head of this file does not cover this section.

**RL-RW-ICD** — Rocket Lab, *RW-0.01 / RW-0.03 Mechanical and Electrical ICD*, rev. 2.0, 3 August 2021. https://www.rocketlab.co.nz/assets/Uploads/1030-mNms-RW-0.01-RW-0.03-ICD.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07, 11); **not re-opened in this pass; to be confirmed**. Supply +3.5 to +6.0 V (absolute maximum 7 V); 1.0 W maximum heat load through four conversion-coated feet, 130 mm² total contact; chassis to electronics ground through four 10 nF in parallel with 1 MΩ; UART or I2C carrying a packet protocol; 185 g (RW-0.03). Chapters 1, 5, 6 (§6.6).

**RL-ST16-ICD** — Rocket Lab, *ST-16RT2 ICD*, rev. 1.32, 22 August 2021. https://www.rocketlab.co.nz/assets/Uploads/ST-16RT2-ICD.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. Two supply builds (+3.3 to +6 V; +9 to +34 V); RS-485, CAN; public command list. Chapter 6 Table 6.5.

**AAC-ST200** — AAC Clyde Space, *ST200 Star Tracker* datasheet, 15 November 2021. https://www.aac-clyde.space/wp-content/uploads/2021/11/ST200.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. 30″ pitch and yaw, 200″ roll (3σ); 42 g; 3.6 to 34 V. Chapter 1 (trade), Chapter 6 Table 6.5, Problem 11.9.

**AAC-IADCS** — AAC Clyde Space, *iADCS-400* datasheet, 13 February 2023, and iADCS-200 product page. https://www.aac-clyde.space/wp-content/uploads/2021/11/iADCS400.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. Integrated unit: about 5 V supply; I2C standard, RS-422, RS-485, UART, CAN optional. Chapter 6 Table 6.5.

**BCT-XACT** — Blue Canyon Technologies, attitude control systems data sheet, rev. 1/2025. https://www.bluecanyontech.com/wp-content/uploads/ADCS-1_2025.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. Integrated boxed unit: 12 V and 28 V appear, RS-422 listed; columns of the extracted text were mixed. Chapter 6 Table 6.5.

**CUBESPACE-CFG** — CubeSpace, *CubeADCS 3-Axis Hardware Configuration Sheet*, v3.17, 28 February 2020. https://www.cubesatshop.com/wp-content/uploads/2020/03/CubeADCS-Hardware-Configuration-Sheet-3-Axis-V3.17.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07, 11); **not re-opened in this pass; to be confirmed**. 3.3 V, 5 V and battery bus; I2C, UART, optional CAN; mounting holes and wheel housings not connected by default; deployable magnetometer about 8 cm from the body. Chapters 5, 6.

**CUBESPACE-G1** — CubeSpace, Generation 1 sensors and actuators brochure, January 2023. https://www.cubesatshop.com/wp-content/uploads/2023/05/Gen-1-SENSORS-ACTUATORS-Jan-2023-web.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. CubeTorquer rods 0.24 / 0.66 / 1.90 A m². Chapter 6 §6.3.2.

**CUBESPACE-G2** — CubeSpace, Generation 2 actuators and ADCS brochures, 2023. https://www.cubesatshop.com/wp-content/uploads/2023/05/CubeSpace-GEN-2-ACTUATORS-2023.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. Wheels: 3.3 V logic and a 6.4 to 16.8 V motor rail; CAN, UART or RS-485. Columns of the extracted text were mixed. Chapter 6 Table 6.5.

**GS-GSW600** — GomSpace A/S, *NanoTorque GSW-600 Datasheet*, DS 1013128 rev. 2.5, 5 November 2025. https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanotorque-gsw-600-25-1.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. 5 V; SPI or I2C. Chapter 6 Table 6.5.

**SOLARMEMS-NSD60** — Solar MEMS Technologies, *nanoSSOC-D60 Technical Specification, Interfaces and Operation*, v1.16, January 2021. https://www.cubesatshop.com/wp-content/uploads/2016/06/NSD60-03-MAN-116-Technical-Specifications.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. 3.3 V; UART, I2C or SPI fixed at purchase; commands listed. Chapter 6 Table 6.5.

**NOVATEL-OEM719** — NovAtel, *OEM7 Installation and Operation*, OEM719 specifications (online manual). https://docs.novatel.com/OEM7/Content/Technical_Specs_Receiver/OEM719_Electric_Environment_Specs.htm Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. 3.3 V; UART and CAN at logic levels; pages silent on speed and altitude limits. Chapters 5 (§5.6.3), 6.

**GS-GPSKIT** — GomSpace A/S, *NanoSense GPS Kit Datasheet*, DS 1015610 rev. 2.6, 27 October 2025. https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanosense-gpskit-26.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. Lists the speed and altitude limit as removed. Chapter 5 §5.6.3.

**SPACEMANIC-CEL** — Spacemanic, *Celeste* GNSS receiver datasheet SM-CEL-DS-0002_20.2, 19 February 2026. https://spacemanic.com/wp-content/uploads/2026/03/SM-CEL-DS-0002_20.2_Data-Sheet.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 07); **not re-opened in this pass; to be confirmed**. States tracking at up to 10 km s⁻¹. Chapter 5 §5.6.3.

**GAC-ECL-GUIDE** — Global Affairs Canada, *A Guide to Canada's Export Control List*. Read for the research pass in the archived January 2024 edition (https://www.international.gc.ca/trade-commerce/controls-controles/ecl-lec/export_control_list-guide-liste_exportation_controlee_2024.aspx?lang=eng); L1's `SOURCES.md` (GAC-ECL-GUIDE-26) reads the January 2026 edition, which is the one to use. Open. Read by text extraction in the GenCube research pass of December 2026 (research file 04); **not re-opened in this pass; to be confirmed**. Items 1-7.A.4 (star trackers, 20″) and 1-7.A.5 (GNSS receivers). Chapters 1, 5, 6 (§6.6.3).

**EU-2021-821** — Regulation (EU) 2021/821, Annex I, as read in a November 2025 consolidated copy hosted by a university (https://www.aalto.fi/sites/default/files/2025-11/EU-list-of-dual-use-items-%28Annex-1%29.pdf); the official text is on EUR-Lex. Open. Read by text extraction in the GenCube research pass of December 2026 (research file 04); **not re-opened in this pass; to be confirmed**. Entries 7A004, 7A005, 7A105, 9A004. Chapters 1, 5, 6.

**INTA-ANSER** — INTA, *Magnetic cleanliness activities in advanced nanosatellites* (ANSER). https://digital.inta.es:8443/jspui/bitstream/20.500.12666/914/1/Magnetic%20cleanliness%20activities%20in%20advanced%20nanosatellites.pdf Open. Read by text extraction in the GenCube research pass of December 2026 (research file 11); **not re-opened in this pass; to be confirmed**. Residual dipole 142 and 80 mA m² as delivered, 4 and 17 mA m² after demagnetisation, about 580 mA m² with torquers on. Chapters 4, 14.

**ECSS-E-ST-20-07C-DIR** — ECSS, *Space engineering: Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, draft for review, 26 February 2021. https://ecss.nl/wp-content/uploads/2021/03/ECSS-E-ST-20-07C-Rev.2-DIR1(26February2021).pdf. The issued Rev.2 (3 January 2022) is the document to cite once clause 5.4.5 has been read in it. Open. Read by text extraction in the GenCube research pass of December 2026 (research file 11); **not re-opened in this pass; to be confirmed**. Deperm field 4000 to 5000 µT at 2.5 to 5 Hz; six-position measurement at two distances. Chapter 14 §14.3.2.

**NSS-MTQ (addition to the entry in section 9)** — the supplier's rod sheet read in the research pass ("Magnetorquer Rod" v7b, https://www.cubesatshop.com/wp-content/uploads/2016/06/NewSpace-Magnetorquer-Rod_7b.pdf) lists NCTR-M002 at 0.2 A m² and NCTR-M012 at 1.19 A m²; no 1.6 A m² row was found. The configured 1.6 A m² stays marked "to be confirmed against the current NewSpace Systems rod datasheet".

**MDA-NST (addition)** — NASA-SOA-2026 lists the nano star tracker at 350 g, under 1.5 W at 5 V and 6″; the unit is supplied from the United States and no export classification is printed in the documents read (research file 07): to be obtained from the supplier.
