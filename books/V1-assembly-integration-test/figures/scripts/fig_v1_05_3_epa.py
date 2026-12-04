"""Fig 5.3 ESD-protected area layout for EOSAT-1 integration (schematic, no data)."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from _v1b_style import apply, save, box, arrow, INK, BLUE, ORANGE, GREEN, GREY, BAND, BAND2
apply()
fig, ax = plt.subplots(figsize=(7.2, 4.2)); ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
ax.add_patch(Rectangle((0.3, 0.3), 11.4, 6.4, fc="white", ec=INK, lw=1.2))
ax.text(0.5, 6.45, "ISO class 8 integration room, 15–25 °C, 30–65 % RH", fontsize=8, weight="bold")
ax.add_patch(Rectangle((2.6, 0.9), 8.7, 5.1, fc=BAND, ec=BLUE, lw=1.2, ls="--"))
ax.text(2.8, 5.7, "ESD-protected area (EPA): dissipative floor, signs, access list", fontsize=7.5, color=BLUE)
box(ax, 0.5, 0.9, 1.8, 2.0, "Gowning and\nwrist-strap /\nfootwear tester", fc=BAND2, fs=7)
arrow(ax, 2.3, 1.9, 2.6, 1.9)
box(ax, 3.2, 3.2, 3.6, 1.8, "", fs=7.5)
ax.text(5.0, 4.6, "Integration bench\n(dissipative mat)", ha="center", va="center", fontsize=7.5)
box(ax, 3.9, 3.4, 2.2, 0.6, "EOSAT-1 in\nhandling fixture", fc=BAND2, fs=6.5)
box(ax, 7.3, 3.2, 3.6, 1.8, "ISO 5 laminar-flow bench\n(imager aperture work,\ncover off only here)", fs=7.5)
box(ax, 3.2, 1.2, 2.4, 1.4, "EGSE rack\n(power SCOE, MCS)\nbonded to ground", fs=7)
box(ax, 6.0, 1.2, 2.2, 1.4, "Ionising\nblower", fs=7)
box(ax, 8.6, 1.2, 2.4, 1.4, "Dissipative storage\nand shielding bags", fs=7)
gy, by = 5.35, 1.0
ax.plot([3.6, 11.1], [gy, gy], color=GREEN, lw=1.2); ax.plot([3.6, 11.1], [by, by], color=GREEN, lw=1.2)
ax.plot([11.1, 11.1], [by, gy], color=GREEN, lw=1.2)
for x in (5.0, 9.1):
    ax.plot([x, x], [5.0, gy], color=GREEN, lw=1.0)
for x in (4.4, 7.1, 9.8):
    ax.plot([x, x], [by, 1.2], color=GREEN, lw=1.0)
ax.add_patch(Circle((11.1, gy), 0.16, fc=GREEN, ec=INK, zorder=3))
ax.text(11.4, 3.2, "Common ground point,\nbonded to building earth", fontsize=6.5, rotation=90, va="center", ha="center", color=GREEN)
ax.text(6.0, 0.55, "Personnel: wrist strap or heel straps tested at entry; no ordinary plastics, paper or synthetic clothing inside the EPA",
        fontsize=7, ha="center")
save(fig, "fig_v1_05_3_epa")
