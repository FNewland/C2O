#!/usr/bin/env python3
"""Figure 15.2: expected wall perforations per face over two years for a 1.5 mm Al wall,
debris and meteoroids separately. Data: analysis/ch15_mmod.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt
import numpy as np

o = json.loads((VOL / "analysis" / "ch15_mmod.out.json").read_text())
f = o["by_thickness"]["1.5"]["faces"]
names = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
lab = ["+X ram", "-X wake", "+Y", "-Y", "+Z zenith", "-Z nadir"]
deb = np.array([f[n]["debris"] for n in names]); met = np.array([f[n]["met"] for n in names])
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.4))
x = np.arange(len(names))
ax.bar(x, deb, color=P.COLORS["accent"], label="debris")
ax.bar(x, met, bottom=deb, color=P.COLORS["accent_2"], label="meteoroids")
ax.set_xticks(x, lab)
ax.set_ylabel("Expected perforations in 2 years")
ax.legend(fontsize=8)
ax.grid(axis="x", visible=False)
print(P.save(fig, "fig_d3_15_2_faces", VOL / "figures" / "out", strict=False))
