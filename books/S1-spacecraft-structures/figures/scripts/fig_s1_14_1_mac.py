#!/usr/bin/env python3
"""Fig 14.1 -- MAC matrices (synthetic test vs analysis) before and after the model update. Data: analysis/ch14_correlation.py."""
import json, subprocess, sys
import numpy as np
from _s1_ch1214_style import plt, C, save, VOL
subprocess.run([sys.executable, str(VOL / "analysis/ch14_correlation.py")], check=True, capture_output=True)
r = json.loads((VOL / "analysis/out/ch14_correlation.json").read_text())
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.3))
for ax, key, title in ((axs[0], "MAC_before", "before update"), (axs[1], "MAC_after", "after update")):
    M = np.array(r[key]); n = M.shape[0]
    im = ax.imshow(M, cmap="Blues", vmin=0, vmax=1)
    for i in range(n):
        for j in range(n):
            ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=7, color="white" if M[i, j] > 0.6 else C["ink"])
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels([f"T{i+1}" for i in range(n)]); ax.set_yticklabels([f"A{i+1}" for i in range(n)])
    ax.set_title(title, fontsize=9); ax.spines[:].set_visible(False)
fig.colorbar(im, ax=axs, shrink=0.8, label="MAC")
save(fig, "fig_s1_14_1_mac.png")
