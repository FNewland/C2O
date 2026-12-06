#!/usr/bin/env python3
"""Fig 9.3: catalyst-bed preheat from +10 C, closed form and two-node numerical
(data: analysis/ch09_heater_duty.json, key WE9_4)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
d = json.loads((ROOT / "analysis/ch09_heater_duty.json").read_text())["WE9_4"]
t = [s / 60 for s in d["fig_t_s"]]
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.plot(t, d["fig_T_closed"], color="#0072B2", lw=1.6, label="closed form, sink at the +15 °C start")
ax.plot(t, d["fig_T_num"], color="#D55E00", lw=1.0, ls="--", label="two-node numerical (module free)")
ax.axhspan(85, 95, color="#009E73", alpha=0.15, lw=0)
ax.text(1, 97, "thermostat hold 85–95 °C", fontsize=7, color="0.2")
ax.axhline(80, color="0.5", lw=0.6, ls="--"); ax.text(40, 74, "arm interlock 80 °C", fontsize=7, color="0.3")
ax.axhline(113.7, color="#CC79A7", lw=0.6); ax.text(1, 115.5, "iodine melts 113.7 °C", fontsize=7, color="0.3")
ax.axvline(d["t_80_closed_s"] / 60, color="0.5", lw=0.6, ls=":")
ax.text(d["t_80_closed_s"] / 60 + 0.5, 30, f"80 °C at {d['t_80_closed_min']:.1f} min", fontsize=7)
ax.set_xlabel("Time after HEATER_THRUSTER on (min)"); ax.set_ylabel("Iodine reservoir (°C)")
ax.set_xlim(0, 60); ax.set_ylim(0, 130)
ax.legend(frameon=False, fontsize=7, loc="lower right")
fig.tight_layout()
fig.savefig(ROOT / "figures/out/fig_S2_09_3_catbed.png", dpi=200, facecolor="white")
