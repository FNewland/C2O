#!/usr/bin/env python3
"""Fig 8.4 -- cumulative effective mass against frequency, X and Y models (WE 8.1)."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch08_dynamics")["WE8.1"]["models"]
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for ax_, col in (("x", C["blue"]), ("y", C["orange"])):
    m = d[ax_]
    f = [md["f"] for md in m["modes"]]
    cum = np.array(m["cum_meff"]) / 12.40 * 100
    ax.step([20] + f, [0] + list(cum), where="post", color=col, lw=1.6, label=f"{ax_.upper()} axis (free mass {m['mass_free']:.2f} kg)")
    ax.axhline(m["mass_free"] / 12.40 * 100, color=col, lw=0.6, ls=":")
ax.axhline(90, color=C["grey"], lw=0.8, ls="--"); ax.text(25, 91.5, "90 % of 12.40 kg", fontsize=7.5, color=C["grey"])
ax.set_xscale("log"); ax.set_xlim(20, 2500); ax.set_ylim(0, 102)
ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("cumulative effective mass (% of 12.40 kg)")
ax.legend(fontsize=7.5, loc="lower right")
save(fig, "fig_s1_08_4_effmass")
