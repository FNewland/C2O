"""Mass budget pie + compound margin envelope by phase (Table 8.4: ESA maturity margins, ESA/GSFC system margins)."""
from pathlib import Path

import matplotlib.pyplot as plt
from oer_style import apply_style, SERIES, COLORS, save

apply_style()

labels = ["Payload", "Structure", "Power (SA + battery)", "AOCS",
          "Comms", "OBC / harness", "Propulsion", "Thermal"]
values = [2.4, 1.8, 1.6, 1.0, 0.6, 0.5, 0.4, 0.2]
total = sum(values)

fig, axes = plt.subplots(2, 1, figsize=(5.3, 6.4),
                         gridspec_kw={"height_ratios": [1.0, 1.15]})

ax = axes[0]
colors = SERIES + [COLORS["grey_light"]]
wedges, _, atxts = ax.pie(
    values, colors=colors[:len(values)],
    autopct=lambda p: f"{p:.0f} %" if p >= 5.5 else "",
    startangle=90, counterclock=False,
    wedgeprops=dict(edgecolor="white", linewidth=1.2),
    textprops=dict(fontsize=9), pctdistance=0.70, radius=1.0,
)
for t in atxts:
    t.set_color("white")
    t.set_fontweight("bold")
ax.legend(wedges, [f"{l} — {v:.1f} kg" for l, v in zip(labels, values)],
          loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8.5, handlelength=1.2,
          ncol=1)
ax.set_anchor("W")
ax.set_title(f"Dry-mass distribution — {total:.1f} kg CBE", fontsize=11, loc="left")

# Compound margin = (1 + equipment maturity) × (1 + system margin) − 1   (Table 8.4)
ax = axes[1]
phases = ["Phase A", "Phase B", "Phase C", "Phase D"]
equip = [0.20, 0.10, 0.05, 0.00]      # new design → OTS modified → OTS unmodified → measured
system = [0.20, 0.10, 0.05, 0.00]   # ESA SRE-PA/2011.097 (A); GSFC-STD-1000I Table 1.06-1 (B-D)
compound = [(1 + e) * (1 + s) - 1 for e, s in zip(equip, system)]
ticklabels = [f"{p}\n{e*100:.0f}%×{s*100:.0f}%" for p, e, s in zip(phases, equip, system)]

ax.bar(phases, [total] * 4, color=COLORS["accent"], label="Dry mass (CBE)")
ax.bar(phases, [total * m for m in compound], bottom=[total] * 4,
       color=COLORS["accent_2"], label="Margin: equipment + system (compound)")
for x, m in enumerate(compound):
    ax.text(x, total * (1 + m) + 0.12, f"+{m*100 + 1e-6:.0f} %", ha="center",
            fontsize=9.5, fontweight="bold", color=COLORS["ink"])

ax.set_xticks(range(4))
ax.set_xticklabels(ticklabels, fontsize=8.5)
ax.text(0.5, -0.17, "(equipment maturity × system margin, Table 8.4)", transform=ax.transAxes,
        ha="center", va="top", fontsize=8.5, color=COLORS["grey"], style="italic")
ax.set_ylim(0, total * 1.95)
ax.set_ylabel("Mass (kg)")
ax.set_title("Margin envelope by phase", fontsize=11)
ax.legend(loc="upper left", fontsize=8.5, ncol=1, frameon=True, framealpha=1,
          facecolor="white", edgecolor="none")
ax.grid(axis="x", visible=False)

fig.subplots_adjust(hspace=0.22, left=0.12, right=0.98, bottom=0.1, top=0.95)
save(fig, Path(__file__).stem)
