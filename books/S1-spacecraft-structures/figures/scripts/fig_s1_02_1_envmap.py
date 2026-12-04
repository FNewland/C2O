"""Fig 2.1 -- frequency bands of the launch environments (schematic, bands from RPUG/GEVS/CDS numbers in Ch. 2)."""
from _style import C, plt, save

fig, ax = plt.subplots(figsize=(7.2, 3.0))
bands = [("Quasi-static (steady + low-frequency transients)", 0.1, 5, C[0], "10 g axial / 17 g lateral (limit)"),
         ("Sine (low-frequency transients)", 5, 100, C[1], "1.4 g axial / 1.5 g lateral, 5-100 Hz"),
         ("Random vibration (mechanically transmitted)", 20, 2000, C[2], "5.57 g rms MPE, 20-2000 Hz"),
         ("Acoustic (fairing noise)", 20, 10000, C[4], "covered by random test for a dispensed CubeSat"),
         ("Shock (separation and release events)", 100, 10000, C[7], "SRS to 1000 g, Q = 10")]
for i, (n, a, b, col, note) in enumerate(bands):
    y = len(bands) - i
    ax.barh(y, b - a, left=a, height=0.55, color=col, alpha=0.85)
    ax.text(a * 1.05, y + 0.42, n, fontsize=7.5, va="bottom")
    ax.text(b * 1.15, y, note, fontsize=7, va="center", color="#333333")
ax.set_xscale("log"); ax.set_xlim(0.1, 3e5); ax.set_ylim(0.4, len(bands) + 0.9)
ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xlabel("Frequency (Hz)")
ax.set_xticks([0.1, 1, 10, 100, 1000, 10000]); ax.set_xticklabels(["0.1", "1", "10", "100", "1 000", "10 000"])
save(fig, "fig_s1_02_1_envmap")
