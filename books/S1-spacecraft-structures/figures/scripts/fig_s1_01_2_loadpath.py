"""Fig 1.2 -- load paths of the imager to the dispenser, axial and lateral (numbers from ch01 script)."""
from matplotlib.patches import FancyBboxPatch
from _style import C, analysis, plt, save

w = analysis("ch01_mass_breakdown")["WE1_1"]
fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.4))
paths = {
    "Axial, 10 g along +Z": [
        ("Imager 1.10 kg", f"{w['F_axial_limit_N']:.1f} N"),
        ("Bracket, 4 x M3 bolts", f"{w['per_bolt_axial_limit_N']:.1f} N per bolt (tension/compression)"),
        ("-Z deck", "plate bending to its edge fasteners"),
        ("Frame side members", "shear into the four rails"),
        ("Rail ends (4 x 6.5 x 6.5 mm)", f"whole spacecraft {w['sc_axial_limit_N']:.0f} N, {w['per_rail_end_axial_N']:.0f} N per end"),
        ("Dispenser door / pusher plate", "bearing at the rail ends"),
    ],
    "Lateral, 17 g in X-Y": [
        ("Imager 1.10 kg", f"{w['F_lateral_limit_N']:.1f} N"),
        ("Bracket, 4 x M3 bolts", f"{w['per_bolt_lateral_limit_N']:.1f} N per bolt (shear) + overturning"),
        ("-Z deck", "in-plane shear to the frame"),
        ("Frame and rails", "rails bend between supports"),
        ("Rail faces", f"whole spacecraft {w['sc_lateral_limit_N']:.0f} N"),
        ("Dispenser guide rails and clamps", "bearing on the hard-anodised faces"),
    ],
}
for ax, (title, steps) in zip(axs, paths.items()):
    ax.set_xlim(0, 1); ax.set_ylim(0, len(steps)); ax.axis("off"); ax.set_title(title, loc="left")
    for i, (box, note) in enumerate(steps):
        y = len(steps) - i - 0.8
        col = C[0] if i == 0 else (C[1] if i == len(steps) - 1 else "#6c7a89")
        ax.add_patch(FancyBboxPatch((0.03, y), 0.94, 0.55, boxstyle="round,pad=0.01", fc="white", ec=col, lw=1.2))
        ax.text(0.06, y + 0.36, box, fontsize=8.5, weight="bold", color=col, va="center")
        ax.text(0.06, y + 0.14, note, fontsize=7.5, color="#333333", va="center")
        if i < len(steps) - 1:
            ax.annotate("", xy=(0.5, y - 0.2), xytext=(0.5, y), arrowprops=dict(arrowstyle="-|>", color="#444444", lw=0.9))
fig.tight_layout()
save(fig, "fig_s1_01_2_loadpath")
