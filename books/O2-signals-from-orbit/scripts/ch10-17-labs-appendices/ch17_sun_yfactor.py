"""ch17_sun_yfactor: expected Sun Y-factor vs station G/T, Y = 1 + S lambda^2 (G/T) / (8 pi k)."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
k = 1.380649e-23; gt_db = np.linspace(-25, 15, 400); gt = 10 ** (gt_db / 10)
Y = lambda S_sfu, f: 10 * np.log10(1 + S_sfu * 1e-22 * (3e8 / f) ** 2 * gt / (8 * np.pi * k))
fig, ax = plt.subplots(figsize=(W, 2.6))
ax.axhspan(0, 0.5, color=GREY, alpha=0.15, lw=0)
ax.plot(gt_db, Y(50, 2.4e9), color=INK, ls=(0, (1.2, 1.2)), lw=1.5, label="2.4 GHz, 50 sfu")   # >3 series: styles vary
ax.plot(gt_db, Y(100, 2.4e9), color=TEAL, label="2.4 GHz, 100 sfu")
ax.plot(gt_db, Y(200, 2.4e9), color=MAG, ls="-.", label="2.4 GHz, 200 sfu")
ax.plot(gt_db, Y(30, 435e6), color=ORANGE, ls="--", label="435 MHz, 30 sfu (quiet Sun)")
g1 = 10 * np.log10(500 / 150); y1 = 10 * np.log10(1 + 100e-22 * 0.125 ** 2 * 500 / 150 / (8 * np.pi * k))
g2 = 13 - 10 * np.log10(300); lam2 = 3e8 / 435e6; y2 = 10 * np.log10(1 + 30e-22 * lam2 ** 2 * 10 ** (g2 / 10) / (8 * np.pi * k))
print("WE 17.4 dish: G/T %.2f dB/K, Y %.2f dB; Yagi: G/T %.2f dB/K, Y %.2f dB" % (g1, y1, g2, y2))
ax.plot([g1], [y1], "o", color=TEAL, ms=4); ax.annotate("Worked example 17.4:\n1.2 m dish", (g1, y1), (7.4, 1.35), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6, color=INK))
ax.plot([g2], [y2], "o", color=ORANGE, ms=4); ax.annotate("13 dBi Yagi", (g2, y2), (g2 - 9, y2 + 2.2), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6, color=INK))
ax.text(14.5, 0.08, "Y < 0.5 dB: hard to read", fontsize=7.5, color=GREY, ha="right", va="bottom")
ax.set_xlim(-25, 15); ax.set_ylim(0, 12)
ax.set_xlabel("station G/T (dB/K)"); ax.set_ylabel("Sun-on / cold-sky Y (dB)")
ax.legend(loc="upper left", labelspacing=0.2)
save(fig, "ch17_sun_yfactor")
