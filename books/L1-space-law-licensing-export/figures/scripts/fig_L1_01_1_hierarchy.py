#!/usr/bin/env python3
"""Figure 1.1 - The hierarchy of obligations, with Canadian examples (dated 1 December 2026).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_01_1_hierarchy.png at 200 dpi.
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

LEVELS = [  # (level, who changes it, examples)
    ("Treaty", "States, by negotiation and ratification",
     "Outer Space Treaty Art. VI; Liability, Registration Conventions; ITU Radio Regulations (2024)"),
    ("Statute", "Parliament",
     "Radiocommunication Act; Remote Sensing Space Systems Act; Export and Import Permits Act"),
    ("Regulation", "Governor in Council (Cabinet)",
     "Radiocommunication Regulations; SOR/2007-66; Export Control List (SOR/89-202)"),
    ("Policy, procedure, decision", "Department (ISED, GAC)",
     "CPC-2-6-02 Issue 7; SMSE-009-26; RSSSA licence application guide v2.1"),
    ("Condition of licence", "Department, per licence",
     "N2 standard conditions; conditions written into the EOSAT-1 licence"),
    ("Standard or guideline", "ISO, IADC, COPUOS, Cal Poly",
     "IADC guidelines Rev. 4; ISO 24113; COPUOS LTS guidelines; CDS Rev 14.1"),
]
fig, ax = plt.subplots(figsize=(7.2, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, len(LEVELS) + 0.6); ax.axis("off")
n = len(LEVELS)
for i, (lvl, who, ex) in enumerate(LEVELS):
    y = n - i - 0.5
    w = 3.0 + 0.4 * i
    fc = BAND if i < 5 else BAND2
    ec = BLUE if i < 5 else ORANGE
    ax.add_patch(FancyBboxPatch((2.55 - w / 2, y - 0.38), w, 0.76, boxstyle="round,pad=0.01,rounding_size=0.05",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(2.55, y + 0.12, lvl, ha="center", va="center", fontsize=8.5, fontweight="bold", color=INK)
    ax.text(2.55, y - 0.18, who, ha="center", va="center", fontsize=6.3, color=GREY)
    ax.text(5.55, y, ex, ha="left", va="center", fontsize=7.0, color=INK, wrap=True)
ax.annotate("", xy=(5.25, n - 0.1), xytext=(5.25, 0.15),
            arrowprops=dict(arrowstyle="-|>", color=GREY, lw=0.9))
ax.text(5.1, n / 2, "harder and slower to change", rotation=90, ha="center", va="center",
        fontsize=6.5, color=GREY)
ax.text(0.0, n + 0.35, "Binding instruments (blue) and voluntary ones that bind once a licence or contract invokes them (orange)",
        fontsize=7, color=GREY, ha="left")
save(fig, "fig_L1_01_1_hierarchy")
