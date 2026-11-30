"""Fig. 13.2: how four aggregation rules respond to one dimension D1 (others fixed). Analytic,
using the formulas in orrery/risk/core/aggregate.py."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]


def geo(v, floor):
    v = np.clip(np.asarray(v, float), floor, 10)
    return np.exp(np.mean(np.log(np.maximum(v, 1e-12)), axis=0))


def override(score, dims, thr=6.0, drop=2.0):
    top = np.max(dims, axis=0)
    return np.where(top >= thr, np.maximum(score, top - drop), score)


d1 = np.linspace(0, 10, 401)
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.8), constrained_layout=True, sharey=True)
for k, others in enumerate(([2.0, 2.0, 2.0], [5.0, 0.0, 0.0])):
    dims = np.vstack([d1] + [np.full_like(d1, o) for o in others])
    ar = dims.mean(axis=0)
    g1 = geo(dims, 1.0)
    g0 = geo(dims, 0.0)
    mo = override(g1, dims)
    a = ax[k]
    a.plot(d1, ar, color=C[2], lw=1.6, ls="-.", label="arithmetic mean")
    a.plot(d1, g0, color=C[3], lw=1.6, ls=":", label="geometric, no floor (INFORM)")
    a.plot(d1, g1, color=C[1], lw=1.6, ls="--", label="geometric, floor 1")
    a.plot(d1, mo, color=C[0], lw=2.2, label="geometric + min-override")
    for e in (2, 4, 6, 8):
        a.axhline(e, color="0.88", lw=0.7, zorder=0)
    a.set_xlabel("score of dimension $D_1$")
    a.set_title(f"({'ab'[k]}) other dimensions = {', '.join(f'{o:g}' for o in others)}", fontsize=10.5, loc="left")
    a.set_xlim(0, 10)
    a.set_ylim(0, 10)
ax[0].set_ylabel("composite score")
for y, w in ((1, "Healthy"), (3, "Watch"), (5, "Strained"), (7, "Severe"), (9, "Critical")):
    ax[1].text(10.2, y, w, fontsize=8, va="center", color="0.35")
ax[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.savefig("figures/generated/ch13_aggregation.pdf", metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)