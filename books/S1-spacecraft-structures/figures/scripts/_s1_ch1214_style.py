"""Shared figure style for the Ch. 12-14 and appendix figure scripts (white, Montserrat/DejaVu Sans, no chart junk)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = VOL.parents[1]
for f in (REPO / "design/docs/assets/fonts").glob("Montserrat-*.ttf"):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white", "mathtext.fontset": "dejavusans"})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a", "grey": "#6e6e6e",
     "light": "#bdbdbd", "band": "#e8eef5"}


def save(fig, name):
    out = VOL / "figures/out" / name; out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200, facecolor="white"); print(out)
