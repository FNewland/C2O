"""Fig 2.4 -- interface shock SRS (E-05 breakpoints, Q = 10) with lines of constant pseudo-velocity and the imager mode."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch02_environments")["WE2_4"]
G0 = 9.80665
f = np.array([100, 1000, 10000]); a = np.array([30, 1000, 1000])
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.loglog(f, a, color=C[7], lw=2, label="Interface SRS, Q = 10 (E-05)")
ff = np.geomspace(50, 20000, 100)
for v in (0.1, 0.5, 1.0, 2.0):
    ax.loglog(ff, v * 2 * np.pi * ff / G0, color="#bbbbbb", lw=0.6, ls="--")
    ax.text(60, v * 2 * np.pi * 60 / G0 * 1.15, f"{v} m/s", fontsize=6.5, color="#888888")
ax.plot(300, r["srs_at_300Hz_g"], "s", color=C[0]); ax.annotate(f"imager mode 300 Hz: {r['srs_at_300Hz_g']:.0f} g", (300, r["srs_at_300Hz_g"]), (400, 50), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6))
ax.plot(300, 41.2, "^", color=C[2]); ax.annotate("random 3$\\sigma$ response 41.2 g (H5.3)", (300, 41.2), (120, 12), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6))
ax.set_xlim(50, 20000); ax.set_ylim(5, 3000)
ax.set_xlabel("Natural frequency (Hz)"); ax.set_ylabel("Peak acceleration response (g)")
ax.legend(fontsize=7.5, loc="upper left"); ax.grid(True, which="major", color="#eeeeee", lw=0.6)
save(fig, "fig_s1_02_4_srs_spec")
