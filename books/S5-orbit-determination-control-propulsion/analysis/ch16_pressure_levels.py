#!/usr/bin/env python3
"""S5 Ch 16 (iodine baseline: reservoir classification in key 'iodine'; P1-P5 are the FORMER
monopropellant module's pressure levels, leak budget and leak detection, from
ch09_common.FORMER_MONOPROP, kept as the worked examples of sections 16.2 and 16.5).
 -- pressure verification levels, leak budget and leak detection for EOSAT-1.

P1  Pressure-vessel classification by ECSS-E-ST-32-02C Rev.2 cl. 3.2.36 (stored energy
    >= 19 310 J, or pressure >= 0.69 MPa): stored energy of the BOL ullage gas.
P2  Proof and design burst pressures for the tank (PV: 1.25 / 1.5 x MDP) and for lines
    < 38 mm (1.5 / 4.0) and other pressure components (1.5 / 2.5), Table 4-1 (unmanned),
    for three MDP choices: 22.0 bar (BOL config), 24.0 bar (arm-interlock ceiling) and the
    50 C hot-case pressure from ch13_blowdown (B5).
P3  Allowable pressurant leak: N2 loss limited to 1 % of the 6.0 g load over the 3-year
    design life [ASSUMPTION], converted to a helium test leak rate (molecular-flow scaling).
P4  Propellant leak detection: pressure-decay rate for a given liquid leak; time to detect
    with an assumed transducer resolution; propellant lost in that time. Uses the
    simulator's default injected leak of 2 mg/s.
P5  Propellant lost per year through a valve-seat leak at the allowable liquid leak rate
    that keeps the loss below 1 % of the load over the life [ASSUMPTION].

Run: python3 -I ch16_pressure_levels.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402

FACTORS = {"PV (tank)": (1.25, 1.5), "lines and fittings < 38 mm": (1.5, 4.0),
           "other pressure components (valves, filter, transducer)": (1.5, 2.5)}
LIFE_S = 3.0 * C.YEAR_S
RHO_N2_STP = 1.2506      # kg/m3 at 0 C, 101 325 Pa
P_RES_BAR = 0.05         # [ASSUMPTION] transducer resolution / noise floor (1 sigma)


def main():
    # Iodine baseline: classification of the reservoir (prop.yaml vapour fit)
    pl = C.prop_cfg()
    vp = lambda tc: math.exp(pl["vapour_a"] - pl["vapour_b_k"] / (tc + 273.15))
    iodine = {"P_kPa_at_reservoir_max": vp(pl["interlocks"]["reservoir_max_c"]),
              "P_kPa_at_melting_113p7": vp(113.7), "P_kPa_at_50C": vp(50.0),
              "P_threshold_kPa": 690.0, "P_hazard_threshold_kPa": 100.0,
              "ratio_to_0p69MPa_at_melt": vp(113.7) / 690.0,
              "is_PV": vp(113.7) >= 690.0}
    # Former baseline (LMP-103S blowdown): the worked example of section 16.2
    p = C.former_prop()
    v_ull = p["tank_volume_cm3"] - p["propellant_mass_kg"] / p["propellant_density_kg_m3"] * 1e6
    E = p["tank_pressure_bol_bar"] * 1e5 * v_ull * 1e-6 / 0.4
    out = {"P1": {"E_J": E, "E_threshold_J": 19310.0, "P_MPa": p["tank_pressure_bol_bar"] / 10,
                  "P_threshold_MPa": 0.69, "is_PV": (E >= 19310.0) or (p["tank_pressure_bol_bar"] / 10 >= 0.69)}}
    hot = json.loads((HERE.parent / "ch13_blowdown_out.json").read_text())["B5"]["rows"]
    p50 = [r for r in hot if r["T_C"] == 50.0][0]["P_bar"]
    mdps = {"22.0 bar (BOL, config)": 22.0, "24.0 bar (arm-interlock ceiling)": 24.0,
            f"{p50:.2f} bar (50 C hot case)": p50}
    p2 = {}
    for mk, mdp in mdps.items():
        p2[mk] = {k: {"proof_bar": mdp * f[0], "burst_bar": mdp * f[1]} for k, f in FACTORS.items()}
    out["P2"] = {"MDP_cases": mdps, "levels": p2}
    # P3
    m_n2 = 22.0e5 * v_ull * 1e-6 * 0.0280134 / (8.314462618 * 293.15)
    loss = 0.01 * m_n2
    scc = loss / RHO_N2_STP * 1e6
    q_n2 = scc / LIFE_S
    q_he = q_n2 * math.sqrt(28.0134 / 4.0026)
    # effect: 1 % pressurant loss lowers every pressure by 1 %: thrust -1 %, capability ~unchanged
    out["P3"] = {"m_n2_g": m_n2 * 1e3, "loss_g": loss * 1e3, "scc": scc, "q_n2_scc_s": q_n2,
                 "q_he_scc_s": q_he, "q_he_mbar_l_s": q_he * 1.01325}
    # P4 detection
    rho = p["propellant_density_kg_m3"]
    leak = 2.0e-6    # kg/s (2 mg/s, simulator default injection)
    res = {}
    for label, mp in (("BOL", p["propellant_mass_kg"]), ("after active phase", p['propellant_mass_kg'] - 0.14515)):
        vu = p["tank_volume_cm3"] - mp / rho * 1e6
        P = p["tank_pressure_bol_bar"] * v_ull / vu
        dPdt = P / vu * (leak / rho * 1e6)          # bar/s
        t_det = 3 * P_RES_BAR / dPdt                # 3-sigma change
        res[label] = {"P_bar": P, "dPdt_bar_h": dPdt * 3600, "t_detect_min": t_det / 60,
                      "lost_g": leak * t_det * 1e3, "t_empty_days": mp / leak / 86400}
    out["P4"] = {"leak_mg_s": 2.0, "P_res_bar": P_RES_BAR, **res}
    # P5 liquid leak allowed for 1 % loss over life
    q_liq = 0.01 * p["propellant_mass_kg"] / LIFE_S
    out["P5"] = {"q_liq_mg_s": q_liq * 1e6, "q_liq_ml_h": q_liq / rho * 1e6 * 3600,
                 "dv_cost_of_1pct_m_s": 66.88 * 0.01 / 1.0}
    out["iodine"] = iodine
    C.dump("ch16_pressure_levels", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
