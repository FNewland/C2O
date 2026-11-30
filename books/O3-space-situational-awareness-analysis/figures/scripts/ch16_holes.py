"""Fig. 16.1: (a) what the public catalogue sees against ESA's modelled population by size;
(b) Orrery's hindcast of LEO catalogued objects from 2015 to 2026.
Sources: ESA Space Debris Office, 'Space debris by the numbers' (DISCOSweb statistics, updated
2 Nov 2026; MASTER-8 reference population 02/2026); Orrery live snapshot, 13 Nov 2026 (public
catalogue in orbit; orbits assessment hindcast). Values frozen below."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"]
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.9), constrained_layout=True, gridspec_kw={"width_ratios": [1.5, 1]})
labels = ["Orrery\npublic\ncatalogue", "ESA\ntracked,\ncatalogued", "ESA model\n> 10 cm",
          "ESA model\n1-10 cm", "ESA model\n1 mm-1 cm"]
vals = [36599, 47390, 68450, 1.5e6, 230e6]
cols = [C[0], C[0], C[1], C[1], C[1]]
hat = [None, None, "////", "////", "////"]
x = np.arange(len(vals))
for xi, v, c, h in zip(x, vals, cols, hat):
    ax[0].bar(xi, v, color=c, hatch=h, edgecolor="white", width=0.65)
    ax[0].text(xi, v * 1.4, f"{v:,.0f}" if v < 1e6 else f"{v / 1e6:,.1f} M", ha="center", fontsize=8.5)
ax[0].set_yscale("log")
ax[0].set_ylim(1e4, 2e9)
ax[0].set_xticks(x)
ax[0].set_xticklabels(labels, fontsize=7)
ax[0].set_ylabel("objects in Earth orbit")
ax[0].set_title("(a) seen vs modelled", fontsize=10.5, loc="left")
from matplotlib.patches import Patch
ax[0].legend(handles=[Patch(facecolor=C[0], label="observed (catalogues)"),
                      Patch(facecolor=C[1], hatch="////", edgecolor="white", label="modelled (MASTER-8)")],
             frameon=False, fontsize=8, loc="upper left")
hv = [11247, 12975, 28655]
hl = ["2015 start\n(survivors)", "2026\nhindcast", "2026\ncatalogued"]
hc = [C[2], C[3], C[0]]
for i, (v, c) in enumerate(zip(hv, hc)):
    ax[1].bar(i, v / 1000, color=c, width=0.6, hatch="xx" if i == 1 else None, edgecolor="white")
    ax[1].text(i, v / 1000 + 0.6, f"{v:,}", ha="center", fontsize=8.5)
ax[1].set_xticks(range(3))
ax[1].set_xticklabels(hl, fontsize=8)
ax[1].set_ylabel("LEO objects (thousands)")
ax[1].set_ylim(0, 33)
ax[1].set_title("(b) hindcast: ratio 0.45", fontsize=10.5, loc="left")
fig.savefig(os.path.join(HERE, "..", "generated", "ch16_holes.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)