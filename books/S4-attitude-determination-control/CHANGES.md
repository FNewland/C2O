# S4 — Changes

## 2026-12-01 to 2026-12-03 — Independent review and integration pass

- All scripts rerun from a clean shell (43 analysis runs, 59 figure scripts; all pass). Finding IDs made final in every chapter; figures renumbered in Chapters 1, 3, 10, 11; per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES merged; PLAN updated; sources markers resolved; house-style pass; three technical corrections (Chapters 6 and 9). Full log in `REVIEW.md`. No files outside the volume edited; no git commit.

## 2026-12-01 — Research and planning pass (no chapters)

- Read `books/kit/DRAFTING_BRIEF.md`, `books/README.md`, O1 front and back matter, D1 Chapters 7 and 10, O1 Chapter 15 and the AOCS cards (LEOP-005, COM-003/004/005, CTG-002/007/008/025/029, EMG-005), O1 `NUMBER_LOG.md`.
- Read the EOSAT-1 AOCS baseline: `subsystems/aocs.yaml`, `aocs/aocs_mode_codes.yaml`, `geometry.yaml`, `orbit.yaml`, `subsystems/fdir.yaml`, `subsystems/payload.yaml`, `subsystems/eps.yaml` (wings), `planning/activity_types.yaml` (capture gates), `manual/02_aocs.md`; simulator source `aocs_basic.py`, `aocs_estimator.py`, `smo_common/attitude.py`; test list of `test_aocs_dynamics.py`; `sim/ADCS_failure_sim/`; SpaceCDF `physics/aocs.py`.
- Loaded the systems-engineering, aerospace-phd-space-uk and aerospace-finalyear-space-uk skills and read the on-disk references named in the task (methods/verification-validation.md, methods/prototyping-simulation.md, advanced-gnc.md, analytical-checks-final.md; headings of advanced-orbital-mechanics.md and advanced-astrodynamics.md). Skill content was used as guidance only; one skill table mislabels ECSS-E-ST-60-20C as an AOCS standard (it is the star-sensor standard), so all standard identifiers were taken from ecss.nl.
- Wrote `PLAN.md` (15 chapters, 5 appendices, about 108 000 chapter words, interfaces with every volume, 8 open questions), `SOURCES.md` (58 external references checked on 2026-12-01, 7 with a date or detail still to confirm, plus further-reading items not counted), `TOOLS.md` (existing sim modules; new tools T1 `adcs_sizing`, T2 `pointing_budget`, T3 `attitude_estimation`), `EOSAT1_EXTENSIONS.md` (E1–E6 and configuration findings B1–B8), `analysis/00_baseline_check.py` and `NUMBERS.md` (H1–H8).
- Findings for the author: configured inertia is the stowed spacecraft; aocs.yaml comments understate the X/Y wheel envelope by 2× and overstate gravity gradient by 2×; the star-tracker sun exclusion is 15° in the configuration against 45° in the anchor datasheet; the gyro bias figure does not match the named Epson part.
- Limits of this pass: the session's shared WebSearch budget ran out during the research, after which sources were checked by fetching pages directly; ecss.nl was intermittently redirected to an ESA maintenance page, so five ECSS issue dates and the Kenneally (2020) details are marked to confirm. NRLMSIS densities at 513 km (E3) and the wheel imbalance (E6) remain to be computed or sourced.
- No files outside `books/S4-attitude-determination-control/` were changed. No git commit.


---

# Per-chapter change logs (merged by the review, 2026-12-03)

Copied from `analysis/CHANGES_chNN.md`, which remain in place. Finding numbers in these logs are the provisional ones; Appendix F §F.2 maps them to the final `S4-DR-nn`.


## From `analysis/CHANGES_ch01.md`

## S4 Chapter 1 — change log

