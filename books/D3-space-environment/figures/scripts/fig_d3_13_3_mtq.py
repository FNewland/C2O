#!/usr/bin/env python3
"""Figure 13.3: magnetorquer dump torque available against momentum stored along each body
axis over one orbit (1.6 A m^2 rods, IGRF-14 field in the NOMINAL frame), with the
residual-dipole and aerodynamic disturbance levels. Data: analysis/ch13_mtq_authority.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

o = json.loads((VOL / "analysis" / "ch13_mtq_authority.out.json").read_text())
d = o["dump_series_first_orbit"]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for n, c in zip("XYZ", (P.COLORS["accent"], P.COLORS["accent_3"], P.COLORS["accent_2"])):
    ax.semilogy(d["t_min"], [v * 1e6 for v in d[f"tdump_{n}_Nm"]], color=c, label=f"momentum along body {n}")
ax.axhline(o["res_torque_max_Nm"] * 1e6, color=P.COLORS["grey"], ls="--", lw=1.2)
ax.text(2, o["res_torque_max_Nm"] * 1e6 * 1.25, "residual-dipole torque, maximum", fontsize=8, color=P.COLORS["grey"])
ax.axhline(o["aero_torque_F200_Nm"] * 1e6, color=P.COLORS["accent_4"], ls=":", lw=1.2)
ax.text(2, o["aero_torque_F200_Nm"] * 1e6 * 1.25, "aerodynamic torque, F10.7 = 200", fontsize=8, color=P.COLORS["accent_4"])
ax.set_xlabel("Time from TLE epoch (min)")
ax.set_ylabel(r"Torque ($\mu$N m)")
ax.set_xlim(0, max(d["t_min"]))
ax.set_ylim(0.05, 200)
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
out = P.save(fig, "fig_d3_13_3_mtq", VOL / "figures" / "out", strict=False)
print(out)
