"""Fig. 15.4: the replay timeline, 1957-2026: catalogued objects in orbit by class at the end of
each year (survivor-and-history reconstruction from catalogue launch and decay dates), and
launches and re-entries per year. Data: Orrery live snapshot, 13 Nov 2026 (replay timeline,
frozen in ch15_replay_data.json)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
d = json.load(open(os.path.join(HERE, "ch15_replay_data.json")))
yr = np.array([int(p[:4]) for p in d["periods"]])
cls = [("payload_active", "active payloads", "#0072B2", None), ("payload_inactive", "inactive payloads", "#56B4E9", "..."),
       ("rocket_body", "rocket bodies", "#E69F00", "///"), ("debris", "debris", "#D55E00", "xx")]
fig, ax = plt.subplots(2, 1, figsize=(6.5, 4.0), constrained_layout=True, sharex=True, gridspec_kw={"height_ratios": [2, 1]})
base = np.zeros(len(yr))
for key, lab, col, h in cls:
    v = np.array(d["counts"][key], float) / 1000
    ax[0].fill_between(yr, base, base + v, color=col, alpha=0.85, hatch=h, edgecolor="white", lw=0, label=lab, step="post")
    base = base + v
ax[0].set_ylabel("objects in orbit (thousands)")
ax[0].legend(frameon=False, fontsize=8.5, loc="upper left")
for x, lab in ((2007, "FY-1C test"), (2019, "Starlink era")):
    ax[0].axvline(x, color="0.4", lw=0.7, ls=":")
    ax[0].text(x - 0.5, 33, lab, fontsize=8, ha="right", color="0.3")
ax[1].plot(yr, d["launches"], color="#009E73", lw=1.6, label="launches with a catalogued object")
ax[1].plot(yr, d["decays"], color="#CC79A7", lw=1.6, ls="--", label="catalogued re-entries")
ax[1].set_ylabel("per year")
ax[1].set_xlabel("year (2026: to 13 Nov)")
ax[1].legend(frameon=False, fontsize=8.5, loc="upper left")
fig.savefig(os.path.join(HERE, "..", "generated", "ch15_replay.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)