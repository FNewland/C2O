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
E8  EOSAT-1's baseline, the NPT30-I2-class iodine gridded-ion thruster (prop.yaml since
    2026-12-04): thrust to power, jet and beam power, total efficiency, ion velocity at the
    configured grid voltage, beam current and mass utilisation implied by the design Isp,
    neutraliser current; iodine vapour pressure from the prop.yaml fit; reservoir warm-up
    (lumped node, design note 7) and hold power; module heat while firing; power per arc and
    orbit-average balance (design note 6 inputs: 22.8 W manoeuvre-profile load, 45.1 W EOL
    worst-beta generation, eclipse fraction 0.356, 100 Wh battery, 1.10 margin rule);
    offset torque and momentum per arc; cycles against the published qualification.
    E4/E5 (NANO R3) are kept as the comparison of section 14.9.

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
    out["E8"] = e8_iodine()
    C.dump("ch14_ep_sizing", out)
    print(json.dumps(out, indent=1))


def e8_iodine():
    """EOSAT-1's iodine thruster from prop.yaml and the design note's stated inputs."""
    p = C.prop_cfg()
    io = C.iodine(p)
    F, P, ve = io["F"], io["P"], io["ve"]
    M_I = 126.90447 * AMU
    o = {"F_mN": F * 1e3, "P_W": P, "isp_s": io["isp"], "thrust_to_power_mN_kW": F / P * 1e6}
    pj = 0.5 * F * ve
    o["jet_power_W"] = pj
    o["total_eff"] = pj / P
    V = p["grid_voltage_v"]
    v_ion = math.sqrt(2 * Q * V / M_I)
    o["grid_V"] = V
    o["v_ion_m_s"] = v_ion
    o["isp_ion_s"] = v_ion / C.G0
    Ib = F * Q / (M_I * v_ion)          # beam current if all thrust came from I+ at v_ion
    o["beam_current_if_all_thrust_mA"] = Ib * 1e3
    o["beam_current_cfg_mA"] = p["beam_current_ma"]
    o["beam_power_W"] = Ib * V
    o["beam_power_cfg_W"] = p["beam_current_ma"] * 1e-3 * V
    o["beam_power_paper_40kms_W"] = 0.5 * F * 40e3
    mdot_ion = Ib * M_I / Q
    o["mass_utilisation_implied"] = mdot_ion / io["mdot"]
    o["ve_over_vion"] = ve / v_ion
    o["isp_at_60pc_utilisation_s"] = 0.6 * 40e3 / C.G0
    o["neutraliser_current_mA"] = Ib * 1e3
    # vapour pressure fit of prop.yaml
    A, B = p["vapour_a"], p["vapour_b_k"]
    o["vapour_kPa"] = {str(t): math.exp(A - B / (t + 273.15)) for t in (20, 25, 50, 80, 90, 100, 110, 113.7)}
    # reservoir warm-up, lumped node (design note 7) [ASSUMED C, G]
    Cr, Gr, Ph = 200.0, 0.057, p["reservoir_heater_w"]
    t_w = -Cr / Gr * math.log(1 - (80.0 - 15.0) / (Ph / Gr))
    o["reservoir"] = {"C_J_K": Cr, "G_W_K": Gr, "P_heater_W": Ph, "tau_s": Cr / Gr,
                      "warmup_15_80_s": t_w, "warmup_sim_s": 800.0,
                      "hold_90C_from_20C_W": Gr * 70.0, "T_ss_from_15C": 15.0 + Ph / Gr}
    # module heat while firing: input less beam power less reservoir back-heating (5 % of firing power, tcs.yaml)
    back = 0.05 * P
    o["module_heat_firing_W"] = P - o["beam_power_cfg_W"] - back
    o["module_heat_firing_paper_W"] = P - o["beam_power_paper_40kms_W"] - back
    # power per arc (design note 6), warm-up at the simulator's 800 s and at the 12 min estimate
    T_orb = 86400 / 15.24
    arc = C.ARC_S
    base, gen, ecl, bat = 22.8, 45.1, 0.356, 100.0
    e = {"warmup_12min_Wh": Ph * 12 / 60, "ignition_Wh": p["ignition_power_w"] * p["ignition_time_s"] / 3600,
         "firing_Wh": P * arc / 3600, "ppu_45min_Wh": p["ppu_standby_power_w"] * 45 / 60,
         "aocs_extra_Wh": 3.0 * arc / 3600}
    e["total_Wh"] = sum(e.values())
    o["arc_energy"] = e
    prop_avg = e["total_Wh"] / (T_orb / 3600)
    o["prop_orbit_avg_W"] = prop_avg
    o["load_W"] = base + prop_avg
    o["ratio"] = gen / (base + prop_avg)
    fixed = e["total_Wh"] - e["firing_Wh"] - e["aocs_extra_Wh"]
    o["max_arc_min_at_1p10"] = ((gen / 1.10 - base) * T_orb / 3600 - fixed) / (P + 3.0) * 60
    p_day = gen / (1 - ecl)
    deficit = base + P + p["ppu_standby_power_w"] + 3.0 - p_day
    o["daylight_gen_W"] = p_day
    o["firing_load_W"] = base + P + p["ppu_standby_power_w"] + 3.0
    o["battery_during_arc_W"] = deficit
    o["battery_during_arc_Wh"] = deficit * arc / 3600
    o["eclipse_Wh"] = base * ecl * T_orb / 3600
    o["dod_per_orbit"] = (max(deficit, 0) * arc / 3600 + o["eclipse_Wh"]) / bat
    o["eclipse_arc_Wh"] = o["firing_load_W"] * arc / 3600
    o["sunlit_min"] = (1 - ecl) * T_orb / 60
    o["sequence_min_sim"] = 800 / 60 + p["ignition_time_s"] / 60 + arc / 60
    # attitude
    tq = F * io["offset_m"]
    o["offset_torque_uNm"] = tq * 1e6
    o["momentum_per_arc_mNms"] = tq * arc * 1e3
    o["accel_m_s2"] = io["accel"]
    # cycles and hours (Chapter 10)
    b = json.loads((HERE.parent / "ch10_budget_out.json").read_text())["iodine"]
    o["cycles"] = b["cycles"]; o["fire_h"] = b["fire_h"]
    o["cycles_over_qual"] = b["cycles_over_qual"]; o["life_test_cycles"] = b["life_test_cycles_1p5"]
    o["cycles_at_21p5min"] = b["total"] / (io["accel"] * 21.5 * 60)
    o["cycles_at_24min"] = b["total"] / (io["accel"] * 24 * 60)
    o["cycles_at_18min"] = b["total"] / (io["accel"] * 18 * 60)
    # XV(e)(11)(iv) check
    o["usml_thrust_ratio"] = 1.1 / 300.0
    return o


if __name__ == "__main__":
    main()
