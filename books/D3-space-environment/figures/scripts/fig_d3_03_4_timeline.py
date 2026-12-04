"""Figure 3.4: AP-8 MIN proton flux > 10 MeV and AE-8 MAX electron flux > 1 MeV along the first
24 h of the EOSAT-1 track (2026-08-20 12:00 UTC). Data: analysis/ch03_timeline.npz."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS

apply_style()
d = np.load(ANALYSIS / "ch03_timeline.npz")
th = d["tmin"] / 60
fig, (a, b) = plt.subplots(2, 1, figsize=(7.4, 3.8), sharex=True)
a.semilogy(th, np.maximum(d["p10"], 1e-2), color=C["blue"], lw=0.9)
a.set_ylim(0.1, 5e3); a.set_ylabel("p > 10 MeV\n(cm$^{-2}$ s$^{-1}$)")
b.semilogy(th, np.maximum(d["e1"], 1e-2), color=C["orange"], lw=0.9)
b.set_ylim(1, 2e5); b.set_ylabel("e$^-$ > 1 MeV\n(cm$^{-2}$ s$^{-1}$)")
for ax in (a, b):
    ax.fill_between(th, 0.01, 1e6, where=d["box"] > 0, color=C["band"], zorder=0, step="mid")
b.set_xlabel("Hours from 2026-08-20 12:00 UTC (shaded: SAA longitude–latitude box)")
b.set_xlim(0, 24)
save(fig, "fig_d3_03_4_timeline")
