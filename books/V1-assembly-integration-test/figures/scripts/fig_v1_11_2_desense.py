#!/usr/bin/env python3
"""Fig. 11.1 -- RF self-compatibility (receiver desensitisation) test set-up, after GEVS App. B 2.5 (schematic)."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "accent_4": "#6a1b9a", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}

OUT = HERE.parent / "out" / "fig_v1_11_2_desense.png"
fig, ax = plt.subplots(figsize=(8.2, 4.2)); ax.axis("off"); ax.grid(False)
ax.set_xlim(0, 17); ax.set_ylim(0, 8.5)
def box(x, y, w, h, t, fc="white", ec=None, fs=8):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec or COLORS["ink"], lw=1.2))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def arrow(a, b, txt=None, off=(0, 0.25)):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, color=COLORS["ink"], lw=1.1))
    if txt: ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], txt, ha="center", fontsize=7.5)
ax.add_patch(Rectangle((0.3, 0.6), 9.4, 7.4, fc="none", ec=COLORS["grey"], ls="--"))
ax.text(0.5, 7.6, "shielded room / anechoic chamber", fontsize=8, color=COLORS["grey"])
box(1.0, 2.0, 5.0, 4.2, "", fc=COLORS["band"], ec=COLORS["accent"])
ax.text(3.5, 5.8, "EOSAT-1 PFM (flight configuration)", ha="center", fontsize=8, color=COLORS["accent"])
box(1.4, 4.2, 1.9, 0.9, "OBC, AOCS,\npayload, cooler", fs=7)
box(3.7, 4.2, 1.9, 0.9, "S-band\nreceiver", fs=7)
box(3.7, 2.4, 1.9, 0.9, "nadir patch\n(Rx antenna)", fs=7)
ax.text(2.35, 3.0, "cycled through\n'most emissive\nmodes'", ha="center", fontsize=7)
arrow((4.65, 3.3), (4.65, 4.2), None)
ax.plot([4.65, 4.65], [3.3, 3.75], color=COLORS["accent_2"], lw=2.5)
ax.text(6.2, 2.4, "antenna port broken out\n(test connector)", fontsize=7, color=COLORS["accent_2"])
box(10.6, 3.2, 2.1, 1.2, "LNA\nNF ≈ 1 dB", fs=8)
box(13.6, 3.2, 3.0, 1.2, "spectrum analyser\nRBW 10 Hz–4 kHz,\n2025.0 MHz ± TC band", fs=7.5)
arrow((5.6, 3.6), (10.6, 3.8), "low-loss cable through the wall", off=(0, 0.3))
arrow((12.7, 3.8), (13.6, 3.8))
box(10.6, 5.6, 6.0, 1.3, "MCS / EGSE over umbilical (fibre or filtered):\ncommands the mode sequence, logs time tags", fs=7.5)
ax.plot([6.0, 10.6], [5.0, 6.2], color=COLORS["grey"], lw=1.0, ls=":")
box(10.6, 1.0, 6.0, 1.3, "reference run: port terminated in 50 Ω,\nsame chain, same RBW (floor baseline)", fs=7.5)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
