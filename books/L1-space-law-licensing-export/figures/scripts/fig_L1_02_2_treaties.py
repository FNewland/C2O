#!/usr/bin/env python3
"""Figure 2.2 - The five UN space treaties and the resolutions an engineer meets, with parties at 1 January 2026 (data: analysis/ch02_launching_states.json, from A/AC.105/C.2/2026/CRP.9/Rev.1).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_02_2_treaties.png at 200 dpi.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)

for _f in font_manager.findSystemFonts():
    if "Montserrat" in _f and "Italic" not in _f:
        font_manager.fontManager.addfont(_f)
_fam = "Montserrat" if any("Montserrat" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": _fam, "font.size": 9, "axes.edgecolor": "#444444",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, LIGHT, BAND, BAND2 = ("#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32",
                                                              "#6a1b9a", "#6e6e6e", "#bdbdbd", "#e8eef5", "#fdf0e6")


def box(ax, x, y, w, h, text, fc=BAND, ec=BLUE, fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2, text=None, fs=7, color=GREY, off=(0.0, 0.0)):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, fontsize=fs, color=GREY,
                ha="center", va="center", backgroundcolor="white")


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.06, facecolor="white")
    print("wrote", OUT / f"{name}.png")
import datetime as dt

d = json.loads((VOL / "analysis" / "ch02_launching_states.json").read_text(encoding="utf-8"))
S = d["status_2026"]
NAMES = {"OST": "Outer Space Treaty", "ARRA": "Rescue Agreement", "LIAB": "Liability Convention",
         "REG": "Registration Convention", "MOON": "Moon Agreement"}
RES = [(1986, "41/65"), (2004, "59/115"), (2007, "62/101"), (2013, "68/74"), (2019, "LTS")]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 3.6), gridspec_kw={"width_ratios": [2.3, 1]})
yr = lambda s: dt.date.fromisoformat(s).year + (dt.date.fromisoformat(s).timetuple().tm_yday - 1) / 365.25
keys = list(NAMES)
for i, k in enumerate(keys):
    y = len(keys) - i
    a, f = yr(S[k]["adopted"]), yr(S[k]["in_force"])
    ax.plot([a, f], [y, y], color=GREY, lw=1.0)
    ax.plot([a], [y], "o", ms=4, color=GREY, mfc="white")
    ax.plot([f], [y], "o", ms=5, color=BLUE)
    ax.plot([f, 2026], [y, y], color=BLUE, lw=3, alpha=0.25, solid_capstyle="butt")
    ax.text(f + 0.6, y + 0.22, f"{NAMES[k]} (in force {S[k]['in_force'][:4]})", fontsize=7, color=INK)
for j, (y0, txt) in enumerate(RES):
    ax.plot([y0, y0], [0.15, 0.55], color=ORANGE, lw=1.2)
    ax.text(y0, 0.05 - 0.32 * (j % 2), txt, rotation=0, fontsize=6.5, color=ORANGE, ha="center", va="top")
ax.text(1964.5, 0.35, "GA resolutions", fontsize=6.5, color=ORANGE, va="center")
ax.set_xlim(1964, 2027); ax.set_ylim(-0.8, len(keys) + 0.8)
ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xticks([1966, 1976, 1986, 1996, 2006, 2016, 2026]); ax.tick_params(labelsize=7)
ax.text(1964, len(keys) + 0.6, "open circle: adopted by the General Assembly; filled: entry into force", fontsize=6.5, color=GREY)
# Resolution labels alternate heights to avoid overlap
for t in ax.texts[-len(RES) - 1:-1]:
    pass
r = [S[k]["R"] for k in keys]; s = [S[k]["S"] for k in keys]
yy = range(len(keys), 0, -1)
bx.barh(list(yy), r, color=BLUE, height=0.55, label="parties (R)")
bx.barh(list(yy), s, left=r, color=LIGHT, height=0.55, label="signature only (S)")
for y, rv, sv in zip(yy, r, s):
    bx.text(rv + sv + 2, y, f"{rv} + {sv}", va="center", fontsize=7)
bx.set_yticks(list(yy)); bx.set_yticklabels(keys, fontsize=7)
bx.set_xlim(0, 175); bx.tick_params(labelsize=7); bx.set_xlabel("States at 1 Jan 2026", fontsize=7.5)
bx.legend(fontsize=6.5, frameon=False, loc="lower right")
fig.tight_layout()
save(fig, "fig_L1_02_2_treaties")
