#!/usr/bin/env python3
"""Figure 14.2: sensitivity of each thermocouple to each correlation parameter (K per unit change of
ln p, i.e. K for a +100 % log-change), hot and survival balance cases. Data: ch14_correlation.json.
CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

apply_style()
A = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
d = json.loads((A / "ch14_correlation.json").read_text())
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True)
for ax, c in zip(axes, ("hot_op", "survival")):
    S = np.array(d["sensitivity_K_per_lnp"][c])
    v = np.max(np.abs(S))
    im = ax.imshow(S, cmap="RdBu_r", vmin=-v, vmax=v, aspect="auto")
    ax.set_xticks(range(len(d["params"])))
    ax.set_xticklabels(d["params"], rotation=60, ha="right", fontsize=7.5)
    ax.set_yticks(range(len(d["sensors"])))
    ax.set_yticklabels(d["sensors"], fontsize=8)
    ax.set_title({"hot_op": "Hot operational balance", "survival": "Survival balance"}[c])
    ax.grid(False)
    for i in range(S.shape[0]):
        for j in range(S.shape[1]):
            if abs(S[i, j]) >= 1.0:
                ax.text(j, i, f"{S[i, j]:.0f}", ha="center", va="center", fontsize=6.5,
                        color="white" if abs(S[i, j]) > 0.6 * v else COLORS["ink"])
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02, label="dT / d ln p (K)")
fig.tight_layout()
fig.savefig(OUT / "fig_S2_14_2_sensitivity.png", dpi=200)
print(OUT / "fig_S2_14_2_sensitivity.png")
