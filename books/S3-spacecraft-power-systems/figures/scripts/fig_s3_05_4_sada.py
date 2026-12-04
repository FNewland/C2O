#!/usr/bin/env python3
"""Fig. 5.4 -- generation over one orbit, worst beta, 3-year EOL: SADA tracking and
seized at three shaft angles (one-sided wing cells), plus orbit average vs seize angle.
Data: analysis/out/ch05_string_loss_sada.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch05_string_loss_sada.json").read_text())
p = d["profiles"]; ph = np.array(p["phase_deg"])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.6), gridspec_kw={"width_ratios": [1.4, 1]})
for k, col, ls, lab in (("track", "#1f1f1f", "-", "tracking"),
                        ("stuck_noon", "#1f4e79", "-", "seized, normal to zenith (θ = 90°)"),
                        ("stuck_dawn", "#2e7d32", "--", "seized, normal along +X (θ = 0°)"),
                        ("stuck_midnight", "#c55a11", ":", "seized, normal to nadir (θ = −90°)")):
    a1.plot(ph, p[k], color=col, ls=ls, lw=1.4, label=lab)
a1.axhline(22.9, color="#6e6e6e", lw=0.8); a1.text(-178, 24, "nominal load 22.9 W", fontsize=7.5, color="#6e6e6e")
a1.set_xlabel("Orbit phase from noon (deg)"); a1.set_ylabel("Generation (W)")
a1.set_xlim(-180, 180); a1.set_xticks(range(-180, 181, 60)); a1.set_ylim(0, 108); a1.grid(alpha=0.25)
a1.legend(frameon=False, fontsize=7.0, loc="upper center", ncol=2)
th = np.array(d["sweep"]["theta"]); g = np.array(d["sweep"]["phys"])
a2.plot(th, g, color="#1f4e79", lw=1.5)
a2.axhline(d["gen_nominal_EOL_worst"]["value"], color="#1f1f1f", lw=0.9, ls="--")
a2.text(-175, 46.8, "tracking 45.7 W", fontsize=7.5)
a2.axhline(22.9, color="#6e6e6e", lw=0.8); a2.text(-175, 24, "load 22.9 W", fontsize=7.5, color="#6e6e6e")
a2.axhline(d["gen_body_only_EOL"]["value"], color="#c55a11", lw=0.8, ls=":")
a2.text(-175, 7.3, "body only 10.2 W", fontsize=7.5, color="#c55a11")
a2.set_xlabel("Seize angle θ (deg)"); a2.set_ylabel("Orbit-average generation (W)")
a2.set_xlim(-180, 180); a2.set_xticks(range(-180, 181, 90)); a2.set_ylim(0, 52); a2.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(VOL / "figures/out/fig_s3_05_4_sada.png", dpi=200, bbox_inches="tight")
