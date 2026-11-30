"""Fig. 13.3: country 'risk faced' scores with Monte Carlo sensitivity intervals and rank intervals.
Data: Orrery live snapshot, 13 Nov 2026 (aggregates of the assets tier league table).
Reads the cached league table from a COPY of the snapshot database (default /tmp/w4live.db);
falls back to the values frozen below if the database is absent, so the figure is deterministic."""
import json
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]
FROZEN = [  # key, objects, score, lo, hi, rank_lo, rank_hi, rank_median
    ("US", 18559, 7.57, 3.317, 6.889, 1, 24, 13), ("UKR", 7, 7.096, 5.73, 7.591, 1, 7, 2),
    ("SWTZ", 7, 7.052, 4.402, 7.326, 2, 5, 2), ("GREC", 22, 6.959, 3.734, 6.247, 3, 21, 13),
    ("DEN", 10, 6.86, 3.275, 6.294, 5, 20, 12), ("TBD", 280, 6.694, 4.864, 7.527, 1, 6, 2),
    ("BEL", 14, 6.656, 3.912, 6.821, 3, 8, 4), ("ARGN", 37, 6.602, 3.543, 6.142, 6, 16, 11),
    ("POL", 15, 6.46, 3.832, 6.298, 5, 14, 7), ("SPN", 63, 6.401, 3.355, 5.843, 10, 19, 15),
    ("LUXE", 12, 6.295, 3.822, 6.668, 4, 11, 6), ("IT", 101, 6.204, 3.757, 6.219, 7, 12, 8),
    ("FIN", 30, 6.198, 3.153, 6.242, 6, 22, 14), ("EGYP", 12, 5.991, 3.565, 5.951, 5, 21, 14),
    ("TURK", 45, 5.85, 3.533, 5.656, 10, 23, 17), ("ALG", 7, 5.767, 2.897, 4.915, 16, 39, 31),
    ("FR", 645, 5.612, 3.579, 5.895, 9, 17, 12), ("BGR", 7, 5.592, 2.879, 5.263, 18, 30, 26),
    ("CA", 83, 5.575, 2.922, 5.416, 19, 26, 22), ("BRAZ", 31, 5.558, 2.499, 5.164, 20, 39, 33)]


def rows():
    db = os.environ.get("W4_DB", "/tmp/w4live.db")
    if not os.path.exists(db):
        return FROZEN
    try:
        c = sqlite3.connect(db)
        r = c.execute("select body from assessments where tier='assets_data' and subject='groups:country'").fetchone()
        b = json.loads(r[0])["body"]
        b = json.loads(b) if isinstance(b, str) else b
        return [(x["key"], x["objects_in_orbit"], x["score"], x["score_lo"], x["score_hi"], x["rank_lo"],
                 x["rank_hi"], x["rank_median"]) for x in b["rows"][:20]]
    except Exception:
        return FROZEN


R = rows()
y = np.arange(len(R))[::-1]
fig, ax = plt.subplots(1, 2, figsize=(6.5, 4.0), constrained_layout=True, sharey=True,
                       gridspec_kw={"width_ratios": [1.1, 1]})
for yi, (k, n, s, lo, hi, rl, rh, rm) in zip(y, R):
    ax[0].plot([lo, hi], [yi, yi], color=C[0], lw=2.2, solid_capstyle="round")
    ax[0].plot([s], [yi], "D", color=C[1], ms=5, zorder=3)
    ax[1].plot([rl, rh], [yi, yi], color=C[2], lw=2.2, solid_capstyle="round")
    ax[1].plot([rm], [yi], "o", color="0.15", ms=4, zorder=3)
ax[0].set_yticks(y)
ax[0].set_yticklabels([f"{r[0]} (n={r[1]:,})" for r in R], fontsize=8.5)
ax[0].set_xlabel("risk-faced score (0-10)")
ax[0].plot([], [], "D", color=C[1], label="reported score (with min-override)")
ax[0].plot([], [], color=C[0], lw=2.2, label="5-95 % over modelling choices")
ax[0].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, -0.2))
ax[0].set_xlim(2, 8.2)
ax[1].set_xlabel("rank (1 = most at risk)")
ax[1].plot([], [], color=C[2], lw=2.2, label="5-95 % rank interval")
ax[1].plot([], [], "o", color="0.15", label="median rank")
ax[1].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, -0.2))
fig.savefig("figures/generated/ch13_rank_intervals.pdf", metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)