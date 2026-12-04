#!/usr/bin/env python3
"""Figure 14.3 -- illustrative cell screening with open data: first-cycle
capacity to 2.7 V and EIS resistance (Re + Rct) of seven NASA PCoE 18650 cells
tested at 22-24 C, against acceptance limits scaled from the EOSAT-1 criteria
of WE14.3. Data: out/ch14_acceptance.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch14_acceptance.json")
rows = d["pcoe_rows"]; matched = set(d["pcoe_matched"])
frac = d["cell_capacity_min_fraction"]["value"]
fig, ax = plt.subplots(figsize=(6.2, 3.8))
for r in rows:
    col = C[2] if r["cell"] in matched else C[0]
    ax.plot(r["R_ohm"] * 1e3, r["cap_2p7_Ah"], "o", color=col, ms=6)
    ax.annotate(r["cell"], (r["R_ohm"] * 1e3, r["cap_2p7_Ah"]), xytext=(5, 3), textcoords="offset points", fontsize=7)
ax.axhline(frac * 2.0, color=C[1], lw=1)
ax.text(232, frac * 2.0 + 0.006, f"capacity limit {frac:.3f} x rated 2.0 Ah", fontsize=7, color=C[1], ha="right")
cs = [r["cap_2p7_Ah"] for r in rows if r["cell"] in matched]
rs = [r["R_ohm"] * 1e3 for r in rows if r["cell"] in matched]
m, med = np.mean(cs), np.median(rs)
ax.add_patch(plt.Rectangle((0.9 * med, m * 0.985), 0.2 * med, m * 0.03, fill=False, ec=C[2], lw=1, ls="--"))
ax.text(0.9 * med, m * 0.98, "matching window\n(+/-1.5 % capacity, +/-10 % R)", fontsize=6.8, color=C[2], va="top")
ax.set_xlabel("EIS resistance Re + Rct (mOhm)"); ax.set_ylabel("capacity to 2.7 V at ~2 A (Ah)")
ax.set_xlim(80, 240); ax.set_ylim(1.62, 2.1)
save(fig, "fig_s3_14_3_acceptance")
