#!/usr/bin/env python3
"""S2 Chapter 11, WE11.2: EOSAT-1 margin table.

For each unit with an allowable flight temperature (X1) and each design case
(ch11_cases.json), the predicted extreme, the pre-correlation uncertainty of
10 K (X2), the margin to the AFT, and, for the heater-controlled battery, the
duty check against the 70 % rule. Also the ECSS chain (design, acceptance,
qualification) and the GEVS protoflight levels for the battery and OBC.

Margin convention: cold margin = (T_min,pred - U) - AFT_low;
                   hot margin  = AFT_high - (T_max,pred + U).  Negative = violation.
A thermostat-controlled minimum is not given the modelling uncertainty: its
lower bound is the thermostat ON point and its check is the duty cycle (GEVS
2.6.3.2.1.1 and 2.6.4.1, as read in X2).

Run: python3 ch11_margins.py   (writes ch11_margins.json; needs ch11_cases.json)
"""
from __future__ import annotations

import json

import ch09_harness as h

U = 10.0
cases = json.loads((h.HERE / "ch11_cases.json").read_text())
AFT = {  # unit: (op_low, op_high, nonop_low, nonop_high)  X1
    "battery": (0.0, 45.0, -20.0, 60.0),       # charge range operating; discharge range as non-op
    "obc": (-25.0, 65.0, -25.0, 65.0),
    "payload": (-10.0, 50.0, -25.0, 65.0),
}
OPERATING = {"HOT-OP": ("battery", "obc", "payload"), "HOT-OP-B": ("battery", "obc", "payload"),
             "COLD-OP": ("battery", "obc", "payload"), "SAFE-C": ("battery", "obc"),
             "SURV-ON": ("battery", "obc"), "SURV-OFF": ("obc",)}
THERMOSTAT = {"battery": 5.0}
rows = []
for c, units in OPERATING.items():
    for u in ("battery", "obc", "payload"):
        r = cases[c][u]
        op = u in units
        lo, hi = (AFT[u][0], AFT[u][1]) if op else (AFT[u][2], AFT[u][3])
        controlled = (u in THERMOSTAT and cases[c]["duty"]["battery"] > 0.0)
        cold_pred = r["min"]
        cold_m = (cold_pred - lo) if controlled else (cold_pred - U - lo)
        hot_m = hi - (r["max"] + U)
        rows.append({"case": c, "unit": u, "state": "operating" if op else "non-operating",
                     "aft": [lo, hi], "pred_min": cold_pred, "pred_max": r["max"],
                     "heater_controlled": controlled,
                     "duty": cases[c]["duty"]["battery"] if u == "battery" else cases[c]["duty"]["obc"],
                     "cold_margin_K": cold_m, "hot_margin_K": hot_m})
out = {"U_K": U, "rows": rows}
out["violations"] = [r for r in rows if r["cold_margin_K"] < 0 or r["hot_margin_K"] < 0]
# FPA: setpoint holdability in the hot case (control band 0.5 K, envelope)
out["fpa_hot"] = {"floor_imaging_c": cases["HOT-OP"]["fpa_floor_imaging"],
                  "margin_to_setpoint_K": -15.0 - cases["HOT-OP"]["fpa_floor_imaging"]}
# ECSS temperature chain for battery (charge range) and OBC, worst predictions over cases
def chain(u):
    lo = min(cases[c][u]["min"] for c in OPERATING if u in OPERATING[c])
    hi = max(cases[c][u]["max"] for c in OPERATING if u in OPERATING[c])
    return {"pred": [lo, hi], "design": [lo - U, hi + U], "acceptance": [lo - U - 5, hi + U + 5],
            "qualification": [lo - U - 10, hi + U + 10],
            "gevs_protoflight_on_aft": [AFT[u][0] - 10, AFT[u][1] + 10],
            "gevs_acceptance_on_aft": [AFT[u][0] - 5, AFT[u][1] + 5]}
out["chain"] = {"obc": chain("obc"), "payload": chain("payload")}
# battery: the thermostat floor replaces the cold prediction
b_hi = max(cases[c]["battery"]["max"] for c in OPERATING if "battery" in OPERATING[c])
out["chain"]["battery"] = {"pred": [THERMOSTAT["battery"], b_hi], "design": [THERMOSTAT["battery"], b_hi + U],
                           "acceptance": [THERMOSTAT["battery"] - 5, b_hi + U + 5],
                           "qualification": [THERMOSTAT["battery"] - 10, b_hi + U + 10],
                           "gevs_protoflight_on_aft": [AFT["battery"][0] - 10, AFT["battery"][1] + 10]}
# OBC red-high check (S2 finding carried from X1/Q3)
out["obc_limits"] = {"yellow_high": 60.0, "red_high": 70.0, "aft_high": 65.0,
                     "red_minus_aft_K": 70.0 - 65.0, "pred_max_hot": cases["HOT-OP"]["obc"]["max"],
                     "design_max_hot": cases["HOT-OP"]["obc"]["max"] + U}
(h.HERE / "ch11_margins.json").write_text(json.dumps(out, indent=1, default=float))
for r in rows:
    print(f"{r['case']:9s} {r['unit']:8s} {r['state']:13s} AFT {r['aft'][0]:+.0f}/{r['aft'][1]:+.0f} "
          f"pred {r['pred_min']:+6.1f}/{r['pred_max']:+6.1f} cold {r['cold_margin_K']:+6.1f} hot {r['hot_margin_K']:+6.1f}"
          f"{' (thermostat, duty %.0f %%)' % (100*r['duty']) if r['heater_controlled'] else ''}")
print(json.dumps({k: out[k] for k in ("fpa_hot", "chain", "obc_limits")}, indent=1, default=float))

# Text checks on the Monte Carlo results (reads ch11_monte_carlo.json if present)
mc_path = h.HERE / "ch11_monte_carlo.json"
if mc_path.exists():
    mc = json.loads(mc_path.read_text())
    tc = {}
    for c, keys in (("HOT-OP", ("obc_max", "payload_max")), ("SURV-ON", ("obc_min", "payload_min", "battery_duty"))):
        for k in keys:
            m = mc[c]["mc"][k]; b = mc[c]["base"][k]; st = mc[c]["stack"][k]
            tc[f"{c}_{k}"] = {"pct_minus_base": m["percentile"] - b, "stack_minus_base": st - b,
                              "stack_minus_pct": st - m["percentile"], "mean_minus_base": m["mean"] - b,
                              "stack_beyond_all_samples": (st > m["max"]) if k.endswith(("max", "duty")) else (st < m["min"]),
                              "ci_width": m["ci95"][1] - m["ci95"][0]}
    out["mc_text_checks"] = tc
    (h.HERE / "ch11_margins.json").write_text(json.dumps(out, indent=1, default=float))
    for k, v in tc.items():
        print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
