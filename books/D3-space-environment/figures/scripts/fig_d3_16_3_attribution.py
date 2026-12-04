#!/usr/bin/env python3
"""Figure 16.3: anomaly-attribution plot for the synthetic EOSAT-1 SEU capture: upsets per
10 minutes on a quiet day (Chapter 7 position-dependent rate) and with the simulator's uniform
rate, with SAA and polar (low-cutoff) intervals shaded. Data: analysis/ch16_swx_attribution.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt
import numpy as np

o = json.loads((VOL / "analysis" / "ch16_swx_attribution.out.json").read_text())
s = o["series_day"]
t = np.arange(len(s["saa"])) / 60.0
P.apply_style()
fig, axes = plt.subplots(3, 1, figsize=(6.4, 5.6), sharex=True)
for ax in axes:
    for arr, col in ((s["saa"], "#f2b98c"), (s["polar"], P.COLORS["band"])):
        a = np.array(arr)
        edges = np.flatnonzero(np.diff(np.r_[0, a, 0]))
        for i0, i1 in zip(edges[::2], edges[1::2]):
            ax.axvspan(t[i0], t[min(i1, len(t) - 1)], color=col, lw=0)
rate = (np.array(s["trapped_per_min"]) + np.array(s["gcr_per_min"])) * 60
axes[0].plot(t, rate, color=P.COLORS["accent"], lw=1.2)
axes[0].axhline(o["sim_upsets_per_day"] / 24, color=P.COLORS["accent_2"], ls="--", lw=1)
axes[0].set_ylabel("Rate (h$^{-1}$)")
axes[0].set_yscale("log")
for ax, key, lab in ((axes[1], "counts_day1", "Ch. 7 rate, quiet day"), (axes[2], "counts_sim_day1", "simulator, uniform")):
    c = np.array(s[key])
    tt = np.flatnonzero(c) / 60.0
    ax.vlines(tt, 0, c[c > 0], color=P.COLORS["ink"], lw=1.5)
    ax.set_ylabel("Upsets"); ax.set_ylim(0, 2.5)
    ax.text(0.2, 2.1, lab, fontsize=8)
axes[2].set_xlabel("Hours from 2026-08-20 12:00 UTC")
axes[2].set_xlim(0, 24)
axes[0].text(0.2, rate.max() * 0.4, "orange: SAA   blue: polar (low cutoff)", fontsize=8)
print(P.save(fig, "fig_d3_16_3_attribution", VOL / "figures" / "out", strict=False))
