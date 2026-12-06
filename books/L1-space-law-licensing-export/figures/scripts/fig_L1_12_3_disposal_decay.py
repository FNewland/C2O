#!/usr/bin/env python3
"""Figure 12.3: apogee and perigee histories of the 513 x 390 km disposal orbit at mean solar
activity and at solar minimum. Data: analysis/ch12_debris.json (D4)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _p in list(Path(__file__).resolve().parents[4].glob("design/docs/assets/fonts/Montserrat-*.ttf")) + list(Path.home().glob(".fonts/Montserrat-*.ttf")):
    font_manager.fontManager.addfont(str(_p))

V = Path(__file__).resolve().parents[2]
d = json.loads((V / "analysis" / "ch12_debris.json").read_text())["D4"]
H4 = json.loads((V / "analysis" / "00_baseline_check.json").read_text())["H4"]
LAB = {"mean": H4["disposal_mean_yr"], "solmin": H4["disposal_solmin_yr"]}
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for k, col, lab in (("mean", "#1f4e79", "mean activity"), ("solmin", "#c55a11", "solar minimum")):
    h = d[k]
    ax.plot(h["t_yr"], h["apogee_km"], color=col, lw=1.6, label=f"Apogee, {lab}")
    ax.plot(h["t_yr"], h["perigee_km"], color=col, lw=1.6, ls="--", label=f"Perigee, {lab}")
    ax.plot([h["t_end_yr"]], [120], "v", color=col)
    ax.text(h["t_end_yr"] - 0.07, 128, f"{LAB[k]:.2f} yr", ha="right", fontsize=8, color=col)
ax.axvline(5.0, color="0.45", lw=0.9, ls=":")
ax.text(4.93, 260, "5-year limit", rotation=90, va="center", ha="right", fontsize=8, color="0.3")
ax.set_xlabel("Years after the disposal campaign")
ax.set_ylabel("Altitude (km)")
ax.set_xlim(0, 5.3); ax.set_ylim(100, 530)
ax.legend(frameon=False, fontsize=7.5, loc="lower left", bbox_to_anchor=(0.36, 0.04))
fig.tight_layout()
out = V / "figures" / "out" / "fig_L1_12_3_disposal_decay.png"
fig.savefig(out, dpi=200)
print(out)
