"""S2 Chapter 14 -- numerical answers to the end-of-chapter problems."""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
cc = json.loads((HERE / "ch14_correlation.json").read_text())
inf = json.loads((HERE / "ch14_inflight.json").read_text())
ans = {}
# P14.1 supplied data set: model minus test at 10 sensors (K), heater duty model 0.52 vs test 0.47
dT = np.array([1.8, -0.6, 2.4, 0.9, -1.1, 3.6, 0.2, 1.5, -0.4, 5.6])
ans["P1"] = {"mean": float(dT.mean()), "sd": float(dT.std(ddof=1)), "over_5": int(np.sum(np.abs(dT) > 5)),
             "duty_err_pts": 5.0, "pass_mean": bool(abs(dT.mean()) < 1), "pass_sd": bool(dT.std(ddof=1) < 2.5)}
# P14.2 identifiability pair
p = cc["top_correlations"][0]
ans["P2"] = {"pair": p[:2], "corr": p[2], "sd_GmZ_3case": cc["fitted_1sd_ln"]["G_panel_mZ"],
             "sd_GmZ_4case": cc["fit4_1sd_ln"]["G_panel_mZ"],
             "sd_eA_3case": cc["fitted_1sd_ln"]["eA_internal"], "sd_eA_4case": cc["fit4_1sd_ln"]["eA_internal"]}
# P14.3 battery mount conductance from heater duty, cold operational case (truth values)
t = cc["truth_C"]["cold_op"]
duty = cc["truth_duty"]["cold_op"]
P_h, P_int, G_str = 8.0 * duty, 0.7, 0.05
G_py = (P_h + P_int - G_str * (t["battery"] - t["structure"])) / (t["battery"] - t["panel_py"])
ans["P3"] = {"duty": duty, "P_heater_W": P_h, "T_bat": t["battery"], "T_py": t["panel_py"], "T_str": t["structure"],
             "G_bat_py_W_per_K": G_py, "configured": 0.25}
# sensitivity of that estimate to a 0.5 K error in the +Y panel reading
G_py_err = (P_h + P_int - G_str * (t["battery"] - t["structure"])) / (t["battery"] - t["panel_py"] - 0.5)
ans["P3"]["G_if_py_reads_0p5K_high"] = G_py_err
# P14.4 flight prediction uncertainty
ans["P4"] = {"formal_2sd_K": cc["flight_hot_2sd_K"], "start_error_K": cc["flight_hot_error_at_start_K"]}
# P14.5 samples per orbit
period_min = 86400 / 15.24 / 60
ans["P5"] = {"samples_per_orbit": period_min, "eclipse_samples_cyl_beta31": period_min * 0.354,
             "n_samples_3orbits": inf["n_samples"]}
# P14.6 eps_external vs eA_internal
ans["P6"] = {"sd_eps": cc["fitted_1sd_ln"]["eps_external"], "sd_eA": cc["fitted_1sd_ln"]["eA_internal"],
             "factor_eA_1sd": math.exp(cc["fitted_1sd_ln"]["eA_internal"]),
             "cond": cc["condition_number"]}
ans["text"] = {"G_rad_mZ_back_300K": 4 * 5.670374419e-8 * 0.003 * 300.0 ** 3,
               "emissivity_10pct_hot_K": -73.0 * math.log(1.1), "dT_deps_single_node_300K": -300.0 / 4}
(HERE / "ch14_problems.json").write_text(json.dumps(ans, indent=1))
print(json.dumps(ans, indent=1))
