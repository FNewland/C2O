"""Shared helpers for the S1 chapter scripts (configuration loading, constants)."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
G0 = 9.80665  # m/s^2, standard gravity


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def node_masses() -> dict:
    """Dry masses of the tcs.yaml thermal nodes, as in 00_baseline_check.py (H1.5)."""
    tcs = load("subsystems/tcs.yaml")
    m = {n["name"]: float(n["mass_kg"]) for n in tcs["network"]["nodes"] if "mass_kg" in n}
    m["battery"] = 0.5 + 0.1   # node given as capacitance; 0.5 kg cells + 0.1 kg bracket (comment)
    m["prop_dry"] = 1.15       # node given as capacitance; prop.yaml dry module mass
    return m


def save(name: str, res: dict) -> None:
    OUT.mkdir(exist_ok=True)
    with open(OUT / f"{name}.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, default=float)
