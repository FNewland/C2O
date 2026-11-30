"""Fig. 14.1: catalogued objects in orbit (monthly, from launch and decay dates), Theil-Sen trends
and PELT change points in the yearly net change. Data: Orrery live snapshot, 13 Nov 2026
(aggregate indicator env.objects_on_orbit). Re-reads /tmp/w4live.db when present, else the
frozen copy in ch14_trend_data.json. Uses Orrery's own trend and change-point functions."""
import json
import os
import sqlite3
import sys
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from orrery.risk.core import changepoint, trend  # noqa: E402

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]
CACHE = os.path.join(HERE, "ch14_trend_data.json")


def load():
    db = os.environ.get("W4_DB", "/tmp/w4live.db")
    if os.path.exists(db):
        c = sqlite3.connect(db)
        rows = c.execute("select time, value from indicator_points where indicator='env.objects_on_orbit' "
                         "and subject='orbits' order by time").fetchall()
        rows = [(t[:10], v) for t, v in rows]
        json.dump(rows, open(CACHE, "w"))
        return rows
    return json.load(open(CACHE))


rows = load()
t = np.array([datetime.fromisoformat(r[0]) for r in rows])
y = np.array([r[1] for r in rows], float)
ty = np.array([d.year + (d.month - 1) / 12 for d in t])
# yearly values on 1 July and net change per year
years = np.arange(1958, 2026)
yv = np.array([y[(ty >= yr + 0.5 - 1e-6)][0] for yr in years])
dy = np.diff(yv)
yrs = years[1:]
cps = changepoint.pelt(dy, model="l2")
bounds = [0] + cps + [len(dy)]
pb = changepoint.bocpd(dy, hazard=1 / 20, lag=3)

fig, ax = plt.subplots(2, 1, figsize=(6.5, 4.6), constrained_layout=True, sharex=True)
ax[0].plot(ty, y / 1000, color="0.25", lw=1.4, label="objects in orbit (monthly)")
for (a, b), col, ls in (((2005, 2015), C[0], "--"), ((2016, 2026), C[1], "-.")):
    m = (ty >= a) & (ty < b + 1)
    s, lo, hi = trend.theil_sen(ty[m] - a, y[m])
    p = trend.mann_kendall(y[m][::12])
    med = np.median(y[m] - s * (ty[m] - a))
    xx = np.array([a, b + 1])
    ax[0].plot(xx, (med + s * (xx - a)) / 1000, color=col, lw=2.2, ls=ls,
               label=f"Theil-Sen {a}-{b}: {s:,.0f}/yr (90 %: {lo:,.0f}-{hi:,.0f})")
    print(a, b, "slope", round(s), round(lo), round(hi), "MK p (annual)", p)
ax[0].set_ylabel("objects (thousands)")
ax[0].legend(frameon=False, fontsize=8.5, loc="upper left")
ax[1].bar(yrs, dy / 1000, color=C[2], width=0.8, label="net change per year")
for k in range(len(bounds) - 1):
    seg = slice(bounds[k], bounds[k + 1])
    ax[1].plot([yrs[seg][0] - 0.4, yrs[seg][-1] + 0.4], [dy[seg].mean() / 1000] * 2, color=C[1], lw=2)
for cp in cps:
    ax[1].axvline(yrs[cp] - 0.5, color=C[1], lw=0.8, ls=":")
    print("PELT change point at", yrs[cp], "mean before/after", )
ax[1].plot([], [], color=C[1], lw=2, label="PELT segment means")
ax2 = ax[1].inset_axes([0.02, 0.45, 0.35, 0.45])
ax2.plot(yrs, pb, color=C[3], lw=1.2)
ax2.set_title("BOCPD change probability", fontsize=8)
ax2.tick_params(labelsize=6)
ax2.set_ylim(0, 1)
ax[1].set_ylabel("net change (thousands/yr)")
ax[1].set_xlabel("year")
ax[1].legend(frameon=False, fontsize=8.5, loc="upper center")
fig.savefig(os.path.join(HERE, "..", "generated", "ch14_trend.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)
print("cps", [int(yrs[c]) for c in cps], "bocpd>0.5", [int(a) for a, p in zip(yrs, pb) if p > 0.5])
for k in range(len(bounds) - 1):
    seg = slice(bounds[k], bounds[k + 1]); print(yrs[seg][0], yrs[seg][-1], round(dy[seg].mean()))
