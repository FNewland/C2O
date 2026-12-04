#!/usr/bin/env python3
"""Figure 14.1: predicted minus measured temperature at the 14 thermocouples of the three synthetic
balance cases, before and after correlation. Data: analysis/ch14_correlation.json. CC BY 4.0.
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
import importlib  # noqa: E402,F401
d = json.loads((A / "ch14_correlation.json").read_text())
sys.path.insert(0, str(A))
import ch14_correlation as cc  # noqa: E402  (re-evaluates the model at the stored multipliers)
lnp0 = np.log(np.array(d["start_multipliers"]))
lnpf = np.log(np.array([d["fitted_multipliers"][p] for p in d["params"]]))
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
marks = {"hot_op": "o", "cold_op": "s", "survival": "^"}
for ax, lnp, title, st in ((axes[0], lnp0, "Before correlation (start set)", d["before"]),
                           (axes[1], lnpf, "After correlation", d["after"])):
    T, D = cc.predict(lnp)
    for c, mk in marks.items():
        m = cc.meas[c][0] - 273.15
        ax.scatter(m, T[c] - 273.15 - m, marker=mk, s=28, label=c.replace("_", " "),
                   color={"hot_op": COLORS["accent_2"], "cold_op": COLORS["accent"],
                          "survival": COLORS["accent_6"]}[c])
    ax.axhspan(-1, 1, color=COLORS["band"], lw=0, zorder=0)
    ax.axhline(0, color=COLORS["ink"], lw=0.8)
    ax.set_title(title)
    ax.set_xlabel("Measured temperature (°C)")
    ax.text(0.02, 0.97, f"mean {st['mean_dT']:+.2f} K, sd {st['sd_dT']:.2f} K\nmax |dT| {st['max_abs_dT']:.2f} K, "
            f"duty error {100*st['max_duty_err']:.1f} pts", transform=ax.transAxes, va="top", fontsize=8)
axes[0].set_ylabel("Model minus measured (K)")
axes[1].legend(loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "fig_S2_14_1_scatter.png", dpi=200)
print(OUT / "fig_S2_14_1_scatter.png")
