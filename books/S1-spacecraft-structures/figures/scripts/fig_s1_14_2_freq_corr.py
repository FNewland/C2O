#!/usr/bin/env python3
"""Fig 14.2 -- test vs analysis frequencies with +-3/5/10 % bands, before and after update. Data: analysis/ch14_correlation.py."""
import json, subprocess, sys
import numpy as np
from _s1_ch1214_style import plt, C, save, VOL
subprocess.run([sys.executable, str(VOL / "analysis/ch14_correlation.py")], check=True, capture_output=True)
r = json.loads((VOL / "analysis/out/ch14_correlation.json").read_text())
ft, fa, fu = map(np.array, (r["f_test"], r["f_analysis"], r["f_updated"]))
fig, ax = plt.subplots(figsize=(5.2, 4.4))
x = np.array([80, 700])
for p, ls in ((3, "-"), (5, "--"), (10, ":")):
    ax.plot(x, x * (1 + p / 100), ls, color=C["light"], lw=1); ax.plot(x, x * (1 - p / 100), ls, color=C["light"], lw=1)
    ax.text(560, 560 * (1 + p / 100), f"+{p} %", fontsize=7, color=C["grey"])
ax.plot(x, x, color=C["grey"], lw=0.8)
ax.plot(ft, fa, "o", color=C["a2"], label="analysis before update")
ax.plot(ft, fu, "s", mfc="none", color=C["a1"], label="after update")
for i, (a, b) in enumerate(zip(ft, fa)):
    ax.text(a * 1.02, b * 0.95, f"{i+1}", fontsize=7)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(90, 650); ax.set_ylim(90, 650)
ax.set_xlabel("test frequency (Hz, synthetic)"); ax.set_ylabel("analysis frequency (Hz)")
ax.legend(frameon=False, fontsize=7, loc="upper left"); fig.tight_layout(); save(fig, "fig_s1_14_2_freq_corr.png")
