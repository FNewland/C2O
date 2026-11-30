"""Ch08: 'breakups' flagged by Orrery's new-pieces detector (orrery.analytics.manoeuvre.
detect_breakups) by day of first appearance in the store, and by launch decade of the
designator: a partial-ingest artefact. Data: Orrery live snapshot, 13 Nov 2026
(aggregates in ch08_live.json). Run from book/: python figures/scripts/ch08_breakups.py"""
import json, pathlib
from datetime import date
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch08_breakups.pdf"
b = json.load(open(HERE / "ch08_live.json"))["breakups"]
days = [date.fromisoformat(k) for k, _ in b["first_appearance_by_day"]]
n = [v for _, v in b["first_appearance_by_day"]]
fig, axs = plt.subplots(1, 2, figsize=(6.5, 2.9), gridspec_kw={"width_ratios": [1.3, 1]})
x = np.array([(d - date(2026, 11, 13)).days for d in days])
axs[0].bar(x, n, color="#999999", edgecolor="k", width=0.8)
axs[0].set_xlabel("Day of first appearance (relative to 13 Nov 2026)")
axs[0].set_ylabel("Flagged 'breakups'")
axs[0].set_xlim(-30, 1)
dec = b["launch_decade"]
axs[1].bar([str(k) + "s" for k, _ in dec], [v for _, v in dec], color="#0072B2", edgecolor="k", hatch="//")
axs[1].set_xlabel("Launch decade of the designator")
axs[1].tick_params(axis="x", labelrotation=45, labelsize=7)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, b["n"])
