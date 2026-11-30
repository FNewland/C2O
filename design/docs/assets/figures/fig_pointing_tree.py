"""Pointing-error budget tree — root-sum-square waterfall (millidegrees)."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, save

apply_style()
fig, ax = plt.subplots(figsize=(4.4, 5.0))

# (label, 1σ contribution in millidegrees, group)
rows = [
    ("Star tracker NEA",                   5.0, "knowledge"),
    ("Gyro bias residual",                12.0, "knowledge"),
    ("Time-tag uncertainty",               3.0, "knowledge"),
    ("RW micro-vibration",                20.0, "control"),
    ("Gravity-gradient torque",            8.0, "control"),
    ("Drag torque",                        5.0, "control"),
    ("Thruster minimum impulse",          10.0, "control"),
    ("Mounting alignment",                30.0, "alignment"),
    ("Thermal distortion",                22.0, "alignment"),
    ("Structural flexure",                12.0, "alignment"),
]
groups = ["knowledge", "control", "alignment"]
group_color = {"knowledge": COLORS["accent"], "control": COLORS["accent_3"],
               "alignment": COLORS["accent_2"]}

group_rss = {g: float(np.sqrt(sum(v**2 for _, v, gg in rows if gg == g))) for g in groups}
total_rss = float(np.sqrt(sum(v**2 for v in group_rss.values())))
required = 60.0   # m°, allocation

y_pos = list(range(len(rows), 0, -1))
values = [r[1] for r in rows]
ax.barh(y_pos, values, color=[group_color[r[2]] for r in rows], alpha=0.9, height=0.7)
for y, v in zip(y_pos, values):
    ax.text(v + 0.8, y, f"{v:.0f}", va="center", fontsize=9, color=COLORS["ink"])

ax.set_yticks(y_pos)
ax.set_yticklabels([r[0] for r in rows], fontsize=9)
ax.set_xlabel("Contribution (1σ, millidegrees)", fontsize=9.5)
ax.set_title(f"Pointing error budget (m°)\ntotal RSS = {total_rss:.1f} m°  ·  allocation ≤ {required:.0f} m°", fontsize=10)
ax.axvline(required, color=COLORS["accent_4"], ls="--", lw=1.4)
ax.text(required - 1, len(rows) + 0.45, f"Allocation {required:.0f} m°", ha="right",
        color=COLORS["accent_4"], fontsize=9, fontweight="bold", va="center", clip_on=True,
        bbox=dict(fc="white", ec="none", pad=0.5))
ax.axvline(total_rss, color=COLORS["ink"], ls=":", lw=1.2)
ax.text(total_rss - 1, 0.35, f"Total RSS {total_rss:.1f} m°", ha="right",
        color=COLORS["ink"], fontsize=9, fontweight="bold", va="center", clip_on=True)

# group RSS values in a legend below the axis (keeps the plot narrow)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=group_color[g], alpha=0.9,
                         label=f"{g.title()} group: RSS = {group_rss[g]:.1f} m°") for g in groups],
          loc="upper left", bbox_to_anchor=(-0.02, -0.16), fontsize=9, ncol=1,
          handlelength=1.2, borderaxespad=0)

ax.set_xlim(0, 64)
ax.set_xticks([0, 10, 20, 30, 40, 50, 60])
ax.set_ylim(0, len(rows) + 0.9)
ax.grid(axis="y", visible=False)
ax.grid(axis="x", visible=False)
save(fig, Path(__file__).stem, pad=0.05)
