#!/usr/bin/env python3
"""Fig. 6.3 -- pack OCV vs SoC: simulator linear model, datasheet-anchored curve,
B0005 measured pseudo-OCV (x8), with the protection levels. Data: analysis/out/ch06_ocv_compare.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch06_ocv_compare.json").read_text())
c = d["curves"]; s = [100 * x for x in c["soc"]]
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.plot(s, c["linear"], color="#1f1f1f", lw=1.4, label="simulator: linear 24.0–33.6 V")
ax.plot(s, c["anchored"], color="#1f4e79", lw=1.6, label="datasheet-anchored curve (GS 3500 mAh)")
ax.plot(s, c["b0005"], color="#c55a11", lw=1.2, ls="--", label="NASA PCoE B0005 pseudo-OCV ×8")
for v, lab in ((28.4, "UV flag 28.4 V"), (27.7, "EPS safe 27.7 V"), (26.1, "AOCS safe 26.1 V")):
    ax.axhline(v, color="#6e6e6e", lw=0.7, ls=":")
    ax.text(99, v + 0.12, lab, ha="right", fontsize=7.2, color="#6e6e6e")
ax.set_xlabel("State of charge (%)"); ax.set_ylabel("Pack open-circuit voltage, 8S (V)")
ax.set_xlim(0, 100); ax.set_ylim(20, 34.5); ax.grid(alpha=0.25)
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_06_3_ocv.png", dpi=200, bbox_inches="tight")
