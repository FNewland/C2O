"""Shared figure set-up for the D4 chapter 13-16 figure scripts (series style via c2o_core)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
VOL = pathlib.Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
sys.path.insert(0, str(VOL / "analysis"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
apply_style()
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)

def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name + ".png")
