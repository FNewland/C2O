#!/usr/bin/env python3
"""S2 Chapter 3: EOSAT-1 deployable wing as a two-sided plate around an orbit (WE3.3).

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

Model (one isothermal node per wing, C = 963 J/K from tcs.yaml):
  * front (cells): A 0.143 m2, alpha 0.8844 (84 % cells 0.91 + 16 % PCB 0.75), eps 0.85;
    back (bare PCB): alpha 0.75, eps 0.85 (tcs.yaml surfaces).
  * Single-axis Sun tracking about body Y (eps.yaml sada_tracking): the front
    normal follows the Sun's projection on the orbit plane, so the incidence
    cosine is cos(beta) while lit. The front normal at orbit phase u (0 = noon)
    is (-sin u, 0, cos u) in the nadir frame; nadir is (0, 0, -1).
  * Earth IR on each side through its flat-plate view factor; albedo with the
    sub-satellite cosine model; electrical extraction K (S/1361) A_cell cos(beta).
  * Hinge conduction 0.05 W/K to the +Y/-Y panel held at a fixed temperature
    (0 C) [ASSUMPTION: the panel swing is small next to the wing's].
Outputs: sunlit and eclipse equilibrium temperatures (closed form), periodic
orbit transient (min / mean / max) at both beta extremes and in the cold and
hot environments, the sensitivity of the minimum to back-face eps, and arrays
for Figure 3.3.
Checks: (1) exact radiative-cooling solution 1/T^3 - 1/T0^3 = 3 sigma epsA t / C
for a plate with no input, against the integrator; (2) periodic transient mean
against the orbit-average equilibrium; (3) the simulator's reported wing swing
-52 ... +63 C (OBC_THERMAL_ANALYSIS.md section 8.1, [Sim]).

Run:  python3 ch03_wing_plate.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_orbit_flux as ofx  # noqa: E402
from c2o_core.orbit import albedo_view_factor_plate  # noqa: E402

SIGMA = 5.670374419e-8
K0 = 273.15
C_W = 0.0
for n in ofx.TCS["network"]["nodes"]:
    if n["name"] == "wing_py":
        C_W = n["mass_kg"] * n["cp_j_per_kg_k"]
A = 0.143
A_CELL = float(ofx.EPS["solar_panels"]["wing_py_area_m2"])
ALPHA_F = 0.84 * 0.91 + 0.16 * 0.75
EPS_F = 0.85
ALPHA_B, EPS_B = 0.75, 0.85
G_HINGE = 0.05
T_PANEL = 0.0 + K0
K = ofx.k_bol()
H = (ofx.RE_KM + ofx.H_KM) / ofx.RE_KM
P = ofx.PERIOD_S


def loads(beta_deg, S, alb, olr, n=3600, eps_b=EPS_B, extract=True):
    u = np.linspace(0, 2 * math.pi, n, endpoint=False)
    b = math.radians(beta_deg)
    rdots = math.cos(b) * np.cos(u)
    rho = 1 / H
    lit = ~((rdots < 0) & (np.sqrt(np.clip(1 - rdots ** 2, 0, None)) < rho))
    cos_f = -np.cos(u)            # cos(angle between front normal and nadir)
    Ff = np.array([albedo_view_factor_plate(c, rho) for c in cos_f])
    Fb = np.array([albedo_view_factor_plate(-c, rho) for c in cos_f])
    q_sun = ALPHA_F * S * A * math.cos(b) * lit
    q_alb = (ALPHA_F * Ff + ALPHA_B * Fb) * S * alb * A * np.clip(rdots, 0, None)
    q_ir = (EPS_F * Ff + eps_b * Fb) * olr * A
    q_el = K * (S / 1361) * A_CELL * math.cos(b) * lit if extract else 0 * u
    return u, lit, q_sun + q_alb + q_ir - q_el, {"sun": q_sun, "alb": q_alb, "ir": q_ir, "el": q_el}


def transient(q, eps_b=EPS_B, orbits=12):
    epsA = (EPS_F + eps_b) * A
    n = len(q)
    dt = P / n
    qa = float(np.mean(q))
    # start at the orbit-average equilibrium including the hinge (solve by bisection)
    lo, hi = 100.0, 450.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        f = qa + G_HINGE * (T_PANEL - m) - SIGMA * epsA * m ** 4
        lo, hi = (m, hi) if f > 0 else (lo, m)
    T_eq = 0.5 * (lo + hi)
    T = T_eq
    tr = np.empty(n)
    for k in range(n * orbits):
        T += (q[k % n] + G_HINGE * (T_PANEL - T) - SIGMA * epsA * T ** 4) * dt / C_W
        if k >= n * (orbits - 1):
            tr[k - n * (orbits - 1)] = T
    return T_eq, tr


out = {"inputs": {"C_J_per_K": C_W, "A_m2": A, "A_cell_m2": A_CELL, "alpha_front": ALPHA_F, "eps_front": EPS_F,
                  "alpha_back": ALPHA_B, "eps_back": EPS_B, "G_hinge": G_HINGE, "T_panel_C": T_PANEL - K0,
                  "K_bol": K, "period_s": P}, "cases": {}}

envs = {"nominal": (1361.0, 0.30, 237.0), "hot": (1414.0, 0.35, 261.0), "cold": (1322.0, 0.25, 218.0)}
for env, (S, alb, olr) in envs.items():
    for beta in (-31.2, -20.8):
        u, lit, q, parts = loads(beta, S, alb, olr)
        T_eq, tr = transient(q)
        b = math.radians(beta)
        # closed-form sunlit equilibrium at orbit noon (sun + IR/albedo on the back) and eclipse
        k_noon = 0
        q_noon = q[k_noon]
        k_mid = int(np.argmin(np.abs(u - math.pi)))
        q_ecl = q[k_mid]
        epsA = (EPS_F + EPS_B) * A
        out["cases"][f"{env}_beta{beta:g}"] = {
            "S": S, "albedo": alb, "olr": olr, "beta": beta,
            "q_avg_W": float(np.mean(q)), "q_noon_W": float(q_noon), "q_midnight_W": float(q_ecl),
            "T_noon_steady_C": (q_noon / (SIGMA * epsA)) ** 0.25 - K0,
            "T_midnight_steady_C": (q_ecl / (SIGMA * epsA)) ** 0.25 - K0,
            "T_orbit_avg_eq_C": T_eq - K0,
            "min_C": float(tr.min() - K0), "max_C": float(tr.max() - K0), "mean_C": float(tr.mean() - K0),
            "elec_avg_W": float(np.mean(parts["el"])), "sun_avg_W": float(np.mean(parts["sun"])),
        }
        if env == "nominal" and beta == -31.2:
            out["fig"] = {"u_deg": np.degrees(u)[::10].tolist(), "T_C": (tr[::10] - K0).tolist(),
                          "lit": lit[::10].astype(int).tolist()}

# back-face eps sensitivity (problem 7), nominal env, beta -20.8 (longest eclipse)
sens = {}
for eb in (0.60, 0.70, 0.85, 0.90):
    u, lit, q, _ = loads(-20.8, *envs["nominal"], eps_b=eb)
    _, tr = transient(q, eps_b=eb)
    sens[str(eb)] = {"min_C": float(tr.min() - K0), "max_C": float(tr.max() - K0)}
out["sens_eps_back"] = sens

# check 1: exact radiative cooling, no input, no hinge
T0 = 330.0
epsA = (EPS_F + EPS_B) * A
t_end = 2100.0
dt = 0.5
T = T0
for _ in range(int(t_end / dt)):
    T -= SIGMA * epsA * T ** 4 * dt / C_W
T_exact = (1 / T0 ** 3 + 3 * SIGMA * epsA * t_end / C_W) ** (-1 / 3)
out["check_cooling"] = {"T0_K": T0, "t_s": t_end, "T_numeric_K": T, "T_exact_K": T_exact,
                        "diff_K": T - T_exact}
out["sim_reported_wing_swing_C"] = [-52.0, 63.0]
out["time_constant_s_at_280K"] = C_W / (4 * SIGMA * epsA * 280.0 ** 3 + G_HINGE)

c = out["cases"]
out["derived"] = {
    "cos_beta_31.2": math.cos(math.radians(31.2)), "cos_beta_20.8": math.cos(math.radians(20.8)),
    "sunlit_arc_min_31.2": (1 - ofx.ecl_cyl(-31.2)) * P / 60,
    "mean_below_eq_K": {k: v["T_orbit_avg_eq_C"] - v["mean_C"] for k, v in c.items()},
    "min_vs_sim_K": [c["nominal_beta-31.2"]["min_C"] - (-52.0), c["cold_beta-20.8"]["min_C"] - (-52.0)],
    "swing_nominal_K": c["nominal_beta-20.8"]["max_C"] - c["nominal_beta-20.8"]["min_C"],
}
out["derived"]["min_diff_pct_of_swing"] = [100 * x / out["derived"]["swing_nominal_K"] for x in out["derived"]["min_vs_sim_K"]]

if __name__ == "__main__":
    (HERE / "ch03_wing_plate.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"C {C_W:.0f} J/K, alpha_f {ALPHA_F:.4f}, tau(280 K) {out['time_constant_s_at_280K']:.0f} s")
    for k, c in out["cases"].items():
        print(f"{k:20s} q avg {c['q_avg_W']:.2f} noon {c['q_noon_W']:.2f} midnight {c['q_midnight_W']:.2f} W;"
              f" steady noon {c['T_noon_steady_C']:.1f} midnight {c['T_midnight_steady_C']:.1f};"
              f" eq {c['T_orbit_avg_eq_C']:.1f}; transient {c['min_C']:.1f} / {c['mean_C']:.1f} / {c['max_C']:.1f} C;"
              f" elec {c['elec_avg_W']:.2f} W")
    print("eps_back sens", sens)
    print("derived", out["derived"])
    print("cooling check", out["check_cooling"])
