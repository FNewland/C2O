| Label | Value | Unit | Tool | Inputs | Check |
|---|---|---|---|---|---|
| AOCS NOMINAL omega_n_rad_s | 0.04 |  | gnc-lab-control | subsystems/aocs.yaml:control.modes.NOMINAL.omega_n_rad_s | read, within 1 % |
| AOCS NOMINAL zeta | 0.7 |  | gnc-lab-control | subsystems/aocs.yaml:control.modes.NOMINAL.zeta | read, within 1 % |
| AOCS NOMINAL pointing_sigma_deg | 0.02 |  | gnc-lab-control | subsystems/aocs.yaml:control.modes.NOMINAL.pointing_sigma_deg | read, within 1 % |
| AOCS FINE_POINT omega_n_rad_s | 0.08 |  | gnc-lab-control | subsystems/aocs.yaml:control.modes.FINE_POINT.omega_n_rad_s | read, within 1 % |
| AOCS FINE_POINT zeta | 0.75 |  | gnc-lab-control | subsystems/aocs.yaml:control.modes.FINE_POINT.zeta | read, within 1 % |
| AOCS FINE_POINT pointing_sigma_deg | 0.007 |  | gnc-lab-control | subsystems/aocs.yaml:control.modes.FINE_POINT.pointing_sigma_deg | read, within 1 % |
| Wheel momentum capacity | 0.02995 | N m s | adcsbud-budgets | subsystems/aocs.yaml:reaction_wheels (rotor inertia x maximum speed) | read, within 1 % |
| Battery capacity | 100.0 | Wh | powerbal-cases | subsystems/eps.yaml:battery.capacity_wh | read, within 1 % |
| Propulsion line power | 82.0 | W | pcb-pdm | simulation.yaml:eps.line_power_w.prop | read, within 1 % |
| Propulsion line trip | 4.0 | A | harness-pfm | simulation.yaml:eps.overcurrent.thresholds_a.prop | read, within 1 % |
| Design density for disturbance torque | 1.11e-12 | kg/m3 | orbenv-environment | subsystems/aocs.yaml:disturbances.rho_kgm3 | computed, differs |
| Delta-v capability, full iodine load | 354.3 | m/s | dvbud-budget | EOSAT1_IODINE_BASELINE 5 (354 m/s); prop.yaml thrust, Isp, load | computed, within 1 % |
| Delta-v required with margins | 64.28 | m/s | dvbud-budget | EOSAT1_IODINE_BASELINE 4 (65.76 m/s) | computed, differs |
| Generation, end of life, worst day | 45.7 | W | powerbal-cases | sim/tools/power_budget.py arc profile [SIM] (45.1 W) | computed, differs |
| Generation/load ratio on the arc profile | 1.165 |  | powerbal-cases | sim/tools/power_budget.py arc profile [SIM] (1.15) | computed, differs |
| Thruster module peak temperature in a campaign | 47.1 | degC | thermnet-cases | simulator measurement [SIM] (50.6 degC); limit 50 degC | computed, differs |
| Spacecraft dry mass, SpaceCDF export | 4.648 | kg | spacecdf-study | subsystems/prop.yaml:sc_dry_mass_kg | computed, differs |
| Propellant load, SpaceCDF export | 0.1 | kg | spacecdf-study | subsystems/prop.yaml:propellant_mass_kg | computed, differs |
| Simulator loader errors on the SpaceCDF export | 1 |  | spacecdf-study | smo_common.config loaders (strict) | computed, differs |
| Dry mass, weighed | 12.03 | kg | mfg-asbuilt | subsystems/prop.yaml:sc_dry_mass_kg | teaching, within 1 % |
