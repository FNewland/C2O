#!/usr/bin/env python3
"""Ch. 15 -- Battery state-of-charge budget from the last charge to LEOP, and
separation/RF timer margins.

Inputs
  sim/configs/eosat1/subsystems/eps.yaml : capacity 100 Wh, 28.8 V nominal, OBC 6 W, RX 1.5 W,
      body-panel cell areas, loss stack (K at BOL);
  sim/configs/eosat1/simulation.yaml     : LEOP initial SoC 90 %, separation timer 1800 s;
  GomSpace BPX datasheet DS 1076870 v1.1.0 [GS-BPX], Table 2.2: standby current with ENA inactive
      25/50/120 uA (min/typ/max), ENA active 3.5/5.0/8.0 mA, self-discharge with the ground
      breaker disconnected 30 uA;
  SpaceX RPUG v11 Table 4-12 [SPX-RPUG]: PPF up to 45 days, encapsulated in hangar up to 40 days,
      on pad up to 5 days, total about 90 days;
  O1 Ch. 14: LEOP-007 needs SoC > 60 %, LEOP-002 defers activity below 50 %;
  power_budget eclipse fraction range 0.351-0.372 (tools/TOOL_MAP.md row for sim/tools/power_budget.py).
Assumptions (stated in the chapter)
  [ASSUMPTION] cell self-discharge 2 %/month at 15-25 C (sensitivity 1 and 3 %/month);
  [ASSUMPTION] no spacecraft-side drain behind the deployment switches (CDS 2.3.1);
  [ASSUMPTION] up to 3 h from launch to dispenser deployment;
  [ASSUMPTION] OBC + RX (7.5 W) on from separation (EPS manual 01 sec. 2.5; conservative);
  [ASSUMPTION] tumbling body cells: orbit-mean projected area A/4 per face (random tumble).
Checks
  * Wh and Ah routes for the standby drain agree;
  * limiting case: zero drain leaves the SoC unchanged;
  * generation estimate bounded by the all-faces-normal maximum.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def main():
    eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
    sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))
    cap_wh = float(eps["battery"]["capacity_wh"]) if "battery" in eps else float(eps["capacity_wh"])
    v_nom = 28.8
    cap_ah = cap_wh / v_nom
    soc_sim = float(sim["eps"]["initial"]["soc_pct"])
    timer_s = float(sim["phases"]["separation_timer_s"])
    p_leop = float(eps["obc_power_w"]) + float(eps["transponder_rx_power_w"])

    i_std = {"min": 25e-6, "typ": 50e-6, "max": 120e-6}
    i_ena = {"min": 3.5e-3, "typ": 5.0e-3, "max": 8.0e-3}
    sd_month = {"low": 1.0, "base": 2.0, "high": 3.0}   # %/month [ASSUMPTION]

    def soc_after(days, i_a, sd_pct_month, soc0=100.0):
        drain_ah = i_a * days * 24.0
        drain_pct = 100.0 * drain_ah / cap_ah
        sd_pct = sd_pct_month * days / 30.4375
        return soc0 - drain_pct - sd_pct, drain_pct, sd_pct

    cases = {"nominal_30d": 30, "problem_60d": 60, "rpug_total_90d": 90}
    res = {"inputs": {"cap_wh": cap_wh, "cap_ah": cap_ah, "soc_sim_pct": soc_sim, "timer_s": timer_s,
                      "p_leop_w": p_leop, "i_standby_A": i_std, "i_ena_active_A": i_ena,
                      "self_discharge_pct_month": sd_month}, "ground": {}}
    for cname, d in cases.items():
        row = {}
        for k, i in i_std.items():
            for s_k, s in sd_month.items():
                soc, dp, sp = soc_after(d, i, s)
                row[f"{k}_{s_k}"] = {"soc_pct": soc, "drain_pct": dp, "selfdis_pct": sp}
        res["ground"][cname] = row
    # required charge to reach the simulator's 90 % at launch, worst case
    worst = res["ground"]["rpug_total_90d"]["max_high"]
    res["required_charge_for_90pct_after_90d_worst"] = 90.0 + worst["drain_pct"] + worst["selfdis_pct"]
    base90 = res["ground"]["rpug_total_90d"]["max_base"]
    res["required_charge_for_90pct_after_90d_base"] = 90.0 + base90["drain_pct"] + base90["selfdis_pct"]
    # latest charge date that still gives >= 90 % at launch from 100 %, max drain, base self-discharge
    rate_pct_day = 100.0 * i_std["max"] * 24 / cap_ah + sd_month["base"] / 30.4375
    res["max_days_100_to_90_maxdrain_base"] = 10.0 / rate_pct_day
    rate_hi = 100.0 * i_std["max"] * 24 / cap_ah + sd_month["high"] / 30.4375
    res["max_days_100_to_90_maxdrain_high"] = 10.0 / rate_hi
    # configuration error: ENA left active
    ena = {}
    for k, i in i_ena.items():
        pct_day = 100.0 * i * 24 / cap_ah
        ena[k] = {"pct_per_day": pct_day, "days_100_to_60": 40.0 / pct_day, "days_100_to_0": 100.0 / pct_day}
    res["ena_active_error"] = ena

    # launch to separation and LEOP
    t_launch_dep_h = 3.0
    soc_launch = res["ground"]["rpug_total_90d"]["max_base"]["soc_pct"]
    dep_drain_pct = 100.0 * i_std["max"] * t_launch_dep_h / cap_ah
    soc_sep = soc_launch - dep_drain_pct
    hours_to_60_nogen = (soc_sep - 60.0) / 100.0 * cap_wh / p_leop
    hours_to_60_nogen_sim = (soc_sim - 60.0) / 100.0 * cap_wh / p_leop
    hours_to_50_nogen = (soc_sep - 50.0) / 100.0 * cap_wh / p_leop
    # tumbling body-cell generation
    al = eps["array_losses"]
    k_bol = (1361.0 * float(eps["cell_efficiency"]) * al["inherent_degradation"]
             * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"]))
             * 0.97 * al["harness_efficiency"])
    sp = eps["solar_panels"]
    body_area = sum(float(sp[k]) for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2", "pz_area_m2", "mz_area_m2"))
    mean_proj = body_area / 4.0
    ecl_worst = 0.372
    gen_tumble = k_bol * mean_proj * (1 - ecl_worst)
    gen_max_face = k_bol * float(sp["px_area_m2"]) * (1 - ecl_worst)   # bound: largest face held normal
    res["leop"] = {"t_launch_to_deploy_h": t_launch_dep_h, "soc_launch_90d_maxdrain_base": soc_launch,
                   "soc_sep_90d": soc_sep, "dep_drain_pct": dep_drain_pct,
                   "hours_to_60_nogen_from_sep": hours_to_60_nogen,
                   "hours_to_60_nogen_from_sim90": hours_to_60_nogen_sim,
                   "hours_to_50_nogen_from_sep": hours_to_50_nogen,
                   "k_bol_w_m2": k_bol, "body_cell_area_m2": body_area, "mean_projected_area_m2": mean_proj,
                   "eclipse_fraction_worst": ecl_worst, "gen_tumble_orbit_avg_w": gen_tumble,
                   "gen_bound_largest_face_w": gen_max_face, "net_tumble_w": gen_tumble - p_leop}
    # timers: CDS 30 min deployables, 45 min RF; setting needed for a timer of given tolerance
    tm = {}
    for tol in (0.0001, 0.01, 0.05):
        tm[f"{tol:g}"] = {"set_for_30min_s": 1800.0 / (1 - tol), "set_for_45min_s": 2700.0 / (1 - tol)}
    res["standby_max_pct_per_day"] = 100.0 * i_std["max"] * 24 / cap_ah
    res["extra_15min_timer_pct"] = 100.0 * p_leop * 0.25 / cap_wh
    res["timers"] = {"configured_s": timer_s, "cds_deployables_s": 1800.0, "cds_rf_s": 2700.0,
                     "margin_deployables_s": timer_s - 1800.0, "beacon_start_min_o1": 31.0,
                     "rf_shortfall_min": 45.0 - 31.0, "settings": tm}
    # checks
    d = 60
    ah = i_std["max"] * d * 24
    wh = ah * v_nom
    res["checks"] = {"drain_60d_max_Ah": ah, "drain_60d_max_Wh": wh, "pct_via_Ah": 100 * ah / cap_ah,
                     "pct_via_Wh": 100 * wh / cap_wh, "zero_drain_soc": soc_after(60, 0.0, 0.0)[0]}
    (HERE / "ch15_soc_budget.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    print(f"capacity {cap_wh} Wh = {cap_ah:.3f} Ah; LEOP load {p_leop} W")
    for cname, row in res["ground"].items():
        print(cname, {k: round(v["soc_pct"], 1) for k, v in row.items()})
    print("drain/self-discharge pct 90 d max/base:", round(base90["drain_pct"], 2), round(base90["selfdis_pct"], 2))
    print(f"required charge for 90 % after 90 d: base {res['required_charge_for_90pct_after_90d_base']:.1f} %, worst {res['required_charge_for_90pct_after_90d_worst']:.1f} %")
    print(f"max days 100->90: base {res['max_days_100_to_90_maxdrain_base']:.1f}, high sd {res['max_days_100_to_90_maxdrain_high']:.1f}")
    print("ENA active:", {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in ena.items()})
    print("LEOP:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["leop"].items()})
    print(f"standby max {res['standby_max_pct_per_day']:.4f} %/day; 15 min extra at {p_leop} W = {res['extra_15min_timer_pct']:.3f} %")
    print("timers:", res["timers"])
    print("checks:", res["checks"])


if __name__ == "__main__":
    main()
