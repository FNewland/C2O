"""Published annual total ionising dose for LEO orbits (Ch 7 §7.6.1 table).

Every point is a published value; nothing is fitted or extrapolated.
  * NASA/TM-20220011775 (Table 1 and Table 3): SPENVIS, AP-8/AE-8 trapped
    particles + solar protons + GCR, SHIELDOSE-2, 1-year mission.
    500 km x 51 deg: 6.735 krad(Si) behind 1 mm Al; 0.430 krad behind 5 mm Al.
    500 km x 89 deg: 0.333 krad behind 5 mm Al.
  * NASA/TM-20250006822 (Figure 10 and text): IRENE (AE9/AP9) at 95 %
    confidence, solar maximum, FASTRAD solid aluminium sphere, 2.54 mm Al.
    550 km x 6 deg: 2.47 krad(Si)/yr; 800 km x 98 deg: 5.57 krad(Si)/yr.
  * Sinclair & Dyer, SSC13-IV-3 (2013), Table 3: SPENVIS AP-8 (solar min) /
    AE-8 (solar max), ESP 80 %, SHIELDOSE-2, 800 km dawn-dusk SSO, 5 years:
    9.34 krad from the 53 % of the sphere behind 2.5 mm Al -> 17.6 krad per
    5 years behind 2.5 mm -> 3.5 krad(Si)/yr.
Both US-government reports are public-domain works; the 2013 values are cited
facts. The arrangement is the book's own.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, save

apply_style()

C1, C25, C5 = COLORS["accent_2"], COLORS["accent"], COLORS["accent_3"]
# (altitude plotted, dose, colour, marker, label, label offset (pts), ha)
pts = [
    (500, 6.735, C1, "o", "500 km × 51°", (8, 0), "left"),
    (500, 0.430, C5, "o", "500 km × 51°", (8, 0), "left"),
    (500, 0.333, C5, "o", "500 km × 89°", (8, -11), "left"),
    (550, 2.47, C25, "s", "550 km × 6°", (8, -2), "left"),
    (800, 5.57, C25, "s", "800 km × 98°", (-8, 0), "right"),
    (800, 3.5, C25, "o", "800 km SSO", (-8, 0), "right"),
]

fig, ax = plt.subplots(figsize=(5.8, 4.4))
# shielding effect at 500 km x 51 deg (same model, two depths)
ax.plot([500, 500], [0.430, 6.735], color=COLORS["grey"], ls=":", lw=1.2, zorder=1)
ax.text(508, 1.0, "same orbit:\n1 mm → 5 mm Al\ncuts dose ≈ 16×", fontsize=9,
        color=COLORS["grey"], ha="left", va="center", style="italic")
for h, d, c, m, lab, off, ha in pts:
    ax.plot(h, d, marker=m, ms=8, color=c, mec="white", mew=0.8, ls="none", zorder=3)
    ax.annotate(lab, (h, d), xytext=off, textcoords="offset points", fontsize=9,
                ha=ha, va="center", color=COLORS["ink"])

# legend: colour = shielding, marker = environment model
for c, lab in [(C1, "1 mm Al"), (C25, "2.5 mm Al"), (C5, "5 mm Al")]:
    ax.plot([], [], ls="none", marker="D", ms=7, color=c, label=lab)
ax.plot([], [], ls="none", marker="o", ms=7, color=COLORS["grey"], label="AP-8/AE-8 (SPENVIS)")
ax.plot([], [], ls="none", marker="s", ms=7, color=COLORS["grey"], label="AP9/AE9, 95 % (IRENE)")
ax.legend(loc="lower right", fontsize=9, frameon=True, facecolor="white", edgecolor="none",
          framealpha=0.95, ncol=1)

ax.set_yscale("log")
ax.set_xlim(380, 920)
ax.set_ylim(0.1, 30)
ax.set_xticks([400, 500, 600, 700, 800, 900])
ax.set_yticks([0.1, 1, 10])
ax.set_yticklabels(["0.1", "1", "10"])
ax.set_xlabel("Orbit altitude (km)")
ax.set_ylabel("Total ionising dose (krad(Si) / year)")
ax.grid(True, which="both")
ax.set_title("Published annual dose in LEO\nby orbit, shielding and model", pad=8, fontsize=11)
save(fig, Path(__file__).stem)
