#!/usr/bin/env python3
"""Figure 9.1: the ECSS-M-ST-10-01C review sequence with the RID flow of the EOSAT-1 PDR.
Event order from ECSS-M-ST-10-01C clauses 5.3.2 and 5.5; day offsets and RID counts are the
teaching data set of EXTENSIONS_ch09 (E9-2, E9-5)."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

apply_style()
rid = json.load(open(HERE.parents[1] / "analysis" / "ch09_results.json"))["rid"]
ev = [(-7, "Prerequisite\nkey point"), (0, "Kick-off\nmeeting"), (22, "Coordination\nmeeting"),
      (35, "Collocation\nmeeting"), (37, "Review team\nclose-out"), (44, "Review authority\nmeeting")]
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.axhline(0, color=COLORS["ink"], lw=1)
for i, (d, t) in enumerate(ev):
    ax.plot(d, 0, "D", color=COLORS["accent"], ms=8, zorder=3)
    y = 0.55 if i % 2 == 0 else -0.55
    ax.annotate(t, (d, 0), (d, y), ha="center", va="center", fontsize=8.5,
                arrowprops=dict(arrowstyle="-", color=COLORS["grey"], lw=0.8))
spans = [(0, 21, 1.25, "Reviewers read the pack, write RIDs", COLORS["band"]),
         (22, 34, -1.25, "Supplier answers", COLORS["band_2"]),
         (44, 60, 1.25, "Actions tracked to closure", COLORS["band"])]
for a, b, y, t, c in spans:
    ax.add_patch(FancyBboxPatch((a, y - 0.18), b - a, 0.36, boxstyle="round,pad=0.02", fc=c, ec=COLORS["grey"], lw=0.6))
    ax.text((a + b) / 2, y, t, ha="center", va="center", fontsize=7.5)
txt = (f"RIDs raised {rid['raised']}  ->  withdrawn or rejected {rid['withdrawn']+rid['rejected']}"
       f"  ->  closed at collocation {rid['closed_at_collocation']}  ->  accepted with action {rid['with_action']}"
       f"  ->  to review authority {rid['to_board']}")
ax.text(26, -2.0, txt, ha="center", va="center", fontsize=8.5, color=COLORS["accent_2"])
ax.set_xlim(-12, 62); ax.set_ylim(-2.4, 1.8)
ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.grid(False)
ax.set_xlabel("Days from the kick-off meeting (EOSAT-1 PDR, teaching schedule)")
save(fig, "fig_d2_09_1_review_flow", HERE.parent / "out", strict=False)
