"""The former EOSAT-1 propulsion (LMP-103S blowdown module) as held constants.

prop.yaml carries an NPT30-I2-class iodine thruster since 4 December 2026
(docs/compliance/EOSAT1_IODINE_BASELINE.md); it has no pressurised tank. V2's pressure-system
worked examples (Chapter 9, the users' guide MEOP) teach with the former tank, whose values are
copied here from prop.yaml at commit 300f32c (the same values as S5 FORMER_MONOPROP). No V2
script reads a retired prop.yaml key.
"""
FORMER_PROP = {
    "propellant": "LMP-103S/ADN",
    "sc_dry_mass_kg": 12.0,
    "propellant_mass_kg": 0.400,
    "propellant_density_kg_m3": 1240.0,
    "tank_volume_cm3": 560.0,
    "tank_pressure_bol_bar": 22.0,
    "tank_pressure_eol_bar": 9.33,
    "thrust_bol_n": 0.33,
    "isp_bol_s": 220.0,
    "isp_eol_s": 196.0,
    "interlocks": {"tank_p_min_bar": 6.0, "tank_p_max_bar": 24.0, "prop_min_g": 5.0},
}
