#!/usr/bin/env python3
"""Ch. 14 -- Retest after rework: GEVS thermal-vacuum and vibration rules applied to an
EOSAT-1 test history.

Scenario (teaching case, stated in the chapter): during the EOSAT-1 system TVAC
(4 cycles planned, V1-X06), the OBC suffers a watchdog reset at the cold plateau of
cycle 2. Root cause: an intermittent solder joint on the OBC board. Disposition: remove,
repair, retest, reinstall.

Rules applied (GSFC-STD-7000B):
  * §2.6.2.2.2, hardware failing at system level, system hardware, system testing
    remaining: unit removed, repaired, >= 6 unit cycles before reinstallation, then
    >= 2 system cycles; "ideally" >= 12 successful cycles after the rework.
  * Table 2.6-1 note 1: workmanship goal >= 12 cycles before flight.
  * §2.4.2.8: reworked component gets at least a single-axis workmanship random
    vibration test at Table 2.4-4 levels (6.8 grms), 1 min (Table 2.2-2 acceptance).

Durations (chamber time):
  system cycle: 22.0 h from the Chapter 10 full-network transient (ch10_tvac.json T.cycle_h:
                transitions to stability + 2 x 3 h CPT); the linear formula of NUMBERS H4.7 is kept
                only as a consistency check (12.19 h);
  system re-entry overhead: 24 h pump-down/bake + 8 h set-up (H4.8 assumptions);
  unit cycle: t = 2*dT/rate + 2*(dwell + test), dT = 73.0 K (Chapter 10 OBC targets -25/+48 C),
              1 C/min, [ASSUMPTION] 1 h dwell + 1 h functional test per plateau (small unit, fast settling);
  unit chamber overhead: [ASSUMPTION] 8 h pump-down and set-up.
Check: the failed cycle is not counted; the rule table is re-applied to the
"failure at unit level" and "failure at subsystem level" branches as a consistency test
(their GEVS minima 'repeat all unit testing' and 4 + 2 are reproduced).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

DT_K_H46 = 65.6       # NUMBERS H4.6 (V1-X06 OBC -22.6 to +43.0 C), kept for the H4.7 consistency check
DT_K = 73.0           # Chapter 10 recommended OBC targets -25.0 to +48.0 C (V1-DR-04), unit cycle span
RATE_K_PER_H = 60.0   # 1 C/min
SYS_DWELL_H, SYS_TEST_H = 2.0, 3.0
UNIT_DWELL_H, UNIT_TEST_H = 1.0, 1.0
SYS_REENTRY_H = 24.0 + 8.0
UNIT_OVERHEAD_H = 8.0
PLANNED_SYS = 4
UNIT_CYCLES_BEFORE = 8    # [ASSUMPTION] supplier acceptance record of 8 cycles obtained under V1-DR-14 option 1


def cycle_h(dwell, test):
    return 2 * DT_K / RATE_K_PER_H + 2 * (dwell + test)


def gevs_minimum(level_failed: str, testing_remaining: bool, hw: str = "system"):
    """Minimum (unit cycles, higher-level cycles) after rework per GEVS 2.6.2.2.2."""
    if level_failed == "unit":
        return ("repeat entire unit-level TVAC", 0)
    if level_failed == "subsystem":
        return (4, 2) if testing_remaining else (8, 0)
    if level_failed == "system":
        if hw == "subsystem":
            return (6, "remaining")
        return (6, 2) if testing_remaining else (10, 0)
    raise ValueError(level_failed)


def main():
    tv = json.loads((HERE / "ch10_tvac.json").read_text(encoding="utf-8"))
    t_sys = float(tv["T.cycle_h"]["value"])        # full-network system cycle, Chapter 10 Worked example 10.2
    t_h47 = 2 * DT_K_H46 / RATE_K_PER_H + 2 * (SYS_DWELL_H + SYS_TEST_H)   # NUMBERS H4.7 formula check
    t_unit = cycle_h(UNIT_DWELL_H, UNIT_TEST_H)
    failed_cycle = 2
    sys_done_before = failed_cycle - 1          # cycle 1 complete; failed cycle not counted
    obc_before = UNIT_CYCLES_BEFORE + sys_done_before
    rest_before = sys_done_before               # other units: count of system cycles (plus their own unit history)
    u_min, s_min = gevs_minimum("system", True)
    remaining_planned = PLANNED_SYS - sys_done_before

    options = {
        "A_gevs_minimum": (u_min, s_min),
        "B_finish_plan": (u_min, remaining_planned),
        "C_finish_plan_plus_unit": (12 - remaining_planned, remaining_planned),
        "D_more_system_cycles": (u_min, 12 - u_min),
    }
    out = {"inputs": {"dT_K": DT_K, "rate_K_per_h": RATE_K_PER_H, "planned_system_cycles": PLANNED_SYS,
                      "failed_cycle": failed_cycle, "unit_cycles_before_assumed": UNIT_CYCLES_BEFORE},
           "cycle_h": {"system": t_sys, "unit": t_unit, "h47_formula_check": t_h47},
           "gevs_minimum_system_level_failure": {"unit": u_min, "system": s_min},
           "consistency": {"unit_level": gevs_minimum("unit", True),
                           "subsystem_remaining": gevs_minimum("subsystem", True),
                           "subsystem_none": gevs_minimum("subsystem", False),
                           "system_none": gevs_minimum("system", False)},
           "obc_cycles_before_failure": obc_before, "options": {}}
    for name, (u, s) in options.items():
        after = u + s
        unit_h = UNIT_OVERHEAD_H + u * t_unit
        sys_h = SYS_REENTRY_H + s * t_sys
        out["options"][name] = {
            "unit_cycles": u, "system_cycles": s, "cycles_after_rework": after,
            "meets_12_after_rework": after >= 12, "shortfall_vs_12": max(0, 12 - after),
            "obc_total_cycles": obc_before + after,
            "rest_of_spacecraft_system_cycles": rest_before + s,
            "unit_chamber_h": unit_h, "system_chamber_h": sys_h,
            "added_chamber_h": unit_h + sys_h,
            "rest_meets_plan": rest_before + s >= PLANNED_SYS,
        }
    # schedule effect relative to the original plan: the original plan would still have
    # needed (PLANNED_SYS - sys_done_before) system cycles; the rework adds unit time,
    # a chamber re-entry, and any system cycles beyond the remaining plan.
    for name, o in out["options"].items():
        extra_sys = o["system_cycles"] - remaining_planned
        o["delta_vs_plan_h"] = o["unit_chamber_h"] + SYS_REENTRY_H + extra_sys * t_sys
        o["delta_vs_plan_days_serial"] = o["delta_vs_plan_h"] / 24.0
    # problem variant: failure on the last planned cycle, no system testing to be repeated
    u2, s2 = gevs_minimum("system", False)
    out["variant_last_cycle_no_more_system"] = {
        "unit_cycles": u2, "system_cycles": s2, "unit_chamber_h": UNIT_OVERHEAD_H + u2 * t_unit,
        "cycles_after_rework": u2 + s2, "shortfall_vs_12": max(0, 12 - (u2 + s2)),
        "obc_total_cycles": UNIT_CYCLES_BEFORE + (PLANNED_SYS - 1) + u2 + s2}
    # problem variant: test time per plateau cut from 3 h to 2 h
    t_sys1 = t_sys - 2 * 1.0
    out["variant_test_2h"] = {"system_cycle_h": t_sys1, "delta_vs_plan_h": {}}
    for name, (u, s_) in options.items():
        out["variant_test_2h"]["delta_vs_plan_h"][name] = (UNIT_OVERHEAD_H + u * t_unit + SYS_REENTRY_H
                                                            + (s_ - remaining_planned) * t_sys1)
    obc_cold, flight_red_low, ait_red_low = -25.0, -20.0, -25.0   # Ch. 10 target; mcs/limits.yaml 0x0406; V1-X15
    out["obc_cold_minus_flight_red_low_K"] = obc_cold - flight_red_low
    out["obc_cold_margin_to_ait_red_low_K"] = obc_cold - ait_red_low
    out["vibration_retest"] = {"rule": "GEVS 2.4.2.8", "level_grms": 6.8, "axes_min": 1, "duration_min_per_axis": 1}
    (HERE / "ch14_retest_cycles.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"system cycle {t_sys:.2f} h (Ch.10 network), unit cycle {t_unit:.2f} h; H4.7 formula {t_h47:.2f} h; OBC cycles before failure {obc_before}")
    print("GEVS minimum after system-level failure (unit, system):", (u_min, s_min))
    print("consistency:", out["consistency"])
    print("OBC cold vs flight red-low / AIT red-low:", out["obc_cold_minus_flight_red_low_K"], out["obc_cold_margin_to_ait_red_low_K"])
    print("variant test 2 h:", out["variant_test_2h"])
    print("variant last cycle:", out["variant_last_cycle_no_more_system"])
    for name, o in out["options"].items():
        print(f"{name:22s} unit {o['unit_cycles']:2d} sys {o['system_cycles']:2d} after {o['cycles_after_rework']:2d} "
              f"short {o['shortfall_vs_12']} restOK {o['rest_meets_plan']} OBC total {o['obc_total_cycles']:2d} rest-sys {o['rest_of_spacecraft_system_cycles']} "
              f"unit {o['unit_chamber_h']:.1f} h sys {o['system_chamber_h']:.1f} h added {o['added_chamber_h']:.1f} h "
              f"delta-vs-plan {o['delta_vs_plan_h']:.1f} h ({o['delta_vs_plan_days_serial']:.1f} d)")


if __name__ == "__main__":
    main()
