#!/usr/bin/env python3
"""Fig. 5.3 -- required tracked-wing area (both wings) vs orbit-average load for EOSAT-1's
body faces, by beta, EOL and BOL. Data: analysis/out/ch05_inverse_sizing.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch05_inverse_sizing.json").read_text())
n = d["nomograph"]; L = np.array(n["loads"])
cols = {"0": "#1f1f1f", "20.6": "#1f4e79", "30.7": "#c55a11", "45": "#2e7d32", "60": "#6a1b9a"}
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for key, s in n["series"].items():
    beta, life = key.split("_")
    ax.plot(L, s["A"], color=cols[beta], ls="-" if life == "EOL" else "--", lw=1.3,
            label=f"|β| = {beta}°, f = {s['f']:.3f}" if life == "EOL" else None)
ax.axhline(0.240, color="#6e6e6e", lw=0.8)
ax.text(11, 0.247, "EOSAT-1 configured 0.240 m$^2$", fontsize=7.5, color="#6e6e6e")
for k, mk in (("worst_beta_nominal", "o"), ("worst_beta_nominal_imaging", "s")):
    ax.plot([22.9 if "imaging" not in k else 26.5], [d[f"A_wing_req_{k}"]["value"]], mk, color="#c55a11", ms=5)
ax.annotate("nominal 22.9 W", (22.9, d["A_wing_req_worst_beta_nominal"]["value"]), (14, 0.15), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate("imaging 26.5 W", (26.5, d["A_wing_req_worst_beta_nominal_imaging"]["value"]), (30, 0.06), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.set_xlabel("Orbit-average load (W)"); ax.set_ylabel("Required wing area, both wings (m$^2$)")
ax.set_xlim(10, 60); ax.set_ylim(0, 0.45); ax.grid(alpha=0.25)
ax.legend(frameon=False, fontsize=7.5, title="solid EOL, dashed BOL", title_fontsize=7.5, loc="upper left")
fig.tight_layout()
fig.savefig(VOL / "figures/out/fig_s3_05_3_nomograph.png", dpi=200, bbox_inches="tight")
