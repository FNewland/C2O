"""Shared helpers for S6 Chapters 5-8 analysis scripts (paths, config loading, result log).

Each chapter script calls `Log(name)`, records values with `rec()`, and `save()` writes
`<name>.out.json` next to the script.  Values in the chapter text are copied from those files.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
REPO = VOL.parents[1]
CFG = REPO / "sim" / "configs" / "eosat1"
D3 = REPO / "books" / "D3-space-environment" / "analysis"

DAY = 86400.0
YEAR = 365.25 * DAY
DESIGN_LIFE_YR = 3.0      # series baseline: eps.yaml design_life_years 3.0 (sizing case)
ACTIVE_YR = 2.0           # orbit.yaml / prop.yaml "2-year active phase"


def cfg(rel: str) -> dict:
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


class Log:
    def __init__(self, name: str):
        self.name = name
        self.d: dict = {}

    def rec(self, key, value, unit="", check=""):
        self.d[key] = {"value": value, "unit": unit, "check": check}
        v = f"{value:.6g}" if isinstance(value, float) else value
        print(f"{key:<48} {v} {unit}   {check}")
        return value

    def save(self):
        (HERE / f"{self.name}.out.json").write_text(json.dumps(self.d, indent=1, default=str))
