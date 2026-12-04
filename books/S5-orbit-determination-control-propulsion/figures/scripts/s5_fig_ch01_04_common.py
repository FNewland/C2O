"""Shared set-up for the S5 Ch 1-4 figure scripts: series style and output path."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
OUT = VOL / "figures" / "out"
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))

from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", p)
