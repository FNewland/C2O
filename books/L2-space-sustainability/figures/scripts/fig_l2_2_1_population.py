#!/usr/bin/env python3
"""Figure 2.1 -- the population by size class (ESA DISCOSweb 'Space debris by the numbers',
updated 17 Nov 2026; MASTER-model estimates for the uncatalogued classes) and the catalogued
in-orbit objects by type (GCAT currentcat.tsv, 1 Dec 2026, via analysis/ch02_population.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
d = json.loads((c.ANALYSIS / "ch02_population.out.json").read_text())
D = d["population"]["discos_2026_11_17"]
T = d["population"]["by_type_all"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.2), gridspec_kw={"width_ratios": [1.15, 1]})
labels = ["Catalogued\n(tracked)", "> 10 cm\n(model)", "1-10 cm\n(model)", "1 mm-1 cm\n(model)"]
vals = [D["catalogued"], D["gt10cm"], D["1to10cm"], D["1mmto1cm"]]
cols = [C["accent"], C["accent_6"], C["accent_2"], C["accent_5"]]
bars = a1.bar(range(4), vals, color=cols, width=0.62)
a1.set_yscale("log")
a1.set_ylim(1e4, 2e9)
a1.set_xticks(range(4))
a1.set_xticklabels(labels, fontsize=7.5)
a1.set_ylabel("Number of objects")
for b, v in zip(bars, vals):
    txt = f"{v:,.0f}" if v < 1e6 else f"{v / 1e6:.1f} million" if v < 1e8 else f"{v / 1e6:.0f} million"
    a1.text(b.get_x() + b.get_width() / 2, v * 1.4, txt, ha="center", va="bottom", fontsize=7)
a1.set_title("Population by size class (ESA, 17 Nov 2026)", fontsize=8.5, loc="left")

names = {"P": "Payloads", "R": "Rocket bodies", "C": "Mission-related\ncomponents", "D": "Fragmentation\ndebris"}
keys = ["P", "D", "R", "C"]
vv = [T[k] for k in keys]
bc = [C["accent"], C["accent_2"], C["grey"], C["accent_3"]]
bb = a2.barh(range(4), vv, color=bc, height=0.6)
a2.set_yticks(range(4))
a2.set_yticklabels([names[k] for k in keys], fontsize=7.5)
a2.invert_yaxis()
a2.set_xlabel("Catalogued objects in orbit")
for b, v in zip(bb, vv):
    a2.text(v + 250, b.get_y() + b.get_height() / 2, f"{v:,}", va="center", fontsize=7)
a2.set_xlim(0, max(vv) * 1.25)
a2.set_title(f"Public catalogue by type (GCAT, 1 Dec 2026; n = {sum(T.values()):,})", fontsize=8.5, loc="left")
fig.tight_layout(w_pad=2.0)
c.save(fig, "fig_l2_2_1_population")
