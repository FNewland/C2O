#!/usr/bin/env python3
"""Figure 14.2: verification chain for an on-board parameter-table or OBCP upload, from the
engineering change to the activation on board (this book's design, Chapter 14)."""
from _d4style import plt, COLORS, save
from matplotlib.patches import FancyBboxPatch

steps = [("1 Change request", "ECR with reason,\nowner, category"),
         ("2 Single source", "edit the named value\n(threshold_ref pattern)"),
         ("3 Consistency check", "script: copies equal\nthe source; ranges"),
         ("4 Peer review", "second engineer\nsigns the diff"),
         ("5 Rehearsal", "load and run on the\nsimulator / flatsat"),
         ("6 Upload", "load with CRC; not\nyet active"),
         ("7 Read-back", "dump memory, compare\nwith the ground image"),
         ("8 Activate", "two-person command;\nwatch the first cycle")]
fig, ax = plt.subplots(figsize=(8.6, 4.4))
w, h, gx = 1.9, 1.05, 0.35
for k, (t, d) in enumerate(steps):
    row, col = divmod(k, 4)
    x = col * (w + gx); y = 1.9 - row * 1.7
    gnd = k < 5
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=COLORS["band"] if gnd else COLORS["band_2"],
                                ec=COLORS["accent"] if gnd else COLORS["accent_2"], lw=1.0))
    ax.text(x + w / 2, y + h - 0.22, t, ha="center", va="center", fontsize=8.5, weight="bold")
    ax.text(x + w / 2, y + 0.38, d, ha="center", va="center", fontsize=7.5)
    if col < 3 and k < len(steps) - 1:
        ax.annotate("", xy=(x + w + gx, y + h / 2), xytext=(x + w, y + h / 2), arrowprops=dict(arrowstyle="->", lw=0.9))
# wrap arrow from step 4 to step 5
x3 = 3 * (w + gx) + w / 2
ax.annotate("", xy=(w / 2, 1.9 - 1.7 + h), xytext=(x3, 1.9), arrowprops=dict(arrowstyle="->", lw=0.9, connectionstyle="arc3,rad=0.0"))
ax.text(4.5, 3.15, "on the ground: catches a wrong value (steps 1-5)", ha="center", fontsize=8.5, color=COLORS["accent"])
ax.text(4.5, -0.05, "ground to space: catches a corrupted or mis-loaded value (steps 6-8)", ha="center", fontsize=8.5, color=COLORS["accent_2"])
ax.set_xlim(-0.1, 4 * (w + gx)); ax.set_ylim(-0.25, 3.35); ax.axis("off")
save(fig, "fig_d4_14_2_upload_chain")
