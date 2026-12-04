#!/usr/bin/env python3
"""Figure 14.2 -- Fault tree for the EOSAT-1 TVAC watchdog-reset anomaly (teaching case)."""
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


def gate(ax, x, y, kind):
    from matplotlib.patches import Polygon, Wedge
    if kind == "OR":
        ax.add_patch(Polygon([(x - 0.35, y - 0.3), (x, y + 0.35), (x + 0.35, y - 0.3), (x, y - 0.12)],
                             closed=True, fc="white", ec=INK, lw=1.0))
    else:
        ax.add_patch(Wedge((x, y - 0.25), 0.4, 0, 180, fc="white", ec=INK, lw=1.0))
    ax.text(x, y - 0.05, kind, ha="center", va="center", fontsize=6)


def main():
    fig, ax = blank((7.6, 5.4), (-0.4, 17), (0, 12))
    box(ax, 4.8, 10.5, 7.4, 1.2, "OBC watchdog reset at cold plateau\n(TVAC cycle 2, OBC at -25.0 °C)", weight="bold", fc=BAND)
    gate(ax, 8.5, 9.9, "OR")
    ax.plot([8.5, 8.5], [10.5, 10.25], color=INK, lw=1)
    xs = [1.9, 6.2, 10.8, 15.1]
    labels = ["Hardware fault\nin the OBC", "Software\noverrun", "Power or interface\ndisturbance", "Test set-up\nor EGSE"]
    ax.plot([xs[0], xs[-1]], [9.3, 9.3], color=INK, lw=1); ax.plot([8.5, 8.5], [9.6, 9.3], color=INK, lw=1)
    for x, l in zip(xs, labels):
        ax.plot([x, x], [9.3, 8.9], color=INK, lw=1)
        box(ax, x - 1.7, 7.8, 3.4, 1.1, l)
        gate(ax, x, 7.35, "OR"); ax.plot([x, x], [7.8, 7.7], color=INK, lw=1)
        ax.plot([x, x], [7.05, 6.95], color=INK, lw=0.8); ax.plot([x, x - 1.95], [6.95, 6.95], color=INK, lw=0.8)
    leaves = {
        xs[0]: ["Intermittent solder\njoint (workmanship)", "Oscillator start-up\nor drift at cold", "Part at its -25 °C\nrating limit"],
        xs[1]: ["Task overrun under\nthe cold-plateau CPT", "Watchdog kick task\nstarved (priority)"],
        xs[2]: ["Bus dip at the\ncold plateau", "CAN bus error\nstorm at cold"],
        xs[3]: ["Command flood from\nthe procedure runner", "Chamber feedthrough\nor ground loop"],
    }
    for x, ls in leaves.items():
        n = len(ls)
        ys = [5.6 - i * 1.55 for i in range(n)]
        ax.plot([x - 1.95, x - 1.95], [6.95, ys[-1] + 0.55], color=INK, lw=0.8)
        for y, l in zip(ys, ls):
            ec = ORANGE if "solder" in l else INK
            ax.plot([x - 1.95, x - 1.6], [y + 0.55, y + 0.55], color=INK, lw=0.8)
            box(ax, x - 1.6, y, 3.4, 1.1, l, fs=7.5, ec=ec)
    ax.text(0.2, 0.4, "Orange: root cause confirmed by the investigation (teaching case). Each leaf is closed by a test or an inspection record.",
            fontsize=7.5, color=GREY)
    save(fig, "fig_v1_14_2_fault_tree")


if __name__ == "__main__":
    main()
