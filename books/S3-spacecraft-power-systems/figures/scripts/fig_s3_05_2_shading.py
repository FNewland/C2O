#!/usr/bin/env python3
"""Fig. 5.2 -- 18-cell string I-V and P-V at 65 C BOL with one cell at 50 % illumination,
with and without bypass diodes. Data: analysis/out/ch05_string_design.json (ch05_string_design.py)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
c = json.loads((VOL / "analysis/out/ch05_string_design.json").read_text())["curves"]
style = {"healthy": ("#1f1f1f", "-", "all cells lit"),
         "shade50_bypass": ("#1f4e79", "-", "one cell at 50 %, bypass diodes"),
         "shade50_nobypass": ("#c55a11", "--", "one cell at 50 %, no bypass diodes")}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6))
for k, (col, ls, lab) in style.items():
    V, I = np.array(c[k]["V"]), np.array(c[k]["I"])
    m = V > 0
    a1.plot(V[m], I[m], color=col, ls=ls, lw=1.5, label=lab)
    a2.plot(V[m], V[m] * I[m], color=col, ls=ls, lw=1.5, label=lab)
for a in (a1, a2):
    a.set_xlabel("String voltage (V)"); a.set_xlim(0, 46); a.grid(alpha=0.25)
a1.set_ylabel("String current (A)"); a1.set_ylim(0, 0.6)
a2.set_ylabel("String power (W)"); a2.set_ylim(0, 22)
a2.axvline(36.12, color="#6e6e6e", lw=0.8, ls=":")
a2.text(35.6, 1.0, "buck minimum\n36.1 V", ha="right", fontsize=7.5, color="#6e6e6e")
a1.legend(frameon=False, fontsize=7.5, loc="lower left")
fig.tight_layout()
fig.savefig(VOL / "figures/out/fig_s3_05_2_shading.png", dpi=200, bbox_inches="tight")
