"""Fig. 13.4: Orrery's collision-rate indicator relative to its 2014 goalpost, with the raw and
coverage-corrected survivor reconstructions. Data: Orrery live snapshot, 13 Nov 2026 (yearly
aggregates, frozen below; the script re-reads them from /tmp/w4live.db when present)."""
import json
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]
FROZEN = [(2005, .1789, .0994, .3219, .556), (2006, .1840, .1004, .3372, .546), (2007, .1888, .1028, .3470, .544),
          (2008, .1888, .1045, .3409, .554), (2009, .1875, .1059, .3321, .565), (2010, .1918, .1091, .3372, .569),
          (2011, .1914, .1106, .3312, .578), (2012, .1951, .1137, .3345, .583), (2013, .1966, .1162, .3327, .591),
          (2014, .1991, .1205, .3291, .605), (2015, .1990, .1234, .3211, .620), (2016, .2001, .1253, .3196, .626),
          (2017, .2037, .1280, .3242, .628), (2018, .2102, .1325, .3335, .631), (2019, .2196, .1368, .3526, .623),
          (2020, .2274, .1407, .3676, .619), (2021, .2421, .1476, .3973, .609), (2022, .2491, .1622, .3827, .651),
          (2023, .3020, .2149, .4242, .712), (2024, .4319, .3288, .5672, .761), (2025, .6996, .5848, .8371, .836),
          (2026.87, 1.5986, None, None, .898)]


def rows():
    db = os.environ.get("W4_DB", "/tmp/w4live.db")
    if not os.path.exists(db):
        return FROZEN
    try:
        c = sqlite3.connect(db)
        out = []
        for t, v, b in c.execute("select time, value, body from indicator_points where indicator='env.collision_rate' "
                                 "and subject='orbits' order by time"):
            j = json.loads(b)
            yr = int(t[:4]) + (int(t[5:7]) - 1) / 12 + (int(t[8:10]) - 1) / 365
            out.append((yr, v, j.get("lower"), j.get("upper"), (j.get("components") or {}).get("coverage")))
        return out or FROZEN
    except Exception:
        return FROZEN


R = rows()
ref = [r for r in R if int(r[0]) == 2014][0][1]
t = np.array([r[0] for r in R if r[2] is not None])
v = np.array([r[1] for r in R if r[2] is not None]) / ref
lo = np.array([r[2] for r in R if r[2] is not None]) / ref
hi = np.array([r[3] for r in R if r[2] is not None]) / ref
cur = [r for r in R if r[2] is None][-1]
fig, ax = plt.subplots(figsize=(6.5, 2.8), constrained_layout=True)
ax.fill_between(t, lo, hi, color=C[0], alpha=0.18, lw=0, label="raw (low) to coverage-corrected (high)")
ax.plot(t, v, "o-", color=C[0], ms=3.5, lw=1.6, label="survivor reconstruction (geometric mean)")
ax.plot([cur[0]], [cur[1] / ref], "s", color=C[1], ms=7, label="current catalogue (different basis)")
ax.axhline(1, color="0.5", lw=0.8, ls=":")
ax.axhline(10, color="0.5", lw=0.8, ls=":")
ax.text(2005.2, 1.08, "good goalpost (2014 = 1)", fontsize=8.5, color="0.3")
ax.text(2005.2, 10.8, "bad goalpost (10 x 2014)", fontsize=8.5, color="0.3")
ax.set_yscale("log")
ax.set_ylim(0.4, 16)
ax.set_xlabel("year (1 July of each year; last point 13 Nov 2026)")
ax.set_ylabel("collision rate / 2014 value")
ax.legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0.0, 0.92))
fig.savefig("figures/generated/ch13_reference_ratio.pdf", metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)