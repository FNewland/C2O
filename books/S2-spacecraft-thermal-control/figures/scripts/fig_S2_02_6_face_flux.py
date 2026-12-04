#!/usr/bin/env python3
"""Figure 2.6: net absorbed heat on each EOSAT-1 body face around one orbit, beta -31.2 deg, nominal environment.

Data: analysis/ch02_orbit_flux.json. Output: figures/out/fig_S2_02_6_face_flux.png. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    print(p)


d = json.loads((AN / "ch02_orbit_flux.json").read_text())["arrays_beta-31.2"]
u = np.array(d["u_deg"])
lit = np.array(d["lit"])
fig, ax = plt.subplots(figsize=(8.5, 4))
dark = np.where(lit == 0)[0]
ax.axvspan(u[dark[0]], u[dark[-1]], color=COLORS["grey_light"], alpha=0.5, label="eclipse")
for k, (node, lab) in enumerate((("panel_px", "+X (velocity)"), ("panel_mx", "-X"), ("panel_my", "-Y (Sun side)"), ("panel_pz", "+Z zenith"),
                                  ("panel_mz", "-Z nadir radiator"), ("panel_py", "+Y (never sunlit)"))):
    ax.plot(u, d[node], color=SERIES[k], label=lab)
ax2 = ax.twinx()
ax2.plot(u, d["total"], color=COLORS["ink"], lw=1, ls="--", label="body total (right)")
ax2.set_ylabel("Body total (W)")
ax2.spines["right"].set_visible(True)
ax2.grid(False)
ax.set_xlabel("Orbit phase from orbit noon (deg)")
ax.set_ylabel("Net absorbed per face (W)")
ax.set_xlim(0, 360)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=7.5, loc="upper center", ncol=3)
ax.set_ylim(0, 75)
ax2.set_ylim(0, 120)
save(fig, "fig_S2_02_6_face_flux")
