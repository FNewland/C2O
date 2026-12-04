#!/usr/bin/env python3
"""Figure 15.2 -- EOSAT-1 launch-site timeline (data: analysis/ch15_launch_timeline.json)."""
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


def main():
    d = json.loads((VOL / "analysis" / "ch15_launch_timeline.json").read_text(encoding="utf-8"))
    rows = d["rows"]
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    n = len(rows)
    for i, r in enumerate(rows):
        y = n - 1 - i
        col = ORANGE if r["hazardous"] else (BLUE if r["id"] in {"A1", "A2", "A3", "A4", "A5", "A6", "A7"} else GREY)
        ax.barh(y, max(r["dur_d"], 0.25), left=r["start_d"], color=col, height=0.55, edgecolor="white")
        if r["hold_point"]:
            ax.plot(r["end_d"], y, marker="D", color=INK, ms=4.5)
        ax.text(-27.6, y, r["name"], ha="right", va="center", fontsize=7.5)
    ax.set_yticks([]); ax.set_xlim(-28, 1.5)
    ax.set_xlabel("Days relative to launch")
    ax.axvline(-d["days_last_charge_to_launch"], color=GREEN, ls="--", lw=1)
    ax.text(-d["days_last_charge_to_launch"] + 0.3, n - 0.6, "last charge", color=GREEN, fontsize=7.5)
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax.legend(handles=[Patch(color=BLUE, label="EOSAT-1 team (PPF)"), Patch(color=ORANGE, label="hazardous operation"),
                       Patch(color=GREY, label="launch provider"),
                       Line2D([], [], marker="D", color=INK, ls="none", ms=4.5, label="hold point")],
              loc="upper right", fontsize=7, ncol=1)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()
    save(fig, "fig_v1_15_2_launch_site")


if __name__ == "__main__":
    main()
