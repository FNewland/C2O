# NUMBERS — Chapter 10

Every computed number in `chapters/10_dv_budgets_station_keeping.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`; the values below are read from those files. Labels: **C** calculated, **E** estimated,
**A** assumption (`[ASSUMPTION: …]`), **CFG** read from the configuration. Constants as NUMBERS.md
(μ = 398 600.4418 km³/s², R_E = 6378.137 km, J₂ = 1.08262668 × 10⁻³, g₀ = 9.80665 m/s²).

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 10-1 | Drag make-up per year, design case | 7.557 | m/s/yr | C | `ch10_budget.py` → `drag_rate_m_s_per_yr` | ρ 6.45e-13, B 77.9, v | H3a numerical integration 7.557 |
| 10-2 | Drag acceleration | 2.395e-07 | m/s² | C | `ch10_budget.py` → `aD_m_s2` | as 10-1 | prop.yaml 2.40e-7 |
| 10-3 | Deterministic subtotal | 55.53 | m/s | C | `ch10_budget.py` → `subtotal` | prop.yaml lines | prop.yaml 55.5 |
| 10-4 | Total required | 64.14 | m/s | C | `ch10_budget.py` → `total` | ×1.05×1.10 | H5a / prop.yaml 64.1 |
| 10-5 | Capability, mean Isp | 66.88 | m/s | C | `ch10_budget.py` → `cap_mean_isp` | 208 s | H2a |
| 10-6 | Capability, blowdown | 65.79 | m/s | C | `ch10_budget.py` → `cap_blowdown` | integrated | H2b 65.8 |
| 10-7 | Capability, blowdown to 5 g floor | 64.99 | m/s | C | `ch10_budget.py` → `cap_blowdown_5g_floor` | prop_min_g 5 | hand check 196 g0 ln(12.005/12) = 0.80 |
| 10-8 | Margin, mean / blowdown / floor | 2.74 | m/s | C | `ch10_budget.py` → `margin_mean` | — | see also margin_bd 1.64, margin_floor 0.84 |
| 10-9 | Active-phase propellant (with margins) | 0.145 | kg | C | `ch10_budget.py` → `propellant_check/active_used_kg` | 24.50 m/s | prop.yaml 0.145 kg |
| 10-10 | Disposal propellant | 0.211 | kg | C | `ch10_budget.py` → `propellant_check/disposal_used_kg` | 34.32 m/s | prop.yaml 0.211 kg |
| 10-11 | Left after disposal margins | 0.0103 | kg | C | `ch10_budget.py` → `propellant_check/left_after_disposal_margins_kg` | — | prop.yaml 0.011 kg |
| 10-12 | Decay rate, design case | -37.5 | m/day | C | `ch10_deadband.py` → `adot_m_per_day` | −ρva/B | 13.7 km/yr |
| 10-13 | ±1 km deadband cycle | 53.3 | days | C | `ch10_deadband.py` → `alt_pm1000m/cycle_days` | constant decay in band | Σ corrections = drag line 15.11 |
| 10-14 | ±1 km correction | 1.104 | m/s | C | `ch10_deadband.py` → `alt_pm1000m/dv_per_correction_m_s` | vΔa/2a | — |
| 10-15 | Ground-track ±2 km, Δa0 | 185 | m | C | `ch10_deadband.py` → `gt_pm2000m/da0_m` | k = 1.5 R_E ω_E / a | parabola evaluated: peak 2000.0 m |
| 10-16 | Ground-track ±2 km cycle | 9.88 | days | C | `ch10_deadband.py` → `gt_pm2000m/cycle_days` | — | 74 cycles × 0.204 = 15.11 m/s |
| 10-17 | LTAN drift, 2 yr free decay | 20.0 | min | C | `ch10_deadband.py` → `ltan_free_decay_2yr_min` | (7/2)Ω̇/a | dimensional |
| 10-18 | SMA change per 1 min/yr LTAN | 1367 | m | C | `ch10_deadband.py` → `sma_for_1min_per_yr_m` | — | — |
| 10-19 | Break-even drag, blowdown | 8.27 | m/s/yr | C | `ch10_sensitivity.py` → `breakeven_blowdown/drag_per_yr_max` | other lines held | k_max 1.094 |
| 10-20 | Orbit-mean area, Sun-tracking wings | 0.2647 | m² | C | `ch10_sensitivity.py` → `A_track_mean_m2` | geometry.yaml; 2/π | Ch 5 quadrature (ch05_projected_area.py) |
| 10-21 | B with tracking wings (wet) | 21.3 | kg/m² | C | `ch10_sensitivity.py` → `B/tracking_wet` | C_D 2.2 [A] | ch05_lifetime B_geo 21.29 |
| 10-22 | Drag make-up, tracking wings | 27.65 | m/s/yr | C | `ch10_sensitivity.py` → `drag_per_yr/tracking_wet` | — | NUMBERS consistency item 1: 27.6 |
| 10-23 | Lifetime scaled, tracking, solar min | 3.88 | yr | C | `ch10_sensitivity.py` → `lifetime_scaled_yr/tracking_wet/solar_min` | 14.2 × B/77.9 | Ch 5 integration 3.87 yr |
| 10-24 | Tumbling area (no shadowing) | 0.214 | m² | C | `ch10_sensitivity.py` → `A_tumble_m2` | S/4 + A_w/2 | limiting case: upper bound |
| 10-25 | Option B total | 110.56 | m/s | C | `ch10_sensitivity.py` → `options_total/B_tracking_maintain_with_disposal` | — | — |
| 10-26 | Option D margin, blowdown | -0.86 | m/s | C | `ch10_sensitivity.py` → `options_margin_bd/D_body_only_feathered_with_disposal` | B 68.1 | — |
| 10-27 | Feathered/tracking power ratio | 0.507 | – | E | `ch10_sensitivity.py` → `power_ratio_feathered_vs_tracking` | (1/π)/(1−0.372) | indicative; S3 owns |
| 10-28 | Drag make-up, F10.7 = 200, B 77.9 | 15.86 | m/s/yr | C | `ch10_sensitivity.py` → `f107_cases/200/drag_per_yr_B77p9` | ρ from ch05 NRLMSIS 2.1 | scales linearly with ρ |

Assumptions: `[ASSUMPTION: C_D = 2.2]`; `[ASSUMPTION: constant density inside a 2 km band (3.2 % change ignored)]`;
`[ASSUMPTION: lifetime ∝ B for a fixed density profile — exact for circular orbit-averaged decay]`;
`[ASSUMPTION: tumbling area ignores self-shadowing]`. Problem answers and text values: `ch10_problems_out.json`.


## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
