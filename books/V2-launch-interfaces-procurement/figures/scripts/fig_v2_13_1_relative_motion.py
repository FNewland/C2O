#!/usr/bin/env python3
"""Fig 13.1 -- EOSAT-1 relative to its upper stage in the LVLH frame for 1.5 m/s along-track,
radial and cross-track separations over one orbit: CW closed form (lines) and two-body
integration (dots). Imports the functions of analysis/ch13_separation.py."""
import json, math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
AN = VOL / "analysis"
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS as C
apply_style()
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

import numpy as np
sys.path.insert(0, str(AN))
import importlib.util
spec = importlib.util.spec_from_file_location("ch13", AN / "ch13_separation.py")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    ch13 = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch13)
T = ch13.T; V = ch13.V_SEP
t = np.linspace(0, T, 400); td = np.linspace(0, T, 25)[1:]
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.6), gridspec_kw={"width_ratios": [2.2, 1]})
ax = axs[0]
for name, col in (("along", C["accent"]), ("radial", C["accent_2"]), ("cross", C["accent_3"])):
    dv = ch13.AX[name]
    p = np.array([ch13.cw_pos(x, dv) for x in t]) / 1e3
    q = ch13.twobody_rel(list(td), dv) / 1e3
    ax.plot(p[:, 1], p[:, 0], color=col, label=f"{name} 1.5 m/s")
    ax.plot(q[:, 1], q[:, 0], "o", ms=2.5, color=col)
    for tm in (30, 45):
        pm = ch13.cw_pos(tm * 60, dv) / 1e3
        ax.plot(pm[1], pm[0], marker="s" if tm == 30 else "^", ms=5, color=col, mfc="white")
ax.plot(0, 0, "k+", ms=10); ax.text(-0.6, -0.55, "upper stage", fontsize=8)
ax.set_xlabel("Along-track y (km)"); ax.set_ylabel("Radial x (km)")
ax.set_title("In-plane motion, one orbit", fontsize=10)
ax.invert_xaxis()
ax.legend(loc="center", bbox_to_anchor=(0.62, 0.38), fontsize=8)
ax.text(0.98, 0.04, "square: 30 min  triangle: 45 min\nline: CW  dots: two-body", transform=ax.transAxes,
        ha="right", fontsize=7.5, color=C["grey"])
ax = axs[1]
for name, col in (("along", C["accent"]), ("radial", C["accent_2"]), ("cross", C["accent_3"])):
    dv = ch13.AX[name]
    rng = [np.linalg.norm(ch13.cw_pos(x, dv)) / 1e3 for x in t]
    ax.plot(t / 60, rng, color=col)
ax.axvline(30, color=C["grey"], ls="--", lw=0.8); ax.axvline(45, color=C["grey"], ls=":", lw=0.8)
ax.set_xlabel("Time after separation (min)"); ax.set_ylabel("Range to stage (km)")
ax.set_title("Range", fontsize=10)
fig.tight_layout()
save(fig, "fig_v2_13_1_relative_motion")
