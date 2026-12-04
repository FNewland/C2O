#!/usr/bin/env python3
"""Figure 14.1: EOSAT-1 hand-over timeline from AR to MCR, with the SE products handed to
operations at each review and the ISED notice window. Data: analysis/ch14_results.json, X-07."""
import datetime as dt
import json
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 7.5})
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = BASE / "figures" / "out" / "fig_d2_14_1_handover.png"
ms = {k: dt.date.fromisoformat(str(v)) for k, v in yaml.safe_load(open(BASE / "analysis" / "d2_extensions.yaml"))["milestones"].items()}
h = json.load(open(BASE / "analysis" / "ch14_results.json"))["handover"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.4), dpi=200, gridspec_kw={"width_ratios": [1.15, 1]})
# left: AR to CRR (2026)
items = [("AR", "as-built baseline,\nFCA/PCA, VCD"), ("ORR", "cards validated,\nteam certified"),
         ("FRR", "ops products\nfrozen"), ("LRR", "final poll"), ("T0", "launch\n2026-08-20"),
         ("CRR", "commissioning\nbaselines")]
for i, (k, t) in enumerate(items):
    d = ms[k]
    a1.plot([d, d], [0, 0.8 + (i % 3) * 0.9], color="#0072B2", lw=0.8)
    a1.plot(d, 0, "o", color="#0072B2", ms=4)
    a1.text(d, 0.85 + (i % 3) * 0.9, f"{k}\n{t}", ha="center", va="bottom", fontsize=6.5)
a1.axhline(0, color="#444444", lw=0.8)
a1.set_xlim(dt.date(2026, 4, 20), dt.date(2026, 10, 10)); a1.set_ylim(-0.3, 4.0)
a1.set_yticks([]); a1.spines[["top", "right", "left"]].set_visible(False)
a1.set_title("Transition to operations, 2026", fontsize=8)
for lbl in a1.get_xticklabels():
    lbl.set_rotation(30); lbl.set_ha("right")
# right: end of life, 2028
notice = dt.date.fromisoformat(h["ised_notice_latest"]); decom = dt.date.fromisoformat(h["decommissioning"])
rep = dt.date.fromisoformat(h["final_report_due"])
ev = [(notice, "ISED notice\n(latest)", "#D55E00"), (ms["ELR"], "ELR", "#0072B2"),
      (decom, "last\nemission", "#0072B2"), (ms["MCR"], "MCR", "#0072B2"),
      (rep, "report\ndue", "#D55E00")]
for i, (d, t, c) in enumerate(ev):
    a2.plot([d, d], [0, 0.8 + (i % 3) * 0.9], color=c, lw=0.8)
    a2.plot(d, 0, "o", color=c, ms=4)
    a2.text(d, 0.85 + (i % 3) * 0.9, f"{t}\n{d.isoformat()}", ha="center", va="bottom", fontsize=6.3)
a2.axvspan(notice, ms["ELR"], color="#D55E00", alpha=0.10)
a2.text(notice + (ms["ELR"] - notice) / 2, -0.25, f"{h['notice_before_ELR_days']} d: notice precedes the ELR", ha="center", fontsize=6.2, color="#D55E00")
a2.axhline(0, color="#444444", lw=0.8)
a2.set_xlim(dt.date(2028, 2, 1), dt.date(2028, 12, 15)); a2.set_ylim(-0.4, 4.0)
a2.set_yticks([]); a2.spines[["top", "right", "left"]].set_visible(False)
a2.set_title("End of life, 2028", fontsize=8)
for lbl in a2.get_xticklabels():
    lbl.set_rotation(30); lbl.set_ha("right")
fig.tight_layout()
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
