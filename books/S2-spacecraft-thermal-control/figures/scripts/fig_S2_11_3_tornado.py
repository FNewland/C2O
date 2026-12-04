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
"""Fig 11.3: tornado charts of one-at-a-time sensitivities (analysis/ch11_monte_carlo.json)."""
d = load("ch11_monte_carlo.json")
panels = [("HOT-OP", "obc_max", "OBC maximum, HOT-OP (K)"), ("HOT-OP", "payload_max", "Imager maximum, HOT-OP (K)"),
          ("SURV-ON", "payload_min", "Imager minimum, SURV-ON (K)"), ("SURV-ON", "battery_duty", "Battery heater duty, SURV-ON (points)")]
labels = {"G_own": "own conductors ±20 %", "G_rest": "other conductors ±20 %", "R_int": "internal (εA) ±20 %",
          "alpha": "α ±0.02", "eps": "ε ±0.02", "albedo": "albedo ±0.03", "OLR": "OLR ±12 W/m²", "P_int": "dissipation ±10 %"}
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.0))
for ax, (c, k, title) in zip(axs.flat, panels):
    t = d[c]["tornado"][k]
    scale = 100.0 if k.endswith("duty") else 1.0
    items = sorted(t.items(), key=lambda kv: abs(kv[1]["plus"] - kv[1]["minus"]))
    for i, (g, v) in enumerate(items):
        lo, hi = v["minus"] * scale, v["plus"] * scale
        ax.barh(i, hi, color="#D55E00", height=0.6)
        ax.barh(i, lo, color="#0072B2", height=0.6)
    ax.set_yticks(range(len(items))); ax.set_yticklabels([labels[g] for g, _ in items], fontsize=7)
    ax.axvline(0, color="0.3", lw=0.6); ax.set_title(title, fontsize=8)
axs[0, 0].barh([], [], color="#D55E00", label="upper end of range")
axs[0, 0].barh([], [], color="#0072B2", label="lower end of range")
axs[0, 0].legend(frameon=False, fontsize=7, loc="lower right")
save(fig, "fig_S2_11_3_tornado.png")
