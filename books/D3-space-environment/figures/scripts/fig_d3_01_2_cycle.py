"""Figure 1.2: sunspot number and F10.7 since 1957 with the SWPC Cycle 25 prediction,
EOSAT-1 active phase and design life shaded, and the 70/140/200 sfu activity cases.
Data: GFZ Kp/SN/F10.7 file (SN from WDC-SILSO; F10.7 DRAO/NRCan) and SWPC JSON, cached in
analysis/data/. Run: python3 figures/scripts/fig_d3_01_1_cycle.py"""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C
from ch01_04_common import load_gfz, load_swpc_pred
from ch01_activity_cases import monthly, smooth13

apply_style()
g = load_gfz()
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 5.0), sharex=True)
for ax, key, lab in ((a1, "SN", "Sunspot number $S_N$"), (a2, "F107obs", "F10.7 (sfu)")):
    m = monthly(g, key)
    k = np.array(sorted(m)); v = np.array([m[i] for i in k]); yr = k / 12 + 1 / 24
    s = yr >= 1957
    ax.plot(yr[s], v[s], color=C["grey_light"], lw=0.5, label="monthly mean")
    sm = smooth13(k, v)
    ax.plot(yr[s], sm[s], color=C["blue"], lw=1.4, label="13-month smoothed")
    ax.set_ylabel(lab)
    ax.axvspan(2026 + 7.5 / 12, 2028 + 7.5 / 12, color=C["band2"], zorder=0)
    ax.axvspan(2028 + 7.5 / 12, 2029 + 7.5 / 12, color=C["band"], zorder=0)
P = load_swpc_pred()
yr = np.array([int(p["time-tag"][:4]) + (int(p["time-tag"][5:]) - 0.5) / 12 for p in P])
for ax, key in ((a1, "ssn"), (a2, "f10.7")):
    ax.fill_between(yr, [p[f"low75_{key}"] for p in P], [p[f"high75_{key}"] for p in P],
                    color=C["orange"], alpha=0.25, lw=0, label="SWPC 75 % band")
    ax.plot(yr, [p[f"predicted_{key}"] for p in P], color=C["orange"], lw=1.4,
            label="SWPC prediction")
for f, ls in ((70, ":"), (140, "--"), (200, "-.")):
    a2.axhline(f, color=C["ink"], lw=0.7, ls=ls)
    a2.text(1957.5, f + 6, f"{f} sfu case", fontsize=7.5, color=C["ink"])
a1.text(2026.7, 330, "EOSAT-1\nactive\nphase", fontsize=7, ha="left", va="top")
a1.set_xlim(1957, 2031)
a1.set_ylim(0, 380)
a2.set_ylim(50, 330)
a2.set_xlabel("Year")
a1.legend(loc="upper left", fontsize=7.5, ncol=2)
save(fig, "fig_d3_01_2_cycle")
