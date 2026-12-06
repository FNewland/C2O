"""Figure 13.2: tank pressure, thrust and Isp against propellant used, isothermal (prop.yaml) and adiabatic limit (analysis/ch13_blowdown.py)."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))
import numpy as np
import matplotlib.pyplot as plt
from c2o_core.plotting import apply_style, save, COLORS
apply_style()
OUT = VOL / "figures" / "out"
def J(name):
    return json.loads((VOL / "analysis" / f"{name}_out.json").read_text())
import ch09_common as C
p = C.former_prop()      # former monopropellant module (worked design of Chapter 13)
v_t = p["tank_volume_cm3"]; rho = p["propellant_density_kg_m3"]; m0 = p["propellant_mass_kg"]; p0 = p["tank_pressure_bol_bar"]
vu0 = v_t - m0 / rho * 1e6
used = np.linspace(0, m0, 200)
vu = v_t - (m0 - used) / rho * 1e6
P_iso = p0 * vu0 / vu
P_ad = p0 * (vu0 / vu) ** 1.4
isp = p["isp_eol_s"] + (p["isp_bol_s"] - p["isp_eol_s"]) * (P_iso - p["tank_pressure_eol_bar"]) / (p0 - p["tank_pressure_eol_bar"])
fig, axs = plt.subplots(1, 3, figsize=(9.0, 3.2))
axs[0].plot(used * 1e3, P_iso, label="isothermal (prop.yaml)"); axs[0].plot(used * 1e3, P_ad, ls="--", label="adiabatic limit")
axs[0].axhline(6.0, color=COLORS["grey"], lw=0.8, ls=":"); axs[0].text(5, 6.3, "arm interlock 6 bar", fontsize=7, color=COLORS["grey"])
axs[0].set_ylabel("tank pressure (bar)"); axs[0].legend(fontsize=7)
axs[1].plot(used * 1e3, p["thrust_bol_n"] * P_iso / p0); axs[1].plot(used * 1e3, p["thrust_bol_n"] * P_ad / p0, ls="--")
axs[1].set_ylabel("thrust (N)")
axs[2].plot(used * 1e3, isp); axs[2].set_ylabel("specific impulse (s)")
for a in axs: a.set_xlabel("propellant used (g)")
fig.tight_layout()
save(fig, "fig_s5_13_2_blowdown", OUT, strict=False)
