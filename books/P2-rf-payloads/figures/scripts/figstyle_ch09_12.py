"""Shared figure style for P2 Chapters 9-12 (white background, Montserrat or
DejaVu Sans, no chart junk, 200 dpi PNG into figures/out/)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ANALYSIS = HERE.parents[1] / "analysis"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#1f1f1f"
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
GREY = "#6e6e6e"
LIGHT = "#bdbdbd"
BAND = "#e8eef5"


_FONT_DIR = HERE.parents[3] / "design" / "docs" / "assets" / "fonts"


def apply_style() -> None:
    for name in ("Montserrat-Regular.ttf", "Montserrat-Bold.ttf", "Montserrat-Italic.ttf"):
        fp = _FONT_DIR / name
        if fp.exists():
            font_manager.fontManager.addfont(str(fp))
    names = {f.name for f in font_manager.fontManager.ttflist}
    family = "Montserrat" if "Montserrat" in names else "DejaVu Sans"
    plt.rcParams.update({
        "font.family": family,
        "font.size": 9,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "xtick.color": INK,
        "ytick.color": INK,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "legend.frameon": False,
        "mathtext.fontset": "dejavusans",
    })


def save(fig, name: str) -> Path:
    path = OUT / f"{name}.png"
    fig.savefig(path, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", path)
    return path


def load_json(name: str) -> dict:
    return json.loads((ANALYSIS / name).read_text(encoding="utf-8"))
