#!/usr/bin/env python3
"""Fig 9.1: battery temperature and heater state over two orbits, cold-season load shed,
heater lines ON (data: analysis/ch09_heater_duty.json, key fig9_1)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
d = json.loads((ROOT / "analysis/ch09_heater_duty.json").read_text())["fig9_1"]
t, Tb, htr, lit = d["t_min"], d["battery_c"], d["heater"], d["lit"]
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.4, 3.8), sharex=True,
                              gridspec_kw={"height_ratios": [3, 1]})
for k in range(len(t) - 1):
    if not lit[k]:
        ax.axvspan(t[k], t[k + 1], color="0.9", lw=0)
        ax2.axvspan(t[k], t[k + 1], color="0.9", lw=0)
ax.plot(t, Tb, color="#0072B2", lw=1.4, label="battery")
ax.plot(t, d["panel_py_c"], color="#E69F00", lw=1.0, label="+Y panel (mounting wall)")
ax.plot(t, d["structure_c"], color="#009E73", lw=1.0, label="structure")
for y, s in ((5, "ON +5 °C"), (10, "OFF +10 °C"), (0, "charge limit 0 °C")):
    ax.axhline(y, color="0.4", lw=0.6, ls="--")
    ax.text(t[-1], y + 0.4, s, ha="right", va="bottom", fontsize=7, color="0.3")
ax.set_ylabel("Temperature (°C)")
ax.legend(loc="lower left", fontsize=7, frameon=False, ncol=3)
ax2.step(t, htr, where="post", color="#D55E00", lw=1.2)
ax2.set_yticks([0, 1]); ax2.set_yticklabels(["off", "on"])
ax2.set_ylabel("Heater")
ax2.set_xlabel("Time (min); grey = eclipse")
fig.tight_layout()
fig.savefig(ROOT / "figures/out/fig_S2_09_1_thermostat.png", dpi=200, facecolor="white")
