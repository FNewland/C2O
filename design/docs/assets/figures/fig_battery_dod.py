"""Battery cycle life vs DoD for commercial Li-ion 18650 cells, fitted to open data.

Data: Preger et al., J. Electrochem. Soc. 167, 120532 (2020), Sandia National
Laboratories (open access; data at batteryarchive.org). Fig. 2a of that paper gives the
equivalent full cycles (EFC) to 80 % capacity at 25 degC, 0.5C charge / 1C discharge, for
the 0-100 %, 20-80 % and 40-60 % SOC windows (DoD 100, 60, 20 %). Cycles = EFC / DoD.
Values read from the bar chart (facts, re-plotted in our own form; the LFP values were
extrapolated by the authors from linear fade). Fit: N = A * DoD^-k (least squares in
log-log), the same fit as the Ch 9 Sec. 9.3.2 table.
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, SERIES, save

apply_style()
fig, ax = plt.subplots(figsize=(5.3, 4.6))

efc = {  # chemistry: {DoD fraction: EFC to 80 %}
    "NMC": {0.2: 2150, 0.6: 1650, 1.0: 430},
    "NCA": {0.2: 1450, 0.6: 640, 1.0: 230},
    "LFP": {0.2: 7800, 0.6: 7200, 1.0: 6400},
}
labels = {"NMC": "NMC (fit)", "NCA": "NCA (fit)", "LFP": "LFP (fit)"}
DoD = np.linspace(0.08, 1.0, 200)
fits = {}
for i, (ch, d) in enumerate(efc.items()):
    x = np.array(sorted(d))
    n = np.array([d[v] / v for v in x])
    slope, lna = np.polyfit(np.log(x), np.log(n), 1)
    A, k = np.exp(lna), -slope
    fits[ch] = (A, k)
    ax.semilogy(DoD * 100, A * DoD ** (-k), lw=2.0, color=SERIES[i], label=labels[ch])
    ax.semilogy(x * 100, n, "o", color=SERIES[i], ms=6, mec="white", mew=0.8, zorder=5)

ax.plot([], [], "o", color=COLORS["grey"], ms=6, label="Measured (Preger et al. 2020)")

cyc_yr = 365 * 1440 / 94.6        # ~5560 eclipses per year at 500 km
for yrs, col, ls in [(1, COLORS["grey"], ":"), (3, COLORS["accent_2"], "--"), (5, COLORS["accent_4"], "--")]:
    ax.axhline(cyc_yr * yrs, color=col, lw=1.2, ls=ls)
    below = yrs == 1          # keep the 1-yr label clear of the LFP curve
    ax.text(99, cyc_yr * yrs * (0.92 if below else 1.08), f"{yrs}-yr LEO", fontsize=8.5,
            color=col, ha="right", va="top" if below else "bottom", clip_on=True)

# EOSat-3U design point (Ch 9 §9.3): 22 Wh pack, 2.83 Wh per eclipse -> 12.9 % DoD (NMC fit)
A0, k0 = fits["NMC"]
d0 = 2.828 / 22
y0 = A0 * d0 ** (-k0)
ax.plot(d0 * 100, y0, "D", color=COLORS["ink"], ms=7, zorder=6)
ax.annotate(f"EOSat-3U: 22 Wh pack,\nDoD {d0*100:.0f} % → {y0/1000:.0f} k cycles",
            xy=(d0 * 100, y0), xytext=(30, 1.6e5),
            fontsize=8.5, color=COLORS["ink"],
            arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=1.0),
            annotation_clip=True)

ax.set_xlabel("Depth of discharge (% of full capacity)")
ax.set_ylabel("Cycles to 80 % capacity")
ax.set_title("Cycle life vs DoD — commercial 18650 cells, 25 °C", fontsize=10.5)
ax.set_xlim(8, 100)
ax.set_ylim(150, 1e6)
ax.grid(True, which="both", alpha=0.3)
ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=2, fontsize=8.5,
          columnspacing=1.2, handlelength=1.8)

save(fig, Path(__file__).stem)
