#!/usr/bin/env python3
"""S5 baseline check: the headline EOSAT-1 numbers the volume rests on.

Reads the frozen EOSAT-1 configuration (sim/configs/eosat1/) and computes:

  H1  Orbit from the TLE: Kepler semi-major axis, period, J2 sun-synchronous
      inclination for that orbit; checked by propagating the TLE with SGP4 for
      60 days and measuring the node drift against the Sun's 0.98565 deg/day.
  H2  Propulsion capability. Iodine baseline (prop.yaml since 2026-12-04): rocket
      equation at the constant design Isp; checked by integrating thrust and mass flow.
      H2_former: the former LMP-103S blowdown module (values held in ch09_common
      FORMER_MONOPROP): mean-Isp rocket equation, checked by integrating the blowdown.
  H3  Drag make-up delta-v per year at 513 km (design density of prop.yaml);
      checked by a numerical two-body + drag integration over 10 orbits.
  H4  End-of-life disposal burn (513 km -> 390 km perigee); checked by the
      small-burn linearisation and by numerically integrating the post-burn orbit.
  H5  Delta-v budget closure (prop.yaml lines) against H2, impulsive and as 20-min arcs.
  H6  Collision-avoidance along-track displacement from a small prograde burn;
      checked by numerical integration (two-body) of the burned and unburned orbits.

Run from anywhere:  python3 00_baseline_check.py  [--json out.json]
Dependencies: numpy, scipy, pyyaml, sgp4 (Vallado/Rhodes).
"""
from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]                       # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"

# Constants (WGS-84 / IERS values; the book's appendix of constants will match)
MU = 398600.4418          # km^3/s^2
RE = 6378.137             # km, equatorial radius (J2 formulae use this)
J2 = 1.08262668e-3
G0 = 9.80665              # m/s^2
SUN_RATE_DEG_DAY = 360.0 / 365.2422   # mean Sun motion in right ascension, 0.98565 deg/day


import sys as _sys
_sys.path.insert(0, str(HERE.parent))
import ch09_common as _C  # noqa: E402  (former-module values and arc helpers)


def load():
    orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    prop = yaml.safe_load((CFG / "subsystems" / "prop.yaml").read_text(encoding="utf-8"))
    aocs = yaml.safe_load((CFG / "subsystems" / "aocs.yaml").read_text(encoding="utf-8"))
    return orbit, prop, aocs


# ---------------------------------------------------------------- H1 orbit / SSO
def h1_orbit(orbit):
    l1, l2 = orbit["tle_line1"], orbit["tle_line2"]
    n_rev_day = float(l2[52:63])
    inc_tle = float(l2[8:16])
    ecc = float("0." + l2[26:33].strip())
    n = n_rev_day * 2 * math.pi / 86400.0
    a = (MU / n**2) ** (1 / 3)
    period_min = 1440.0 / n_rev_day
    # J2 secular node rate for circular orbit, solve for i that matches the Sun
    target = math.radians(SUN_RATE_DEG_DAY) / 86400.0
    cos_i = -target / (1.5 * n * J2 * (RE / a) ** 2 / (1 - ecc**2) ** 2)
    i_sso = math.degrees(math.acos(cos_i))
    node_rate_tle_inc = (-1.5 * n * J2 * (RE / a) ** 2 * math.cos(math.radians(inc_tle))
                         / (1 - ecc**2) ** 2) * 86400 * 180 / math.pi

    # Independent check: SGP4 propagation, osculating node from h = r x v,
    # least-squares slope over 60 days sampled once per orbit at the same
    # argument of latitude (ascending equator crossing approximated by daily
    # samples averaged over one orbit to remove short-period terms).
    sat = Satrec.twoline2rv(l1, l2)
    t0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
    days, nodes = [], []
    for d in range(0, 61):
        acc = []
        for k in range(0, 95):                      # one orbit at 1-min steps
            t = t0 + timedelta(days=d, minutes=k)
            jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second)
            e, r, v = sat.sgp4(jd, fr)
            h = np.cross(r, v)
            raan = math.atan2(h[0], -h[1])
            acc.append(raan)
        nodes.append(math.degrees(np.unwrap(acc).mean()))
        days.append(d)
    nodes = np.unwrap(np.radians(nodes))
    slope = math.degrees(np.polyfit(days, nodes, 1)[0])
    return {
        "mean_motion_rev_day": n_rev_day,
        "a_kepler_km": a,
        "alt_above_equatorial_radius_km": a - RE,
        "period_min": period_min,
        "inclination_tle_deg": inc_tle,
        "i_sso_J2_kepler_a_deg": i_sso,
        "node_rate_J2_at_tle_inc_deg_day": node_rate_tle_inc,
        "node_rate_sgp4_60d_deg_day": slope,
        "sun_rate_deg_day": SUN_RATE_DEG_DAY,
        "ltan_drift_sgp4_min_per_year": (slope - SUN_RATE_DEG_DAY) * 365.25 * 4.0,
    }


