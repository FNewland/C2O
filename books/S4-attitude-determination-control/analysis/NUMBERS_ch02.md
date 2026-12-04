# S4 Chapter 2 — number log

Script: `analysis/ch02_frames_quaternions.py` (also the shared helper module for Chapters 1–4). Run 2026-12-01, Python 3.13, numpy 2.5.3, sgp4 2.27, PyYAML 6.0.3. The simulator functions (`smo_common.attitude`) are imported only as checks.

## Frames and time

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| GMST at t₀ (2026-08-20T12:00Z) | 148.838225 | deg | IAU-82 polynomial as `propagator._gmst` [EOSAT1-SIM] | `sgp4.propagation.gstime` gives 148.838225°. |
| Earth rotation rate implied | 0.004178075 | ° s⁻¹ | linear coefficient / 86400 | — |
| Rotation of an Earth-fixed vector per 1 s of time error | 15.04 | arcsec | 0.004178075 × 3600 | Same order as the 15″ configured tracker misalignment. |
| GMST round trip through `gmst_from_position` | 8.9 × 10⁻¹⁶ | rad | one orbit, 30 s steps | Rounding level: exact by construction (longitude is the same geocentric and geodetic). |

## WE2.1 Nominal attitude at t₀ + 600 s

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

## WE2.2 Small-angle error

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

## Problems

| Problem | Value | Check |
|---|---|---|
| P2.1 q for yaw 30°, pitch 20°, roll 10° | (0.038135, 0.189308, 0.239298, 0.951549) | Two routes agree to 1.1 × 10⁻¹⁶; Euler round trip 30/20/10. |
| P2.2 angle of −q | 284.5222° (= 360 − 75.4778) | — |
| P2.3 nadir → COARSE_SUN at orbit noon, β −20.8° | 108.81°; Sun in body (0, −0.3551, 0.9348) | sin 20.8° = 0.3551, cos 20.8° = 0.9348. |
| P2.4 vendor quaternion translation | reorder: (−0.268979, −0.350086, −0.423925, 0.790808); conjugate case (0.268979, 0.350086, 0.423925, 0.790808) | — |
| P2.5 MRP shadow set, 270° about z | 2.414 → −0.414 | tan 67.5°, tan(−22.5°). |
| P2.6 operation counts | DCM product 27 mult + 18 add; Hamilton 16 + 12; vector rotation DCM 9 + 6, quaternion 32 + 24 (two products) or 18 + 12 (t = 2 q_v × v form) | Counted by hand. |
| P2.7 GMST recovery error / timing sensitivity | 8.9 × 10⁻¹⁶ rad / 15.04″ per second | — |
