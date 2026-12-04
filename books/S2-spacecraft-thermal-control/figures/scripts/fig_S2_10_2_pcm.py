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

"""Fig 10.2: imager island in continuous hot-case imaging, with and without 30 g eicosane."""
d = load("ch10_pcm.json")["fig10_2"]
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.0, 4.0), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
ax.plot(d["t_h"], d["T_no_pcm"], color="#0072B2", lw=1.4, label="imager island, no PCM")
ax.plot(d["t_h"], d["T_pcm30g"], color="#D55E00", lw=1.4, ls="--", label="with 30 g eicosane (melts at 37 °C)")
ax.axhline(d["T_melt"], color="0.5", lw=0.6, ls=":")
ax.set_ylabel("Imager (°C)"); ax.legend(frameon=False, fontsize=7, loc="lower right")
ax2.plot(d["t_h"], d["melt_fraction"], color="#D55E00", lw=1.2)
ax2.set_ylabel("Melt fraction"); ax2.set_ylim(0, 1)
ax2.set_xlabel("Time from start of continuous imaging, hot case (h)")
save(fig, "fig_S2_10_2_pcm.png")
