# The design reaching the simulator configuration

One tolerance for every row: 1% relative, the package's compare.rel_tol. 1 of the 9 values the tools computed agree with `sim/configs/eosat1`. 10 further values were read by the tools from the same configuration; they are listed as a consistency check and are not counted. The weighed dry mass is teaching data and is not counted either.

The configuration flown in operations is the repository's `sim/configs/eosat1`; the only tool output written in its file format is the gnc_lab AOCS overlay (`aocs_overlay.yaml`). No step merges approved overlays into a configuration (WORKFLOW edge 26).

## Checks (computed values)

- **fail** Design density for disturbance torque agrees with the configuration: 1.11e-12 kg/m3 from orbenv-environment; subsystems/aocs.yaml:disturbances.rho_kgm3 = 2e-12. the configuration carries a bounding 2.0e-12; orbenv gives 1.11e-12 at F10.7 200
- **pass** Delta-v capability, full iodine load agrees with the configuration: 354.3 m/s from dvbud-budget; EOSAT1_IODINE_BASELINE 5 (354 m/s); prop.yaml thrust, Isp, load = 354.0
- **fail** Delta-v required with margins agrees with the configuration: 64.28 m/s from dvbud-budget; EOSAT1_IODINE_BASELINE 4 (65.76 m/s) = 65.76. dvbud applies the arc loss in the propellant check, so its total stays at the impulsive 64.28
- **fail** Generation, end of life, worst day agrees with the configuration: 45.7 W from powerbal-cases; sim/tools/power_budget.py arc profile [SIM] (45.1 W) = 45.1. powerbal's year table and the simulator's power budget use different orbit models
- **fail** Generation/load ratio on the arc profile agrees with the configuration: 1.165  from powerbal-cases; sim/tools/power_budget.py arc profile [SIM] (1.15) = 1.15
- **fail** Thruster module peak temperature in a campaign agrees with the configuration: 47.1 degC from thermnet-cases; simulator measurement [SIM] (50.6 degC); limit 50 degC = 50.6. thermnet gives the orbit-mean cycle (47.1 degC); the simulator integrates the 20 min arc
- **fail** Spacecraft dry mass, SpaceCDF export agrees with the configuration: 4.648 kg from spacecdf-study; subsystems/prop.yaml:sc_dry_mass_kg = 12.0
- **fail** Propellant load, SpaceCDF export agrees with the configuration: 0.1 kg from spacecdf-study; subsystems/prop.yaml:propellant_mass_kg = 0.378
- **fail** Simulator loader errors on the SpaceCDF export agrees with the configuration: 1  from spacecdf-study; smo_common.config loaders (strict) = 0

## Values the tools computed

| Quantity | Tool value | Unit | From step | Configuration key | Configuration value | Within 1 % | Note |
|---|---|---|---|---|---|---|---|
| Design density for disturbance torque | 1.11e-12 | kg/m3 | orbenv-environment | `subsystems/aocs.yaml:disturbances.rho_kgm3` | 2e-12 | no | the configuration carries a bounding 2.0e-12; orbenv gives 1.11e-12 at F10.7 200 |
| Delta-v capability, full iodine load | 354.3 | m/s | dvbud-budget | `EOSAT1_IODINE_BASELINE 5 (354 m/s); prop.yaml thrust, Isp, load` | 354.0 | yes |  |
| Delta-v required with margins | 64.28 | m/s | dvbud-budget | `EOSAT1_IODINE_BASELINE 4 (65.76 m/s)` | 65.76 | no | dvbud applies the arc loss in the propellant check, so its total stays at the impulsive 64.28 |
| Generation, end of life, worst day | 45.7 | W | powerbal-cases | `sim/tools/power_budget.py arc profile [SIM] (45.1 W)` | 45.1 | no | powerbal's year table and the simulator's power budget use different orbit models |
| Generation/load ratio on the arc profile | 1.165 |  | powerbal-cases | `sim/tools/power_budget.py arc profile [SIM] (1.15)` | 1.15 | no |  |
| Thruster module peak temperature in a campaign | 47.1 | degC | thermnet-cases | `simulator measurement [SIM] (50.6 degC); limit 50 degC` | 50.6 | no | thermnet gives the orbit-mean cycle (47.1 degC); the simulator integrates the 20 min arc |
| Spacecraft dry mass, SpaceCDF export | 4.648 | kg | spacecdf-study | `subsystems/prop.yaml:sc_dry_mass_kg` | 12.0 | no |  |
| Propellant load, SpaceCDF export | 0.1 | kg | spacecdf-study | `subsystems/prop.yaml:propellant_mass_kg` | 0.378 | no |  |
| Simulator loader errors on the SpaceCDF export | 1 |  | spacecdf-study | `smo_common.config loaders (strict)` | 0 | no |  |

## Values the tools read from the configuration (not counted)

| Quantity | Tool value | Unit | From step | Configuration key | Configuration value | Within 1 % | Note |
|---|---|---|---|---|---|---|---|
| AOCS NOMINAL omega_n_rad_s | 0.04 |  | gnc-lab-control | `subsystems/aocs.yaml:control.modes.NOMINAL.omega_n_rad_s` | 0.04 | yes | gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1) |
| AOCS NOMINAL zeta | 0.7 |  | gnc-lab-control | `subsystems/aocs.yaml:control.modes.NOMINAL.zeta` | 0.7 | yes | gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1) |
| AOCS NOMINAL pointing_sigma_deg | 0.02 |  | gnc-lab-control | `subsystems/aocs.yaml:control.modes.NOMINAL.pointing_sigma_deg` | 0.02 | yes | gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1) |
| AOCS FINE_POINT omega_n_rad_s | 0.08 |  | gnc-lab-control | `subsystems/aocs.yaml:control.modes.FINE_POINT.omega_n_rad_s` | 0.08 | yes | gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1) |
| AOCS FINE_POINT zeta | 0.75 |  | gnc-lab-control | `subsystems/aocs.yaml:control.modes.FINE_POINT.zeta` | 0.75 | yes | gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1) |
| AOCS FINE_POINT pointing_sigma_deg | 0.007 |  | gnc-lab-control | `subsystems/aocs.yaml:control.modes.FINE_POINT.pointing_sigma_deg` | 0.007 | yes | gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1) |
| Wheel momentum capacity | 0.02995 | N m s | adcsbud-budgets | `subsystems/aocs.yaml:reaction_wheels (rotor inertia x maximum speed)` | 0.02995 | yes | adcsbud computes it from the same rotor inertia and speed |
| Battery capacity | 100.0 | Wh | powerbal-cases | `subsystems/eps.yaml:battery.capacity_wh` | 100.0 | yes | powerbal reads eps.yaml |
| Propulsion line power | 82.0 | W | pcb-pdm | `simulation.yaml:eps.line_power_w.prop` | 82.0 | yes | seeded into the pcb case from simulation.yaml |
| Propulsion line trip | 4.0 | A | harness-pfm | `simulation.yaml:eps.overcurrent.thresholds_a.prop` | 4.0 | yes | harness reads the trips from simulation.yaml |

## Teaching data (not counted)

| Quantity | Tool value | Unit | From step | Configuration key | Configuration value | Within 1 % | Note |
|---|---|---|---|---|---|---|---|
| Dry mass, weighed | 12.03 | kg | mfg-asbuilt | `subsystems/prop.yaml:sc_dry_mass_kg` | 12.0 | yes | the weighed mass is teaching data of the as-built record |
