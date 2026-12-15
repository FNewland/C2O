# S4 — Number log

Every computed number in S4 is produced by a script in `analysis/`, run, and recorded here with its inputs and an independent check. Inputs are labelled **[config]** (read from `sim/configs/eosat1/`), **[calculated]**, **[estimated]** (with basis) or **[ASSUMPTION: …]**.

Configuration frozen for this pass: `sim/configs/eosat1/` as found on 2026-12-01 (aocs.yaml with the 2026-11 control block; orbit.yaml with the 2026-10-30 inclination ruling). Script: `analysis/00_baseline_check.py`, run 2026-12-01 with Python 3, numpy 2.5.3, scipy 1.18.1, PyYAML 6.0.3. Run time about 2.5 s.

Constants used by the script are those of the simulator (`smo_common/attitude.py`): μ = 3.986004418 × 10¹⁴ m³ s⁻², R_E = 6378.137 km, surface equatorial dipole field B₀ = 3.12 × 10⁻⁵ T; solar pressure 1361 W m⁻² / c.

## H1 — Orbit

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Orbit radius used for torques | 6891.1 | km | R_E + 513 km [config `orbit.yaml altitude_km`] | Kepler a from the TLE mean motion is 6871.9 km; the 19 km difference is the gap between a mean geodetic altitude over an oblate Earth and a radius from the equatorial radius. Torques scale as r⁻³: 0.8 % effect. |
| Orbital velocity | 7605.4 | m s⁻¹ | √(μ/r) | O1 and D1 quote about 7.6 km s⁻¹ at 500 km. |
| Orbit rate n | 1.1037 × 10⁻³ | rad s⁻¹ | √(μ/r³) | 0.0632 ° s⁻¹, the nadir-tracking pitch rate; D1 uses 0.063 ° s⁻¹ at 500 km. |
| Period | 94.49 | min | 1440 / 15.24 rev day⁻¹ [config TLE] | Equals O1 NUMBER_LOG (94.49 min). Period from r is 94.88 min (+0.42 %): use the TLE value in text. |

## H2 — Mass properties

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Configured inertia, diagonal | 0.180, 0.150, 0.060 | kg m² | [config `aocs.yaml mass_properties`] | Principal moments 0.0599, 0.1499, 0.1802 (products of inertia ≤ 0.003 rotate the axes by under 3°). |
| Uniform 12 kg box, 0.100 × 0.226 × 0.366 m | 0.185, 0.144, 0.061 | kg m² | m/12 (b² + c²) [config `geometry.yaml bus.size_m`] | Configured / box = 0.97, 1.04, 0.98: the configured tensor is a stowed spacecraft with no wings. |
| Estimated inertia with wings deployed | 0.426, 0.139, 0.303 | kg m² | bus 9.86 kg box + 2 × 1.07 kg thin plates, two 209 × 342 mm panels per wing outward from y = ±0.113 m [`eps.yaml` comment, `geometry.yaml wings`]; [ASSUMPTION: uniform plates, hinge and HDRM mass spread over the panel] | Parallel-axis term dominates: 2 × 1.07 × 0.322² = 0.222 kg m² added to I_xx and I_zz. Order-of-magnitude check: wings reach 0.53 m from the axis, so a 2× increase in I_xx is expected. See EOSAT1_EXTENSIONS E1 and open question 1. |

## H3 — Worst-case environmental torques at 513 km (aocs.yaml inputs)

| Torque | Value (N m) | Inputs | Check |
|---|---|---|---|
| Gravity gradient, 45° off the principal axis, ΔI = I_max − I_min | 2.20 × 10⁻⁷ | (3μ/2r³) ΔI, ΔI = 0.120 kg m² [config inertia] | Brute-force search of |3μ/r³ (n̂ × I n̂)| over 65 341 nadir directions gives the same 2.198 × 10⁻⁷ N m. The aocs.yaml comment quotes 4.5 × 10⁻⁷ at 450 km; the r⁻³ change is only 3 %, so that comment overstates the term by about 2× (it appears to use 3μ/r³ without the ½). Flag to the editor. |
| Aerodynamic | 2.29 × 10⁻⁷ | ½ρv²C_D A d with ρ = 2.0 × 10⁻¹² kg m⁻³, C_D = 2.2, A = 0.06 m², d = 0.03 m [config `disturbances`] | Agrees with the aocs.yaml comment (2.3 × 10⁻⁷). ρ is the legacy 450 km value; [ASSUMPTION: ρ kept as a conservative mean until NRLMSIS 2.0 values at 513 km are computed, EOSAT1_EXTENSIONS E3]. D1 gives 6 × 10⁻¹³ to 5 × 10⁻¹² kg m⁻³ at 500 km, so the term spans 0.07–0.57 µN m. |
| Solar radiation pressure | 1.16 × 10⁻⁷ | (S/c) C_r A d with C_r = 1.5, A = 0.34 m² [config], d = 0.05 m (hard-coded cp offset along body Y in `aocs_basic._disturbance_torques`) | Agrees with the aocs.yaml comment (1.1 × 10⁻⁷). Limiting case: zero in eclipse, as modelled. |
| Residual dipole, polar field | 5.53 × 10⁻⁷ | |m| B with m = (0.008, −0.005, 0.006) A m², |m| = 0.0112 A m² [config]; B_pole = 2B₀(R_E/r)³ = 49.5 µT | Equatorial field 24.7 µT gives 2.8 × 10⁻⁷. The config comment (5 × 10⁻⁷) used |B| ≈ 45 µT. Dimensional check: A m² × T = N m. |
| Sum of magnitudes | 1.12 × 10⁻⁶ | | Upper bound (all aligned). |
| RSS | 6.48 × 10⁻⁷ | | Dipole term dominates, as D1 §10.2 found for EOSat-3U. |

## H4 — Wheel momentum envelope against accumulation

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Per-wheel capacity | 29.95 | mN m s | I_w ω_max = 5.2 × 10⁻⁵ kg m² × 5500 rpm [config] | Datasheet anchor in aocs.yaml: 30 mN m s. |
| Bias momentum per wheel | 6.53 | mN m s | 1200 rpm [config `nominal_speed_rpm`] | 22 % of capacity; signs [+,−,+,−] cancel in the body. |
| Pyramid envelope, body X and Y | 73.4 | mN m s | linear programme: max t s.t. A w = t ê, |w_i| ≤ h; azimuths 45/135/225/315°, elevation 30° [config `geometry`] | Closed form 4 cos30° cos45° h = 73.4. The aocs.yaml comment gives 37 (2 cos30 cos45 h); with all four wheels the Y and Z components cancel and the X capacity is twice that. Flag to the editor. |
| Pyramid envelope, body Z | 59.9 | mN m s | as above | Closed form 4 sin30° h = 59.9; aocs.yaml quotes 60. |
| Secular accumulation bound | 3.67 | mN m s per orbit | RSS torque × period | Upper bound: assumes the whole RSS torque is constant in the body frame for a full orbit. |
| Aerodynamic accumulation (secular in LVLH) | 1.30 | mN m s per orbit | T_aero × period | The physically secular term in nadir pointing. |
| Cyclic amplitude of the dipole term | 0.25 | mN m s | T_mag / 2n | Dipole torque varies at about twice orbit rate, so it stores and returns momentum within the orbit. |
| Orbits to the 70 % autonomous-desat threshold, worst case | 11.4 | orbits | 0.70 × 59.9 mN m s / 3.67 | Planner (activity_types.yaml) books one dump per day; consistent with this bound. **Superseded for the simulator (review 2026-12-03):** the trigger watches the most-loaded wheel and fires at 18.9 mN m s in the worst direction, 5.1 orbits (Chapter 6, S4-DR-09; NUMBERS_ch06, NUMBERS_ch09 review rows). |

