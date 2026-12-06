# NUMBERS — Chapter 12

Every computed number in `chapters/12_propulsion_fundamentals.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 12-1 | Capability, BOL Isp | 70.7 | m/s | C | `ch12_rocket_eq.py` → `dv_bol` | 220 s | H2a bounds |
| 12-2 | Capability, mean Isp | 66.88 | m/s | C | `ch12_rocket_eq.py` → `dv_mean` | 208 s | H2a |
| 12-3 | Capability, EOL Isp | 63.0 | m/s | C | `ch12_rocket_eq.py` → `dv_eol` | 196 s | H2a bounds |
| 12-4 | Total impulse, mean Isp | 816 | N s | C | `ch12_rocket_eq.py` → `I_total_mean_Ns` | 0.400 kg | H2c |
| 12-5 | Total impulse, blowdown integrated | 803 | N s | C | `ch12_rocket_eq.py` → `I_total_blowdown_Ns` | blowdown | mass-averaged Isp 204.6 s explains 65.8 vs 66.9 |
| 12-6 | Firing time, blowdown | 4055 | s | C | `ch12_rocket_eq.py` → `t_fire_blowdown_s` | — | H2c 4055 |
| 12-7 | Small-Δv form error, dry mass | 1.66 | % | C | `ch12_rocket_eq.py` → `approx_err_pct/md` | — | second-order expansion |
| 12-8 | Small-Δv form error, mean mass | -0.009 | % | C | `ch12_rocket_eq.py` → `approx_err_pct/mmid` | — | — |
| 12-9 | Mass flow BOL | 0.153 | g/s | C | `ch12_rocket_eq.py` → `mdot_bol_g_s` | F/(Isp g0) | — |
| 12-10 | ρIsp LMP-103S (N s/L, low end) | 2480 | N s/L | C | `ch12_rocket_eq.py` → `rho_isp_lmp_Ns_per_L/low` | 1240 kg/m³ | ECAPS-1N 2480–2815 N s/L |
| 12-11 | Δv from BGT-X5 total impulse on 12.4 kg | 46.0 | m/s | C | `ch12_rocket_eq.py` → `units_dv/Busek BGT-X5/dv_m_s` | 565 N s, 222.5 s | I/m = 45.6 m/s |
| 12-12 | C_F ideal, ε 100, γ 1.20 | 1.952 | – | C | `ch12_nozzle.py` → `cases/1.2/CF_vac_ideal` | [ECAPS-1N] ε; γ [A] | momentum+pressure route identical |
| 12-13 | C_F, ε→∞, γ 1.20 | 2.247 | – | C | `ch12_nozzle.py` → `cases/1.2/CF_eps_inf` | — | limit of closed form |
| 12-14 | Effective c* from 231 s, γ 1.20 | 1180 | m/s | C | `ch12_nozzle.py` → `cases/1.2/cstar_from_isp231` | — | — |
| 12-15 | Illustrative ideal Isp | 258 | s | A | `ch12_nozzle.py` → `illustrative_ideal/isp_ideal_s` | Tc 1900 K, M 21.5, γ 1.22 [A] | dimensional |
| 12-16 | Divergence factor 15° | 0.983 | – | C | `ch12_nozzle.py` → `lambda_15deg` | (1+cos α)/2 | — |
| 12-17 | Throat diameter estimate | 0.38 | mm | E | `ch12_nozzle.py` → `eosat1_throat/dt_mm` | p_c 15 bar [A] | — |
| 12-18 | Throat Reynolds number | 8511 | – | E | `ch12_nozzle.py` → `eosat1_throat/Re_throat` | μ 6e-5 Pa s [A] | order of magnitude |
| 12-19 | Thrust-pressure exponent from ECAPS endpoints | 0.87 | – | E | `ch12_nozzle.py` → `thrust_scaling/exponent_ecaps_endpoints` | endpoint pairing [A] | — |

Assumptions: `[ASSUMPTION: γ 1.20–1.25]`, `[ASSUMPTION: Tc 1900 K, M 21.5 g/mol — illustrative, no source]`,
`[ASSUMPTION: p_c 15 bar at BOL]`, `[ASSUMPTION: μ 6e-5 Pa s]`, `[ASSUMPTION: R134a 1210 kg/m³, butane 580 kg/m³, water resistojet 150 s, butane 70 s — to verify against an open property database]`.
Problem answers and text values: `ch12_problems_out.json`.


## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
