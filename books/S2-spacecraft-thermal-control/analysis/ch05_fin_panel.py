#!/usr/bin/env python3
"""S2 Chapter 5, WE5.3: is an EOSAT-1 body panel one node?

The +X panel (366 x 226 mm, tcs.yaml) is fastened to the frame along its two
366 mm edges, so heat crosses the 226 mm width: a fin of half-width L = 113 mm
from each rail, sheet conductance kt, radiating from its outer face (eps from
the tcs.yaml coatings).  [ASSUMPTION: 1.0 mm 6061 skin carries the in-plane
conduction; the PCB and cells add little - shown separately.]

1. Radiating fin efficiency (no absorbed flux, base at T_b):
     kt T'' = eps sigma T^4,  T(0) = T_b (rail), T'(L) = 0 (centre line)
   solved with scipy solve_bvp; eta = Q / (eps sigma T_b^4 L).
   Check: linearised closed form eta = tanh(mL)/(mL), m^2 = 4 eps sigma T_b^3/(kt);
   both against the radiating-fin parameter N_c = eps sigma T_b^3 L^2 / (kt).
2. Isothermality in sun and in eclipse, with uniform absorbed flux q_a:
     kt T'' = eps sigma T^4 - q_a,  T(0) = T_b,  T'(L) = 0
   giving the centre-to-rail difference.  Check: linear closed form
     theta(x) = (q_a - eps sigma T_b^4)/h * (1 - cosh(m(L-x))/cosh(mL)).
3. The same for a PCB-only panel (two 1 oz copper planes, kt from ch05_conductance).

Run: python3 ch05_fin_panel.py -> ch05_fin_panel.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_bvp

from ch05_conductance import k_poly, k_cu
from ch06_network import Model, SIGMA, K0, K_BOL, plate_vf, H_KM, RE_SIM

HERE = Path(__file__).resolve().parent


def solve_fin(kt: float, eps: float, L: float, Tb: float, qa: float) -> dict:
    x = np.linspace(0, L, 201)

    def f(x, y):
        return np.vstack([y[1], (eps * SIGMA * y[0] ** 4 - qa) / kt])

    def bc(ya, yb):
        return np.array([ya[0] - Tb, yb[1]])

    y0 = np.vstack([np.full_like(x, Tb), np.zeros_like(x)])
    sol = solve_bvp(f, bc, x, y0, tol=1e-8, max_nodes=100000)
    T = sol.sol(x)[0]
    Q = -kt * sol.sol(0.0)[1]            # W per metre of rail, into the fin from the rail (negative = out)
    return {"ok": bool(sol.success), "T_rail_C": Tb - K0, "T_centre_C": float(T[-1] - K0),
            "T_mean_C": float(np.trapezoid(T, x) / L - K0), "dT_centre_minus_rail_K": float(T[-1] - Tb),
            "Q_from_rail_W_per_m": float(-Q), "x_m": x.tolist(), "T_C": (T - K0).tolist()}


def linear_fin(kt: float, eps: float, L: float, Tb: float, qa: float) -> dict:
    h = 4 * eps * SIGMA * Tb ** 3
    mm = math.sqrt(h / kt)
    th_inf = (qa - eps * SIGMA * Tb ** 4) / h
    th_c = th_inf * (1 - 1 / math.cosh(mm * L))
    eta = math.tanh(mm * L) / (mm * L)
    return {"m_per_m": mm, "mL": mm * L, "eta_linear": eta, "dT_centre_K": th_c}


def main() -> dict:
    m = Model()
    s = next(x for x in m.surfaces if x["node"] == "panel_px")
    eps, alpha, A = s["eps"], s["alpha"], s["A"]
    L = 0.226 / 2
    k_al = k_poly("Al6061-T6", 293.15)
    kt_al = k_al * 1.0e-3
    kt_pcb = 2 * k_cu(293.15) * 35e-6 + k_poly("G10-warp", 293.15) * (1.6e-3 - 70e-6)
    Tb = 283.15                                      # rail at +10 C (structure, nominal cooler off, ch06)
    H = (RE_SIM + H_KM) / RE_SIM
    F_side = plate_vf(0.0, H)
    f_cell = m.cell_area["px"] / A
    q_ir = eps * 237.0 * F_side
    q_sun_peak = alpha * 1361.0 - K_BOL * f_cell + q_ir     # normal sun, nominal environment, cells loaded
    out = {"inputs": {"eps": eps, "alpha": alpha, "L_m": L, "k_al_W_mK": k_al, "kt_al_W_per_K": kt_al,
                      "kt_pcb_W_per_K": kt_pcb, "T_rail_C": Tb - K0, "F_side": F_side, "cell_fraction": f_cell,
                      "q_abs_peak_sun_W_m2": q_sun_peak, "q_abs_eclipse_W_m2": q_ir}}
    # 1. fin efficiency curve: vary kt to sweep N_c
    curve = []
    for kt in np.geomspace(0.002, 2.0, 40):
        Nc = eps * SIGMA * Tb ** 3 * L ** 2 / kt
        r = solve_fin(kt, eps, L, Tb, 0.0)
        eta = r["Q_from_rail_W_per_m"] * -1 / (eps * SIGMA * Tb ** 4 * L)
        lin = linear_fin(kt, eps, L, Tb, 0.0)
        curve.append({"kt": float(kt), "Nc": float(Nc), "eta_nonlinear": float(eta), "eta_linear": lin["eta_linear"]})
    out["eta_curve"] = curve
    for tag, kt in (("al_1mm", kt_al), ("pcb_2x1oz", kt_pcb)):
        r0 = solve_fin(kt, eps, L, Tb, 0.0)
        eta = -r0["Q_from_rail_W_per_m"] / (eps * SIGMA * Tb ** 4 * L)
        lin = linear_fin(kt, eps, L, Tb, 0.0)
        rs = solve_fin(kt, eps, L, Tb, q_sun_peak)
        re = solve_fin(kt, eps, L, Tb, q_ir)
        ls = linear_fin(kt, eps, L, Tb, q_sun_peak)
        le = linear_fin(kt, eps, L, Tb, q_ir)
        out[tag] = {"Nc": eps * SIGMA * Tb ** 3 * L ** 2 / kt, "eta_nonlinear": eta, "eta_linear": lin["eta_linear"],
                    "mL": lin["mL"],
                    "sun_dT_centre_K": rs["dT_centre_minus_rail_K"], "sun_dT_linear_K": ls["dT_centre_K"],
                    "sun_mean_minus_rail_K": rs["T_mean_C"] - (Tb - K0),
                    "eclipse_dT_centre_K": re["dT_centre_minus_rail_K"], "eclipse_dT_linear_K": le["dT_centre_K"],
                    "profiles": {"sun": {"x": rs["x_m"], "T": rs["T_C"]}, "eclipse": {"x": re["x_m"], "T": re["T_C"]}}}
    # Lumped equivalent of the panel's own in-plane path (uniform source, mean temperature):
    # T_mean - T_rail = q L^2 / (3 kt) per half-width -> G = 3 kt W / L per rail, two rails.
    W = 0.366
    g_sp = 2 * 3 * kt_al * W / L
    g_j = 12 * 0.132                                 # 12 fasteners, SOA 2022 Table 7-3 large thin
    out["lumped_path"] = {"G_spread_al_W_per_K": g_sp, "G_joints_12_W_per_K": g_j,
                          "G_series_W_per_K": 1 / (1 / g_sp + 1 / g_j), "G_cfg_W_per_K": 1.5,
                          "kt_needed_for_1p5_with_12_joints": (1 / (1 / 1.5 - 1 / g_j)) * L / (6 * W),
                          "G_joints_12_stiff_W_per_K": 12 * 0.26,
                          "G_series_12_stiff_W_per_K": 1 / (1 / g_sp + 1 / (12 * 0.26))}
    # Problem 5.4: the wing as a fin from its hinge at its cold extreme (-45 C), both faces radiating,
    # eps 0.85, length 342 mm, [ASSUMPTION] in-plane conduction as 1 mm aluminium.
    Tw = 273.15 - 45.0
    hw = 2 * 4 * 0.85 * SIGMA * Tw ** 3
    mw = math.sqrt(hw / kt_al)
    Lw = 0.342
    out["problem_5_4_wing"] = {"T_C": Tw - K0, "h_W_m2K": hw, "m_per_m": mw, "mL": mw * Lw,
                               "eta": math.tanh(mw * Lw) / (mw * Lw)}
    (HERE / "ch05_fin_panel.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(o["inputs"])
    for tag in ("al_1mm", "pcb_2x1oz"):
        print(tag, {k: round(v, 4) for k, v in o[tag].items() if k != "profiles"})
