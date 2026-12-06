"""Shared constants and EOSAT-1 configuration reader for the S5 Ch 9-16 analysis scripts.

Read-only access to sim/configs/eosat1/. Constants as NUMBERS.md (WGS-84 / IERS values).

Two propulsion models live here:
  * the live baseline, prop.yaml as configured since 4 December 2026: an NPT30-I2-class
    iodine gridded-ion thruster (prop_cfg(), iodine(), arc helpers);
  * the FORMER baseline, the LMP-103S (ADN) monopropellant blowdown module that EOSAT-1
    carried until 4 December 2026. Its values are held explicitly in FORMER_MONOPROP
    (copied from prop.yaml at commit 300f32c, before 5cc6af0; design note
    docs/compliance/EOSAT1_IODINE_BASELINE.md section 1) so that the chemical-propulsion
    teaching examples of Chapters 9-16 still run. No script reads a retired prop.yaml key.
"""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
VOL = HERE.parents[1]
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 398600.4418e9          # m^3/s^2
RE = 6378.137e3             # m
J2 = 1.08262668e-3
J3 = -2.53265649e-6
G0 = 9.80665                # m/s^2
OMEGA_E = 7.292115e-5       # rad/s
YEAR_S = 365.25 * 86400.0   # Julian year
SUN_RATE = 2 * math.pi / (365.2422 * 86400.0)   # rad/s


def load_yaml(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


def prop_cfg():
    return load_yaml("subsystems/prop.yaml")


def orbit_cfg():
    return load_yaml("orbit.yaml")


def tle_elements():
    o = orbit_cfg()
    l2 = o["tle_line2"]
    n_rev_day = float(l2[52:63])
    n = n_rev_day * 2 * math.pi / 86400.0
    a = (MU / n**2) ** (1 / 3)
    return {"n_rev_day": n_rev_day, "n": n, "a_kepler": a,
            "inc_deg": float(l2[8:16]), "ecc": float("0." + l2[26:33].strip()),
            "period_s": 86400.0 / n_rev_day}


def r_prop():
    """Radius convention of prop.yaml: r = R_E + 513 km (spherical)."""
    return RE + orbit_cfg()["altitude_km"] * 1e3


# ---------------------------------------------------------------- former baseline (monopropellant)
# prop.yaml before 5cc6af0 (git show 300f32c:sim/configs/eosat1/subsystems/prop.yaml).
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
    "thrust_offset_mm": 5.0,
    "valve_power_w": 2.0,
    "catbed_heater_w": 12.0,
    "module_dry_kg": 1.15,
    "interlocks": {"catbed_min_c": 180.0, "tank_p_min_bar": 6.0, "tank_p_max_bar": 24.0,
                   "prop_min_g": 5.0, "aocs_modes": [4, 5, 9], "att_err_max_deg": 2.0,
                   "soc_min_pct": 45.0, "min_phase": 6, "allow_eclipse_burn": False},
    "abort": {"att_err_max_deg": 2.0, "p_min_bar": 4.0, "catbed_max_c": 350.0,
              "t_burn_max_s": 300.0},
}


def former_prop():
    """The former monopropellant baseline as a prop.yaml-shaped dict (a copy; safe to edit)."""
    return copy.deepcopy(FORMER_MONOPROP)


# ---------------------------------------------------------------- live baseline (iodine EP)
ARC_S = 1200.0              # one 20-min firing arc per orbit (design note section 3.4)
STARTUP_LOSS_KG = 12e-6     # iodine lost before thrust on each start [PAPER: Rafalskyi 2021]
MDOT_TYP_KG_S = 0.07e-6     # typical mass flow [PAPER]
RATED_IMPULSE_NS = 5500.0   # [DATASHEET] NPT30-I2-1U
RATED_HOURS = 1500.0        # [PAPER] burn time corresponding to 5500 N s
QUAL_HOURS, QUAL_CYCLES = 120.0, 109   # [PAPER] ground qualification
NEUT_LIFE_H = 3600.0        # [PAPER] per filament neutraliser
ION_SPEED_M_S = 40e3        # [PAPER] approximate ion exhaust speed
UNIT_WET_KG = 1.2           # [DATASHEET]


def iodine(prop=None):
    """Live iodine baseline from prop.yaml: masses, N1 operating point and derived quantities."""
    p = prop_cfg() if prop is None else prop
    m_dry, m_p = p["sc_dry_mass_kg"], p["propellant_mass_kg"]
    F, isp, P = p["thrust_n"], p["isp_s"], p["firing_power_w"]
    m0 = m_dry + m_p
    ve = isp * G0
    return {"m_dry": m_dry, "m_p": m_p, "m0": m0, "m_res": p["residual_propellant_kg"],
            "F": F, "isp": isp, "ve": ve, "P": P, "mdot": F / ve, "accel": F / m0,
            "F_low": p["thrust_low_n"], "P_low": p["firing_power_low_w"],
            "offset_m": p["thrust_offset_mm"] * 1e-3, "P_heater": p["reservoir_heater_w"],
            "t_ign": p["ignition_time_s"], "P_ign": p["ignition_power_w"],
            "P_stby": p["ppu_standby_power_w"], "t_watchdog": p["abort"]["t_burn_max_s"]}


def sinc(x):
    return 1.0 if abs(x) < 1e-12 else math.sin(x) / x


def arc_half_angle(t_arc, period):
    """Half-angle phi (rad) of a firing arc of t_arc seconds on an orbit of the given period."""
    return math.pi * t_arc / period


def eta_apsis(phi):
    """Arc efficiency for an apsis-radius change from an arc of half-angle phi centred on the apsis."""
    return (1 + sinc(phi)) / 2


def eta_ecc(phi):
    """Arc efficiency for an eccentricity-vector change from an arc of half-angle phi."""
    return sinc(phi)


def blowdown_state(prop, m_p):
    """Isothermal blowdown of the former module: returns (P bar, Isp s, F N) at propellant mass m_p.

    Pass former_prop(); the live prop.yaml has no tank."""
    v_tank = prop["tank_volume_cm3"] * 1e-6
    rho = prop["propellant_density_kg_m3"]
    m0 = prop["propellant_mass_kg"]
    p0 = prop["tank_pressure_bol_bar"]
    v_ull0 = v_tank - m0 / rho
    p = p0 * v_ull0 / (v_tank - m_p / rho)
    pe = prop["tank_pressure_eol_bar"]
    isp = prop["isp_eol_s"] + (prop["isp_bol_s"] - prop["isp_eol_s"]) * (p - pe) / (p0 - pe)
    f = prop["thrust_bol_n"] * p / p0
    return p, isp, f


def spend(prop, m_p, dv, m_dry=None, dt=0.05):
    """Burn dv [m/s] from propellant state m_p with the former blowdown model; return (m_p_after, t_burn)."""
    m_dry = prop["sc_dry_mass_kg"] if m_dry is None else m_dry
    acc, t = 0.0, 0.0
    while acc < dv:
        p, isp, f = blowdown_state(prop, m_p)
        mdot = f / (isp * G0)
        m = m_dry + m_p
        step = f / m * dt
        if acc + step > dv:
            dt_last = (dv - acc) * m / f
            m_p -= mdot * dt_last
            t += dt_last
            acc = dv
            break
        acc += step
        m_p -= mdot * dt
        t += dt
        if m_p <= 0:
            return 0.0, t
    return m_p, t


def dump(name, data):
    out = HERE.parent / f"{name}_out.json"
    out.write_text(json.dumps(data, indent=2, sort_keys=False), encoding="utf-8")
    return out
