# V2 Chapter 9 numbers (pressure systems and propellants)

Run 2026-12-03, Python 3 with numpy, scipy, PyYAML; inputs read from `sim/configs/eosat1/` at the working-tree state of 2026-12-01. Labels: C calculated, A assumed, X extension. Every value below is printed by the script named; the chapter text quotes these values only.

## Inputs and assumptions
- `prop.yaml`: tank_volume_cm3 560, tank_pressure_bol_bar 22.0, propellant_mass_kg 0.400, propellant_density_kg_m3 1240, tank_pressure_eol_bar 9.33, isp_bol_s 220, isp_eol_s 196, thrust_bol_n 0.33, interlocks tank_p_max_bar 24.0, tank_p_min_bar 6.0.
- `mcs/limits.yaml` 0x0B01: yellow_high 24.0, red_high 26.0 (asserted by the script).
- A2 load at 20 °C; A3 beta 6e-4 /K; X3 50 °C hot case, nitrogen.
- [SXRPUG] v11: Table 5-6 factors; 5.5.2 thresholds 20 000 J / 100 psid; 5.5.2.2 relief 1.1 x MEOP; Table 4-11 hot boundary 69 °C; Table 4-12 15-30 °C and ~90 days; Table 6-2 thermal range -24..61 °C; Tables 6-9/6-10 leak test MEOP +5/-0 %, 1e-4 sccs.

