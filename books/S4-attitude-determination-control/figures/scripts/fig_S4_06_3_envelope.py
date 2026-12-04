#!/usr/bin/env python3
"""Figure 6.3: Momentum envelope of the EOSAT-1 30-degree pyramid in the body X-Y and X-Z planes, with the simulator's 70 % single-wheel desaturation trigger (pseudo-inverse allocation plus bias). Configuration: aocs.yaml reaction_wheels."""
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
sys.path.insert(0, str(ANA))
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
mpl.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 10, "axes.labelsize": 10, "axes.edgecolor": "#1f1f1f",
    "axes.prop_cycle": mpl.cycler(color=C), "axes.grid": True,
    "grid.color": "#bdbdbd", "grid.linewidth": 0.5, "grid.alpha": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "savefig.dpi": 200, "lines.linewidth": 1.8,
})


def data(ch):
    p = ANA / "out" / f"ch{ch:02d}.json"
    if not p.exists():
        raise SystemExit(f"run analysis/ch{ch:02d}_*.py --json {p} first")
    return json.loads(p.read_text())


def save(fig, name):
    out = OUTDIR / f"{name}.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.12, dpi=200)
    plt.close(fig)
    print("wrote", out.name)

import ch05_env as E
from scipy.optimize import linprog
rw = E.AOCS["reaction_wheels"]; RPM = 2 * math.pi / 60
h = rw["rotor_inertia_kgm2"] * rw["max_speed_rpm"] * RPM
el = math.radians(30)
A = np.array([[math.cos(el) * math.cos(math.radians(a)), math.cos(el) * math.sin(math.radians(a)), math.sin(el)] for a in (45, 135, 225, 315)]).T
Ap = np.linalg.pinv(A)
hb = rw["rotor_inertia_kgm2"] * rw["nominal_speed_rpm"] * RPM * np.array([1, -1, 1, -1.0])
def env(d):
    c = np.zeros(5); c[-1] = -1
    r = linprog(c, A_eq=np.hstack([A, -d.reshape(3, 1)]), b_eq=np.zeros(3), bounds=[(-h, h)] * 4 + [(0, None)], method="highs")
    return r.x[-1]
def trig(d, bias=True):
    w1 = Ap @ d; b = hb if bias else 0 * hb
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.max(np.abs(b - mid * w1)) <= 0.7 * h else (lo, mid)
    return lo
fig, axs = plt.subplots(1, 2, figsize=(8.5, 4.2))
th = np.linspace(0, 2 * math.pi, 241)
for ax, (i, j, lab) in zip(axs, ((0, 1, ("X", "Y")), (0, 2, ("X", "Z")))):
    pe, pt, pn = [], [], []
    for t in th:
        d = np.zeros(3); d[i] = math.cos(t); d[j] = math.sin(t)
        pe.append(env(d) * d * 1e3); pt.append(trig(d) * d * 1e3); pn.append(trig(d, False) * d * 1e3)
    pe, pt, pn = map(np.array, (pe, pt, pn))
    ax.plot(pe[:, i], pe[:, j], color=C[0], label="Envelope (all wheels at 5500 rpm)")
    ax.plot(pn[:, i], pn[:, j], color=C[2], ls="--", label="70 % trigger, no bias")
    ax.plot(pt[:, i], pt[:, j], color=C[1], label="70 % trigger with 1200 rpm bias")
    ax.set_aspect("equal"); ax.set_xlabel(f"$H_{lab[0]}$ (mN m s)"); ax.set_ylabel(f"$H_{lab[1]}$ (mN m s)")
    ax.set_xlim(-85, 85); ax.set_ylim(-85, 85)
axs[0].legend(loc="upper center", bbox_to_anchor=(1.1, -0.15), ncol=3, fontsize=8)
save(fig, "fig_S4_06_3_envelope")