## H5 — Magnetorquer authority

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Maximum MTQ torque | 3.96 × 10⁻⁵ to 7.92 × 10⁻⁵ | N m | 1.6 A m² [config `max_dipole_am2`] × 24.7–49.5 µT | aocs.yaml quotes 4.8 × 10⁻⁵ at 30 µT. 35–71× the worst-case disturbance sum. |
| Instantaneous-torque dump time, 20 mN m s at 30 µT | 417 | s | H / (m B) | Lower bound only: the torque m × B is perpendicular to B, so the parallel component waits for the field to rotate. aocs.yaml measured 1521 s to reach 5 mN m s and 2857 s to 1 mN m s. |
| Desaturation gain against field sweep rate | 0.91 | — | k = 0.002 s⁻¹ [config] / 2n | aocs.yaml sets k ≈ 1.8 ω_B with ω_B ≈ 2.2 × 10⁻³ s⁻¹ at 450 km; at 513 km 2n = 2.21 × 10⁻³ s⁻¹ (the config note's "1.8" appears to use ω_B ≈ Ω, not 2Ω). Chapter 9 derives the optimum. |

## H6 — B-dot detumble time

Inputs: k = 5.0 × 10⁵ A m² (T/s)⁻¹ [config `bdot_gain_am2_per_tps`], m_max = 1.6 A m² [config], initial tumble 14 ° s⁻¹ [config comment: the sweep starts from a 14 ° s⁻¹ separation tumble; ASSUMPTION: rate split equally over the three body axes], exit at 0.5 ° s⁻¹ held 30 s [config `transitions`], configured inertia.

| Quantity | Value | Unit | Method | Check |
|---|---|---|---|---|
| Rod saturation boundary | 6.11 | ° s⁻¹ | ω_sat = m_max / (k B), B = 30 µT | Above this rate the commanded dipole clips at 1.6 A m². |
| Closed-form estimate | 2279 (0.40 orbit) | s | saturated phase I Δω /(η m_max B) + linear phase τ ln(ω_sat/ω_exit), τ = I/(η k B²) = 601 s, η = 2/3 for the share of ω perpendicular to B | Optimistic lower bound: it ignores the rate about B̂, which B-dot cannot damp, and the field's own rotation at about 2n, which keeps a floor under |Ḃ|. |
| Numerical rigid-body simulation | 4086 (0.72 orbit) | s | RK4, h = 0.5 s, ideal noise-free B-dot from the differenced body-frame field, tilted dipole (as `smo_common.attitude.igrf_dipole_eci`), circular 97.39° orbit, gyroscopic coupling, no disturbances | Independent of the simulator code. The simulator's own gain sweep with 50 nT magnetometer noise and the IIR filter reached exit in 4322 s (aocs.yaml); the two agree within 6 %. The closed form is 44 % short, and Chapter 9 explains the gap. |

## H7 — Star-tracker sun blinding (nadir attitude)

Inputs: β = −20.8° and −31.2° (O1 NUMBER_LOG yearly range), ST1 boresight +Z, ST2 boresight (0, 0.707, 0.707) [config `geometry.yaml`], exclusion 15° [config `star_tracker_sun_exclusion_deg`] and 45° (NST standard baffle, MDA-NST datasheet).

| Case | ST1 minimum sun angle | ST1 fraction of orbit blinded, 15° | ST1 fraction blinded, 45° | ST2 minimum sun angle |
|---|---|---|---|---|
| β = −20.8° | 20.8° | 0.0 % | 22.7 % | 65.8° |
| β = −31.2° | 31.2° | 0.0 % | 19.0 % | 76.2° |

Check: closed form 2 arccos(cos ε / cos β)/360° gives the same 22.7 % and 19.0 %. ST1's minimum sun angle equals |β| because the zenith sweeps the orbit plane; ST2's is 45° + |β| because it is canted away from the Sun. With the datasheet baffle ST1 is blinded around orbit noon for about a fifth of every orbit and ST2 is never blinded; with the configured 15° neither is. Earth's angular radius at 513 km is 67.8°, so the limb stays 67.2° from ST2's boresight (25° exclusion).

## H8 — Imager pointing scale

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| IFOV | 65.09 µrad (13.43″) | — | 5.5 µm / 84.5 mm [config `payload.yaml`] | |
| GSD at 513 km | 33.4 | m | h × IFOV | payload.yaml quotes 33.4 m. |
| Smear over one line at the capture rate gate | 0.0055 | pixel | 0.005 ° s⁻¹ [config `activity_types.yaml` gate] × 1/244 s [config `line_rate_hz`] | 0.074″ against a 13.4″ pixel: line-time smear is not the driver; the RPE requirement must come from band-to-band registration over the scene (EOSAT1_EXTENSIONS E2). |
| Geolocation error from the knowledge budget | 448 m (13.4 GSD) | — | 513 km × tan 0.05° [manual 02_aocs.md §7, 3σ] | Small-angle check: 513 000 × 8.73 × 10⁻⁴ = 448 m. |


---

# Per-chapter number logs (merged by the review, 2026-12-03)

The files `analysis/NUMBERS_chNN.md` remain in place and are the working copies; the text below is a copy, in chapter order, made after every script was rerun from a clean shell on 2026-12-01/03 (see `REVIEW.md`). The reviewer's independent recomputations are in `analysis/review_independent_checks.py` and `analysis/out/review_independent_checks.log`.


## From `analysis/NUMBERS_ch01.md`

## S4 Chapter 1 — number log

Script: `analysis/ch01_requirement_flowdown.py` (imports helpers from `ch02_frames_quaternions.py`). Run 2026-12-01, Python 3.13, numpy 2.5.3, PyYAML 6.0.3. Configuration: `sim/configs/eosat1/` as found on 2026-12-01. Inputs labelled [config], [calculated], [estimated] or [ASSUMPTION].

### WE1.1 Requirement flow-down

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| IFOV | 65.09 µrad = 13.43″ | — | pitch 5.5 µm, f 84.5 mm [config payload.yaml] | Same as NUMBERS.md H8. |
| GSD at 513 km | 33.4 | m | h × IFOV [config orbit.yaml] | payload.yaml quotes 33.4 m. |
| Full cross-track FOV | 29.856 | deg | 2 atan(8192 × 5.5 µm / 2 / 84.5 mm) | geometry.yaml `payload.fov_deg` 29.856. |
| Swath | 273.5 | km | 2 h tan(14.928°) | payload.yaml comment gives 273 km at 513 km. |
| Ground speed (sub-satellite, no Earth rotation) | 7039 | m s⁻¹ | √(μ/r) R_E/r | Limiting case: equals orbital speed as r → R_E. |
| Square-pixel line rate at 513 km | 210.8 | Hz | v_g / GSD | Configured 244 Hz equals the 450 km value (P1.2), consistent with payload.yaml's note that line rate was not rescaled. |
| Line time | 4.098 | ms | 1/244 Hz [config] | — |
| Scene duration | 8.39 | s | 2048 lines / 244 Hz [config] | payload.yaml comment: 8.4 s. |
| Scene along-track length | 59.1 | km | 2048 × v_g / 244 | payload.yaml comment: 60 km. |
| Smear in one line at the rate gate | 0.074″ = 0.0055 pixel | — | 0.005 ° s⁻¹ [config activity_types.yaml] × 4.098 ms | Dimensional: rad s⁻¹ × s = rad. Same as H8. |
| Drift over one scene at the rate gate | 151.1″ = 11.3 pixel | — | 0.005 ° s⁻¹ × 8.39 s | 0.005 × 8.39 × 3600 = 151.0″ by hand (rounding of 8.39). |
| RPE (E2, half IFOV) | 6.71 | arcsec | IFOV/2 [EXTENSION E2] | — |
| Rate for whole-scene drift ≤ RPE | 2.22 × 10⁻⁴ | ° s⁻¹ | 6.71″ / 8.39 s | Ratio to gate 23 (0.005/2.22e-4 = 22.5). |
| Longest band interval held by the gate | 0.373 s = 91 lines | — | 6.71″ / (0.005 ° s⁻¹) | 0.373 × 244 = 91. |
| Geolocation from AKE 0.05° (3σ), nadir | 448 m = 13.4 GSD | — | h tan 0.05° [config manual §7] | Same as H8. |
| Geolocation, swath edge | 480 | m | h [tan(α+δ) − tan α] | Small-angle h δ / cos² α = 480 m. |
| APE 0.10° shift, nadir / edge | 895 / 959 | m | [EXTENSION E2] | Small-angle edge form 959 m. |
| APE edge shift as share of swath | 0.35 | % | 959 m / 273.5 km | E2 statement "under 0.4 %". |
| NOMINAL / FINE / COARSE_SUN 3σ pointing | 0.060 / 0.021 / 4.5 | deg | 3 × pointing_sigma_deg [config aocs.yaml] | Ratios to APE 0.60, 0.21, 45. |

### WE1.2 Architecture trade

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Weights | APE 25, AKE 20, mass 10, power 10, cost 15, maturity 10, operability 10 | [ASSUMPTION: programme weights set before scoring, recorded in the chapter] | Sum 100. |
| Weighted scores A/B/C/D | 2.90 / 2.60 / 3.90 / 3.10 | scores of Table 1.3 [estimated, evidence in the table] | Hand: C = (25·5+20·5+10·2+10·2+15·3+10·4+10·4)/100 = 3.90. |
| Sensitivity, 3⁷ = 2187 weight sets at −20/0/+20 % | C wins all 2187 among compliant options | renormalised weights | — |
| C − D margin | 0.80 | | |
| Scoring evidence, mass increments | trackers 2 × 0.35 = 0.70 kg [MDA-NST]; wheels 4 × 0.185 = 0.74 kg [config aocs.yaml anchor comment] | hand arithmetic | — |
| Mass+power+cost weight multiplier for A to outscore C (no gate) | 2.15 (share 54 %) | | Step search 0.05. |

### Problems

| Problem | Value | Check |
|---|---|---|
| P1.1 IFOV / APE / AKE / RPE | 6.0 µrad (1.24″) / 14.4″ (0.0040°) / 12.4″ / 0.62″ | IFOV = 3/500 000 rad. |
| P1.2 (450 km) GSD / swath / geolocation / edge shift / line rate / scene | 29.3 m / 239.9 km / 393 m / 842 m (0.35 %) / 244 Hz / 60.0 km | payload.yaml 240 km swath ruling at 450 km. |
| P1.3 1 dB loss, 50 µrad Gaussian beam | 17.0 µrad = 3.50″ | θ = θ_d √(ln 10^0.1 / 2) = 0.3393 θ_d. |
| P1.4 99.73 % two-axis radius | 3.439σ; 0.0688° NOMINAL (69 % of APE), 0.0241° FINE (24 %) | Rayleigh: √(−2 ln 0.0027). |
| P1.5 magnetic-only vs APE | 45× | 4.5/0.10. |
| P1.6 AOCS energy per day / orbit average / share of 28.8 W | 201.1 Wh / 8.38 W / 29 % | eclipse fraction 0.352 from ch04; mode powers [config]; [ASSUMPTION: 4 × 10 min FINE, one 40 min DESAT]. |
| P1.7 band interval at full-IFOV RPE | about 182 lines | Linear scaling of 91 lines (2 × 91). |


## From `analysis/NUMBERS_ch02.md`

## S4 Chapter 2 — number log

Script: `analysis/ch02_frames_quaternions.py` (also the shared helper module for Chapters 1–4). Run 2026-12-01, Python 3.13, numpy 2.5.3, sgp4 2.27, PyYAML 6.0.3. The simulator functions (`smo_common.attitude`) are imported only as checks.

### Frames and time

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| GMST at t₀ (2026-08-20T12:00Z) | 148.838225 | deg | IAU-82 polynomial as `propagator._gmst` [EOSAT1-SIM] | `sgp4.propagation.gstime` gives 148.838225°. |
| Earth rotation rate implied | 0.004178075 | ° s⁻¹ | linear coefficient / 86400 | — |
| Rotation of an Earth-fixed vector per 1 s of time error | 15.04 | arcsec | 0.004178075 × 3600 | Same order as the 15″ configured tracker misalignment. |
| GMST round trip through `gmst_from_position` | 8.9 × 10⁻¹⁶ | rad | one orbit, 30 s steps | Rounding level: exact by construction (longitude is the same geocentric and geodetic). |

### WE2.1 Nominal attitude at t₀ + 600 s

| Quantity | Value | Inputs | Independent check |
|---|---|---|---|
| r_ECI (TEME) | (−2236.796, 4960.904, 4191.183) km, |r| 6868.758 km | TLE [config orbit.yaml], SGP4 | — |
| v_ECI | (3016.479, −3681.268, 5949.843) m s⁻¹ | | |
| C_BI | rows (0.395455, −0.482156, 0.781755), (0.858818, 0.495876, −0.128601), (−0.325648, 0.722242, 0.610181) | BODY_FROM_LVLH diag(1,−1,−1) [EOSAT1-SIM] | ‖CCᵀ − I‖ = 3.2 × 10⁻¹⁶; det 1.000000000000. |
| q_BI (xyzw) | (−0.268979, −0.350086, −0.423925, 0.790808) | independent Shepperd | Simulator `dcm_to_quat` identical (difference 0); round trip to DCM 2.0 × 10⁻¹⁶; hand Shepperd in the chapter reproduces each component. |
| Euler angle / axis | 75.4778° about (−0.43946, −0.57198, −0.69262) | | |
| Body +Z · r̂ | 1.0 | | Zenith pointing confirmed. |
| β at t₀ + 600 s | −30.49 | deg | low-precision Sun as `propagator._sun_eci` | Inside O1 range −20.8 to −31.2°. |
| Composition rule residual C(qa⊗qb) − C(qb)C(qa) | 2.0 × 10⁻¹⁶ | arbitrary qa, qb | — |
| sim `quat_mult` vs Hamilton product | 1.3 × 10⁻¹⁶ | | — |

### WE2.2 Small-angle error

| Angle | |2δq_v| (rad) | Full angle (rad) | Difference (rad) | Check |
|---|---|---|---|---|
| 0.01° | 1.745329250e-4 | 1.745329252e-4 | 2.2e-13 | Θ³/24 |
| 0.1° | 1.745329030e-3 | 1.745329252e-3 | 2.2e-10 | Θ³/24 |
| 1° | 1.745307100e-2 | 1.745329252e-2 | 2.2e-7 | Θ³/24 = 2.215e-7 (agrees to 4 figures) |
| 5° | 8.723877473e-2 | 8.726646260e-2 | 2.8e-5 | |
| 10° | 0.1743114855 | 0.1745329252 | 2.2e-4 | |
| 30° | 0.5176380902 | 0.5235987756 | 6.0e-3 | |
| 90° | 1.414213562 | 1.570796327 | 0.157 | 2 sin 45° / (π/2) = 0.9003 |
| Angle where difference first exceeds 1e-6 rad | 1.66° | | | step 0.01° |
| sim `quat_error_vec` vs this chapter | ≤ 1 × 10⁻¹⁶ rad all rows | | | |
| sim `quat_angle_deg` vs atan2 form | 1.1 × 10⁻¹² rad at 0.01° (arccos precision loss) | | | |

### Problems

| Problem | Value | Check |
|---|---|---|
| P2.1 q for yaw 30°, pitch 20°, roll 10° | (0.038135, 0.189308, 0.239298, 0.951549) | Two routes agree to 1.1 × 10⁻¹⁶; Euler round trip 30/20/10. |
| P2.2 angle of −q | 284.5222° (= 360 − 75.4778) | — |
| P2.3 nadir → COARSE_SUN at orbit noon, β −20.8° | 108.81°; Sun in body (0, −0.3551, 0.9348) | sin 20.8° = 0.3551, cos 20.8° = 0.9348. |
| P2.4 vendor quaternion translation | reorder: (−0.268979, −0.350086, −0.423925, 0.790808); conjugate case (0.268979, 0.350086, 0.423925, 0.790808) | — |
| P2.5 MRP shadow set, 270° about z | 2.414 → −0.414 | tan 67.5°, tan(−22.5°). |
| P2.6 operation counts | DCM product 27 mult + 18 add; Hamilton 16 + 12; vector rotation DCM 9 + 6, quaternion 32 + 24 (two products) or 18 + 12 (t = 2 q_v × v form) | Counted by hand. |
| P2.7 GMST recovery error / timing sensitivity | 8.9 × 10⁻¹⁶ rad / 15.04″ per second | — |


## From `analysis/NUMBERS_ch03.md`

## S4 Chapter 3 — number log

Script: `analysis/ch03_rigid_body.py`. Run 2026-12-01, Python 3.13, numpy 2.5.3. Constants and configuration through `ch02_frames_quaternions.py`.

### WE3.1 Inertia

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Principal moments of the configured tensor | 0.05991, 0.14988, 0.1802 | kg m² | aocs.yaml inertia [config] | NUMBERS.md H2 (0.0599, 0.1499, 0.1802). |
| Principal-axis offsets from body Z / Y / X | 1.59 / 3.80 / 3.99 | deg | eigenvectors | Products ≤ 0.003 kg m²: small-angle estimate 0.003/0.12 rad ≈ 1.4°, same order. |
| Uniform 12 kg box | 0.185, 0.144, 0.0611 | kg m² | 0.100 × 0.226 × 0.366 m [config geometry.yaml] | Ratios cfg/box 0.973, 1.042, 0.982. |
| Deployed tensor (E1) | 0.4259, 0.1391, 0.3032 | kg m² | bus 9.86 kg box + 2 × 1.07 kg plates from |y| 0.113 to 0.531 m [config eps.yaml comment, geometry.yaml]; [ASSUMPTION: uniform plates, hinge mass spread] | Parallel-axis term 2 × 1.07 × 0.322² = 0.222 kg m²; triangle inequality holds. Matches EOSAT1_EXTENSIONS E1 (0.43, 0.14, 0.30). |
| Ratio deployed / configured | 2.37, 0.93, 5.05 | — | | |
| One wing failed (+Y deployed) | 0.2956, 0.1415, 0.1723; CoM +28.7 mm Y | kg m², mm | stowed wing inside a 10.93 kg box [ASSUMPTION] | CoM shift 1.07 × 0.322 / 12.0 = 28.7 mm. |

### WE3.2 Separation tumble (one orbit, RK4 h = 0.5 s)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Initial rate per axis | 0.14107 rad s⁻¹ | 14 ° s⁻¹ split equally [config aocs.yaml comment; ASSUMPTION: equal split, as H6] | 14/√3 = 8.083 ° s⁻¹. |
| Kinetic energy | 3.880826 × 10⁻³ J | configured tensor | — |
| Angular momentum | 34.21 mN m s | | |
| Relative drift over one orbit: T / |H| / inertial H | 2.1 × 10⁻⁶ / 1.0 × 10⁻⁶ / 1.4 × 10⁻⁶ | 11 339 steps | Conservation (independent physical check). |
| H²/2T | 0.15081 kg m² | | > I_mid 0.14988 → maximum-axis polhode. |
| Rate magnitude range | 13.00 to 14.52 ° s⁻¹ | | |
| Polhode period | ~104.8 s | mid-axis sign changes | |
| Angle max axis to H | 18.2 to 79.0° | | |
| Momentum / one wheel capacity | 1.14 | 29.95 mN m s [config] | 34.21/29.95. |
| Share of Z envelope | 57 % | 59.9 mN m s (H4) | 34.21/59.9 = 0.571. |
| Momentum at 0.5 ° s⁻¹ about max axis | 1.573 mN m s | | 0.1802 × 0.5 × π/180. |

### Intermediate-axis run and norm drift

| Quantity | Value | Check |
|---|---|---|
| ω₂ sign reversals (0.5 rad s⁻¹ about mid axis) | 49.2, 124.9, 200.6, 276.4 s | — |
| Linear growth rate λ | 0.2513 s⁻¹ (e-fold 4.0 s) | Closed form Ω√((I₂−I₁)(I₃−I₂)/(I₁I₃)). |
| Euler: time to |q| − 1 = 10⁻³ at h 0.5 s, 1 ° s⁻¹ | 52.5 s (105 steps) | Closed form 2 ln 1.001 / ln(1 + (hω/2)²) = 105.0. |
| Euler / RK4 / exp map after 1 h | 7.094 × 10⁻² / −3.455 × 10⁻¹³ / 4.4 × 10⁻¹⁶ | RK4 per-step loss x⁶/144 ≈ 5 × 10⁻¹⁷ (x = hω/2): below double precision, so the 3.5e-13 is rounding. |

### Wheels

| Quantity | Value | Check |
|---|---|---|
| Bias momentum per wheel | 6.535 mN m s | 5.2e-5 × 1200 × 2π/60. |
| Body sum, signs [+,−,+,−] | 0 (to 10⁻¹²) | Null-space vector (−0.5, 0.5, −0.5, 0.5). |
| Body sum, all positive | 13.07 mN m s along +Z | 4 sin 30° × 6.535. |
| Gyroscopic torque n ŷ × 13.07 mN m s | 14.42 µN m about +X | 1.10365e-3 × 13.069e-3. |

### WE3.3 Gravity-gradient stability (n = 1.10365 × 10⁻³ rad s⁻¹)

| Case | k_R | k_Y | Pitch | Roll–yaw roots (units of n) | e-fold | Check |
|---|---|---|---|---|---|---|
| Stowed | +0.500 | −0.500 | 1.549 n, 3675 s | ±0.6166; ±1.6218 i (period 3510 s) | 1469 s, 0.26 orbit | Numerical Jacobian of nonlinear model: same roots to 4 decimals. |
| Deployed E1 | −0.385 | −0.946 | 1.627 n, 3500 s | ±0.7426 ± 0.8098 i (period 7030 s) | 1220 s, 0.22 orbit | Same. |
| One wing failed | −0.104 | −0.894 | 1.617 n, 3521 s | ±0.3309 ± 0.7072 i (period 8050 s) | 2738 s, 0.48 orbit | Same. |
| Symmetric body (limiting case) | 0 | 0 | 0 | ±1 i, 0, 0 | — | Free nutation at n in the rotating frame. |

### Problems

| Problem | Value |
|---|---|
| P3.7 first wing mode for 10× separation from FINE ω_n 0.08 rad s⁻¹ | 0.80 rad s⁻¹ = 0.127 Hz |
| P3.4 gyroscopic torque | 14.42 µN m (13× the 1.12 µN m disturbance sum, H3) |


## From `analysis/NUMBERS_ch04.md`

## S4 Chapter 4 — number log

Script: `analysis/ch04_disturbances.py` with coefficients in `analysis/ch04_igrf14_coeffs.py`. Run 2026-12-01, Python 3.13, numpy 2.5.3, sgp4 2.27, pymsis 0.13.0 (NRLMSIS 2.0 via `version=2.0`). Orbit: SGP4 from the `orbit.yaml` TLE from t₀ = 2026-08-20T12:00Z.

### Orbit and geometry

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| β at epoch | −30.48° | low-precision Sun [EOSAT1-SIM series] | Inside O1 range. |
| Geodetic altitude over one day | 495.9 to 523.0 km, mean 505.8 km | SGP4 + WGS-84 | Series baseline: TLE mean geodetic altitude 505.8 km. |
| Eclipse fraction (cylindrical, one day) | 0.352 | | power_budget.py 0.351–0.372 (conical, year). |
| Co-rotation wind at equator | 503 m s⁻¹ = 6.6 % of v | ω_E r | — |

### WE4.1 Worst-case torques (same as NUMBERS.md H3)

| Torque | Value (N m) | Check |
|---|---|---|
| Gravity gradient | 2.198 × 10⁻⁷ | Vector search over 65 341 directions (H3). Config-comment formula 3μ/r³ΔI = 4.396 × 10⁻⁷ (2×; B2). |
| Aerodynamic | 2.291 × 10⁻⁷ | aocs.yaml comment 2.3 × 10⁻⁷. |
| SRP | 1.158 × 10⁻⁷ | aocs.yaml comment 1.1 × 10⁻⁷. |
| Residual dipole | 5.532 × 10⁻⁷ | Dimensional check A m² T = N m. |
| Sum / RSS | 1.118 × 10⁻⁶ / 6.482 × 10⁻⁷ | — |
| GG in perfect nominal attitude | (−3.68, −11.04, 0) nN m, 11.6 nN m | Products of inertia only; zero for a diagonal tensor (ch03 equilibrium residual 0). |
| GG in COARSE_SUN at orbit noon, β −20.8° / −31.2° | 0.154 / 0.200 µN m | Below the 0.220 worst case. |

### WE4.2 Field models

| Quantity | Value | Check |
|---|---|---|
| IGRF-14 dipole B₀ at 2026.634 | 29.707 µT | From g₁⁰, g₁¹, h₁¹ with SV. |
| North geomagnetic pole (IGRF) | colatitude 9.14°, longitude −72.83° | Simulator 9.41°, −72.70°. |
| Simulator/IGRF dipole ratio | 1.0503 (+5.0 %) | — |
| IGRF dipole at r = 6891.1 km, equator / pole | 23.48 / 46.95 µT | (6371.2/6891.1)³ × 29.707. |
| Surface N pole Bz: IGRF / simulator | −56.38 / +61.56 µT | Sign reversed. |
| Surface equator (lon 0) Bz: IGRF / simulator | +27.42 / −30.78 µT | Sign reversed. |
| |B| along one day: IGRF / simulator | 18.3–51.8 (mean 36.2) / 24.9–50.1 µT | — |
| Magnitude error sim vs IGRF | mean +8.0 %, RMS 22.6 %, range −25.8 to +81.5 % | — |
| Direction error sim vs IGRF (as coded) | mean 171.3°, min 144.9°, max 179.9° | — |
| Direction error, sim sign reversed | mean 8.73°, RMS 10.67°, 95th pct 20.98°, max 35.08° | IGRF centred dipole vs IGRF: mean 8.72°, max 34.75°. |
| IGRF centred dipole magnitude error vs IGRF | RMS 20.3 %, range −29.4 to +72.5 % | — |
| Synthesis checks | B + ∇V: 1.8 × 10⁻⁹ relative; n = 1 vs closed-form dipole 2.9 × 10⁻¹⁶; re-implemented sim dipole vs `igrf_dipole_eci` 0 | Independent second routes. |

### WE4.4 NRLMSIS 2.0 density (one-day track; F10.7 = F10.7a; [ASSUMPTION: Ap = 15 for all cases])

| Case | Orbit-mean ρ (kg m⁻³) | Range | Aero torque (N m) | Pitch momentum (mN m s/orbit) | Orbits / days to 70 % of Y envelope (51.4 mN m s) |
|---|---|---|---|---|---|
| F10.7 70 | 7.624 × 10⁻¹⁴ | 3.38e-14 – 1.23e-13 | 8.732 × 10⁻⁹ | 0.050 | 1037 / 68.1 |
| F10.7 140 | 4.689 × 10⁻¹³ | 2.55e-13 – 7.04e-13 | 5.370 × 10⁻⁸ | 0.304 | 169 / 11.1 |
| F10.7 200 | 1.114 × 10⁻¹² | 6.55e-13 – 1.65e-12 | 1.276 × 10⁻⁷ | 0.723 | 71 / 4.7 |
| Configured 2.0 × 10⁻¹² | — | constant | 2.291 × 10⁻⁷ | 1.299 | 40 / 2.6 |

Checks: configured/F140 = 4.27, configured/F200 = 1.80; fixed 513 km on the same track (F140) 4.137 × 10⁻¹³, so the track's lower mean altitude raises the mean by 13.3 %; scale height 500–530 km 64.0 km; prop.yaml design density 6.45 × 10⁻¹³ (F10.7 ≈ 150) lies between the F140 and F200 cases. Linearity: 0.304 × 4.27 = 1.30.

### WE4.3 Wheel momentum to hold the nominal attitude (from zero, 10 s steps, trapezoid with ω × h)

| Source | S, 1 orbit | S, 3 orbits | W, 1 orbit | W, 3 orbits | Peak |τ| S / W (N m) |
|---|---|---|---|---|---|
| Gravity gradient | 0.0626 | 0.1878 | 0.0626 | 0.1878 | 1.17e-8 / 1.17e-8 |
| Gyroscopic −ω×Iω | 0.0001 | 0.0002 | 0.0001 | 0.0002 | 2.72e-9 |
| Aerodynamic | 0.0000 | 0.0000 | 1.3012 | 3.9014 | 3.31e-10 / 2.30e-7 |
| SRP | 0.3600 | 1.0787 | 0.0945 | 0.2828 | 9.89e-8 / 1.16e-7 |
| Residual dipole | 0.3471 | 1.0385 (peak 1.2107) | 0.2332 | 0.7122 (peak 1.1078) | 4.95e-7 / 5.19e-7 |
| Total |h| (mN m s) | 0.5827 | 1.7529 (peak 1.7907) | 1.3899 | 3.8860 | — |

Model S: simulator `_disturbance_torques` as coded (aero arm +X 0.03 m, SRP arm +Y 0.05 m, P 4.5e-6, simulator dipole). Model W: aero arm +Z 0.03 m, SRP arm +Z 0.05 m, P 1361/c, IGRF-14 field.

Derived: mean growth S 0.584 mN m s/orbit → 70 % of the Z envelope (41.9 mN m s) in 72 orbits (4.7 days) by linear extrapolation; W 1.295 mN m s/orbit.

Checks: W aero pitch after 3 orbits 3.9014 vs T × 3P 3.8958 (0.14 %); test torque 1e-7 N m over 3 orbits: body pitch 1.7000 (T × 3P 1.7008), body roll peak 0.1812 = 2T/n and 0.0079 at the end, inertial ECI-x 1.6999 (inertial accumulation 1.701). All totals within the H4 bound 3.67 mN m s/orbit.

### Altitude sweep (Fig 4.5, P4.1)

| Quantity | Value | Check |
|---|---|---|
| Aero = dipole torque crossing, F10.7 70 | about 316 km | Linear interpolation on a 25 km grid. |
| Aero = dipole torque crossing, F10.7 200 | about 405 km | Same. |

### Thrust misalignment (S4-DR-05)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Torque BOL / EOL | 1.650 / 0.700 mN m | 0.33 / 0.14 N × 5 mm [config prop.yaml] | prop.yaml comment 1.65 mN m. |
| Mass at start of disposal | 12.255 kg | 12.0 + 0.044 + 0.211 [config prop.yaml comment] | — |
| Impulse per 5.72 m s⁻¹ burn | 70.1 N s | m Δv | — |
| Angular impulse per burn | 350 mN m s | d m Δv | Independent of thrust profile (ΔH = d ∫F dt). |
| Y envelope / ratio | 73.4 mN m s / 4.78 | H4 | — |
| Time to saturate from zero, BOL / EOL | 44.5 / 104.8 s | | |
| Burn duration BOL / EOL | 212 / 501 s | | prop.yaml: 320–480 s at EOL thrust. |
| Rod torque as share of BOL misalignment torque | 4.8 % (79 µN m) | H5 | — |
| Max offset for one burn within 70 % of Y envelope | 0.73 mm | | |
| Max impulse per burn at 5 mm | 10.3 N s = 0.84 m s⁻¹; 41 burns for 34.3 m s⁻¹ | | |
| Dump of 51.4 mN m s | 65 to 122 min | scaled from aocs.yaml measured 1521–2857 s for 20 mN m s [ASSUMPTION: linear scaling] | — |
| Pre-biased wheels (−70 % to +70 %) | 20.5 N s = 1.68 m s⁻¹ per burn; 21 burns | | |
| P4.6 1 mm offset | 70.1 mN m s = 96 % of Y envelope | | |
| One wing failed: torque about Z at BOL | 9.47 mN m (former module); 23.0 µN m with the 0.80 mN iodine thruster | 0.33 N × 28.7 mm; 0.80 mN × 28.7 mm | — |

### Problems

| Problem | Value |
|---|---|
| P4.2 drag at drive 0° / 90°; one-wing yaw torque | 4.69e-5 / 1.05e-5 N; 5.03e-6 / −3.02e-7 N m |
| P4.3 residual dipole for 0.1 µN m | 2.02 mA m² |
| P4.7 cyclic amplitude of 0.553 µN m at 2n | 0.251 mN m s peak (0.501 peak to peak) |
| P4.8 IGRF-14 B₀ vs simulator | 29.71 µT; simulator +5.0 % |


## From `analysis/NUMBERS_ch05.md`

## S4 Chapter 5 — Number log (Attitude sensors)

Script: `analysis/ch05_sensors.py` (helpers in `analysis/ch05_env.py`), run 2026-12-01, Python 3, numpy 2.5.3, scipy 1.18.1; seeded `default_rng(505)`. Output: `analysis/out/ch05.txt`, `analysis/out/ch05.json`. Figures: `figures/scripts/fig_S4_05_{1..4}_*.py`.

Inputs are **[config]** (sim/configs/eosat1), **[datasheet]** (SOURCES.md key), **[calculated]** or **[ASSUMPTION]**.

### Orbit model check (`ch05_env.py`)

| Quantity | Value | Inputs | Independent check |
|---|---|---|---|
| β over a year | −31.17 to −20.75° (days 344 and 94) | circular orbit, TLE RAAN advanced at 0.9856°/day, low-precision Sun [config orbit.yaml] | O1 NUMBER_LOG −31.2 to −20.8° (sim/tools/power_budget.py, independent code) |
| Eclipse fraction, first orbit | 0.354 | cylindrical shadow | O1: 0.351–0.372 |
| \|B\| over a day | 24.7–49.5 µT | smo_common tilted dipole | dipole bounds B₀(R/r)³ and 2B₀(R/r)³ (H5) |

### WE5.3 Star-tracker blinding (text Worked Example 5.3, Table 5.2, Fig 5.2; Fig 5.3 shows the tracker error terms)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| ST1 blinded, 45°, β −20.8° | 22.7 % (21.5 min) | ST1 +Z [config geometry.yaml]; 45° [MDA-NST, E4] | closed form (1/π)acos(cos ε/cos β) = 22.7 % |
| ST1 blinded, 45°, β −31.2° | 19.0 % (18.0 min) | as above | closed form 19.0 % |
| ST1 / ST2 blinded, 15° | 0.0 % | 15° [config] | \|β\| > 15° so closed form gives 0 |
| ST1 min Sun angle | 20.8°, 31.2° | | equals \|β\| (geometry) |
| ST2 min Sun angle | 65.8°, 76.2° | ST2 (0, .707, .707) [config] | 45° + \|β\| |
| Earth angular radius | 67.8° | asin(R_E/r) | H7 |
| ST2 limb clearance | 67.2° | 180 − 45 − 67.8 | H7 |

### WE5.4 Gyro Allan deviation (Worked Example 5.4, Fig 5.4)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Configured ARW | 0.060 °/√h | 0.001 °/√s [config] | ×60 |
| Simulator effective ARW at 1 Hz | 0.0015 °/√s (1.50×) | ARW/√dt + noise_dps 0.0005 [config; aocs_basic._gyro_measurement] | read back from synthetic data 0.00150 |
| ARW read from synthetic configured record | 0.00100 °/√s (+0.1 %) | 400 000 s at 1 Hz | input value (check < 5 %) |
| GM Allan peak | 0.617 σ at 1.91 τ | analytic formula | synthetic data: 0.086 vs analytic 0.089 °/h near the peak |
| GM peak, configured | 0.062 °/h at 3434 s | σ 0.101 °/h, τ 1800 s [config] | |
| Equivalent B (peak/0.664) | 0.094 °/h | | E5 states 0.1 °/h |
| ARW term at the GM peak | 0.061 °/h | 0.001/√3434 | |
| Datasheet floor | 0.531 °/h | 0.664 × 0.8 °/h [EPSON-G370] | synthetic 5-term flicker 0.548 °/h (+3.2 %) |
| ARW meets floor (datasheet) | 46 s | (N/0.664B)² | |
| B ratio datasheet/configured | 8.5 | | E5 "about 8×" |
| Allan dev. at 1000 s, datasheet / configured | 0.543 / 0.124 °/h | | |
| Allan dev. at 10 000 s | 0.532 / 0.063 °/h | | |
| RRW equivalent of configured GM | 9.333 × 10⁻⁷ °/s/√s | σ√(2/τ) | dimensional |

### WE5.2 Coarse sun sensor (Worked Example 5.2, Fig 5.1)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Median / RMS / 95 % / 99.73 % error | 1.57 / 1.93 / 3.38 / 4.96° | 0.02 head noise clipped at 0 [config aocs_basic._tick_css]; 200 000 directions | analytic per-axis √2·0.02 = 1.62° ignoring clipping |
| Per-axis RMS | 1.36° | RMS/√2 | filter assumes 2° |
| Sun on face normal / cube diagonal | 1.35 / 1.91° RMS | | |
| Dark-head mean reading | 0.0080 | 0.02/√(2π) | half-normal mean |
| Sky with < 2 heads lit (3σ) | 0.69 % | | |
| Sky with 3 heads lit | 82.7 % | | |

### WE5.1 Magnetometer calibration (Worked Example 5.1, Table 5.1)

Injected bias (300, −200, 150) nT **[ASSUMPTION]**; noise 50 nT [config AOCSState.mag_noise]; 10 s sampling.

| Arc | Estimate (nT) | 1σ (nT) | Max error/σ |
|---|---|---|---|
| 1 orbit nadir | 301, −236, 148 | 4, 65, 3 | 0.89 |
| 1 day nadir | 300, −206, 151 | 1, 4, 1 | 1.59 |
| 1 orbit tumble 1 °/s | 300, −200, 148 | 4, 4, 4 | 0.49 |
| Body-field RMS (nadir orbit) X/Y/Z | 17 523 / 1 103 / 34 851 nT | | explains Y observability |

Check: all estimates within 3σ of the injected bias (covariance honest).

### Other numbers in the text

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Residual dipole field at 0.3 m, axial | 83 nT | 0.0112 A m² [config] | 2×10⁻⁷ m/r³ |
| Rod field at 0.3 m, axial | 11.9 µT | 1.6 A m² [config] | same formula |
| Albedo/direct, subsolar | 0.257 (14.4°) | albedo 0.30 [ASSUMPTION], F = (R/r)² = 0.857 | |
| Albedo/direct, terminator (P5.5) | 0.064 (3.7°) | lit share 0.25 [ASSUMPTION] | |
| Tempco shift, 30 K | 0.216 °/h; 3.5× GM peak; 0.41× datasheet floor | 2×10⁻⁶ °/s/K [config] | |
| Tumble / gyro range | 3.5 % | 14 / 400 °/s [config] | |
| Nadir error for 10 m | 0.30″ | 10/6891 km | |
| Along-track per ms | 7.61 m | v = 7605 m/s (H1) | |
| Field direction for 10 km | ≤ 0.125° | 1.5 δr/r | dipole gradient bound |
| P5.1 conversions | 60″, 34.6″, 42.4″ | 0.05°/3, /√3, /√2 | |
| P5.2 boom | 0.342 m axial, 0.271 m equatorial | 0.01 A m², 50 nT | |
| P5.3 13:30 LTAN β | +17.5 to +28.7°; ST1 23.4 % / 20.2 %; ST2 29.8 % (min Sun 16.3°) | RAAN +52.5° | closed form for ST1; orbit model for ST2 |
| P5.7 field-direction noise | 0.058–0.116°; RSS 1.37° with 1.36° CSS | 50 nT / 49.5–24.7 µT | |


## From `analysis/NUMBERS_ch06.md`

## S4 Chapter 6 — Number log (Reaction wheels and magnetorquers)

Script: `analysis/ch06_actuators.py` (helpers `ch05_env.py`, `ch06_simrun.py`), run 2026-12-01; LP by scipy `linprog` (HiGHS); random directions `default_rng(606)`; simulator runs seeded (`random.Random(63)` slew, `(64)` bearing). Output `analysis/out/ch06.txt`, `.json`. Figures `fig_S4_06_{1..5}_*.py`. Simulator runs use `AOCSBasicModel` configured from `aocs.yaml` with the ECI orbit of `ch05_env.py` (4 April); they are model runs of the program under test.

### WE6.1 envelopes (Table 6.1, Fig 6.3; Fig 6.1 wheel model, Fig 6.2 friction)

Inputs [config aocs.yaml reaction_wheels]: I_w 5.2e-5 kg m², 5500 rpm, 2 mN m, pyramid az 45/135/225/315°, el 30°; bias ±1200 rpm; trigger = most-loaded wheel at 70 % (aocs_basic._h_env_frac).

| Quantity | Value | Check |
|---|---|---|
| h per wheel / bias | 29.95 / 6.53 mN m s | datasheet anchor 30 |
| Envelope X, Y / Z | 73.4 / 59.9 mN m s | closed forms 4h cos e cos45, 4h sin e (identical) |
| Torque envelope X, Y / Z | 4.90 / 4.00 mN m | same closed forms with 2 mN m |
| Worst direction (inscribed) | 46.4 mN m s near (0.62, 0.01, 0.78) | 4000-direction LP search; max found 73.0 (≤ 73.4) |
| Trigger, no bias X, Y / Z | 51.4 / 41.9 mN m s | Z: 0.7 × 59.9 = 41.9 (pinv shares equally along Z) |
| Trigger, with bias X, Y / Z / worst | 35.3 / 28.9 / 18.9 mN m s | Z: 2(0.7h − h_b) = 28.9 |
| Orbits to trigger at 3.67 mN m s/orbit: Z / worst | 7.9 / 5.1 | H4 gives 11.4 for 0.7 × 59.9 |
| Orbits to trigger, aero only (1.30), worst | 14.5 | |
| Null vector check ‖A n‖ | 1.2e-16 | analytic null vector (1,−1,1,−1)/2 |
| Singular values (4 wheels), condition | 1.225, 1.225, 1.000; 1.225 | √(2cos²e), √(4sin²e) |
| P6.1 el 20°: X / Z / worst | 79.6 / 41.0 / 36.4 | closed forms |
| P6.1 el 45°: X / Z / worst | 59.9 / 84.7 / 42.4 | |
| Elevation with X = Z | 35.3° | tan e = cos 45° |

### Three of four (§6.2.4, Table 6.2)

| Quantity | Value | Check |
|---|---|---|
| Condition number, each subset | 2.175 | aocs.yaml note R3 states 2.175 |
| Singular values | 1.225, 1.088, 0.563 | |
| Envelope X, Y, Z / worst | 36.7, 36.7, 29.9 / 23.2 mN m s | half of 4-wheel along axes |
| Torque X, Y, Z | 2.45, 2.45, 2.00 mN m | |

### WE6.3 slew (model run)

| Quantity | Value | Check |
|---|---|---|
| Slew momentum | 1.31 mN m s | 0.150 kg m² × 0.5 °/s [config inertia] |
| Acceleration time at full torque | 0.27 s | 1.31/4.90 |
| Kp, Kd about Y (SLEW) | 1.080e-3 N m/rad, 1.620e-2 N m s/rad | 2Iωn², 2ζIωn with ωn 0.060, ζ 0.90 [config] |
| Completed (mode back to NOMINAL) | 59 s | kinematic 30/0.5 = 60 s |
| Error at completion | 0.094° | test requires < 0.5° |
| Peak wheel torque | 0.064 mN m (3.2 % of limit) | |
| Peak single-wheel Δh | 0.59 mN m s | < 1.31 (shared by four wheels) |
| Peak body rate | 0.590 °/s | 0.5 + orbit rate 0.063 + overshoot |

### WE6.4 bearing (model run, Fig 6.5)

| Quantity | Value | Check |
|---|---|---|
| RW1 current before / after | 0.083 / 0.228 A | current model 0.3 × d adds 0.15 A |
| RW1 temp start / end of orbit; RW2 end | 27.7 / 44.0 °C; 26.2 °C | |
| RW1 speed change | −268 rpm | |
| Attitude error before / peak / settled | 0.023 / 2.022 / 1.748° | analytic PD offset K_p⁻¹τ = 1.78° (axes 0.63, 0.71, 1.51°), 2 % agreement |
| Excess friction | 1.00e-5 N m (9× disturbance sum) | 10 × 0.5 × 2e-6 |

### WE6.2 rods (Table 6.3, Fig 6.4)

Inputs: 1.6 A m² [config]; tilted dipole; nadir; 4 April orbit.

| Quantity | Value | Check |
|---|---|---|
| One rod ⊥ B | 39.6–79.1 µN m | H5: 39.6–79.2 (1.6 × 24.7–49.5 µT) |
| About X: min / mean / B within 20° | 1.6 / 51.9 µN m / 11.3 % | |
| About Y | 39.6 / 75.5 µN m / 0.0 % | field near orbit plane |
| About Z | 1.1 / 26.9 µN m / 39.7 % | inclination > 70° above 53.9° magnetic latitude (tan I = 2 tan λ) |
| Mean / disturbance sum | 24.0 (Z) – 67.4 (Y) | |
| Rod field at 0.3 m | 11.9 µT (0.24–0.48 of Earth field) | |

### Friction, thruster and problems

| Quantity | Value | Inputs / check |
|---|---|---|
| Friction 200 / 1200 / 4000 / 5500 rpm | 2.21 / 3.26 / 6.19 / 7.76 µN m | c + vω [config] |
| Friction power same speeds | 0.046 / 0.409 / 2.592 / 4.469 mW | τω |
| Coulomb = viscous | 1910 rpm | c/v |
| Impulse per disposal burn | 70.1 N s | 12.255 kg (mass at start of disposal, as Chapter 4) × 5.72 m/s [config prop.yaml]; review 2026-12-03 replaced 12.40 kg (70.9 N s) |
| Thrust torque per mm, BOL / EOL | 330 / 140 µN m | 0.33 / 0.14 N [config] |
| Max offset: full Y env. / full Z env. / trigger Z / trigger Y | 1.05 / 0.85 / 0.41 / 0.50 mm | H/J; torque about Y in the simulator, so the Y values govern (review 2026-12-03) |
| Best rod torque / EOL thrust torque at 1 mm | 0.57 | |
| P6.3 spin-up | 3.27 s; axis inertia 0.1390 kg m²; 2.69 °/s | aᵀIa |
| P6.5 rod dipole | 0.235 A m² | 0.02/(30 µT × P/2) |
| P6.6 jitter (U_s = 1e-7 kg m **[ASSUMPTION]**) | 20 Hz; 1.579e-3 N; 1.579e-4 N m; 0.0138″; 8.33e-9 m | rigid body |
| P6.7 seizure at 5000 rpm | 27.23 mN m s; 11.22 °/s; 27.23 on one wheel | |
| P6.8 RWp015/050/100 [MDA-RW] | Z env. 30.0/100.0/200.0; orbits 5.7/19.1/38.1; 0.52/0.96/1.32 kg | configured 0.74 kg (185 g anchor) |


## From `analysis/NUMBERS_ch07.md`

## S4 Chapter 7 — Number log (Attitude from vector observations)

Script: `analysis/ch07_vector_methods.py` (helpers `ch05_env.py`), run 2026-12-01; seeded `default_rng(707)`. Output `analysis/out/ch07.txt`, `.json`. Figures `fig_S4_07_{1,2,3}_*.py`.

### Solver checks

| Quantity | Value | Check |
|---|---|---|
| Noise-free ‖C − C_true‖_F: TRIAD / q-method / QUEST / SVD | 4.4e-16 / 2.7e-15 / 1.5e-16 / 4.7e-16 | machine precision; four independent solvers agree |
| P7.2 hand case: tr B, λmax, q | 0.3333, 1.0000, (0, 0, 0.7071, 0.7071) | λmax = Σw for noise-free data |

### TRIAD covariance (Table 7.1, Fig 7.1)

σ1 = σ2 = 2° **[ASSUMPTION for the illustration]**; 20 000 Monte Carlo draws.

| Separation | RSS formula / MC | About b1 formula / MC |
|---|---|---|
| 90° | 3.46 / 3.45° | 2.00 / 2.00° |
| 30° | 6.00 / 5.94° | 5.29 / 5.23° |
| 10° | 16.41 / 16.38° | 16.17 / 16.14° |

Check: formula against Monte Carlo within 1 %; limiting case θ = 90° gives diag(σ2², σ1², σ1²).

| Quantity | Value | Inputs |
|---|---|---|
| TRIAD field first / Sun first, 60° | 2.31 / 3.06° | σ_B 0.1°, σ_s 2° |
| Optimal (Fisher) same case | 2.31° | P = (Σ(I − bbᵀ)/σ²)⁻¹ |
| TRIAD / optimal, 2° each at 30° | 6.00 / 5.83° | |
| Gate angle | 9.8° (asin 0.17) | aocs_basic._tick_estimator |

### WE7.1 / WE7.2 coarse path (Tables 7.2, Fig 7.2)

Inputs: CSS model (0.02 head noise), 50 nT magnetometer noise [config], tilted dipole as truth and reference, sun_frame_dcm attitude, 4 April.

| Quantity | Value | Check |
|---|---|---|
| TRIAD (field first) RMS / 95 % | 1.48 / 3.17° | CSS per-axis 1.36° / sin(60–90°) ≈ 1.4–1.6° |
| TRIAD (Sun first) | 1.78 / 3.49° | |
| q-method weighted | 1.48 / 3.17° | equals field-first TRIAD when σ_B ≪ σ_s |
| Sunlit fraction of orbit | 63.3 % | O1 eclipse 0.351–0.372 |
| Gate rejections (orbit, both day cases) | 0.0 %, 0.00 %, 0.00 % | |
| Sun–field angle, orbit | 21.7–161.4° | |
| Min angle over a day, 4 Apr / 10 Dec | 19.1 / 29.9° | |
| Eclipse fraction of day, 4 Apr / 10 Dec | 36.6 / 35.9 % | O1 range |
| 2L* mean / 95 % | 0.25 / 1.06 | predicted (1.35/√2/2)² = 0.23 for Sun on the +X face normal |
| LTAN 06:00: min angle, rejections | 59.9°, 0.00 % (sunlit 79.9 %) | |
| LTAN 12:00: min angle, rejections | 0.3°, 4.44 % of sunlit (sunlit 62.5 %) | |
| Skew error, 100 ms at 0.5 °/s | 0.050° | ωΔt |

### WE7.3 dual tracker (Table 7.3, 7.4, Fig 7.3)

NEA 6″/40″ [config]; ST1 +Z, ST2 (0, .707, .707) [config].

| Quantity | Value | Check |
|---|---|---|
| ST1 σ (X, Y, Z) | 6.00, 6.00, 40.00″ | |
| ST2 σ | 6.00, 28.60, 28.60″ | √((40²+6²)/2) |
| Fused σ | 4.24, 5.82, 9.79″; worst 10.42″; RSS 12.15″ | X = 6/√2 = 4.24″ exactly |
| Fused Monte Carlo | 4.28, 5.84, 9.78″; RSS within 0.2 % | 20 000 draws |
| Equal-weight average (MARKLEY-2007) | 4.28, 14.74, 24.62″; RSS 29.01″ | |
| Non-averaging floor per axis | 15.3″ | √(3²+15²) |
| Relative alignment per fix pair, worst axis | 52.4″ | P1 + P2 |
| Pairs for 1″ | 2742 | 52.4² |
| Cant limits | 24.2° (Sun, 45° excl., \|β\| 20.75°), 87.2° (25° Earth excl.) | |
| Worst-axis σ at cant 24/45/60/87/90° | 16.67 / 10.42 / 8.21 / 6.09 / 5.93″ | |


## From `analysis/NUMBERS_ch08.md`

## S4 Chapter 8 — Number log (MEKF)

Script: `analysis/ch08_mekf.py --runs 50` (imports `smo_simulator.models.aocs_estimator.MEKF6` read-only; full-model runs via `ch06_simrun.py`), run 2026-12-01, about 6 min. Monte Carlo seeds 800–803, vector tests 85 and `random.Random(5)`, full NOMINAL run `Random(81)`. Output `analysis/out/ch08.txt`, `.json`. Figures `fig_S4_08_{1..5}_*.py`.

Inputs [config aocs.yaml]: ARW 0.001 °/√s (σ_v 1.745e-5 rad s^-1/2), bias σ 2.8e-5 °/s, τ 1800 s (σ_u 1.629e-8 rad s^-1 s^-1/2), NEA 6″/40″, LF 3″, misalignment 15″ (R floor 15.30″); 1 Hz; n = 1 (NOMINAL), 4 (FINE).

### WE8.1 steady state (Table 8.1)

| Quantity | NOMINAL | FINE | Check |
|---|---|---|---|
| Per-fix σ cross / roll | 16.43 / 42.83″ | 15.59 / 25.18″ | √(NEA²/n + 15.30²) |
| Continuous closed form cross / roll | 7.71 / 12.48″ | 7.51 / 9.55″ | lies between DARE prior and posterior |
| DARE posterior cross / roll | 7.29 / 12.19″ | 7.08 / 9.20″ | scipy solve_discrete_are |
| DARE prior cross | 8.13″ | 7.95″ | equals MEKF6 after propagate |
| MEKF6 iterated σ (X, Y, Z) | 8.13, 8.13, 12.72″ | 7.95, 7.95, 9.89″ | |
| Knowledge 3σ (3√tr P) | 0.0143° | 0.0125° | DARE and MEKF6 identical; manual "~0.015°" |
| Bias knowledge | 0.0831 °/h | 0.0831 °/h | |
| Q cross term / ARW term | 4.4e-7 | | q_b h / 2σ_v² |
| Φ second/first order (P8.1) | 5.52e-4 | | ωh/2 |

Full AOCS model, NOMINAL, one orbit after 1500 s:

| Quantity | Value | Check |
|---|---|---|
| Reported knowledge 3σ (median) | 0.0143° | equals MEKF6 iterated |
| Actual error RMS / 99.73 % | 0.0090° / 0.0171° | budget 0.05° |
| Per-axis mean error | −15.8, 17.4, −7.3″ | misalignment vector 15(1, −0.7, 0.4)″, norm 19.3″ |
| Per-axis std | 9.6, 10.0, 16.0″ | |
| Axis samples outside 3σ | 15.0 % | 0.27 % if consistent |
| Knowledge with consider floor | 0.0263° | 3√(tr P + 3 × 15.30″²) |

### WE8.2 NEES (Table 8.2, Fig 8.2; Fig 8.3 full-model error bounds)

| Case | Mean NEES (50 runs) | Band 2.36–3.72 |
|---|---|---|
| A matched | 2.99 | in |
| B as coded | 10.45 | out |
| C no gyro floor | 9.00 | out |
| D floor only | 4.49 | out |

Check: single-axis fixed-gain propagation with truth ARW 1.5× gives true/reported variance 1.44 (→ NEES ≈ 4.3, against D's 4.49). Band from χ²(150)/50.

### WE8.3 gate

| Quantity | Value | Check |
|---|---|---|
| d² for the test's 45.8° fix | 7.67e7 | test fix sin(0.4)/cos(0.4) → 2 × 0.4 rad = 45.8° |
| d² for 0.01° / 0.02° | 3.86 / 15.4 | quadratic scaling (×4) |
| False rejection at 27 | 5.89e-6 (≈ once per 1.97 days at 1 Hz) | χ²₃ survival |
| 1 % threshold / error reaching it | 11.34 / 61.8″ | |
| Error reaching 27 | 95.3″ | |

### WE8.4 outage (Table 8.3, Fig 8.4)

| Quantity | Value | Check |
|---|---|---|
| 60 s / 300 s | 0.0435° / 0.0982° (6.9×) | sim test requires > 3× in 300 s |
| Time to exceed 0.05°: configured / datasheet | 81 s / 75 s | |
| 21.5 min: configured / datasheet | 0.236° / 0.805° | |
| 35.2 min: configured / ARW×1.5 / datasheet | 0.321° / 0.418° / 1.374° | datasheet bias 0.8 °/h as GM σ, τ 1800 s **[ASSUMPTION]** |
| Closed form (GM, exact moments) | 0.0647° per axis; 0.337° 3σ | 5 % above MEKF6 |
| Terms at 35.2 min: ARW / bias wander / initial bias | 0.0460 / 0.0523 / 0.0487° | |
| Random-walk bound | 0.0851° per axis; 0.442° | upper bound |

### WE8.5 vector update (Table 8.4, Fig 8.5)

| Test | As coded | Corrected | Check |
|---|---|---|---|
| (a) 1° about X, vector Z | correction (0, 1.000, 0)°; residual 1.414° | (1.000, 0, 0)°; 0.000° | algebra: [b×]ᵀ[b×]² = [b×]; residual √2 |
| (b) static, 600 s, from 4.4° | 137.286°; 1107 rejections | 0.022°; 0 | |
| (c) COARSE_SUN orbit: sunlit RMS | 1.90° | 1.90° | TRIAD snaps rescue sunlit arc |
| (c) eclipse RMS / max / rejections | 37.14° / 57.9° / 1281 | 1.05° / 13.4° / 0 | |

### Other

| Quantity | Value | Inputs |
|---|---|---|
| P8.5 time tag 50 ms | 11.4″ | 0.0632 °/s nadir rate |
| P8.3 datasheet eclipse coast | 1.374° | as WE8.4 |


## From `analysis/NUMBERS_ch09.md`

## S4 Chapter 9 — Number log

Configuration frozen as in NUMBERS.md (sim/configs/eosat1 on 2026-12-01). Scripts run 2026-12-01 with Python 3.11.2, numpy 2.5.3, scipy 1.18.1, matplotlib 3.x, PyYAML 6.0.3. Simulator runs use `analysis/sim_harness.py` (AOCSBasicModel configured from aocs.yaml; circular 513 km, 97.39° orbit; Earth rotation; cylindrical shadow; fixed seeds). Inputs: **[config]**, **[calculated]**, **[ASSUMPTION]**.

| Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| Orbit radius, orbit rate, period | 6891.1; 1.1037 × 10⁻³; 5669 | km; rad s⁻¹; s | ch09_bdot.py | R_E + 513 km [config]; TLE 15.24 rev/day [config] | Equals NUMBERS.md H1 |
| Field magnitude along orbit (tilted dipole) | 24.7–49.5, mean 38.1, rms 39.0 | µT | ch09_bdot.py | B₀ 3.12 × 10⁻⁵ T, pole 9.41°/−72.7° (smo_common.attitude) | Limits equal B₀(R_E/r)³ and twice that (H3) |
| B-dot power example: m, τ, ω·τ | (−0.75, 1.5, −0.5); (−4.50, −3.25, −3.00) × 10⁻⁵; −6.125 × 10⁻⁶ | A m²; N m; W | ch09_10_11_problems.py | ω (0.10, 0.05, 0) rad/s, B (20, 0, −30) µT, k 5 × 10⁵ | Equals −kB²|ω⊥|² exactly (second formula) |
| Rod saturation boundary, k = 5 × 10⁵ | 6.11 | ° s⁻¹ | ch09_bdot.py | m_max 1.6 A m², B 30 µT [config] | Equals H6 |
| Closed form stowed: t_sat, τ, t_lin, total | 775; 601; 1504; 2279 (0.40 orbit) | s | ch09_bdot.py | I_max 0.180, η 2/3, ω₀ 14 °/s [config comment, ASSUMPTION equal split], exit 0.5 °/s | Equals H6 |
| Closed form deployed (E1) | t_sat 1833, τ 1420, t_lin 3555, total 5389 | s | ch09_bdot.py | I_max 0.426 [EXTENSION E1] | Scales with I_max (0.426/0.180 = 2.37 ≈ 5389/2279) |
| Closed form one rod failed (η = 1/3) | 4558 | s | ch09_bdot.py | as stowed | Limiting case η→2/3 returns 2279 s |
| Independent RK4, ideal B-dot: stowed / deployed / X rod failed / Z rod failed | 4086 (0.72 orbit) / 3780 / 4240 / 3746 | s | ch09_bdot.py | RK4 h 0.5 s, tilted dipole with Earth rotation, no disturbances | Simulator ensemble 2570–3897 s (stowed); config sweep 4322 s |
| Mean rod dipole, stowed / deployed | 0.44 / 0.80 | A m² | ch09_bdot.py | as above | Below 1.6 A m² limit |
| Largest positive ω·τ in the ideal discrete run | 4.78 × 10⁻¹⁰ | W | ch09_bdot.py | as above | Positive only through the orbital Ḃ term; zero for Ḃ = −ω×B |
| RK4 with simulator sensor pipeline | 4011 (0.71 orbit) | s | ch09_bdot.py | 50 nT noise, 1 s mag sampling, 0.5 s control, IIR 0.7/0.3 | Within 2 % of the ideal run |
| Ideal single-IC sweep k = 2e5, 5e5, 1.5e6, 4e6 | 3532, 4086, 3498, 8810 | s | ch09_bdot.py | as above | Sensor-pipeline sweep 4011, 3381.5, 8654.5 s |
| Ensemble (8 ICs) mean (range) for k = 1e5, 2e5, 5e5, 1e6, 1.5e6, 2.5e6, 4e6 | 6775 (4274–8468), 3619 (2884–4483), 3113 (1910–4550), 1916 (764–2898), 2219 (707–3677), 3855 (671–5558), 5637 (661–8189) | s | ch09_bdot_gain.py | numpy seed 2026; cap 4 orbits | Shape matches simulator sweep |
| Planar optimum k* = 2ω_B I/B² (I_max, I_min) | 5.22 × 10⁵; 1.74 × 10⁵ | A m² (T/s)⁻¹ | ch09_bdot_gain.py | ω_B = 2n, B_rms 39.0 µT | Dimensional check: s⁻¹ kg m² T⁻² = A m² s T⁻¹ |
| Simulator detumble, 6 runs: k 5e5 / 1.5e6 / 4e6 | mean 3232 (2570–3897) / 2586 (1406–3669) / 6205 (2036–10243), 5 of 6 exited in 4 orbits | s | ch09_sim_bdot_sweep.py | seeds 1–3, phases 0° and 90° | Independent ensemble (above) |
| Filtered B-dot noise; raw 1 s difference; integral time scale | 3.0 × 10⁻⁸ (2.998e-8); 7.07 × 10⁻⁸; 0.01 | T s⁻¹; T s⁻¹; s | ch09_bdot.py | 50 nT, simulator pipeline | Raw value √2 × 50 nT / 1 s analytic |
| Rate at which ωB equals the filtered noise | 0.057 | ° s⁻¹ | ch09_bdot.py | B 30 µT | — |
| Noise dipole at k = 4 × 10⁶ | 0.12 | A m² | ch09_bdot.py | k σ | — |
| Rate floor from noise (k up to 4 × 10⁶) | < 0.001 | ° s⁻¹ | ch09_bdot.py | diffusion–damping balance with the integral time scale | Noise-free and noisy sweeps give the same high-gain penalty |
| IIR time constant; lag at 14 °/s (cos); rate at 90° lag | 1.17; 22.9 (0.921); 70.1 | s; deg; ° s⁻¹ | ch09_bdot.py | Δt 1 s, α 0.3 | brentq root of the lag expression |
| Rod saturation boundary, k = 1 × 10⁶ | 3.06 | ° s⁻¹ | ch09_10_11_problems.py | 30 µT | Half the 5e5 value |
| Rods-only COARSE_SUN (4 seeds): first < 15°; sunlit mean; 95th pct; max; reacquisition after eclipse; peak rate | 476–677 s; 6.5–8.3°; 20.6–27.4°; 31.9–38.7°; 322–795 s; 0.60–0.71 ° s⁻¹ | — | ch09_sim_coarse_sun_mag.py | coarse_sun_mag gains [config]; start 0.3 °/s random axis, random attitude [ASSUMPTION]; β −20.8° | aocs.yaml sweep: 8 min, 0–7°, ~10 min, 0.50 °/s |
| Array loss at 7° and 27° | < 1 %; 11 % | — | arithmetic (1 − cos) | — | — |
| Inertial field-direction sweep rate: mean (× n), min, max | 2.223 × 10⁻³ (2.01 n); 1.66 × 10⁻³; 3.33 × 10⁻³ | rad s⁻¹ | ch09_desat_gain.py | tilted dipole, Earth rotation | 2n = 2.207 × 10⁻³ |
| Planar optimum dump gain 4n; e-fold | 4.41 × 10⁻³; 453 | s⁻¹; s | ch09_desat_gain.py | ω_B = 2n | Same with measured ω_B (4.45e-3, 450 s) |
| Planar, configured k = 0.002: rate; 20→5; 20→1; k/2n | 1.00 × 10⁻³ s⁻¹; 1386 s; 2996 s; 0.91 | — | ch09_desat_gain.py | k [config] | H5 (0.91) |
| Instantaneous dump bound (single rod, 30 µT); absolute floor (2.77 A m², 49.5 µT) | 417; 146 | s | ch09_desat_gain.py; ch09_10_11_problems.py | 20 mN m s | H5 |
| 3-D model dump times (mean of 12): see Table 9.2 | e.g. k 0.002: 1163 to 5, max 1598, 2531 to 1; k 0.0044: 1000, max 1739, 1730 | s | ch09_desat_gain.py | body held at start nadir attitude, uniform rod scaling | Planar model; simulator |
| 3-D model at k = 0.03 / 0.1 / 1.0: cases reaching 5 mN m s | 12 / 8 / 6 of 12 | — | ch09_desat_gain.py (n5) | — | Bang-bang identical to k = 1.0 |
| Bang-bang (3-D): reached 5 mN m s | 6 of 12 (188–298 s), others not in 3 orbits | — | ch09_desat_gain.py | — | Locking analysis |
| Simulator dumps (19.84 mN m s on +Z): A configured exit; B run on; C k 0.0044; D k 1.0; E bang-bang | A exit 991 s at 7.53 mN m s; B t5 1684 s, exit 2631 s at 1.25; C t5 1171, t1 1586, exit 1649 at 0.80; D 8.92 at 3600 s timeout; E 8.94 at timeout | — | ch09_sim_dump.py | NOMINAL settled 1200 s, seed 4, β −20.8° | 3-D model range; aocs.yaml 1521/2857 s at 450 km |
| Mean largest rod duty A/B/C/D/E | 0.33 / 0.18 / 0.41 / 0.46 / 1.00 | — | ch09_sim_dump.py | — | — |
| Hold error during DESAT; nadir error on return A/B/C | ≤ 0.63°; 62.4° / 166.6° / 104.4° | deg | ch09_sim_dump.py | — | n × t: 0.0632 °/s × 991 s = 62.6° |
| Worst-case dumps per day; hours covered by one dump | 1.34; 18.0 | — | ch09_10_11_problems.py | 11.4 orbits to 70 % (H4), 15.24 rev/day | — |
| INERTIAL vs nadir momentum ratio (simulator test) | 1.26 | — | quoted from test_aocs_dynamics.py comment | — | — |

### Added by the review (2026-12-03)

| Quantity | Value | Script | Check |
|---|---|---|---|
| Orbits to the per-wheel trigger (18.9 mN m s), worst case 3.67 mN m s per orbit | 5.15 orbits; 2.96 dumps per day; one daily dump covers 8.1 h | `analysis/review_independent_checks.py` (reads `out/ch06.json`) | 18.9/3.67 = 5.15; 15.24/5.15 = 2.96. Agrees with Chapter 6's 5.1 orbits (S4-DR-09). |
| Same, drag term only 1.30 mN m s per orbit | 14.53 orbits; 1.05 dumps per day | same | Agrees with Chapter 6's 14.5 orbits. |
| B-dot saturated phase with η = π/4 (exact mean of sin) instead of 2/3 | 657 s (book's 2/3: 774–775 s) | `analysis/review_independent_checks.py` | 775 × (2/3)/(π/4) = 658. Text of §9.1.3 explains the choice. |


## From `analysis/NUMBERS_ch10.md`

## S4 Chapter 10 — Number log

Scripts run 2026-12-01 (environment as NUMBERS_ch09.md). Simulator runs: `ch10_sim_loop.py` (seed 5, β −20.8°, start phase −60°, NOMINAL settled 1200 s with ST1).

| Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| NOMINAL gains X/Y/Z (configured formula) | Kp 5.76e-4, 4.80e-4, 1.92e-4; Kd 1.01e-2, 8.40e-3, 3.36e-3 | N m rad⁻¹; N m s rad⁻¹ | ch10_loop_design.py | ω_n 0.040, ζ 0.70 [config]; stowed inertia [config] | Same formula as _pd_torque |
| FINE gains X/Y/Z | Kp 2.30e-3, 1.92e-3, 7.68e-4; Kd 2.16e-2, 1.80e-2, 7.20e-3 | as above | ch10_loop_design.py | 0.080, 0.75 | — |
| SLEW, DESAT gains | see script output | — | ch10_loop_design.py | — | — |
| Effective loop (error = 2 q_v): ω_eff, ζ_eff per mode | NOMINAL 0.0566, 0.495; FINE 0.1131, 0.530; SLEW 0.0849, 0.636; DESAT 0.0283, 0.495 | rad s⁻¹; — | ch10_loop_design.py | √2 ω_n, ζ/√2 | Simulator kick test (below) |
| Effective frequency NOMINAL / FINE | 9.00 / 18.01 | mHz | ch10_loop_design.py | — | — |
| Overshoot intended / actual | NOMINAL 4.6/16.7 %; FINE 2.8/14.0 %; SLEW 0.2/7.5 %; DESAT 4.6/16.7 % | — | ch10_loop_design.py | exp(−πζ/√(1−ζ²)) | — |
| 2 % settling | 143, 67, 74, 286 | s | ch10_loop_design.py | 4/(ζω_n) | Unchanged by the factor (ζ_eff ω_eff = ζ ω_n) |
| Crossover; PM no delay / 0.75 s; delay margin | NOMINAL 0.0716, 51.4/48.3°, 11.8 s; FINE 0.1479, 54.2/47.9°, 5.6 s; SLEW 0.1229, 61.5/56.2°, 8.0 s; DESAT 0.0358, 51.4/49.9°, 24.3 s | — | ch10_loop_design.py | T_d 0.75 s [calculated: 1 s hold/2 + 0.5 s step/2] | PM₀ = arctan(K_d ω_c/K_p) increases with ζ; phase loss ω_c T_d (FINE 6.4°) |
| Simulator rate kick 0.05 °/s about Y: peaks; ratio; ζ; ω_n | 0.4575° at 20 s, −0.0727° at 82 s; 0.159; 0.505; 0.0587 rad s⁻¹ | — | ch10_sim_loop.py | NOMINAL | Effective loop 0.495, 0.0566 (2 %, 4 %) |
| Disturbance offset θ = T/Kp about Y, NOMINAL (RSS / aero) | 0.0773 / 0.0273 | deg | ch10_loop_design.py | T 6.48e-7, 2.29e-7 N m (H3) | — |
| FINE offset (RSS / aero) | 0.0193 / 0.0068 | deg | ch10_loop_design.py | — | — |
| Simulator NOMINAL with FF: mean X/Y/Z; mean total; max | −0.0287/−0.0411/−0.0501; 0.0714; 0.0874 | deg | ch10_sim_loop.py | 600 s | Offset size above + misalignment |
| Lag without rate FF, ζn/ω_n: NOMINAL / FINE / SLEW / DESAT | 1.107 / 0.593 / 0.949 / 2.213 | deg | ch10_loop_design.py | n 1.1037e-3 | Simulator NOMINAL 1.152° (+4 %) |
| Error saturation ω_cap ζ/ω_n: NOMINAL/FINE/SLEW/DESAT | 8.75 / 4.69 / 7.50 / 17.50 | deg | ch10_loop_design.py | ω_cap 0.5 °/s [config default slew_rate_dps] | — |
| 120° acquisition, linear model: unsaturated peak rate, time to 0.1°; saturated peak, time to 0.1° | 3.73 °/s, 42 s; 0.500 °/s, 261 s | — | ch10_loop_design.py | NOMINAL, Y axis | 120/0.5 = 240 s |
| Torque at saturated error (Y, NOMINAL) | 73.3 | µN m | ch10_loop_design.py | — | ≪ 2 mN m |
| Simulator 120° acquisition: peak relative rate; < 1°; < 0.1° | 0.501 °/s; 259 s; 328 s | — | ch10_sim_loop.py | — | Linear model |
| 30° bang-bang slew in 120 s: α; torque Y; peak rate; momentum | 1.45e-4 rad s⁻²; 21.8 µN m; 0.500 °/s; 1.309 mN m s | — | ch10_loop_design.py | — | 4φ/T² |
| Simulator 30° slew at 0.5 °/s: completion; peak |ω|; peak wheel torque | 60 s; 0.590 °/s; 63.1 µN m | — | ch10_sim_loop.py | — | test_slew_30deg (< 300 s) |
| Gyroscopic term for 20 mN m s at orbit rate | 22.1 | µN m | ch09_10_11_problems.py | — | 34× the 0.648 µN m RSS |
| Wing separation 1 Hz / closed loop: NOMINAL, FINE | 111×, 56× | — | ch10_loop_design.py | S1 E-07 ≥ 1 Hz | — |
| FINE integral corner ω_n/8 | 0.0100 | rad s⁻¹ | ch10_loop_design.py | — | time constant 100 s |
| Estimate noise; pointing jitter through the FINE loop (1σ) | 4.83; 3.09 | arcsec | ch09_10_11_problems.py | K 0.206, NEA 3″ per averaged fix, ARW 3.6″ per 1 s; 1 s hold, 0.5 s steps | Estimate σ equals the Riccati value 4.81″ |
| FINE four wheels: mean, 99th, max total error | 0.0103, 0.0499, 0.0730 | deg | ch10_sim_loop.py | 954 s in FINE | aocs.yaml 0.0208° (different geometry) |
| FINE three wheels (RW4 off, spun down) | 0.0119, 0.0534, 0.0765 | deg | ch10_sim_loop.py | — | aocs.yaml 0.0188° |
| RW4 isolated in FINE: momentum; peak error; time; back < 0.05° | −6.51 mN m s; 12.67°; 33 s; 134 s | — | ch10_sim_loop.py | — | Bias momentum I_w × 1200 rpm = 6.53 mN m s (H4) |
| Deployed NOMINAL gains (problem 2) | Kp 1.363e-3, 4.45e-4, 9.70e-4; Kd 2.386e-2, 7.78e-3, 1.697e-2 | — | ch09_10_11_problems.py | E1 | — |
| Bandwidth ratio X, stowed gains on deployed inertia | 0.65 | — | ch09_10_11_problems.py | √(0.180/0.426) | — |
| Torque gain 0.5 on Y: ω_eff, ζ_eff | 0.0400, 0.350 | rad s⁻¹, — | ch09_10_11_problems.py | — | √g scaling |


## From `analysis/NUMBERS_ch11.md`

## S4 Chapter 11 — Number log

Script `ch11_budget_eosat1.py`, run 2026-12-01; reads `out/ch10_sim.json`. Assumptions X11-1 to X11-5 are in `EXTENSIONS_ch11.md`.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| MEKF steady state NOMINAL: filter σ X/Y, actual noise-driven, gain; Z filter, actual | 7.29″, 5.25″, 0.197; 12.19″, 11.78″ | — | MEKF6 settings [config]: ARW 0.001 °/√s, bias 2.8e-5 °/s τ 1800 s, NEA 6″/40″, inflation √(3²+15²) = 15.3″ | AR(1) closed form σ² = ((1−K)²q + K²r)/(1−(1−K)²) gives 4.8″ for FINE (problems script 4.83″) |
| MEKF FINE (4 fixes): filter X/Y, actual, gain; Z filter, actual | 7.08″, 4.81″, 0.206; 9.20″, 8.24″ | — | as above | as above |
| Filter's own 3σ total (as 0x02A7): FINE / NOMINAL | 0.0113 / 0.0133 | deg | — | Manual §7: typical ~0.015° |
| AKE lines (1σ per axis) | 4.81, 3.00, 15.00, 15.00, 3.54, 4.02, 0.23 | arcsec | see Table 11.1 | — |
| AKE RSS 1σ; 3σ per axis; radial 3σ | 22.60″; 67.8″ = 0.0188°; 0.0266° | — | — | Two biases 88 % of variance (450/510.8) |
| AKE after alignment calibration (3″ residuals) | 26.6″ = 0.0074° per axis (3σ) | — | [ASSUMPTION residual 3″] | — |
| ST2 only: raw body-Y NEA; after MEKF | 28.6″; 7.02″ | — | √((6 cos45)² + (40 sin45)²) | — |
| Control error per axis; APE 1σ; 3σ per axis; radial | 17.8″; 28.8″; 0.0240°; 0.0339° | — | pointing_sigma 0.007° total [config] / √2 | Simulator σ 17.3″/17.7″ |
| APE with simulator-modelled terms only: 1σ; radial 3σ | 23.97″; 0.0283° | — | estimator, LF, misalignment, control | Simulator 99.73 % radial 0.0166° (lower: fixed misalignment vector, temporal) |
| Rotation about LOS 1σ; swath; 3σ edge displacement | 23.0″; 274 km; 46 m (1.37 GSD) | — | swath 2h × 22.528 mm / 84.5 mm [config optics] | payload.yaml comment: 273 km |
| Simulator FINE 4 wheels: n; mean X/Y; σ X/Y; 99.73 % |e| X/Y; radial mean; radial 99.73 % | 894 s; −13.9″/5.2″; 17.3″/17.7″; 54.3″/47.3″; 25.8″; 59.6″ (0.0166°) | — | ch10_sim_loop.py, first 60 s dropped | Misalignment vector (15, −10.5, 6)″ [code] |
| Simulator RPE (8 s windows) mean X/Y; 99.73 % X/Y | 6.8″/7.0″; 22.2″/21.0″ | — | 9-sample windows | Deadband analysis |
| Same on three wheels: radial 99.73 %; RPE 99.73 % X/Y | 72.1″; 24.0″/16.9″ | — | — | — |
| Deadband drift (RSS torque): accel; exit time; rate-gate time; 8.4 s drift | 4.32e-6 rad s⁻²; 6.4 s; 8.1 s; 31.4″ | — | 0.648 µN m / 0.150 kg m²; band 0.005° = 18″ [config] | — |
| Deadband drift (aero torque): accel; exit; rate gate; 8.4 s | 1.53e-6; 10.7 s; 22.9 s; 11.1″ | — | 0.229 µN m | — |
| Rate gate in arcsec/s; motion in 8.4 s; ratio to RPE; RPE-consistent rate | 18″/s; 151″; 23×; 0.80″/s | — | 0.005 °/s [config] | — |
| Imbalance allocation 2″: U_d; U_s | 1.45e-6 kg m² (1454 g mm²); 2.91e-5 kg m (29 g mm) | — | I 0.150, r 0.05 m [ASSUMPTION X11-5] | θ = U_d/I, rigid body above bandwidth |
| Imbalance allocation 1″ (P11.8) | 727 g mm²; 14.5 g mm | — | — | Half |
| IFOV; RPE as pixels | 13.43″; 0.50 | — | payload.yaml | H8 |
| Orbit-periodic 5″: σ; naive 3σ | 3.54″; 10.61″ | — | — | — |
| 0.25 pixel | 3.36″ | — | — | — |
| Alignment 30″: AKE 3σ; APE 3σ; margin | 0.0287°; 0.0323°; 68 % | — | — | — |
| Linear sum of 3σ lines vs RSS | 0.0528° vs 0.0240° per axis | — | — | — |


## From `analysis/NUMBERS_ch12.md`

## S4 Chapter 12 — Number log

Scripts `ch12_mode_fdir.py` and `ch12_sim_fdir.py` (the ST cases rerun with `ch12_sim_fdir.py st` after the FINE-retry change), run 2026-12-01.

| Quantity | Value | Unit | Script / inputs | Independent check |
|---|---|---|---|---|
| Mode powers, dwells, pointing σ | Table 12.1 | — | aocs_mode_codes.yaml, aocs.yaml [config] | Same as `_MODE_POWER_W` etc. in code |
| AOCS energy per orbit: COARSE_SUN / NOMINAL / FINE | 6.30 / 14.17 / 23.62 | Wh | power × 5669 s | — |
| Array loss at 15° | 3.4 % | — | 1 − cos 15° | — |
| Rate-limited time above 5° from 120° / 166° / 180° | 230 / 322 / 350 | s | (φ − 5°)/0.5 °/s | Simulator below |
| Simulator acquisition: < 5° and < 0.1° from 120°, 166°, 175° | 249/328; 342/421; 360/439 | s | seed 7, NOMINAL | fdir.yaml comment (~4 min for 120°) |
| Margin to 420 s persistence from 175° / 166° | 60 / 78 | s | — | — |
| False alarms per day, 3σ, τ_c 10 s, persistence 1/5/10/30 s | 226.15 / 8.21 / 0.43 / none in 4.6 days | day⁻¹ | Gauss–Markov simulation, 400 000 s, seed 1 | Monotonic, steep beyond τ_c |
| DETUMBLE commanded, magnetometer failed | refused, DETUMBLE_NO_MAG (0x0A20) | — | ch12_sim_fdir.py | Manual §2.1.1 |
| Mag fails at 300 s in DETUMBLE from 3 °/s: rate at 300 s and 1500 s; healthy at 1500 s | 1.38, 1.39; 0.60 | ° s⁻¹ | seed 8 | — |
| DESAT with mag failed: accepted; |h| | yes; 19.89 → 7.79 mN m s in 1500 s | — | — | Contradicts manual (finding) |
| COARSE_SUN on wheels, no ST, seeds 9/10: sunlit mean, max; eclipse knowledge max; error at eclipse exit (healthy mag) | 2.2°, 6.5°; 48.0°/17.8°; 154.0°/82.2° | — | 1.25 orbits | — |
| Same with mag failed | 2.0°, 6.5°/6.4°; 180° (ceiling); 4.1°/4.1° | — | — | — |
| Momentum of 1.39 °/s about X (stowed) | 4.4 | mN m s | 0.180 × 0.0243 rad/s | Within one wheel's 30 mN m s |
| ST runs (two orbits, β −20.8°): 15° ST1; 45° ST1; 45° ST2 | ST1 blind 0.0/22.8/22.3 %; eclipse 36.9 %; FINE 62.7/39.0/62.7 %; NOMINAL 0.5/24.2/0.5 %; knowledge max 0.014/7.80/0.014°; pointing max 0.079/1.75/0.071° | — | exclusion set at run time [EXTENSION E4] | Closed form 22.7 % (H7) |
| TRIAD knowledge 3σ | 7.80 | deg | 3√3 × 1.5° | Equals simulator value |
| Debris CSV: rows, channels; impact; tumble jump; recovery; τ_cmd X vs Y (20 s); |h_x| change; |h_y| max in 60 s; second SAFE | 16 001, 38; 3000 s; 0.084 → 1.851 °/s; 5180 s; 73.5 vs 2.72 mN m; 10.2 → 20.2 mN m s; 25.8 mN m s; 5247 s | — | sim/ADCS_failure_sim CSV read as data | Scenario config: X gain ×10 |
| Largest tumble step and end rate in the CSV | 7.51 → 25.66 °/s at 5219 s; 3.21 °/s | — | — | — |


## From `analysis/NUMBERS_ch13.md`

## S4 Chapter 13 — number log

Scripts run 2026-12-01 with Python 3, numpy, scipy and PyYAML as listed in NUMBERS.md, against `sim/configs/eosat1/` as frozen for this pass. Simulator runs use `analysis/ch13_sim_harness.py`, which imports the unmodified EOSAT-1 AOCS model (`AOCSBasicModel`, `MEKF6`) as a library, exactly as `sim/tests/test_simulator/test_aocs_dynamics.py` does; RNG seeds are fixed in each script. Logs in `analysis/out/ch13_*.log`.

Inputs: **[config]** from `aocs.yaml` unless stated; **[ASSUMPTION]** as marked.

### WE13.1 Model verification (`ch13_model_verification.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Free-body momentum drift, 10⁴ s, h = 0.5 s | 7.8 × 10⁻¹¹ | relative | ω₀ = (0.01, −0.005, 0.02) rad s⁻¹, config inertia, wheel bias | Energy drift 6.7 × 10⁻¹² (second conserved quantity). Test limit 10⁻⁶. |
| Constant torque 10⁻⁴ N m, 100 s: expected ω_x | 0.055556 | rad s⁻¹ | τt/I_xx, I_xx = 0.180 [config] | Measured 0.055556, error < 10⁻¹². |
| Rod torque, 1.6 A m² +X in 30 µT +Z | (0, −4.8 × 10⁻⁵, 0) | N m | m × B | Magnitude closed form 4.8 × 10⁻⁵. |
| Gravity gradient 45° off nadir, isolated, r = 6828.1 km | 2.2537 × 10⁻⁷ | N m | (3μ/r³)(I_xx − I_zz) sinθ cosθ; test stub 450 km | Full-tensor vector form gives the same to rounding (I_xz cos2θ = 0 at 45°). Model/closed form = 1.0000. |
| Unit-test band for gravity gradient | 6.76 × 10⁻⁸ to 1.127 × 10⁻⁶ | N m | 0.3× to 5× of expected | A factor-2 error (4.51 × 10⁻⁷) lies inside: finding S4-DR-13a. |

### WE13.2 Monte Carlo of FINE_POINT (`ch13_sim_fine_montecarlo.py`, 1350 s run)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Runs, FINE held | 299 of 299 | — | seeds 7000 + k; initial offset U[0,10]° random axis; rates U[±0.2] ° s⁻¹ per axis [ASSUMPTION: dispersion ranges]; NOMINAL 1200 s, FINE 400 s settle, 300 s sampled | — |
| Per-run mean error, median | 0.0100 | ° | true error `att_error` | 3-axis Gaussian σ = 0.007° [config FINE pointing_sigma] has mean magnitude σ√(8/π) = 0.0112° (`ch13_numbers.py`). |
| Per-run maximum: median, 95th percentile, largest | 0.0191, 0.0232, 0.0318 | ° | as above | No run above the 0.05° gate [config activity_types.yaml]. |
| 99 %/95 % bound on the per-run maximum | 0.0318 | ° | zero-failure order statistic, n = 299 | 1 − 0.99²⁹⁹ = 0.950. |

### Sample sizes and statistics (`ch13_numbers.py`)

| Quantity | Value | Check |
|---|---|---|
| Zero-failure n for 95/95, 99/95, 99/99, 99.73/95 | 59, 299, 459, 1109 | 1 − pⁿ = 0.9515, 0.9505, 0.9901, 0.9501. |
| n for 99/95 with one exceedance | 473 | binomial CDF P(X ≤ 1) ≤ 0.05. |
| Clopper–Pearson 95 % upper bound, 0 of 299 | 0.00997 | equals 1 − 0.05^(1/299). |
| FINE ω_n/2π | 0.0127 Hz | 0.080 rad s⁻¹ [config]. 2 Hz control is 157× this; ω_n h = 0.040. |
| Ratio guard / configured bias | 1.79 × 10⁴ | 0.5 ° s⁻¹ / 2.8 × 10⁻⁵ ° s⁻¹. |
| Problem 13.5 chain time | 1.688 ms per 500 ms, 0.34 % CPU | [ASSUMPTION: cycle counts 60k/20k/40k/15k at 80 MHz]. |
| SECULAR detumble 14 → 0.5 ° s⁻¹ | 500 s | 150 ln(28) [EOSAT1-SIM `_tick_secular`]; full model 3439–4322 s (ratio 6.9–8.6). |

### WE13.3 Detumble cross-check (`ch13_cross_check_detumble.py --spread`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Independent RK4 exit, equal split | 4086 (0.72 orbit) | s | k = 5 × 10⁵, m_max 1.6 A m², 14 ° s⁻¹, 513 km, tilted dipole, ideal B-dot | Reproduces NUMBERS H6 (4086 s). |
| Simulator exit, equal split | 3439 (0.61 orbit) | s | seed 20261201, 1 s ticks, orbit stub alt 513 km | −15.8 % vs independent. Config sweep (450 km) 4322 s. |
| True / guard rate at simulator exit | 0.605 / 0.439 | ° s⁻¹ | — | Guard reads bias-corrected estimate: finding S4-DR-13b. |
| Eight random directions: independent | 1440–4904 (mean 3185) | s | directions from rng(13) | Spread factor 3.4. |
| Eight random directions: simulator | 1295–3862 (mean 2847) | s | seeds 500–507 | Ratio sim/independent mean 0.930, range 0.773–1.172. |
| True rate at simulator exit, nine runs | 0.446–0.835 | ° s⁻¹ | — | Up to 67 % above the 0.5 ° s⁻¹ guard; two largest shortfalls coincide with 0.835 and 0.740. |
| Period used for orbit fractions | 5669.3 | s | TLE 15.24 rev/day [config] | NUMBERS H1. |

### WE13.4 Sub-step consistency (`ch13_model_verification.py`)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Final att_error, dt = 1 s / 60 s, 3600 s NOMINAL | 0.0949 / 0.0972 | ° | Test limits 0.12 / 0.2. |
| Final attitude difference | 0.0188 | ° | Test limit 0.5; of order the steady error. |
| Linear-phase B-dot time constant | 601 | s | NUMBERS H6, I/(ηkB²) at 30 µT. |

### WE13.5 Scripted disposal burn (`ch13_sim_burn.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Burn torque about Y, BOL / EOL | 1.65 / 0.70 | mN m | 0.33 / 0.14 N × 5 mm [config prop.yaml] | Chapter 4 S4-DR-05. |
| NOMINAL, BOL: att_error > 2°; DETUMBLE; peak rate | 3 s; 5 s; 32.23 ° s⁻¹ | — | [ASSUMPTION constant thrust 212 s], seed 505 | No wheel reached its limit. |
| NOMINAL, EOL | 4 s; 11 s; 19.25 ° s⁻¹ | — | — | — |
| FINE_POINT, BOL | 3 s; 5 s; 38.50 ° s⁻¹ | — | — | — |
| Saturated error NOMINAL / FINE | 8.75 / 4.69 | ° | 0.5 ° s⁻¹ × ζ/ω_n [config] | `_pd_torque`. |
| Max proportional torque about Y, NOMINAL / FINE | 73.3 / 157.1 | µN m | 2 I_yy ω_n² × θ_max | BOL torque 23× / 11× these. |
| Uncontrolled acceleration; time to 2 ° s⁻¹ | 0.630 ° s⁻²; 3.2 s | — | τ/I_yy | Matches observed emergency at 5 s within a tick. |

Final finding IDs: S4-DR-13a → S4-DR-22, 13b → 23, 13c → 24, 13d (WE13.5) → 25 (Appendix F).


## From `analysis/NUMBERS_ch14.md`

## S4 Chapter 14 — number log

Scripts run 2026-12-01: `analysis/ch14_helmholtz.py` (log `out/ch14_helmholtz.log`) and `analysis/ch14_unit_and_bench.py` (log `out/ch14_unit_and_bench.log`). Inputs **[config]** from `sim/configs/eosat1/` unless marked.

### WE14.1 Helmholtz cage (`ch14_helmholtz.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Square-loop on-axis field, a = 1 m, z = 0.3 m | 7.658171 × 10⁻⁷ | T A⁻¹ | Biot–Savart, 4 segments | Closed form 7.658171 × 10⁻⁷. |
| Circular-loop on-axis, R = 0.5, z = 0.3 | 7.923258 × 10⁻⁷ | T A⁻¹ | 360 segments | Closed form 7.923216 × 10⁻⁷. |
| Circular Helmholtz centre, R = 0.5 | 1.798371 × 10⁻⁶ | T A⁻¹ | — | (4/5)^1.5 μ0/R = 1.798353 × 10⁻⁶. |
| Square side for ±1 % over 6U box, worst orientation | 1.104 | m | box 0.100 × 0.226 × 0.366 m [config geometry.yaml]; spacing 0.5445a; 7³ grid | — |
| Circular radius for ±1 % | 0.586 | m | spacing R | Perimeter 3.68 m vs square 4.41 m. |
| Build size, spacing, non-uniformity | 1.15, 0.626, 0.84 % | m, m, — | rounded up to 0.05 m | On-axis 0.1 % / 1 % contours 0.109 / 0.197 m, ratio 0.55 vs 10^−0.25 = 0.56 (fourth-order limiting case). |
| Centre field per ampere-turn | 1.416 | µT (A turn)⁻¹ | a = 1.15 m | — |
| Ampere-turns for 120 µT | 84.7 | A turn | 60 µT range [config manual §2.1.1] + 60 µT [ASSUMPTION local field] | 1.69 A with 50 turns [ASSUMPTION]. |
| Field-vector rate for 2 ° s⁻¹ tumble | 1.75 | µT s⁻¹ | ω|B|, |B| = 50 µT [ASSUMPTION] | Orbital 2n|B| = 0.110 µT s⁻¹ (n NUMBERS H1). |

### WE14.2 Residual dipole (`ch14_unit_and_bench.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Dipole field at 1 m, axial / equatorial | 2.236 / 1.118 | nT | |m| = 0.0112 A m² [config] | Dimensions T. |
| At 2 m | 0.280 / 0.140 | nT | — | r⁻³ scaling (÷8). |
| Distance where axial field = 50 nT | 0.355 | m | 50 nT noise [config manual] | — |
| |m|B_pole | 5.534 × 10⁻⁷ | N m | 49.5 µT | Equals NUMBERS H3. |

### WE14.3 Air bearing (`ch14_unit_and_bench.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| CoM offset for 2 mN m | 17 | µm | m = 12.0 kg [config], g0 | — |
| CoM offset for 0.648 µN m | 0.005506 (5.5 nm) | µm | NUMBERS H3 RSS | — |
| CoM offset for 1 µN m | 0.008498 (8.50 nm) | µm | Problem 14.2 | — |
| 1 µm: torque, fill time, period | 0.1177 mN m, 509 s, 224.3 s | — | envelope 59.9 mN m s (H4), I_yy 0.150 | — |
| 10 µm | 1.1768 mN m, 51 s, 70.9 s | — | — | Numerical pendulum 70.9 s. |
| 100 µm | 11.768 mN m, 5 s, 22.4 s | — | — | — |

### Unit tests (`ch14_unit_and_bench.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Run-down from 5500 rpm, healthy / d = 0.1 | 7050 / 4638 | s | I_w 5.2e-5, c_c 2e-6, c_v 1e-8 [config]; coulomb ×(1+10d) [EOSAT1-SIM] | Numerical integration identical. |
| Run-down from 1200 rpm, healthy / d = 0.1 | 2535 / 1421 | s | — | Numerical identical. |
| Viscous time constant I_w/c_v | 5200 | s | — | — |
| Spin-up 0 → 2000 rpm at 2 mN m | 5.45 | s | — | — |
| Torque for +2000 rpm in 60 s | 0.182 | mN m | COM-004 window | — |
| Friction at 4000 rpm | 6.189 µN m, 2.592 mW | — | — | — |
| Rod axial field at 0.5 / 1.0 m | 2.560 / 0.320 | µT | 1.6 A m² [config] | — |
| Allan minimum of GM bias | 3402 | s | 1.89 τ_c, τ_c 1800 s [config] | Standard GM result. |
| Record for ±25 % / ±10 % | 8.5 / 48.2 | h | K = 1 + 1/(2ε²) = 9 / 51 | — |
| Thermal bias, 10 K / 30 K | 2.0 × 10⁻⁵ / 6.0 × 10⁻⁵ ° s⁻¹ (0.072 / 0.216 ° h⁻¹) | — | tempco 2e-6 [config] | 30 K shift = 2.1 × GM σ. |

### Polarity (`ch14_unit_and_bench.py`)

| Quantity | Value | Check |
|---|---|---|
| Wheel axes a1…a4 | (±0.6124, ±0.6124, 0.5) per pyramid azimuth | cos30 cos45 = 0.6124, sin30 = 0.5. |
| RW1 positive acceleration reaction | (−0.6124, −0.6124, −0.5) | −a1. |
| Rod torques at 30 µT | X rod in +Z: −Y; Y rod in +Z: +X; Z rod in +X: +Y; each 4.8 × 10⁻⁵ N m | Simulator `_mtq_dipole_torque` returns the same (WE13.1). |


## From `analysis/NUMBERS_ch15.md`

## S4 Chapter 15 — number log

Scripts run 2026-12-01; logs in `analysis/out/ch15_*.log`. Simulator runs through `analysis/ch13_sim_harness.py` (unmodified EOSAT-1 AOCS model as a library, fixed seeds).

### WE15.1 Commissioning order (`ch15_commissioning_order.py`)

| Quantity | Value | Check |
|---|---|---|
| Card chain | LEOP-001 → -002 → -004 → -007 → -005 → -006 → -003 → COM-001 → -002 → -004 → -003 → -005 → -006 … -012 → -011 → -013 | Read from `NEXT:` pointers; LEOP-003 → COM-001 from `procedure_index.yaml`. |
| Dependency edges violated | 0 of 10 | Topological order. |
| Manual §8 steps with no card | 2 (step 2 magnetometer calibration, step 8 rod sign check) | S4-DR-15b. |
| Manual step pairs flown in opposite order | 12 | Ruling Q16; S4-DR-15a. |
| Pre-Q16 statements found | 3 (manual §7 note 2; aocs.yaml calibration comment; LEOP-005 purpose) + COM-004 Step 8 "5–10 min" | String search in the configuration. |

### WE15.2 Gyro calibration (`ch15_bias_observability.py`, `ch15_gyro_cal.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Filter steady-state bias σ (6″ or 40″ NEA) | 2.305 × 10⁻⁵ / 2.310 × 10⁻⁵ (0.083 ° h⁻¹) | ° s⁻¹ | ARW 0.001 ° s⁻¹ᐟ², GM σ 2.8e-5, τ 1800 s [config]; 1 Hz ST | 400-run Monte Carlo 2.313 × 10⁻⁵ / 2.291 × 10⁻⁵. |
| Slowest error-mode time constant | 921 | s | eigenvalues of (I−KH)F | — |
| Arc-averaged (270 s) bias error | 2.2 × 10⁻⁵ | ° s⁻¹ | Monte Carlo | Correlated-noise estimate 2.30 × 10⁻⁵ (arc < τ_e, no averaging gain). |
| Case A (healthy): compensation |c|, residual before / after | 8.8 × 10⁻⁵; 2.3 × 10⁻⁵ / 8.2 × 10⁻⁵ | ° s⁻¹ | seed 42, NOMINAL 1200 s, 300 s arc | Residual 61× inside 0.005 limit. |
| Case B: per-axis estimate error | +0.06, −0.57, +1.01 | % | 0.01 ° s⁻¹ per axis [ASSUMPTION] | Residual 1.1 × 10⁻⁴ ° s⁻¹. |
| Eclipse coast 600 s, bias state reset: calibrated / uncalibrated | 0.042 / 10.15 | ° | ST off, CSS dark | |b|t = 10.39°; ratio 0.977. Sim test asserts > 20° for 0.05 ° s⁻¹. |
| Coast without reset: calibrated / uncalibrated | 0.035 / 0.078 | ° | — | Filter had learnt the offset. |
| Healthy coast (case A) | 0.102 | ° | — | — |
| Injected/GM ratio | 357 | — | 0.01 / 2.8e-5 | — |
| Arc for half the steady σ | 7368 (2.05 h) | s | T = 8τ_e | Problem 15.2. |

### §15.2.3–15.2.4 In-flight checks (`ch15_inflight_checks.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Rod pulse 60 s, 1.6 A m², 30 µT perpendicular: cluster Δh | 2.88 | mN m s | m × B T [ASSUMPTION: perpendicular field] | Single-wheel equivalent 529 rpm. |
| Per-wheel change | ±1.176 mN m s = ±216 rpm | — | pinv of simulator A | Patterns X(+,+,−,−), Y(−,+,+,−), Z(−,−,+,+). |
| Relative alignment white noise, 60 / 3600 / 21600 fixes | (1.10, 3.77, 6.35) / (0.14, 0.49, 0.82) / (0.06, 0.20, 0.34) | arcsec | NEA 6″/40″, ST2 canted 45° about X | 1/√N. |
| LF part, 1 / 4 / 16 orbits | 4.24 / 2.12 / 1.06 | arcsec | √2 × 3″ [config] | 1/√k. |
| Orbits for 1.5″ | 8 | — | — | `ch15_numbers.py`. |

### §15.3 Momentum and trending (`ch15_numbers.py`, `ch15_wheel_trend.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Orbits to 70 % of 59.9 mN m s | 11.4 | orbits | 3.67 mN m s/orbit (H4) | Per-wheel trigger 5.1 orbits (Chapter 6, S4-DR-61). |
| Dump duration as fraction of orbit | 26.5–50.8 | % | 25–48 min [config aocs.yaml], 94.49 min | — |
| Planner / mode power ratio | 5 | — | 30 W planner, 6 W DESAT [config] | S4-DR-15c. |
| Dumps in two weeks, body envelope / per-wheel | 18.7 (19) / 42 | — | 213.4 orbits | — |
| Baseline RW current at 1200 rpm | 0.0832 | A | sim current law | Hand calculation identical. |
| Level threshold, alarm day | 0.0910 A, day 15 (d = 0.025) | — | ref days 0–9, mean + 5σ; scatter 0.002 A [ASSUMPTION]; d linear 0 → 0.15 days 10–40 [ASSUMPTION] | Slope rule day 16 (d = 0.030). |
| Day-40 current rise, temperature | 0.045 A (54 %), 32.6 °C | — | — | d for 60 °C at 1200 rpm: 0.91. |
| Friction at 1200 rpm, healthy / day 40 | 3.26 / 6.26 | µN m | — | — |
| NOMINAL pointing offset, day 15 / day 40 / d = 0.5 (RW3) | 0.088 / 0.531 / 1.770 | ° | Kp⁻¹τ, Kp = 2Iω_n², ω_n 0.040 | Chapter 6 WE6.4 (RW1, d = 0.5): 1.78° predicted, 1.748° simulated. |
| d for 1° yellow offset | 0.283 | — | — | — |
| Day d reaches 0.91; days after alarm | 192; 177 | — | 0.005 per day | Problem 15.8. |


## From `analysis/NUMBERS_ch91.md`

## S4 Appendices — number log (A, B, D)

Scripts run 2026-12-01; logs in `analysis/out/`.

### Appendix A (`ch91_identities_check.py`, 2000 random attitudes, seed 91)

Largest residuals: product vs `smo_common.quat_mult` 2.2e-16; DCM vs `quat_to_dcm` 5.6e-16; orthonormality 1.2e-15, det 1.6e-15; C(−q) = C(q) 0; q⊗q⁻¹ 5.6e-16; composition 5.6e-16; Euler–Rodrigues 7.8e-16; Shepperd round trip 3.7e-16; `dcm_to_quat` round trip 3.5e-16; q*⊗v⊗q 1.3e-15; log∘exp 4.4e-16; MRP DCM 8.9e-16; shadow set 1.1e-15; Ξ form 2.8e-17; MRP kinematics 2.0e-10 and Ċ = −[ω×]C 2.6e-10 (central differences); 2δq_v vs `quat_error_vec` 3.8e-16; 2δq_v − δθ 2.7e-12 (third order); C(δq) − (I − [δθ×]) 8.0e-8 (second order); 3-2-1 product order 1.2e-16; averaging 19.5″ (noise-limited, 1 mrad/√50 = 29″ per axis). Euler 30/20/10 quaternion [0.038135, 0.189308, 0.239298, 0.951549] equals Chapter 2 Problem 2.1.

### Appendix B (`ch92_datasheet.py`)

Generated tables (`out/ch92_datasheet.md`). Derived values: principal moments 0.0599, 0.1499, 0.1802 kg m² (NUMBERS H2); wheel capacity 29.95 mN m s, bias 6.53 mN m s, envelope 73.4 / 59.9 mN m s (H4); rod authority 3.95e-5 to 7.92e-5 N m (H5); K_p = 2Iω_n² per mode and 2 % settling 4/(ζω_n): NOMINAL/ECLIPSE/INERTIAL 143 s, FINE 67 s, SLEW 74 s, DESAT 286 s (settling uses the configured ω_n, ζ; the effective loop of S4-DR-16 has √2 ω_n and ζ/√2, so ζω_n and the settling estimate are unchanged); IFOV 65.09 µrad = 13.43″, GSD 33.4 m (H8).

### Appendix D (`ch94_derivation_checks.py`)

| Check | Result |
|---|---|
| D.1 GG closed form vs 400 point masses | relative 2.16e-8 (size/r ≈ 2.9e-8) |
| D.2 gyrostat inertial momentum, 2000 s, internal torques | relative drift 1.17e-8 |
| D.3 dt = 0.01 s: closed form / GM CARE / discrete | σθ 1.470 / 1.470 / 1.448″; σb 3.055e-5 (RW) / 2.304e-5 / 2.304e-5 °/s |
| D.3 dt = 1 s | σθ 4.651 / 4.650 / 4.010″; σb 3.057e-5 / 2.305e-5 / 2.305e-5 °/s |
| D.4 B-dot ω·τ = −k|ω×B|² | relative 2.0e-15; Chapter 9 case m (−0.75, 1.5, −0.5), τ (−4.50, −3.25, −3.00)e-5, ω·τ −6.1250e-6 W |
| D.5 planar dump, k/ω_B 0.5, 0.91, 2, 4, 20 | eigen 5.518e-4, 1.004e-3, 2.207e-3, 5.915e-4, 1.107e-4; integrated 5.513e-4, 9.890e-4, 1.965e-3 (critical, t e^−λt), 5.915e-4, 1.107e-4 s⁻¹; optimum 4.415e-3 s⁻¹, e-fold 453 s |
| D.6 Helmholtz d²B/dz² relative at d/R 0.8, 1.0, 1.2 | −0.80, −9.3e-8, +0.71; B0 R = 0.715542 = (4/5)^1.5 |

## Added 2026-12-15 — review against bought-unit data (Chapter 6 §6.6 and related additions)

Values labelled **[published]** were read by text extraction in the research pass of December 2026 and not re-opened here; they are marked "to be confirmed" in the text.

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Mass of anchored trackers and wheels | 1.44 | kg | 2 × 0.35 kg [MDA-NST] + 4 × 0.185 kg [config `aocs.yaml` anchor comment] | 0.70 + 0.74; Table 6.4 gives 0.74 kg for four wheels |
| Configured AOCS node; excess of the above over it | 0.9; 0.54 (60 %) | kg | [config `tcs.yaml` node `aocs`]; S1 mass table 0.90 kg | 1.44 − 0.90; finding S4-DR-30 |
| Heat flux through the feet of the anchored wheel class | 7.7 | kW m⁻² | 1.0 W / 130 mm² [published, RL-RW-ICD] | 1.0 / 130 × 10⁻⁶ = 7692 W m⁻² |
| Current at 5 V for FINE_POINT power through a converter | 2.64 | A | 15 W [config] × 0.88 (S3 EXT-S3-08) / 5 V | S3 Chapter 10 gets the same 2.64 A for a 15 W line |
| Four wheels, return to structure | 250 kΩ; 160 nF | | 1 MΩ / 4; 4 × 4 × 10 nF [published, RL-RW-ICD] | S3 Chapter 10 §10.4.4 uses the same values |
| Export-list figure for star trackers; anchor tracker | 20; 6 cross, 40 roll (1σ) | arcsec | [published, GAC-ECL-GUIDE item 1-7.A.4, EU-2021-821 7A004]; [MDA-NST] | L1 Chapter 8 Table 8.1 states the same comparison |
| Problem 11.9: estimator line; AKE RSS; 3σ per axis; radial; margin | 8.02″; 23.50″; 0.0196°; 0.0277°; 45 % | | 4.81 × 10/6; RSS with the other lines of Table 11.1 unchanged; 30″ 3σ [published, AAC-ST200] | with 4.81″ the same sum gives 22.60″ (Table 11.1) |
| Residual dipole of two nanosatellites: as delivered; after deperm; torquers on | 142, 80; 4, 17; about 580 | mA m² | [published, INTA-ANSER] | configured 11.2 mA m² is in the demagnetised range |
| Worst-case torque at ten times the configured dipole | 5.5 | µN m | 0.112 A m² × 49.5 µT (H3) | 10 × 0.553 µN m |
| Thrust-misalignment torque at S1's offset | 4.2 µN m; 5.1 mN m s per 20-min arc | | 0.80 mN × 5.26 mm; × 1200 s | configured 5.0 mm gives 4.0 µN m and 4.8 mN m s |
| Supply ranges quoted in Table 6.5 and §6.6.2 | wheel 3.5–6.0 V; tracker builds 3.3–6 V and 9–34 V; 3.6–34 V; GNSS board 3.3 V | V | [published, RL-RW-ICD, RL-ST16-ICD, AAC-ST200, NOVATEL-OEM719] | to be confirmed |
