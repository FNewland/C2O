#!/usr/bin/env python3
"""Ch. 15 WE15.2 -- the simulator's test suite as a test pyramid.

Counts test_*.py files and 'def test_' functions under sim/tests/, by directory, and
assigns each directory to a layer:
  unit         test_common, test_simulator, test_rfsim, test_mcs, test_planner, test_link,
               test_gateway, test_i18n, and the files at the top of sim/tests/ are classified
               by name (below);
  content      test_content (configuration and documentation consistency: the 'database'
               checks of Ch. 6);
  integration  test_integration, test_commissioning;
  acceptance   test_acceptance, test_e2e_browser.
Top-level files: names containing 'acceptance', 'e2e', 'commissioning_sequence',
'mcs_hk_round_trip', 'scenario' or 'obc_startup' are counted as integration; the rest as
unit. The classification is the author's reading of the file names, stated in the text.
Writes ch15_test_inventory.json.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TESTS = REPO / "sim/tests"
LAYER = {
    "test_common": "unit", "test_simulator": "unit", "test_rfsim": "unit", "test_mcs": "unit",
    "test_planner": "unit", "test_link": "unit", "test_gateway": "unit", "test_i18n": "unit",
    "test_content": "content", "test_integration": "integration",
    "test_commissioning": "integration", "test_acceptance": "acceptance",
    "test_e2e_browser": "acceptance",
}
TOP_INTEGRATION = re.compile(r"acceptance|e2e|commissioning_sequence|mcs_hk_round_trip|scenario|obc_startup")


def main():
    files = sorted(TESTS.rglob("test_*.py"))
    by_dir = defaultdict(lambda: {"files": 0, "tests": 0})
    by_layer = defaultdict(lambda: {"files": 0, "tests": 0})
    for f in files:
        rel = f.relative_to(TESTS)
        top = rel.parts[0] if len(rel.parts) > 1 else "(top level)"
        if top == "(top level)":
            layer = "integration" if TOP_INTEGRATION.search(f.name) else "unit"
        else:
            layer = LAYER.get(top, "unit")
        n = len(re.findall(r"^\s*(?:async\s+)?def test_", f.read_text(encoding="utf-8", errors="replace"), re.M))
        by_dir[top]["files"] += 1
        by_dir[top]["tests"] += n
        by_layer[layer]["files"] += 1
        by_layer[layer]["tests"] += n
    total_f = sum(v["files"] for v in by_layer.values())
    total_t = sum(v["tests"] for v in by_layer.values())
    for v in by_layer.values():
        v["file_share_pct"] = round(100 * v["files"] / total_f, 1)
        v["test_share_pct"] = round(100 * v["tests"] / total_t, 1)
    out = {"total_files": total_f, "total_test_functions": total_t,
           "by_layer": dict(by_layer), "by_directory": dict(sorted(by_dir.items()))}
    (HERE / "ch15_test_inventory.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
