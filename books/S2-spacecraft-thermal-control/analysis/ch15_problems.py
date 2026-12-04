"""S2 Chapter 15 -- numerical answers to the end-of-chapter problems and small in-text numbers."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
au = json.loads((HERE / "ch15_limits_audit.json").read_text())
sh = json.loads((HERE / "ch15_stuck_heater.json").read_text())
tr = json.loads((HERE / "ch15_trends.json").read_text())
fd = json.loads((HERE / "ch15_fpa_duty.json").read_text())
ans = {}
ans["P1"] = {"imager_aft": [-10, 50], "red": [-5, 45], "yellow": [0, 40]}
ans["P2"] = {k: sh[k]["times_min"] for k in ("battery_hot", "battery_nominal")}
# P15.3 catbed preheat from the prop-module temperature (nominal, +8 C) to 190 C
C, G, P = 50.0, 0.0417, 12.0
tau = C / G
for Tp in (8.0, -11.7):
    Tinf = Tp + P / G
    t = tau * math.log((Tinf - Tp) / (Tinf - 190.0))
    ans.setdefault("P3", {})[f"from_{Tp:+.1f}C"] = {"tau_s": tau, "T_inf_C": Tinf, "t_min": t / 60,
                                                    "energy_Wh": P * t / 3600}
ans["P5"] = {"season_my_K": tr["season_delta_K"]["panel_my"], "sens_my_per_0p01": tr["sens_K_per_0p01_dalpha"]["panel_my"],
             "sens_mz_per_0p01": tr["sens_K_per_0p01_dalpha"]["panel_mz"],
             "dalpha_0p05_my_K": 5 * tr["sens_K_per_0p01_dalpha"]["panel_my"],
             "dalpha_0p05_mz_K": 5 * tr["sens_K_per_0p01_dalpha"]["panel_mz"],
             "dalpha_0p05_py_K": 5 * tr["sens_K_per_0p01_dalpha"]["panel_py"]}
ans["P6"] = au["heater_rates"]
ans["P7"] = au["consistency"]["heater_power"]
ans["fpa"] = {k: fd[k] for k in ("hot_dmax_hold", "hot_dmax_ready", "nominal_dmax_hold", "nominal_dmax_ready", "period_min",
                                 "sink_max_hold_C", "sink_max_ready_C")}
ans["fpa"]["minutes"] = {k: fd[k] * fd["period_min"] for k in ("hot_dmax_hold", "hot_dmax_ready", "nominal_dmax_hold",
                                                               "nominal_dmax_ready")}
(HERE / "ch15_problems.json").write_text(json.dumps(ans, indent=1))
print(json.dumps(ans, indent=1))
