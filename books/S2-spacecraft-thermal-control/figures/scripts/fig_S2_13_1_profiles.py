#!/usr/bin/env python3
"""Figure 13.1: notional EOSAT-1 thermal-balance and thermal-vacuum profile (tailored, four cycles).

Data: analysis/ch13_stabilisation.json (campaign block durations, plateau temperatures from
ch13_test_levels.json; balance-case structure temperatures from ch14_correlation.json). Schematic timeline of the structure (reference) temperature. CC BY 4.0.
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

c = json.loads((A / "ch13_stabilisation.json").read_text())["campaign"]
fx = c["fixed_h"]
Th, Tc, amb = c["T_hot_C"], c["T_cold_C"], 20.0
t, T, marks = [0.0], [amb], []


def seg(dt, Tend, label=None):
    if label:
        marks.append((t[-1] + dt / 2, label))
    t.append(t[-1] + dt)
    T.append(Tend)


seg(fx["pumpdown"], amb, "pump-down")
seg(2.0, 50.0); seg(fx["bakeout"] - 4.0, 50.0, "bake-out"); seg(2.0, amb)
tb = json.loads((A / "ch14_correlation.json").read_text())["truth_C"]
for k, Tb in enumerate([tb[c]["structure"] for c in ("hot_op", "cold_op", "survival")]):
    seg(2.0, Tb); seg(fx["tb_each_h"], Tb, ["TB hot", "TB cold", "TB survival"][k])
seg(c["first_ramp_h"], Th)
for n in range(4):
    seg(c["dwell_hot_tailored_h"], Th, "hot" if n == 0 else None)
    seg(c["transition_down_h"], Tc)
    seg(c["dwell_cold_tailored_h"], Tc, "cold" if n == 0 else None)
    if n < 3:
        seg(c["transition_up_h"], Th)
seg(c["last_ramp_h"], amb); seg(fx["return"], amb, "return")
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.plot(t, T, color=COLORS["accent"], lw=1.6)
ax.axhline(Th, color=COLORS["accent_2"], lw=0.8, ls="--")
ax.axhline(Tc, color=COLORS["accent_6"], lw=0.8, ls="--")
ax.text(t[-1], Th + 1.5, f"hot plateau {Th:+.1f} °C", ha="right", fontsize=8, color=COLORS["accent_2"])
ax.text(t[-1], Tc - 5, f"cold plateau {Tc:+.1f} °C", ha="right", fontsize=8, color=COLORS["accent_6"])
for x, lab in marks:
    ax.text(x, 58, lab, ha="center", fontsize=7.5, rotation=90, va="bottom")
ax.set_ylim(-25, 100)
ax.set_xlabel("Elapsed chamber time (h)")
ax.set_ylabel("Structure (reference) temperature (°C)")
ax.set_title("EOSAT-1 protoflight thermal campaign, tailored 4-cycle option (notional)")
fig.tight_layout()
fig.savefig(OUT / "fig_S2_13_1_profiles.png", dpi=200)
print(OUT / "fig_S2_13_1_profiles.png", round(t[-1], 1), "h")
