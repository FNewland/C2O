#!/usr/bin/env python3
"""Figure 13.2 - receiver desensitisation versus interference-to-noise ratio."""
import json
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((HERE.parents[1]/"analysis/ch13_desense.json").read_text())
x = np.linspace(-25, 10, 400); y = 10*np.log10(1+10**(x/10))
fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.plot(x, y, color="#1f4e79", lw=2)
for xi, lab, tx in ((-10, "E11 criterion: I/N = -10 dB, 0.41 dB", (-24, 2.2)), (d["IN_for_1dB"], "1 dB desense: I/N = -5.9 dB", (-20, 4.0)), (0, "I = N: 3.0 dB", (-14, 6.0))):
    yi = 10*np.log10(1+10**(xi/10))
    ax.plot([xi], [yi], "o", color="#c55a11")
    ax.annotate(lab, (xi, yi), xytext=tx, fontsize=8,
                arrowprops=dict(arrowstyle="-", color="#6e6e6e", lw=0.7))
ax.set_xlabel("Interference-to-noise ratio I/N (dB)")
ax.set_ylabel("Desensitisation (dB)")
ax.set_xlim(-25, 10); ax.set_ylim(0, 10.5); ax.grid(alpha=0.3, lw=0.5)
fig.tight_layout(); fig.savefig(OUT/"fig_s8_13_2_desense.png", dpi=200)
