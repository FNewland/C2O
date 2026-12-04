"""S2 Chapter 13 -- numerical answers to the end-of-chapter problems (reads the chapter's JSON outputs)."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
lv = json.loads((HERE / "ch13_test_levels.json").read_text())
st = json.loads((HERE / "ch13_stabilisation.json").read_text())
chm = json.loads((HERE / "ch13_chamber.json").read_text())
R = 0.1 / 3600
ans = {}
# P13.1 OBC test levels, Chapter 1 reading (design range = AFT) and GEVS
aft = (-25.0, 65.0)
ans["P1"] = {"ecss_pred_band_pre": [aft[0] + 10, aft[1] - 10], "ecss_accept": [aft[0] - 5, aft[1] + 5],
             "ecss_qual": [aft[0] - 10, aft[1] + 10], "gevs_pf": [aft[0] - 10, aft[1] + 10],
             "gevs_pred_band": [aft[0] + 5, aft[1] - 5]}
# P13.2 structure single node from 5 K
tau = st["single_node"]["tau_all_s"]
t = tau * math.log(5 / (tau * R))
ans["P2"] = {"tau_h": tau / 3600, "t_star_h": t / 3600, "with_hold_h": t / 3600 + 4}
# P13.3 battery fixed setpoint
ans["P3"] = {"cold_test_C": 5.0 - 0.5 - 5.0, "hot_test_C": lv["units"]["battery (BPX, charge)"]["gevs_B_test"][1]}
# P13.4 -Y face, hot case
f = chm["faces"]["hot_op"]["panel_my"]
c = chm["flight_vs_chamber_hot"]["panel_my"]
ans["P4"] = {"Q_avg": f["Q_avg_W"], "Q_max": f["Q_max_W"], "Q_min": f["Q_min_W"], "flight_min": c["flight_min"],
             "flight_max": c["flight_max"], "chamber": c["chamber"]}
# P13.5 chamber time
cp = st["campaign"]
ans["P5"] = {k: cp[k]["total_chamber_h"] for k in ("tailored_4cyc", "tailored_12cyc", "gevs24_4cyc", "gevs24_12cyc")}
# P13.6 thermocouples: one per network node except wings + one per body face extra + 2 on each heater
ans["P6"] = {"nodes": 14, "faces_extra": 6, "heater_pairs": 2 * 3, "harness_guard": 2, "total": 14 + 6 + 6 + 2}
# P13.7 outgassing: 20 g of adhesive with TML 0.8 %, CVCM 0.05 %
m = 20.0
ans["P7"] = {"tml_g": m * 0.008, "cvcm_g": m * 0.0005, "passes": True}
# P13.8 equivalent sinks of -Y face
ans["P8"] = {"hot": chm["faces"]["hot_op"]["panel_my"]["T_sink_C"], "cold": chm["faces"]["cold_op"]["panel_my"]["T_sink_C"],
             "survival": chm["faces"]["survival"]["panel_my"]["T_sink_C"]}
# P13.9 battery node from 5 K
tb = 540 / 0.30
ans["P9"] = {"tau_s": tb, "t_star_h": tb * math.log(5 / (tb * R)) / 3600}
(HERE / "ch13_problems.json").write_text(json.dumps(ans, indent=1))
print(json.dumps(ans, indent=1))
