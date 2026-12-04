#!/usr/bin/env python3
"""S5 Ch 9: finite-burn losses for EOSAT-1, checked by numerical integration.

Two thrust-pointing laws over a burn arc theta = n*dt centred on the reference point:
  'tracking' - thrust along the instantaneous velocity (+X in NOMINAL nadir attitude, LVLH)
  'inertial' - thrust fixed in inertial space along the velocity at the burn mid-point (INERTIAL mode)
Analytic results (circular orbit, small burn): the semi-major-axis efficiency of an inertially fixed
burn is sin(theta/2)/(theta/2) ~ 1 - theta^2/24; a tracking burn loses nothing in a. The eccentricity
vector change of any burn spread over the arc is reduced by the same sinc factor, so the perigee
lowering of a disposal burn, Delta r_p = -(2 a dv / v)(1 + sinc), loses (1 - sinc)/2 ~ theta^2/48.
Numerical route: Cowell two-body integration (DOP853, rtol 1e-12) with thrust and mass flow,
compared with an impulse of the same total dv at the mid-point.
Run: python3 -I ch09_finite_burn.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, G0, prop_cfg, r_prop, spend, blowdown_state, dump

prop = prop_cfg()
r0 = r_prop()
v0 = math.sqrt(MU / r0)
n0 = math.sqrt(MU / r0**3)


def elements(y):
    rr, vv = y[:3], y[3:6]
    r = np.linalg.norm(rr); v2 = vv @ vv
    a = 1.0 / (2.0 / r - v2 / MU)
    h = np.cross(rr, vv)
    evec = np.cross(vv, h) / MU - rr / r
    return a, evec


def run(F, m0, isp, dt_burn, law, sign=+1.0):
    """Burn centred on (r0,0,0) at t=0; returns (a, e-vector) after the burn and of the impulse case."""
    # start state: circular orbit, back-propagated half a burn (two-body, analytic rotation)
    th = -n0 * dt_burn / 2
    y0 = np.array([r0 * math.cos(th), r0 * math.sin(th), 0.0,
                   -v0 * math.sin(th), v0 * math.cos(th), 0.0, m0])
    mdot = F / (isp * G0)
    ufix = np.array([0.0, 1.0, 0.0])

    def f(t, y):
        rr = y[:3]; vv = y[3:6]; m = y[6]
        acc = -MU * rr / np.linalg.norm(rr) ** 3
        u = vv / np.linalg.norm(vv) if law == "tracking" else ufix
        acc = acc + sign * F / m * u
        return np.concatenate([vv, acc, [-mdot]])

    sol = solve_ivp(f, (0, dt_burn), y0, method="DOP853", rtol=1e-12, atol=1e-6)
    a_f, e_f = elements(sol.y[:, -1])
    dv = isp * G0 * math.log(m0 / (m0 - mdot * dt_burn))
    # impulsive equivalent at mid-point
    yi = np.array([r0, 0, 0, 0, v0 + sign * dv, 0])
    a_i, e_i = elements(yi)
    return a_f, e_f, a_i, e_i, dv


out = {}
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
F = prop["thrust_bol_n"]; isp = prop["isp_bol_s"]
# Case A: the planner's 0.85 m/s burn, BOL, about 32 s
rows = []
for dt in [32.2, 120.0, 300.0, 480.0, 900.0, 1800.0]:
    res = {}
    for law in ("tracking", "inertial"):
        a_f, e_f, a_i, e_i, dv = run(F, m_wet, isp, dt, law)
        eff_a = (a_f - r0) / (a_i - r0)
        res[law] = {"eff_a": eff_a, "e_finite": float(np.linalg.norm(e_f)), "e_imp": float(np.linalg.norm(e_i))}
    theta = n0 * dt
    sinc = math.sin(theta / 2) / (theta / 2)
    rows.append({"dt_s": dt, "theta_deg": math.degrees(theta), "dv_m_s": dv,
                 "loss_a_inertial_num_pct": 100 * (1 - res["inertial"]["eff_a"]),
                 "loss_a_inertial_analytic_pct": 100 * (1 - sinc),
                 "loss_a_inertial_theta2_24_pct": 100 * theta**2 / 24,
                 "loss_a_tracking_num_pct": 100 * (1 - res["tracking"]["eff_a"]),
                 "e_ratio_tracking": res["tracking"]["e_finite"] / res["tracking"]["e_imp"],
                 "sinc": sinc})
out["arc_table"] = rows

# Case B: disposal burn, one of six 5.72 m/s parts at end-of-life thrust (retrograde, tracking)
# propellant state before the disposal: active-phase use 0.145 kg (prop.yaml check) -> m_p = 0.255 kg
m_p = prop["propellant_mass_kg"] - 0.145
burns = []
for k in range(6):
    p, isp_k, f_k = blowdown_state(prop, m_p)
    m_after, t_k = spend(prop, m_p, 5.72)
    burns.append({"burn": k + 1, "P_bar": p, "F_N": f_k, "isp_s": isp_k, "t_s": t_k,
                  "m_p_before_kg": m_p, "m_p_after_kg": m_after})
    m_p = m_after
out["disposal_burns"] = burns
# perigee-lowering efficiency for the longest of them, numerical with mean thrust of that burn
bl = max(burns, key=lambda b: b["t_s"])
m0 = prop["sc_dry_mass_kg"] + bl["m_p_before_kg"]
a_f, e_f, a_i, e_i, dv = run(bl["F_N"], m0, bl["isp_s"], bl["t_s"], "tracking", sign=-1.0)
rp_f = a_f * (1 - np.linalg.norm(e_f)); rp_i = a_i * (1 - np.linalg.norm(e_i))
theta = n0 * bl["t_s"]; sinc = math.sin(theta / 2) / (theta / 2)
out["disposal_arc"] = {"t_s": bl["t_s"], "theta_deg": math.degrees(theta), "dv_m_s": dv,
                       "drp_finite_m": rp_f - r0, "drp_impulse_m": rp_i - r0,
                       "loss_num_pct": 100 * (1 - (rp_f - r0) / (rp_i - r0)),
                       "loss_analytic_pct": 100 * (1 - sinc) / 2}
dump("ch09_finite_burn", out)
print(json.dumps(out, indent=1))
