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
"""Fig 12.2: orbit-average structure and OBC temperature against internal dissipation
(network at fixed nadir attitude; single-node slope; engine mode points)."""
d = load("ch12_obc_modes.json")
rows = d["network_rows"]
P = [r["P_int_W"] for r in rows]
fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.plot(P, [r["structure_mean"] for r in rows], "o-", color="#009E73", lw=1.3, ms=4,
        label=f"network: structure ({d['network_slope_structure_K_per_W']:.2f} K/W)")
ax.plot(P, [r["obc_mean"] for r in rows], "s-", color="#0072B2", lw=1.3, ms=4,
        label=f"network: OBC ({d['network_slope_obc_K_per_W']:.2f} K/W)")
ax.fill_between(P, [r["obc_min"] for r in rows], [r["obc_max"] for r in rows], color="#0072B2", alpha=0.12, lw=0,
                label="OBC orbit min–max")
eng = {"nominal + cooler": (38.5, 23.1, 27.6), "nominal": (23.7, 9.9, 14.4), "safe": (18.1, 0.6, 5.0),
       "load shed": (7.7, -7.5, -2.9)}
for k, (p, s, o) in eng.items():
    ax.plot(p, o, "x", color="#D55E00", ms=6)
    ax.annotate(k, (p, o), xytext=(4, -10), textcoords="offset points", fontsize=7, color="#D55E00")
ax.plot([], [], "x", color="#D55E00", label="simulator engine, OBC, by mode (attitude also changes)")
ax.set_xlabel("Internal dissipation P_int (W)"); ax.set_ylabel("Orbit-average temperature (°C)")
ax.legend(frameon=False, fontsize=7, loc="upper left")
save(fig, "fig_S2_12_2_k_per_w.png")
