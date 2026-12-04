# S4 Chapter 3 — number log

Script: `analysis/ch03_rigid_body.py`. Run 2026-12-01, Python 3.13, numpy 2.5.3. Constants and configuration through `ch02_frames_quaternions.py`.

## WE3.1 Inertia

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Principal moments of the configured tensor | 0.05991, 0.14988, 0.1802 | kg m² | aocs.yaml inertia [config] | NUMBERS.md H2 (0.0599, 0.1499, 0.1802). |
| Principal-axis offsets from body Z / Y / X | 1.59 / 3.80 / 3.99 | deg | eigenvectors | Products ≤ 0.003 kg m²: small-angle estimate 0.003/0.12 rad ≈ 1.4°, same order. |
| Uniform 12 kg box | 0.185, 0.144, 0.0611 | kg m² | 0.100 × 0.226 × 0.366 m [config geometry.yaml] | Ratios cfg/box 0.973, 1.042, 0.982. |
| Deployed tensor (E1) | 0.4259, 0.1391, 0.3032 | kg m² | bus 9.86 kg box + 2 × 1.07 kg plates from |y| 0.113 to 0.531 m [config eps.yaml comment, geometry.yaml]; [ASSUMPTION: uniform plates, hinge mass spread] | Parallel-axis term 2 × 1.07 × 0.322² = 0.222 kg m²; triangle inequality holds. Matches EOSAT1_EXTENSIONS E1 (0.43, 0.14, 0.30). |
| Ratio deployed / configured | 2.37, 0.93, 5.05 | — | | |
| One wing failed (+Y deployed) | 0.2956, 0.1415, 0.1723; CoM +28.7 mm Y | kg m², mm | stowed wing inside a 10.93 kg box [ASSUMPTION] | CoM shift 1.07 × 0.322 / 12.0 = 28.7 mm. |

## WE3.2 Separation tumble (one orbit, RK4 h = 0.5 s)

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

## Intermediate-axis run and norm drift

| Quantity | Value | Check |
|---|---|---|
| ω₂ sign reversals (0.5 rad s⁻¹ about mid axis) | 49.2, 124.9, 200.6, 276.4 s | — |
| Linear growth rate λ | 0.2513 s⁻¹ (e-fold 4.0 s) | Closed form Ω√((I₂−I₁)(I₃−I₂)/(I₁I₃)). |
| Euler: time to |q| − 1 = 10⁻³ at h 0.5 s, 1 ° s⁻¹ | 52.5 s (105 steps) | Closed form 2 ln 1.001 / ln(1 + (hω/2)²) = 105.0. |
| Euler / RK4 / exp map after 1 h | 7.094 × 10⁻² / −3.455 × 10⁻¹³ / 4.4 × 10⁻¹⁶ | RK4 per-step loss x⁶/144 ≈ 5 × 10⁻¹⁷ (x = hω/2): below double precision, so the 3.5e-13 is rounding. |

## Wheels

| Quantity | Value | Check |
|---|---|---|
| Bias momentum per wheel | 6.535 mN m s | 5.2e-5 × 1200 × 2π/60. |
| Body sum, signs [+,−,+,−] | 0 (to 10⁻¹²) | Null-space vector (−0.5, 0.5, −0.5, 0.5). |
| Body sum, all positive | 13.07 mN m s along +Z | 4 sin 30° × 6.535. |
| Gyroscopic torque n ŷ × 13.07 mN m s | 14.42 µN m about +X | 1.10365e-3 × 13.069e-3. |

## WE3.3 Gravity-gradient stability (n = 1.10365 × 10⁻³ rad s⁻¹)

| Case | k_R | k_Y | Pitch | Roll–yaw roots (units of n) | e-fold | Check |
|---|---|---|---|---|---|---|
| Stowed | +0.500 | −0.500 | 1.549 n, 3675 s | ±0.6166; ±1.6218 i (period 3510 s) | 1469 s, 0.26 orbit | Numerical Jacobian of nonlinear model: same roots to 4 decimals. |
| Deployed E1 | −0.385 | −0.946 | 1.627 n, 3500 s | ±0.7426 ± 0.8098 i (period 7030 s) | 1220 s, 0.22 orbit | Same. |
| One wing failed | −0.104 | −0.894 | 1.617 n, 3521 s | ±0.3309 ± 0.7072 i (period 8050 s) | 2738 s, 0.48 orbit | Same. |
| Symmetric body (limiting case) | 0 | 0 | 0 | ±1 i, 0, 0 | — | Free nutation at n in the rotating frame. |

## Problems

| Problem | Value |
|---|---|
| P3.7 first wing mode for 10× separation from FINE ω_n 0.08 rad s⁻¹ | 0.80 rad s⁻¹ = 0.127 Hz |
| P3.4 gyroscopic torque | 14.42 µN m (13× the 1.12 µN m disturbance sum, H3) |
