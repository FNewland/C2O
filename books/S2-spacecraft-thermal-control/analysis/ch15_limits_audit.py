"""S2 Chapter 15 -- WE15.1 audit of EOSAT-1's thermal monitoring limits against the allowables, the
heating rates the monitoring must catch, and each other.

Inputs (all read from the configuration at run time)
  mcs/limits.yaml (ground yellow/red), monitoring/s12_definitions.yaml (onboard S12 monitors),
  subsystems/tcs.yaml (event_thresholds, thermal_runaway_rate_deg_per_min, heaters, network C),
  procedures/contingency/thermal_exceedance.md (CTG-004 yellow table, parsed),
  X1 allowables (BPX charge 0..45, iOBC -25..65).
Checks
  A. red inside the allowable: AFT_low <= red_low and red_high <= AFT_high (margin reported, K)
  B. yellow inside red
  C. yellow-to-red gap against the largest credible heating rate x response time. Largest rate = a
     stuck-on heater with the node adiabatic, P/C (an upper bound; conduction only slows it).
     Response times: onboard S12 = HK period 60 s + check interval 8 s; ground = one contact gap
     [ASSUMPTION: 90 min, about one orbit without contact, for a five-station high-latitude network].
  D. rate monitor (tcs.yaml thermal_runaway_rate_deg_per_min) against those rates
  E. agreement between the four places a limit is written (MCS, S12, TCS events, CTG-004 card)
Book rule for proposed limits (Section 15.1): red = AFT inset 5 K; yellow = red inset 5 K.
Output ch15_limits_audit.json.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
CFG = nl.CFG
lim = {r["param_id"]: r for r in yaml.safe_load((CFG / "mcs/limits.yaml").read_text())["limits"]}
s12 = yaml.safe_load((CFG / "monitoring/s12_definitions.yaml").read_text())
s12rows = {}
for r in s12["s12_definitions"]:
    s12rows.setdefault(r["param_id"], []).append(r)
ev = nl.TCS["event_thresholds"]
card = (CFG / "procedures/contingency/thermal_exceedance.md").read_text()
card_rows = {m.group(1): (float(m.group(2)), float(m.group(3)))
             for m in re.finditer(r"\|\s*\w+\s*\|\s*`[\w.]+`\s*\|\s*(0x[0-9A-F]+)\s*\|\s*([+-]?\d+) deg-C\s*\|\s*([+-]?\d+) deg-C", card)}

C = dict(zip(nl.load_network().names, nl.load_network().C))
HEAT = {h.node: h.power for h in nl.HEATERS.values()}
AFT = {0x0406: ("OBC", -25.0, 65.0, "obc"), 0x0407: ("battery (charge)", 0.0, 45.0, "battery"),
       0x0102: ("battery (EPS sensor)", 0.0, 45.0, "battery")}
T_ONBOARD = 60.0 + 8.0
T_GROUND = 90 * 60.0
RATE_MON = float(nl.TCS["event_thresholds"]["thermal_runaway_rate_deg_per_min"])

rows = {}
for pid, (name, alo, ahi, node) in AFT.items():
    L = lim[pid]
    rate = HEAT[node] / C[node]                       # K/s, adiabatic stuck heater
    gap_hi = L["red_high"] - L["yellow_high"]
    rows[hex(pid)] = {
        "name": name, "aft": [alo, ahi], "yellow": [L["yellow_low"], L["yellow_high"]],
        "red": [L["red_low"], L["red_high"]],
        "A_red_margin_low_K": L["red_low"] - alo, "A_red_margin_high_K": ahi - L["red_high"],
        "A_pass": (L["red_low"] >= alo) and (L["red_high"] <= ahi),
        "B_pass": L["red_low"] <= L["yellow_low"] and L["yellow_high"] <= L["red_high"],
        "stuck_heater_rate_K_per_min": rate * 60,
        "C_gap_high_K": gap_hi, "C_rise_onboard_K": rate * T_ONBOARD, "C_rise_ground_K": rate * T_GROUND,
        "C_gap_covers_onboard": gap_hi > rate * T_ONBOARD, "C_gap_covers_ground": gap_hi > rate * T_GROUND,
        "proposed_red": [alo + 5, ahi - 5], "proposed_yellow": [alo + 10, ahi - 10],
    }

rates = {h.node: {"P_W": h.power, "C_J_per_K": float(C[h.node]), "rate_K_per_min": h.power / C[h.node] * 60,
                  "rate_monitor_fires": h.power / C[h.node] * 60 > RATE_MON}
         for h in nl.HEATERS.values()}

consistency = {
    "obc": {"mcs_yellow": [lim[0x0406]["yellow_low"], lim[0x0406]["yellow_high"]],
            "mcs_red": [lim[0x0406]["red_low"], lim[0x0406]["red_high"]],
            "s12_alarm": [[r["low_limit"], r["high_limit"]] for r in s12rows.get(0x0406, [])],
            "tcs_event_warn": ev["temperature_warning"]["obc"], "tcs_event_alarm": ev["temperature_alarm"]["obc"],
            "ctg004_yellow": list(card_rows.get("0x0406", ()))},
    "battery": {"mcs_yellow": [lim[0x0407]["yellow_low"], lim[0x0407]["yellow_high"]],
                "mcs_red": [lim[0x0407]["red_low"], lim[0x0407]["red_high"]],
                "s12_warning": [[r["low_limit"], r["high_limit"]] for r in s12rows.get(0x0407, [])],
                "tcs_event_warn": ev["temperature_warning"]["battery"],
                "tcs_event_alarm": ev["temperature_alarm"]["battery"],
                "ctg004_yellow": list(card_rows.get("0x0407", ()))},
    "fpa": {"mcs_yellow": [lim[0x0408]["yellow_low"], lim[0x0408]["yellow_high"]],
            "mcs_red": [lim[0x0408]["red_low"], lim[0x0408]["red_high"]],
            "ctg004_yellow": list(card_rows.get("0x0408", ()))},
    "heater_power": {"mcs_yellow_high": lim[0x0411]["yellow_high"], "mcs_red_high": lim[0x0411]["red_high"],
                     "s12_high": [r["high_limit"] for r in s12rows.get(0x0411, [])],
                     "installed_W": sum(HEAT.values()),
                     "battery_plus_catbed_W": HEAT["battery"] + HEAT["thruster"]},
}
unmonitored = [f"0x{p:04X}" for p in range(0x0400, 0x0406) if p not in lim] + \
              [f"0x{p:04X}" for p in (0x0409,) if p not in lim and 0x0B05 not in lim]

out = {"rows": rows, "heater_rates": rates, "rate_monitor_K_per_min": RATE_MON, "consistency": consistency,
       "unmonitored_temperatures": unmonitored, "t_onboard_s": T_ONBOARD, "t_ground_s": T_GROUND}
(HERE / "ch15_limits_audit.json").write_text(json.dumps(out, indent=2, default=lambda o: o.item()))
print(json.dumps(out, indent=1, default=lambda o: o.item()))
