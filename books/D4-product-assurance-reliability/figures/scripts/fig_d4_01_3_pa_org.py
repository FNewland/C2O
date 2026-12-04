#!/usr/bin/env python3
"""Figure 1.3: PA organisation for a 10-person CubeSat team (EOSAT-1), with the independence
line and the separation of roles held by one person."""
from d4_fig_common_ch01_04 import COLORS, save
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(9.6, 6.0))
ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 7.2)


def box(x, y, t, c, tc="white", fs=8.2):
    ax.text(x, y, t, ha="center", va="center", fontsize=fs, color=tc,
            bbox=dict(boxstyle="round,pad=0.45", fc=c, ec=c))


box(5, 6.6, "Department head / faculty sponsor\n(higher management)", COLORS["grey"])
box(5, 5.25, "Project manager (1)\nschedule, cost, decisions", COLORS["accent"])
box(2.1, 3.6, "System engineer (1)\nbaseline, budgets, verification", COLORS["accent_6"])
box(7.9, 3.6, "PA manager (1, part time)\nPA plan, NCR board chair,\nsafety, dependability, parts", COLORS["accent_2"])
leads = ["EPS", "AOCS", "OBDH/\nFSW", "TT&C", "Payload", "Structure,\nthermal,\npropulsion", "AIT lead"]
for i, t in enumerate(leads):
    box(0.75 + i * 1.42, 1.35, t, COLORS["band"], tc=COLORS["ink"], fs=7.6)
ar = dict(arrowstyle="-", color=COLORS["ink"], lw=1.1)
ax.annotate("", (5, 5.7), (5, 6.25), arrowprops=ar)
ax.annotate("", (2.1, 4.05), (5, 4.85), arrowprops=ar)
ax.annotate("", (7.9, 4.2), (5, 4.85), arrowprops=ar)
for i in range(7):
    ax.annotate("", (0.75 + i * 1.42, 1.85), (2.1, 3.1), arrowprops=dict(arrowstyle="-", color=COLORS["grey"], lw=0.6))
ax.plot([9.55, 9.55, 6.75], [4.2, 6.6, 6.6], color=COLORS["accent_2"], lw=1.4, ls="--")
ax.annotate("", (6.65, 6.6), (7.0, 6.6), arrowprops=dict(arrowstyle="->", color=COLORS["accent_2"], lw=1.4))
ax.text(9.62, 5.4, "direct access to\nhigher management\n(ECSS-Q-ST-10C\nRev.1 5.1.1.1b)", fontsize=7,
        color=COLORS["accent_2"], va="center")
ax.plot([7.9, 7.9], [3.0, 2.0], color=COLORS["accent_2"], lw=1.0, ls=":")
ax.text(8.0, 2.55, "independent inspection\nof work done by others", fontsize=6.8, color=COLORS["accent_2"])
ax.text(5, 0.25, "Ten people: project manager, system engineer, PA manager and seven leads.\n"
        "The AIT lead does not inspect AIT work; the PA manager signs the inspection points.",
        ha="center", fontsize=7.2, color=COLORS["ink"])
save(fig, "fig_d4_01_3_pa_org")
