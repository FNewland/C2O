"""Fig. 15.1: Orrery's four environment scenarios with their parameter-and-structure fans:
(a) expected collisions per year among catalogued objects (with avoidance), (b) catalogued LEO
objects. Data: Orrery live snapshot, 13 Nov 2026 (orbits assessment forecast, frozen in
ch15_scenarios_data.json)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
STY = {"bau": ("#0072B2", "-"), "buildout": ("#D55E00", "--"), "mitigation": ("#009E73", "-."), "shock": ("#CC79A7", ":")}
d = json.load(open(os.path.join(HERE, "ch15_scenarios_data.json")))
fig, ax = plt.subplots(2, 4, figsize=(6.5, 3.9), constrained_layout=True, sharex=True, sharey="row")
for row, (key, ylab, scale) in enumerate((("rate", "collisions per year", 1.0), ("objects", "LEO objects (thousands)", 1e-3))):
    for j, s in enumerate(d[key]):
        col, ls = STY[s["key"]]
        p = s["points"]
        t = np.array([int(x["t"][:4]) + (int(x["t"][5:7]) - 1) / 12 for x in p])
        v = np.array([x["v"] for x in p]) * scale
        lo = np.array([x["lo"] for x in p]) * scale
        hi = np.array([x["hi"] for x in p]) * scale
        l5 = np.array([x["lo50"] if x["lo50"] is not None else x["v"] for x in p]) * scale
        h5 = np.array([x["hi50"] if x["hi50"] is not None else x["v"] for x in p]) * scale
        a = ax[row, j]
        a.fill_between(t, lo, hi, color=col, alpha=0.15, lw=0)
        a.fill_between(t, l5, h5, color=col, alpha=0.35, lw=0)
        a.plot(t, v, color=col, ls=ls, lw=1.8)
        if row == 0:
            a.set_title(s["label"], fontsize=9)
            a.set_yscale("log")
        a.tick_params(labelsize=7)
        if j == 0:
            a.set_ylabel(ylab, fontsize=9)
        if row == 1:
            a.set_xticks([2030, 2040])
fig.savefig(os.path.join(HERE, "..", "generated", "ch15_scenarios.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)