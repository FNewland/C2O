#!/usr/bin/env python3
"""Figure 13.3: approach to the 0.1 C/h thermal-balance criterion from a 5 K offset: full network
(numerical) and the slowest-mode closed form. Data: analysis/ch13_stabilisation.json. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

apply_style()
A = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)

d = json.loads((A / "ch13_stabilisation.json").read_text())
h = np.array(d["numerical"]["history_h_maxrate_maxdT"])
tau1 = d["closed_form"]["tau1_s"] / 3600
tt = np.linspace(0, 14, 400)
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.semilogy(h[:, 0], h[:, 1], color=COLORS["accent"], lw=1.6, label="network, fastest-changing sensor")
ax.semilogy(tt, 5.0 / tau1 * np.exp(-tt / tau1), color=COLORS["accent_2"], ls="--",
            label=f"slowest mode alone, tau = {tau1:.2f} h")
ax.axhline(0.1, color=COLORS["ink"], lw=0.8)
ax.text(13.8, 0.11, "GEVS 2.6.4.2.5: 0.1 °C/h", ha="right", fontsize=8)
th = d["numerical"]["t_star_h"]
ax.axvline(th, color=COLORS["grey"], lw=0.8, ls=":")
ax.text(th + 0.15, 3, f"criterion met\nat {th:.2f} h", fontsize=8)
ax.axvspan(th, th + 4, color=COLORS["band"], lw=0)
ax.text(th + 2, 0.02, "4 h hold", ha="center", fontsize=8)
ax.set_xlim(0, 14); ax.set_ylim(0.005, 50)
ax.set_xlabel("Time after the step (h)")
ax.set_ylabel("Largest sensor rate (°C/h)")
ax.set_title("Thermal-balance hot case: approach to stability")
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "fig_S2_13_3_stability.png", dpi=200)
print(OUT / "fig_S2_13_3_stability.png")
