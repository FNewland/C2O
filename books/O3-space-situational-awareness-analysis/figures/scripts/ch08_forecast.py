"""Ch08: source-sink scenario fans (Orrery run_forecast, 120 Monte Carlo members, 20 years):
LEO objects and collisions per year, median and 5-95 % band for business as usual, build-out,
strong mitigation and breakup shock. Data: Orrery live snapshot, 13 Nov 2026 (aggregates in
ch08_live.json, rebuilt by ch08_extract_live.py). Run from book/: python figures/scripts/ch08_forecast.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch08_forecast.pdf"
d = json.load(open(HERE / "ch08_live.json"))["forecast"]
yrs = np.array(d["years"])
sty = {"bau": ("#000000", "-"), "buildout": ("#D55E00", "--"), "mitigation": ("#009E73", "-."), "shock": ("#0072B2", ":")}
fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.2))
for k, sc in d["scenarios"].items():
    c, ls = sty[k]
    for ax, key, sc_ in [(axs[0], "total", 1e-3), (axs[1], "rate", 1.0)]:
        q = np.array(sc[key]) * sc_
        ax.fill_between(yrs, q[0], q[4], color=c, alpha=0.10, lw=0)
        ax.plot(yrs, q[2], color=c, ls=ls, lw=1.5, label=sc["label"])
axs[0].set_ylabel("LEO objects $\\geq$10 cm (thousands)")
axs[1].set_ylabel("Collisions per year (avoidance applied)")
for ax in axs:
    ax.set_xlabel("Year")
    ax.set_xlim(yrs[0], yrs[-1])
    ax.set_ylim(bottom=0)
axs[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