# ---------------------------------------------------------- H2 propulsion capability
def h2_iodine(prop):
    """Iodine baseline: constant thrust and Isp; rocket equation, checked by integration."""
    m_dry, m_p0 = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    F, isp = prop["thrust_n"], prop["isp_s"]
    c = isp * G0
    dv = c * math.log((m_dry + m_p0) / m_dry)
    # independent route: quadrature of dv = (F/m) dt by the midpoint rule in 600 s steps
    m, t, dv_num, dt = m_dry + m_p0, 0.0, 0.0, 600.0
    mdot = F / c
    while m - mdot * dt > m_dry:
        dv_num += F / (m - 0.5 * mdot * dt) * dt; m -= mdot * dt; t += dt
    dt_last = (m - m_dry) / mdot
    dv_num += F / (m - 0.5 * mdot * dt_last) * dt_last; t += dt_last
    return {"isp_s": isp, "thrust_n": F, "dv_rocket_eq_m_s": dv, "dv_integrated_m_s": dv_num,
            "total_impulse_n_s": m_p0 * c, "total_firing_time_h": t / 3600,
            "dv_above_residual_m_s": c * math.log((m_dry + m_p0) / (m_dry + prop["residual_propellant_kg"])),
            "wet_mass_kg": m_dry + m_p0}


def blowdown_state(prop, m_p):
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


def h2_capability(prop):
    m_dry = prop["sc_dry_mass_kg"]
    m_p0 = prop["propellant_mass_kg"]
    isp_mean = 0.5 * (prop["isp_bol_s"] + prop["isp_eol_s"])
    dv_mean = isp_mean * G0 * math.log((m_dry + m_p0) / m_dry)
    dv_bol = prop["isp_bol_s"] * G0 * math.log((m_dry + m_p0) / m_dry)
    dv_eol = prop["isp_eol_s"] * G0 * math.log((m_dry + m_p0) / m_dry)
    # Independent route: integrate dv = (F/m) dt with mdot = F/(Isp g0)
    m_p, dv, t, dt = m_p0, 0.0, 0.0, 0.5
    while m_p > 1e-6:
        p, isp, f = blowdown_state(prop, m_p)
        mdot = f / (isp * G0)
        dm = min(mdot * dt, m_p)
        dv += isp * G0 * math.log((m_dry + m_p) / (m_dry + m_p - dm))
        m_p -= dm
        t += dm / mdot
    p_end, _, _ = blowdown_state(prop, 0.0)
    return {
        "isp_mean_s": isp_mean,
        "dv_mean_isp_m_s": dv_mean,
        "dv_bol_isp_m_s": dv_bol,
        "dv_eol_isp_m_s": dv_eol,
        "dv_blowdown_integrated_m_s": dv,
        "total_burn_time_s": t,
        "p_end_bar": p_end,
        "total_impulse_mean_isp_n_s": m_p0 * isp_mean * G0,
    }


# ---------------------------------------------------------------- H3 drag make-up
def two_body_drag(t, y, bc_kg_m2, rho_kg_m3):
    r = y[:3]
    v = y[3:]
    rn = np.linalg.norm(r)
    acc = -MU * r / rn**3
    if bc_kg_m2:
        vm = np.linalg.norm(v) * 1e3           # m/s (atmosphere co-rotation ignored)
        a_d = 0.5 * rho_kg_m3 * vm**2 / bc_kg_m2   # m/s^2
        acc = acc - a_d * 1e-3 * v / np.linalg.norm(v)
    return np.concatenate([v, acc])


