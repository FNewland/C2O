#!/usr/bin/env python3
"""Figure 15.3 -- AIT-to-operations hand-over contents mapped to O1 chapters (schematic)."""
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
    fig, ax = blank((7.4, 5.0), (0, 16), (0, 11))
    items = [
        ("As-built list, software versions, checksums", "O1 Ch. 2, 6"),
        ("Validated database and AIT-vs-flight limit sets", "O1 Ch. 6, 11"),
        ("Validated cards with their SVT records (Ch. 13)", "O1 Ch. 7, 13"),
        ("Baselines: currents, temperatures, RF levels", "O1 Ch. 15"),
        ("What only orbit can validate (Table 13.4)", "O1 Ch. 14, 15"),
        ("Open NCRs, waivers, unreproduced anomalies", "O1 Ch. 17"),
        ("Inhibits, timer, launch configuration", "O1 Ch. 14"),
        ("Last charge: SoC, date, predicted SoC", "O1 Ch. 14"),
        ("Measured mass, CG, inertia, dipole, alignment", "O1 Ch. 9, O3"),
        ("Test archive and reports, per configuration", "O1 Ch. 11"),
    ]
    ax.text(4.2, 10.5, "Hand-over item from AIT", ha="center", fontsize=9, weight="bold")
    ax.text(13.2, 10.5, "Where operations uses it", ha="center", fontsize=9, weight="bold")
    for i, (a, b) in enumerate(items):
        y = 9.4 - i * 0.98
        box(ax, 0.0, y, 8.6, 0.8, a, fs=7.5)
        box(ax, 11.2, y, 4.0, 0.8, b, fs=7.5, fc=BAND)
        arrow(ax, 8.6, y + 0.4, 11.2, y + 0.4)
    save(fig, "fig_v1_15_3_handover")


if __name__ == "__main__":
    main()
