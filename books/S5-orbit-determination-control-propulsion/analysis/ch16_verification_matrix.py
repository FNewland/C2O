#!/usr/bin/env python3
"""S5 Ch 16 -- EOSAT-1 propulsion verification matrix, built from prop.yaml.

Every requirement line is generated from a configuration key, so the matrix changes when the
configuration changes. Methods: A analysis, T test, I inspection, R review of design (ECSS
verification methods). Level: C component, M module, S spacecraft. Prints the matrix as
Markdown and counts methods; writes ch16_verification_matrix_out.json.

Run: python3 -I ch16_verification_matrix.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402


def main():
    p = C.prop_cfg()
    il, ab = p["interlocks"], p["abort"]
    rows = [
        ("PR-01", f"Deliver at least 64.1 m/s with {p['propellant_mass_kg']} kg of propellant", "capability", "A, T", "M",
         "rocket equation through the blowdown (Ch 12-13); Isp(P) from hot-fire at 3+ inlet pressures"),
        ("PR-02", f"Thrust {p['thrust_bol_n']} N at {p['tank_pressure_bol_bar']} bar, F proportional to P", "thrust_bol_n", "T", "C",
         "hot-fire thrust-stand test at 22, 15 and 9.3 bar"),
        ("PR-03", f"Isp {p['isp_bol_s']} s BOL, {p['isp_eol_s']} s EOL", "isp_bol_s/isp_eol_s", "T", "C",
         "hot-fire, propellant flow measured"),
        ("PR-04", f"Tank {p['tank_volume_cm3']} cm3 holds the load with ullage at {p['tank_pressure_bol_bar']} bar", "tank_volume_cm3", "I, A", "C",
         "volume by weighing water fill; ullage by analysis"),
        ("PR-05", "Tank proof and burst per ECSS-E-ST-32-02C Table 4-1 (PV 1.25/1.5 x MDP)", "X6", "T, A", "C",
         "proof test on every flight tank; burst on a qualification tank or by analysis with LBB"),
        ("PR-06", "External leak below the allowable rate over the design life", "X6/ch16", "T", "M",
         "helium leak test at MEOP, module level, before and after environmental tests"),
        ("PR-07", f"Catalyst bed reaches {il['catbed_min_c']} C with {p['catbed_heater_w']} W in <= 20 min", "catbed_min_c", "T, A", "M",
         "thermal-vacuum preheat test, RC model correlation (Ch 13)"),
        ("PR-08", f"Arm refused unless all interlocks hold ({len(il)} interlocks)", "interlocks", "T", "S",
         "software test of every interlock branch on the flight software, then functional test on the spacecraft"),
        ("PR-09", f"Burn aborts at attitude error > {ab['att_err_max_deg']} deg, P < {ab['p_min_bar']} bar, catbed > {ab['catbed_max_c']} C, t > {ab['t_burn_max_s']} s", "abort", "T", "S",
         "fault-injection tests in the software validation facility and on the EM"),
        ("PR-10", f"Two-step arming: PROP_SET_BURN within {p['arm_window_s']} s of PROP_ARM with code", "arm_code/arm_window_s", "T", "S",
         "command-sequence test, including stale and wrong-code cases"),
        ("PR-11", "At least three independent inhibits to activation [CDS-14.1 2.1.4]", "X6", "R, I, T", "S",
         "inhibit-diagram review, as-built inspection, functional test of each inhibit"),
        ("PR-12", f"Thrust-vector offset <= {p['thrust_offset_mm']} mm from the centre of mass", "thrust_offset_mm", "I, A", "S",
         "mass-properties measurement and alignment inspection; momentum analysis (Ch 13)"),
        ("PR-13", f"Valve power <= {p['valve_power_w']} W while armed or firing", "valve_power_w", "T", "M",
         "electrical functional test"),
        ("PR-14", "Propellant compatible with wetted materials for the storage life", "propellant", "R, A, T", "C",
         "material list review; supplier compatibility data; storage test on samples"),
        ("PR-15", "Module survives qualification vibration and shock with propellant or simulant", "-", "T", "M",
         "random vibration and shock on the module loaded with simulant (V1)"),
        ("PR-16", "Passivation possible at end of life [IADC-2025 5.2.1]", "-", "R, A", "S",
         "design review of venting path; depletion analysis (Ch 15)"),
    ]
    count = {}
    for r in rows:
        for m in r[3].split(", "):
            count[m] = count.get(m, 0) + 1
    print("| ID | Requirement | Config key | Method | Level | Evidence |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print(count)
    (HERE.parent / "ch16_verification_matrix_out.json").write_text(
        json.dumps({"rows": rows, "method_count": count, "n": len(rows)}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
