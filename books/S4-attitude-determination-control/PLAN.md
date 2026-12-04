# S4 — Attitude Determination and Control: research plan

Volume S4 of the open space book series. Author and editor: Franz Newland (uOttawa). Licence CC BY 4.0. Plan drafted 2026-12-01; chapters drafted 2026-12-01; plan brought into line with the chapters as written by the review of 2026-12-03 (chapter list, appendices, headline numbers and the deviations section at the end; the per-chapter sections below are the original plan and are superseded where the deviations section says so). Companion files: `SOURCES.md` (keys used below), `NUMBERS.md`, `EOSAT1_EXTENSIONS.md` (E1–E6), `TOOLS.md`, `REVIEW.md`, `analysis/00_baseline_check.py`.

## Purpose and audience

S4 teaches a reader to design, analyse, build, test and hand over to operations the attitude determination and control subsystem of a small spacecraft. It is written for final-year undergraduates, graduate students and early-career engineers who have read D1, *Concurrent Spacecraft Design* (its Chapter 10 gives the concept-level AOCS), and want to do the work of an AOCS engineer. NASA calls the same subsystem ADCS or GN&C; the book uses the ECSS term AOCS and gives the NASA equivalent once in Chapter 1.

Every chapter derives the equations an AOCS engineer uses, works at least one numerical example on EOSAT-1 (the 6U ocean-colour CubeSat at 513 km, 97.39°, 12.0 kg dry), shows how the result is verified, and ends with problems. The EOSAT-1 AOCS is the one flown on the open simulator in `sim/`: four 30 mN m s wheels in a 30° pyramid, three 1.6 A m² rods, two NST-class star trackers, three gyro axes, a single boom magnetometer, six coarse sun-sensor heads and a GPS receiver, with ten modes, a 6-state MEKF and quaternion PD control. The simulator's model is documented in the book from its source code; its screens stay in O1.

Target length: 15 chapters (about 108 000 words) and five appendices (about 12 000 words). As written: 15 chapters of about 94 600 words and six appendices (A–F) of about 11 500 words; with front and back matter about 109 800 words.

## Headline numbers the volume rests on (from `NUMBERS.md`)

- Worst-case environmental torque at 513 km: sum 1.12 µN m, RSS 0.65 µN m; residual dipole 0.55 µN m dominates (H3).
- Pyramid momentum envelope 73.4 mN m s (X, Y) and 59.9 mN m s (Z) against a worst-case secular accumulation of 3.7 mN m s per orbit: about 11 orbits to 70 % of the body envelope (H4). As written (Chapter 6, S4-DR-09): the simulator's trigger watches the most-loaded wheel and fires at 18.9 mN m s in the worst direction, 5.1 orbits in the worst case and 14.5 with the drag term alone; the simulator's model has no secular drag term (S4-DR-04).
- Magnetorquer authority 40–79 µN m, 35–71× the disturbance sum; a 20 mN m s dump cannot be faster than 417 s and takes 25–48 min in practice because m × B is perpendicular to B (H5).
- B-dot detumble from 14 ° s⁻¹: 0.72 orbit by independent simulation, 0.76 orbit in the simulator's sweep; the closed form gives 0.40 orbit and its shortfall is a teaching point (H6).
- Star tracker ST1 blinded 19–23 % of each orbit with the datasheet's 45° baffle, never with the configured 15°; ST2 is never blinded (H7).
- Imager IFOV 13.4″; line smear at the rate gate 0.006 pixel; geolocation from the 0.05° knowledge budget 448 m (H8).

## Chapter list

| No. | File | Title | Words planned | Words as written |
|---|---|---|---|---|
| — | `00_front_matter.md` | Title, How to use this book, Using this book with the C2O tools | 2 500 | 2 000 |
| 1 | `01_aocs_requirements_architecture.md` | The AOCS of a small spacecraft | 6 500 | 6 670 |
| 2 | `02_frames_representations.md` | Reference frames, time and attitude representations | 7 500 | 5 580 |
| 3 | `03_kinematics_dynamics.md` | Attitude kinematics and rigid-body dynamics | 8 000 | 5 610 |
| 4 | `04_environment_disturbances.md` | The orbital environment and disturbance torques | 7 500 | 7 420 |
| 5 | `05_sensors.md` | Attitude sensors | 8 500 | 7 610 |
| 6 | `06_actuators.md` | Reaction wheels and magnetorquers | 7 500 | 6 090 |
| 7 | `07_deterministic_determination.md` | Attitude from vector observations | 6 500 | 5 320 |
| 8 | `08_mekf.md` | Attitude estimation with the multiplicative extended Kalman filter | 8 500 | 5 510 |
| 9 | `09_magnetic_control.md` | Rate damping, magnetic pointing and momentum management | 7 500 | 7 220 |
| 10 | `10_three_axis_control.md` | Three-axis control with reaction wheels | 8 000 | 5 870 |
| 11 | `11_pointing_budgets.md` | Pointing and stability budgets | 7 500 | 5 200 |
| 12 | `12_modes_fdir.md` | Modes, mode management and FDIR | 6 500 | 6 180 |
| 13 | `13_software_simulation_vv.md` | AOCS software and simulation-based verification | 6 500 | 7 250 |
| 14 | `14_hardware_testing.md` | Testing AOCS hardware on the ground | 6 000 | 6 350 |
| 15 | `15_commissioning_operations.md` | Commissioning and operating the AOCS | 5 500 | 6 670 |
| A | `91_appendix_quaternion_toolkit.md` | Quaternion and rotation toolkit | 3 000 | 1 600 |
| B | `92_appendix_eosat1_aocs_data.md` | EOSAT-1 AOCS data sheet | 2 000 | 2 030 |
| C | `93_appendix_tool_validation.md` | Validation cases | 2 500 | 1 410 |
| D | `94_appendix_derivations.md` | Longer derivations | 3 000 | 2 110 |
| E | `95_appendix_glossary.md` | Glossary and acronyms (ECSS and NASA terms) | 1 500 | 1 370 |
| F | `96_appendix_design_review_register.md` | Register of design-review findings (added in drafting) | — | 3 030 |
| — | `99_back_matter.md` | About, licence, generative AI, colophon (modelled on O1) | 1 500 | 1 620 |
| | | **Total** | **≈ 124 000** | **≈ 109 800** |

Figure files follow `figures/out/fig_S4_<ch>_<n>_<slug>.png`, each drawn by `figures/scripts/fig_S4_<ch>_<n>_<slug>.py` from configuration values or from an `analysis/` output. As written, the analysis scripts are named `analysis/chNN_<topic>.py` (simulator runs `chNN_sim_<case>.py`, shared harnesses `sim_harness.py`, `ch13_sim_harness.py`, `ch06_simrun.py`), with fixed seeds, writing JSON, CSV and logs to `analysis/out/`. Figures are numbered in order of first reference; the review renumbered those of Chapters 1, 3, 10 and 11, so the figure numbers in the per-chapter sections below are the planned ones.

---

## Chapter 1 — The AOCS of a small spacecraft

**Learning outcomes.** The reader will be able to:
1. State the functions of an AOCS (determination, control, momentum management, safe-mode support, orbit-control support) and map each to EOSAT-1 hardware.
2. Derive AOCS-level requirements (pointing, knowledge, stability, slew, safe-mode power) from a payload and mission need, in ECSS-E-ST-60-10C indices.
3. Select an AOCS architecture for a stated pointing class and justify it with a trade table.
4. Read ECSS-E-ST-60-30C's requirement structure and name the NASA equivalents of its terms.

**Outline.**
- 1.1 What an AOCS does
  - 1.1.1 Determination, control and the loop
  - 1.1.2 Momentum management and the external torque budget
  - 1.1.3 AOCS, ADCS and GN&C: ECSS and NASA names
- 1.2 From mission need to AOCS requirements
  - 1.2.1 Payload-driven requirements: boresight, knowledge, stability
  - 1.2.2 Platform-driven requirements: power, communications, thermal, propulsion
  - 1.2.3 Writing the requirements in ECSS-E-ST-60-10C form
- 1.3 Architecture classes for small spacecraft
  - 1.3.1 Passive and magnetic-only
  - 1.3.2 Wheels plus rods with coarse sensors
  - 1.3.3 Wheels plus star trackers
  - 1.3.4 Two-stage pointing (ASTERIA)
- 1.4 EOSAT-1's AOCS
  - 1.4.1 Hardware and its placement (body frame of ruling Q4)
  - 1.4.2 Mode set at a glance
  - 1.4.3 The simulator model and how this book uses it
- 1.5 The AOCS life cycle and this book's route through it

**EOSAT-1 worked examples.**
- WE1.1 Requirement flow-down from the imager: inputs `payload.yaml` pixel_pitch_um 5.5, focal_length_mm 84.5, line_rate_hz 244; `orbit.yaml` altitude_km 513; `activity_types.yaml` gates 0.05° and 0.005 ° s⁻¹; manual knowledge 0.05° 3σ. Method: IFOV, GSD, smear and geolocation (H8), then the proposed requirement set E2 `[EXTENSION]`. Result: IFOV 13.4″, smear 0.006 pixel, geolocation 448 m. Check: GSD equals payload.yaml's 33.4 m.
- WE1.2 Architecture trade for EOSAT-1: candidate classes of §1.3 scored against E2, mass, power (`aocs.yaml control.modes.*.power_w`) and cost; method: weighted matrix (D2 method). Result: wheels + trackers, as configured.

