"""Figure style for S6 Chapters 5-8: white background, Montserrat (DejaVu Sans fallback),
no chart junk, Okabe-Ito colours, PNG at 200 dpi in figures/out/."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
OUT.mkdir(exist_ok=True)
ANALYSIS = HERE.parents[1] / "analysis"
sys.path.insert(0, str(ANALYSIS))

C = {"ink": "#1f1f1f", "blue": "#0072B2", "orange": "#E69F00", "green": "#009E73",
     "red": "#D55E00", "purple": "#CC79A7", "sky": "#56B4E9", "yellow": "#F0E442",
     "grey": "#7a7a7a", "light": "#d9d9d9", "band": "#eef3f8"}


def apply():
    # Montserrat is installed here only as a variable font that matplotlib renders at weight 100,
    # so the static DejaVu Sans is used unless a static Montserrat Regular is present.
    fams = {f.name for f in font_manager.fontManager.ttflist if f.weight == 400 and "[wght]" not in f.fname}
    plt.rcParams.update({
        "font.family": "Montserrat" if "Montserrat" in fams else "DejaVu Sans",
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"], "text.color": C["ink"],
        "xtick.color": C["ink"], "ytick.color": C["ink"],
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "legend.frameon": False, "axes.grid": False, "mathtext.fontset": "dejavusans",
    })


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", p)
