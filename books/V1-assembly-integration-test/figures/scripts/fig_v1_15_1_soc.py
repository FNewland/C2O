#!/usr/bin/env python3
"""Figure 15.1 -- EOSAT-1 battery SoC from last charge to launch (data: analysis/ch15_soc_budget.json; BPX datasheet currents)."""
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

import json
import numpy as np


def main():
    s = json.loads((VOL / "analysis" / "ch15_soc_budget.json").read_text(encoding="utf-8"))
    cap_ah = s["inputs"]["cap_ah"]
    days = np.linspace(0, 100, 201)
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    for lab, i, sd, col, ls in (("standby max 120 µA, 3 %/month", 120e-6, 3.0, ORANGE, "-"),
                                ("standby max 120 µA, 2 %/month", 120e-6, 2.0, BLUE, "-"),
                                ("standby typ 50 µA, 2 %/month", 50e-6, 2.0, GREEN, "-"),
                                ("ENA left active, 5 mA (error)", 5e-3, 2.0, PURPLE, "--")):
        soc = 100 - 100 * i * days * 24 / cap_ah - sd * days / 30.4375
        ax.plot(days, np.clip(soc, 0, 100), color=col, ls=ls, lw=1.8, label=lab)
    ax.axhline(90, color=GREY, lw=1, ls=":"); ax.text(47, 87.0, "simulator LEOP start 90 %", ha="left", fontsize=7.5, color=GREY)
    ax.axhline(60, color=GREY, lw=1, ls=":"); ax.text(99, 60.8, "LEOP-007 precondition 60 %", ha="right", fontsize=7.5, color=GREY)
    ax.axvspan(0, 45, color=BAND, zorder=0); ax.text(1, 3, "encapsulated + pad, up to 45 days", fontsize=7.5, color=GREY)
    ax.set_xlim(0, 100); ax.set_ylim(0, 102)
    ax.set_xlabel("Days from last charge (100 %)"); ax.set_ylabel("State of charge (%)")
    ax.legend(loc="center left", fontsize=7.5, bbox_to_anchor=(0.0, 0.42))
    fig.tight_layout()
    save(fig, "fig_v1_15_1_soc")


if __name__ == "__main__":
    main()
