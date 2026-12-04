#!/usr/bin/env python3
"""Figure 1.1: ECSS phases and reviews, NASA phases, KDPs and life-cycle reviews, and the
technical baselines, on one axis. Data typed from ECSS-M-ST-10C 4.4.3, NPR 7120.5F Table 2-5,
NASA SEH Rev 2 6.5 (baselines)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
apply_style()
OUT = pathlib.Path(__file__).resolve().parents[1] / "out"

fig, ax = plt.subplots(figsize=(11, 5.2))
ax.set_xlim(0, 7); ax.set_ylim(0, 5.4); ax.axis("off")
ecss = [("0", "Mission\nanalysis"), ("A", "Feasibility"), ("B", "Preliminary\ndefinition"),
        ("C", "Detailed\ndefinition"), ("D", "Qualification\nand production"), ("E", "Utilisation"),
        ("F", "Disposal")]
nasa = [("Pre-A", "Concept\nstudies"), ("A", "Concept and\ntechnology dev."), ("B", "Preliminary design,\ntech. completion"),
        ("C", "Final design\nand fabrication"), ("D", "Assembly, integration,\ntest, launch"), ("E", "Operations and\nsustainment"),
        ("F", "Closeout")]
cols = [COLORS["band"], COLORS["band_2"]]
for i, (p, n) in enumerate(ecss):
    ax.add_patch(FancyBboxPatch((i + 0.04, 4.0), 0.92, 0.9, boxstyle="round,pad=0.01,rounding_size=0.05",
                                fc=cols[i % 2], ec=COLORS["accent"], lw=1))
    ax.text(i + 0.5, 4.62, f"Phase {p}", ha="center", fontsize=9.5, weight="semibold", color=COLORS["accent"])
    ax.text(i + 0.5, 4.27, n, ha="center", va="center", fontsize=7.5)
for i, (p, n) in enumerate(nasa):
    ax.add_patch(FancyBboxPatch((i + 0.04, 1.35), 0.92, 0.9, boxstyle="round,pad=0.01,rounding_size=0.05",
                                fc=cols[(i + 1) % 2], ec=COLORS["accent_2"], lw=1))
    ax.text(i + 0.5, 1.97, f"Phase {p}", ha="center", fontsize=9.5, weight="semibold", color=COLORS["accent_2"])
    ax.text(i + 0.5, 1.62, n, ha="center", va="center", fontsize=7.2)
ax.text(-0.05, 4.95, "ECSS-M-ST-10C", fontsize=9, weight="semibold", color=COLORS["accent"])
ax.text(-0.05, 1.12, "NASA NPR 7120.5F", fontsize=9, weight="semibold", color=COLORS["accent_2"], va="top")
# ECSS reviews (x position inside the phase)
er = [("MDR", 1.0), ("PRR", 2.0), ("SRR", 2.45), ("PDR", 3.0), ("CDR", 4.0), ("QR", 4.45), ("AR", 4.8),
      ("ORR", 5.0), ("FRR", 5.12), ("LRR", 5.22), ("CRR", 5.38), ("ELR", 6.0), ("MCR", 7.0)]
ly = {"QR": 3.45, "AR": 3.2, "ORR": 3.45, "FRR": 3.2, "LRR": 2.98, "CRR": 3.45}
for n, x in er:
    ax.plot([x, x], [3.75, 4.0], color=COLORS["accent"], lw=1.2)
    ax.plot(x, 3.75, marker="v", color=COLORS["accent"], ms=6)
    ax.text(x, ly.get(n, 3.45), n, ha="center", fontsize=7.6, color=COLORS["accent"])
nr = [("KDP A\nMCR", 1.0), ("SRR", 1.45), ("KDP B\nSDR/MDR", 2.0), ("KDP C\nPDR", 3.0), ("CDR", 3.55),
      ("SIR\nKDP D", 4.0), ("ORR, FRR\nKDP E", 5.0), ("PLAR", 5.35), ("KDP F\nDR", 6.0), ("DRR", 6.5)]
for n, x in nr:
    ax.plot([x, x], [1.1 + 1.15, 1.35 + 1.15], color=COLORS["accent_2"], lw=0)
    ax.plot(x, 1.25, marker="^", color=COLORS["accent_2"], ms=6)
    ax.text(x, 0.72, n, ha="center", va="center", fontsize=7.0, color=COLORS["accent_2"])
# baselines band
bl = [("functional", 2.45, "SRR (ECSS) /\nSDR (NASA)"), ("allocated", 3.0, "PDR"), ("design (product)", 4.0, "CDR"),
      ("as-built", 4.8, "AR"), ("operational (as-deployed)", 5.0, "ORR")]
ax.plot([0.2, 6.9], [2.6, 2.6], color=COLORS["grey"], lw=0.8, ls=":")
for i, (n, x, r) in enumerate(bl):
    yy = 2.45 if i % 2 == 0 else 2.75
    ax.plot(x, 2.6, marker="D", color=COLORS["accent_3"], ms=5)
    ax.text(x + 0.06, yy, n, fontsize=7.0, color=COLORS["accent_3"], va="center")
ax.text(0.2, 2.68, "technical baselines", fontsize=7.6, color=COLORS["accent_3"], style="italic")
fig.savefig(OUT / "fig_d2_01_1_lifecycle.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_01_1_lifecycle.png")