def h3_drag(prop):
    # Design-case inputs quoted in prop.yaml (comment block, "dV budget")
    rho = 6.45e-13      # kg/m^3, F10.7 ~150 design case (prop.yaml)
    bc = 77.9           # kg/m^2 (prop.yaml / manual 07_orbit_ops.md)
    a = RE + 513.0
    v = math.sqrt(MU / a) * 1e3
    a_d = rho * v**2 / (2 * bc)
    dv_yr = a_d * 365.25 * 86400
    # Independent: integrate 10 orbits with drag, measure da, convert to the
    # tangential dv that would restore it: dv = (v / (2a)) * |da|
    y0 = np.array([a, 0, 0, 0, math.sqrt(MU / a), 0])
    T = 2 * math.pi * math.sqrt(a**3 / MU)
    sol = solve_ivp(two_body_drag, (0, 10 * T), y0, args=(bc, rho), rtol=1e-11, atol=1e-9,
                    dense_output=False)
    rf, vf = sol.y[:3, -1], sol.y[3:, -1]
    eps = np.dot(vf, vf) / 2 - MU / np.linalg.norm(rf)
    a_f = -MU / (2 * eps)
    da_km = a_f - a
    dv_10 = (v / (2 * a)) * abs(da_km)          # m/s over 10 orbits
    dv_yr_num = dv_10 * (365.25 * 86400) / (10 * T)
    return {
        "rho_design_kg_m3": rho, "ballistic_coeff_kg_m2": bc, "v_circ_m_s": v,
        "a_drag_m_s2": a_d, "dv_per_year_m_s": dv_yr,
        "da_10_orbits_m": da_km * 1e3, "dv_per_year_numerical_m_s": dv_yr_num,
        "drag_area_implied_m2_dry": prop["sc_dry_mass_kg"] / (2.2 * bc),   # 12.0 kg allocation, unchanged
    }


def h3b_drag_area_from_geometry(prop, drag):
    """Consistency check (not a headline number): ram-facing area from geometry.yaml.

    Body +X face (Y x Z) plus the two deployed wings, whose normal rotates in the
    X-Z plane while the single-axis drive tracks the Sun once per orbit, so the
    orbit-mean projected wing area along velocity is A_wing * 2/pi. Edge-on
    (feathered) wings are the lower bound.
    """
    geo = yaml.safe_load((CFG / "geometry.yaml").read_text(encoding="utf-8"))
    bx, by, bz = geo["bus"]["size_m"]
    a_body = by * bz
    a_wings = sum(w["panels"] * w["panel_size_m"][0] * w["panel_size_m"][1]
                  for w in geo["wings"])
    a_track = a_body + a_wings * 2 / math.pi
    a_ram = a_body + a_wings
    m = 12.40   # the wet mass on which the series defined the geometric B (S5-DR-04); the iodine
    #            wet mass 12.378 kg would lower B by 0.2 %, inside the rounding of 21.3 kg/m2
    out = {"body_ram_face_m2": a_body, "wing_area_total_m2": a_wings,
           "area_tracking_mean_m2": a_track, "area_wings_face_on_m2": a_ram,
           "area_feathered_m2": a_body}
    for k in ("area_tracking_mean_m2", "area_feathered_m2"):
        bc = m / (2.2 * out[k])
        out[k.replace("area", "B") .replace("_m2", "_kg_m2")] = bc
        out[k.replace("area", "dv_per_year").replace("_m2", "_m_s")] = (
            drag["dv_per_year_m_s"] * drag["ballistic_coeff_kg_m2"] / bc)
    return out


# ---------------------------------------------------------------- H4 disposal burn
def h4_disposal():
    r1 = RE + 513.0
    rp = RE + 390.0
    v1 = math.sqrt(MU / r1)
    v_after = math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))
    dv = (v1 - v_after) * 1e3
    dv_lin = v1 * 1e3 * (r1 - rp) / (4 * r1)      # small-burn limit: dv ~ v dr / (4a)
    # Numerical check: integrate one orbit after an impulsive retrograde burn
    y0 = np.array([r1, 0, 0, 0, v1 - dv / 1e3, 0])
    T = 2 * math.pi * math.sqrt(((r1 + rp) / 2) ** 3 / MU)
    sol = solve_ivp(two_body_drag, (0, 1.05 * T), y0, args=(0.0, 0.0), rtol=1e-12,
                    atol=1e-10, max_step=5.0)
    rmin = np.min(np.linalg.norm(sol.y[:3], axis=0)) - RE
    return {"dv_disposal_m_s": dv, "dv_linearised_m_s": dv_lin,
            "perigee_alt_numerical_km": rmin, "burns_of_5p72_m_s": dv / 5.72}


