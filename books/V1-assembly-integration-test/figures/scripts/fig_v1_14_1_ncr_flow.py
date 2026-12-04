#!/usr/bin/env python3
"""Figure 14.1 -- Anomaly and nonconformance flow with decision points (after ECSS-Q-ST-10-09 concepts; drawn afresh)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "savefig.facecolor": "white", "savefig.dpi": 200,
                     "axes.edgecolor": "#1f1f1f", "axes.grid": True, "grid.color": "#bdbdbd",
                     "grid.linewidth": 0.5, "grid.alpha": 0.6, "legend.frameon": False})
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e", "#e8eef5"


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8.5, weight="normal", ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight, color=INK, wrap=True)


def arrow(ax, x0, y0, x1, y1, text=None, color=INK, both=False, fs=7.5, off=(0, 0.12), ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=10, lw=1.0, color=color, ls=ls, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], text, ha="center", va="center",
                fontsize=fs, color=color, bbox=dict(fc="white", ec="none", pad=0.5))


def blank(figsize, xlim, ylim):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", p.relative_to(REPO))


def diamond(ax, x, y, w, h, text, fs=8):
    from matplotlib.patches import Polygon
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y + h), (x + w, y + h / 2), (x + w / 2, y)],
                         closed=True, fc=BAND, ec=INK, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def main():
    fig, ax = blank((7.4, 5.6), (0, 16), (0, 12.4))
    box(ax, 0.3, 10.8, 3.6, 1.2, "Unexpected result\nduring a test step")
    box(ax, 0.3, 8.9, 3.6, 1.3, "STOP, SAFE, RECORD\n(test conductor)", weight="bold")
    box(ax, 0.3, 6.9, 3.6, 1.4, "Anomaly report\n(time, configuration,\ndata, as-run step)")
    diamond(ax, 0.1, 4.3, 4.0, 2.0, "Test set-up\nor procedure\nerror?")
    box(ax, 0.3, 1.6, 3.6, 1.6, "Correct set-up or\nprocedure (redline),\nrepeat step; record")
    arrow(ax, 2.1, 10.8, 2.1, 10.2); arrow(ax, 2.1, 8.9, 2.1, 8.3); arrow(ax, 2.1, 6.9, 2.1, 6.3)
    arrow(ax, 2.1, 4.3, 2.1, 3.2, "yes", off=(0.35, 0))
    arrow(ax, 4.1, 5.3, 5.4, 5.3, "no / unknown", off=(0, 0.3))
    box(ax, 5.4, 4.5, 3.8, 1.6, "Nonconformance\nreport (NCR)\nitem quarantined")
    diamond(ax, 5.2, 1.2, 4.2, 2.3, "Minor?\n(no effect on\nform, fit, function)")
    arrow(ax, 7.3, 4.5, 7.3, 3.5)
    box(ax, 5.4, 7.0, 3.8, 1.6, "Investigation:\nfault tree, root cause,\ncorrective action")
    arrow(ax, 7.3, 6.1, 7.3, 7.0)
    box(ax, 10.4, 1.4, 2.6, 1.8, "Internal\nNRB\n(supplier)")
    box(ax, 13.3, 1.4, 2.5, 1.8, "Customer\nNRB")
    arrow(ax, 9.4, 2.35, 10.4, 2.3, "yes", off=(0, 0.3))
    arrow(ax, 7.3, 1.2, 7.3, 0.4); ax.plot([7.3, 14.55], [0.4, 0.4], color=INK, lw=1.0)
    arrow(ax, 14.55, 0.4, 14.55, 1.4); ax.text(10.9, 0.65, "major", fontsize=7.5)
    box(ax, 10.4, 5.2, 5.4, 3.6, "Disposition:\nuse as is / repair / rework /\nreturn to supplier / scrap\n\nwith retest decision\n(GEVS 2.4.2.8, 2.6.2.2.2)", fc="white")
    arrow(ax, 11.7, 3.2, 11.7, 5.2); arrow(ax, 14.55, 3.2, 14.55, 5.2)
    arrow(ax, 9.2, 7.8, 10.4, 7.8, "root cause\nknown", off=(0, 0.45))
    box(ax, 10.4, 9.8, 5.4, 1.9, "Implement, retest, verify\ncorrective action, close NCR;\nupdate VCD and as-built list", weight="bold")
    arrow(ax, 13.1, 8.8, 13.1, 9.8)
    save(fig, "fig_v1_14_1_ncr_flow")


if __name__ == "__main__":
    main()
