"""Ch06: distributions of the collision-probability numbers held by Orrery, by source:
Orrery's own screening (Pc from GP orbits and the empirical error model; diluted events
shaded), CelesTrak SOCRATES maximum possible Pc, and Space-Track public CDMs. Data: Orrery
live snapshot, 13 Nov 2026 (ch06_live.json). Run from book/: python figures/scripts/ch06_pc_hist.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch06_pc_hist.pdf"
d = json.load(open(HERE / "ch06_live.json"))
b = np.array(d["logbins"])
c = 0.5 * (b[:-1] + b[1:])
s = d["sources"]
fig, axs = plt.subplots(3, 1, figsize=(6.5, 5.4), sharex=True)
o = s["orrery"]
axs[0].bar(c, o["hist_pc"], width=0.25, color="#0072B2", edgecolor="k", lw=0.3, label="Pc (all)")
axs[0].bar(c, o["hist_pc_diluted"], width=0.25, color="#E69F00", hatch="//", edgecolor="k", lw=0.3, label="of which diluted")
axs[0].set_title(f"Orrery screening, next 7 days ({o['events']:,} events)", fontsize=10.5)
axs[1].bar(c, s["socrates"]["hist_max_pc"], width=0.25, color="#999999", edgecolor="k", lw=0.3, label="maximum possible Pc")
axs[1].set_title(f"CelesTrak SOCRATES ({s['socrates']['events']:,} events)", fontsize=10.5)
axs[2].bar(c, s["spacetrack_cdm"]["hist_pc"], width=0.25, color="#D55E00", edgecolor="k", lw=0.3, label="Pc")
axs[2].set_title(f"Space-Track public CDMs ({s['spacetrack_cdm']['events']:,} events)", fontsize=10.5)
for ax in axs:
    ax.axvline(-4, color="k", lw=0.8, ls="--")
    ax.axvline(np.log10(3e-7), color="k", lw=0.8, ls=":")
    ax.set_ylabel("Events")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
axs[0].text(-3.9, axs[0].get_ylim()[1] * 0.7, "$10^{-4}$", fontsize=8)
axs[0].text(np.log10(3e-7) + 0.1, axs[0].get_ylim()[1] * 0.7, "$3\\times10^{-7}$", fontsize=8)
axs[2].set_xlabel("$\\log_{10}$ of the probability number")
axs[2].set_xlim(-12, 0)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
