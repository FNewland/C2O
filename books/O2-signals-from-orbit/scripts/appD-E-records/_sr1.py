"""Shared helpers for agent SR1's Appendix D/E rebuilds (series style, 4.43 in)."""
import os, sys, json
sys.path.insert(0, "tools")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sfo_series_style import apply_style, COLORS, SERIES, TEAL, MAG, ORANGE, GREY, INK, LIGHT
apply_style()
plt.rcParams["axes.axisbelow"] = True
REPO = "../satlink-rx"
DATA = "data"
OUT = os.path.dirname(os.path.abspath(__file__))
GREEN, PURPLE, CYAN = COLORS["accent_3"], COLORS["accent_4"], COLORS["accent_6"]
W = 4.43


def J(rel):
    return json.load(open(os.path.join(REPO, rel)))


def save(fig, name, **kw):
    p = os.path.join(OUT, name + ".png")
    fig.savefig(p, dpi=300, **kw)
    plt.close(fig)
    print("wrote", p)
