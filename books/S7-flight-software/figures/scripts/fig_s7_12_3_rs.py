#!/usr/bin/env python3
"""Figure 12.3: systematic RS(255,223) encoder as a 32-stage shift register of GF(2^8) symbols
with constant multipliers g_0..g_31 (redrawn from the generator definition of CCSDS 131.0-B-5
§4.3.4; tap count and palindromic sharing from analysis/ch12_reference_check.json)."""
import json
from _s7fig import plt, box, arrow, COLORS, save, ANALYSIS
d = json.loads((ANALYSIS / "ch12_reference_check.json").read_text())
fig, ax = plt.subplots(figsize=(11, 4.2)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.2); ax.axis("off")
xs = [1.2, 2.6, 4.0, 7.6, 9.0]
labels = ["p0", "p1", "p2", "p30", "p31"]
taps = ["g0", "g1", "g2", "g30", "g31"]
for x, l, t in zip(xs, labels, taps):
    box(ax, x, 1.0, 0.8, 0.6, l, fs=8.5)
    ax.add_patch(plt.Circle((x + 0.4, 2.55), 0.22, fc="white", ec=COLORS["accent_2"]))
    ax.text(x + 0.4, 2.55, t, ha="center", va="center", fontsize=7.5)
    arrow(ax, (x + 0.4, 3.3), (x + 0.4, 2.77))
    arrow(ax, (x + 0.4, 2.33), (x + 0.4, 1.6))
ax.plot([1.6, 10.3], [3.3, 3.3], color=COLORS["accent_2"], lw=1.4)
ax.text(5.8, 1.25, ". . .", fontsize=14, ha="center")
for a, b in ((2.0, 2.6), (3.4, 4.0), (8.4, 9.0)):
    arrow(ax, (a, 1.3), (b, 1.3))
    ax.add_patch(plt.Circle((b - 0.12, 1.3), 0.08, fc="white", ec=COLORS["ink"]))
ax.plot([9.8, 10.3], [1.3, 1.3], color=COLORS["ink"])
ax.add_patch(plt.Circle((10.3, 3.3), 0.15, fc="white", ec=COLORS["ink"])); ax.text(10.3, 3.3, "+", ha="center", va="center")
ax.plot([10.3, 10.3], [1.3, 3.15], color=COLORS["ink"])
ax.text(10.4, 3.7, "message symbol in\n(223 per codeword)", fontsize=7.8)
ax.text(10.35, 2.2, "feedback", fontsize=7.5, color=COLORS["accent_2"], rotation=90)
ax.text(0.1, 0.25, f"g(x) has degree {d['rs_g_degree']['value']} and is palindromic (g_i = g_32-i): "
        f"{d['rs_distinct_nonunit_taps']['value']} distinct constant multipliers serve all 31 non-unit taps. "
        "After 223 symbols the register holds the 32 parity symbols.", fontsize=7.8, color=COLORS["grey"])
save(fig, "fig_s7_12_3_rs")
