"""Shared helpers for the D4 Chapter 1-4 figure scripts: series style (c2o_core.plotting,
the MIT copy of the D1 oer_style palette and fonts), paths and the analysis-module loader."""
import importlib.util
import pathlib
import sys

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
OUT = VOL / "figures" / "out"
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402

apply_style()
SERIES = [COLORS["accent"], COLORS["accent_2"], COLORS["accent_3"], COLORS["accent_4"],
          COLORS["accent_5"], COLORS["accent_6"], COLORS["grey"]]


def analysis(name: str):
    spec = importlib.util.spec_from_file_location(name, VOL / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def save(fig, name: str):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", facecolor="white")
    print(f"wrote {name}.png")
