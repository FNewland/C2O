#!/usr/bin/env python3
"""S2 Chapter 7: insulation numbers for EOSAT-1.

  WE7.1  Ideal N-shield effective emittance 1/((N+1)(2/eps - 1)) (H7) and the
         layer-density correlation of NASA-CR-134477 Eq. (4-14), preconditioned
         silk net / double-aluminised Mylar:
           q = C_s Nbar^2.56 T_m (T_H - T_C)/(N_s + 1) + C_r eps_TR (T_H^4.67 - T_C^4.67)/N_s
           C_s = 8.95e-8, C_r = 5.39e-10, eps_TR = 0.031, Nbar layers/cm, T in K, q in W/m^2,
         T_m taken as the mean boundary temperature [ASSUMPTION: the excerpt does not define T_m].
         eps_eff = q / (sigma (T_H^4 - T_C^4)).  Checks: N = 0 parallel plates; the radiation
         term against the ideal result at the same eps.
  WE7.2  Why EOSAT-1 flies no external MLI: blanket every face but the -Z radiator and
         size the radiator for +20 C.
  WE7.3  Battery: the configuration has no radiative coupling from the battery; add the
         physical one (BPX box, eps 0.8 [ASSUMPTION]) and then a blanket over it, and
         recompute heater duty in the cold-season load shed with the full network
         (ch06_network), tumbling attitude as the simulator uses with the AOCS off.
         Check: the configured network reproduces the simulator's 49 % duty; hand
         quasi-steady duty sum G (T_hold - T_k) / P.
  Problems 7.1-7.6.

Run: python3 ch07_mli.py -> ch07_mli.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ch06_network import Model, ENV, HEATERS, SIGMA, K0, NET, loads, stats, SUMMARY

HERE = Path(__file__).resolve().parent
CS, CR, EPS_TR, NEXP = 8.95e-8, 5.39e-10, 0.031, 2.56


def eps_ideal(N: int, e: float) -> float:
    return 1.0 / ((N + 1) * (2.0 / e - 1.0))


def eps_ideal_two(N: int, e_in: float, e_out: float, e: float) -> float:
    """N shields of emittance e (both sides) between boundaries e_in and e_out."""
    R = (1 / e_in + 1 / e - 1) + (N - 1) * (2 / e - 1) + (1 / e + 1 / e_out - 1) if N > 0 else (1 / e_in + 1 / e_out - 1)
    return 1.0 / R


def lockheed(Ns: int, Nbar: float, TH: float, TC: float) -> dict:
    Tm = 0.5 * (TH + TC)
    q_s = CS * Nbar ** NEXP * Tm * (TH - TC) / (Ns + 1)
    q_r = CR * EPS_TR * (TH ** 4.67 - TC ** 4.67) / Ns
    q = q_s + q_r
    return {"q_W_m2": q, "q_solid": q_s, "q_rad": q_r, "solid_share": q_s / q, "eps_eff": q / (SIGMA * (TH ** 4 - TC ** 4)),
            "eps_eff_rad_only": q_r / (SIGMA * (TH ** 4 - TC ** 4))}


def main() -> dict:
    out = {}
    TH, TC = 290.0, 250.0
    # WE7.1
    out["WE7_1"] = {"ideal_N20_e0.03": eps_ideal(20, 0.03), "ideal_N20_e0.031": eps_ideal(20, EPS_TR),
                    "check_N0": eps_ideal(0, 0.03), "check_parallel_plates": 1 / (2 / 0.03 - 1),
                    "lockheed": {f"{nb:g}": lockheed(20, nb, TH, TC) for nb in (10, 20, 30, 60)},
                    "TH_K": TH, "TC_K": TC}
    out["curve"] = {"N": list(range(1, 61)),
                    "ideal": [eps_ideal(n, EPS_TR) for n in range(1, 61)],
                    "lockheed_10": [lockheed(n, 10, TH, TC)["eps_eff"] for n in range(1, 61)],
                    "lockheed_20": [lockheed(n, 20, TH, TC)["eps_eff"] for n in range(1, 61)],
                    "lockheed_30": [lockheed(n, 30, TH, TC)["eps_eff"] for n in range(1, 61)]}

    # WE7.2 why no external MLI
    m = Model()
    inp = m.orbit_inputs(-31.2, ENV["nominal"])
    i_mz = m.idx["panel_mz"]
    s_mz = next(s for s in m.surfaces if s["node"] == "panel_mz")
    q_mz_per_m2 = float(inp["q_abs"][:, i_mz].mean()) / s_mz["A"]
    T_r = 293.15
    q_rej = s_mz["eps"] * SIGMA * T_r ** 4 - q_mz_per_m2
    P_int = 23.7
    A_blank = sum(s["A"] for s in m.surfaces if s["wing"] is None and s["node"] != "panel_mz")
    leak = 0.02 * SIGMA * (T_r ** 4 - 250.0 ** 4) * A_blank
    A_req = (P_int + leak) / q_rej
    out["WE7_2"] = {"q_abs_mz_W_m2": q_mz_per_m2, "offset_fraction_at_20C": q_mz_per_m2 / (s_mz["eps"] * SIGMA * T_r ** 4),
                    "load_W": P_int + leak, "eps_mz": s_mz["eps"], "q_net_rej_W_m2_at_20C": q_rej,
                    "A_blanketed_m2": A_blank, "blanket_leak_W": leak, "P_int_W": P_int,
                    "A_radiator_required_m2": A_req, "A_mz_m2": s_mz["A"], "ratio": A_req / s_mz["A"],
                    "T_mz_alone_C": ((P_int + leak + q_mz_per_m2 * s_mz["A"]) / (s_mz["eps"] * SIGMA * s_mz["A"])) ** 0.25 - K0}

    # WE7.3 battery blanket, cold-season load shed, heater lines on
    summ = json.loads(SUMMARY.read_text(encoding="utf-8"))
    eng = summ["cold_htr"]
    P = {"obc": 3.0, "structure": 3.0, "ttc": 1.5}
    A_bpx = 2 * (0.093 * 0.086 + 0.093 * 0.041 + 0.086 * 0.041)
    eps_bpx = 0.80
    variants = {"configured": {}, "with_radiation": {("Rnew", "battery", "structure"): eps_bpx * A_bpx},
                "blanketed": {("Rnew", "battery", "structure"): 0.02 * A_bpx}}
    res = {}
    for tag, ov in variants.items():
        mv = Model(overrides=ov)
        inpv = mv.orbit_inputs(-30.44, ENV["cold"], attitude="tumble")
        r = mv.periodic(inpv, P, HEATERS)
        st = stats(r["T"], mv.names)
        res[tag] = {"duty_battery": r["duty"]["battery"], "duty_obc": r["duty"]["obc"],
                    "battery": st["battery"], "structure": st["structure"], "panel_py": st["panel_py"],
                    "obc": st["obc"], "payload": st["payload"], "panel_mz": st["panel_mz"],
                    "battery_trace_C": (r["T"][:, mv.idx["battery"]] - K0).tolist(),
                    "energy_closure_J": r["energy_closure_J"]}
    # hand quasi-steady check on the configured case with orbit-mean sink temperatures
    c = res["configured"]
    Tb = c["battery"]["mean"]
    duty_hand = (0.25 * (Tb - c["panel_py"]["mean"]) + 0.05 * (Tb - c["structure"]["mean"])) / 8.0
    rad_lin = 4 * SIGMA * eps_bpx * A_bpx * (Tb + K0) ** 3
    out["WE7_3"] = {"A_bpx_m2": A_bpx, "eps_bpx_assumed": eps_bpx, "epsA_m2": eps_bpx * A_bpx,
                    "G_rad_lin_W_per_K": rad_lin, "G_cond_W_per_K": 0.30,
                    "epsA_blanket_m2": 0.02 * A_bpx, "variants": res, "duty_hand_configured": duty_hand,
                    "engine_cold_htr": {"duty": eng["htr_bat_duty"], "battery": eng["battery"],
                                        "structure": eng["structure"], "panel_py": eng["panel_py"],
                                        "payload": eng["payload"]}}

    # problems
    pr = {}
    pr["P7_1_eps_eff_N10_ein0.85_eout0.05_e0.03"] = eps_ideal_two(10, 0.85, 0.05, 0.03)
    pr["P7_1_symmetric_check_equals_ideal"] = eps_ideal_two(10, 0.03, 0.03, 0.03) - eps_ideal(10, 0.03)
    q_leak = lambda e: e * SIGMA * (290.0 ** 4 - 250.0 ** 4) * 0.01
    pr["P7_2_leak_W_eps0.02_0.01m2"] = q_leak(0.02)
    pr["P7_2_leak_W_lockheed_N20_20pcm"] = lockheed(20, 20, 290, 250)["q_W_m2"] * 0.01
    e_b = lockheed(20, 20, 290, 250)["eps_eff"]
    e_seam = 1 / (2 / 0.8 - 1)
    pr["P7_3_eps_blanket"] = e_b
    pr["P7_3_eps_seam_gap"] = e_seam
    pr["P7_3_eps_with_5pct_seam"] = 0.95 * e_b + 0.05 * e_seam
    pr["P7_3_factor"] = (0.95 * e_b + 0.05 * e_seam) / e_b
    # P7.4 (replaces the plan's vent problem): a 10 mm hole through a 0.01 m2 blanket
    a_hole = math.pi * 0.005 ** 2
    pr["P7_4_hole_area_m2"] = a_hole
    pr["P7_4_eps_with_hole"] = (e_b * (0.01 - a_hole) + 1.0 * a_hole) / 0.01
    # P7.5 low-e tape (eps 0.05) on the battery vs blanket (0.02), linearised conductance at 280 K
    pr["P7_5_G_tape_W_per_K"] = 4 * SIGMA * 0.05 * A_bpx * 280.0 ** 3
    pr["P7_5_G_blanket_W_per_K"] = 4 * SIGMA * 0.02 * A_bpx * 280.0 ** 3
    pr["P7_5_G_bare_W_per_K"] = 4 * SIGMA * eps_bpx * A_bpx * 280.0 ** 3
    pr["P7_5_tape_recovery_vs_blanket"] = ((pr["P7_5_G_bare_W_per_K"] - pr["P7_5_G_tape_W_per_K"])
                                           / (pr["P7_5_G_bare_W_per_K"] - pr["P7_5_G_blanket_W_per_K"]))
    # P7.6 compression: 20 -> 60 layers/cm
    l20, l60 = lockheed(20, 20, 290, 250), lockheed(20, 60, 290, 250)
    pr["P7_6_solid_term_ratio"] = l60["q_solid"] / l20["q_solid"]
    pr["P7_6_eps_eff_20"] = l20["eps_eff"]
    pr["P7_6_eps_eff_60"] = l60["eps_eff"]
    out["problems"] = pr
    (HERE / "ch07_mli.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: v for k, v in o["WE7_1"].items()}, indent=1, default=float))
    print(json.dumps(o["WE7_2"], indent=1))
    w = o["WE7_3"]
    print({k: v for k, v in w.items() if k != "variants"})
    for t, v in w["variants"].items():
        print(t, {k: (round(x, 4) if isinstance(x, float) else {kk: round(vv, 2) for kk, vv in x.items()})
                  for k, x in v.items() if k != "battery_trace_C"})
    print(json.dumps(o["problems"], indent=1))
