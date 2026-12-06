# NUMBERS — Chapter 9

Every computed number in `chapters/09_manoeuvre_design.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 9-1 | Circular speed at r = R_E + 513 km | 7605.4 | m/s | C | `ch09_impulsive.py` → `v_circ_m_s` | prop.yaml radius convention | vis-viva; NUMBERS H4a uses the same v |
| 9-2 | Mean motion at r | 1.1037e-03 | rad/s | C | `ch09_impulsive.py` → `n_rad_s` | as 9-1 | 2π/n vs TLE period: differs 0.14 % (text_checks/v_ratio) |
| 9-3 | Δv to raise a by 1 km, linear | 0.5518 | m/s | C | `ch09_impulsive.py` → `raise_1km/dv_linear_m_s` | r, μ | exact Hohmann 0.5518 (9-4) and single burn 0.5517 |
| 9-4 | Δv, exact Hohmann total, 1 km | 0.55177 | m/s | C | `ch09_impulsive.py` → `raise_1km/dv_hohmann_total_m_s` | vis-viva | agrees with 9-3 to 1e-4 relative |
| 9-5 | Burn time 1 km, BOL, constant thrust | 20.7 | s | C | `ch09_impulsive.py` → `burn_time_1km/t_bol_const_s` | 12.40 kg, 0.33 N | blowdown integration 20.8 s |
| 9-6 | Burn time 1 km, EOL, constant thrust | 47.3 | s | C | `ch09_impulsive.py` → `burn_time_1km/t_eol_const_s` | 12.0 kg, 0.140 N | ratio 2.28 = 2.358 × 12.0/12.4 |
| 9-7 | Planner 0.85 m/s burn duration, BOL blowdown | 32.2 | s | C | `ch09_impulsive.py` → `planner_085/t_bol_blowdown_s` | activity_types.yaml 0.85 m/s | constant-thrust 31.9 s |
| 9-8 | Δa from 0.85 m/s burn | 1540 | m | C | `ch09_impulsive.py` → `planner_085/da_m` | 2rΔv/v | — |
| 9-9 | Δv for 0.05° inclination change | 6.637 | m/s | C | `ch09_impulsive.py` → `inc_005/dv_m_s` | 2v sin(Δi/2) | small angle vΔi identical to 6 figures |
| 9-10 | Fraction of 66.9 m/s capability | 0.099 | – | C | `ch09_impulsive.py` → `inc_005/fraction_of_66p9` | H2a | — |
| 9-11 | LTAN drift from 0.05° inclination error | 9.69 | min/yr | C | `ch09_impulsive.py` → `inc_005/ltan_drift_min_per_year` | ∂Ω̇/∂i = −Ω̇ tan i | scaled to 0.61° gives 118 min/yr, matching orbit.yaml's ~2 h/yr for 98.0° |
| 9-12 | Combined 1 km + 0.05° burn | 6.66 | m/s | C | `ch09_impulsive.py` → `combined/dv_combined_m_s` | law of cosines | < separate 7.19 m/s |
| 9-13 | Disposal burn 513→390 km perigee | 34.32 | m/s | C | `ch09_impulsive.py` → `disposal/dv_m_s` | vis-viva | H4a; linear 33.94 m/s (1.1 % low) |
| 9-14 | Apsidal rate, 513 × 390 km orbit | -3.60 | °/day | C | `ch09_impulsive.py` → `disposal_orbit/omega_dot_deg_day` | J₂ secular formula | sign check: 5cos²i−1 < 0 for i = 97.39° |
| 9-15 | Edelbaum coplanar 513→390 km circular | 68.8 | m/s | C | `ch09_impulsive.py` → `edelbaum/dv_coplanar_m_s` | |v1−v2| | energy derivation; equals Hohmann total for 1 km (0.55177 m/s) |
| 9-16 | FEEP spiral duration | 28.2 | days | C | `ch09_impulsive.py` → `edelbaum/t_continuous_days` | 350 µN, 12.4 kg [ENPULSION-NANO] | dimensional |
| 9-17 | FEEP propellant | 0.0347 | kg | C | `ch09_impulsive.py` → `edelbaum/propellant_kg` | Isp 2500 s | — |
| 9-18 | Loss in a, 32.2 s burn, inertial, integrated | 0.0053 | % | C | `ch09_finite_burn.py` → `arc_table/0/loss_a_inertial_num_pct` | 0.33 N, 220 s, 12.4 kg | closed form 0.0053 %; prop.yaml 0.005 % |
| 9-19 | Loss in a, 32.2 s burn, tracking | 1.2e-06 | % | C | `ch09_finite_burn.py` → `arc_table/0/loss_a_tracking_num_pct` | as 9-18 | analytic zero |
| 9-20 | Disposal burn 1 duration | 329.1 | s | C | `ch09_finite_burn.py` → `disposal_burns/0/t_s` | m_p 0.255 kg start | prop.yaml 320–480 s |
| 9-21 | Disposal burn 6 duration | 449.5 | s | C | `ch09_finite_burn.py` → `disposal_burns/5/t_s` | blowdown | prop.yaml 320–480 s |
| 9-22 | Propellant left after disposal | 0.0436 | kg | C | `ch09_finite_burn.py` → `disposal_burns/5/m_p_after_kg` | blowdown | prop.yaml 0.044 kg; ch10_budget 0.0434 |
| 9-23 | Perigee-lowering loss, longest disposal burn, integrated | 0.51 | % | C | `ch09_finite_burn.py` → `disposal_arc/loss_num_pct` | 449.5 s tracking | closed form 0.51 % |
| 9-24 | Out-of-plane Δv per disposal part (3σ) | 0.0499 | m/s | C | `ch09_execution_error.py` → `misalignment/dvN_3sigma_per_part_m_s` | 0.5° 3σ [X4] | — |
| 9-25 | Out-of-plane Δv, six parts, RSS (3σ) | 0.122 | m/s | C | `ch09_execution_error.py` → `misalignment/dvN_total_rss_m_s` | independent burns | Monte Carlo 200 000 sets: 0.122 m/s |
| 9-26 | Impulse bit BOL | 2.66 | mm/s | C | `ch09_execution_error.py` → `impulse_bit/dv_bol_mm_s` | 0.10 s [X4] | ECAPS-1N ≤ 70 mN s |
| 9-27 | Thrust-scale calibration, 1σ | 0.46 | % | C | `ch09_execution_error.py` → `calibration/sigma_scale_pct` | σ_a 5 m [ASSUMPTION] | dimensional |
| 9-28 | Offset torque BOL | 1.65 | mN m | C | `ch09_execution_error.py` → `offset_torque_mNm` | 5 mm, 0.33 N | prop.yaml 1.65 |

Assumptions: `[ASSUMPTION: 5 % uncalibrated thrust error]`; `[ASSUMPTION: σ_a = 5 m per OD solution, to be replaced by Ch 7]`;
`[ASSUMPTION: misalignment modelled as 2-D Gaussian, per-axis σ = 0.5°/3]`. Problem answers: `ch09_problems_out.json`.
Text values (Table 9.1 sensitivities, 132.7 m/s per degree, 118 min/yr, 4.0 W h preheat, 0.18 m/s disposal arc loss): `ch09_impulsive_out.json` → `text_checks`.


## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