**Figures.**
- Fig 1.1 AOCS functional block diagram with EOSAT-1 units (`fig_S4_01_1_aocs_blocks.py`, matplotlib boxes; data: `aocs.yaml`, `geometry.yaml`).
- Fig 1.2 EOSAT-1 unit placement in the body frame (`fig_S4_01_3_unit_layout.py`, 3D wireframe; data: `geometry.yaml` positions and boresights).
- Fig 1.3 Pointing class versus architecture map (`fig_S4_01_2_arch_map.py`; data: table in the chapter drawn from NASA-SOA-2026 ranges once the tables are read).

**Analysis scripts.** `analysis/00_baseline_check.py` (H8); `analysis/01_requirement_flowdown.py` (E2 derivation, swath-edge loss for APE 0.1°).

**Problems.**
1. Derive APE and AKE requirements for a 3 m GSD imager at 500 km with 10 km swath.
2. Repeat WE1.1 for EOSAT-1 at 450 km (the retired altitude) and say which requirements change.
3. Classify a laser-communication terminal's pointing need and pick an architecture.
4. Map ten ECSS-E-ST-60-30C requirement headings to NASA SE Handbook terms.
5. Score a magnetic-only EOSAT-1 against E2 and state which requirement fails first.
6. Estimate AOCS mass and power from the configured mode powers for a day of nominal imaging.

**Sources.** ECSS-E-ST-60-30C, ECSS-E-ST-60-10C, ECSS-TRN-E60-AOCS, NASA-SOA-2026, NASA-SEH-2016, PONG-2018, MIT-16851-2003, D1, EOSAT1-CFG.

**Words.** 6 500.

---

## Chapter 2 — Reference frames, time and attitude representations

**Learning outcomes.**
1. Define ECI (J2000/GCRF), ECEF (ITRF), LVLH and body frames and convert vectors between them.
2. Convert between DCM, Euler angles, Euler axis/angle, quaternion, rotation vector and MRP, and state each one's singularities and costs.
3. State a quaternion convention completely (scalar position, Hamilton or JPL product, active or passive, frame mapping) and translate between conventions without sign errors.
4. Compute the attitude error between two attitudes and its small-angle vector.

**Outline.**
- 2.1 Frames used in attitude work
  - 2.1.1 Inertial frames and the time scales behind them
  - 2.1.2 Earth-fixed frame and GMST
  - 2.1.3 Orbit frames: LVLH and the EOSAT-1 nominal frame
  - 2.1.4 Body and unit frames, alignment matrices
- 2.2 Direction cosine matrices
  - 2.2.1 Properties and elementary rotations
  - 2.2.2 Composition and the order of rotations
- 2.3 Euler angles
  - 2.3.1 Sequences and gimbal lock
  - 2.3.2 Roll, pitch and yaw for a nadir pointer
