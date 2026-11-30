"""Ch07: expected catalogued collisions per year against the avoidance residual eps of the
manoeuvrable satellites: C(eps) = C_all - (1 - eps) C_S, with C_S the rate of pairs
involving a manoeuvrable satellite. Data: Orrery live snapshot, 13 Nov 2026 (ch07_live.json).
Run from book/: python figures/scripts/ch07_eps_rate.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch07_eps_rate.pdf"
d = json.load(open(HERE / "ch07_live.json"))
ca, cs = d["rate_all_pairs"], d["crash_rate"]
eps = np.logspace(-3.5, 0, 200)
rate = ca - (1 - eps) * cs
fig, ax = plt.subplots(figsize=(6.5, 3.1))
ax.loglog(eps, rate, "k-", lw=1.6, label="all catalogued pairs")
ax.axhline(ca - cs, color="#009E73", ls="-.", lw=1, label="floor: pairs with no manoeuvrable member")
for e, lab, c in [(0.01, "Starlink fallback 0.01", "#0072B2"), (d["eps_eff"], f"snapshot $\\epsilon$ = {d['eps_eff']:.3f}", "#D55E00"),
                  (0.2, "other operators 0.2", "#CC79A7")]:
    ax.plot(e, ca - (1 - e) * cs, "o", color=c, label=lab)
ax.set_xlabel("Avoidance residual $\\epsilon$")
ax.set_ylabel("Collisions per year")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, ca - cs)
