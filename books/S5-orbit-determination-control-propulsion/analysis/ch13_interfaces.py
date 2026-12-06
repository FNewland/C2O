#!/usr/bin/env python3
"""S5 Ch 13 -- interfaces of the FORMER EOSAT-1 propulsion module (LMP-103S blowdown), kept as the
worked design of Chapter 13 after the change to the iodine thruster on 2026-12-04. Module values from
ch09_common.FORMER_MONOPROP; catalyst-bed node values from tcs.yaml at commit 300f32c (C = 50 J/K,
G = 0.0417 W/K, thermostat 190/230 C), held here explicitly because the live tcs.yaml now carries the
iodine reservoir. I6 adds the iodine thruster's offset momentum per arc for the comparison in the text,
and I5 adds the NPT30-I2-1U to the trade.

I1  Catalyst-bed preheat from the tcs.yaml network: C = 50 J/K, G = 0.0417 W/K to the module,
    12 W heater. Time to 180 C from module temperatures -10/10/25 C; energy; steady-state
    bed temperature; thermostat hold power at 190-230 C.
    Check: explicit time-stepping of the same RC node against the closed form.
I2  Preheat energy against the 100 Wh battery and the 45 % SoC arm interlock.
I3  Thrust-offset torque and the momentum it puts into the wheels: H = d * m * dv.
    Wheel axis authority from aocs.yaml (pyramid 30 deg elevation, 30 mN m s per wheel).
I4  Largest burn the wheels can absorb (unbiased and pre-biased), offset needed for a
    5.72 m/s disposal burn, number of wheel-sized segments for the whole disposal.
I5  Trade of propulsion options for the 64.1 m/s requirement (datasheet values).

Run: python3 -I ch13_interfaces.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402


def preheat(T_mod, P=12.0, Cb=50.0, G=0.0417, T_target=180.0):
    dT_ss = P / G
    tau = Cb / G
    need = T_target - T_mod
    t = -tau * math.log(1 - need / dT_ss)
    # explicit check
    T, tt, dt = T_mod, 0.0, 0.1
    while T < T_target:
        T += dt * (P - G * (T - T_mod)) / Cb
        tt += dt
    return {"t_s": t, "t_min": t / 60, "t_num_s": tt, "E_Wh": P * t / 3600,
            "T_ss_C": T_mod + dT_ss, "tau_s": tau}


def main():
    Cb, G = 50.0, 0.0417      # former tcs.yaml catalyst-bed node and link (commit 300f32c)
    p = C.former_prop()
    P = p["catbed_heater_w"]
    out = {"I1": {"C_J_K": Cb, "G_W_K": G, "P_W": P}}
    for Tm in (-10.0, 10.0, 25.0):
        out["I1"][f"Tmod_{int(Tm)}"] = preheat(Tm, P, Cb, G)
    # hold 190-230 C (thermostat), module at 10 C
    out["I1"]["hold_power_mid_W"] = G * (210.0 - 10.0)
    out["I1"]["hold_duty"] = G * (210.0 - 10.0) / P

    eps = C.load_yaml("subsystems/eps.yaml")
    cap = eps["battery"]["capacity_wh"]
    e20 = P * 20 * 60 / 3600
    out["I2"] = {"battery_Wh": cap, "E_20min_Wh": e20, "pct_of_battery": e20 / cap * 100,
                 "valve_E_450s_Wh": p["valve_power_w"] * 450 / 3600,
                 "soc_interlock_pct": p["interlocks"]["soc_min_pct"]}

    # I3 momentum
    aocs = C.load_yaml("subsystems/aocs.yaml")
    h_w = 0.030  # N m s per wheel (aocs.yaml comment, RW-0.03 class)
    el = math.radians(30.0)
    # aocs.yaml comment: X/Y ~ 2 cos30 cos45 h = 0.037 ; Z ~ 2 h = 0.060 (as written there)
    h_xy = 2 * math.cos(el) * math.cos(math.radians(45)) * h_w
    h_z = 2 * h_w
    d = p["thrust_offset_mm"] * 1e-3
    tau_bol = d * p["thrust_bol_n"]
    tau_eol = d * p["thrust_bol_n"] * p["tank_pressure_eol_bar"] / p["tank_pressure_bol_bar"]
    m_bol = p["sc_dry_mass_kg"] + p["propellant_mass_kg"]
    burns = {"CAM 29.4 mm/s": (0.0294, m_bol), "1 km raise 0.55 m/s": (0.5495, m_bol),
             "planner default 0.85 m/s": (0.85, m_bol), "disposal burn 5.72 m/s": (5.72, 12.21),
             "whole disposal 34.32 m/s": (34.32, 12.13)}
    rows = {}
    for k, (dv, m) in burns.items():
        H = d * m * dv
        rows[k] = {"dv": dv, "m": m, "H_Nms": H, "x_hxy": H / h_xy, "x_hz": H / h_z}
    mtq = 4.8e-5
    out["I3"] = {"h_wheel": h_w, "h_xy": h_xy, "h_z": h_z, "d_m": d, "tau_bol_mNm": tau_bol * 1e3,
                 "tau_eol_mNm": tau_eol * 1e3, "t_sat_bol_s_xy": h_xy / tau_bol,
                 "t_sat_eol_s_xy": h_xy / tau_eol, "mtq_torque_Nm": mtq,
                 "tau_over_mtq_bol": tau_bol / mtq, "burns": rows,
                 "max_torque_wheel_Nm": aocs["reaction_wheels"]["max_torque_nm"]}
    # I4
    dvmax_unb = h_xy / (d * m_bol)
    dvmax_bias = 2 * h_xy / (d * m_bol)
    d_need = h_xy / (12.21 * 5.72)
    H_disp = d * 12.17 * 34.32
    nseg = math.ceil(H_disp / (2 * h_xy))
    # magnetorquer dump of 2*h_xy: aocs.yaml measured 0.020 -> 0.001 in 2857 s; scale linearly [E]
    t_dump = 2857.0 * (2 * h_xy / 0.020)
    out["I4"] = {"dv_max_unbiased": dvmax_unb, "dv_max_prebiased": dvmax_bias,
                 "d_needed_for_5p72_mm": d_need * 1e3, "H_disposal_Nms": H_disp,
                 "segments_prebiased": nseg, "t_dump_per_segment_s": t_dump,
                 "dv_max_unbiased_z": h_z / (d * m_bol)}

    # I5 trade (datasheets, SOURCES section E; ch12 Table 12.2 consistent)
    m0 = m_bol
    req = 64.14
    opts = {
        "EOSAT-1 baseline (LMP-103S blowdown)": {"I": 802.8, "isp": 204.6, "F": 0.33, "P_W": 12.0, "src": "prop.yaml"},
        "VACCO MiPS (R134a cold gas)": {"I": 250.0, "isp": 40.0, "F": 0.010, "P_W": None, "src": "VACCO-MIPS"},
        "Busek BGT-X5 (ASCENT)": {"I": 565.0, "isp": 222.5, "F": 0.5, "P_W": 20.0, "src": "BUSEK-BGTX5"},
        "ENPULSION NANO R3 (indium FEEP)": {"I": 5300.0, "isp": 2500.0, "F": 350e-6, "P_W": 45.0, "src": "ENPULSION-NANO"},
        "ThrustMe NPT30-I2-1U (iodine ion), at the EOSAT-1 design Isp": {"I": 5500.0, "isp": 1165.0, "F": 0.8e-3, "P_W": 60.0, "src": "THRUSTME-NPT30"},
    }
    tr = {}
    for k, o in opts.items():
        c = o["isp"] * C.G0
        mp = o["I"] / c
        dv = c * math.log(m0 / (m0 - mp))
        # impulse needed for req on a spacecraft of initial mass m0: m0 c (1 - exp(-dv/c))
        I_req = m0 * c * (1 - math.exp(-req / c))
        t_disp = 5.72 * 12.2 / o["F"]
        tr[k] = {"dv_m_s": dv, "meets": dv >= req, "I_req_Ns": I_req, "units_needed": I_req / o["I"],
                 "t_5p72_s": t_disp, "P_W": o["P_W"], "src": o["src"]}
    out["I5"] = tr
    # I6 iodine thruster offset momentum per 20-min arc and for the whole disposal
    io = C.iodine()
    tq = io["offset_m"] * io["F"]
    out["I6"] = {"torque_uNm": tq * 1e6, "H_arc_mNms": tq * C.ARC_S * 1e3,
                 "arc_over_hxy": tq * C.ARC_S / h_xy,
                 "H_disposal_Nms": io["offset_m"] * io["m0"] * 35.60,
                 "note": "per-arc momentum is dumped by the magnetorquers between arcs"}
    C.dump("ch13_interfaces", out)
    import json
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