- 2.4 Euler axis, quaternions and the rotation vector
  - 2.4.1 Euler's theorem and the axis–angle pair
  - 2.4.2 Quaternion algebra and the two product conventions
  - 2.4.3 From quaternion to DCM and back (Shepperd's method)
  - 2.4.4 Modified Rodrigues parameters and shadow sets
- 2.5 Attitude errors
  - 2.5.1 Error quaternion and small-angle vector
  - 2.5.2 Distance between attitudes
- 2.6 The EOSAT-1 convention, stated once

**EOSAT-1 worked examples.**
- WE2.1 Nominal attitude quaternion at a given epoch: inputs `orbit.yaml` TLE and t0_epoch, `aocs_basic.nominal_body_dcm` (BODY_FROM_LVLH = diag(1, −1, −1)), `geometry.yaml quaternion: xyzw, eci_to_body`. Method: propagate to t0 + 600 s, build LVLH, apply the 180° turn about X, convert with `dcm_to_quat`; repeat by hand with Shepperd's method. Check: the two quaternions agree to 1 × 10⁻¹²; C Cᵀ = I.
- WE2.2 Error between the estimated and reference quaternion as the simulator computes it (`quat_error_vec`), compared with `quat_angle_deg`. Check: small-angle limit 2|q_v| equals the full angle to 10⁻⁶ rad below 1°.

**Figures.**
- Fig 2.1 ECI, LVLH and EOSAT-1 body frames along the orbit (`fig_S4_02_1_frames.py`; data: orbit propagation from `orbit.yaml`).
- Fig 2.2 Gimbal lock of a 3-2-1 sequence (`fig_S4_02_2_gimbal_lock.py`; synthetic).
- Fig 2.3 Convention translation table drawn as a diagram (`fig_S4_02_3_conventions.py`).

**Analysis scripts.** `analysis/02_frames_quaternions.py` (WE2.1–2.2; checks against `smo_common.attitude`).

**Problems.**
1. Convert a 3-2-1 Euler set to a quaternion two ways.
2. Show that q and −q give the same DCM.
3. Find the attitude error between nadir and sun pointing at orbit noon for β = −20.8°.
4. Translate a JPL-convention quaternion from a vendor's ICD into the EOSAT-1 convention.
5. Derive the MRP shadow-set switch and give the switching rule.
6. Count operations for DCM versus quaternion composition.
7. Recover GMST from an ECI position and longitude as `gmst_from_position` does, and bound its error.

**Sources.** SOLA-2017, MARKLEY-2007, MIT-1607-2009, EOSAT1-SIM; further reading Markley & Crassidis (pending verification).

**Words.** 7 500.

---

## Chapter 3 — Attitude kinematics and rigid-body dynamics

**Learning outcomes.**
1. Write and integrate the quaternion kinematic equation and keep the norm constraint.
2. Derive Euler's equations for a rigid body and for a body carrying wheels (gyrostat).
3. Compute inertia tensors of composite bodies, including deployables, and principal axes.
4. Analyse torque-free motion and the stability of spin about the major, minor and intermediate axes, including energy dissipation.
5. Linearise the attitude dynamics about LVLH and find gravity-gradient stability regions.

**Outline.**
- 3.1 Kinematics
  - 3.1.1 Angular velocity and the transport theorem
  - 3.1.2 Quaternion kinematics and its integration
  - 3.1.3 Numerical integration and norm drift (RK4 versus exponential map)
- 3.2 Mass properties
  - 3.2.1 Inertia tensor, parallel-axis theorem, principal axes
  - 3.2.2 Stowed and deployed configurations of EOSAT-1
  - 3.2.3 Measuring mass properties
- 3.3 Rigid-body dynamics
  - 3.3.1 Euler's equations
  - 3.3.2 Torque-free motion and polhodes
  - 3.3.3 Spin stability and the major-axis rule
- 3.4 Bodies with momentum devices
  - 3.4.1 Gyrostat equations with a wheel cluster
  - 3.4.2 Total momentum and its conservation
- 3.5 Motion about the orbit frame
  - 3.5.1 Linearised equations about LVLH
  - 3.5.2 Gravity-gradient stability (Lagrange and DeBra–Delp regions)
- 3.6 Flexible appendages: when rigid is not enough

**EOSAT-1 worked examples.**
- WE3.1 Inertia stowed and deployed: inputs `aocs.yaml mass_properties`, `geometry.yaml bus.size_m`, `geometry.yaml wings`, `eps.yaml` wing mass comment (1.07 kg). Method: box plus thin plates (H2). Result: stowed 0.180/0.150/0.060 kg m², deployed estimate 0.43/0.14/0.30 `[EXTENSION E1]`. Check: configured/box ratios 0.97–1.04.
- WE3.2 Separation tumble: inputs 14 ° s⁻¹ (aocs.yaml sweep), configured inertia. Method: integrate torque-free motion; plot polhode; compute energy and momentum. Check: |H| and T constant to integration tolerance; reproduces `test_momentum_conservation_free_body`.
- WE3.3 Gravity-gradient stability of EOSAT-1 in its nominal attitude: inertia ratios k_R, k_Y for stowed and deployed tensors. Result: location in the stability diagram. Check: limiting case of a symmetric body.

**Figures.**
- Fig 3.1 Polhodes on the momentum ellipsoid for the stowed tensor (`fig_S4_03_2_polhode.py`; data: `analysis/03_rigid_body.py`).
- Fig 3.2 Intermediate-axis instability run (`fig_S4_03_3_tennis_racket.py`).
- Fig 3.3 Gravity-gradient stability diagram with EOSAT-1 marked (`fig_S4_03_4_gg_stability.py`; data: H2).
- Fig 3.4 Quaternion norm drift: Euler, RK4 with and without renormalisation (`fig_S4_03_1_norm_drift.py`).

**Analysis scripts.** `analysis/03_rigid_body.py`, `analysis/03_gg_stability.py`.

**Problems.**
1. Inertia of EOSAT-1 with one wing failed to deploy; new principal axes.
2. Spin about each principal axis with 1 % energy dissipation: which spins survive?
3. Wheel bias momentum (four wheels at 1200 rpm, signs as configured): net body momentum.
4. Derive the gyrostat equation used in `aocs_basic._rk4_step`.
5. Time for the norm of an un-normalised quaternion to drift by 10⁻³ under Euler integration at h = 0.5 s and 1 ° s⁻¹.
6. Linearise about LVLH and find the roll–yaw coupling frequency for the stowed tensor.
7. Explain from Phadnis (2018) why a flexible deployable bounds controller gain.

**Sources.** MIT-1607-2009, PHADNIS-2018, NASA-SP-8024, EOSAT1-SIM; further reading Hughes, Sidi (pending verification).

**Words.** 8 000.

---

## Chapter 4 — The orbital environment and disturbance torques

**Learning outcomes.**
1. Evaluate the geomagnetic field with a dipole and with IGRF and quantify the dipole's error along an SSO.
2. Compute gravity-gradient, aerodynamic, solar radiation pressure and residual-dipole torques from first principles, per surface where needed.
3. Separate secular from cyclic disturbance momentum in the body frame and bound wheel loading per orbit.
4. Choose worst cases and solar-cycle cases defensibly (ECSS-E-ST-10-04C models).

**Outline.**
- 4.1 Environment models an AOCS needs
  - 4.1.1 Geomagnetic field: dipole, tilted dipole, IGRF and WMM
  - 4.1.2 Thermospheric density: NRLMSIS 2.0 and solar activity
  - 4.1.3 Sun position, eclipse and β angle
- 4.2 Gravity-gradient torque
  - 4.2.1 Derivation and vector form
  - 4.2.2 Worst case and its attitude
- 4.3 Aerodynamic torque
  - 4.3.1 Free-molecular flow and surface models
  - 4.3.2 Centre-of-pressure offsets and the plate model
- 4.4 Solar radiation pressure torque
- 4.5 Residual magnetic dipole torque and magnetic cleanliness
- 4.6 Internal and other torques: thrust misalignment, slosh, outgassing
- 4.7 Momentum accumulation: secular and cyclic terms
- 4.8 EOSAT-1 disturbance budget

**EOSAT-1 worked examples.**
- WE4.1 Worst-case torques at 513 km: inputs `aocs.yaml disturbances` (residual_dipole_am2 (0.008, −0.005, 0.006), drag_area 0.06 m², cp_cg 0.03 m, srp_area 0.34 m², cd 2.2, cr 1.5, rho 2.0 × 10⁻¹²), inertia, `orbit.yaml`. Method: H3. Result: 0.22, 0.23, 0.12, 0.55 µN m; RSS 0.65 µN m. Check: vector search for gravity gradient; comparison with the aocs.yaml comments (finding B2).
- WE4.2 Field model error: tilted dipole of `smo_common.attitude.igrf_dipole_eci` against IGRF-13 along one day of the EOSAT-1 orbit. Method: T1 with IGRF coefficients. Result: magnitude and direction error statistics. Check: IGRF test values (ALKEN-2021).
- WE4.3 Momentum per orbit in the nominal attitude: integrate the body-frame torque from a simulator run (`analysis/sim_nominal_orbit.py`, telemetry 0x02BE–0x02C0 disturbance diagnostics) and from T1. Result: secular 1.3 mN m s per orbit from drag (H4), cyclic dipole term 0.25 mN m s. Check: two methods agree; bound 3.7 mN m s per orbit.
- WE4.4 Solar-cycle sensitivity: density at 513 km for three activity levels `[EXTENSION E3]`.

**Figures.**
- Fig 4.1 |B| and field direction along one EOSAT-1 orbit, dipole vs IGRF (`fig_S4_04_1_field_orbit.py`; data: T1 output).
- Fig 4.2 Density at 513 km across a solar cycle (`fig_S4_04_2_density.py`; data: NRLMSIS 2.0 via T1).
- Fig 4.3 The four torques along an orbit in the nominal attitude (`fig_S4_04_3_torques_orbit.py`; data: simulator CSV).
- Fig 4.4 Body-frame momentum accumulation over three orbits (`fig_S4_04_4_momentum.py`; data: simulator CSV and T1).
- Fig 4.5 Torque magnitudes against altitude 300–800 km for EOSAT-1 (`fig_S4_04_5_torque_altitude.py`).

**Analysis scripts.** `analysis/00_baseline_check.py` (H3, H4); `analysis/04_field_models.py`; `analysis/04_momentum_orbit.py`; `analysis/sim_nominal_orbit.py`.

**Problems.**
1. Altitude at which EOSAT-1's aerodynamic torque equals the dipole torque, at solar minimum and maximum.
2. Plate-model aerodynamic torque with wings deployed at drive angle 0° and 90°.
3. Reduce the residual dipole to meet a 0.3 µN m total; which components dominate?
4. Gravity-gradient torque in sun-pointing (COARSE_SUN) attitude at orbit noon.
5. Show that a constant LVLH torque is secular for a nadir pointer and a constant inertial torque is cyclic.
6. Thrust-misalignment torque for EOSAT-1's thruster (`prop.yaml`) with a 1 mm offset: can the wheels hold attitude during a burn?
7. Derive the cyclic momentum amplitude of a torque varying at 2n.
8. Compare WMM2025 and IGRF-14 at one point and comment on the use of each.

**Sources.** NASA-SP-8024, NASA-SP-8058, NASA-SP-8027, NASA-SP-8018, ALKEN-2021, NOAA-IGRF14, CHULLIAT-2025, EMMERT-2021, ECSS-E-ST-10-04C-R1, D1, EOSAT1-CFG, EOSAT1-SIM.

**Words.** 7 500.

---

## Chapter 5 — Attitude sensors

**Learning outcomes.**
1. Explain the measurement principle and error model of magnetometers, sun sensors, star trackers, gyros and GNSS receivers.
2. Read a sensor datasheet in ECSS-E-ST-60-20C and -21C terms and convert its figures to the 1σ, per-axis inputs a filter or budget needs.
3. Compute and interpret an Allan deviation plot to extract ARW, bias instability and rate random walk.
4. Place sensors to meet field-of-view and exclusion constraints over the orbit.
5. Write a calibration model for a magnetometer and a gyro.

**Outline.**
- 5.1 Error models common to all sensors
  - 5.1.1 Bias, scale factor, misalignment, noise
  - 5.1.2 Time correlation and the Allan variance
- 5.2 Magnetometers
  - 5.2.1 Fluxgate and magnetoresistive principles
  - 5.2.2 Spacecraft field contamination and booms
  - 5.2.3 Calibration on ground and in flight
- 5.3 Sun sensors
  - 5.3.1 Cosine heads and the six-head sun vector
  - 5.3.2 Fine and digital sun sensors; albedo
- 5.4 Star trackers
  - 5.4.1 Optics, centroiding and noise-equivalent angle
  - 5.4.2 Star identification and lost-in-space
  - 5.4.3 Exclusion angles, rate limits and availability
  - 5.4.4 ECSS-E-ST-60-20C error terms
- 5.5 Gyroscopes
  - 5.5.1 MEMS, FOG and their error terms
  - 5.5.2 Allan deviation in practice
  - 5.5.3 Temperature, saturation and dead axes
- 5.6 GNSS receivers for attitude work
  - 5.6.1 Position for field and nadir references
  - 5.6.2 Antenna look-direction as a reference vector (NEOSSat)
- 5.7 EOSAT-1's sensor suite

**EOSAT-1 worked examples.**
- WE5.1 Star tracker availability: inputs `geometry.yaml star_trackers`, exclusion 15° [config] and 45° [MDA-NST, E4], β −20.8° and −31.2°. Method: H7 geometry. Result: ST1 blinded 22.7 % / 19.0 % per orbit at 45°, 0 % at 15°; ST2 never. Check: closed form.
- WE5.2 Gyro Allan deviation: inputs `aocs.yaml sensors.gyro` (arw_dps_rtsec 0.001, bias_tau_s 1800, bias_ss_dps 2.8 × 10⁻⁵) and EPSON-G370 (0.06 ° √h⁻¹, 0.8 ° h⁻¹). Method: generate synthetic rate data from both models, compute overlapping Allan deviation, read the slopes. Result: ARW agrees; bias floor differs by about 8× (E5). Check: slope −½ region matches the input ARW to 5 %.
- WE5.3 Six-head CSS sun vector: inputs head normals (manual §2.1.2), sun direction at a test attitude, cosine model with 2° noise (the MEKF's vector σ in `aocs_basic._tick_estimator`). Method: least-squares sun vector. Result: angular error distribution. Check: two-head minimum condition.
- WE5.4 Magnetometer calibration: inputs `AOCSState` mag_noise 50 nT and an injected bias; method: attitude-independent bias estimate against the tilted dipole (TWOSTEP-type scalar check, derived in-chapter). Check: recovers the injected bias within 3σ.

**Figures.**
- Fig 5.1 Allan deviation of the configured and datasheet gyro models (`fig_S4_05_1_allan.py`; data: `analysis/05_allan.py`).
- Fig 5.2 Sun angle to ST1 and ST2 boresights over an orbit at both β values, with exclusion lines (`fig_S4_05_2_st_sun_angle.py`; data: H7).
- Fig 5.3 Six-head CSS response and composite error over attitude (`fig_S4_05_3_css.py`).
- Fig 5.4 Star tracker error terms (NEA, LFE, bias) on a time axis (`fig_S4_05_4_st_errors.py`; data: `aocs.yaml sensors.star_tracker`).

**Analysis scripts.** `analysis/05_allan.py`, `analysis/05_css_sun_vector.py`, `analysis/05_mag_calibration.py`; H7 in `00_baseline_check.py`.

**Problems.**
1. Convert a datasheet "0.05° 3σ" accuracy into a per-axis 1σ NEA for a filter.
2. Boom length needed to bring a 0.01 A m² internal dipole's field below 50 nT at the magnetometer.
3. ST1 availability if EOSAT-1 flew a 13:30 LTAN orbit (β to be computed).
4. Allan deviation of a gyro with a 30 K temperature swing using `tempco_dps_per_k`.
5. Albedo error in a cosine sun sensor at the terminator.
6. Why does DETUMBLE rely on the magnetometer and not on the gyros (gyro max_rate_dps 400)?
7. Estimate attitude knowledge from CSS + magnetometer only and compare with the 1.5° COARSE_SUN pointing σ.
8. Design the NEOSSat-style GPS antenna vector backup for EOSAT-1's zenith GPS antenna.

**Sources.** ECSS-E-ST-60-20C-R2, ECSS-E-ST-60-21C, ECSS-TRN-E60-ST, NASA-SP-8026, NASA-SP-8047, NASA-SOA-2026, MDA-NST, EPSON-G370, EAGLESON-2018, HONG-2018, DIGREGORIO-2018, FOWEE-2018, BROWN-2017, CUBESPACE, EOSAT1-CFG.

**Words.** 8 500.

---

## Chapter 6 — Reaction wheels and magnetorquers

**Learning outcomes.**
1. Model a reaction wheel (inertia, torque limit, motor lag, friction, speed limit) and its reaction on the body.
2. Compute the momentum and torque envelopes of a wheel cluster and allocate torque with the pseudo-inverse and the null space.
3. Size wheels and rods against a disturbance budget, slew requirement and dump time.
4. Model a magnetorquer and compute its authority over an orbit.
5. Describe wheel failure modes (bearing degradation, zero-crossing friction) and their telemetry signatures.

**Outline.**
- 6.1 Reaction wheels
  - 6.1.1 Construction and the wheel equation
  - 6.1.2 Friction, stiction and zero crossings
  - 6.1.3 Imbalance and jitter
  - 6.1.4 Bearings, lubricants and life
- 6.2 Wheel clusters
  - 6.2.1 Distribution matrix and envelopes
  - 6.2.2 Pseudo-inverse allocation and the null space
  - 6.2.3 Bias speeds and zero-crossing avoidance
  - 6.2.4 Operating on three of four wheels
- 6.3 Magnetorquers
  - 6.3.1 Air-core coils and ferromagnetic rods
  - 6.3.2 Authority, saturation and residual moment
  - 6.3.3 Interaction with the magnetometer
- 6.4 Thrusters for attitude: a short note
- 6.5 Sizing the EOSAT-1 actuators

**EOSAT-1 worked examples.**
- WE6.1 Pyramid envelope: inputs `aocs.yaml reaction_wheels` (rotor_inertia 5.2 × 10⁻⁵, max_speed_rpm 5500, pyramid az 45/135/225/315°, el 30°). Method: LP and closed form (H4). Result: 73.4 / 73.4 / 59.9 mN m s. Check: closed form; finding B1.
- WE6.2 Three-of-four condition number and torque margin: inputs as above; method: condition number of every 3-wheel subset. Result: aocs.yaml states 2.175 for every subset; S4 recomputes. Check: R3 note's 4.4 µN m peak against 2 mN m.
- WE6.3 Slew sizing: a 30° slew in 120 s with the configured slew rate cap; required torque and momentum against wheel limits; compare with `test_slew_30deg_completes_and_resumes_nominal`.
- WE6.4 Bearing degradation signature: inject the simulator's bearing degradation and plot speed, current and body torque (`analysis/sim_bearing_fault.py`). Check: friction law in `_apply_wheel_torque`.
- WE6.5 Rod authority over an orbit: inputs max_dipole 1.6 A m², tilted dipole field. Result: 40–79 µN m (H5); fraction of the orbit each body axis is poorly controllable.

**Figures.**
- Fig 6.1 Wheel momentum envelope of the 30° pyramid (`fig_S4_06_1_envelope.py`; data: `analysis/06_wheel_envelope.py`).
- Fig 6.2 Wheel model block diagram (`fig_S4_06_2_wheel_model.py`).
- Fig 6.3 Friction torque against speed with stiction band (`fig_S4_06_3_friction.py`; data: `aocs.yaml coulomb_friction_nm`, `viscous_friction_nm_per_rads`).
- Fig 6.4 Bearing fault signature (`fig_S4_06_4_bearing_fault.py`; data: simulator CSV).
- Fig 6.5 Rod torque authority per body axis over an orbit (`fig_S4_06_5_rod_authority.py`; data: T1).

**Analysis scripts.** `analysis/06_wheel_envelope.py`, `analysis/06_slew_sizing.py`, `analysis/sim_bearing_fault.py`.

**Problems.**
1. Envelope of a pyramid with 20° and 45° elevation; choose for EOSAT-1.
2. Null-space vector of the configured pyramid and the bias speeds it permits.
3. Time to spin a wheel from 0 to 1200 rpm at 2 mN m and the body rate this causes with no control.
4. Wheel power at 4000 rpm from the friction law.
5. Rod sizing to dump 20 mN m s in one orbit with half the time spent near the magnetic equator.
6. Jitter at 20 Hz from a stated imbalance `[EXTENSION E6]`.
7. A wheel fails at 5000 rpm: momentum dumped into the body and the resulting rate.
8. Compare RWp015/050/100 (MDA-RW) for EOSAT-1 on mass and margin.

**Sources.** NASA-SOA-2026, FRESE-2019, GURRISI-2010, NASA-SP-8018, MDA-RW, NSS-MTQ, CUBESPACE, D1, EOSAT1-CFG, EOSAT1-SIM.

**Words.** 7 500.

---

## Chapter 7 — Attitude from vector observations

**Learning outcomes.**
1. Solve the two-vector attitude problem with TRIAD and state how its accuracy depends on vector order and separation angle.
2. Pose Wahba's problem and solve it with Davenport's q-method, QUEST and the SVD method.
3. Compute the attitude covariance of a vector-based solution and its degeneracy as vectors become collinear.
4. Average quaternions from two star trackers optimally.

**Outline.**
- 7.1 The two-vector problem and TRIAD
- 7.2 Wahba's problem
  - 7.2.1 The loss function and the attitude profile matrix
  - 7.2.2 Davenport's q-method
  - 7.2.3 QUEST and its characteristic equation
  - 7.2.4 SVD and other solutions
- 7.3 Accuracy and observability
  - 7.3.1 Covariance of the estimate
  - 7.3.2 Collinear vectors and the EOSAT-1 TRIAD gate
- 7.4 Combining two star trackers: quaternion averaging
- 7.5 EOSAT-1's coarse determination path

**EOSAT-1 worked examples.**
- WE7.1 TRIAD in COARSE_SUN: inputs CSS sun vector (2° noise), magnetometer field (50 nT noise), tilted-dipole reference, the simulator's gate |ŝ × B̂| > 0.17 (`_tick_estimator`). Method: TRIAD (`smo_common.attitude.triad`) and q-method on the same data over an orbit. Result: error statistics and gate outages. Check: noise-free case, TRIAD = q-method to machine precision.
- WE7.2 Sun–field separation angle over an EOSAT-1 orbit and the fraction of time the TRIAD gate rejects a fix.
- WE7.3 Dual-tracker fusion: ST1 and ST2 noise from `aocs.yaml` (6″ cross, 40″ roll) with the 45° cant; quaternion averaging (MARKLEY-2007). Result: fused covariance; the roll axis is observed by the other tracker's cross axis. Check: Monte Carlo against analytic covariance.

**Figures.**
- Fig 7.1 TRIAD error against separation angle (`fig_S4_07_1_triad_angle.py`; data: `analysis/07_vector_methods.py`).
- Fig 7.2 Sun–field angle along the orbit with the 0.17 gate (`fig_S4_07_2_sun_field_angle.py`).
- Fig 7.3 Error ellipses for one and two trackers (`fig_S4_07_3_dual_st.py`).

**Analysis scripts.** `analysis/07_vector_methods.py` (uses T3).

**Problems.**
1. TRIAD with the vectors swapped: when does order matter?
2. q-method by hand for three noiseless vectors.
3. Show the q-method and QUEST give the same answer and compare operation counts.
4. Covariance of TRIAD at 30° separation.
5. Optimal cant angle for ST2 to balance roll observability against sun exclusion.
6. Fraction of a day EOSAT-1 lacks a coarse fix in eclipse and what the estimator then does.

**Sources.** MARKLEY-2007, SOLA-2017, EOSAT1-SIM, BASILISK (CSSEst module); further reading Wahba, Black, Shuster & Oh, Markley & Crassidis (pending verification).

**Words.** 6 500.

---

## Chapter 8 — Attitude estimation with the multiplicative extended Kalman filter

**Learning outcomes.**
1. Derive the error-state (multiplicative) EKF for attitude and gyro bias, including propagation, update and reset.
2. Set process noise from gyro ARW and rate random walk and measurement noise from star tracker NEA and low-frequency error.
3. Test a filter for consistency (NEES, NIS, innovation whiteness) and detect divergence.
4. Design innovation gating and handling of sensor outages, dead axes and saturated gyros.
5. Read and verify the EOSAT-1 `MEKF6` implementation.

**Outline.**
- 8.1 Why a multiplicative filter
- 8.2 The gyro-driven state model
  - 8.2.1 Error state and its propagation
  - 8.2.2 Discrete transition and process noise
- 8.3 Measurement updates
  - 8.3.1 Star tracker quaternion update
  - 8.3.2 Vector updates: sun and magnetic field
  - 8.3.3 Joseph form and the reset
- 8.4 Tuning
  - 8.4.1 From datasheet to Q and R
  - 8.4.2 Steady-state accuracy (Farrenkopf-type result, derived in Appendix D)
- 8.5 Consistency and robustness
  - 8.5.1 NEES and NIS tests
  - 8.5.2 Innovation gating and rejected fixes
  - 8.5.3 Outages, eclipse coasting and dead axes
- 8.6 Other filters: UKF, sun-line filters (Basilisk), complementary filters
- 8.7 EOSAT-1's MEKF6, line by line

**EOSAT-1 worked examples.**
- WE8.1 Steady-state knowledge: inputs `aocs.yaml sensors` (ARW 0.001 ° s⁻¹ᐟ², bias σ 2.8 × 10⁻⁵ ° s⁻¹, τ 1800 s; NEA 6″/40″; LF bias 3″; misalignment 15″), ST rate 1 Hz NOMINAL, 4 Hz FINE. Method: analytic steady state and a `MEKF6` run. Result: 3σ knowledge against the manual's typical 0.015° and budget 0.05°. Check: analytic vs simulated within 20 %.
- WE8.2 Eclipse coast without tracker: knowledge growth in 35.2 min (O1 longest eclipse) with configured and datasheet (E5) bias. Check: `test_knowledge_grows_without_star_tracker`.
- WE8.3 Consistency test: 50-run Monte Carlo NEES of `MEKF6` against truth (`analysis/sim_mekf_montecarlo.py`). Check: NEES within the χ² band at 95 %.
- WE8.4 Innovation gate: inject a wild star-tracker fix and show rejection (`test_innovation_gate_rejects_wild_fix`).

**Figures.**
- Fig 8.1 MEKF block diagram with the EOSAT-1 sensor set (`fig_S4_08_1_mekf_blocks.py`).
- Fig 8.2 Estimation error and ±3σ bounds over an orbit (`fig_S4_08_2_error_bounds.py`; data: simulator CSV).
- Fig 8.3 Knowledge growth during a tracker outage (`fig_S4_08_3_outage.py`).
- Fig 8.4 NEES Monte Carlo (`fig_S4_08_4_nees.py`).

**Analysis scripts.** `analysis/08_mekf_steady_state.py`, `analysis/sim_mekf_montecarlo.py`, `analysis/sim_eclipse_coast.py`.

**Problems.**
1. Derive the discrete transition Φ to second order as `MEKF6` uses it.
2. Why does the filter keep NEA and LF bias separate in R (see `_R_nea`, `_R_bias`)?
3. Tune Q for the datasheet gyro and predict the new eclipse error.
4. Show why an additive quaternion EKF breaks the norm constraint.
5. Effect of a 50 ms star-tracker time-tag error at the nadir rate.
6. Design a gate threshold for a 1 % false-rejection rate.
7. Add a magnetometer bias state: observability conditions.
8. Compare `MEKF6` with Basilisk's InertialUKF on the same data.

**Sources.** SOLA-2017, MARKLEY-2007, ECSS-E-ST-60-21C, ECSS-E-ST-60-20C-R2, EPSON-G370, DIGREGORIO-2018, BASILISK, EOSAT1-SIM; further reading Lefferts et al., Markley & Crassidis (pending verification).

**Words.** 8 500.

---

## Chapter 9 — Rate damping, magnetic pointing and momentum management

**Learning outcomes.**
1. Derive the B-dot law and its energy-dissipation property; estimate detumble time and explain why the simple estimate is optimistic.
2. Choose a B-dot gain against magnetometer noise and rod saturation.
3. Design a magnetic sun-acquisition law with rods only.
4. Derive the cross-product momentum-dumping law and choose its gain relative to the field rotation rate.
5. Plan momentum management for a mission (desat triggers, scheduling, imaging inhibits).

**Outline.**
- 9.1 Rate damping with B-dot
  - 9.1.1 The law and why it dissipates energy
  - 9.1.2 What B-dot cannot damp
  - 9.1.3 Detumble time: estimate and simulation
  - 9.1.4 Gain choice, noise and filtering
- 9.2 Magnetic pointing
  - 9.2.1 Sun acquisition with rods
  - 9.2.2 EOSAT-1's COARSE_SUN without wheels
- 9.3 Momentum dumping
  - 9.3.1 The cross-product law
  - 9.3.2 Gain versus field rotation: locking and free running
  - 9.3.3 Bang-bang dumping and why it fails here
- 9.4 Momentum management in operations
- 9.5 Thruster unloading: a short note

**EOSAT-1 worked examples.**
- WE9.1 Detumble from separation: inputs bdot_gain 5 × 10⁵, max_dipole 1.6 A m², 14 ° s⁻¹, exit 0.5 ° s⁻¹ for 30 s, stowed inertia. Method: closed form and RK4 (H6), then the simulator. Result: 2279 s, 4086 s, 4322 s. Check: the closed form omits the undamped rate about B̂ and the field rotation; the two simulations agree within 6 %.
- WE9.2 Gain sweep: simulator from 14 ° s⁻¹ at k = 5 × 10⁵, 1.5 × 10⁶, 4 × 10⁶ (`analysis/sim_bdot_sweep.py`); reproduces the aocs.yaml finding that higher gain is slower because it amplifies differentiated noise.
- WE9.3 Rod-only sun acquisition: inputs `coarse_sun_mag` (kp 6 × 10⁻⁵, k 1 × 10⁶, kd 5 × 10⁻³) from LEOP-005 initial conditions. Result: first < 15° at about 8 min (aocs.yaml). Check against DEBOIS-2017 strategies.
- WE9.4 Dump of 20 mN m s: inputs gain_per_s 0.002, deadband 5 × 10⁻⁴, timeout 3600 s. Method: simulator and T1. Result: 1521 s to 5 mN m s, 2857 s to 1 mN m s (aocs.yaml); minimum 417 s (H5). Check: Basilisk mtbMomentumManagement on the same case.

**Figures.**
- Fig 9.1 Body-rate magnitude during detumble, simulation vs closed form (`fig_S4_09_1_detumble.py`; data: H6 and simulator CSV).
- Fig 9.2 Detumble time against gain with noise (`fig_S4_09_2_gain_sweep.py`).
- Fig 9.3 Dump time against k/2n showing the two asymptotes (`fig_S4_09_3_desat_gain.py`; data: `analysis/09_desat_gain.py`).
- Fig 9.4 Wheel speeds and rod duty during a dump (`fig_S4_09_4_dump.py`).

**Analysis scripts.** `analysis/00_baseline_check.py` (H5, H6), `analysis/09_desat_gain.py`, `analysis/sim_bdot_sweep.py`, `analysis/sim_dump.py`.

**Problems.**
1. Prove ω·τ ≤ 0 for B-dot with ideal Ḃ.
2. Detumble time with the deployed inertia (E1).
3. Detumble with one rod failed.
4. Magnetometer sample rate needed for B-dot at 14 ° s⁻¹.
5. Optimum dump gain from the two asymptotes k/ω_B² and 2/k.
6. Schedule dumps around EOSAT-1's imaging plan with the desat_inhibit rule.
7. What happens to B-dot if the magnetometer fails (single string)?
8. Bang-bang vs linear dump: explain the aocs.yaml result.

**Sources.** NASA-SP-8018, DEBOIS-2017, BASILISK-MTB, EOSAT1-CFG, EOSAT1-SIM; further reading Stickler & Alfriend (pending verification).

**Words.** 7 500.

---

## Chapter 10 — Three-axis control with reaction wheels

**Learning outcomes.**
1. Derive quaternion-feedback PD and PID laws and prove stability with a Lyapunov function.
2. Choose gains from bandwidth and damping (K_p = 2Iω_n², K_d = 2ζIω_n) and check them against sensor noise, sample rate, actuator limits and flexible modes.
3. Track a rotating reference (LVLH nadir) with feed-forward and gyroscopic compensation.
4. Plan rate-limited slews and handle large-angle acquisition without saturating.
5. Analyse the closed loop in the frequency domain, including discretisation and delay.

**Outline.**
- 10.1 Error dynamics and the quaternion PD law
  - 10.1.1 Lyapunov stability
  - 10.1.2 Gains from bandwidth and damping
  - 10.1.3 Integral action and anti-windup
- 10.2 Tracking a moving reference
  - 10.2.1 Reference generation: LVLH, inertial, sun, target
  - 10.2.2 Feed-forward and gyroscopic terms
- 10.3 Large-angle manoeuvres
  - 10.3.1 Eigenaxis slews and rate limits
  - 10.3.2 Saturating the error for acquisition
- 10.4 The loop in the frequency domain
  - 10.4.1 Sample rate, delay and discretisation
  - 10.4.2 Noise transmission and the knowledge–control trade
  - 10.4.3 Flexible modes and gain limits
- 10.5 EOSAT-1's control modes

**EOSAT-1 worked examples.**
- WE10.1 Gains per mode: inputs `aocs.yaml control.modes` (NOMINAL ω_n 0.040, ζ 0.70; FINE 0.080, 0.75; SLEW 0.060, 0.90; DESAT 0.020, 0.70), stowed inertia. Method: compute K_p, K_d, settling time, phase margin with the 0.5 s step. Result: NOMINAL settling about 143 s; ω_n h = 0.04. Check: `test_nominal_steady_state_error_band`.
- WE10.2 Nadir tracking: steady-state error with and without feed-forward at n = 1.10 × 10⁻³ rad s⁻¹ (`test_nadir_tracking_pitch_rate`).
- WE10.3 120° acquisition with the rate cap: the saturated-error rule in `_pd_torque` keeps the rate below the cap; compare with an unsaturated PD that reaches about 5 ° s⁻¹ (code comment).
- WE10.4 FINE_POINT on three wheels: inputs R3 note (0.0188° vs 0.0208°), deadband ×4. Method: simulator. Check: aocs.yaml measured values.
- WE10.5 Deployed-wing check: first wing mode `[interface S1]` against FINE bandwidth.

**Figures.**
- Fig 10.1 Closed-loop block diagram with feed-forward (`fig_S4_10_3_loop.py`).
- Fig 10.2 Bode plots per mode (`fig_S4_10_4_bode.py`; data: `analysis/10_loop_design.py`).
- Fig 10.3 Slew time history with rate cap (`fig_S4_10_2_slew.py`; data: simulator CSV).
- Fig 10.4 Pointing error NOMINAL vs FINE vs FINE on three wheels (`fig_S4_10_5_fine_three_wheels.py`).

**Analysis scripts.** `analysis/10_loop_design.py`, `analysis/sim_slew.py`, `analysis/sim_fine_three_wheels.py`.

**Problems.**
1. Prove stability of the PD law with V = ½ωᵀIω + 2K_p(1 − q₄) (diagonal-gain case).
2. Gains for EOSAT-1 with the deployed tensor at the same ω_n.
3. Discretise the PD at 2 Hz and find the phase loss at FINE bandwidth.
4. Integral gain that removes the drag offset in FINE without destabilising the loop.
5. Wheel torque for a 30° slew in 2 min; compare with 2 mN m.
6. Noise transmission: pointing jitter from ST NEA at the FINE bandwidth.
7. Show why the per-axis torque gains (S6 register) change the loop and test one in the simulator.

**Sources.** ECSS-E-HB-60A, PONG-2018, PHADNIS-2018, BASILISK (mrpFeedback, mrpPD), EOSAT1-CFG, EOSAT1-SIM; further reading Wie et al., Sidi (pending verification).

**Words.** 8 000.

---

## Chapter 11 — Pointing and stability budgets

**Learning outcomes.**
1. Define the ECSS-E-ST-60-10C performance and knowledge indices and their windows.
2. Choose and justify a statistical interpretation (temporal, ensemble, mixed).
3. Build a pointing budget by the ESSB-HB-E-003 steps, classifying each error source by its time behaviour.
4. Propagate jitter through a structure to the line of sight and set an RPE requirement from a payload need.
5. Update a budget with flight data.

**Outline.**
- 11.1 The indices of ECSS-E-ST-60-10C
- 11.2 Statistical interpretations and confidence levels
- 11.3 The budget method of ESSB-HB-E-003
  - 11.3.1 Error sources and their classes
  - 11.3.2 Transfer to the line of sight
  - 11.3.3 Combination and margins
- 11.4 Jitter and stability
  - 11.4.1 Wheel disturbances and structural amplification
  - 11.4.2 Smear and registration for a pushbroom imager
- 11.5 Worst-case versus statistical budgets (PELIB)
- 11.6 The EOSAT-1 pointing budget

**EOSAT-1 worked examples.**
- WE11.1 Knowledge budget (AKE): inputs `aocs.yaml sensors.star_tracker` (NEA 6″/40″, LF 3″ 1σ, misalignment 15″), MEKF steady state (Chapter 8), timing, orbit knowledge from GPS. Method: T2. Result: AKE 3σ vs 0.05° (manual) and the typical 0.015°. Check: D1 §10.4 method gives the same RSS.
- WE11.2 APE budget in FINE: add control error (pointing_sigma 0.007°), thermoelastic (S2 interface), alignment. Result: APE 3σ against E2's 0.10°.
- WE11.3 RPE over 8.4 s: jitter at 20 Hz `[EXTENSION E6]`, ST noise through the FINE loop, rate stability. Result vs 6.7″ (E2).
- WE11.4 Cross-check with PEET (or its handbook example) for one case.

**Figures.**
- Fig 11.1 APE, MPE and RPE on a time history (`fig_S4_11_1_indices.py`; data: simulator FINE run).
- Fig 11.2 EOSAT-1 budget waterfall (`fig_S4_11_3_budget.py`; data: T2 output).
- Fig 11.3 Temporal vs ensemble interpretation (`fig_S4_11_2_interpretations.py`).
- Fig 11.4 Jitter transmissibility to the line of sight (`fig_S4_11_4_jitter.py`).

**Analysis scripts.** `analysis/11_budget_eosat1.py` (uses T2), `analysis/01_requirement_flowdown.py`.

**Problems.**
1. Classify ten EOSAT-1 error sources by time behaviour.
2. Recompute WE11.1 with ST2 only.
3. Temporal interpretation of an orbit-periodic thermoelastic error.
4. RPE requirement for 0.25-pixel band-to-band registration.
5. Budget margin if alignment knowledge doubles.
6. When is a worst-case budget preferable to a statistical one?
7. Update the budget from 30 days of telemetry (0x02A7 knowledge 3σ).

**Sources.** ECSS-E-ST-60-10C, ECSS-E-HB-60-10A, ESSB-HB-E-003, ECSS-TRN-E60-CP, ESA-PEET-2017, COURIE-2021, PONG-2018, D1, EOSAT1-CFG.

**Words.** 7 500.

---

## Chapter 12 — Modes, mode management and FDIR

**Learning outcomes.**
1. Design an AOCS mode set and transition logic with guards, dwell times and hysteresis.
2. Derive safe-mode requirements (sun pointing for power, minimum hardware, autonomy duration).
3. Write FDIR rules at unit, subsystem and system level with persistence and phase gating.
4. Analyse single-string items and design degraded modes.
5. Trace a fault from symptom to recovery in the simulator.

**Outline.**
- 12.1 Why modes
- 12.2 The EOSAT-1 mode set
  - 12.2.1 Modes 0–9 and their hardware
  - 12.2.2 Transition guards and dwell times
- 12.3 Safe mode design
- 12.4 FDIR for the AOCS
  - 12.4.1 Detection: limits, consistency, innovations
  - 12.4.2 Isolation and recovery levels
  - 12.4.3 Persistence, phase gating and false alarms
- 12.5 Single-string items and degraded modes
  - 12.5.1 The magnetometer (NEOSSat case)
  - 12.5.2 Three-wheel operation
  - 12.5.3 Star tracker loss and handover
- 12.6 Fault cases on EOSAT-1

**EOSAT-1 worked examples.**
- WE12.1 Mode graph: from `aocs_mode_codes.yaml` and `aocs.yaml control.transitions` (DETUMBLE exit 0.5 ° s⁻¹ for 30 s; COARSE_SUN exit 15° for 60 s; eclipse debounce 5 s; desat exit hold 10 s). Generated table and graph.
- WE12.2 FDIR rule att_error > 5° for 420 s, min_phase 6 (`fdir.yaml`): why 420 s (acquisition at the 0.5 ° s⁻¹ cap through 120°) and why phase-gated.
- WE12.3 Magnetometer failure: inject `mag_failure`; B-dot loses input, desat refuses, TRIAD degrades (manual §2.1.1); compare with NEOSSat's recovery idea (EAGLESON-2018).
- WE12.4 ST1 blinding handover at 45° exclusion `[EXTENSION E4]`: simulated orbit-noon outage covered by ST2.
- WE12.5 Debris-strike diagnosis with `cubesat_adcs_sim.py`.

**Figures.**
- Fig 12.1 EOSAT-1 mode transition graph (`fig_S4_12_1_modes.py`; data: config).
- Fig 12.2 FDIR hierarchy (`fig_S4_12_2_fdir.py`; data: `fdir.yaml`).
- Fig 12.3 Magnetometer-failure time history (`fig_S4_12_3_mag_fail.py`; data: simulator CSV).
- Fig 12.4 Tracker handover around orbit noon (`fig_S4_12_4_handover.py`).

**Analysis scripts.** `analysis/12_mode_table.py`, `analysis/sim_mag_failure.py`, `analysis/sim_st_handover.py`.

**Problems.**
1. Choose a persistence time for a rate limit with a stated false-alarm rate.
2. Safe-mode power balance in COARSE_SUN (4 W) at worst β.
3. FMECA rows for the four AOCS units with the highest criticality (D4 method).
4. Design a degraded mode for loss of both trackers.
5. Why does safe_mode_aocs command COARSE_SUN and not DETUMBLE?
6. Phase gating: list the FDIR rules that must be disarmed in LEOP and why.
7. Diagnose the CERISE-style strike from the 38-channel CSV.

**Sources.** ECSS-E-ST-60-30C, ECSS-E-ST-70-11C, EAGLESON-2018, LEUNG-2018, O1, EOSAT1-CFG, EOSAT1-SIM.

**Words.** 6 500.

---

## Chapter 13 — AOCS software and simulation-based verification

**Learning outcomes.**
1. Structure AOCS flight software (sensor processing, estimation, guidance, control, mode management, actuator commanding) and its timing.
2. Plan model-, software-, processor- and hardware-in-the-loop verification and state what each proves.
3. Design Monte Carlo campaigns and report statistics with confidence.
4. Verify a simulation model against closed-form cases and an independent tool before using it as evidence.
5. Build an AOCS verification matrix against ECSS-E-ST-10-02C methods.

**Outline.**
- 13.1 AOCS software architecture
  - 13.1.1 Functional chain and rates
  - 13.1.2 Commanding and telemetry (PUS service 8 functions)
  - 13.1.3 Software standards (ECSS-E-ST-40C)
- 13.2 Verification by simulation
  - 13.2.1 MIL, SIL, PIL and HIL
  - 13.2.2 Model validation before use
  - 13.2.3 Monte Carlo and statistics
- 13.3 Open simulation tools
  - 13.3.1 Basilisk
  - 13.3.2 42
  - 13.3.3 The EOSAT-1 simulator's AOCS model
- 13.4 The AOCS verification matrix

**EOSAT-1 worked examples.**
- WE13.1 Model verification: run `sim/tests/test_simulator/test_aocs_dynamics.py`, map each test to the closed form it checks (momentum conservation, constant torque, gravity gradient at 45°, MTQ torque).
- WE13.2 Independent cross-check: the same detumble and dump in Basilisk vs the EOSAT-1 simulator.
- WE13.3 Monte Carlo of FINE pointing over initial conditions and sensor seeds; 95 % confidence on the 99th percentile.
- WE13.4 Sub-step consistency (`test_substep_consistency_dt1_vs_dt60`) and the SECULAR path as a model-validity limit.

**Figures.**
- Fig 13.1 AOCS software functional chain (`fig_S4_13_1_sw_chain.py`).
- Fig 13.2 MIL/SIL/PIL/HIL ladder (`fig_S4_13_2_xil.py`).
- Fig 13.3 Monte Carlo distribution of FINE pointing error (`fig_S4_13_3_mc.py`; data: `analysis/sim_fine_montecarlo.py`).
- Fig 13.4 Basilisk vs EOSAT-1 simulator detumble (`fig_S4_13_4_cross_check.py`).

**Analysis scripts.** `analysis/sim_fine_montecarlo.py`, `analysis/13_cross_check_basilisk.py`.

**Problems.**
1. Number of Monte Carlo runs for a 99 % / 95 % statement.
2. Write five verification-matrix rows for E2.
3. What would a PIL test reveal that SIL cannot?
4. Validate the tilted-dipole model for B-dot use: criterion and evidence.
5. Timing budget of the AOCS chain at 2 Hz on a CubeSat OBC (S6 interface).
6. Explain the SECULAR fast-forward and its limits for verification.

**Sources.** ECSS-E-ST-40C, ECSS-E-ST-10-02C-R1, ECSS-E-HB-60A, NASA-SEH-2016, BASILISK, KENNEALLY-2020, STONEKING-42, EOSAT1-SIM.

**Words.** 6 500.

---

## Chapter 14 — Testing AOCS hardware on the ground

**Learning outcomes.**
1. Plan unit tests for sensors and actuators (performance, polarity, calibration) and system-level AOCS tests.
2. Specify a Helmholtz cage (size, uniformity, field range, rate) for magnetometer and B-dot tests.
3. Specify an air-bearing test article and its balancing, and say what it can and cannot show.
4. Design polarity and phasing tests end to end and state their pass criteria.
5. Plan magnetic cleanliness measurement of the spacecraft dipole.

**Outline.**
- 14.1 What ground tests can prove
- 14.2 Unit-level tests
  - 14.2.1 Wheels: speed, torque, friction, current
  - 14.2.2 Rods: dipole and linearity
  - 14.2.3 Gyros: Allan variance, temperature
  - 14.2.4 Trackers and sun sensors: stimulators
- 14.3 Magnetic tests
  - 14.3.1 Helmholtz cage design
  - 14.3.2 Residual dipole measurement
- 14.4 Air-bearing tests
  - 14.4.1 Test articles and balancing
  - 14.4.2 Gravity torque and its limits
- 14.5 Polarity and phasing, end to end
- 14.6 System-level functional and performance tests

**EOSAT-1 worked examples.**
- WE14.1 Helmholtz cage for a 6U: coil size for ±1 % uniformity over the 0.366 m envelope, current for ±60 µT (magnetometer range, manual §2.1.1), field rate for B-dot at 2 ° s⁻¹. Method: Biot–Savart (derived). Check: on-axis closed form.
- WE14.2 Air-bearing balancing: centre-of-mass offset that gives a gravity torque equal to the 2 mN m wheel limit, and to the 0.65 µN m orbital disturbance.
- WE14.3 Polarity test chain for rods and magnetometer (manual §8 step 8): expected sign of each reading.
- WE14.4 Residual dipole acceptance: from 0.011 A m² (config) to the field at 1 m.

**Figures.**
- Fig 14.1 Helmholtz uniformity map (`fig_S4_14_1_helmholtz.py`; data: `analysis/14_helmholtz.py`).
- Fig 14.2 Air-bearing gravity torque against CoM offset (`fig_S4_14_2_airbearing.py`).
- Fig 14.3 Polarity test flow (`fig_S4_14_3_polarity.py`).

**Analysis scripts.** `analysis/14_helmholtz.py`, `analysis/14_airbearing.py`.

**Problems.**
1. Square vs circular Helmholtz coils for the same uniformity volume.
2. CoM balancing tolerance for a 1 µN m residual torque.
3. Design a phasing test for the four wheels.
4. Thermal bias test for a COTS IMU (FOWEE-2018).
5. Which AOCS requirements can only be verified in orbit?

**Sources.** ECSS-E-ST-10-03C-R1, GSFC-STD-7000B, VERBRYKE-2019, BOSNAK-2017, ANG-2017, FOWEE-2018, NASA-SP-8018, EOSAT1-CFG; further reading Schwartz, Peck & Hall (pending verification).

**Words.** 6 000.

---

## Chapter 15 — Commissioning and operating the AOCS

**Learning outcomes.**
1. Order AOCS commissioning steps by dependency and state each step's GO criterion.
2. Calibrate sensors in flight (magnetometer bias, gyro bias, tracker alignment) and verify the result.
3. Monitor and trend AOCS health (wheel current and friction, knowledge 3σ, momentum).
4. Respond to AOCS anomalies with the O1 cards and feed the results back to design.

**Outline.**
- 15.1 From LEOP to nominal: the AOCS sequence
- 15.2 In-flight calibration
  - 15.2.1 Magnetometer
  - 15.2.2 Gyro bias (COM-003)
  - 15.2.3 Tracker alignment and the budget update
- 15.3 Routine operations: momentum, trending and planning
- 15.4 Anomalies and the cards
- 15.5 Lessons from fleets (Dove) and recoveries (NEOSSat)

**EOSAT-1 worked examples.**
- WE15.1 Commissioning order: manual §8 steps 1–12 against cards LEOP-005, COM-003, COM-004, COM-005; dependency graph.
- WE15.2 Gyro bias calibration arc: inputs `aocs.yaml gyro.calibration` (300 s, settle 30 s, rate < 0.10 ° s⁻¹); expected residual bias; simulator run.
- WE15.3 Wheel trending: 30-day synthetic friction growth and the CTG-007 decision point.

**Figures.**
- Fig 15.1 AOCS commissioning dependency graph (`fig_S4_15_1_commissioning.py`; data: manual §8, O1 cards).
- Fig 15.2 Gyro calibration arc (`fig_S4_15_2_gyro_cal.py`; data: simulator CSV).
- Fig 15.3 Wheel current trend with limits (`fig_S4_15_3_wheel_trend.py`).

**Analysis scripts.** `analysis/sim_gyro_cal.py`, `analysis/15_wheel_trend.py`.

**Problems.**
1. Why COM-003 can run before COM-004 enables the wheels.
2. Length of a gyro calibration arc for a stated residual.
3. Design a monthly AOCS trend report.
4. Write the AOCS part of a commissioning report.
5. Choose desat scheduling for a two-week imaging campaign.

**Sources.** O1, LEUNG-2018, EAGLESON-2018, HONG-2018, ECSS-E-ST-70-11C, EOSAT1-CFG.

**Words.** 5 500.

---

## Appendices

As written (the plan's five appendices plus F):

- **A. Quaternion and rotation toolkit.** Identities, conversions, derivatives, small-angle forms, the convention translation table (Table A.1) and the numerical checks (Table A.2), by `analysis/ch91_identities_check.py`. Sources: SOLA-2017, MARKLEY-2007.
- **B. EOSAT-1 AOCS data sheet.** Every AOCS value used in the book, generated from the configuration by `analysis/ch92_datasheet.py` (Tables B.1–B.8), extensions E1–E6 marked, and the list of configuration inconsistencies (§B.9).
- **C. Validation cases.** No AOCS tool is built yet; the appendix reports the validation cases of the volume's own scripts and adopts `adcsbud` (TOOL_MAP T8) as the owning tool in place of TOOLS.md's T1–T3, with the gaps listed.
- **D. Longer derivations.** Gravity-gradient torque, gyrostat equations, MEKF steady state, B-dot energy proof, cross-product dump asymptotes, Helmholtz field; checks in `analysis/ch94_derivation_checks.py`.
- **E. Glossary and acronyms.** ECSS and NASA terms side by side.
- **F. Register of design-review findings.** S4-DR-01 to S4-DR-29, with the map from the drafting agents' provisional numbers (§F.2).

## Interfaces with other volumes

| Volume | S4 takes | S4 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Concept-level AOCS, disturbance and pointing-budget methods (Ch 10), orbit and β (Ch 7) | Detailed methods that replace D1's estimates; corrected worked numbers for EOSAT-1 |
| D2 Space systems engineering | Requirement writing, trade-study and V&V matrix methods | AOCS requirement set and verification matrix as a worked case |
| D3 Space environment | Geomagnetic field, atmosphere and solar activity models, radiation effects on sensors | Field and density cases at 513 km actually used for torques (E3) |
| D4 Product assurance and reliability | FMECA method, reliability data for wheels and gyros | AOCS FMECA rows; single-string analysis (magnetometer) |
| S1 Structures | Wing mass and hinge location, first modes, alignment stability | Deployed inertia need (E1), jitter frequencies (20 Hz bias, harmonics), control bandwidths to keep clear of modes |
| S2 Thermal control | Thermoelastic distortion of tracker mounts, wheel and gyro temperatures | Wheel and gyro dissipation per mode; thermoelastic line in the pointing budget |
| S3 Power systems | SADA behaviour, safe-mode power need | Mode powers (aocs.yaml), sun-pointing accuracy in COARSE_SUN, magnetorquer and wheel peak power |
| S4 | — | — |
| S5 Orbit determination, control and propulsion | GPS orbit solution, thrust direction and misalignment, slosh | Burn attitude hold and thrust-misalignment torque capacity; attitude knowledge for burns |
| S6 On-board computers and FPGAs | Processor timing, memory | AOCS execution rates and timing budget (Ch 13) |
| S7 Flight software | PUS service structure, FDIR framework | AOCS application functions, mode logic and FDIR rules as a software case |
| S8 Communications | Antenna patterns (quasi-omni S-band patches) | Attitude constraints for link geometry; confirmation that the link is attitude-independent |
| P1 Optical payloads | Line-of-sight, band layout, registration need | APE/AKE/RPE capability (E2) and the jitter spectrum |
| P2 RF payloads | Antenna pointing needs of RF payloads | Pointing capability table for RF missions |
| V1 Assembly, integration and test | Facilities and test flows | Helmholtz, air-bearing and polarity test specifications (Ch 14) |
| V2 Launch interfaces and procurement | Separation tip-off rates, dispenser constraints | Detumble capability against tip-off (H6), procurement specifications for sensors and actuators |
| O1 Spacecraft mission operations | Cards LEOP-005, COM-003/004/005, CTG-002/007/008/025/029, EMG-005; NUMBER_LOG | The design reasoning behind those cards; calibration methods |
| O2 Signals from orbit | GNSS signal structure (for receiver behaviour) | — (little exchange) |
| O3 SSA analysis | Light-curve and tumbling-object methods | Attitude dynamics of tumbling bodies (Ch 3) for debris attitude estimation |
| L1 Space law, licensing and export | Export-control status of star trackers and GNSS receivers | List of controlled AOCS items on EOSAT-1 |
| L2 Space sustainability | Disposal and passivation requirements | Attitude needs for the disposal burn; wheel spin-down and passivation at end of life |

## Open questions for the author

1. **Deployed inertia (E1).** The configured inertia matches the stowed spacecraft. Should the simulator gain a deployed tensor (about 0.43, 0.14, 0.30 kg m²), or should S4 keep it as a book-only extension?
2. **Star-tracker sun exclusion (E4).** The anchor datasheet gives 45° with the standard baffle; the configuration uses 15°, which never blinds ST1. Adopt 45° (ST1 out about a fifth of each orbit, ST2 covering) or keep 15°?
3. **Gyro part (E5, B5).** The manual says fibre-optic, aocs.yaml says Epson M-G370 / STIM class, and the 0.1 ° h⁻¹ bias does not match the M-G370's 0.8 ° h⁻¹. Which named part should EOSAT-1 carry?
4. **Datasheets for the wheel and rods.** The Rocket Lab RW-0.03 and NewSpace NCTR-M016 figures in aocs.yaml could not be confirmed from a downloadable datasheet on this pass. May S4 re-anchor on parts with public datasheets (for example MDA RWp050) if the originals cannot be found?
5. **Configuration comment corrections (B1–B4, B7).** The wheel-envelope, gravity-gradient and desat-gain comments and the manual's dump time disagree with the computed values. Will these be corrected in `sim/` before S4 is drafted, or should S4 note them?
6. **Pointing requirement set (E2).** Is APE 0.10°, AKE 0.05°, RPE 6.7″ over 8.4 s (3σ, mixed) acceptable as EOSAT-1's requirement set, given that P1 owns the registration need?
7. **Tool ownership.** `tools/TOOL_MAP.md` does not exist. May S4 own `tools/adcs_sizing`, `tools/pointing_budget` and `tools/attitude_estimation`, or should any be shared with SpaceCDF's `physics/aocs.py` or another volume?
8. **Hardware test chapter.** Is there a uOttawa (or partner) Helmholtz cage or air bearing that Chapter 14 can describe as a real facility, or should it stay generic?


## Deviations of the chapters from this plan (recorded by the review, 2026-12-03)

The chapters win where they differ from the plan (brief §9). The drafting logs (`CHANGES.md`, per-chapter section) give the detail; in summary:

- **Script and file names.** `chNN_<topic>.py` throughout instead of `NN_<topic>.py`, `sim_<case>.py`, `A_identities_check.py` and `B_datasheet.py`. Several planned scripts were folded into one (for example `06_slew_sizing.py` and `sim_bearing_fault.py` into `ch06_actuators.py`; `sim_mekf_montecarlo.py` and `sim_eclipse_coast.py` into `ch08_mekf.py`).
- **Tools.** None of T1–T3 was built; `tools/TOOL_MAP.md` now exists and assigns S4's tool as T8 `adcsbud`. Every number comes from the volume's scripts; Appendix C lists the validation still needed. The Basilisk cross-checks planned for WE9.4, WE10.x and WE13.2 were replaced by independent rigid-body models and closed forms because Basilisk was not installed; the PEET cross-check of WE11.4 was replaced by the simulator's FINE run.
- **Worked-example and figure numbering.** Worked examples follow each chapter's section order (Chapters 5, 8, 13 and 14 differ from the plan); Chapter 6's WE6.2 became a section with Table 6.2; Chapter 8 has five worked examples and Figure 8.5; Chapter 10 has Figure 10.1 (rate kick) not in the plan. Figures are numbered in order of first reference.
- **Problems.** Problem 1.4 (ECSS-E-ST-60-30C headings) replaced by a numerical problem; Problem 4.5 corrected (a constant inertial torque accumulates inertial momentum); Problem 4.8 replaced by an IGRF-14 dipole problem; Problem 15.1 reversed by ruling Q16 (COM-004 now flies before COM-003). Problems 1.7, 3.8 and numerical parts of 1.3 and 3.4 added.
- **Headline numbers.** H4 restated above (per-wheel trigger). WE4.3's secular drag of 1.3 mN m s per orbit applies to the physical model only; the simulator's model accumulates 0.58 mN m s per orbit from SRP and the dipole (S4-DR-04). E3 now has NRLMSIS 2.0 values (`EOSAT1_EXTENSIONS.md` §C).
- **Length.** Chapters 2, 3, 8, 10 and 11 are 2 000–3 000 words shorter than planned, Chapters 13 and 15 longer; the total is about 109 000 words against 124 000 planned, inside the brief's range.
- **Appendix F** added (design-review register), not in the plan.
- **Open questions.** Questions 1–8 above remain open for the author; question 5 is answered by the book's choice to note the comment errors (B1–B8) without changing `sim/`; question 7 is answered by TOOL_MAP (T8 `adcsbud`).
