#!/usr/bin/env python3
"""Appendix A -- validation table for the test-level functions (prototype of tools/testlevels).

Imports the functions of ch03_test_levels.py (random vibration) and ch14_retest_cycles.py (GEVS
TVAC rework rule) and runs every benchmark with its published value and tolerance. Exit status 1
if any benchmark fails, so the table can be used as a regression test.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch03_test_levels as tl          # noqa: E402
import ch14_retest_cycles as rc        # noqa: E402

G0 = 9.80665


def main():
    rows = []

    def add(case, source, computed, published, tol, unit):
        ok = abs(computed - published) <= tol
        rows.append({"case": case, "source": source, "computed": computed, "published": published,
                     "tol": tol, "unit": unit, "pass": ok})

    add("Component minimum workmanship random, overall", "GEVS Table 2.4-4", tl.grms(tl.GEVS_WM), 6.8, 0.05, "grms")
    add("Generalised component qualification random (<= 22.7 kg)", "GEVS Table 2.4-3", tl.grms(tl.GEVS_Q), 14.1, 0.05, "grms")
    add("Generalised component acceptance random", "GEVS Table 2.4-3", tl.grms(tl.GEVS_A), 10.0, 0.05, "grms")
    add("Rideshare random MPE (P95/50)", "SPX-RPUG v11 Table 4-6", tl.grms(tl.SPX_MPE), 5.57, 0.005, "grms")
    add("D1 teaching protoflight level (workmanship + 3 dB)", "D1 Ch. 14", tl.grms(tl.GEVS_WM) * math.sqrt(2), 9.6, 0.05, "grms")
    add("Qualification/acceptance ratio for +3 dB", "identity sqrt(2)", tl.grms(tl.GEVS_Q) / tl.grms(tl.GEVS_A), math.sqrt(2), 1e-3, "-")
    f_d1 = math.sqrt(1.25 * G0 / 12.5e-3) / (2 * math.pi)
    add("Sine displacement/acceleration crossover, 1.25 g at 12.5 mm 0-pk", "D1 Ch. 14 §14.3.2", f_d1, 4.98, 0.01, "Hz")
    add("Sine sweep time 5-100 Hz at 4 oct/min", "GEVS Table 2.2-2 rate; log2(20)/4", math.log2(20) / 4, 1.08, 0.005, "min")
    env = tl.grms_fn(tl.envelope)
    add("EOSAT-1 envelope (closed form on break points vs numerical)", "internal consistency", env, 8.189, 0.001, "grms")
    # TVAC rework rule branches (GEVS 2.6.2.2.2)
    tv = [("unit-level failure", rc.gevs_minimum("unit", True), ("repeat entire unit-level TVAC", 0)),
          ("subsystem failure, subsystem testing remaining", rc.gevs_minimum("subsystem", True), (4, 2)),
          ("subsystem failure, none remaining", rc.gevs_minimum("subsystem", False), (8, 0)),
          ("system failure, system testing remaining", rc.gevs_minimum("system", True), (6, 2)),
          ("system failure, none remaining", rc.gevs_minimum("system", False), (10, 0))]
    for name, got, want in tv:
        rows.append({"case": f"TVAC rework rule: {name}", "source": "GEVS §2.6.2.2.2", "computed": str(got),
                     "published": str(want), "tol": 0, "unit": "cycles", "pass": got == want})
    # cross-check against the shared package tools/testlevels (if present)
    tool = {}
    try:
        import os
        os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
        sys.dont_write_bytecode = True
        root = HERE.parents[2]
        sys.path.insert(0, str(root / "tools" / "testlevels" / "src"))
        sys.path.insert(0, str(root / "tools" / "c2o_core" / "src"))
        from c2o_testlevels import PSD, random_level, miles, crossover_frequency
        pairs = {
            "workmanship": (PSD.from_points(tl.GEVS_WM).grms(), tl.grms(tl.GEVS_WM)),
            "gevs_qual": (PSD.from_points(tl.GEVS_Q).grms(), tl.grms(tl.GEVS_Q)),
            "gevs_acc": (PSD.from_points(tl.GEVS_A).grms(), tl.grms(tl.GEVS_A)),
            "spx_mpe": (PSD.from_points(tl.SPX_MPE).grms(), tl.grms(tl.SPX_MPE)),
            "eosat1_protoflight": (random_level(PSD.from_points(tl.SPX_MPE), "protoflight", "gevs").psd.grms(), env),
            "miles_150Hz_Q10_0.04": (miles(PSD.from_points([(20, 0.04), (2000, 0.04)]), 150, 10),
                                     math.sqrt(math.pi / 2 * 150 * 10 * 0.04)),
        }
        try:
            pairs["crossover_1.25g_12.5mm"] = (crossover_frequency(1.25, 12.5e-3), f_d1)
        except Exception:
            pass
        for k, (a, b) in pairs.items():
            a = float(getattr(a, "grms", a)) if not isinstance(a, (int, float)) else a
            tool[k] = {"tool": a, "prototype": b, "rel_diff": abs(a - b) / b}
        tool["max_rel_diff"] = max(v["rel_diff"] for v in tool.values())
    except Exception as exc:          # package absent or API changed
        tool["error"] = repr(exc)
    out = {"rows": rows, "n": len(rows), "n_pass": sum(r["pass"] for r in rows), "tool_crosscheck": tool}
    (HERE / "ch91_testlevels_validation.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in rows:
        c = r["computed"]; p = r["published"]
        cs = f"{c:.4g}" if isinstance(c, float) else c
        ps = f"{p:.4g}" if isinstance(p, float) else p
        print(f"{'PASS' if r['pass'] else 'FAIL'}  {r['case']:62s} {cs:>32s} vs {ps:>32s} {r['unit']}")
    print(f"{out['n_pass']}/{out['n']} pass")
    print("tools/testlevels cross-check:", {k: (f"{v['tool']:.5g} vs {v['prototype']:.5g}" if isinstance(v, dict) else v) for k, v in tool.items()})
    return 0 if out["n_pass"] == out["n"] else 1


if __name__ == "__main__":
    sys.exit(main())
