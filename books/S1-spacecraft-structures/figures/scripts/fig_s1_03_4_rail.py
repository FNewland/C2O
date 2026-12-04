"""Fig 3.4 -- rail cross-section with hard anodise and the contact zones (schematic; anodise thickness exaggerated)."""
from matplotlib.patches import Rectangle
from _style import C, plt, save

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw={"width_ratios": [1, 1.1]})
w = 8.5; t_an = 0.35   # drawn thickness (true layer is tens of micrometres)
a1.add_patch(Rectangle((0, 0), w, w, fc="#c9d3dd", ec="#333333"))
for (x, y, ww, hh) in ((-t_an, 0, t_an, w), (0, w, w, t_an), (w, 0, t_an, w), (0, -t_an, w, t_an)):
    a1.add_patch(Rectangle((x, y), ww, hh, fc=C[1], ec="none", alpha=0.8))
a1.add_patch(Rectangle((-1.5, -1.5), 1.2, w + 3, fc="#888888", ec="none", alpha=0.6))
a1.add_patch(Rectangle((-1.5, -1.5), w + 3, 1.2, fc="#888888", ec="none", alpha=0.6))
a1.text(w / 2, w / 2, "7075-T7351\nrail\n8.5 x 8.5 mm", ha="center", va="center", fontsize=8)
a1.text(-1.4, w + 1.0, "dispenser guide rail\n(two contact faces)", fontsize=7.5)
a1.text(w + 0.6, w + 0.6, "hard anodise\n(Type III, CDS 2.2.13)", fontsize=7.5, color=C[1])
a1.set_xlim(-2.5, 14); a1.set_ylim(-2.5, 12); a1.set_aspect("equal"); a1.axis("off")
a1.set_title("Rail section", loc="left", fontsize=9)
a2.add_patch(Rectangle((0, 0), 6.5, 6.5, fc="#c9d3dd", ec="#333333"))
a2.add_patch(Rectangle((0, 0), 6.5, 6.5, fill=False, ec=C[1], lw=2.5))
a2.text(3.25, 3.25, "rail end\n6.5 x 6.5 mm\nminimum\ncontact", ha="center", va="center", fontsize=8)
a2.annotate("bears on the door or\nthe adjacent CubeSat", (6.5, 5), (8, 7.5), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6))
a2.set_xlim(-1, 14); a2.set_ylim(-1, 10); a2.set_aspect("equal"); a2.axis("off")
a2.set_title("Rail end (axial contact)", loc="left", fontsize=9)
save(fig, "fig_s1_03_4_rail")
