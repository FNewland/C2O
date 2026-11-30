"""Ch10: the multiplicative chain behind Orrery's alumina estimate
(orrery.risk.atmosphere.load) and the uncertainty range Orrery attaches to each factor,
shown as low/high ratios to the central value. Deterministic, from the module constants."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.risk.atmosphere import load as L

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch10_alumina_factors.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
rows = [
    ("Catalogued share of re-entering mass\n(0.27; 0.20-0.40), applied as 1/share",
     L.CATALOGUE_SHARE / L.CATALOGUE_SHARE_HI, L.CATALOGUE_SHARE / L.CATALOGUE_SHARE_LO),
    ("Ablated fraction, payloads\n(0.80 +- 0.15)", (0.80 - L.ABLATION_SPREAD) / 0.80, min(0.95, 1.0) / 0.80),
    ("Ablated fraction, core stages\n(0.30 +- 0.15)", 0.15 / 0.30, 0.45 / 0.30),
    ("Alumina chain (Al share x oxidised share)\nfactor 2 either way", 0.5, 2.0),
    ("Black-carbon emission factor, kerosene\n(20 g/kg; 10-40)", 10 / 20, 40 / 20),
]
fig, ax = plt.subplots(figsize=(6.2, 3.2))
y = np.arange(len(rows))[::-1]
for yi, (lab, lo, hi) in zip(y, rows):
    ax.plot([lo, hi], [yi, yi], color="#0072B2", lw=5, solid_capstyle="butt")
    ax.plot([1], [yi], marker="|", color="black", ms=12)
ax.set_xscale("log")
ax.set_xticks([0.5, 0.7, 1, 1.4, 2])
ax.set_xticklabels(["x0.5", "x0.7", "x1", "x1.4", "x2"])
ax.set_yticks(y)
ax.set_yticklabels([r[0] for r in rows], fontsize=8.5)
ax.set_xlabel("Range relative to the central value (log scale)")
ax.grid(True, axis="x", color="0.9", lw=0.5)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)