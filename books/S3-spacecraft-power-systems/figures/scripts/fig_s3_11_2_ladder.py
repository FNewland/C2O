#!/usr/bin/env python3
"""Figure 11.2 -- EOSAT-1's bus-voltage protection ladder against state of
charge: healthy 8S on the open-circuit line, the loaded bus with
R0 = 0.32 ohm at 22.9 W, and the same pack with one cell shorted (7S),
with the nominal eclipse band. Data: ch11_ladder.json."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
AN = VOL / "analysis" / "out"
FIG = VOL / "figures" / "out"
FIG.mkdir(parents=True, exist_ok=True)
_FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONTS.glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "figure.facecolor": "white",
    "axes.facecolor": "white", "legend.frameon": False, "savefig.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")

import numpy as np
d = json.loads((AN / "ch11_ladder.json").read_text())
soc = np.linspace(0, 100, 201)
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ocv = 24.0 + 9.6 * soc / 100
ax.plot(soc, ocv, color=C[0], label="8S open-circuit (config line)")
i = 22.9 / ocv
ax.plot(soc, ocv - i * 0.32, color=C[0], ls="--", label="8S loaded, 22.9 W, R$_0$ 0.32 \u03a9")
ax.plot(soc, ocv * 7 / 8, color=C[1], label="7S, one cell shorted")
ax.plot(soc, ocv - 3.7, color=C[1], ls=":", label="simulator cell-failure model (\u22123.7 V)")
for k, r in enumerate(d["rungs"]):
    ax.axhline(r["V"], color=C[6], lw=0.6)
    if r["rung"].split()[0] not in ("eps_safe_v", "cascade_v"):
        ax.text(1, r["V"] + 0.04, f"{r['V']:.1f} V  {r['rung']}", fontsize=6.3, color=C[6], va="bottom")
    else:
        ax.text(1, r["V"] - 0.04, f"{r['V']:.1f} V  {r['rung']}", fontsize=6.3, color=C[6], va="top")
ax.axvspan(85.25, 100, color=C[2], alpha=0.12, lw=0); ax.text(86, 24.6, "nominal\neclipse\nband", fontsize=7, color=C[2])
ax.set_xlabel("State of charge (%)"); ax.set_ylabel("Bus voltage (V)"); ax.set_ylim(24, 34); ax.set_xlim(0, 100)
ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(0.0, 0.98))
save(fig, "fig_s3_11_2_ladder")
