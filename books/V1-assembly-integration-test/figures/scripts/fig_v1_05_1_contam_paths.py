"""Fig 5.1 Contamination sources and transport paths to the EOSAT-1 imager (schematic, no data)."""
import matplotlib.pyplot as plt
from _v1b_style import apply, save, box, arrow, INK, BLUE, ORANGE, GREEN, GREY, BAND, BAND2, PURPLE
apply()
fig, ax = plt.subplots(figsize=(7.2, 4.0)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
srcs = [(0.2, 4.7, "Cleanroom air\n(particles, ISO 8)"), (0.2, 3.5, "People and garments\n(skin, fibres)"),
        (0.2, 2.3, "Spacecraft materials\n(adhesives, harness,\npotting: TML/CVCM)"), (0.2, 1.0, "Test chambers and GSE\n(backstreaming, residues)")]
for x, y, t in srcs:
    box(ax, x, y, 2.6, 0.95, t, fc=BAND2, fs=7.5)
paths = [(4.0, 4.7, "Fallout and\nimpingement"), (4.0, 3.5, "Contact transfer\n(handling)"),
         (4.0, 2.3, "Outgassing,\nline-of-sight and\nreflected flux"), (4.0, 1.0, "Redeposition in\nTVAC and bake")]
for x, y, t in paths:
    box(ax, x, y, 2.2, 0.95, t, fc="white", fs=7.5)
for (x, y, _), (px, py, _) in zip(srcs, paths):
    arrow(ax, x + 2.6, y + 0.47, px, py + 0.47, color=GREY)
box(ax, 7.1, 2.0, 2.85, 2.6, "", fc=BAND)
ax.text(8.55, 4.35, "Imager", ha="center", fontsize=8.5, weight="bold", color=BLUE)
box(ax, 7.25, 3.25, 2.55, 0.75, "Aperture and optics\n(particles scatter)", fs=7)
box(ax, 7.25, 2.15, 2.55, 0.95, "FPA window at −15 °C\n(cold trap: molecular\nfilm absorbs at 443 nm)", fs=7, ec=ORANGE, lw=1.4)
for px, py, _ in paths[:2]:
    arrow(ax, px + 2.2, py + 0.47, 7.25, 3.62, color=INK)
for px, py, _ in paths[2:]:
    arrow(ax, px + 2.2, py + 0.47, 7.25, 2.62, color=ORANGE)
ax.text(8.55, 1.55, "Controls: cover on, ISO 5 bench,\nmaterial screening, bake-out,\nwitness samples, on-orbit\ndecontamination heater (+50 °C)",
        ha="center", va="top", fontsize=7, color=GREEN)
save(fig, "fig_v1_05_1_contam_paths")
