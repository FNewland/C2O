"""Shared constants and EOSAT-1 configuration reader for the S5 Ch 9-12 analysis scripts.

Read-only access to sim/configs/eosat1/. Constants as NUMBERS.md (WGS-84 / IERS values).
"""
from __future__ import annotations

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


def blowdown_state(prop, m_p):
    """Isothermal blowdown of prop.yaml: returns (P bar, Isp s, F N) at propellant mass m_p."""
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
    """Burn dv [m/s] from propellant state m_p with the blowdown model; return (m_p_after, t_burn)."""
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
