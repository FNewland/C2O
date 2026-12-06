#!/usr/bin/env python3
"""L2 Space Sustainability -- baseline check of the EOSAT-1 numbers the volume rests on.

Loads the frozen EOSAT-1 configuration (sim/configs/eosat1/) and recomputes six headline
numbers, each with an independent check:

  H1  Natural orbital lifetime from 513 km (mean solar activity / solar minimum)
  H2  Disposal delta-V to lower the perigee from 513 km to 390 km
  H3  Residual lifetime of the 513 x 390 km disposal orbit (mean / solar minimum)
  H4  Share of the delta-V budget and of the propellant load taken by disposal
  H5  Drag make-up delta-V per year at 513 km (design case)
  H6  Area-time product (exposed cross-section x years in orbit) before and after disposal,
      a simple environmental-footprint proxy used in Chapters 8-9

Method and density model follow subsystems/prop.yaml exactly: circular-orbit decay
da/dt = -rho*sqrt(mu*a)/B, B = m/(C_D*A) = 77.9 kg/m2, integrated to 120 km; orbit-averaged
Gauss equations for a and e under tangential drag for the eccentric disposal orbit;
density = CIRA-72 exponential atmosphere as tabulated by Vallado (Fundamentals of
Astrodynamics and Applications, 4th ed., Table 8-4) for mean activity, x0.35 for solar
minimum. Vallado's table is further reading (closed); the coefficients are physical data.

Usage:  python3 00_baseline_check.py [--json]
Only stdlib + numpy/scipy/pyyaml. Paths are resolved relative to this file.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                      # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 398600.4418e9        # m^3/s^2 (prop.yaml)
RE = 6378.137e3           # m, WGS-84 equatorial radius (altitudes above it, as prop.yaml)
G0 = 9.80665              # m/s^2
YEAR = 365.25 * 86400.0
SOLMIN = 0.35             # prop.yaml: solar-minimum scaling of the CIRA-72 mean table
DESIGN = 1.136            # prop.yaml: F10.7 ~150 design case for drag make-up
H_STOP = 120e3            # m, re-entry altitude used in prop.yaml

# CIRA-72 exponential atmosphere (base altitude km, base density kg/m3, scale height km)
CIRA72 = [
    (0, 1.225, 7.249), (25, 3.899e-2, 6.349), (30, 1.774e-2, 6.682), (40, 3.972e-3, 7.554),
    (50, 1.057e-3, 8.382), (60, 3.206e-4, 7.714), (70, 8.770e-5, 6.549), (80, 1.905e-5, 5.799),
    (90, 3.396e-6, 5.382), (100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
    (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523),
    (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546),
    (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
    (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
    (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05),
    (1000, 3.019e-15, 268.00),
]
_H0 = np.array([r[0] for r in CIRA72]) * 1e3
_R0 = np.array([r[1] for r in CIRA72])
_HS = np.array([r[2] for r in CIRA72]) * 1e3


def rho(h_m, scale=1.0):
    """CIRA-72 exponential density at geometric altitude h (m), times `scale`."""
    h = np.clip(np.asarray(h_m, dtype=float), 0.0, 1.0e6)
    i = np.clip(np.searchsorted(_H0, h, side="right") - 1, 0, len(_H0) - 1)
    return scale * _R0[i] * np.exp(-(h - _H0[i]) / _HS[i])


def load(name):
    with open(CFG / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


# ---------------------------------------------------------------- lifetime models
def lifetime_circular(h0_m, B, scale):
    """Circular decay da/dt = -rho sqrt(mu a)/B from h0 to H_STOP. Returns years."""
    def f(t, y):
        a = max(y[0], RE + 50e3)
        return [-float(rho(a - RE, scale)) * math.sqrt(MU * a) / B]

    def hit(t, y):
        return y[0] - (RE + H_STOP)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, 300 * YEAR), [RE + h0_m], events=hit, rtol=1e-8, atol=1.0,
                    max_step=5 * 86400.0)
    return sol.t_events[0][0] / YEAR if sol.t_events[0].size else float("inf")


def lifetime_circular_quadrature(h0_m, B, scale, n=20000):
    """Independent route: t = integral da / |da/dt| by trapezoid quadrature."""
    a = np.linspace(RE + H_STOP, RE + h0_m, n)
    integrand = B / (rho(a - RE, scale) * np.sqrt(MU * a))
    return np.trapezoid(integrand, a) / YEAR


_EG = np.linspace(0.0, 2 * np.pi, 721)[:-1]       # eccentric anomaly grid for averaging


def _avg_rates(a, e, B, scale):
    """Orbit-averaged da/dt, de/dt (time average) under tangential drag a_T = -rho v^2/(2B)."""
    cosE = np.cos(_EG)
    r = a * (1 - e * cosE)
    v2 = MU * (2.0 / r - 1.0 / a)
    v = np.sqrt(v2)
    aT = -rho(r - RE, scale) * v2 / (2.0 * B)
    cosf = (cosE - e) / (1 - e * cosE)
    w = 1 - e * cosE                              # dM = (1 - e cosE) dE
    dadt = 2 * a * a * v * aT / MU
    dedt = 2 * (e + cosf) * aT / v
    return np.mean(dadt * w), np.mean(dedt * w)


def lifetime_eccentric(ha_m, hp_m, B, scale):
    """Orbit-averaged Gauss integration from (apogee, perigee) until perigee < H_STOP."""
    ra, rp = RE + ha_m, RE + hp_m
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)

    def f(t, y):
        a, e = max(y[0], RE + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = _avg_rates(a, max(e, 0.0), B, scale)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (RE + H_STOP)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, 300 * YEAR), [a0, e0], events=hit, rtol=1e-7, atol=[1.0, 1e-9],
                    max_step=2 * 86400.0)
    return sol.t_events[0][0] / YEAR if sol.t_events[0].size else float("inf")


# ---------------------------------------------------------------- main
def main():
    orbit, mission, prop, geom = (load("orbit.yaml"), load("mission.yaml"),
                                  load("subsystems/prop.yaml"), load("geometry.yaml"))
    aocs = load("subsystems/aocs.yaml")

    h0 = float(orbit["altitude_km"]) * 1e3
    assert float(mission["orbit"]["altitude_km"]) == orbit["altitude_km"]
    m_dry = float(prop["sc_dry_mass_kg"])
    m_prop = float(prop["propellant_mass_kg"])
    isp = float(prop["isp_s"])
    cd = float(aocs["disturbances"]["cd"])
    # Drag area: manual/07_orbit_ops.md gives ~0.07 m2 with C_D 2.2 for B = 77.9 kg/m2
    # (dry mass). aocs.yaml disturbances.drag_area_m2 = 0.06 is a 450-km-era value; see
    # NUMBERS.md note N-1. B itself is quoted in prop.yaml and is used as the input.
    B = 77.9
    A_drag_manual = 0.07
    B_check = m_dry / (cd * A_drag_manual)
    hp_disp = 390e3

    out = {"inputs": {
        "altitude_km (orbit.yaml altitude_km)": h0 / 1e3,
        "inclination_deg (orbit.yaml)": orbit["inclination_deg"],
        "dry_mass_kg (prop.yaml sc_dry_mass_kg)": m_dry,
        "propellant_kg (prop.yaml propellant_mass_kg)": m_prop,
        "isp_s (prop.yaml)": isp,
        "thrust_n (prop.yaml)": float(prop["thrust_n"]),
        "C_D (aocs.yaml disturbances.cd)": cd,
        "B_kg_m2 (prop.yaml comment)": B,
        "drag_area_m2 (manual 07_orbit_ops.md)": A_drag_manual,
        "drag_area_m2 (aocs.yaml disturbances.drag_area_m2)": aocs["disturbances"]["drag_area_m2"],
        "bus_size_m (geometry.yaml)": geom["bus"]["size_m"],
        "disposal_perigee_km (prop.yaml comment)": hp_disp / 1e3,
    }}
    res = {}

    # H1 natural lifetime
    L_mean = lifetime_circular(h0, B, 1.0)
    L_min = lifetime_circular(h0, B, SOLMIN)
    res["H1"] = {
        "natural_lifetime_mean_yr": round(L_mean, 2),
        "natural_lifetime_solmin_yr": round(L_min, 2),
        "check_quadrature_mean_yr": round(lifetime_circular_quadrature(h0, B, 1.0), 2),
        "check_quadrature_solmin_yr": round(lifetime_circular_quadrature(h0, B, SOLMIN), 2),
        "check_ratio_solmin_over_mean": round(L_min / L_mean, 3),
        "config_values_yr": [5.0, 14.2],
        "check_B_from_mass_area": round(B_check, 1),
        "check_eccentric_solver_e0_mean_yr": round(lifetime_eccentric(h0, h0, B, 1.0), 2),
    }

    # H2 disposal delta-V (prop.yaml formula)
    r1, rp = RE + h0, RE + hp_disp
    dv = math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))
    # independent check: vis-viva small-change approximation dv ~ v/4 * (dr_p / r)
    v1 = math.sqrt(MU / r1)
    dv_lin = v1 * (r1 - rp) / (4 * r1)
    res["H2"] = {
        "disposal_dv_m_s": round(dv, 2),
        "check_linearised_m_s": round(dv_lin, 2),
        "check_perigee_sensitivity_km_per_m_s": round((h0 - hp_disp) / 1e3 / dv, 2),
        "config_value_m_s": 34.3,
        "six_burns_each_m_s": round(dv / 6, 2),
    }

    # H3 residual lifetime of the disposal orbit
    Lr_mean = lifetime_eccentric(h0, hp_disp, B, 1.0)
    Lr_min = lifetime_eccentric(h0, hp_disp, B, SOLMIN)
    # bracket check: circular at 390 km (shorter) and circular at mean altitude 451.5 km
    res["H3"] = {
        "residual_lifetime_mean_yr": round(Lr_mean, 2),
        "residual_lifetime_solmin_yr": round(Lr_min, 2),
        "check_lower_bracket_circ390_mean_yr": round(lifetime_circular(hp_disp, B, 1.0), 2),
        "check_upper_bracket_circ_mean_alt_mean_yr": round(
            lifetime_circular((h0 + hp_disp) / 2, B, 1.0), 2),
        "config_values_yr": [1.5, 4.2],
        "margin_vs_5yr_at_solmin_pct": round(100 * (5.0 - Lr_min) / 5.0, 1),
    }

    # H4 delta-V budget share and propellant (iodine baseline since 2026-12-04).
    # The disposal is flown as 20-min arcs centred on apogee: dv_arcs = dv / eta_apsis.
    # Former monopropellant values are kept under "former" (held constants, _prop_baselines).
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _prop_baselines import live, disposal_as_arcs, former_disposal_propellant, \
        FORMER_MONOPROP as FM, RESERVE_POLICY_DV, REQUIRED_2YR_DV
    L = live(prop)
    m_wet = L["m_wet"]
    arcs = disposal_as_arcs(prop, dv)
    f_wet = FM["sc_dry_mass_kg"] + FM["propellant_mass_kg"]
    f_cap = 0.5 * (FM["isp_bol_s"] + FM["isp_eol_s"]) * G0 * math.log(f_wet / FM["sc_dry_mass_kg"])
    res["H4"] = {
        "wet_mass_kg": round(m_wet, 3),
        "dv_capability_m_s": round(L["capability"], 1),
        "dv_per_arc_m_s": round(L["dv_arc"], 4),
        "eta_apsis": round(L["eta_apsis"], 3),
        "disposal_as_arcs": arcs,
        "disposal_share_of_capability_pct": round(100 * arcs["dv_arcs_m_s"] / L["capability"], 1),
        "disposal_share_of_required_pct": round(100 * arcs["dv_arcs_m_s"] / REQUIRED_2YR_DV, 1),
        "reserve_policy_m_s": RESERVE_POLICY_DV,
        "check_reserve_1p1_dv_arcs": round(1.1 * arcs["dv_arcs_m_s"], 2),
        "config_values": "354 m/s capability; 35.60 m/s disposal as ~460 arcs; 40 m/s reserve",
        "former": {
            "dv_capability_mean_isp_m_s": round(f_cap, 1),
            "disposal_share_of_capability_pct": round(100 * dv / f_cap, 1),
            "disposal_propellant_kg_isp196": round(former_disposal_propellant(dv, 196.0), 3),
            "disposal_propellant_kg_isp205": round(former_disposal_propellant(dv, 205.0), 3),
            "reserve_policy_m_s": 38.0,
        },
    }

    # H5 drag make-up per year (design case)
    v = math.sqrt(MU / r1)
    rho_d = float(rho(h0, DESIGN))
    aD = rho_d * v * v / (2 * B)
    res["H5"] = {
        "rho_design_kg_m3": float(f"{rho_d:.3e}"),
        "v_m_s": round(v, 0),
        "drag_accel_m_s2": float(f"{aD:.3e}"),
        "dragmakeup_m_s_per_yr": round(aD * YEAR, 2),
        "check_from_decay_rate": round(  # dv/dt = (v/2a)|da/dt| for circular orbit
            (v / (2 * r1)) * rho_d * math.sqrt(MU * r1) / B * YEAR, 2),
        "config_value_m_s_per_yr": 7.6,
    }

    # H6 area-time product (cross-section x years), footprint proxy
    mission_yr = 2.0  # active phase, prop.yaml dV budget
    A = A_drag_manual
    atp = {k: round(float(A * (mission_yr + L)), 3) for k, L in
           {"natural_mean": L_mean, "natural_solmin": L_min,
            "disposal_mean": Lr_mean, "disposal_solmin": Lr_min}.items()}
    res["H6"] = {
        "area_m2": A,
        "active_phase_yr": mission_yr,
        "area_time_m2_yr": atp,
        "reduction_factor_solmin": round(atp["natural_solmin"] / atp["disposal_solmin"], 2),
        "reduction_factor_mean": round(atp["natural_mean"] / atp["disposal_mean"], 2),
        "post_mission_reduction_factor_solmin": round(L_min / Lr_min, 2),
    }

    # S1 (supplementary) tumbling-average cross-section after passivation, and its effect
    # on the residual lifetime. Cauchy's theorem: mean projected area of a convex body =
    # surface area / 4; a thin plate (wing panel, one side area Ap) averages Ap / 2.
    bx, by, bz = geom["bus"]["size_m"]
    S_bus = 2 * (bx * by + bx * bz + by * bz)
    A_wings_one_side = sum(w["panels"] * w["panel_size_m"][0] * w["panel_size_m"][1]
                           for w in geom["wings"])
    A_tumble = S_bus / 4 + A_wings_one_side / 2
    B_tumble = m_dry / (cd * A_tumble)
    # independent check: average of the three principal bus projections (box, random
    # orientation) = (Ax + Ay + Az)/2 = S_bus/4, identical by construction; second check
    # by Monte Carlo over random orientations of the box + wing plates
    rng = np.random.default_rng(1)
    u = rng.normal(size=(200000, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
    # deployed wings: cell normal +X at drive angle 0 (geometry.yaml array_drive), so |u_x|
    proj = (by * bz * np.abs(u[:, 0]) + bx * bz * np.abs(u[:, 1]) + bx * by * np.abs(u[:, 2])
            + A_wings_one_side * np.abs(u[:, 0]))
    res["S1"] = {
        "bus_surface_m2": round(S_bus, 4),
        "wing_area_one_side_m2": round(A_wings_one_side, 4),
        "tumbling_mean_cross_section_m2": round(A_tumble, 3),
        "check_monte_carlo_m2": round(float(proj.mean()), 3),
        "B_tumbling_kg_m2": round(B_tumble, 1),
        "residual_lifetime_disposal_orbit_tumbling_solmin_yr": round(
            lifetime_eccentric(h0, hp_disp, B_tumble, SOLMIN), 2),
        "natural_lifetime_tumbling_solmin_yr": round(lifetime_circular(h0, B_tumble, SOLMIN), 2),
        "ram_area_bus_only_plusX_m2": round(by * bz, 4),
        "ram_area_bus_plus_wings_drive0_m2": round(by * bz + A_wings_one_side, 4),
        "ram_area_bus_plus_wings_drive90_m2": round(by * bz, 4),
        "note": "upper-bound drag (shorter lifetime); compliance cases keep B = 77.9",
    }

    out["results"] = res
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2))
    else:
        for k, v in out["inputs"].items():
            print(f"  input  {k}: {v}")
        for h, d in res.items():
            print(h)
            for k, v in d.items():
                print(f"    {k}: {v}")
    return out


if __name__ == "__main__":
    main()