### 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/01_aocs_requirements_architecture.md` (about 6 700 words): functions, ECSS/NASA terms (Table 1.1), payload- and platform-driven requirements, ECSS-E-ST-60-10C requirement form, architecture classes, EOSAT-1 hardware (Table 1.4) and modes (Table 1.5), simulator model, life cycle; WE1.1, WE1.2; seven problems with answers.
- Scripts: `analysis/ch01_requirement_flowdown.py` (new). Numbers in `analysis/NUMBERS_ch01.md`.
- Figures: `fig_S4_01_1_aocs_blocks`, `fig_S4_01_3_unit_layout`, `fig_S4_01_2_arch_map` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).
- **Design-review finding S4-DR-01 (provisional number).** The proposed RPE of E2 (6.7″ over the 8.4 s scene) is inconsistent with the configured capture rate gate (0.005 ° s⁻¹ gives 151.1″ of drift per scene, 22× the RPE). Options: (1) RPE window = band-to-band interval, band separation ≤ 91 lines (recommended); (2) tighten the gate 23× to 2.22 × 10⁻⁴ ° s⁻¹; (3) drop the scene RPE and rely on ground resampling plus an RKE requirement. Proposed E2 revision in `EXTENSIONS_ch01.md`.
- Plan deviations: Fig 1.3 is drawn from the configured EOSAT-1 mode accuracies rather than NASA-SOA-2026 survey ranges (the survey's tables have not been read; the chapter cites the survey only for the subsystem title). Problem 1.4 (map ten ECSS-E-ST-60-30C headings to NASA terms) replaced by a numerical two-axis pointing problem, because the standard's headings were not read on this pass; Problem 1.3 made numerical (Gaussian-beam pointing loss); Problem 1.7 added (band interval).
- Payload observation passed to P1 (not an S4 finding): the configured 244 Hz line rate gives square pixels at 450 km (210.8 Hz needed at 513 km), as `payload.yaml` already notes.
- No edits outside the S4 volume; no git commit.


## From `analysis/CHANGES_ch02.md`

## S4 Chapter 2 — change log

### 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/02_frames_representations.md` (about 5 600 words): ECI/TEME/GCRF and time scales, ECEF and GMST, Sun and β, LVLH and the EOSAT-1 nominal frame, unit frames and the ST2 alignment matrix, DCMs, Euler angles and gimbal lock, Euler axis, quaternions and both product conventions, Shepperd's method, MRPs and shadow sets, exponential map, attitude error, the EOSAT-1 convention stated once; WE2.1, WE2.2; seven problems with answers.
- Scripts: `analysis/ch02_frames_quaternions.py` (new; also the shared helper module for Chapters 1–4: an independent quaternion library, SGP4 orbit, GMST, Sun, frames). Numbers in `analysis/NUMBERS_ch02.md`.
- Figures: `fig_S4_02_1_frames`, `fig_S4_02_2_gimbal_lock`, `fig_S4_02_3_conventions`.
- Checks against the simulator: `quat_mult` is the Hamilton product; `quat_to_dcm` is the passive ECI→body DCM; `dcm_to_quat` agrees with an independent Shepperd conversion exactly for WE2.1; composition rule C(p⊗q) = C(q)C(p) confirmed numerically. No inconsistency found in `smo_common/attitude.py`.
- New source keys: SGP4-PY, EOSAT1-BASELINE (`SOURCES_ch02.md`).
- Plan deviation: none of substance; plan's 10⁻¹² agreement target for WE2.1 met exactly (difference 0).


## From `analysis/CHANGES_ch03.md`

## S4 Chapter 3 — change log

### 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/03_kinematics_dynamics.md` (about 5 600 words): transport theorem, quaternion kinematics and norm drift, inertia tensor and parallel-axis theorem, EOSAT-1 stowed/deployed/one-wing tensors, mass-properties measurement, Euler's equations, polhodes, spin stability and the major-axis rule, gyrostat equations with the pyramid, linearised LVLH dynamics, Lagrange and DeBra–Delp regions, flexible appendages; WE3.1–WE3.3; eight problems with answers.
- Scripts: `analysis/ch03_rigid_body.py` (new; analytic gravity-gradient roots checked against a numerical Jacobian of the nonlinear model). Numbers in `analysis/NUMBERS_ch03.md`.
- Figures: `fig_S4_03_2_polhode`, `fig_S4_03_3_tennis_racket`, `fig_S4_03_4_gg_stability`, `fig_S4_03_1_norm_drift`.
- **Design-review finding S4-DR-02 (provisional number; already in the series register as "missing deployed-wing inertia", S4 owns E1).** The configured tensor is within 4 % of a uniform box of the stowed envelope; deployed estimate 0.4259, 0.1391, 0.3032 kg m² (I_zz ×5.05). Consequences presented: PD gains from the stowed tensor give √5 lower yaw bandwidth when deployed; gravity-gradient regime changes; B-dot time constant changes. Options: simulator switches tensor on the wing-status bits, or keep E1 book-only.
- Result recorded (not a defect): EOSAT-1's nominal attitude is gravity-gradient unstable in roll–yaw in all three configurations (e-fold 0.22–0.48 orbit); pitch stable.
- Plan deviations: Problem 3.4 given a numerical part (gyroscopic torque of an all-positive bias, 14.42 µN m); Problem 3.8 added (tumble momentum versus wheel capacity).


## From `analysis/CHANGES_ch04.md`

## S4 Chapter 4 — change log

### 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/04_environment_disturbances.md` (about 7 400 words): IGRF/WMM/dipole, NRLMSIS 2.0 and solar cases, Sun/eclipse/β, gravity-gradient derivation and worst case, free-molecular aerodynamic and plate models, SRP, residual dipole and magnetic cleanliness, internal torques and thrust misalignment, secular/cyclic momentum rules, disturbance budget; WE4.1–WE4.4; eight problems with answers.
- Scripts: `analysis/ch04_disturbances.py` (new; IGRF-14 synthesis, simulator dipole re-implementation, pymsis densities, two disturbance models S and W, wheel-momentum integration with the rotating-frame term, altitude sweep, thrust-misalignment analysis) and `analysis/ch04_igrf14_coeffs.py` (coefficient data). Numbers in `analysis/NUMBERS_ch04.md`; E3 values in `EXTENSIONS_ch04.md`; new sources in `SOURCES_ch04.md` (PYMSIS, IGRF-14 coefficient file).
- Figures: `fig_S4_04_1_field_orbit`, `fig_S4_04_2_density`, `fig_S4_04_3_torques_orbit`, `fig_S4_04_4_momentum`, `fig_S4_04_5_torque_altitude`.
- **S4-DR-03 (provisional).** `smo_common.attitude.igrf_dipole_eci` has the wrong sign: its moment points to the northern geomagnetic pole, so its field is the Earth's reversed (direction error 171° mean against IGRF-14); its B₀ is 5.0 % above the 2026 IGRF dipole. Internally consistent, but wrong against any real-world field (ground tools, magnetometer checks, magnetorquer polarity step, residual-dipole torque direction). Options: (a) flip the sign and set B₀ to IGRF (recommended now); (b) IGRF synthesis on board and in truth; (c) dipole on board, IGRF in truth (recommended target).
- **S4-DR-04 (provisional).** The simulator's aerodynamic centre-of-pressure offset is along +X (the flow), so the aerodynamic torque in NOMINAL is < 0.33 nN m and the simulator contains no secular drag momentum; H4's 1.30 mN m s/orbit applies only to an offset across the flow. Options: (a) move the offset to Y/Z; (b) per-plate model from geometry.yaml with a scenario CoM offset (recommended); (c) keep and state the simulator's wheel loading is a best case. Related: configured drag area 0.06 m² is below the ram face 0.0827 m² (series baseline finding; S5 owns).
- **S4-DR-05 (provisional).** Thrust misalignment (5 mm, prop.yaml) delivers 350 mN m s per 5.72 m s⁻¹ disposal burn, 4.78× the 73.4 mN m s Y envelope; wheels saturate after 44.5 s (BOL) of a 212 s burn; rods supply 4.8 % of the torque. Offset must be ≤ 0.73 mm for one burn, or burns ≤ 10.3 N s (41 burns plus 65–122 min dumps each). Options: (a) 0.7 mm CoM/thrust alignment requirement with trim mass (recommended); (b) split burns; (c) wheel pre-bias (21 burns); (d) hardware change. A failed wing (28.7 mm CoM shift) gives 9.47 mN m. Prediction to be confirmed by a scripted simulator burn in Chapter 13. Interfaces S5, S1.
- Configuration item B2 confirmed (gravity-gradient comment 2× high).
- **Plan corrections.** (1) Plan Problem 4.5 stated that a constant inertial torque is cyclic for a nadir pointer; the analysis shows it accumulates inertial momentum (|h| = τt), while a body-fixed roll/yaw torque is bounded at 2τ/n. Chapter text and problem corrected. (2) WE4.3 result differs from the plan's "secular 1.3 mN m s per orbit from drag": that is model W only; the simulator model gives 0.58 mN m s/orbit (SRP and dipole). (3) Plan Problem 4.8 (WMM2025 vs IGRF-14 at a point) replaced by an IGRF-14 dipole-strength problem, because WMM coefficients were not obtained on this pass. (4) WE4.2 uses IGRF-14 (current generation) rather than IGRF-13; ALKEN-2021 test values were not available offline, so the synthesis is checked by the potential gradient and the dipole limit instead.
- Side effect to note: while running figure scripts with a wildcard, the Chapter 5 and 6 figure scripts of the parallel agents in `figures/scripts/` were executed once and regenerated their own PNGs in `figures/out/`; their script files were not modified.


## From `analysis/CHANGES_ch05.md`

## S4 Chapter 5 — Changes log

### 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/05_sensors.md` (about 7 700 words): sections 5.1–5.7 as planned, four worked examples (magnetometer scalar calibration, six-head CSS accuracy, star-tracker availability over the year, gyro Allan deviation), 4 figures, 3 tables plus the sensor-suite table, 8 problems with answers.
- Scripts: `analysis/ch05_env.py` (shared orbit/Sun/field helpers; independent β check reproduces O1's −31.2 to −20.8° range), `analysis/ch05_sensors.py`; figures `figures/scripts/fig_S4_05_{1..4}_*.py`. Numbers in `analysis/NUMBERS_ch05.md`.
- Plan deviations: script names follow the task's `chNN_<topic>.py` form instead of PLAN.md's `05_allan.py` etc. Worked-example numbering in the text follows the chapter's section order (WE5.1 magnetometer, WE5.2 CSS, WE5.3 star tracker, WE5.4 Allan) rather than the plan's order. NASA-SOA-2026 is not cited for content because its tables were not read on this pass.
- No new references; all citations are keys in `SOURCES.md`.

#### Design-review findings (provisional numbers; the last agent renumbers)

- **S4-DR-51** Magnetometer calibration arc: one nadir orbit leaves the orbit-normal bias at 65 nT 1σ (3–4 nT on X, Z); a day or an attitude change is needed. Options in §5.7. Interface: O1 commissioning, Chapter 15.
- **S4-DR-52** Star-tracker Sun exclusion 15° (config) vs 45° (MDA-NST): ST1 blinded 0 % vs 19.0–22.7 % of each orbit; ST2 never. Same issue as E4 / PLAN open question 2, written as a finding with options.
- **S4-DR-53** Simulator truth gyro noise: `noise_dps` added linearly to ARW/√dt gives an effective 0.0015 °/√s at 1 Hz against the filter's 0.001 (1.5×). Chapter 8 measures the NEES effect.
- Also confirmed (existing items): E5 gyro bias mismatch (datasheet floor 8.5× the configured equivalent), B5 (manual says fibre-optic), B6 (manual's 15° FOV and 0.05° per camera).
- Figures renumbered to order of appearance (5.1 CSS, 5.2 ST Sun angle, 5.3 ST error terms, 5.4 Allan).


## From `analysis/CHANGES_ch06.md`

## S4 Chapter 6 — Changes log

### 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/06_actuators.md` (about 6 100 words): sections 6.1–6.5, four worked examples (envelope and 70 % trigger, rod authority, 30° slew on the simulator model, bearing degradation on the simulator model), 5 figures, 4 tables, 8 problems with answers.
- Scripts: `analysis/ch06_actuators.py`, run helper `analysis/ch06_simrun.py` (drives `AOCSBasicModel` configured from aocs.yaml on the `ch05_env.py` orbit); figures `fig_S4_06_{1..5}_*.py`. Numbers in `analysis/NUMBERS_ch06.md`.
- Plan deviations: WE6.2 (three-of-four) is a section with Table 6.2 rather than a numbered worked example; the plan's `06_slew_sizing.py` and `sim_bearing_fault.py` are folded into `ch06_actuators.py`. §6.4 on thrusters became a quantitative note because the analysis exposed S4-DR-62.
- B1 (aocs.yaml 37 mN m s comment) confirmed and reported in the text.

#### Design-review findings (provisional numbers)

- **S4-DR-61** Desaturation trigger is per wheel with pinv allocation and the 1200 rpm bias: fires at 18.9 mN m s of body momentum in the worst direction (28.9 along Z); 5.1 orbits at the 3.67 mN m s/orbit bound against H4's 11.4. PLAN headline H4 should be restated. Options in §6.5.4.
- **S4-DR-62** Disposal burns: 70.9 mN m s per mm of thrust-line offset per 5.72 m/s burn; ≤ 0.84 mm to fit the Z envelope, ≤ 0.41 mm for the 70 % trigger; rods give at most 0.57 of the thrust torque at 1 mm. Interfaces S5 (burn plan), S1 (mass properties).
- **S4-DR-63** NOMINAL has no integral action: a degraded bearing's 10 µN m produces a 1.75° offset (analytic 1.78°), above the 1° yellow limit, refusing every capture. Options in §6.5.4; Chapter 10 owns the loop.
- Figures renumbered to order of appearance (6.1 wheel model, 6.2 friction, 6.3 envelope, 6.4 rod authority, 6.5 bearing fault); script WE labels differ from the text's (script WE6.5 rods = text WE6.2).


## From `analysis/CHANGES_ch07.md`

## S4 Chapter 7 — Changes log

### 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/07_deterministic_determination.md` (about 5 300 words): TRIAD with its covariance derived and checked by Monte Carlo, Wahba's problem (q-method, QUEST, SVD), loss as a chi-square consistency test, Fisher-information covariance, three worked examples (coarse path in COARSE_SUN, gate rejections over a day, dual-tracker fusion), relative alignment of two trackers, cant trade, a line-by-line reading of the coarse path; 3 figures, 5 tables, 6 problems with answers.
- Script `analysis/ch07_vector_methods.py` implements TRIAD (via smo_common), q-method, QUEST and SVD itself (the planned T3 tool does not exist yet; TOOL_MAP has no attitude-estimation package); figures `fig_S4_07_{1,2,3}_*.py`. Numbers in `analysis/NUMBERS_ch07.md`.
- Finding for the text (no DR): the simulator's TRIAD gate (|s×B| > 0.17) never trips in EOSAT-1's 10:00 orbit (min separation 19.1°); it would trip 4.44 % of sunlit time at 12:00 LTAN. The estimator uses only the selected tracker; optimal fusion of both would cut the worst-axis NEA error from 40″ to 10.4″ (design option, recorded for Chapter 12/13).
- Plan deviation: chapter shorter than the plan's 6 500 words but inside the 5 000–9 000 range of the task.


## From `analysis/CHANGES_ch08.md`

## S4 Chapter 8 — Changes log

### 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/08_mekf.md` (about 5 600 words): MEKF derivation (error state, F, Φ, Q, tracker and vector updates, Joseph form, reset), steady-state accuracy by three routes, NEES Monte Carlo, gate, outage growth with an exact Gauss–Markov closed form, line-by-line reading of `MEKF6`, other filters; five worked examples, 5 figures (one more than planned: Fig 8.5), 5 tables, 8 problems with answers.
- Script `analysis/ch08_mekf.py` (imports `MEKF6` read-only; 50-run Monte Carlo against an independent truth model; full-model runs via `ch06_simrun.py`; the corrected vector update is patched in memory only, `sim/` is not edited); figures `fig_S4_08_{1..5}_*.py`. Numbers in `analysis/NUMBERS_ch08.md`.
- Plan deviations: the planned `sim_mekf_montecarlo.py` / `sim_eclipse_coast.py` are folded into `ch08_mekf.py`; the Farrenkopf-type steady state is derived in the chapter (continuous closed form) and checked by DARE and by iterating MEKF6 instead of being deferred to Appendix D.

#### Design-review findings (provisional numbers)

- **S4-DR-81** MEKF6 covariance optimistic against the simulator's own truth: 50-run NEES 10.45 (band 2.36–3.72); matched-truth case 2.99. Cause: static ST misalignment (19.3″) and correlated LF error treated as white and averaged; gyro floor (S4-DR-53) adds NEES 4.49 on its own. 15 % of axis samples outside 3σ in a full-model orbit. Budget still met (99.73 % actual 0.0171° < 0.05°). Options: calibrate misalignment, consider-term knowledge (0.0263° with the floor), LF states.
- **S4-DR-82** `MEKF6.update_vector` innovation (b̂ × b̃) is inconsistent with H = [b̂×]: corrections are rotated 90° about the observed vector (1° about X gives 1° about Y). Static two-vector test diverges to 137° (corrected: 0.022°). In COARSE_SUN without a tracker the eclipse knowledge error is 37.14° RMS, max 57.9° (corrected: 1.05°, 13.4°); sunlit arcs are rescued by TRIAD snaps. One-line fix: innovation b̃ − b̂ with the same H. Highest-priority finding of the batch for the simulator owner and for O1 (knowledge in eclipse without a tracker should be treated as invalid until fixed).
- Minor (in text, no DR): MEKF6 does not rotate the NEA matrix for ST2's canted boresight; omits Q cross terms (4.4e-7 relative, negligible) and the reset Jacobian (negligible).
- Figure numbers follow order of appearance in the text; the script's internal WE labels (WE8.2 coast, WE8.3 NEES) differ from the text's (WE8.2 NEES, WE8.3 gate, WE8.4 outage); NUMBERS_ch08.md maps them.


## From `analysis/CHANGES_ch09.md`

## S4 Chapter 9 — Changes

### 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/09_magnetic_control.md` (about 7 150 words): B-dot law and energy proof, what B-dot cannot damp (field-aligned rate), closed-form and simulated detumble (WE9.1), gain choice with the planar locking analysis, noise and sampling (WE9.2), rods-only sun acquisition (WE9.3), cross-product dumping with the planar closed form and the 3-D model (WE9.4), bang-bang, operations, thruster note; 9 problems with answers.
- Scripts: `ch09_bdot.py`, `ch09_bdot_gain.py`, `ch09_desat_gain.py`, `ch09_sim_bdot_sweep.py`, `ch09_sim_dump.py`, `ch09_sim_coarse_sun_mag.py`, shared `sim_harness.py`, shared `ch09_10_11_problems.py`. Outputs in `analysis/out/`. Numbers in `NUMBERS_ch09.md`.
- Figures: `fig_S4_09_1_detumble`, `_2_gain_sweep`, `_3_desat_gain`, `_4_dump` (scripts in `figures/scripts/`, shared helper `_s4style.py` using `c2o_core.plotting`).
- Plan deviations: script names follow the task's `chNN_<topic>.py` form instead of PLAN.md's `09_desat_gain.py`/`sim_*.py`; the Basilisk `mtbMomentumManagement` cross-check of WE9.4 was not run (Basilisk is not installed and no web budget remained) and is replaced by the planar closed form and an independent 3-D model; `tools/adcs_sizing` (T1/T8) does not exist, so own scripts were used.
- Design-review findings (provisional numbers, for renumbering by the last agent):
  - **S4-DR-31** B-dot gain: ensemble minimum near 1 × 10⁶ (mean 1916 s vs 3113 s at the configured 5 × 10⁵); the aocs.yaml comment attributes the high-gain penalty to noise, but the penalty appears without noise and is caused by the rate locking to the field direction; at 513 km the simulator found 1.5 × 10⁶ faster on average than 5 × 10⁵.
  - **S4-DR-32** DESAT exit on envelope percentage leaves 38 % of the momentum (7.53 of 19.84 mN m s at 991 s); DESAT holds the entry attitude inertially, so the return to NOMINAL starts 62–167° from nadir and the re-acquisition (up to 360 s) approaches the 420 s FDIR persistence.
  - **S4-DR-33** Desaturation gain 0.002 s⁻¹ is 0.91 × 2n, about half the planar optimum 4n; 3-D model optimum 0.003–0.0044 s⁻¹ (to 1 mN m s: 1730 s vs 2531 s). The aocs.yaml comment's claim that 0.002 is the optimum is not supported.
- Observations for the author: the manual's COARSE_SUN guard (10°) differs from the configuration (15°); the manual's 5–15 min dump time (B4) is confirmed wrong by three methods.


## From `analysis/CHANGES_ch10.md`

## S4 Chapter 10 — Changes

### 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/10_three_axis_control.md` (about 5 900 words): quaternion PD and Lyapunov proof, gains from bandwidth/damping and the effective loop (WE10.1), integral action and anti-windup, reference generation and feed-forward (WE10.2), eigenaxis slews and the error-saturation acquisition rule (WE10.3), frequency-domain margins with the sampling delay (WE10.4), noise transmission, flexible-mode separation (WE10.5), FINE on three wheels and wheel isolation (WE10.6); 8 problems with answers.
- Scripts: `ch10_loop_design.py`, `ch10_sim_loop.py` (kick test, FF removed at run time, 120° acquisition, 30° slew, FINE 4/3 wheels, wheel lost in FINE), `ch09_10_11_problems.py`. Numbers in `NUMBERS_ch10.md`.
- Figures: `fig_S4_10_3_loop`, `_2_bode`, `_3_slew` (acquisition and slew), `_4_fine_three_wheels`, and an added `_5_kick` (rate-kick response) not in PLAN.md.
- Plan deviations: chapter length about 5 900 words against PLAN.md's 8 000; WE10.4 was run on 1 s model ticks (engine default); Basilisk mrpFeedback cross-check not run.
- Design-review findings (provisional):
  - **S4-DR-34** `_pd_torque` applies K_p = 2Iω_n² (the gain for a q_v error) to `quat_error_vec` = 2q_v: every wheel mode runs at √2 × configured ω_n and ζ/√2 (NOMINAL 0.0566 rad/s, ζ 0.495, overshoot 16.7 % instead of 4.6 %). Confirmed by a simulator rate-kick test (ζ 0.505, ω_n 0.0587). Recommendation: re-document the configuration for this baseline; correct the formula at the next control redesign.
  - **S4-DR-35** Disabling a wheel while in FINE brakes its 6.5 mN m s bias momentum into the body: 12.7° transient, 134 s recovery, mode remains FINE.
- Interface: uses S1 extension E-07 (deployed wing ≥ 1 Hz); separation 56× FINE.


## From `analysis/CHANGES_ch11.md`

## S4 Chapter 11 — Changes

### 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/11_pointing_budgets.md` (about 5 200 words): ECSS-E-ST-60-10C indices and windows, statistical interpretations, ESSB-HB-E-003 steps, AKE and APE budgets for FINE_POINT (WE11.1, WE11.2), wheel jitter as an imbalance allocation, RPE over the 8.4 s scene (WE11.3), worst-case versus RSS, summary table, flight update; 8 problems with answers.
- Script: `ch11_budget_eosat1.py` (MEKF steady-state model, budget, simulator FINE statistics and RPE windows, deadband drift, imbalance allocation). Numbers in `NUMBERS_ch11.md`; assumptions X11-1 to X11-5 in `EXTENSIONS_ch11.md`.
- Figures: `fig_S4_11_1_indices`, `_2_budget`, `_3_interpretations` (synthetic illustration, fixed seed), `_4_jitter`.
- Plan deviations: `tools/pointing_budget` (T2/T8) not built, so the budget is a script; WE11.4 (PEET cross-check) replaced by the simulator's FINE run as the independent route; E6 (wheel imbalance) is still unsourced, so jitter is an allocation; chapter length about 5 200 words against 7 500.
- Design-review findings (provisional):
  - **S4-DR-36** The proposed RPE (6.7″ over 8.4 s, 3σ, extension E2) is not met: simulator 99.73 % RPE 21–22″; the FINE deadband (0.005° = 18″) is wider than the requirement; the capture rate gate (0.005 °/s) admits 151″ in a scene (23×). Options: smaller deadband, tighter rate gate, or move to a relative-knowledge requirement with ground registration (P1).
  - **S4-DR-37** AKE dominated by two uncalibrated alignment biases (88 % of variance); in-flight alignment calibration needed. The simulator applies the 40″ about-boresight noise on body Z for both trackers; for ST2 the weak axis should project onto Y and Z (body-Y raw noise 28.6″).


## From `analysis/CHANGES_ch12.md`

## S4 Chapter 12 — Changes

### 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/12_modes_fdir.md` (about 6 200 words): why modes, the EOSAT-1 mode set and transition table (WE12.1), safe-mode requirements, FDIR detection/levels/persistence/phase gating with a false-alarm table and the 420 s persistence derivation (WE12.2), single-string items: magnetometer (WE12.3, NEOSSat case), three-wheel operation, tracker handover with the 45° exclusion (WE12.4), fault cases and the debris-strike diagnosis (WE12.5); 8 problems with answers.
- Scripts: `ch12_mode_fdir.py` (tables, false alarms, power, debris CSV features), `ch12_sim_fdir.py` (acquisition times, magnetometer failure cases, COARSE_SUN eclipse coasting, star-tracker exclusion cases; `st` argument reruns only the tracker cases). The tracker exclusion was changed for the run by setting the module constant at run time; no file in `sim/` was edited. Numbers in `NUMBERS_ch12.md`.
- Figures: `fig_S4_12_1_modes` (transition labels T1–T14 keyed to Table 12.2), `_2_fdir`, `_3_mag_fail`, `_4_handover`.
- Design-review findings (provisional):
  - **S4-DR-38** With the datasheet 45° sun exclusion (E4) and ST1 selected, FINE is lost for 22.8 % of every orbit around orbit noon, knowledge falls to the TRIAD level (7.80° 3σ) and pointing reaches 1.75°; the model has no autonomous tracker handover. ST2 selected: no loss.
  - **S4-DR-39** Magnetometer dependence: DESAT and the wheel-based COARSE_SUN rate damping read the true field in the model, so a dump still works with the only magnetometer failed (19.89 → 7.79 mN m s), contrary to manual §2.1.1; a magnetometer failure during DETUMBLE leaves the AOCS in DETUMBLE indefinitely at 1.39 °/s with no timeout or FDIR; in COARSE_SUN on wheels without a tracker, the magnetometer-aided estimate diverged in eclipse (82° and 154° from the Sun at eclipse exit) while gyro-only coasting held 4.1° (root cause not isolated).
  - Minor: aocs_mode_codes.yaml mode 2 description (B7) and manual §3.1 COARSE_SUN guard (10° vs configured 15°).
- No new references were added in Chapters 9–12; all citations use keys verified in SOURCES.md, so no `SOURCES_ch09`–`ch12` files were needed.


## From `analysis/CHANGES_ch13.md`

## CHANGES — Chapter 13 (AOCS software and simulation-based verification)

### 2026-12-01 — first drafting pass

- Wrote `chapters/13_software_simulation_vv.md` (about 6 500 words): functional chain and rates of the EOSAT-1 AOCS software from `aocs_basic.tick`; PUS S8 function table from `tc_catalog.yaml`; ECSS-E-ST-40C / ECSS-E-HB-60A verification vs validation; MIL/SIL/PIL/HIL; model validation; Monte Carlo statistics; Basilisk, 42 and the EOSAT-1 model; verification matrix (Table 13.3). 8 problems with answers.
- Scripts: `ch13_sim_harness.py` (shared with Ch 14–15; imports the unmodified simulator model as a library), `ch13_model_verification.py`, `ch13_sim_fine_montecarlo.py` (299 runs, 22 min), `ch13_cross_check_detumble.py --spread`, `ch13_numbers.py`. Numbers in `NUMBERS_ch13.md`. Simulator test suite `test_aocs_dynamics.py` run: 44 passed.
- Figures: `fig_S4_13_1_sw_chain`, `fig_S4_13_2_xil`, `fig_S4_13_3_mc`, `fig_S4_13_4_cross_check` (scripts in `figures/scripts/`, style from `tools/c2o_core` `apply_style`).
- Plan deviations: (1) WE numbering differs from PLAN (WE13.2 is the Monte Carlo, WE13.3 the cross-check); (2) the Basilisk cross-check (plan WE13.2, `13_cross_check_basilisk.py`) was replaced by an independent rigid-body model, because Basilisk is not installed here (the PyPI package named "Basilisk" is unrelated); the text says so and points to tool T8 `adcsbud`; (3) the Monte Carlo varies seeds and initial conditions only, not model parameters (stated in the text; Problem 13.2 extends it).
- Minor configuration observation (not a DR): COM-003 Step 1 says SID 2 is generated every 8 s; `telemetry/hk_structures.yaml` gives 4.0 s. The chapter uses 4 s.

#### Design-review findings (provisional IDs; the volume register renumbers them)

| Provisional ID | Finding | Options | Recommendation |
|---|---|---|---|
| S4-DR-13a (final S4-DR-22) | `test_gravity_gradient_at_45deg` accepts 0.3×–5× of the expected term with other torques on; a factor-2 error (the B2 comment error class) would pass. Isolated check reproduces the closed form exactly, so the code is right. | (1) add isolated 1 % check; (2) relabel test as order-of-magnitude guard; (3) fix comment only | (1) plus correcting the comment |
| S4-DR-13b (final S4-DR-23) | DETUMBLE exit guard reads the bias-corrected estimated rate; bias unobservable on the TRIAD path; true rate at exit 0.446–0.835 ° s⁻¹ in nine runs vs 0.5 guard. | (1) raw gyro magnitude; (2) freeze bias state on TRIAD path; (3) magnetometer rate proxy; (4) accept | (2) with (1) as guard input |
| S4-DR-13c (final S4-DR-24) | SECULAR fast-forward path draws pointing error from configured σ and detumbles with a 150 s constant (500 s vs 3439–4322 s full model); not usable as verification evidence. | (1) exclude secular runs (check 0x02C6); (2) set detumble constant ≈ 600 s; (3) both | (3) |
| S4-DR-13d (final S4-DR-25) | Scripted disposal burn (WE13.5, `ch13_sim_burn.py`, requested by Chapter 4 for S4-DR-05): attitude lost in 3–4 s, DETUMBLE at 5 s; saturated PD authority 73.3 µN m (NOMINAL) / 157.1 µN m (FINE) vs 1.65 mN m. | (1) burn-hold mode with feed-forward; (2) raise saturation while firing; (3) both with S4-DR-05 | (3) |

### 2026-12-01 — second pass (last agent of the volume)

- Added WE13.5 (scripted burn) and finding S4-DR-25; renumbered all findings in Chapters 13–15 to final IDs (Appendix F).
- Cross-chapter consistency: cited Chapter 10's effective-bandwidth finding (S4-DR-16) in §13.1.1; added S4-DR-03, -04, -12, -16 to the model-scope paragraph §13.3.3; RPE row of Table 13.3 marked under revision (S4-DR-01, -18); AKE row cites S4-DR-19.
- House-style pass: removed "A, not B" emphasis constructions and one "lesson" sentence; headings changed to "Learning objectives" to match Chapters 1–12.


## From `analysis/CHANGES_ch14.md`

## CHANGES — Chapter 14 (Testing AOCS hardware on the ground)

### 2026-12-01 — first drafting pass

- Wrote `chapters/14_hardware_testing.md` (about 6 300 words): what ground tests prove; wheel run-down, torque and current tests; rod dipole; gyro Allan record length and temperature; tracker and sun-sensor stimulators; Helmholtz cage design (WE14.1); residual dipole (WE14.2); air bearing (WE14.3); polarity chain (WE14.4, Table 14.1); system functional tests. 9 problems with answers.
- Scripts: `ch14_helmholtz.py` (Biot–Savart, square and circular pairs, three closed-form checks), `ch14_unit_and_bench.py`. Numbers in `NUMBERS_ch14.md`.
- Figures: `fig_S4_14_1_helmholtz`, `fig_S4_14_2_airbearing`, `fig_S4_14_3_polarity`.
- Plan deviations: WE numbering (WE14.2 is residual dipole, WE14.3 air bearing, WE14.4 polarity); added a wheel run-down test as a parameter and bearing-health test; facility kept generic (PLAN open question 8 unresolved).
- Assumptions stated in text and log: local field to null 60 µT, 50 turns per coil, 50 µT representative field.
- No new design-review finding: the chapter uses findings from Chapters 4–6 (residual dipole dominance, field sign S4-DR-03 is referenced in Chapter 15) and sets the in-orbit sign check that Chapter 15's S4-DR-15b proposes.
- No new sources; no new EOSAT-1 extensions.


## From `analysis/CHANGES_ch15.md`

## CHANGES — Chapter 15 (Commissioning and operating the AOCS)

### 2026-12-01 — first drafting pass

- Wrote `chapters/15_commissioning_operations.md` (about 6 400 words): LEOP end state; dependency ordering and ruling Q16 (COM-004 before COM-003); WE15.1 commissioning order; in-flight magnetometer calibration (links Ch 5 WE5.1 / S4-DR-51); gyro calibration analysis and simulation (WE15.2); tracker relative alignment; in-orbit rod sign check; momentum management (uses Ch 6 S4-DR-61 per-wheel trigger, 5.1 orbits); trending and WE15.3 wheel trend; anomaly cards; Dove and NEOSSat lessons. 8 problems with answers.
- Scripts: `ch15_commissioning_order.py`, `ch15_bias_observability.py`, `ch15_gyro_cal.py`, `ch15_inflight_checks.py`, `ch15_wheel_trend.py`, `ch15_numbers.py`. Numbers in `NUMBERS_ch15.md`.
- Figures: `fig_S4_15_1_commissioning`, `fig_S4_15_2_gyro_cal`, `fig_S4_15_3_wheel_trend`.
- Plan deviation: PLAN Problem 15.1 asks "why COM-003 can run before COM-004"; the configuration (ruling Q16, 2026-10-30) now flies COM-004 first, so the problem asks why COM-003 cannot reliably run first. PLAN should be updated by the editor.

#### Design-review findings (provisional IDs; the volume register renumbers them)

| Provisional ID | Finding | Options | Recommendation |
|---|---|---|---|
| S4-DR-15a (final S4-DR-26) | Manual §7 note 2, aocs.yaml calibration comment and LEOP-005 purpose describe the pre-Q16 order; manual §8 lists 12 steps in that order (12 step pairs inverted against the card chain). | (1) reorder §8 and fix 3 texts; (2) replace §8 with a pointer to the card chain | (2) |
| S4-DR-15b (final S4-DR-27) | Manual §8 step 2 (magnetometer calibration) and step 8 (rod sign check) have no owning card; COM-013 attributes sign checks to COM-004, which only exercises rods via desat. | (1) add ground mag calibration and per-rod 60 s pulse check (±216 rpm patterns) to COM-004; (2) drop the steps | (1) |
| S4-DR-15c (final S4-DR-28) | NOM-007 says desat once per orbit; COM-004 Step 8 says 5–10 min; planner books 30 W vs 6 W DESAT power; analysis gives 5.1–14.5 orbits and 25–48 min. | (1) correct the cards and the planner power; (2) keep planner power as stated conservatism | (1) for cards; S3 to state what 30 W includes |
| S4-DR-15d (final S4-DR-29) | Slow bearing degradation (coulomb ×2.5 over 30 days) meets no CTG-007 entry criterion (temp 32.6 °C vs 60 °C); current level/slope rule detects it in 5–6 days. | (1) trend entry in CTG-007; (2) rule in monthly trend report with pointer from CTG-007; (3) on-board current rule | (2) |

### 2026-12-01 — second pass

- Integrated other chapters' results: Chapter 5 WE5.1 (magnetometer calibration arc, S4-DR-06), Chapter 4 S4-DR-03 (field sign, in the in-orbit rod sign check) and S4-DR-04 (no secular drag in the model), Chapter 6 S4-DR-09 (per-wheel trigger, 5.1 orbits) and S4-DR-10 (NOMINAL pointing offset from a degraded bearing, added to WE15.3: 0.088° at the alarm, 0.531° on day 40), Chapter 8 S4-DR-12 (vector update) and the 0.0831 °/h bias knowledge, Chapter 11 S4-DR-19 (alignment dominates AKE), Chapter 12 S4-DR-20 (plan imaging on ST2 with E4) and S4-DR-21 (magnetometer dependence).
- Renumbered findings to final IDs; house-style pass.


## From `analysis/CHANGES_ch99.md`

## CHANGES — Front matter, appendices A–F, back matter (last agent of the volume)

### 2026-12-01 — drafting pass

- Waited for Chapters 1–12 (all present with their CHANGES files by 16:10), read their summaries, number logs and change logs, and made the front matter and Chapters 13–15 agree with them.
- Wrote `00_front_matter.md` (title block, How to Use This Book, Using This Book with the C2O Tools), `91_appendix_quaternion_toolkit.md` (A), `92_appendix_eosat1_aocs_data.md` (B, tables generated by `ch92_datasheet.py`), `93_appendix_tool_validation.md` (C), `94_appendix_derivations.md` (D), `95_appendix_glossary.md` (E), `96_appendix_design_review_register.md` (F), `99_back_matter.md` (modelled on O1's, adapted: draft status, simulator/tool licences, AI use for this volume).
- Scripts: `ch91_identities_check.py`, `ch92_datasheet.py`, `ch94_derivation_checks.py`; numbers in `NUMBERS_ch91.md`.
- **Design-review register (Appendix F).** 29 final findings S4-DR-01…29 in chapter order, mapped from the provisional numbers (Table F.2). Chapter 6's provisional S4-DR-62 (thrust-axis alignment) merged into S4-DR-05 (same issue as Chapter 4's). Chapters 13–15 and the appendices use final IDs; Chapters 1–12 still carry provisional numbers for the editor's renumbering pass, keyed by Table F.2.

#### Plan deviations

- Added Appendix F (register), not in PLAN.md's appendix list; PLAN.md should list it (not edited here: outside the files assigned).
- Appendix C reports validation cases from the volume's scripts because no AOCS tool is built; it adopts `adcsbud` (TOOL_MAP T8) as the owning tool in place of TOOLS.md's T1–T3 and lists the gaps (IGRF test values, handbook budget example and PEET, Basilisk scenarios).
- Appendix B adds a list of known configuration inconsistencies (§B.9), including two minor items found in this pass: manual §3.1 COARSE_SUN guard 10° vs configured 15° (also noted by Chapters 9 and 12) and COM-003's SID 2 period 8 s vs 4 s in `hk_structures.yaml`.

#### Notes for the editor

- PLAN headline H4 should be restated with the per-wheel trigger (S4-DR-09: 5.1 orbits) and the simulator's lack of secular drag (S4-DR-04).
- PLAN Problem 15.1 is reversed by ruling Q16 (see CHANGES_ch15).
- The back matter keeps O1's Peters (2023) AIA reference, which is not in S4's SOURCES.md; merge it from O1's sources.
- No new external references; no new EOSAT-1 extensions; no files outside the volume edited; no git commit.


## 2026-12-04 — Iodine propulsion baseline

- `analysis/ch04_disturbances.py` no longer reads `thrust_bol_n`: it computes the iodine thruster's misalignment torque from `prop.yaml` (0.80 mN × 5 mm = 4.0 µN m; 4.8 mN m s per 20-minute arc, 6.5 % of the 73.4 mN m s Y envelope; 15 arcs to saturate; rods 19.8 times the torque) and keeps the former 0.33 N module's analysis with its values held as constants. Rerun; the former-module outputs are unchanged.
- S4-DR-05 closed (Chapter 4 §4.6.1 status paragraph, Appendix register); the former analysis is kept as a worked finding. S4-DR-25 re-scoped: Worked Example 13.5 was run with the former module and must be rerun on the current configuration (not done here; it is a simulator run).
- Second pass (2026-12-04): Table 4.x thrust-misalignment row (4.0 µN m, 4.8 mN m s per arc; former values kept), problem and answer 4.6 (former module labelled; 10.7 arcs to the 70 % trigger), §6.4 momentum per millimetre (70.1 mN m s per former burn, 0.96 mN m s per iodine arc), §9 momentum-management paragraph (iodine thruster, dump within the orbit), register introduction (S4-DR-05 closed, S4-DR-25 closes on the WE 13.5 rerun), NUMBERS one-wing-failed torque (23.0 µN m). No 12.40 kg mass-property passage remained in the chapters. Draft PDF rebuilt 2026-12-04.
- **To rerun** (marked in Chapter 13): Worked Example 13.5 in the simulator on the iodine configuration.

## 2026-12-15 — Review against the GenCube research (round 2, findings S4-R2-01 to S4-R2-11)

Owner rulings of 15 December 2026 applied. The configuration (`sim/`) is untouched; no analysis script changed, since every added number is a published value or one line of arithmetic recorded in `NUMBERS.md`. No French copy of this volume exists, so the changes are in English only.

- **Legal notice.** `chapters/00_front_matter.md`: series notice under `## Notice`, between the `legal-notice:v1` markers, before the preface.
- **S4-R2-01 (missing).** The anchor tracker's published 6″ against the 20″ figure of the export-list entry is stated in §1.3.3 and in the new Table 6.6 (§6.6.3), with its status, the United States origin of the anchor unit marked unconfirmed as to classification, and pointers to L1 Chapter 8 and L1-DR-11. Table 5.3 points to it. PLAN's promised list of controlled AOCS items for L1 is Table 6.6 as far as this volume can state it.
- **S4-R2-02 (missing).** Paragraph "What the trade did not score" after Worked example 1.2 (procurement criterion; a 30″ catalogue tracker); new Problem 11.9 with its answer (AKE 0.0277° radial, 45 % margin).
- **S4-R2-03 (missing).** New §5.6.3 "Receivers as bought: speed and altitude limits"; Canadian status of a receiver with its limits removed recorded as unconfirmed; GNSS-simulator unit test added to §14.2.4.
- **S4-R2-04, S4-R2-11 (missing).** New §6.6 "Attitude-control units as purchased items": §6.6.1 what is sold (Table 6.5), §6.6.2 what the buyer checks (supply range, driver, heat and grounding at the feet, mounting, magnetic behaviour, option sheet), §6.6.3 export and availability (Table 6.6), §6.6.4 mass check. No pin table or command set is printed. Problem 6.9 added.
- **S4-R2-05 (inconsistent, raised as a finding).** **S4-DR-30**: trackers and wheels 1.44 kg against the 0.90 kg AOCS node. §1.4.1, §6.6.4, Appendix B §B.9, Appendix F (row and F.3). S1 owns the mass budget.
- **S4-R2-06 (check, missing).** §4.5: measured dipoles of two nanosatellites and what they say about the configured 0.0112 A m². §14.3.2: deperm step before the measurement, as-delivered and post-deperm values both recorded, and a repeat after each rod is pulsed. The configured value is unchanged.
- **S4-R2-07 (fine, data points added).** §5.2.2: two vendor statements.
- **S4-R2-08 (check).** §6.3.2 and Appendix B §B.9: the 1.6 A m² rod figure marked "to be confirmed against the current NewSpace Systems rod datasheet"; the number is not changed.
- **S4-R2-09 (inconsistent, minor).** Table 4.5 and Appendix B name the offset behind each thrust-misalignment figure (5.0 mm here, 5.26 mm in S1).
- **S4-R2-10 (fine).** No change.
- **Sources.** `SOURCES.md` section 14: 17 entries read by text extraction in the research pass and not re-opened here, plus notes on NSS-MTQ and MDA-NST.
- **For the editor.** Draft PDF not rebuilt. `PLAN.md` not edited.
- **For the owner.** (1) Is it acceptable to print that the anchor tracker is supplied from the United States with its classification marked unconfirmed (review question 11)? It is printed that way now. (2) S4-DR-30 needs S1's ruling. (3) The rod anchor (NCTR-M016, 1.6 A m²) still has no datasheet row.
