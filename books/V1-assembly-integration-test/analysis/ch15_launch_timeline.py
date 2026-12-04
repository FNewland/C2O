#!/usr/bin/env python3
"""Ch. 15 -- EOSAT-1 launch-site timeline with hold points and hazardous operations.

Anchors from the SpaceX Rideshare Payload User's Guide v11 [SPX-RPUG]:
  * encapsulated assembly mated to the launch vehicle at about L-5 days (sec. 10.1);
  * encapsulated in hangar up to 40 days, on pad up to 5 days, PPF processing up to 45 days
    (Table 4-12);
  * PPF available two eight-hour shifts per day (sec. 10.3);
  * hazardous operations need 72 h notice to the range (sec. 9.5.2);
  * open-air RF checkouts prohibited; final battery charging in the PPF by coordination (sec. 9.5.2).
All activity durations and the arrival date are [ASSUMPTION]s stated in the chapter; the dispenser
provider (EXOpod-class 6UXL slot, series baseline) integrates the CubeSat in the PPF.
Checks: (1) no activity overlaps another that needs the spacecraft; (2) every hazardous step has a
procedure and a safe state; (3) every hazardous step starts >= 3 days after the notice date;
(4) days from the last charge to launch fit the SoC budget limit of ch15_soc_budget.json.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (id, name, start day relative to launch (negative), duration days, hazardous, hold point, procedure, safe state)
ACT = [
    ("A1", "Arrival, unpack, receiving inspection", -26.0, 1.0, False, True,
     "LS-01 receiving inspection", "RBF in, battery at storage SoC, container logger read"),
    ("A2", "Post-shipment functional test (LPT over umbilical)", -25.0, 1.0, False, True,
     "LS-02 LPT", "RBF in except during powered steps; AIT limit set off, flight limit set on"),
    ("A3", "Battery top-up charge to flight SoC", -24.0, 1.0, True, True,
     "LS-03 battery charge (hazardous)", "charge current limited by EGSE; 0-45 C window; RBF in at end"),
    ("A4", "Final configuration: flight software CRC, phase counter, covers, mass check", -23.0, 0.5, False, True,
     "LS-04 final configuration", "RBF in"),
    ("A5", "Inhibit verification and last look (red-tag items removed)", -22.5, 0.5, True, True,
     "LS-05 inhibits and last look", "deployment switches actuated by fixture; RBF state per dispenser access"),
    ("A6", "Dispenser integration (dispenser provider)", -22.0, 1.0, True, True,
     "Dispenser provider integration procedure", "deployment switches held by dispenser rails"),
    ("A7", "Dispenser closeout, access-port checks, hand-over to launch provider", -21.0, 1.0, False, True,
     "Dispenser provider closeout", "dispenser door locked; RBF removed or via access port"),
    ("A8", "Plate mate and encapsulation (launch provider)", -12.0, 2.0, False, False,
     "Launch provider", "no electrical access (RPUG Table 7-4)"),
    ("A9", "Transport to hangar, LV mate", -5.0, 1.0, False, False, "Launch provider", "no access"),
    ("A10", "Launch", 0.0, 0.1, False, True, "LRR", "-"),
]


def main():
    soc = json.loads((HERE / "ch15_soc_budget.json").read_text(encoding="utf-8"))
    limit_base = soc["max_days_100_to_90_maxdrain_base"]
    limit_high = soc["max_days_100_to_90_maxdrain_high"]
    rows = []
    for a in ACT:
        rows.append({"id": a[0], "name": a[1], "start_d": a[2], "dur_d": a[3], "end_d": a[2] + a[3],
                     "hazardous": a[4], "hold_point": a[5], "procedure": a[6], "safe_state": a[7]})
    # spacecraft-occupying activities are A1..A7 (customer phase) -- check no overlap
    cust = [r for r in rows if r["id"] in {"A1", "A2", "A3", "A4", "A5", "A6", "A7"}]
    overlaps = [(x["id"], y["id"]) for i, x in enumerate(cust) for y in cust[i + 1:]
                if x["start_d"] < y["end_d"] - 1e-9 and y["start_d"] < x["end_d"] - 1e-9]
    haz = [r for r in rows if r["hazardous"]]
    arrival = rows[0]["start_d"]
    notice_given_d = arrival - 3.0   # [ASSUMPTION] notice sent 3 days before arrival
    notice_check = {r["id"]: r["start_d"] - notice_given_d >= 3.0 for r in haz}
    last_charge_end = next(r for r in rows if r["id"] == "A3")["end_d"]
    days_charge_to_launch = -last_charge_end
    ppf_days = rows[6]["end_d"] - arrival
    out = {"rows": rows, "overlaps": overlaps, "hazardous": [r["id"] for r in haz],
           "all_hazardous_have_procedure_and_safe_state": all(r["procedure"] and r["safe_state"] for r in haz),
           "notice_given_day": notice_given_d, "notice_72h_ok": notice_check,
           "days_last_charge_to_launch": days_charge_to_launch,
           "soc_limit_days_base": limit_base, "soc_limit_days_high": limit_high,
           "soc_ok_base": days_charge_to_launch <= limit_base, "soc_ok_high": days_charge_to_launch <= limit_high,
           "customer_ppf_days": ppf_days, "rpug_ppf_max_days": 45, "encapsulated_max_days": 40,
           "encapsulated_days_planned": -rows[7]["start_d"] - 5.0, "pad_max_days": 5}
    cap_ah = soc["inputs"]["cap_ah"]
    i_max = soc["inputs"]["i_standby_A"]["max"]
    for key, sd in (("base", 2.0), ("high", 3.0)):
        out[f"soc_at_launch_{key}"] = 100.0 - 100.0 * i_max * days_charge_to_launch * 24 / cap_ah - sd * days_charge_to_launch / 30.4375
    out["slip_allowed_days_high"] = limit_high - days_charge_to_launch
    import yaml
    eps = yaml.safe_load((HERE.parents[2] / "sim" / "configs" / "eosat1" / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
    v0, v100 = float(eps["battery"]["soc_0_v"]), float(eps["battery"]["soc_100_v"])
    out["ocv_at_launch_base_v"] = v0 + (v100 - v0) * out["soc_at_launch_base"] / 100.0
    out["soc_at_30v_pct"] = 100.0 * (30.0 - v0) / (v100 - v0)
    (HERE / "ch15_launch_timeline.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in rows:
        print(f"{r['id']:4s} L{r['start_d']:+6.1f} d  {r['dur_d']:4.1f} d  {'HAZ' if r['hazardous'] else '   '} "
              f"{'HOLD' if r['hold_point'] else '    '} {r['name']}")
    print("overlaps:", overlaps)
    print("hazardous:", out["hazardous"], "procedure+safe state:", out["all_hazardous_have_procedure_and_safe_state"])
    print("72 h notice:", notice_check)
    print(f"last charge to launch {days_charge_to_launch:.1f} d (limit {limit_base:.1f} d base, {limit_high:.1f} d high self-discharge)")
    print(f"SoC at launch: base {out['soc_at_launch_base']:.1f} %, high {out['soc_at_launch_high']:.1f} %; slip allowed {out['slip_allowed_days_high']:.1f} d")
    print(f"OCV at launch {out['ocv_at_launch_base_v']:.2f} V; 30 V reached at {out['soc_at_30v_pct']:.1f} % SoC")
    print(f"customer PPF days {ppf_days:.1f} (<= 45); encapsulated {out['encapsulated_days_planned']:.1f} d (<= 40)")


if __name__ == "__main__":
    main()
