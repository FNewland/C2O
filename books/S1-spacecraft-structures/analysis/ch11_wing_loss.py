#!/usr/bin/env python3
"""S1 Ch. 11 -- WE 11.4: power consequence of a wing that fails to deploy (or deploys but
produces nothing), computed with the repository's power-budget closure tool
sim/tools/power_budget.py (EOL sizing case, worst beta over a year) on temporary copies of
the EOSAT-1 configuration with one or both wing areas set to zero. The simulator
configuration itself is not modified. Writes analysis/out/ch11_wing_loss.json.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from ch09_psd import CFG, REPO, save

TOOL = REPO / "sim" / "tools" / "power_budget.py"


def run(case: str, profile: str) -> dict:
    scratch = Path(__file__).resolve().parent / "out" / "tmp"   # keep temporary configs inside the volume
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as td:
        cfg = Path(td) / "eosat1"
        shutil.copytree(CFG, cfg)
        eps = cfg / "subsystems" / "eps.yaml"
        txt = eps.read_text()
        if case in ("one_wing", "no_wings"):
            txt = re.sub(r"(\n\s*wing_my_area_m2:)\s*[0-9.]+", r"\1 0.0", txt)
        if case == "no_wings":
            txt = re.sub(r"(\n\s*wing_py_area_m2:)\s*[0-9.]+", r"\1 0.0", txt)
        eps.write_text(txt)
        p = subprocess.run([sys.executable, str(TOOL), "--config", str(cfg), "--profile", profile, "--report", "json"],
                           capture_output=True, text=True, cwd=REPO / "sim",
                           env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1"})
        d = json.loads(p.stdout)
    out = {}
    for epoch, rows in d["results"].items():
        r = rows[0]
        out[epoch] = {k: r[k] for k in ("gen_avg_w", "load_avg_w", "margin_w", "margin_ratio", "soc_min", "shed_events")}
    return out


def main():
    res = {}
    for case in ("both_wings", "one_wing", "no_wings"):
        res[case] = {prof: run(case, prof) for prof in ("nominal", "nominal_imaging")}
    ep = [k for k in res["both_wings"]["nominal"] if k.startswith("worst")][0]
    g2, g1 = res["both_wings"]["nominal"][ep]["gen_avg_w"], res["one_wing"]["nominal"][ep]["gen_avg_w"]
    res["one_wing_loss_W"] = g2 - g1
    res["one_wing_loss_frac"] = (g2 - g1) / g2
    res["body_cell_area_m2"] = 0.060 + 0.060 + 0.030 + 0.030 + 0.018 + 0.0   # geometry.yaml body_panels
    save("ch11_wing_loss", res)
    return res


if __name__ == "__main__":
    r = main()
    for c, v in r.items():
        if not isinstance(v, dict):
            continue
        for p, e in v.items():
            for ep, x in e.items():
                print(c, p, ep[:10], {k: round(val, 2) for k, val in x.items()})
