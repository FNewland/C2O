"""Figure 6.3: OBC sector dose vs mission time with RDM 2, against part ratings."""
import json
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, ANA
setup()
s = json.loads((ANA / "ch06_sector.out.json").read_text())
d3 = s["3yr_0.95"]["sector_dose_rad"] / 1000; d2 = s["2yr_0.95"]["sector_dose_rad"] / 1000
t = np.linspace(0, 5, 100)
# trapped part scales with t; solar part follows the ESP active-year count -- the sector
# results at 2 and 3 years are joined by straight segments and extended linearly (illustrative)
D = np.interp(t, [0, 2, 3], [0, d2, d3], right=None)
D = np.where(t > 3, d3 + (t - 3) * (d3 - d2), D)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(t, D, label="sector dose at OBC")
ax.plot(t, 2 * D, "--", label="dose x RDM 2")
for r in (10, 20, 50):
    ax.axhline(r, color="0.5", lw=0.8); ax.text(4.95, r * 1.04, f"{r} krad part", ha="right", fontsize=8.5, color="0.3")
ax.axvline(2, color="0.6", ls=":"); ax.axvline(3, color="0.6", ls=":")
ax.text(2.03, 45, "active phase", fontsize=8.5, rotation=90, va="top"); ax.text(3.03, 45, "design life", fontsize=8.5, rotation=90, va="top")
ax.set_ylim(0, 55); ax.set_xlim(0, 5)
ax.set_xlabel("Mission duration (years)"); ax.set_ylabel("Dose in Si (krad)")
ax.legend(loc="upper left")
save(fig, "fig_d3_06_3_margin.png")
