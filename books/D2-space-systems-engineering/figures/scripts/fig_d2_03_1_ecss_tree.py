#!/usr/bin/env python3
"""Figure 3.1: the ECSS standards EOSAT-1 invokes, by branch (ECSS Trees, March 2025),
coloured by the applicability status of the Chapter 3 matrix (analysis/ch03_tailoring.py)."""
import pathlib, sys
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src")); sys.path.insert(0, str(VOL / "analysis"))
from c2o_core.plotting import apply_style, COLORS
import ch03_tailoring as t3
import matplotlib.pyplot as plt
apply_style()
br = {"M": "Management (M)", "E": "Engineering (E)", "Q": "Product assurance (Q)", "U": "Sustainability (U)", "X": "Launch interface"}
fc = {"A": COLORS["accent"], "M": COLORS["accent_6"], "N": COLORS["white"]}
tc = {"A": "white", "M": "white", "N": COLORS["ink"]}
order = ["M", "E", "Q", "U", "X"]
xs = {"M": 0, "E": 1.1, "Q": 3.1, "U": 4.15, "X": 4.15}
fig, ax = plt.subplots(figsize=(12.5, 7.2))
ax.axis("off")
ax.text(2.5, 1.0, "EOSAT-1 applicable standards (S-ST-00 system description and glossary at the top of the tree)",
        ha="center", fontsize=10, weight="bold")
rows = {b: [m for m in t3.MATRIX if m[0] == b] for b in order}
for b in order:
    x0 = xs[b]
    if b == "E":
        split = [rows[b][:9], rows[b][9:]]
    else:
        split = [rows[b]]
    ytop = 0.88 if b != "X" else 0.88 - 0.075 * (len(rows["U"]) + 2)
    ax.text(x0 + (0.5 if b == "E" else 0), ytop, br[b], fontsize=9.5, weight="bold", color=COLORS["accent"])
    for k, col in enumerate(split):
        for j, (_, sid, title, st, _) in enumerate(col):
            y = ytop - 0.075 * (j + 1)
            x = x0 + 1.0 * k
            ax.text(x, y, f"{sid.replace('ECSS-', '')}\n{(title if len(title) <= 30 else title[:29] + '.')}", fontsize=6.6, va="center",
                    color=tc[st], bbox=dict(boxstyle="round,pad=0.3", fc=fc[st], ec=COLORS["accent"], lw=0.6))
for k, (s, lab) in enumerate((("A", "applicable"), ("M", "applicable with modification"), ("N", "not applicable"))):
    ax.text(0.0 + 1.1 * k, -0.05, f"  {lab}  ", fontsize=8, color=tc[s],
            bbox=dict(boxstyle="round,pad=0.3", fc=fc[s], ec=COLORS["accent"], lw=0.6))
ax.set_xlim(-0.05, 5.15); ax.set_ylim(-0.1, 1.05)
fig.savefig(VOL / "figures/out/fig_d2_03_1_ecss_tree.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_03_1_ecss_tree.png")
