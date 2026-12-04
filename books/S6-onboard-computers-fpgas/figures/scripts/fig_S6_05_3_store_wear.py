#!/usr/bin/env python3
"""Fig 5.3 -- P/E cycles of the circular HK store over the 3-year design life versus packet rate,
with the two EOSAT-1 SID mixes and two endurance classes. Data: analysis/ch05_memory_map.out.json."""
import json
import numpy as np
from s6_ch05_08_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt

apply()
d = json.loads((ANALYSIS / "ch05_memory_map.out.json").read_text())
cap = 18000
r = np.logspace(-1, 1.3, 200)
cyc = r * 86400 / cap * 3 * 365.25
fig, ax = plt.subplots(figsize=(6.2, 3.6))
ax.loglog(r, cyc, color=C["blue"], lw=1.8, label="18 000-slot circular store, 3 years")
ax.loglog(r, 2 * cyc, color=C["blue"], lw=1.0, ls="--", label="same, with a factor-2 margin")
for e, lab in ((1e4, "$10^4$-cycle class"), (1e5, "$10^5$-cycle class")):
    ax.axhline(e, color=C["grey"], lw=0.9)
    ax.text(0.105, e * 1.12, lab, color=C["grey"], fontsize=8)
for key, lab, col in (("default SIDs", "default SIDs 1, 11", C["green"]), ("all SIDs", "all eleven SIDs", C["red"])):
    rr = [v["value"] for k, v in d.items() if k.startswith("HK packets/s, " + key)][0]
    cc = d[f"HK store P/E cycles over 3 yr, {key}"]["value"]
    ax.plot(rr, cc, "o", color=col, ms=6, zorder=5)
    ax.annotate(f"{lab}\n{rr:.2f} packet/s, {cc:,.0f} cycles", (rr, cc), xytext=(8, -26),
                textcoords="offset points", fontsize=8, color=col)
ax.set_xlabel("Packets written to the HK store (s$^{-1}$)")
ax.set_ylabel("Program/erase cycles per slot over 3 years")
ax.set_xlim(0.1, 20); ax.set_ylim(300, 3e5)
ax.legend(loc="lower right", fontsize=8)
save(fig, "fig_S6_05_3_store_wear")
