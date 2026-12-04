# S4 Appendices — number log (A, B, D)

Scripts run 2026-12-01; logs in `analysis/out/`.

## Appendix A (`ch91_identities_check.py`, 2000 random attitudes, seed 91)

Largest residuals: product vs `smo_common.quat_mult` 2.2e-16; DCM vs `quat_to_dcm` 5.6e-16; orthonormality 1.2e-15, det 1.6e-15; C(−q) = C(q) 0; q⊗q⁻¹ 5.6e-16; composition 5.6e-16; Euler–Rodrigues 7.8e-16; Shepperd round trip 3.7e-16; `dcm_to_quat` round trip 3.5e-16; q*⊗v⊗q 1.3e-15; log∘exp 4.4e-16; MRP DCM 8.9e-16; shadow set 1.1e-15; Ξ form 2.8e-17; MRP kinematics 2.0e-10 and Ċ = −[ω×]C 2.6e-10 (central differences); 2δq_v vs `quat_error_vec` 3.8e-16; 2δq_v − δθ 2.7e-12 (third order); C(δq) − (I − [δθ×]) 8.0e-8 (second order); 3-2-1 product order 1.2e-16; averaging 19.5″ (noise-limited, 1 mrad/√50 = 29″ per axis). Euler 30/20/10 quaternion [0.038135, 0.189308, 0.239298, 0.951549] equals Chapter 2 Problem 2.1.

## Appendix B (`ch92_datasheet.py`)

Generated tables (`out/ch92_datasheet.md`). Derived values: principal moments 0.0599, 0.1499, 0.1802 kg m² (NUMBERS H2); wheel capacity 29.95 mN m s, bias 6.53 mN m s, envelope 73.4 / 59.9 mN m s (H4); rod authority 3.95e-5 to 7.92e-5 N m (H5); K_p = 2Iω_n² per mode and 2 % settling 4/(ζω_n): NOMINAL/ECLIPSE/INERTIAL 143 s, FINE 67 s, SLEW 74 s, DESAT 286 s (settling uses the configured ω_n, ζ; the effective loop of S4-DR-16 has √2 ω_n and ζ/√2, so ζω_n and the settling estimate are unchanged); IFOV 65.09 µrad = 13.43″, GSD 33.4 m (H8).

## Appendix D (`ch94_derivation_checks.py`)

| Check | Result |
|---|---|
| D.1 GG closed form vs 400 point masses | relative 2.16e-8 (size/r ≈ 2.9e-8) |
| D.2 gyrostat inertial momentum, 2000 s, internal torques | relative drift 1.17e-8 |
| D.3 dt = 0.01 s: closed form / GM CARE / discrete | σθ 1.470 / 1.470 / 1.448″; σb 3.055e-5 (RW) / 2.304e-5 / 2.304e-5 °/s |
| D.3 dt = 1 s | σθ 4.651 / 4.650 / 4.010″; σb 3.057e-5 / 2.305e-5 / 2.305e-5 °/s |
| D.4 B-dot ω·τ = −k|ω×B|² | relative 2.0e-15; Chapter 9 case m (−0.75, 1.5, −0.5), τ (−4.50, −3.25, −3.00)e-5, ω·τ −6.1250e-6 W |
| D.5 planar dump, k/ω_B 0.5, 0.91, 2, 4, 20 | eigen 5.518e-4, 1.004e-3, 2.207e-3, 5.915e-4, 1.107e-4; integrated 5.513e-4, 9.890e-4, 1.965e-3 (critical, t e^−λt), 5.915e-4, 1.107e-4 s⁻¹; optimum 4.415e-3 s⁻¹, e-fold 453 s |
| D.6 Helmholtz d²B/dz² relative at d/R 0.8, 1.0, 1.2 | −0.80, −9.3e-8, +0.71; B0 R = 0.715542 = (4/5)^1.5 |
