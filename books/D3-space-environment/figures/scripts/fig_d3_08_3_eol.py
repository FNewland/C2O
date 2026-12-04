"""Figure 8.3: EOSAT-1 array remaining power factor vs time: DDD/data-sheet method vs eps.yaml linear model."""
import json
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, ANA, load
setup()
m = load("ddd", "ch08_ddd_solar.py")
r = json.loads((ANA / "ch08_ddd_solar.out.json").read_text())
rf = (m.VMP * m.IMP) / (m.VMP[0] * m.IMP[0])
phi3 = r["head"]["phi_eq"]
t = np.linspace(0, 3, 61)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(t, 1 - 0.0275 * t, "k--", label="eps.yaml, 2.75 % per year")
for k, ls in ((1, "-"), (10, "-."), (30, ":")):
    ph3 = r["proton_weight_sensitivity"][str(k)]["phi_eq"]
    ax.plot(t, [m.rf_interp(ph3 * x / 3, rf) for x in t], ls, label=f"DDD method, proton weight x{k}")
ax.set_ylim(0.9, 1.005); ax.set_xlim(0, 3)
ax.set_xlabel("Years in orbit"); ax.set_ylabel("Remaining power factor (Pmp/Pmp,BOL)")
ax.legend(fontsize=8.5, loc="lower left")
save(fig, "fig_d3_08_3_eol.png")
