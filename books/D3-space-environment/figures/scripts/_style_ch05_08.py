"""Shared figure style for D3 Chapters 5-8 (white background, Montserrat or DejaVu Sans)."""
from pathlib import Path
import importlib.util
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ANA = HERE.parents[1] / "analysis"
OKABE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000"]


def setup():
    fam = "DejaVu Sans"
    for f in font_manager.findSystemFonts():
        if "Montserrat" in f and "Italic" not in f:
            font_manager.fontManager.addfont(f)
            fam = "Montserrat"
    plt.rcParams.update({"font.family": fam, "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
                         "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.prop_cycle": matplotlib.cycler(color=OKABE),
                         "legend.frameon": False})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    print("wrote", OUT / name)


def load(modname, fn):
    s = importlib.util.spec_from_file_location(modname, ANA / fn)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
