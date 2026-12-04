#!/usr/bin/env python3
"""Figure 9.1 -- Canadian launch authorisation: interim approach and Bill C-28 timeline.
Dates read from analysis/ch09_regimes.json (sources TC-2023, TC-LAUNCH-REQ, CA-C28, LOP-C28).
Output: figures/out/fig_L1_09_1_c28_timeline.png"""
import datetime as dt
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

VOL = Path(__file__).resolve().parents[2]
OUT = VOL / "figures" / "out" / "fig_L1_09_1_c28_timeline.png"
d = json.loads((VOL / "analysis" / "ch09_regimes.json").read_text())["c28"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
labels = {
    "TC_interim_approach_announced": "TC interim case-by-case\napproach announced",
    "TC_application_requirements_v0.4": "TC application\nrequirements draft v0.4",
    "C28_first_reading": "Bill C-28\nfirst reading",
    "LOP_legislative_summary": "Library of Parliament\nlegislative summary",
    "C28_second_reading_and_referral": "Second reading;\nreferred to committee",
    "as_of": "This edition\n(as of)",
}
pending = ["Committee\nstudy", "Report and\nthird reading", "Senate", "Royal Assent;\nregulations"]
fig, ax = plt.subplots(figsize=(7.6, 3.2), dpi=200)
ax.axhline(0, color="#555555", lw=1)
levels = {"TC_interim_approach_announced": 0.6, "TC_application_requirements_v0.4": -0.6,
          "C28_first_reading": 0.6, "LOP_legislative_summary": -0.55, "C28_second_reading_and_referral": -1.0}
for key, y in levels.items():
    x = dt.date.fromisoformat(d[key])
    ax.plot([x, x], [0, y * 0.75], color="#2171b5", lw=0.8)
    ax.plot(x, 0, "o", color="#2171b5", ms=5)
    ax.text(x, y, labels[key] + "\n" + x.strftime("%d %b %Y"), ha="center", va="center", fontsize=7)
xa = dt.date.fromisoformat(d["as_of"])
ax.axvline(xa, color="#d94801", lw=0.9, ls="--")
ax.text(xa, 1.12, "as of " + xa.strftime("%d %b %Y"), ha="center", fontsize=7, color="#d94801")
x0 = dt.date(2027, 4, 1)
for i, p in enumerate(pending):
    x = x0 + dt.timedelta(days=170 * i)
    ax.plot(x, 0, "o", mfc="white", mec="#999999", ms=5)
    ax.text(x, -0.45 if i % 2 else 0.45, p, ha="center", va="center", fontsize=7, color="#777777")
ax.text(dt.date(2028, 2, 1), 0.85, "still to happen (no dates set)", ha="center", fontsize=7, color="#777777", style="italic")
ax.set_ylim(-1.35, 1.25)
ax.set_xlim(dt.date(2022, 7, 1), dt.date(2029, 3, 1))
ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.get_yaxis().set_visible(False)
for s_ in ["left", "right", "top"]:
    ax.spines[s_].set_visible(False)
fig.tight_layout()
fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
