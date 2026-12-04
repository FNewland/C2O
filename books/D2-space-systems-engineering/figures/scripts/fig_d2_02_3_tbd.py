#!/usr/bin/env python3
"""Figure 2.3: TBD/TBC burn-down of the EOSAT-1 seed set from SRR to CDR (closure review per
item in analysis/ch02_requirements_metrics.py; dates from X-07)."""
import datetime as dt, pathlib, sys
import yaml
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src")); sys.path.insert(0, str(VOL / "analysis"))
from c2o_core.plotting import apply_style, COLORS
import ch02_requirements_metrics as rq
import matplotlib.pyplot as plt
apply_style()
M = rq.metrics()
ms = yaml.safe_load(open(VOL / "analysis/d2_extensions.yaml"))["milestones"]
d = [ms["SRR"], ms["PDR"], ms["CDR"]]
d = [x if isinstance(x, dt.date) else dt.date.fromisoformat(str(x)) for x in d]
tbd = [sum(1 for r in rq.REQS if r["tbd"] == "TBD" and (r["tbd_close"] == "open" or ["SRR", "PDR", "CDR"].index(r["tbd_close"]) > i)) for i in range(3)]
tbc = [sum(1 for r in rq.REQS if r["tbd"] == "TBC" and (r["tbd_close"] == "open" or ["SRR", "PDR", "CDR"].index(r["tbd_close"]) > i)) for i in range(3)]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.step(d, [a + b for a, b in zip(tbd, tbc)], where="post", color=COLORS["accent"], label="TBD + TBC open")
ax.step(d, tbd, where="post", color=COLORS["accent_2"], ls="--", label="TBD open")
for x, y, n in zip(d, [a + b for a, b in zip(tbd, tbc)], ["SRR", "PDR", "CDR"]):
    ax.annotate(f"{n}: {y}", (x, y), textcoords="offset points", xytext=(4, 6), fontsize=9)
ax.set_ylabel("Open items"); ax.set_ylim(0, 11); ax.legend(loc="upper right")
fig.autofmt_xdate()
fig.savefig(VOL / "figures/out/fig_d2_02_3_tbd.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_02_3_tbd.png", tbd, tbc)
