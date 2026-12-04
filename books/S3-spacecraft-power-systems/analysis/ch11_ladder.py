#!/usr/bin/env python3
"""S3 chapter 11, WE11.1 and WE11.2 -- the protection ladder in SoC terms,
healthy and with one cell failed.

Inputs: simulation.yaml eps.bus_protection and eps.load_shed (levels, restore
hysteresis, SoC stages); eps.yaml battery (linear OCV 24.0-33.6 V, 8S,
100 Wh, R 0.05 ohm); EXT-S3-05 R0 0.32 ohm; nominal orbit-minimum SoC from
power_budget.py (nominal, worst beta 86.86 %, longest eclipse 85.25 %).

Computed:
  * SoC at each voltage rung on the open-circuit line (healthy 8S);
  * SoC at which the LOADED bus reaches each rung, bus = OCV - I R,
    I = P / OCV, for 22.9 W (nominal) and 46.5 W (continuous imaging, the
    'worst' profile load), R = 0.05 and 0.32 ohm;
  * one cell shorted, physical model: 7 healthy cells, OCV7 = 7/8 OCV8;
  * one cell failed, simulator model: OCV8 - 3.7 V (eps_basic);
  * charge voltage per remaining cell if the charger still regulates the
    pack at 33.6 V (or 32.0 V);
  * a cell-count-aware ladder (levels scaled by 7/8).
Outputs printed and out/ch11_ladder.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
bat = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))["battery"]
V0, V1 = bat["soc_0_v"], bat["soc_100_v"]
SPAN = V1 - V0
bp = sim["bus_protection"]
lv = sim["load_shed"]["levels_v"]
HYST = sim["load_shed"]["restore_hysteresis_v"]

RUNGS = [("uv_v (payload shed, UV flag)", bp["uv_v"]),
         ("fpa_cooler shed", lv["fpa_cooler"]),
         ("eps_safe_v (EPS safe)", bp["eps_safe_v"]),
         ("ttc_tx shed", lv["ttc_tx"]),
         ("aocs_wheels shed", lv["aocs_wheels"]),
         ("aocs_safe_v / prop shed", bp["aocs_safe_v"]),
         ("cascade_v", bp["cascade_v"])]
SOC_NOM_MIN = {"worst_beta": 86.86, "longest_eclipse": 85.25}


def soc8(v):
    return (v - V0) / SPAN * 100


def soc_loaded(level, p, r, n_cells=8, offset=0.0):
    """SoC at which the loaded bus reaches `level` (bisection)."""
    lo, hi = 0.0, 100.0
    for _ in range(60):
        mid = (lo + hi) / 2
        ocv = (V0 + SPAN * mid / 100) * n_cells / 8 - offset
        i = p / ocv
        if ocv - i * r > level:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def main():
    res = {"rungs": [], "restore_v": bp["uv_v"] + HYST, "restore_soc": soc8(bp["uv_v"] + HYST)}
    for name, v in RUNGS:
        row = {"rung": name, "V": v, "soc_ocv_8S": soc8(v),
               "soc_loaded_22.9W_R0.05": soc_loaded(v, 22.9, 0.05),
               "soc_loaded_22.9W_R0.32": soc_loaded(v, 22.9, 0.32),
               "soc_loaded_46.5W_R0.32": soc_loaded(v, 46.5, 0.32),
               "soc_ocv_7S": soc_loaded(v, 0.0, 0.0, 7),
               "soc_ocv_sim_cellfail": soc_loaded(v, 0.0, 0.0, 8, 3.7),
               "V_cell_aware_7S": v * 7 / 8}
        res["rungs"].append(row)
    for k, s in SOC_NOM_MIN.items():
        v = V0 + SPAN * s / 100
        res[f"ocv_at_nominal_min_{k}"] = v
        res[f"headroom_to_uv_V_{k}"] = v - bp["uv_v"]
        res[f"headroom_to_uv_soc_{k}"] = s - soc8(bp["uv_v"])
        res[f"bus_7S_at_nominal_min_{k}"] = v * 7 / 8
        res[f"bus_simfail_at_nominal_min_{k}"] = v - 3.7
    res["full_charge_7S_V"] = V1 * 7 / 8
    res["full_charge_7S_4p0_V"] = 4.0 * 7
    res["cell_V_if_pack_held_33p6_7cells"] = 33.6 / 7
    res["cell_V_if_pack_held_32p0_7cells"] = 32.0 / 7
    res["soc_stages"] = sim["load_shed"]["soc_stage_thresholds_pct"]
    (OUT / "ch11_ladder.json").write_text(json.dumps(res, indent=1))
    print(f"{'rung':30s} {'V':>5s} {'SoC8':>6s} {'L22.9/.05':>9s} {'L22.9/.32':>9s} {'L46.5/.32':>9s} "
          f"{'SoC7S':>6s} {'SoCsim':>6s} {'V7/8':>6s}")
    for r in res["rungs"]:
        print(f"{r['rung']:30s} {r['V']:5.1f} {r['soc_ocv_8S']:6.1f} {r['soc_loaded_22.9W_R0.05']:9.1f} "
              f"{r['soc_loaded_22.9W_R0.32']:9.1f} {r['soc_loaded_46.5W_R0.32']:9.1f} {r['soc_ocv_7S']:6.1f} "
              f"{r['soc_ocv_sim_cellfail']:6.1f} {r['V_cell_aware_7S']:6.2f}")
    for k in list(res):
        if k not in ("rungs",):
            print(k, res[k])


if __name__ == "__main__":
    main()
