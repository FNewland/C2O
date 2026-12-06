# NUMBERS — Chapter 11

Every computed number in `chapters/11_conjunction_assessment.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 11-1 | Δv for 500 m one orbit ahead | 29.4 | mm/s | C | `ch11_cam_sizing.py` → `dv_500m_1orbit_mm_s` | T 5669.3 s | two-body integration 500.008 m (H6a) |
| 11-2 | Separation after 1 orbit, two-body + J₂ | 498.17 | m | C | `ch11_cam_sizing.py` → `check_1orbit_J2/total_m` | 29.4 mm/s | −0.37 % vs CW |
| 11-3 | Burn time 29.4 mm/s BOL | 1.10 | s | C | `ch11_cam_sizing.py` → `burn_time_bol_s` | 12.4 kg, 0.33 N | — |
| 11-4 | Radial offset half orbit, integrated | 106.10 | m | C | `ch11_cam_sizing.py` → `check_halforbit_2body/radial_m` | 29.4 mm/s | CW 4Δv/n = 106.10 m |
| 11-5 | Δv for 350 m radial at half orbit | 97.0 | mm/s | C | `ch11_cam_sizing.py` → `dv_350m_radial_halforbit_mm_s` | n | — |
| 11-6 | Relative speed, synthetic CDM | 14313 | m/s | C | `ch11_pc.py` → `v_rel_m_s` | φ 140° | 2v sin(φ/2) |
| 11-7 | Encounter-plane σ, major | 86.8 | m | C | `ch11_pc.py` → `sigma_major_m` | Table 11.1 | — |
| 11-8 | Encounter-plane σ, minor | 22.4 | m | C | `ch11_pc.py` → `sigma_minor_m` | Table 11.1 | — |
| 11-9 | Pc, synthetic CDM (quadrature) | 2.446e-04 | – | C | `ch11_pc.py` → `pc_quad` | HBR 1.0 m [A] | small-HBR 2.447e-4; Monte Carlo 2.46e-4 ± 0.08e-4 |
| 11-10 | Isotropic benchmark, quadrature | 9.13582e-06 | – | C | `ch11_pc.py` → `circ_check/quad` | d 200, σ 150 | series 9.13582e-6 |
| 11-11 | Max Pc over covariance scale | 1.839e-03 | – | C | `ch11_pc.py` → `dilution/pc_max` | scale 0.23 | — |
| 11-12 | CAM Δv to 3e-6, 0.5 orbit (retrograde) | 17.0 | mm/s | C | `ch11_pc.py` → `cam_to_3e-6/0.5/dv_mm_s` | CW + Pc | bisection; Pc after = 3.0e-6 |
| 11-13 | CAM Δv to 3e-6, 1 orbit | 41.0 | mm/s | C | `ch11_pc.py` → `cam_to_3e-6/1.0/dv_mm_s` | — | ∝ 1/t beyond 1 orbit |
| 11-14 | Pc after 29.4 mm/s at 1 orbit | 2.23e-05 | – | C | `ch11_pc.py` → `cam_to_3e-6/1.0/pc_after_29mm` | — | reduction ×11 |
| 11-15 | Commit before TCA, worst, 1-orbit lead | 5.85 | h | C | `ch11_commitment_point.py` → `worst/commit_before_TCA_1orbit_h` | gaps, activity, eclipse, 1 h screening [A] | inspection of chain |
| 11-16 | Commit before TCA, typical, 1-orbit lead | 3.59 | h | C | `ch11_commitment_point.py` → `typical/commit_before_TCA_1orbit_h` | median gap | — |
| 11-17 | EOSAT-1 half-diagonal (HBR basis) | 0.564 | m | C | `ch11_problems.py` → `text_hbr_halfdiag_m` | geometry.yaml | X5 0.56 → 0.6 m |

Assumptions: the CDM of Table 11.1 is synthetic; `[ASSUMPTION: secondary HBR 0.4 m]`; `[ASSUMPTION: screening turnaround 1 h]`;
covariance held fixed through the manoeuvre (execution error shown to add ≤ 35 m along-track, `text_uncal_alongtrack_1orbit_m`).
CARA SDK test cases not run in this pass (planned for Appendix C). Problem answers and text values: `ch11_problems_out.json`.


## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
