#!/usr/bin/env python3
"""Figure 1.3: relative cost to fix a requirements error by the phase in which it is found
(ranges from Stecklein et al. 2004, NTRS 20100036670; requirements phase = 1), with the
EOSAT-1 disposal-change example of worked example 1B (base 3 person-weeks, an assumption)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
apply_style()
VOL = pathlib.Path(__file__).resolve().parents[2]
ph = ["Requirements", "Design", "Build", "Integration\nand test", "Operations"]
lo = [1, 3, 7, 21, 29]; hi = [1, 8, 16, 78, 1500]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for i, (a, b) in enumerate(zip(lo, hi)):
    if a == b:
        ax.plot(i, a, marker="s", ms=9, color=COLORS["accent"], alpha=0.75)
    else:
        ax.plot([i, i], [a, b], color=COLORS["accent"], lw=10, solid_capstyle="butt", alpha=0.75)
    dx, ha = (-0.14, "right") if i == 4 else (0.14, "left")
    ax.text(i + dx, b, f"{b if b < 1500 else '>1500'}", va="center", ha=ha, fontsize=8)
    if a != b:
        ax.text(i + dx, a, f"{a}", va="center", ha=ha, fontsize=8)
ax.set_yscale("log"); ax.set_ylim(0.6, 3000); ax.set_xlim(-0.5, 4.5)
ax.set_xticks(range(5)); ax.set_xticklabels(ph)
ax.set_ylabel("Relative cost to fix (requirements phase = 1)")
ax2 = ax.twinx(); ax2.set_yscale("log"); ax2.set_ylim(0.6 * 3, 3000 * 3)
ax2.set_ylabel("EOSAT-1 disposal change, person-weeks\n(base 3 person-weeks, assumed)")
ax2.spines["right"].set_visible(True); ax2.grid(False)
ax.grid(axis="x", visible=False)
fig.savefig(VOL / "figures/out/fig_d2_01_3_error_cost.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_01_3_error_cost.png")
