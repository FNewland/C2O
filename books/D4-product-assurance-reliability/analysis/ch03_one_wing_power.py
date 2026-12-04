#!/usr/bin/env python3
"""D4 Chapter 3 (and Chapter 2): EOSAT-1 power budget with both wings and with one wing.

Runs the simulator's power-budget closure tool, `sim/tools/power_budget.py`, as a separate
program (it is GPL; nothing is imported from it) on

  (a) the flying configuration `sim/configs/eosat1`, and
  (b) a temporary copy of it in which `subsystems/eps.yaml: solar_panels.wing_my_area_m2`
      is set to 0.0, i.e. the -Y wing has failed to deploy and contributes no power.
      [ASSUMPTION: an undeployed wing generates nothing and does not shade the -Y body panel.]

Both runs use `--profile all --report json` (EOL loss stack, year-long beta sweep, worst-beta
and maximum-eclipse cases). Results are written to analysis/data/ch03_power_budget.json and
printed. The contact statistics of run (a) give the S-band transmitter duty used in Chapter 2.

    python3 analysis/ch03_one_wing_power.py          # run (about 15 s) and print
    python3 analysis/ch03_one_wing_power.py --cached # print the stored result only
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VOL = Path(__file__).resolve().parents[1]
ROOT = VOL.parents[1]
SIM = ROOT / "sim"
CFG = SIM / "configs" / "eosat1"
OUT = VOL / "analysis" / "data" / "ch03_power_budget.json"


def run_budget(config: Path) -> dict:
    cmd = [sys.executable, str(SIM / "tools" / "power_budget.py"), "--config", str(config),
           "--profile", "all", "--report", "json"]
    p = subprocess.run(cmd, cwd=SIM, capture_output=True, text=True, encoding="utf-8")
    # exit status is non-zero when a profile sheds load; that is information, not an error
    return json.loads(p.stdout)


def one_wing_config(tmp: Path) -> Path:
    dst = tmp / "eosat1_one_wing"
    shutil.copytree(CFG, dst)
    eps = dst / "subsystems" / "eps.yaml"
    txt = eps.read_text(encoding="utf-8")
    new, n = re.subn(r"^(\s*wing_my_area_m2:\s*)0\.120", r"\g<1>0.0", txt, flags=re.M)
    assert n == 1, "wing_my_area_m2 not found"
    eps.write_text(new, encoding="utf-8")
    return dst


def summarise(res: dict) -> list[dict]:
    rows = []
    for case, lst in res["results"].items():
        for r in lst:
            rows.append({"case": case, "profile": r["profile"], "gen_avg_w": r["gen_avg_w"],
                         "load_avg_w": r["load_avg_w"], "margin_ratio": r["margin_ratio"],
                         "shed_events": r["shed_events"], "soc_min": r["soc_min"]})
    return rows


def main() -> dict:
    if "--cached" in sys.argv and OUT.exists():
        data = json.loads(OUT.read_text(encoding="utf-8"))
    else:
        # scratch copy kept inside the volume folder (removed on exit); nothing is written outside it
        scratch = VOL / "analysis" / "_scratch"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as td:
            both = run_budget(CFG)
            one = run_budget(one_wing_config(Path(td)))
        data = {"both_wings": summarise(both), "one_wing": summarise(one),
                "contact_stats": both["contact_stats"]}
        shutil.rmtree(scratch, ignore_errors=True)
        OUT.write_text(json.dumps(data, indent=2), encoding="utf-8")
    for key in ("both_wings", "one_wing"):
        print(f"\n{key}")
        for r in data[key]:
            print(f"  {r['case'][:10]:10s} {r['profile']:20s} gen {r['gen_avg_w']:6.2f} W  load "
                  f"{r['load_avg_w']:6.2f} W  ratio {r['margin_ratio']:.3f}  sheds {r['shed_events']:3d}"
                  f"  SoC min {r['soc_min']:5.1f} %")
    cs = data["contact_stats"]
    print(f"\nS-band TX duty (five stations, with auto-TX hold): {cs['tx_duty_with_hold']:.3f}")
    return data


if __name__ == "__main__":
    main()
