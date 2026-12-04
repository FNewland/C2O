#!/usr/bin/env python3
"""Fig 9.2 -- stored energy of the EOSAT-1 pressurant (ullage 231.6 cm3 at 50 degC)
against pressure: isentropic expansion to 1 atm for N2 and He, the isothermal upper
bound and expansion to vacuum, with the SpaceX rideshare 20 000 J and 100 psid
thresholds. Formulas: analysis/ch09_pressure.py."""
import importlib.util
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
spec = importlib.util.spec_from_file_location("ch09", VOL / "analysis/ch09_pressure.py")
ch09 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ch09)
apply_style()

V = ch09.V_T - ch09.v_liq(323.15)
p = np.logspace(np.log10(1.2e5), np.log10(1e8), 400)
fig, ax = plt.subplots(figsize=(7.2, 4.3))
ax.loglog(p / 1e5, [ch09.e_isothermal(x, V) for x in p], color=COLORS["grey"], lw=1.2, ls="--", label="isothermal to 1 atm (upper bound)")
ax.loglog(p / 1e5, [ch09.e_vacuum(x, V, 1.40) for x in p], color=COLORS["grey_light"], lw=1.2, ls="-.", label="N$_2$ to vacuum, $pV/(\\gamma-1)$")
ax.loglog(p / 1e5, [ch09.e_isentropic(x, V, 1.40) for x in p], color=COLORS["accent"], lw=2, label="N$_2$ isentropic to 1 atm")
ax.loglog(p / 1e5, [ch09.e_isentropic(x, V, 1.66) for x in p], color=COLORS["accent_2"], lw=1.5, label="He isentropic to 1 atm")
ax.axhline(20000, color=COLORS["accent_4"], lw=1)
ax.text(1.4, 24000, "20 000 J threshold", fontsize=8, color=COLORS["accent_4"])
p100 = (100 * 6894.757 + 101325) / 1e5
ax.axvline(p100, color=COLORS["accent_3"], lw=1)
ax.text(p100 * 1.06, 2.0, "100 psid\n(7.91 bar abs)", fontsize=8, color=COLORS["accent_3"])
pm = ch09.p_tank(323.15)
em = ch09.e_isentropic(pm, V, 1.40)
ax.plot([pm / 1e5], [em], "o", color=COLORS["accent"], ms=6)
ax.annotate(f"EOSAT-1 MEOP {pm/1e5:.2f} bar\n{em:.0f} J (N$_2$)", (pm / 1e5, em), xytext=(40, 120), fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color=COLORS["ink"], lw=0.7))
ax.set_xlim(1.2, 1000); ax.set_ylim(1, 2e5)
ax.set_xlabel("Ullage pressure (bar abs)")
ax.set_ylabel("Stored energy (J)")
ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=1, edgecolor="white")
fig.savefig(VOL / "figures/out/fig_v2_09_2_energy.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_09_2_energy.png")
