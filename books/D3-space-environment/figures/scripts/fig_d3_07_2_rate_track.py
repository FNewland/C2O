"""Figure 7.2: SDRAM upset rate along one day of the EOSAT-1 orbit: trapped protons and GCR (LIS bound)."""
import json
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, ANA
setup()
r = json.loads((ANA / "ch07_see_rate.out.json").read_text())
sr = r["series_rate"]
BITS = 256 * 2**20 * 8
t = np.arange(len(sr["trapped"])) / 60.0
tr = np.array(sr["trapped"]) * BITS / 24; g = np.array(sr["gcr"]) * BITS / 24
fig, ax = plt.subplots(figsize=(7.0, 3.8))
ax.semilogy(t, np.maximum(tr, 1e-4), lw=0.9, label="trapped protons (SAA)")
ax.semilogy(t, g, lw=0.9, label="galactic cosmic rays (BON2020 LIS bound)")
ax.axhline(1.5e-4 * 3600, color="k", ls="--", lw=1, label="simulator constant")
ax.set_ylim(1e-3, 3e2); ax.set_xlim(0, 24)
ax.set_xlabel("Hours from epoch 2026-08-20 12:00 UTC"); ax.set_ylabel("Upsets per hour, 256 MB")
ax.legend(loc="upper right", fontsize=8.5)
save(fig, "fig_d3_07_2_rate_track.png")
