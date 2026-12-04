"""Fig 2.2 -- sine MPE acceleration and the shaker displacement limit (WE 2.3; stroke 25 mm p-p is an ASSUMPTION)."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch02_environments")["WE2_3"]
G0 = 9.80665; d = 0.0125
f = np.geomspace(2, 100, 400)
a_lim = d * (2 * np.pi * f) ** 2 / G0
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.loglog(f, a_lim, color=C[6], lw=1.4, label="Acceleration reachable with 12.5 mm peak displacement")
ax.hlines(1.4, 5, 100, color=C[0], lw=2, label="Sine MPE, axial 1.4 g (5-100 Hz)")
ax.hlines(1.5, 5, 100, color=C[1], lw=2, ls="--", label="Sine MPE, lateral 1.5 g")
fc = r["axial_1.4g"]["fc_Hz"]
ax.plot(fc, 1.4, "o", color=C[0]); ax.annotate(f"crossover {fc:.2f} Hz", (fc, 1.4), (8, 0.35), fontsize=8,
                                               arrowprops=dict(arrowstyle="-", color="#555555", lw=0.6))
ax.fill_between(f[f < fc], 0.05, 10, color="#f2dcdb", alpha=0.6, lw=0)
ax.text(2.2, 4.5, "Below crossover the\nstroke limits the test", fontsize=7.5)
ax.set_xlim(2, 100); ax.set_ylim(0.05, 10)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Peak acceleration (g)")
ax.legend(fontsize=7, loc="lower right")
ax.grid(True, which="major", color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_02_2_sine_crossover")
