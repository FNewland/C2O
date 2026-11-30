"""Ch07b: expected collisions while control is lost, against the length of the outage, for
all operators and for the largest operator alone; and the CRASH-clock line without the
protection of burns already commanded. Data: ch07b_live.json (aggregates only).
Run from book/: python figures/scripts/ch07b_outage.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch07b_outage.pdf"
d = json.load(open(HERE / "ch07b_live.json"))
h = np.array([p["hours"] for p in d["ground_outage"]], float)
a = np.array([p["expected_collisions"] for p in d["ground_outage"]])
b = np.array([p["expected_collisions"] for p in d["largest_operator"]["curve"]])
hh = np.logspace(0, np.log10(168), 100)
crash = hh / 24.0 / d["crash_days"]
fig, ax = plt.subplots(figsize=(6.3, 3.0))
ax.plot(hh, crash, color="0.5", ls=":", lw=1.2, label=r"$\tau/T_\mathrm{CRASH}$ (no burns already commanded)")
ax.plot(h, a, "o-", color="#0072B2", lw=1.6, ms=4, label="all operators lose control")
ax.plot(h, b, "s--", color="#D55E00", lw=1.2, ms=3.5, label="largest operator alone")
ax.set_xscale("log")
ax.set_xticks([1, 3, 6, 12, 24, 48, 72, 168])
ax.set_xticklabels(["1 h", "3 h", "6 h", "12 h", "1 d", "2 d", "3 d", "7 d"])
ax.set_xlabel("Length of outage")
ax.set_ylabel("Expected collisions")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
