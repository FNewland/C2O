"""The former EOSAT-1 propulsion (LMP-103S blowdown module) as held constants.

prop.yaml carries an NPT30-I2-class iodine gridded-ion thruster since 4 December 2026
(docs/compliance/EOSAT1_IODINE_BASELINE.md), and D2's scripts compute on it. A few passages show
the former design on purpose: the history of EOSAT-1's configuration in Chapters 1 and 6 (the
disposal requirement added at SRR and ECR-005, both decided while the monopropellant module was the
baseline), the tailoring example of Chapter 3 and the technology-readiness comparison of Chapter 12.
Those scripts read the former values from here. They were copied from prop.yaml at commit 300f32c
(the same as S5 FORMER_MONOPROP). No script reads a retired prop.yaml key.
"""
FORMER_PROP = {
    "propellant": "LMP-103S/ADN",
    "propellant_mass_kg": 0.400,
    "propellant_density_kg_m3": 1240.0,
    "tank_volume_cm3": 560.0,
    "tank_pressure_bol_bar": 22.0,
    "tank_pressure_eol_bar": 9.33,
    "thrust_bol_n": 0.33,
    "isp_bol_s": 220.0,
    "isp_eol_s": 196.0,
}
FORMER_INTERLOCKS = {"tank_p_min_bar": 6.0, "tank_p_max_bar": 24.0, "prop_min_g": 5.0}

# Mean of the blowdown specific impulse (220 -> 196 s), the value the former budget used.
FORMER_ISP_MEAN_S = 208.0

# The former impulsive dV lines (m/s), as prop.yaml printed them on 2026-10-30, and the
# capability prop.yaml quoted from the blowdown-integrated Isp(P) curve.
FORMER_DV_LINES = {
    "calculated": {"disposal_513_to_390": 34.3, "sma_ltan_biasing": 3.0, "cam_6_events": 0.6,
                   "commissioning_cal": 1.0},
    "orbit_maintenance": {"drag_makeup_2yr": 15.1, "eccentricity_control": 1.5},
}
FORMER_CAP_BLOWDOWN = 65.8
FORMER_RESERVE_DV = 38.0

# tcs.yaml propulsion-node capacitance of the former module (J/K), from which D2 derived the
# 1.15 kg dry module mass; tcs.yaml now gives 600 J/K (body) and 200 J/K (reservoir).
FORMER_PROP_NODE_CAPACITANCE = 1830.0
FORMER_MODULE_DRY_KG = (FORMER_PROP_NODE_CAPACITANCE - 0.400 * 2000.0) / 896.0


def overlay(prop: dict) -> dict:
    """prop.yaml dict with the former module's values laid over it (a copy)."""
    out = dict(prop)
    out.update(FORMER_PROP)
    il = dict(out.get("interlocks", {}))
    il.update(FORMER_INTERLOCKS)
    out["interlocks"] = il
    return out
