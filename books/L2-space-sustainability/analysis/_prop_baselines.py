"""EOSAT-1 propulsion for L2: the live iodine baseline and the former monopropellant.

The series moved EOSAT-1 from an LMP-103S/ADN blowdown module to an NPT30-I2-class
iodine gridded-ion thruster on 4 December 2026 (docs/compliance/EOSAT1_IODINE_BASELINE.md).
The live values are read from sim/configs/eosat1/subsystems/prop.yaml. The former values
are held here as named constants, copied from prop.yaml at commit 300f32c (the same
values as S5 analysis/ch09_common.py FORMER_MONOPROP), so that L2's worked examples that
teach with a blowdown tank still run. No script reads a retired prop.yaml key.
"""
from __future__ import annotations

import math

G0 = 9.80665
MU = 398600.4418e9
RE = 6378.137e3

FORMER_MONOPROP = {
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
    "catbed_preheat_min": 20.0,
    "prop_min_g": 5.0,
    "active_phase_use_kg": 0.145,
}

# Live-baseline constants that prop.yaml states in comments or that S5 derives.
ARC_S = 1200.0                 # one 20-min arc per orbit (design note section 3.4)
ARC_PER_DAY = 15.24            # orbits per day at 513 km (TLE period 5669.3 s)
SIM_MG_PER_ARC = 213.0         # simulator iodine per arc incl. start and cool-down (S5 Ch 10)
ACTIVE_PHASE_DV = 24.64        # m/s flown before disposal (S5 Ch 10 budget, as arcs)
REQUIRED_2YR_DV = 65.76        # prop.yaml dV BUDGET total
SUBTOTAL_2YR_DV = 56.93        # prop.yaml deterministic subtotal
RESERVE_POLICY_DV = 40.0       # prop.yaml policy: dv_remaining >= 40 m/s from mid-mission
RESERVE_POLICY_H = 170.0       # and 170 h of firing life
RESERVE_POLICY_STARTS = 500    # and 500 cycles
QUAL_CYCLES = 109              # published ground qualification [PAPER]
MISSION_STARTS = 848           # S5 Ch 10 (S5-DR-16)


def live(prop: dict) -> dict:
    """Derived iodine numbers from a live prop.yaml dict."""
    m_dry = float(prop["sc_dry_mass_kg"])
    m_p = float(prop["propellant_mass_kg"])
    m_wet = m_dry + m_p
    F = float(prop["thrust_n"])
    isp = float(prop["isp_s"])
    dv_arc = F / m_wet * ARC_S
    phi = math.pi * ARC_S / (86400.0 / ARC_PER_DAY)          # half-angle of the arc, rad
    eta_apsis = (1 + math.sin(phi) / phi) / 2
    cap = isp * G0 * math.log(m_wet / m_dry)
    m_before_disp = m_wet * math.exp(-ACTIVE_PHASE_DV / (isp * G0))
    return {"m_dry": m_dry, "m_p": m_p, "m_wet": m_wet, "F": F, "isp": isp,
            "dv_arc": dv_arc, "phi_deg": math.degrees(phi), "eta_apsis": eta_apsis,
            "capability": cap, "m_before_disposal": m_before_disp,
            "residual_kg": float(prop["residual_propellant_kg"]),
            "prop_min_g": float(prop["interlocks"]["prop_min_g"])}


def disposal_as_arcs(prop: dict, dv_imp: float) -> dict:
    """An impulsive perigee-lowering dv flown as 20-min arcs centred on apogee."""
    L = live(prop)
    dv_arcs = dv_imp / L["eta_apsis"]
    arcs = dv_arcs / L["dv_arc"]
    m_rocket = L["m_before_disposal"] * (1 - math.exp(-dv_arcs / (L["isp"] * G0)))
    return {"dv_arcs_m_s": round(dv_arcs, 2), "arcs": round(arcs, 1),
            "days": round(arcs / ARC_PER_DAY, 1),
            "firing_h": round(arcs * ARC_S / 3600.0, 1),
            "iodine_g_rocket": round(1e3 * m_rocket, 1),
            "iodine_g_sim": round(arcs * SIM_MG_PER_ARC / 1e3, 1)}


def former_disposal_propellant(dv: float, isp: float) -> float:
    """Former module: rocket equation from 12.40 - 0.145 = 12.255 kg."""
    f = FORMER_MONOPROP
    m0 = f["sc_dry_mass_kg"] + f["propellant_mass_kg"] - f["active_phase_use_kg"]
    return m0 * (1 - math.exp(-dv / (isp * G0)))
