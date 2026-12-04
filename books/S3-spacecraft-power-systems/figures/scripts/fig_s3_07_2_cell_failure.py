#!/usr/bin/env python3
"""Fig. 7.2 -- pack OCV vs SoC, healthy 8S and with one shorted cell (7S), against the bus-protection
ladder of simulation.yaml. Data: analysis/out/ch07_cell_failure.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch07_cell_failure.json").read_text())
c = d["curves"]; s = 100 * np.array(c["soc"])
fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.plot(s, c["v8_lin"], color="#1f1f1f", lw=1.4, label="8S healthy (linear, simulator)")
ax.plot(s, c["v8_anch"], color="#1f1f1f", lw=1.0, ls="--", label="8S healthy (datasheet-anchored)")
ax.plot(s, c["v7_lin"], color="#c55a11", lw=1.4, label="7S, one cell shorted (linear)")
ax.plot(s, c["v7_anch"], color="#c55a11", lw=1.0, ls="--", label="7S (datasheet-anchored)")
lad = c["ladder"]
for k, lab in (("uv_v", "UV flag"), ("eps_safe_v", "EPS safe"), ("aocs_safe_v", "AOCS safe"), ("cascade_v", "cascade")):
    ax.axhline(lad[k], color="#6e6e6e", lw=0.7, ls=":")
    dy = -0.42 if k == "cascade_v" else 0.1
    ax.text(1, lad[k] + dy, f"{lab} {lad[k]} V", fontsize=7, color="#6e6e6e")
ax.axvspan(86.7, 100, color="#e8eef5", zorder=0)
ax.text(93.3, 19.4, "nominal\norbit", ha="center", va="bottom", fontsize=7.5)
ax.set_xlabel("State of charge (%)"); ax.set_ylabel("Pack open-circuit voltage (V)")
ax.set_xlim(0, 100); ax.set_ylim(19, 34.5); ax.grid(alpha=0.25)
ax.legend(frameon=False, fontsize=7.2, loc="lower right", bbox_to_anchor=(0.86, 0.02))
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_07_2_cell_failure.png", dpi=200, bbox_inches="tight")
