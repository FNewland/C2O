#!/usr/bin/env python3
"""Fig 9.2: heater power needed to hold a target temperature, battery and OBC, cold-season
load shed sinks (data: analysis/ch09_heater_duty.json, key fig9_2)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
d = json.loads((ROOT / "analysis/ch09_heater_duty.json").read_text())["fig9_2"]
x = d["targets_c"]
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for n, col, P in (("battery", "#0072B2", 8.0), ("obc", "#D55E00", 4.0)):
    lab = "battery" if n == "battery" else "OBC"
    ax.plot(x, d[n]["P_req_w"], color=col, lw=1.5,
            label=f"{lab}: steady need, G = {d[n]['G']:.2f} W/K, sink {d[n]['sink_c']:.1f} °C")
    ax.plot(x, d[n]["P_installed_70pct_w"], color=col, lw=1.0, ls="--",
            label=f"{lab}: installed for 70 % duty")
    ax.axhline(P, color=col, lw=0.6, ls=":")
    ax.text(x[0] + 0.5, P + 0.2, f"{lab} heater {P:g} W", color=col, fontsize=7)
ax.axvline(5, color="0.5", lw=0.6); ax.text(5.3, 13.2, "battery ON +5 °C", fontsize=7, color="0.3")
ax.axvline(-10, color="0.5", lw=0.6); ax.text(-9.7, 13.2, "OBC ON −10 °C", fontsize=7, color="0.3")
ax.set_xlim(x[0], x[-1]); ax.set_ylim(0, 14)
ax.set_xlabel("Target temperature held by the heater (°C)")
ax.set_ylabel("Heater power (W)")
ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.93))
fig.tight_layout()
fig.savefig(ROOT / "figures/out/fig_S2_09_2_sizing.png", dpi=200, facecolor="white")
