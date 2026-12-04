#!/usr/bin/env python3
"""Fig. 10.3 -- Settling after a 10 K plateau step: nonlinear radiation-only ODE against the linear
estimate, and the effect of a 2 W/K baseplate. Inputs: tcs.yaml network capacitance and surfaces."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import yaml
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}
OUT = HERE.parent / "out" / "fig_v1_10_2_settling.png"
net = yaml.safe_load(open(HERE.parents[3] / "sim/configs/eosat1/subsystems/tcs.yaml"))["network"]
C = sum(n.get("capacitance_j_per_k", n.get("mass_kg", 0) * n.get("cp_j_per_kg_k", 0)) for n in net["nodes"])
EA = sum((sum(c["fraction"] * c["epsilon"] for c in s["coatings"]) if "coatings" in s else s["epsilon"]) * s["area_m2"] for s in net["surfaces"] if "wing" not in s)
S = 5.670374419e-8; T0, Tp = 293.15, 303.15
t = np.linspace(0, 12 * 3600, 2000)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for gbp, col, lab in ((0.0, COLORS["accent"], "radiation only"), (2.0, COLORS["accent_2"], "radiation + 2 W/K baseplate")):
    sol = solve_ivp(lambda tt, T: [-(EA * S * (T[0] ** 4 - Tp ** 4) + gbp * (T[0] - Tp)) / C], (0, t[-1]), [T0], t_eval=t, rtol=1e-9)
    ax.plot(t / 3600, Tp - sol.y[0], color=col, label=f"{lab}, nonlinear")
    tau = C / (4 * S * EA * ((T0 + Tp) / 2) ** 3 + gbp)
    ax.plot(t / 3600, 10 * np.exp(-t / tau), color=col, ls="--", lw=1.2, label=f"{lab}, linear (τ = {tau/3600:.2f} h)")
ax.axhline(1.0, color=COLORS["grey"], lw=0.8); ax.text(10.3, 1.08, "1 K", fontsize=8)
ax.axhline(2.0, color=COLORS["grey"], lw=0.8, ls=":"); ax.text(10.3, 2.1, "2 K (GEVS)", fontsize=8)
ax.set_yscale("log"); ax.set_ylim(0.05, 12); ax.set_xlim(0, 12)
ax.set_xlabel("Time after the chamber step (h)"); ax.set_ylabel("Distance from plateau (K)")
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
