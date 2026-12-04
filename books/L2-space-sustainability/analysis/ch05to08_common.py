"""Shared helpers for the L2 chapter scripts (Chapters 5-8).

Loads the baseline functions of 00_baseline_check.py (CIRA-72 table, circular and eccentric
decay solvers, constants) without copying them, so every chapter uses the integrator whose
results are logged in NUMBERS.md (H1-H6). Also exposes the NRLMSIS 2.1 global-mean density
table shipped in SpaceCDF (design/packages/spacecdf-common, MIT) as a second density model.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics import disposal as scdf  # noqa: E402


def load(name):
    return base.load(name)


def dump(obj, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2)


def show(d, indent=0):
    for k, v in d.items():
        if isinstance(v, dict):
            print(" " * indent + f"{k}:")
            show(v, indent + 4)
        else:
            print(" " * indent + f"{k}: {v}")
