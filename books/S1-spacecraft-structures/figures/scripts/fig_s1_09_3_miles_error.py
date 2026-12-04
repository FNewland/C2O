"""Fig 9.3 -- Miles' equation error against the exact SDOF integral, Q = 10 (ch09_random_response)."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch09_random_response")["miles_error"]
fig, ax = plt.subplots(figsize=(6.8, 3.6))
for k, lab, col in (("mpe", "SpaceX MPE (RPUG Table 4-6)", C[0]), ("envelope", "EOSAT-1 protoflight envelope", C[1])):
    ax.semilogx(r[k]["fn"], r[k]["err_pct"], color=col, lw=1.6, label=lab)
ax.axhspan(-10, 10, color="#eef3f8", zorder=0)
ax.axhline(0, color="#444444", lw=0.6)
ax.set_xlabel("Natural frequency $f_n$ (Hz)")
ax.set_ylabel("Miles minus exact (% of exact)")
ax.set_xlim(20, 2000)
ax.set_ylim(-15, 45)
ax.text(25, -12.5, "shaded band: ±10 %", fontsize=7.5, color="#555555")
ax.legend(fontsize=8, loc="upper center")
ax.grid(True, which="major", color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_09_3_miles_error")
