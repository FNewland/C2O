"""Ch05: residence-weighted counts per 25 km LEO band by species group, and the inclination
histogram of LEO objects. Data: Orrery live snapshot, 13 Nov 2026 (aggregates in
ch05_live.json, rebuilt by ch05_extract_live.py). Run from book/: python figures/scripts/ch05_shells.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch05_shells.pdf"
d = json.load(open(HERE / "ch05_live.json"))
lo = np.array(d["band_lo_km"])
g = d["band_counts_by_group"]
sty = [("S", "Active, manoeuvrable (S)", "#0072B2", ""), ("Su", "Active, non-manoeuvrable (Su)", "#56B4E9", "..."),
       ("D_pay", "Derelict payloads (D)", "#E69F00", "//"), ("D_rb", "Rocket bodies (D)", "#D55E00", "xx"),
       ("N", "Debris (N)", "#999999", "\\\\")]
fig, axs = plt.subplots(2, 1, figsize=(6.5, 5.6))
for (k, lab, c, h), ls in zip(sty, ["-", "--", "-.", ":", "-"]):
    v = np.array(g.get(k, np.zeros_like(lo)))
    axs[0].step(lo + 25, np.maximum(v, 0.1), where="pre", color=c, ls=ls, lw=1.3 if k != "N" else 2.0, label=lab)
tot = sum(np.array(v) for v in g.values())
axs[0].step(lo + 25, tot, where="pre", color="k", lw=0.8, alpha=0.6, label="All objects")
axs[0].set_xlim(200, 2000)
axs[0].set_yscale("log")
axs[0].set_ylim(1, 2e4)
axs[0].set_xlabel("Altitude band (km, 25 km bands)")
axs[0].set_ylabel("Objects (residence-weighted)")
axs[0].legend(frameon=False, fontsize=8, ncol=2)
inc = np.arange(0.5, 180, 1.0)
bottom = np.zeros(180)
for sp, lab, c, h in [("S", "S", "#0072B2", ""), ("Su", "Su", "#56B4E9", "..."), ("D", "D", "#E69F00", "//"), ("N", "N", "#999999", "\\\\")]:
    v = np.array(d["inc_hist_leo"][sp])
    axs[1].bar(inc, v, width=1.0, bottom=bottom, color=c, hatch=h, edgecolor="k", lw=0.1, label=lab)
    bottom += v
for x, t in [(53, "53"), (43, "43"), (70, "70"), (74, "74"), (82.5, "82-83"), (87.9, "87.9"), (97.8, "SSO")]:
    axs[1].annotate(t, (x, bottom[int(x)]), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
axs[1].set_xlim(0, 120)
axs[1].set_xlabel("Inclination (deg, 1 deg bins); LEO objects with apogee < 2000 km")
axs[1].set_ylabel("Objects")
axs[1].legend(frameon=False, fontsize=8, ncol=4, loc="upper left")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
