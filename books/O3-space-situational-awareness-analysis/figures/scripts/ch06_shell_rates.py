"""Ch06: expected collisions per year among catalogued objects per 25 km band (particle in
a box, no avoidance), latitude-resolved and shell-average pair kernels. Data: Orrery live
snapshot, 13 Nov 2026 (ch05_live.json). Run from book/: python figures/scripts/ch06_shell_rates.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch06_shell_rates.pdf"
d = json.load(open(HERE / "ch05_live.json"))
lo = np.array(d["band_lo_km"]) + 12.5
fig, ax = plt.subplots(figsize=(6.5, 3.2))
ax.semilogy(lo, np.maximum(d["band_rate_lat"], 1e-9), color="#0072B2", marker="o", ms=3, lw=1.3,
            label=f"latitude-resolved (total {d['rate_lat']:.1f} per year)")
ax.semilogy(lo, np.maximum(d["band_rate_avg"], 1e-9), color="#D55E00", marker="s", ms=3, ls="--", lw=1.1,
            label=f"shell average (total {d['rate_avg']:.1f} per year)")
ax.set_xlim(200, 2000)
ax.set_ylim(1e-7, 1e2)
ax.set_xlabel("Altitude band (km)")
ax.set_ylabel("Collisions per year (no avoidance)")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
