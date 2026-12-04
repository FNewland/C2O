#!/usr/bin/env python3
"""Figure 12.2: radiative-equilibrium temperature bands per surface (isolated plate radiating
from its outer face; wing radiating from both sides) for the hot and cold cases, and the
single-node body temperature. Bars span eclipse minimum to sunlit peak; markers show the
temperature at orbit-average absorbed flux. Data: analysis/ch12_thermal_env.out.json."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
j = st.load_json("ch12_thermal_env.out.json")["12d_cases"]
faces = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
labels = ["+X", "−X", "+Y", "−Y", "+Z", "−Z", "wing\n(2-sided)", "body\nnode"]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
for k, (case, col, off) in enumerate((("cold", st.C["blue"], -0.17), ("hot", st.C["orange"], 0.17))):
    c = j[case]
    lo = [max(c["faces"][f]["T_min_C"], -150) for f in faces] + [max(c["wing_two_sided"]["T_min_C"], -150)]
    hi = [c["faces"][f]["T_peak_C"] for f in faces] + [c["wing_two_sided"]["T_peak_C"]]
    av = [c["faces"][f]["T_orbit_avg_flux_C"] for f in faces] + [c["wing_two_sided"]["T_avgflux_C"]]
    x = np.arange(7) + off
    ax.vlines(x, lo, hi, color=col, lw=7, alpha=0.55, label=f"{case} case: eclipse to sunlit peak")
    ax.plot(x, av, "o", color=col, ms=5, label=f"{case} case: orbit-average flux")
    ax.plot(7 + off, c["body"]["T_body_C"], "s", color=col, ms=7)
ax.axhline(-150, color=st.C["grey"], lw=0.8, ls=":")
ax.text(3.7, -146, "+Z (zenith) has no environmental input in eclipse and falls without limit; clipped at −150 °C",
        fontsize=7.5, color=st.C["grey"], ha="center")
ax.set_xticks(range(8)); ax.set_xticklabels(labels)
ax.set_ylabel("Equilibrium temperature (°C)")
ax.set_ylim(-160, 140)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8)
st.save(fig, "fig_d3_12_2_equilibrium")
