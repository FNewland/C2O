# NUMBERS — Chapter 7 (passivation)

Script: `analysis/ch07_passivation.py` (output `ch07_passivation.out.json` / `.out.txt`). Run 2026-12-03; < 2 s.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Iodine vapour 25 °C / 50 °C / 110 °C / 113.7 °C | 0.041 / 0.28 / 10.0 / 12.1 kPa | [C] | prop.yaml fit; `iodine.*` |
| Iodine left after disposal (rocket / simulator basis); arcs to deplete | 296.8 / 178.4 g; 748 | [C] | `iodine.*`; S5 Ch 10 totals |
| Former module: tank volume; BOL pressure; EOL pressure | 560 cm³; 22.0 bar; 9.33 bar | [C] | held constants (former prop.yaml) |
| Former module: propellant load; density | 0.400 kg; 1 240 kg/m³ (ullage 237.4 cm³) | [C] | held constants |
| Residue limit | 5 g | [C] | prop.yaml `interlocks.prop_min_g` |
| Propellant after disposal | 0.044 kg | [C] | prop.yaml propellant check |
| Pressurant gas | N₂ (γ = 1.4); He (γ = 5/3) alternative | [A] | `[ASSUMPTION: gas not named in the configuration]` |
| Isp | 196 / 220 s | [C] | prop.yaml |
| Battery | 100 Wh; 8S-1P 18650 | [C] | eps.yaml |
| SoC at EOL-001 / EOL-002 | ≥ 70 % / > 40 % | [C] | cards EOL-001, EOL-002 |
| Loads | OBC line 6 W; RX 1.5 W; TX 5 W; heaters 8 W + 4 W | [C] | eps.yaml; tcs.yaml |
| Wheels | I = 5.2e-5 kg·m²; 1 200 / 5 500 rpm; c = 2.0e-6 N·m; b = 1.0e-8 N·m·s; 4 wheels | [C] | aocs.yaml |
| Beta range | 20.8–31.2° | [C] | tools/TOOL_MAP.md (sim/tools/power_budget.py) |
| Regulator-off behaviour | loads fed by arrays in sunlight; battery discharges in eclipse only | [C] | sim eps_basic.py, S2 gate on 0x010F |
| Passivation chain unit reliabilities | 0.995, 0.995, 0.990 at 2 yr | [A] | `[ASSUMPTION: as Chapter 6, pending D4]` |
| Self-discharge | 2 %/month | [A] | `[ASSUMPTION: Problem 5 only]` |
| TNT equivalent | 4.184 MJ/kg | [C] | convention |

## Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| pV at BOL / EOL | 522.3 / 522.5 | J | `pressurant.*.pV_J` | invariance of isothermal blowdown; dimensional: bar·cm³ = 0.1 J |
| Isothermal work to 1 bar, BOL / EOL | 1 615 / 1 167 | J | `E_isothermal_to_1bar_J` | pV ln(p/p₀) by hand |
| Isentropic vacuum bound N₂ / He | 1 306 / 784 (EOL); 1 306 / 783 (BOL) | J | `E_isentropic_vacuum_*` | pV/(γ−1) by hand |
| EOL pressure check (former module) | 9.33 | bar | `check_isothermal_blowdown_p_eol_bar` | = former prop.yaml |
| Pressurant TNT equivalent (N₂ bound) | 0.31 | g | `EOL_TNT_equiv_g_N2_bound` | 1306/4.184e6 |
| Jet energy per kg at 196 / 220 s | 1.847 / 2.327 | MJ/kg | `propellant.jet_energy_*` | ½(Isp g₀)² by hand |
| Propellant energy lower bounds: 5 g; 44 g; full load | 9.24 kJ; 81.3 kJ; 931 kJ | — | `propellant.*_lower_bound_kJ` | hand |
| Depletion burn Δv | 6.23 | m/s | `depletion_dv_m_s` | rocket equation by hand |
| Perigee after depletion | 368.0 | km | `perigee_after_depletion_km` | sensitivity route 367.7 km |
| Residual life after depletion mean / solmin | 1.12 / 3.19 | yr | `residual_life_after_depletion_*` | 1/k: 3.19/1.12 = 2.85 |
| Solar-minimum margin before / after depletion | 0.83 / 1.81 | yr | `text_checks.solmin_margin_*` | 5 − 4.17; 5 − 3.19 |
| Battery energy full / 70 % / 40 % | 360 / 252 / 144 | kJ | `battery.*` | hand |
| Battery TNT eq. (full); per cell | 86.0 g; 45.0 kJ | — | `TNT_equiv_full_g`, `energy_per_cell_full_kJ` | hand |
| Wheel energy per wheel / total at 1 200 rpm | 0.411 / 1.64 | J | `wheels.*` | ½Iω² by hand |
| Wheel energy per wheel / total at 5 500 rpm | 8.62 / 34.5 | J | `wheels.*` | hand |
| Coast-down from 1 200 rpm (Coulomb + viscous; Coulomb only) | 2 535; 3 267 | s | `coast_down_s_from_1200rpm`, `check_coulomb_only_s` | viscous term must shorten it |
| Coast-down from 5 500 rpm (P8) | 7 050 | s | `text_checks.P7_8_coast_from_5500rpm_s` | hand |
| Energy ratios: battery 70 % to former propellant 44 g / former pressurant / wheels 5 500 rpm | 3.1 / 193 / 7 304 | — | `text_checks.ratio_*` | hand |
| Eclipse fraction β = 0 / 20.8 / 31.2° | 0.376 / 0.367 / 0.354 (mid 0.361) | — | `eclipse.*` | sim power_budget 0.351–0.372 (conical) |
| Orbit period | 94.9 | min | `discharge.orbit_period_min` | 2π√(r³/μ) |
| Discharge from 70 %: 7.5 W continuous / eclipse-only | 9.3 / 25.9 h (stepped 25.5 h) | h | `discharge.loads`, `discharge_series` | hand vs time-stepped within 1.5 % |
| Discharge from 70 %: 19.5 W | 3.6 / 10.0 h (stepped 9.7 h) | h | as above | within 3 % |
| Discharge from 70 %: 12.5 W | 5.6 / 15.5 h | h | as above | hand |
| 70 % → 40 % at 12.5 W continuous / eclipse-only | 2.4 / 6.65 | h | `text_checks.hours_70_to_40pct_*` | hand |
| P_passivation at 2 / 3 yr | 0.980 / 0.970 | — | `P_passivation` | 0.98^1.5 = 0.970 |
| Self-discharge 20 % → 0 (P5) | 10 | months | `self_discharge` | hand |
| Problem 6: 0.21 kg propellant lower bound | 0.388 | MJ | `text_checks.P7_6_*` | hand |
