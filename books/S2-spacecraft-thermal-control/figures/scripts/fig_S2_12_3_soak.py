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
"""Fig 12.3: OBC cold soak (default -20 K) from the cooler-off nominal state; lines off
for 3 orbits (4.7 h) then on for 4 orbits (6.3 h), then cleared; and the passive case."""
d = load("ch12_obc_soak.json")["fig12_3"]
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.4, 4.0), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
ax.plot(d["t_h_passive"], d["obc_passive"], color="0.5", lw=1.0, label="heater lines stay off")
ax.plot(d["t_h"], d["obc_heater_seq"], color="#0072B2", lw=1.4, label=f"lines on at {d['t_lines_on_h']:.1f} h, soak cleared at {d['t_clear_h']:.1f} h")
for y, s in ((-5, "OFF −5 °C"), (-10, "ON −10 °C"), (-20, "red −20 °C")):
    ax.axhline(y, color="0.5", lw=0.6, ls="--"); ax.text(13.9, y + 0.5, s, fontsize=7, ha="right", color="0.3")
ax.axvline(d["t_lines_on_h"], color="0.7", lw=0.6); ax.axvline(d["t_clear_h"], color="0.7", lw=0.6)
ax.set_ylabel("OBC (°C)"); ax.legend(frameon=False, fontsize=7, loc="upper left")
ax2.step(d["t_h"], d["heater"], where="post", color="#D55E00", lw=1.0)
ax2.set_yticks([0, 1]); ax2.set_yticklabels(["off", "on"]); ax2.set_ylabel("OBC heater")
ax2.set_xlabel("Time after soak injection (h)")
save(fig, "fig_S2_12_3_soak.png")
