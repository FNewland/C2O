#!/usr/bin/env python3
"""Fig. 6.2 -- measured voltage response of NASA PCoE cell B0005 against the equivalent circuit:
start of a 2 A discharge (Re + Rct from EIS) and relaxation after cut-off (R0 + 1 RC fit).
Data: analysis/out/ch06_cell_fit.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch06_cell_fit.json").read_text())
c, n = d["curves"], d["numbers"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.5))
a1.plot(c["start"]["t"], c["start"]["v"], "o", color="#1f1f1f", ms=4, label="measured (18 s samples)")
a1.plot(c["start"]["tm"], c["start"]["model"], "-", color="#1f4e79", lw=1.2,
        label="ECM: step I (Re + Rct) from EIS + OCV slope")
a1.set_xlabel("Time from load step (s)"); a1.set_ylabel("Terminal voltage (V)"); a1.grid(alpha=0.25)
a1.set_title("Start of 2 A discharge, full charge", fontsize=9)
a1.legend(frameon=False, fontsize=7.2)
a2.plot(c["relax"]["t"], c["relax"]["v"], "o", color="#1f1f1f", ms=4, label="measured")
a2.plot(c["relax"]["t"], c["relax"]["fit"], "-", color="#1f4e79", lw=1.2,
        label=f"R0 + RC fit, τ = {n['relax_tau_s']['value']:.0f} s")
a2.set_xlabel("Time after cut-off (s)"); a2.set_ylabel("Terminal voltage (V)"); a2.grid(alpha=0.25)
a2.set_title("Relaxation after discharge to 2.7 V", fontsize=9)
a2.legend(frameon=False, fontsize=7.2, loc="lower right")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_06_2_ecm.png", dpi=200, bbox_inches="tight")