# ---------------------------------------------------------------- H5 budget closure
def h5_budget(cap, drag):
    lines = {
        "drag make-up 2 yr": 2 * drag["dv_per_year_m_s"],
        "SMA/LTAN biasing": 3.0, "CAM (6 events)": 0.6, "commissioning/cal": 1.0,
        "eccentricity control": 1.5, "disposal 513->390 km": None,
    }
    return lines


# ---------------------------------------------------------------- H6 CAM sizing
def h6_cam(a, target_sep_m=500.0):
    # a: Kepler semi-major axis from the TLE mean motion (H1), so T = 94.49 min
    n = math.sqrt(MU / a**3)
    T = 2 * math.pi / n
    dv_1orbit = target_sep_m / (3 * T)               # m/s, |dy| = 3 dv t at t = kT
    # Numerical: burn dv prograde, integrate both orbits one period, separation
    v = math.sqrt(MU / a)
    ya = np.array([a, 0, 0, 0, v, 0])
    yb = np.array([a, 0, 0, 0, v + dv_1orbit / 1e3, 0])
    kw = dict(rtol=1e-13, atol=1e-11, max_step=10.0)
    sa = solve_ivp(two_body_drag, (0, T), ya, args=(0.0, 0.0), **kw)
    sb = solve_ivp(two_body_drag, (0, T), yb, args=(0.0, 0.0), **kw)
    sep = np.linalg.norm(sa.y[:3, -1] - sb.y[:3, -1]) * 1e3
    return {"period_s": T, "dv_for_500m_one_orbit_mm_s": dv_1orbit * 1e3,
            "separation_numerical_m": sep,
            "firing_time_iodine_s": dv_1orbit * 12.378 / 0.0008,
            "burn_time_former_bol_thrust_s": dv_1orbit * 12.4 / 0.33}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    orbit, prop, aocs = load()
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    out["H1_orbit"] = h1_orbit(orbit)
    out["H2_capability"] = h2_iodine(prop)
    out["H2_former"] = h2_capability(_C.former_prop())
    out["H3_drag"] = h3_drag(prop)
    out["H3b_area_check"] = h3b_drag_area_from_geometry(prop, out["H3_drag"])
    out["H4_disposal"] = h4_disposal()
    lines = h5_budget(out["H2_capability"], out["H3_drag"])
    lines["disposal 513->390 km"] = out["H4_disposal"]["dv_disposal_m_s"]
    det = sum(lines.values())
    # prop.yaml convention: 5 % ECSS margin on the deterministic subtotal, then
    # a 10 % ops/dispersion reserve on (subtotal + margin): 55.5 -> 58.3 -> 64.1
    total = det * 1.05 * 1.10
    cap_m = out["H2_former"]["dv_mean_isp_m_s"]
    cap_b = out["H2_former"]["dv_blowdown_integrated_m_s"]
    tle_T = 86400.0 / out["H1_orbit"]["mean_motion_rev_day"]
    phi = _C.arc_half_angle(_C.ARC_S, tle_T)
    lt = dict(lines)
    lt["eccentricity control"] = lines["eccentricity control"] / _C.eta_ecc(phi)
    lt["disposal 513->390 km"] = lines["disposal 513->390 km"] / _C.eta_apsis(phi)
    total_lt = sum(lt.values()) * 1.05 * 1.10
    cap_io = out["H2_capability"]["dv_rocket_eq_m_s"]
    out["H5_budget"] = {"lines_m_s": lines, "deterministic_m_s": det,
                        "with_5pc_margin_and_10pc_reserve_m_s": total,
                        "lines_as_arcs_m_s": lt, "total_as_arcs_m_s": total_lt,
                        "margin_iodine_full_load_m_s": cap_io - total_lt,
                        "prop_yaml_total_m_s": 65.76,
                        "former_margin_vs_mean_isp_m_s": cap_m - total,
                        "former_margin_vs_blowdown_m_s": cap_b - total,
                        "former_prop_yaml_total_m_s": 64.1}
    out["H6_cam"] = h6_cam(out["H1_orbit"]["a_kepler_km"])
    out["gps_noise_model"] = {"sigma_pos_m_at_pdop_1p8": 5.0 * 1.8,
                              "sigma_vel_m_s_at_pdop_1p8": 0.05 * 1.8,
                              "source": "aocs_basic._publish_gps_pvt (5 m x PDOP, 0.05 m/s x PDOP)"}
    txt = json.dumps(out, indent=2, default=float)
    print(txt)
    if args.json:
        args.json.write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
