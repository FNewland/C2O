#!/usr/bin/env python3
"""Fig. 7.4 -- battery temperature over the last three orbits of a 12-orbit nominal run (worst beta, EOL):
simulator thermal network vs the book's lumped node, and the cold case (boundaries -10 K).
Data: analysis/out/ch07_heater.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch07_heater.json").read_text())["fig"]["worst_beta"]
t = np.array(d["t_min"]); n = int(3 * 94.49 * 6)
sl = slice(len(t) - n, len(t)); t0 = t[sl] - t[sl][0]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ecl = np.array(d["ecl"])[sl] > 0.5
ax.fill_between(t0, -30, 30, where=ecl, color="#e8eef5", step="mid", label="eclipse")
ax.plot(t0, np.array(d["T_sim"])[sl], color="#1f1f1f", lw=1.3, label="simulator thermal network")
ax.plot(t0, np.array(d["T_book"])[sl], color="#1f4e79", lw=1.1, ls="--", label="lumped node (this chapter)")
ax.plot(t0, np.array(d["T_cold"])[sl], color="#c55a11", lw=1.1, label="lumped node, cold case (−10 K)")
ax.plot(t0, np.array(d["T_py"])[sl], color="#6e6e6e", lw=0.9, ls=":", label="+Y wall (boundary)")
ax.axhline(5, color="#6e6e6e", lw=0.6); ax.axhline(10, color="#6e6e6e", lw=0.6)
ax.text(1, 5.3, "heater ON 5 °C", fontsize=7, color="#6e6e6e"); ax.text(1, 10.3, "OFF 10 °C", fontsize=7, color="#6e6e6e")
ax.set_xlabel("Time (min)"); ax.set_ylabel("Temperature (°C)"); ax.set_ylim(-12, 16); ax.set_xlim(0, t0[-1])
ax.legend(frameon=False, fontsize=7, loc="lower right", ncol=2)
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_07_4_heater.png", dpi=200, bbox_inches="tight")
