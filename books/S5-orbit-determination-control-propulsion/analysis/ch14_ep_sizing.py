#!/usr/bin/env python3
"""S5 Ch 14 -- electric propulsion sizing and the EOSAT-1 FEEP what-if.

E1  Jet power and thrust per kilowatt: P = F v_e / (2 eta); F/P against Isp and eta;
    the 75 mN/kW line of [SST-SOA-4]; NANO R3 datasheet point (350 uN, 2500 s, 45 W).
E2  Electrostatic exhaust velocity v = sqrt(2 q V / M) for Xe+, I+, In+; Child-Langmuir
    thrust density (8/9) eps0 (V/d)^2.
E3  Electrothermal ideal exhaust velocity for water and nitrogen at stated temperatures.
E4  EOSAT-1 with ENPULSION NANO R3: mass, propellant, impulse, firing time and energy for
    the 64.1 m/s budget and for the 34.32 m/s disposal; power-limited duty from the EOL
    orbit-average power surplus (TOOL_MAP: 45.1 W generation at worst beta, 28.8 W load).
E5  Low-thrust disposal: circular altitude with the same residual lifetime as the
    513 x 390 km orbit (exp model, mean and minimum), Edelbaum dv = v2 - v1, thrust time.
E6  Numerical check of the Edelbaum/circular-spiral result: two-body + constant tangential
    thrust integrated for 10 days; dv_applied vs change in circular speed.
E7  Optimum exhaust velocity for fixed mission time with power-system specific mass alpha.

Run: python3 -I ch14_ep_sizing.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402
import ch05_lifetime as L  # noqa: E402

Q = 1.602176634e-19
AMU = 1.66053906660e-27
EPS0 = 8.8541878128e-12
R_U = 8.314462618


def main():
    out = {}
    # E1
    nano = {"F": 350e-6, "isp": 2500.0, "P": 45.0}
    ve = nano["isp"] * C.G0
    pj = nano["F"] * ve / 2
    out["E1"] = {"nano_ve": ve, "nano_Pjet_W": pj, "nano_eta_total": pj / nano["P"],
                 "nano_mN_per_kW": nano["F"] / nano["P"] * 1e6,
                 "F_per_kW_isp1500_eta0p6_mN": 2 * 0.6 / (1500 * C.G0) * 1e6,
                 "isp_at_75mNkW_eta0p6": 2 * 0.6 / (75e-3 / 1e3) / C.G0,
                 "chem_equiv_power_W": 0.33 * 220 * C.G0 / 2}
    # E2
    ions = {"Xe+": 131.293, "I+": 126.904, "In+": 114.818}
    e2 = {}
    for k, m in ions.items():
        v = math.sqrt(2 * Q * 1000.0 / (m * AMU))
        e2[k] = {"v_1kV": v, "isp_1kV": v / C.G0}
    vh = math.sqrt(2 * Q * 300.0 / (ions["Xe+"] * AMU))
    e2["hall_Xe_300V"] = {"v": vh, "isp": vh / C.G0}
    e2["CL_thrust_density_1e6Vpm_N_m2"] = 8 / 9 * EPS0 * (1e6) ** 2
    e2["V_for_isp2500_In+_V"] = (2500 * C.G0) ** 2 * ions["In+"] * AMU / (2 * Q)
    out["E2"] = e2
    # E3 electrothermal: v_max = sqrt(2 gamma/(gamma-1) R T / M)
    e3 = {}
    for name, M, g, T in (("water 600 K", 0.018015, 1.33, 600.0), ("water 1000 K", 0.018015, 1.30, 1000.0),
                          ("N2 300 K (cold)", 0.028013, 1.40, 300.0), ("N2 1000 K", 0.028013, 1.35, 1000.0)):
        v = math.sqrt(2 * g / (g - 1) * R_U * T / M)
        e3[name] = {"v_max": v, "isp_max": v / C.G0}
    out["E3"] = e3
    # E4 EOSAT-1 what-if
    m_dry_chem_module = 1.15     # prop.yaml comment
    m_nano_dry = 1.28            # datasheet upper bound
    m_dry = 12.0 - m_dry_chem_module + m_nano_dry
    m_ind_full = 5300.0 / ve     # propellant for the full rated total impulse
    res = {"m_dry": m_dry, "m_indium_full_kg": m_ind_full}
    P_gen, P_load, T_orb = 45.1, 28.8, 86400 / 15.24
    duty = (P_gen - P_load) / nano["P"]
    for k, dv in (("budget_64p14", 64.14), ("disposal_34p32", 34.32), ("drag_1yr_7p56", 7.557)):
        m0 = m_dry + m_ind_full
        mp = m0 * (1 - math.exp(-dv / ve))
        I = mp * ve
        t = I / nano["F"]
        res[k] = {"mp_kg": mp, "I_Ns": I, "t_fire_s": t, "t_fire_days": t / 86400,
                  "E_kWh": nano["P"] * t / 3.6e6, "calendar_days_at_duty": t / duty / 86400}
    m0 = m_dry + m_ind_full
    res["cam_29p4mm_s"] = {"t_s": m0 * 0.0294 / nano["F"], "E_Wh": nano["P"] * m0 * 0.0294 / nano["F"] / 3600,
                           "arc_deg": m0 * 0.0294 / nano["F"] / T_orb * 360}
    for ecl in (0.351, 0.372):
        sun = 1 - ecl
        P_day = P_gen / sun
        res[f"sunlit_{ecl}"] = {"sunlit_frac": sun, "P_gen_daylight_W": P_day,
                                "daylight_balance_firing_W": P_day - P_load - nano["P"],
                                "frac_of_sunlit_arc": duty / sun}
    res["heat_dissipated_W"] = nano["P"] - pj
    res["duty"] = duty
    res["surplus_W"] = P_gen - P_load
    res["accel_m_s2"] = nano["F"] / (m_dry + m_ind_full)
    out["E4"] = res
    # E5 circular altitude with residual lifetime equal to 513x390 orbit
    e5 = {}
    for case, scale in (("mean", 1.0), ("min", L.MIN_SCALE)):
        target = L.life_eccentric(390.0, 513.0, L.B_CFG, scale)
        lo, hi = 300.0, 513.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            lt = L.life_circular(mid, L.B_CFG, lambda h, t: L.rho_exp(h, scale))
            lo, hi = (mid, hi) if lt < target else (lo, mid)
        h_eq = 0.5 * (lo + hi)
        v1 = math.sqrt(C.MU / (C.RE + 513e3))
        v2 = math.sqrt(C.MU / (C.RE + h_eq * 1e3))
        dv_spiral = v2 - v1
        m0 = m_dry + m_ind_full
        t = m0 * dv_spiral / nano["F"]
        e5[case] = {"life_target_yr": target, "h_eq_km": h_eq, "dv_spiral": dv_spiral,
                    "t_fire_days": t / 86400, "t_cal_days": t / duty / 86400}
    v1 = math.sqrt(C.MU / (C.RE + 513e3)); v390 = math.sqrt(C.MU / (C.RE + 390e3))
    e5["dv_spiral_to_390_circ"] = v390 - v1
    out["E5"] = e5
    # E6 numerical check: tangential thrust, 10 days, two-body
    acc = 1e-4   # m/s^2, larger than NANO so 10 days gives a clear change [scaled check]
    r0 = C.RE + 513e3
    v0 = math.sqrt(C.MU / r0)

    def f(t, y):
        r = y[:3]; v = y[3:]
        rn = np.linalg.norm(r)
        a = -C.MU * r / rn ** 3 - acc * v / np.linalg.norm(v)   # retrograde (lowering)
        return np.concatenate([v, a])
    T = 10 * 86400.0
    sol = solve_ivp(f, (0, T), [r0, 0, 0, 0, v0, 0], method="DOP853", rtol=1e-11, atol=1e-6)
    y = sol.y[:, -1]
    r = np.linalg.norm(y[:3]); v = np.linalg.norm(y[3:])
    eps = v * v / 2 - C.MU / r
    a_f = -C.MU / (2 * eps)
    vc_f = math.sqrt(C.MU / a_f)
    out["E6"] = {"accel": acc, "days": 10, "dv_applied": acc * T, "dvc": vc_f - v0,
                 "rel_err": (vc_f - v0 - acc * T) / (acc * T), "da_km": (a_f - r0) / 1e3}
    # E7 optimum v_e for fixed time and power-system specific mass
    alpha = 0.05   # kg/W [ASSUMPTION]
    eta = 0.5      # [ASSUMPTION]
    t = 30 * 86400.0
    v_opt = math.sqrt(2 * eta * t / alpha)
    out["E7"] = {"alpha_kg_W": alpha, "eta": eta, "t_days": 30, "v_opt": v_opt, "isp_opt": v_opt / C.G0}
    C.dump("ch14_ep_sizing", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
