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
"""Fig 11.4: Monte Carlo distributions (N = 2000) against the deterministic stack."""
d = load("ch11_monte_carlo.json")
panels = [("HOT-OP", "obc_max", "OBC maximum, HOT-OP (°C)", 1), ("HOT-OP", "payload_max", "Imager maximum, HOT-OP (°C)", 1),
          ("SURV-ON", "payload_min", "Imager minimum, SURV-ON (°C)", 1), ("SURV-ON", "battery_duty", "Battery heater duty, SURV-ON (%)", 100)]
fig, axs = plt.subplots(2, 2, figsize=(7.2, 4.8))
for ax, (c, k, title, sc) in zip(axs.flat, panels):
    m = d[c]["mc"][k]
    e = np.array(m["edges"]) * sc
    ax.bar(e[:-1], m["hist"], width=np.diff(e), align="edge", color="#9DB9D3", edgecolor="white", lw=0.4)
    ax.axvline(d[c]["base"][k] * sc, color="0.2", lw=1.0, label="nominal parameters")
    ax.axvline(m["percentile"] * sc, color="#0072B2", lw=1.2, ls="--", label=f"P{int(round(m['p']*100))} of 2000 runs")
    ax.axvline(d[c]["stack"][k] * sc, color="#D55E00", lw=1.2, label="deterministic stack")
    ax.set_title(title, fontsize=8); ax.set_yticks([])
axs[0, 0].legend(frameon=False, fontsize=7, loc="upper right")
save(fig, "fig_S2_11_4_mc.png")
