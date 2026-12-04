#!/usr/bin/env python3
"""Figure 10.2: planned risk waterfalls for R-01 (mass) and R-04 (imager TRL), E10-2."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
import datetime as dt  # noqa: E402
r = json.load(open(AN / "ch10_results.json"))["10A_waterfall"]
fig, ax = plt.subplots(figsize=(8.5, 4.2))
end = dt.date(2026, 8, 20)
for (k, steps), c in zip(r.items(), (COLORS["accent"], COLORS["accent_2"])):
    d = [dt.date.fromisoformat(s["date"]) for s in steps] + [end]
    s = [x["score"] for x in steps] + [steps[-1]["score"]]
    ax.step(d, s, where="post", color=c, lw=2, label=k + (" wet mass vs allocation" if k == "R-01" else " imager TRL"))
    for x, y in zip(d[:-1], s[:-1]):
        ax.plot(x, y, "o", color=c, ms=5)
for y0, y1, cc in ((16, 25, "#f8c9c4"), (10, 16, "#fde0c8"), (5, 10, "#fff8e1"), (0, 5, "#e8f5e9")):
    ax.axhspan(y0, y1, color=cc, zorder=0)
for m, ds in (("SRR", "2024-03-18"), ("PDR", "2024-07-15"), ("CDR", "2025-03-17"), ("QR", "2026-01-19"), ("AR", "2026-05-11")):
    x = dt.date.fromisoformat(ds); ax.axvline(x, color=COLORS["grey"], lw=0.7, ls=":")
    ax.text(x, 24, m, ha="center", fontsize=8, color=COLORS["grey"])
ax.set_ylim(0, 25.5); ax.set_ylabel("Risk score L x C"); ax.legend(loc="upper right", bbox_to_anchor=(1, 0.9))
ax.grid(False)
save(fig, "fig_d2_10_2_waterfall", HERE.parent / "out", strict=False)
