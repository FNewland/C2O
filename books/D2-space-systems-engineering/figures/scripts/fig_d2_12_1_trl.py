#!/usr/bin/env python3
"""Figure 12.1: EOSAT-1 unit TRL at SRR, PDR and CDR (X-05) against the TRL 6 threshold for
entering Phase C (NPR 7120.5F technology plan; ECSS-E-HB-11A Table 7-1)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
r = json.load(open(AN / "ch12_results.json"))["12A"]["trl"]
fig, ax = plt.subplots(figsize=(7.5, 4.3))
x = [0, 1, 2]
for (u, v), c, off in zip(r.items(), SERIES, (-0.12, -0.06, 0, 0.06, 0.12)):
    ax.plot(x, [v["SRR"] + off, v["PDR"] + off, v["CDR"] + off], "o-", color=c, label=u)
ax.axhline(6, color=COLORS["grey"], ls="--", lw=1)
ax.text(2.05, 6.05, "TRL 6", fontsize=8, color=COLORS["grey"])
ax.axvspan(0.85, 1.15, color=COLORS["band_2"], zorder=0); ax.text(1, 3.3, "Phase C entry", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(["SRR", "PDR", "CDR"]); ax.set_yticks(range(3, 10))
ax.set_ylim(3, 9.6); ax.set_ylabel("Technology readiness level"); ax.legend(fontsize=7.5, loc="lower right")
save(fig, "fig_d2_12_1_trl", HERE.parent / "out", strict=False)
