#!/usr/bin/env python3
"""Fig 10.2 -- simplified environmental index of an EOSAT-1-like mission vs operating
altitude, abandoned and with disposal to a 390 km perigee at P_d = 0.90 and 0.99, relative to
EOSAT-1 at 513 km with P_d = 0.92. Constant flux; consequence = fragment residual lifetime
(B_f = 10 kg/m2), 200-year horizon. Data: analysis/ch10_footprint.out.json (F3)."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "figures" / "out" / "fig_l2_10_1_index.png"
F = json.load(open(ROOT / "analysis" / "ch10_footprint.out.json"))["results"]["F3"]
h = np.array(F["map_altitudes_km"]); In = np.array(F["map_I_natural"]); Id = np.array(F["map_I_disposal"])
ref = F["map_I_ref_EOSAT1_Pd0p92"]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8.5, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.semilogy(h, In / ref, "-o", color="#6e6e6e", ms=3, label="abandoned (P_d = 0)")
for pd, c in ((0.90, "#c55a11"), (0.99, "#1f4e79")):
    ax.semilogy(h, (pd * Id + (1 - pd) * In) / ref, "-o", color=c, ms=3, label=f"disposal, P_d = {pd:.2f}")
ax.semilogy(h, Id / ref, "--", color="#2e7d32", lw=1, label="disposal, P_d = 1")
ax.axvline(513, color="k", lw=0.7, ls=":", ymax=0.35); ax.axhline(1, color="k", lw=0.7, ls=":")
ax.text(518, 0.45, "EOSAT-1 (513 km)", fontsize=7.5)
ax.set_xlabel("operating altitude (km)"); ax.set_ylabel("index relative to EOSAT-1 baseline")
ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, 1.0))
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
