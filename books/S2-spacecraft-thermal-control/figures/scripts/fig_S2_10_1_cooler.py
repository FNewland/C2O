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

"""Fig 10.1: achievable FPA floor against cooler sink (payload) temperature."""
d = load("ch10_cooler.json")
f = d["fig10_1"]
fig, ax = plt.subplots(figsize=(6.0, 3.8))
ax.plot(f["sink_c"], f["floor_idle"], color="#0072B2", lw=1.5, label="cooler model, 23 % of Carnot, idle")
ax.plot(f["sink_c"], f["floor_imaging"], color="#0072B2", lw=1.0, ls="--", label="same, imaging (+2 W detector load)")
ax.plot(f["sink_c"], f["floor_imaging_eta0157"], color="#CC79A7", lw=1.0, ls="-.", label="15.7 % of Carnot, imaging")
ax.plot(f["sink_c"], f["floor_tec_idle"], color="#D55E00", lw=1.2, label="single-stage TEC, ZT 0.73, idle")
ax.axhline(-15, color="0.3", lw=0.7, ls=":"); ax.text(-9.5, -14.3, "setpoint −15 °C", fontsize=7)
for k, lab in (("nominal_standby_cooler_sim_engine", "nominal\n+16.4 °C"), ("hot_imaging_sim_engine", "hot imaging\n+37.9 °C")):
    s = d["floors"][k]["sink_c"]
    ax.axvline(s, color="0.6", lw=0.6)
    ax.text(s + 0.5, 22, lab, fontsize=7, color="0.3", va="top")
ax.set_xlabel("Cooler sink: imager (payload node) temperature (°C)")
ax.set_ylabel("Achievable FPA temperature (°C)")
ax.set_xlim(-10, 45); ax.set_ylim(-45, 25)
ax.legend(frameon=False, fontsize=7, loc="upper left")
save(fig, "fig_S2_10_1_cooler.png")
