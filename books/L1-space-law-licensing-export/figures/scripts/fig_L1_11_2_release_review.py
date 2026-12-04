#!/usr/bin/env python3
"""Figure 11.2 -- release review flow for a paper, thesis, presentation or code release
(Chapter 11, section 11.4). Decision boxes follow the ECL General Technology and General
Software Notes (GAC-ECL-GUIDE-26) and EAR 15 CFR 734.7-734.8 (US-EAR). Hand-coded.
Output: figures/out/fig_L1_11_2_release_review.png"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_L1_11_2_release_review.png"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.6})
fig, ax = plt.subplots(figsize=(7.6, 5.0), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(-0.5, 7.4); ax.axis("off")


def box(x, y, w, h, t, fc="#deebf7", ec="#2171b5"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.03,rounding_size=0.1", fc=fc, ec=ec, lw=1))
    ax.text(x, y, t, ha="center", va="center")


def diamond(x, y, w, h, t):
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], closed=True, fc="#fff5eb", ec="#d94801", lw=1))
    ax.text(x, y, t, ha="center", va="center", fontsize=7.0)


def arr(x0, y0, x1, y1, t="", side="right"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color="#444444", lw=0.9))
    if t:
        ax.text((x0 + x1) / 2 + (0.12 if side == "right" else -0.12), (y0 + y1) / 2 + 0.06, t,
                ha="left" if side == "right" else "right", fontsize=6.8, color="#333333")


box(3.0, 6.9, 3.9, 0.6, "Draft: paper, thesis chapter, slides, code, config")
diamond(3.0, 5.75, 3.6, 1.1, "Does it contain technology or\nsoftware that a controlled item needs?\n(classification worksheet, C-07)")
arr(3.0, 6.6, 3.0, 6.3)
box(8.0, 5.75, 3.0, 0.7, "Release: record the decision\n(no export control engaged)", fc="#e5f5e0", ec="#31a354")
arr(4.8, 5.75, 6.5, 5.75, "no")
diamond(3.0, 4.15, 3.6, 1.1, "Is the information already\nin the public domain or from\nbasic scientific research?")
arr(3.0, 5.2, 3.0, 4.7, "yes / unsure")
arr(4.8, 4.15, 6.5, 5.55, "yes, with evidence")
diamond(3.0, 2.55, 3.6, 1.1, "Does it rest on proprietary,\nsupplier or US-origin data\nunder an agreement?")
arr(3.0, 3.6, 3.0, 3.1, "no")
box(8.0, 3.35, 3.0, 0.9, "Remove or generalise the\ncontrolled detail; repeat review", fc="#fee6ce", ec="#d94801")
arr(4.8, 2.55, 6.5, 3.2, "yes")
arr(8.0, 3.8, 8.0, 5.4, "after re-review")
box(3.0, 0.9, 3.4, 0.8, "Export control office decides:\npublish (public domain on release)\nor hold and apply for a permit")
arr(3.0, 2.0, 3.0, 1.3, "no, but new\ncontrolled content")
ax.text(5.2, -0.25, "Publication itself moves the content into the public domain; every release before publication\n(co-authors abroad, foreign team members, cloud storage) is a transfer and is screened first.",
        ha="center", fontsize=6.6, color="#444444")
fig.tight_layout()
fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
