#!/usr/bin/env python3
"""Figure 14.3 -- Document tree for AIT, from verification plan to end-item data package (schematic)."""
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


def main():
    fig, ax = blank((7.4, 4.8), (0, 16), (0, 10.4))
    box(ax, 4.5, 9.0, 7.0, 1.0, "Verification plan and VCD (Chapter 2)", weight="bold", fc=BAND)
    box(ax, 0.3, 7.0, 4.6, 1.2, "AIT plan\n(flow, facilities, schedule)")
    box(ax, 5.7, 7.0, 4.6, 1.2, "Test specification\n(per test: what and why)")
    box(ax, 11.1, 7.0, 4.6, 1.2, "Analysis reports\n(verification by analysis)")
    for x in (2.6, 8.0, 13.4):
        arrow(ax, 8.0, 9.0, x, 8.2)
    box(ax, 5.7, 5.0, 4.6, 1.2, "Test procedure\n(how, step by step)")
    arrow(ax, 8.0, 7.0, 8.0, 6.2)
    box(ax, 0.3, 5.0, 4.6, 1.2, "TRR data package\n(§14.5.1)")
    arrow(ax, 5.7, 5.6, 4.9, 5.6)
    box(ax, 5.7, 3.0, 4.6, 1.2, "As-run procedure, log,\narchive, anomaly reports")
    arrow(ax, 8.0, 5.0, 8.0, 4.2)
    box(ax, 11.1, 3.0, 4.6, 1.2, "NCRs and dispositions\n(ECSS-Q-ST-10-09)")
    arrow(ax, 10.3, 3.6, 11.1, 3.6)
    box(ax, 5.7, 1.0, 4.6, 1.2, "Test report\n(results vs criteria)")
    arrow(ax, 8.0, 3.0, 8.0, 2.2)
    box(ax, 11.1, 0.4, 4.6, 1.6, "End-item data package\n(as-built, logbook, open\nitems, certificates)", weight="bold")
    arrow(ax, 10.3, 1.6, 11.1, 1.2); arrow(ax, 13.4, 3.0, 13.4, 2.0)
    box(ax, 0.3, 1.0, 4.6, 1.2, "VCD status update\n(close-out evidence)")
    arrow(ax, 5.7, 1.6, 4.9, 1.6)
    save(fig, "fig_v1_14_3_documents")


if __name__ == "__main__":
    main()
