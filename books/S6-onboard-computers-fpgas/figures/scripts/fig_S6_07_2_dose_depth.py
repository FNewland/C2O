#!/usr/bin/env python3
"""Fig 7.2 -- 3-year dose-depth curve (solid sphere, 95 % solar confidence) for EOSAT-1 from D3,
with the series shielding cases 1, 2.5, 4 mm Al, D3's sector dose at the OBC, and part ratings."""
import json
from s6_ch05_08_style import apply, save, C
from ch05_08_common import D3
import matplotlib.pyplot as plt

apply()
dd = json.loads((D3 / "ch06_dose_depth.out.json").read_text())
mm = dd["mm"]; d = dd["3yr_0.95"]
sec = json.loads((D3 / "ch06_sector.out.json").read_text())["3yr_0.95"]["sector_dose_rad"]
fig, ax = plt.subplots(figsize=(6.2, 3.8))
for k, lab, col in (("total", "total", C["ink"]), ("e", "trapped electrons", C["blue"]),
                    ("s", "solar protons (ESP 95 %)", C["orange"]), ("p", "trapped protons", C["green"])):
    ax.semilogy(mm, [v / 1e3 for v in d[k]], color=col, lw=1.8 if k == "total" else 1.1, label=lab)
for t in (1.0, 2.5, 4.0):
    v = d["total"][mm.index(t)] / 1e3
    ax.plot(t, v, "o", color=C["red"], ms=5, zorder=5)
    ax.annotate(f"{v:.1f} krad at {t:g} mm", (t, v), xytext=(6, 4), textcoords="offset points", fontsize=8, color=C["red"])
ax.axhline(sec / 1e3, color=C["purple"], lw=0.9, ls="--")
ax.text(12.2, sec / 1e3 * 1.15, f"D3 sector dose at the OBC {sec/1e3:.1f} krad", fontsize=8, color=C["purple"])
for r in (20, 300):
    ax.axhline(r, color=C["grey"], lw=0.7, ls=":")
ax.text(12.2, 300 * 1.12, "GR712RC test level 300 krad", fontsize=8, color=C["grey"])
ax.text(12.2, 20 * 1.12, "20 krad COTS part (example)", fontsize=8, color=C["grey"])
ax.set_xlim(0, 20); ax.set_ylim(0.01, 1000)
ax.set_xlabel("Aluminium shield thickness, solid sphere (mm)"); ax.set_ylabel("Dose over 3 years, krad(Si)")
ax.legend(loc="center right", fontsize=8, bbox_to_anchor=(1.0, 0.3))
save(fig, "fig_S6_07_2_dose_depth")
