"""Shared figure helpers for S4 Chapters 9-12: series style from c2o_core."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
apply_style()
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
C = COLORS


def data(name):
    return json.load(open(VOL / "analysis" / "out" / name))


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / f"{name}.png")
