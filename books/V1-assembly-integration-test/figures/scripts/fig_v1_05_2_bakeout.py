"""Fig 5.2 Bake-out temperatures against EOSAT-1 unit limits (data: analysis/out_v1b/ch05.json)."""
import json
import matplotlib.pyplot as plt
from _v1b_style import apply, save, ANALYSIS, INK, BLUE, ORANGE, GREY, LIGHT, RED
apply()
d = json.loads((ANALYSIS / "out_v1b" / "ch05.json").read_text())
units = d["bake_units"]
names = [u[0] for u in units][::-1]; temps = [u[1] for u in units][::-1]; kinds = [u[2] for u in units][::-1]
fig, ax = plt.subplots(figsize=(7.0, 3.4))
cols = [BLUE if k == "rating" else GREY for k in kinds]
ax.barh(range(len(names)), temps, color=cols, height=0.6)
for i, t in enumerate(temps):
    ax.text(t + 0.6, i, f"{t:g} °C", va="center", fontsize=7.5)
for T, ls, lab in ((70, "-", "LSP-317 bake 70 °C, 3 h"), (60, "--", "LSP-317 alternative 60 °C, 6 h")):
    ax.axvline(T, color=ORANGE, ls=ls, lw=1.3)
    ax.text(T, len(names) - 0.35, lab, rotation=0, ha="right" if T == 60 else "left", fontsize=7.5, color=ORANGE)
ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=7.5)
ax.set_xlim(30, 82); ax.set_xlabel("Temperature (°C)")
ax.text(30, -1.75, "Blue: datasheet rating. Grey: MCS red-high limit (operational alarm, not a rating).",
        fontsize=7, color=INK)
save(fig, "fig_v1_05_2_bakeout")
