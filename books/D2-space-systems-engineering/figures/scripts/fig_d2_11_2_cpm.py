#!/usr/bin/env python3
"""Figure 11.2: EOSAT-1 Phase B-D network as a Gantt chart, critical path highlighted (ch11_cpm.py)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
r = json.load(open(AN / "ch11_results.json"))["11A_cpm"]
names = {"A": "System definition", "B": "Bus preliminary design", "C": "Imager EM design and build",
         "D": "Imager EM test", "E": "Propulsion module procurement", "F": "Bus detailed design",
         "G": "Imager detailed design", "H": "Avionics EM and FlatSat", "I": "Bus PFM units",
         "J": "Imager PFM build and test", "L": "PFM integration", "M": "Protoflight test campaign",
         "O": "Functional tests, FCA/PCA, ADP", "P": "Operations products", "S": "Operational validation"}
acts = r["acts"]
order = [k for k in ["A", "B", "C", "D", "F", "G", "H", "E", "I", "J", "L", "M", "O", "P", "S"]]
fig, ax = plt.subplots(figsize=(10, 5.6))
for i, k in enumerate(order):
    a = acts[k]; crit = abs(a["TF"]) < 1e-9
    ax.barh(i, a["dur"], left=a["ES"], color=COLORS["accent_2"] if crit else COLORS["accent"], height=0.6)
    if a["TF"] > 0:
        ax.barh(i, a["TF"], left=a["EF"], color="none", edgecolor=COLORS["grey"], hatch="///", height=0.6, lw=0.5)
ax.set_yticks(range(len(order))); ax.set_yticklabels([names[k] for k in order], fontsize=8); ax.invert_yaxis()
for m in ("SRR", "PDR", "CDR", "QR", "AR"):
    x = acts[m]["EF"]; ax.axvline(x, color=COLORS["grey"], lw=0.7, ls=":")
    ax.text(x, -1.0, m, ha="center", fontsize=8)
ax.axvspan(acts["AR"]["EF"], r["deliver_req_wk"], color=COLORS["band_2"], zorder=0)
ax.text((acts["AR"]["EF"] + r["deliver_req_wk"]) / 2, len(order) - 0.2, "schedule\nmargin", ha="center", fontsize=7.5)
ax.axvline(r["t0_wk"], color=COLORS["ink"], lw=1); ax.text(r["t0_wk"], -1.0, "T0", ha="center", fontsize=8)
ax.set_xlabel("Weeks from Phase B kick-off (8 January 2024)"); ax.set_xlim(0, 140)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=COLORS["accent_2"], label="critical"), Patch(color=COLORS["accent"], label="with float"),
                   Patch(fc="white", ec=COLORS["grey"], hatch="///", label="total float")], loc="lower left", fontsize=8); ax.grid(axis="y", visible=False)
save(fig, "fig_d2_11_2_cpm", HERE.parent / "out", strict=False)
