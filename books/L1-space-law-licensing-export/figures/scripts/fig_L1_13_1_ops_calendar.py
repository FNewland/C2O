#!/usr/bin/env python3
"""Figure 13.1: licence obligations over the EOSAT-1 mission timeline, by authority.
Data: analysis/ch13_ops_calendar.json (events)."""
import datetime as dt
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _p in list(Path(__file__).resolve().parents[4].glob("design/docs/assets/fonts/Montserrat-*.ttf")) + list(Path.home().glob(".fonts/Montserrat-*.ttf")):
    font_manager.fontManager.addfont(str(_p))
import matplotlib.dates as mdates

V = Path(__file__).resolve().parents[2]
c = json.loads((V / "analysis" / "ch13_ops_calendar.json").read_text())
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "figure.facecolor": "white"})
lanes = {"ISED": 4, "RSSSA": 3, "ITU": 2, "UN": 2, "milestone": 1, "prediction": 0}
names = {4: "ISED licence", 3: "RSSSA licence", 2: "ITU / UN", 1: "Programme", 0: "Re-entry prediction"}
cols = {4: "#1f4e79", 3: "#2e7d32", 2: "#6a3d9a", 1: "0.35", 0: "#c55a11"}
short = {
    "ISED licence switched from pre-operational to operational": "operational licence (T-60 d)",
    "RSSSA proposed-launch report (window, site, azimuth, vehicle, debris areas)": "launch report (T-45 d)",
    "Launch and bringing into use (T-0)": "T-0",
    "Commissioning complete; system operational [A1]": "operational",
    "RSSSA report: satellite operational (launch, nodal period, i, apogee, perigee, performance deltas)": "21-day report",
    "End-of-life planning decision [A3]": "EOL decision",
    "ISED notice of decommissioning / de-orbit": "6-month notice",
    "RSSSA notice of decision to discontinue operation": "notice of discontinuation",
    "End of operational life; five-year clock starts": "end of operational life",
    "End-of-life review (D2 schedule)": "",
    "Decommissioning: last emission (EOL-002) [A4]": "last emission",
    "Mission close-out review (D2 schedule)": "MCR",
    "ISED final debris-mitigation report": "final report (60 d)",
    "Earliest RSSSA notice of raw-data disposal for the last scenes": "raw-data notice",
    "RSSSA command records may be discarded (last commands + 1 year)": "",
    "Earliest disposal of the last raw data": "raw data may go",
    "Predicted re-entry, mean solar activity": "mean",
    "Predicted re-entry, solar minimum": "solar min.",
    "Notice of removal to ISED; date to the registry for the UN register (Art. IV(3))": "removal notice; UN register",
    "Five-year limit: re-entry no later than": "5-year limit",
}
fig, ax = plt.subplots(figsize=(6.6, 3.4))
used = {}
for i, e in enumerate(c["events"], start=1):
    lane = lanes[e["kind"]]
    x = dt.date.fromisoformat(e["date"])
    ax.plot([x], [lane], "o", ms=4.5, color=cols[lane])
    placed = used.setdefault(lane, [])
    busy = {lv for (xx, lv) in placed if abs((x - xx).days) < 110}
    n = min(k for k in range(10) if k not in busy)
    placed.append((x, n))
    ax.text(x, lane + 0.22 + 0.27 * n, str(i), fontsize=7, color=cols[lane], ha="center", va="bottom")
ax.axvspan(dt.date.fromisoformat(c["EOO"]), dt.date.fromisoformat(c["five_year_limit"]), color="#c55a11", alpha=0.07)
ax.text(dt.date.fromisoformat(c["EOO"]) + dt.timedelta(days=40), -0.55, "five-year disposal window (D10)", fontsize=7, color="#c55a11")
ax.set_yticks(list(names)); ax.set_yticklabels([names[k] for k in names])
ax.tick_params(axis="y", length=0)
ax.set_ylim(-0.8, 5.6)
ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_xlim(dt.date(2026, 4, 1), dt.date(2034, 3, 1))
ax.grid(axis="x", color="0.9", lw=0.6)
fig.tight_layout()
out = V / "figures" / "out" / "fig_L1_13_1_ops_calendar.png"
fig.savefig(out, dpi=200)
print(out)
