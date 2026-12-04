#!/usr/bin/env python3
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
def load(n):
    return json.loads((ROOT / "analysis" / n).read_text())
def save(fig, name):
    fig.tight_layout()
    fig.savefig(ROOT / "figures/out" / name, dpi=200, facecolor="white")
"""Fig 12.1: OBC node over one orbit, retired zone model against the thermal network
(harness, simulator extraction convention), nominal (cooler off), load shed and
cold-season load shed (heater lines off)."""
d = load("ch12_obc_zone.json")
fig, ax = plt.subplots(figsize=(6.4, 3.6))
z = d["zone_trace_nominal"]
ax.plot(z["t_min"], z["T"], color="0.3", lw=1.6, label="zone model (fixed +10/+12 °C sink), every mode")
cols = {"nominal_nocooler": "#0072B2", "shed": "#E69F00", "cold": "#56B4E9"}
labs = {"nominal_nocooler": "network: nominal, cooler off (23 W)", "shed": "network: load shed, lines off (7.7 W)",
        "cold": "network: load shed, cold season"}
for k in ("nominal_nocooler", "shed", "cold"):
    n = d[f"network_trace_{k}"]
    ax.plot(n["t_min"], n["obc"], color=cols[k], lw=1.3, label=labs[k])
lit = d["network_trace_nominal_nocooler"]["lit"]; t = d["network_trace_nominal_nocooler"]["t_min"]
for i in range(len(t) - 1):
    if not lit[i]:
        ax.axvspan(t[i], t[i + 1], color="0.92", lw=0, zorder=0)
for y, s in ((-10, "OBC heater ON / yellow −10 °C"), (-20, "red −20 °C")):
    ax.axhline(y, color="0.5", lw=0.6, ls="--"); ax.text(1, y + 0.5, s, fontsize=7, color="0.3")
ax.set_xlabel("Time in orbit (min); grey = eclipse (nadir cases)")
ax.set_ylabel("OBC node (°C)")
ax.set_ylim(-24, 26)
ax.legend(frameon=False, fontsize=7, loc="upper right", bbox_to_anchor=(1.0, 0.98), ncol=1)
save(fig, "fig_S2_12_1_obc_models.png")
