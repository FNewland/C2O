#!/usr/bin/env python3
"""S5 Ch 16 -- EOSAT-1 propulsion verification matrix, built from prop.yaml (iodine baseline since
2026-12-04; the former monopropellant matrix is described in the chapter text only).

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
    sim = C.load_yaml("simulation.yaml")
    line_w = sim["eps"]["line_power_w"]["prop"] if "eps" in sim and "line_power_w" in sim.get("eps", {}) else 82.0
    b = json.loads((HERE.parent / "ch10_budget_out.json").read_text())["iodine"]
    cyc = b["cycles"]
    rows = [
        ("PR-01", f"Deliver {b['total']:.2f} m/s as 20-min arcs with {p['propellant_mass_kg']} kg of iodine, above the {p['residual_propellant_kg']*1e3:.0f} g residual", "propellant_mass_kg/residual_propellant_kg", "A, T", "M",
         "rocket equation with start-up and cool-down losses (Ch 10); Isp and loss per firing from vacuum firing tests"),
        ("PR-02", f"Thrust {p['thrust_n']*1e3:.2f} mN at <= {p['firing_power_w']:.0f} W (N1); {p['thrust_low_n']*1e3:.2f} mN at <= {p['firing_power_low_w']:.0f} W (LOW)", "thrust_n/firing_power_w", "T", "C",
         "thrust balance in a high-vacuum facility, both modes, start and end of life test"),
        ("PR-03", f"Specific impulse >= {p['isp_s']:.0f} s at N1", "isp_s", "T", "C",
         "iodine mass loss over a long firing (weighing) against the integrated thrust"),
        ("PR-04", f"Reservoir reaches {il['reservoir_min_c']:.0f} C with {p['reservoir_heater_w']:.0f} W in <= 15 min from the cold case", "reservoir_min_c/reservoir_heater_w", "T, A", "M",
         "thermal-vacuum warm-up test; lumped-node and network correlation (Ch 14)"),
        ("PR-05", f"Not a pressure vessel: iodine vapour <= 12.1 kPa up to the {il['reservoir_max_c']:.0f} C limit (0.69 MPa threshold)", "vapour_a/vapour_b_k/reservoir_max_c", "A, R", "M",
         "vapour-pressure analysis (Ch 14); design review of the reservoir and the 113.7 C melting margin"),
        ("PR-06", "Iodine lost outside firing within the propellant budget; heater-off cool-down closes the flow path", "vapour_nominal_kpa", "T, A", "M",
         "mass loss over repeated warm-up and cool-down cycles in vacuum (Ch 10 uses 213 mg per arc as the bound)"),
        ("PR-07", f"Cycle life: {round(1.5*cyc, -1):.0f} on-off cycles (1.5 x {cyc:.0f}, rounded) and {1.5*b['fire_h']:.0f} h of firing", "derived (Ch 10)", "T", "C",
         "life test on a qualification unit, or supplier life-test data covering both (S5-DR-16)"),
        ("PR-08", f"Arm refused unless all interlocks hold ({len(il)} configured interlocks and the neutraliser check)", "interlocks", "T", "S",
         "software test of every interlock branch on the flight software, then functional test on the spacecraft"),
        ("PR-09", f"Arc aborts at attitude error > {ab['att_err_max_deg']} deg, reservoir < {ab['reservoir_min_c']:.0f} C or > {ab['reservoir_max_c']:.0f} C, t > {ab['t_burn_max_s']:.0f} s; beam faults", "abort", "T", "S",
         "fault-injection tests in the software validation facility and on the EM (grid short, neutraliser, ignition)"),
        ("PR-10", f"Two-step arming: PROP_SET_BURN within {p['arm_window_s']:.0f} s of PROP_ARM with code", "arm_code/arm_window_s", "T", "S",
         "command-sequence test, including stale and wrong-code cases"),
        ("PR-11", "At least three independent inhibits to activation [CDS-14.1 2.1.4]", "X6", "R, I, T", "S",
         "inhibit-diagram review, as-built inspection, functional test of each inhibit"),
        ("PR-12", f"Thrust-vector offset <= {p['thrust_offset_mm']:.0f} mm from the centre of mass; thrust-vector misalignment <= 1 deg (3 sigma, X4)", "thrust_offset_mm/thrust_axis", "I, A", "S",
         "mass-properties measurement and alignment inspection; beam-axis data from the supplier"),
        ("PR-13", f"prop line <= {line_w:.0f} W with heater and firing together; trip at 4.0 A; ignition {p['ignition_power_w']:.0f} W", "firing_power_w/reservoir_heater_w", "T", "M",
         "electrical functional test with the flight harness (three paralleled 24 AWG pairs)"),
        ("PR-14", "Iodine compatible with wetted and exposed materials; no cold optical surface in view of the exit plane", "propellant", "R, A, T", "S",
         "material list review; supplier compatibility data; plume view-factor analysis (Ch 14)"),
        ("PR-15", "Unit survives qualification vibration and shock with iodine loaded", "-", "T", "M",
         "random vibration and shock on the loaded unit (V1)"),
        ("PR-16", "Passivation at end of life: reservoir heater off, power unit off, inhibit latched [IADC-2025 5.2.1]", "-", "R, A", "S",
         "design review; end-of-life telemetry of reservoir temperature and line state (Ch 15)"),
        ("PR-17", "Two neutraliser filaments, each able to neutralise the beam; switchover by command", "neut_select", "T", "C",
         "emission current test of each filament; switchover test"),
        ("PR-18", "Module temperature <= +50 C through a 20-min arc in the hot case", "tcs.yaml network", "A, T", "S",
         "thermal analysis and thermal-balance test with the thruster firing or simulated (S5-DR-18)"),
        ("PR-19", "RF discharge and grid high voltage compatible with the S-band and UHF receivers", "-", "T", "S",
         "conducted and radiated emission test with the unit firing (S8)"),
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
