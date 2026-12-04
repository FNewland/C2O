#!/usr/bin/env python3
"""Figure 10.1 -- liability chain for EOSAT-1 damage on the ground, from claimant to operator,
under the E-2 launch arrangement (Liability Convention Arts II, IV, V, VIII; TC-LAUNCH-REQ;
UK-SIA s.36 / UK-OSA s.10 shown as the comparison). Boxes hand-coded.
Output: figures/out/fig_L1_10_1_liability_chain.png"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_L1_10_1_liability_chain.png"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.2); ax.axis("off")


def box(x, y, w, h, text, fc="#deebf7", ec="#2171b5", fs=7.6, style="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                fc=fc, ec=ec, lw=1.0, ls=style))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(x0, y0, x1, y1, text="", dy=0.12, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color="#444444", lw=0.9, ls=ls))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, text, ha="center", va="bottom", fontsize=6.8, color="#333333")


box(0.2, 4.6, 2.0, 1.1, "Person or State\nsuffering damage\n(State X)")
box(3.6, 4.6, 2.8, 1.1, "Claimant State X\n(diplomatic channel;\nArt. VIII, one year: Art. X)")
box(7.6, 4.9, 2.2, 1.0, "Launching States\nCanada (procures)\nUS (territory/facility)", fc="#c6dbef")
arrow(2.2, 5.15, 3.6, 5.15, "presents claim")
arrow(6.4, 5.35, 7.6, 5.35, "")
ax.text(7.0, 4.25, "absolute liability (Art. II);\njoint and several (Art. V)", ha="center", fontsize=6.8, color="#333333")
box(7.6, 2.75, 2.2, 1.25, "Canada's recourse\nto the operator?\nno general statute for\nin-orbit activity found", fc="#fdd0a2", ec="#d94801")
arrow(8.7, 4.9, 8.7, 4.0, "")
box(3.6, 2.75, 2.8, 1.25, "Launch phase only:\nlaunch operator\n(FAA Part 440 insurance;\ncustomer as additional insured)")
box(0.2, 2.75, 2.0, 1.25, "EOSAT-1 operator\n(Canadian university;\nE-2)", fc="#fee6ce", ec="#d94801")
arrow(3.6, 3.35, 2.2, 3.35, "cross-waivers\n(§440.17)", dy=0.05)
box(0.2, 0.35, 4.3, 1.5, "Comparison: UK operator (OSA s.10; SIA ss.34-36)\nmust indemnify HM Government up to the limit\nin the licence; SIA licences must state the limit\n(s.12(2) as amended in 2026); €60 m baseline insurance", fc="#f0f0f0", ec="#888888", style="--")
box(5.2, 0.35, 4.6, 1.5, "Comparison: Bill C-28 (not in force) would let the\nMinister require launch and re-entry operators to\nindemnify Canada, including for Liability Convention\nclaims, and set financial responsibility", fc="#f0f0f0", ec="#888888", style="--")
fig.tight_layout()
fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
