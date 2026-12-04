#!/usr/bin/env python3
"""V2 Chapter 12 -- the launch campaign.

Computes the numbers of Chapter 12 and writes ch12_results.json:

  A  EOSAT-1 campaign timeline from EOSAT1_EXTENSIONS.md X7 (days, durations,
     overlaps with the regulatory deadlines of Chapter 14).
  B  Battery state of charge from final charge to separation (X5) with the
     storage-drain assumption and its sensitivity.
  C  The separation-SoC floor (from ch13_separation.py, battery-only survival
     to the worst-case first Iqaluit/Troll pass) and the slip that breaches it.
  D  The recharge decision for a slip (Problem 3: 45-day slip; plan: >60 days).
  E  Energy for a recharge through an access window, time on the charger.

Run ch13_separation.py first (it writes ch13_results.json).
"""
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps = load("subsystems/eps.yaml")
sim = load("simulation.yaml")
ch13 = json.loads((HERE / "ch13_results.json").read_text())

R = {}


def rec(key, value, unit, note=""):
    R[key] = {"value": value, "unit": unit, "note": note}


# ------------------------------------------------------------------ A timeline (X7)
# Days relative to launch L (negative = before). [EXTENSION X7]
TASKS = [
    # name, start, end, owner
    ("Pre-ship review and packing", -67, -61, "EOSAT-1 team"),
    ("Ship to integrator (road/air, shock-logged)", -60, -57, "EOSAT-1 team / freight"),
    ("Arrival inspection and functional test", -56, -53, "EOSAT-1 team"),
    ("Fit check, mass properties, acceptance", -52, -45, "EOSAT-1 team + integrator"),
    ("Dispenser integration and switch checks", -44, -38, "EOSAT-1 team + integrator"),
    ("Final charge (access window), RBF, close-out", -37, -30, "EOSAT-1 team + integrator"),
    ("Dispenser to launch-vehicle integration", -30, -14, "integrator + launch provider"),
    ("Encapsulation, launch readiness, launch", -13, 0, "launch provider"),
]
MILESTONES = [
    ("18 SDS registration (SXRPUG: by L-2 months)", -60),
    ("ISED licence to operational (N2 cl. 9: >= 60 d)", -60),
    ("RSSSR s.22 launch report (>= 45 d)", -45),
]
rec("A.ship_day", -60, "d", "X7")
on_site = (-30) - (-56)
rec("A.team_on_site_days", on_site, "d", "arrival L-56 to close-out L-30")
rec("A.closeout_to_launch", 30, "d", "X7: dispenser handed over at L-30")
rec("A.ship_to_launch", 60, "d", "X7")

# ------------------------------------------------------------------ B SoC through storage
# Drain model of Chapter 8 (assumptions A8-1 self-discharge 1 %/month, A8-2 quiescent 20 uA),
# read from ch08_results.json so the two chapters cannot disagree.
ch08 = json.loads((HERE / "ch08_results.json").read_text())
DRAIN_60D = ch08["A.drain_total_60d"]["value"]          # % SoC in 60 days (2.8)
r = DRAIN_60D / 60.0                                      # %/day, linear
cap = eps["battery"]["capacity_wh"]
SOC_X5 = sim["eps"]["initial"]["soc_pct"]                 # 90 %: X5 final charge as written
SOC_DR09 = math.ceil(ch08["A.final_charge_for_90_at_sep"]["value"])   # 93 %: V2-DR-09 option 1
rec("B.drain_60d", DRAIN_60D, "% SoC", "Ch 8: self-discharge 1 %/month + 20 uA (A8-1, A8-2)")
rec("B.drain_rate", round(r, 4), "%/day", "linear")
rec("B.drain_power_equiv", round(r / 100 * cap / 24 * 1000, 2), "mW", "average power equivalent")
rec("B.SoC_final[X5]", SOC_X5, "%", "X5 as written")
rec("B.SoC_final[DR09]", SOC_DR09, "%", "V2-DR-09 option 1 (92.8 % rounded up)")
storage_nom = 30   # final charge at close-out L-30 to launch
for tag, s0 in (("X5", SOC_X5), ("DR09", SOC_DR09)):
    rec(f"B.SoC_sep_nominal[{tag}]", round(s0 - r * storage_nom, 1), "%", "30 days from close-out to launch")
    rec(f"B.SoC_sep_60d[{tag}]", round(s0 - r * 60, 1), "%", "at the X5 storage limit")

# ------------------------------------------------------------------ C floor and slip
floor = ch13["F.SoC_req_first[LEOP]"]["value"]
floor_rule = math.ceil(floor)
rec("C.SoC_floor_calc", floor, "%", "ch13: battery-only to worst-case first Iqaluit/Troll pass")
rec("C.SoC_floor_rule", floor_rule, "%", "rounded up")
for tag, s0 in (("X5", SOC_X5), ("DR09", SOC_DR09)):
    for mult in (1, 2, 3):
        d = (s0 - floor_rule) / (r * mult)
        rec(f"C.days_to_floor[{tag},x{mult}]", round(d), "d",
            f"storage days from a {s0} % final charge to the {floor_rule} % floor, drain x{mult}")

# ------------------------------------------------------------------ D slip cases
for tag, s0 in (("X5", SOC_X5), ("DR09", SOC_DR09)):
    for slip in (14, 45, 75, 100):
        st = storage_nom + slip
        for mult in (1, 2):
            soc = s0 - r * mult * st
            rec(f"D.SoC_sep[{tag},slip {slip} d,x{mult}]", round(soc, 1), "%", f"storage {st} d")

# Problem 4: a 0.3 mA protection-board drain instead of 20 uA
r_sd = (ch08["A.drain_self_60d"]["value"]) / 60
I_q = 0.3e-3
r_q = r_sd + I_q * eps["battery"]["voltage_nom"] * 24 / cap * 100
rec("P4.drain_0p3mA", round(r_q, 3), "%/day", "self-discharge (Ch 8) + 0.3 mA at 28.8 V")
rec("P4.days_to_floor_0p3mA[DR09]", round((SOC_DR09 - floor_rule) / r_q), "d", "from 93 %")
rec("P4.uA_equiv_of_drain", round(r / 100 * cap / 24 / eps["battery"]["voltage_nom"] * 1e6), "uA",
    "total drain expressed as an equivalent current")
rec("D.check.E_lost_75d", round(r / 100 * cap * 75, 2), "Wh", "drain x 100 Wh x 75 d")

# ------------------------------------------------------------------ E recharge through an access window
I_chg = 1.0   # [ASSUMPTION: GSE charge current limited to 1 A]
eta = eps["battery"]["charge_efficiency"]
for tag, s0 in (("X5", SOC_X5), ("DR09", SOC_DR09)):
    E_back = (s0 - floor_rule) / 100 * cap
    rec(f"E.recharge_energy[{tag}]", round(E_back, 1), "Wh", f"{floor_rule} % -> {s0} %")
    rec(f"E.recharge_time_1A[{tag}]", round(E_back / eta / (I_chg * eps["battery"]["voltage_nom"]), 2), "h",
        "CC at 1 A, 28.8 V, charge efficiency 0.94; CV taper ignored")

R["_tasks"] = TASKS
R["_milestones"] = MILESTONES


def main():
    for k, v in R.items():
        if k.startswith("_"):
            continue
        print(f"{k:<38} {v['value']!s:>8} {v['unit']:<6} {v['note']}")
    (HERE / "ch12_results.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
