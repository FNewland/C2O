#!/usr/bin/env python3
"""S2 Chapter 10, WE10.1: the EOSAT-1 FPA cooler.

Required COP at the -15 C setpoint, fraction of Carnot, the thermoelectric limit
(Goldsmid optimum-COP formula), and the achievable FPA floor against the sink
(payload node) temperature for the simulator's fraction-of-Carnot cooler law,
idle and imaging, compared with the harness payload temperatures per case.

Run: python3 ch10_cooler.py   (writes ch10_cooler.json)
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.optimize import brentq

import ch09_harness as h

K0 = h.K0
z = next(zz for zz in h.TCS["zones"] if zz["name"] == "fpa")
UA = z["capacitance_j_per_c"] / z["time_constant_s"]
P = float(h.TCS["fpa_cooler_power_w"])
ETA = float(h.TCS["fpa_cooler_carnot_fraction"])
Q_IMG = float(h.TCS["fpa_imaging_load_w"])
T_SET = float(h.TCS["fpa_cooler_target_c"])
MAX_LIFT = float(h.TCS["fpa_cooler_max_lift_k"])


def lift_fraction_carnot(sink_c: float, q_load: float, eta: float = ETA, p: float = P) -> float:
    """Steady lift of a fraction-of-Carnot cooler: UA dT^2 + (Q + eta P) dT - eta P Th = 0."""
    th = sink_c + K0
    b = q_load + eta * p
    return min(MAX_LIFT, (math.sqrt(b * b + 4 * UA * eta * p * th) - b) / (2 * UA))


def lift_by_root(sink_c: float, q_load: float, eta: float = ETA, p: float = P) -> float:
    """Second route: root of Qc(dT) - UA dT - Q = 0 by bracketing."""
    th = sink_c + K0
    f = lambda d: eta * p * (th - d) / d - UA * d - q_load
    return brentq(f, 1e-6, 200.0)


def cop_tec_max(tc: float, th: float, zt: float) -> float:
    """Goldsmid optimum-current COP of a single-stage thermoelectric cooler."""
    g = math.sqrt(1 + zt)
    return (tc / (th - tc)) * (g - th / tc) / (g + 1)


def lift_tec(sink_c: float, q_load: float, zt: float, p: float = P) -> float:
    """Lift a TEC at its optimum COP could hold with input p (largest dT with COP*p >= UA dT + Q)."""
    th = sink_c + K0
    f = lambda d: cop_tec_max(th - d, th, zt) * p - UA * d - q_load
    if f(1e-3) <= 0:
        return 0.0
    return brentq(f, 1e-3, 120.0)


def main() -> None:
    out = {"UA_W_per_K": UA, "P_W": P, "eta_carnot_model": ETA, "q_imaging_W": Q_IMG}
    # H6 reproduction at the historical +12 C sink
    th12 = 12.0 + K0
    tc = T_SET + K0
    lift12 = th12 - tc
    cop_req = UA * lift12 / P
    out["at_12C"] = {"lift_K": lift12, "Q_pumped_W": UA * lift12, "COP_required": cop_req,
                     "COP_carnot": tc / lift12, "fraction_carnot": cop_req / (tc / lift12),
                     "COP_tec_ZT0.73": cop_tec_max(tc, th12, 0.73), "COP_tec_ZT0.70": cop_tec_max(tc, th12, 0.70)}

    # Sinks per case from the harness (payload node orbit mean)
    cases = {}
    for name, conv in (("nominal_nocooler", "sim"), ("hot", "sim"), ("hot", "physical")):
        r = h.run_case(name, extraction=conv)
        cases[f"{name}_{conv}"] = r["mean"]["payload"]
    sinks = {"nominal_standby_cooler_sim_engine": 16.4, "hot_imaging_sim_engine": 37.9,
             "hot_imaging_harness_sim": cases["hot_sim"], "hot_imaging_harness_physical": cases["hot_physical"],
             "historic_fixed_sink": 12.0}
    floors = {}
    for k, s in sinks.items():
        q = Q_IMG if "imaging" in k else 0.0
        L = lift_fraction_carnot(s, q)
        floors[k] = {"sink_c": s, "q_load_W": q, "lift_K": L, "lift_root_check_K": lift_by_root(s, q),
                     "floor_c": s - L, "margin_to_-15_K": T_SET - (s - L),
                     "cop_needed_for_-15": (UA * (s - T_SET) + q) / P,
                     "carnot_fraction_needed_for_-15": (UA * (s - T_SET) + q) / P / ((T_SET + K0) / (s - T_SET)),
                     "tec_lift_ZT0.73_K": lift_tec(s, q, 0.73)}
    out["floors"] = floors
    # Sink temperature at which -15 C is just held (idle / imaging)
    out["sink_limit_for_-15_c"] = {
        "idle": brentq(lambda s: s - lift_fraction_carnot(s, 0.0) - T_SET, -40, 80),
        "imaging": brentq(lambda s: s - lift_fraction_carnot(s, Q_IMG) - T_SET, -40, 80),
        "idle_tec_ZT0.73": brentq(lambda s: s - lift_tec(s, 0.0, 0.73) - T_SET, -40, 40),
    }
    # Fig 10.1 curves
    sk = np.linspace(-10, 45, 111)
    out["fig10_1"] = {"sink_c": sk.tolist(),
                      "floor_idle": [s - lift_fraction_carnot(s, 0.0) for s in sk],
                      "floor_imaging": [s - lift_fraction_carnot(s, Q_IMG) for s in sk],
                      "floor_imaging_eta0157": [s - lift_fraction_carnot(s, Q_IMG, eta=out["at_12C"]["fraction_carnot"]) for s in sk],
                      "floor_tec_idle": [s - lift_tec(s, 0.0, 0.73) for s in sk]}
    # Problem 2: TEC COP at 27 K lift, ZT 0.7, hot side +12 C
    out["problems"] = {"P2_cop_tec_27K_ZT0.7": cop_tec_max(tc, th12, 0.70),
                       "P3_hot_margin_K": floors["hot_imaging_sim_engine"]["margin_to_-15_K"]}
    # Limiting-case check: zero load, eta -> 1 gives the Carnot lift where UA dT = P Tc/dT
    _th = 12.0 + K0
    out["check_carnot_limit_lift_K_uncapped"] = (math.sqrt((P) ** 2 + 4 * UA * P * _th) - P) / (2 * UA)
    out["check_carnot_limit_residual_W"] = (P * (_th - out["check_carnot_limit_lift_K_uncapped"])
                                            / out["check_carnot_limit_lift_K_uncapped"]
                                            - UA * out["check_carnot_limit_lift_K_uncapped"])
    (h.HERE / "ch10_cooler.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k != "fig10_1"}, indent=1, default=float))


if __name__ == "__main__":
    main()


def bus_cost() -> dict:
    """10.4.3: cost of the cooler's 15 W on the bus (engine values, OBC_THERMAL_ANALYSIS 8.1)."""
    d = {"structure_rise_K": 23.1 - 9.9, "obc_rise_K": 27.6 - 14.4, "imager_rise_K": 16.4 - 10.9}
    d["slope_K_per_W"] = d["structure_rise_K"] / 15.0
    d["imager_if_followed_structure_c"] = 10.9 + d["structure_rise_K"]
    return d


if __name__ == "__main__":
    _p = h.HERE / "ch10_cooler.json"
    _d = json.loads(_p.read_text())
    _d["bus_cost_10_4_3"] = bus_cost()
    _p.write_text(json.dumps(_d, indent=1, default=float))
    print(_d["bus_cost_10_4_3"])
