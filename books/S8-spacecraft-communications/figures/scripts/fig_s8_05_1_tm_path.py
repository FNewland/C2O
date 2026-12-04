#!/usr/bin/env python3
"""Figure 5.1: the EOSAT-1 TM coding path with byte counts from analysis/ch05_frame_expansion.json."""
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
import json
from matplotlib.patches import FancyBboxPatch
d = json.load(open(ANA / "ch05_frame_expansion.json"))
plt.rcParams["axes.grid"] = False
fig, ax = plt.subplots(figsize=(7.6, 3.0))
ax.set_xlim(0, 15.0); ax.set_ylim(0, 6); ax.axis("off")
steps = [
    ("PUS packets\n(VC0 real-time,\nVC1 playback)", "variable"),
    ("TM transfer\nframe", f"{d['frame_length']} B\n(6 hdr + {d['data_field']} data\n+ 2 FECF)"),
    (f"RS(255,223)\nI = {d['interleave_depth']}", f"{d['rs_len']} B"),
    ("Pseudo-\nrandomiser", f"{d['rs_len']} B\n(transitions\n{d['transition_density_idle']:.2f} -> {d['transition_density_randomised']:.2f})"),
    ("Attach\nsync marker", f"{d['cadu']} B\n(1ACFFC1D)"),
    ("Conv. r = 1/2\nK = 7", f"{d['conv_bits']} bits\nper frame"),
    ("BPSK / QPSK\nSRRC 0.35", "to PA"),
]
w, h, gap = 1.78, 1.5, 0.3
x = 0.1
centres = []
for i, (name, size) in enumerate(steps):
    col = "#dbe6f1" if i not in (5,) else "#f3dcdb"
    ax.add_patch(FancyBboxPatch((x, 3.2), w, h, boxstyle="round,pad=0.03", fc=col, ec="#1f4e79", lw=0.9))
    ax.text(x + w / 2, 3.2 + h / 2, name, ha="center", va="center", fontsize=6.6)
    ax.text(x + w / 2, 2.9, size, ha="center", va="top", fontsize=6.8, color="#333333")
    centres.append(x + w / 2)
    if i < len(steps) - 1:
        ax.annotate("", xy=(x + w + gap - 0.03, 3.95), xytext=(x + w + 0.03, 3.95),
                    arrowprops=dict(arrowstyle="->", lw=0.9))
    x += w + gap
# HIGH bypass of the convolutional encoder
x4, x6 = centres[4], centres[6]
ax.annotate("", xy=(x6, 4.75), xytext=(x4, 4.75),
            arrowprops=dict(arrowstyle="->", lw=0.9, color="#c0504d", connectionstyle="arc3,rad=-0.35"))
ax.text((x4 + x6) / 2, 5.75, "HIGH rung: RS only, QPSK (conv. bypassed)", ha="center", fontsize=7, color="#c0504d")
ax.text(0.1, 0.35, f"Channel bits per information bit: {d['expansion_concat']:.4f} (SAFE, LOW: RS + conv.)   "
        f"{d['expansion_rs_only']:.4f} (HIGH: RS only)", fontsize=6.6)
save(fig, "fig_s8_05_1_tm_path.png")