## Independent checks
- Limiting case: beta = 0 gives 24.25 bar = 22.0 x 323.15/293.15 (Charles' law by hand).
- Slope by two methods: central difference 0.098 bar/K; analytic p[1/T + (m beta/rho)/V_u] 0.0977 bar/K.
- Energy ordering isentropic 863 J < vacuum 1 439 J < isothermal 1 843 J; He/N2 ratio 0.728.
- Dimensional: pV at MEOP = 576 J.
- Configuration check: blowdown end 9.33 bar = prop.yaml tank_pressure_eol_bar.
- Chemical-energy lower bound 0.832 MJ = 1/2 x 0.400 x (9.80665 x 208)^2 by hand.

## Values
| Key | Value | Unit | Script | Note / check |
|---|---|---|---|---|
| `liquid_volume_20C` | 322.6 | cm3 | `ch09_pressure.py` | 0.400 kg / 1240 kg/m3 |
| `ullage_volume_20C` | 237.4 | cm3 | `ch09_pressure.py` | H2a |
| `fill_fraction` | 0.576 | - | `ch09_pressure.py` | liquid / tank |
| `pressurant_moles` | 0.2143 | mol | `ch09_pressure.py` | ideal gas at 22.0 bar, 20 degC |
| `pressurant_mass_N2` | 6.0 | g | `ch09_pressure.py` | X3 nitrogen |
| `pressurant_mass_He` | 0.86 | g | `ch09_pressure.py` | helium alternative |
| `p_tank[15C]` | 21.54 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[20C]` | 22.0 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[30C]` | 22.94 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[40C]` | 23.89 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[50C]` | 24.86 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[61C]` | 25.94 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[69C]` | 26.75 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `MEOP_X3` | 24.86 | bar abs | `ch09_pressure.py` | H2c, 50 degC |
| `MEOP_gas_only` | 24.25 | bar abs | `ch09_pressure.py` | H2b |
| `MEOP_liquid_share` | 0.61 | bar | `ch09_pressure.py` | contribution of liquid expansion |
| `MEOP_psid` | 346.0 | psid | `ch09_pressure.py` | 100 psid threshold |
| `MEOP_barD` | 23.85 | bar diff | `ch09_pressure.py` |  |
| `dp_dT_at_50C` | 0.098 | bar/K | `ch09_pressure.py` | central difference |
| `dp_dT_analytic` | 0.0977 | bar/K | `ch09_pressure.py` | p[1/T + (m beta/rho)/V_u], second method |
| `pV_at_MEOP` | 576.0 | J | `ch09_pressure.py` | dimensional check |
| `He_over_N2_energy` | 0.728 | - | `ch09_pressure.py` |  |
| `dp_dT_gas_only` | 0.075 | bar/K | `ch09_pressure.py` | p0/T0, check |
| `T_at[arm_interlock_24]` | 41.1 | degC | `ch09_pressure.py` | tank temperature at 24.0 bar |
| `T_at[mcs_red_26]` | 61.6 | degC | `ch09_pressure.py` | tank temperature at 26.0 bar |
| `MEOP_69C_case` | 26.75 | bar abs | `ch09_pressure.py` | RPUG Table 4-11 hot boundary 69 degC as tank temperature (bounding) |
| `burst_69C_case` | 53.5 | bar | `ch09_pressure.py` | 2.0 x MEOP |
| `proof_69C_case` | 40.1 | bar | `ch09_pressure.py` | 1.5 x MEOP |
| `p_at_61C_TVAC` | 25.94 | bar abs | `ch09_pressure.py` | if flown pressurised through the -24..61 degC acceptance range |
| `MEOP_beta[0]` | 24.25 | bar abs | `ch09_pressure.py` | A3 sensitivity |
| `MEOP_beta[0.0006]` | 24.86 | bar abs | `ch09_pressure.py` | A3 sensitivity |
| `MEOP_beta[0.0012]` | 25.5 | bar abs | `ch09_pressure.py` | A3 sensitivity |
| `MEOP_load[0.380kg]` | 24.79 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `MEOP_load[0.400kg]` | 24.86 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `MEOP_load[0.420kg]` | 24.94 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `MEOP_load[0.450kg]` | 25.08 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `liquid_full_temperature` | 1247.0 | degC | `ch09_pressure.py` | linear expansion, far above any case |
| `ullage_hot` | 231.6 | cm3 | `ch09_pressure.py` | at 50 degC |
| `E_isentropic[N2]` | 863.0 | J | `ch09_pressure.py` | H2d |
| `E_isentropic[He]` | 628.0 | J | `ch09_pressure.py` | H2d |
| `E_isothermal` | 1843.0 | J | `ch09_pressure.py` | upper bound |
| `E_vacuum_N2` | 1439.0 | J | `ch09_pressure.py` | pV/(g-1) |
| `E_isentropic_N2_69C` | 926.0 | J | `ch09_pressure.py` | 69 degC case |
| `p_for_20kJ_N2` | 421.0 | bar abs | `ch09_pressure.py` | same 231.6 cm3 ullage |
| `p_100psid_abs` | 7.908 | bar abs | `ch09_pressure.py` | threshold as absolute |
| `E_chem_lower_bound` | 0.832 | MJ | `ch09_pressure.py` | 1/2 m (g0 Isp)^2 at mean Isp 208 s; chemical energy is larger |
| `E_chem_over_threshold` | 42.0 | x | `ch09_pressure.py` | ratio to 20 000 J |
| `proof_vessel` | 37.3 | bar | `ch09_pressure.py` | Table 5-6 |
| `burst_vessel` | 49.7 | bar | `ch09_pressure.py` | Table 5-6 |
| `burst_valves` | 62.1 | bar | `ch09_pressure.py` | valves, regulators: 2.5 x MEOP |
| `ultimate_small_lines` | 99.4 | bar | `ch09_pressure.py` | lines < 1.5 in: 4.0 x MEOP |
| `relief_setpoint` | 27.3 | bar | `ch09_pressure.py` | 5.5.2.2: 10 % above MEOP, if means of exceeding MEOP |
| `leak_test_p_min` | 24.86 | bar | `ch09_pressure.py` | MEOP +5/-0 % |
| `leak_test_p_max` | 26.1 | bar | `ch09_pressure.py` |  |
| `hazard_4to1_line` | 99.4 | bar | `ch09_pressure.py` | burst below which a system is 'hazardous' (11.2) |
| `leak_90d_scc` | 778.0 | scc | `ch09_pressure.py` | 1e-4 sccs for 90 days |
| `leak_90d_frac_He_rate` | 16.2 | % | `ch09_pressure.py` | of pressurant moles if gas escaped at the He test rate |
| `molecular_flow_factor_N2` | 0.378 | - | `ch09_pressure.py` | sqrt(M_He/M_N2), free-molecular leak |
| `leak_90d_frac_N2` | 6.1 | % | `ch09_pressure.py` | N2 at the molecular-flow-scaled rate |
| `leak_90d_dp_N2` | 1.35 | bar | `ch09_pressure.py` | pressure drop at 20 degC |
| `p_EOL_check` | 9.33 | bar | `ch09_pressure.py` | H2g; prop.yaml 9.33 |
| `load_p_for_100psid` | 7.0 | bar abs | `ch09_pressure.py` | load pressure at 20 degC giving MEOP = 100 psid |
| `eol_p_100psid_design` | 2.97 | bar | `ch09_pressure.py` | blowdown end |
| `thrust_bol_100psid_design` | 0.105 | N | `ch09_pressure.py` | F proportional to p |
| `interlock_min_bar` | 6.0 | bar | `ch09_pressure.py` | tank_p_min_bar |
| `P1_MEOP_60C` | 56.82 | bar abs | `ch09_pressure.py` | Charles |
| `P1_proof` | 85.2 | bar | `ch09_pressure.py` | 1.5 x MEOP |
| `P1_burst` | 113.6 | bar | `ch09_pressure.py` | 2.0 x MEOP |
| `P2_E_isentropic_N2` | 39.0 | kJ | `ch09_pressure.py` |  |
| `P2_E_isothermal` | 105.7 | kJ | `ch09_pressure.py` |  |
| `P3_vessel_burst_300` | 600.0 | bar | `ch09_pressure.py` | 2.0 x 300 |
| `P3_valve_burst_300` | 750.0 | bar | `ch09_pressure.py` | 2.5 x 300 |
| `P3_line_ult_300` | 1200.0 | bar | `ch09_pressure.py` | 4.0 x 300 |
| `P6_ullage_0.450` | 197.1 | cm3 | `ch09_pressure.py` |  |
