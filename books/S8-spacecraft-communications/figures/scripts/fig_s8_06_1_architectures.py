#!/usr/bin/env python3
"""Figure 6.1: three receiver architectures for a small-spacecraft transceiver (schematic)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
plt.rcParams.update({
    "font.family": ["DejaVu Sans"], "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.prop_cycle": matplotlib.cycler(color=["#1f4e79", "#c0504d", "#4f8f3a", "#8064a2", "#d08a1a", "#555555"]),
})
def save(fig, name):
    fig.savefig(OUTDIR / name, dpi=200, bbox_inches="tight")
    print("wrote", OUTDIR / name)
from matplotlib.patches import FancyBboxPatch
plt.rcParams["axes.grid"] = False
rows = [
    ("(a) Superheterodyne", ["Diplexer", "LNA", "RF filter", "Mixer\n(LO 1)", "IF filter\n(SAW)", "IF amp\n+ AGC", "I/Q demod\n(LO 2)", "ADC\n(low rate)", "Digital\ndemod"]),
    ("(b) Direct conversion\n(zero IF)", ["Diplexer", "LNA", "RF filter", "I/Q mixer\n(LO at RF)", "Baseband\nfilters", "Baseband\namps", "ADC x2", "DC-offset,\nI/Q correction", "Digital\ndemod"]),
    ("(c) Direct sampling\n(RF-sampling SDR)", ["Diplexer", "LNA", "RF filter\n(anti-alias)", "Gain\nblock", "RF ADC\n(GS/s)", "Digital\ndown-conv.", "Decimation", "FPGA / DSP", "Software\ndemod"]),
]
fig, ax = plt.subplots(figsize=(7.6, 3.9))
ax.set_xlim(0, 16.5); ax.set_ylim(0, 9.4); ax.axis("off")
w, h, gap = 1.56, 1.25, 0.24
analog, digital = "#dbe6f1", "#e3efd9"
digit_from = [7, 6, 4]
for r, (title, blocks) in enumerate(rows):
    y = 7.3 - r * 3.0
    ax.text(0.05, y + h + 0.3, title, fontsize=7.6, fontweight="bold", va="bottom")
    x = 0.3
    for i, b in enumerate(blocks):
        col = digital if i >= digit_from[r] else analog
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=col, ec="#1f4e79", lw=0.8))
        ax.text(x + w / 2, y + h / 2, b, ha="center", va="center", fontsize=5.9)
        if i < len(blocks) - 1:
            ax.annotate("", xy=(x + w + gap - 0.03, y + h / 2), xytext=(x + w + 0.03, y + h / 2),
                        arrowprops=dict(arrowstyle="->", lw=0.8))
        x += w + gap
ax.add_patch(FancyBboxPatch((11.0, 9.0), 0.4, 0.3, boxstyle="square,pad=0", fc=analog, ec="#1f4e79", lw=0.8))
ax.text(11.5, 9.15, "analogue", fontsize=6.5, va="center")
ax.add_patch(FancyBboxPatch((13.2, 9.0), 0.4, 0.3, boxstyle="square,pad=0", fc=digital, ec="#1f4e79", lw=0.8))
ax.text(13.7, 9.15, "digital", fontsize=6.5, va="center")
save(fig, "fig_s8_06_1_architectures.png")
