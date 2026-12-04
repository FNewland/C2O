#!/usr/bin/env python3
"""Fig 11.2 -- EOSAT-1 apparent magnitudes over one year of sunlit, dark-sky samples
(satellite elevation >= 10 deg, Sun below -12 deg) from the six ESA reference observatories,
in the nominal attitude and tumbling, with the limits. Data: analysis/ch11_brightness.py
(ch11_brightness_samples.npz)."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "figures" / "out" / "fig_l2_11_2_passes.png"
d = np.load(ROOT / "analysis" / "ch11_brightness_samples.npz")
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(6.2, 3.4))
bins = np.arange(6.0, 15.01, 0.25)
ax.hist(d["nominal"], bins=bins, color="#1f4e79", alpha=0.75, label=f"nominal attitude (n = {len(d['nominal'])})")
ax.hist(d["tumble"], bins=bins, histtype="step", color="#c55a11", lw=1.6, label=f"tumbling (n = {len(d['tumble'])})")
ax.axvline(7.0, color="k", lw=1.4); ax.text(7.05, ax.get_ylim()[1] * 0.9, "limit 7.0", fontsize=8)
ax.axvline(6.92, color="k", lw=0.8, ls="--")
ax.set_xlabel("apparent V magnitude (fainter →)"); ax.set_ylabel("30 s samples in one year")
ax.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
