#!/usr/bin/env python3
"""Ch. 15 problem answers. Writes ch15_problems.json.

P15.5 Regression selection after a change to the S11 schedule handler: test files under
      sim/tests/ whose text mentions S11 (regex 's11|_handle_s11|time.?based|schedule' on
      lower-cased text, word 'schedule' counted separately), against the full suite.
P15.8 MC/DC versus exhaustive testing for n independent conditions: n + 1 vs 2^n for
      n = 5, 10, 20.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = HERE.parents[2] / "sim/tests"


def main():
    files = sorted(TESTS.rglob("test_*.py"))
    strict = re.compile(r"\bs11\b|_handle_s11|\(11,\s*\d+\)|tc\[11|service[ _=]*11\b")
    broad = re.compile(r"schedul")
    n_strict = n_broad = 0
    for f in files:
        t = f.read_text(encoding="utf-8", errors="replace").lower()
        if strict.search(t):
            n_strict += 1
        if strict.search(t) or broad.search(t):
            n_broad += 1
    out = {"P15_5": {"suite_files": len(files), "files_mentioning_s11": n_strict,
                     "files_mentioning_s11_or_schedule": n_broad,
                     "share_strict_pct": round(100 * n_strict / len(files), 1),
                     "share_broad_pct": round(100 * n_broad / len(files), 1)},
           "P15_8": {str(n): {"mcdc_min": n + 1, "exhaustive": 2**n} for n in (5, 10, 20)}}
    (HERE / "ch15_problems.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
