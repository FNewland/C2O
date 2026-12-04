#!/usr/bin/env python3
"""S3 chapter 12 -- run the simulator's power-budget closure tool and keep its output.

Runs `sim/tools/power_budget.py --profile all --orbits 12 --report json` at
3-year EOL and again with --bol, and stores the JSON under analysis/out/ so
the chapter's comparisons (12.5 "three ways to the same answer") can be
rerun without the simulator. Read-only with respect to sim/.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOOL = REPO / "sim" / "tools" / "power_budget.py"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def run(extra, name):
    cmd = [sys.executable, str(TOOL), "--profile", "all", "--orbits", "12", "--report", "json"] + extra
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(REPO))
    data = json.loads(p.stdout)
    (OUT / name).write_text(json.dumps(data, indent=1))
    return data, p.returncode


def main():
    for extra, name in (([], "ch12_power_budget_eol.json"), (["--bol"], "ch12_power_budget_bol.json")):
        d, rc = run(extra, name)
        print(f"== {name} (exit {rc})")
        for case, rs in d["results"].items():
            for r in rs:
                print(f"{case[:28]:28s} {r['profile']:20s} gen {r['gen_avg_w']:6.2f} load {r['load_avg_w']:6.2f} "
                      f"margin {r['margin_w']:6.2f} W {r['margin_wh_per_orbit']:6.2f} Wh ratio {r['margin_ratio']:.3f} "
                      f"socmin {r['soc_min']:.2f} shed {r['shed_events']}")
        for s in d["sustainable_imaging_duty"]:
            print(s)


if __name__ == "__main__":
    main()
