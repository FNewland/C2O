#!/usr/bin/env python3
"""Figure 10.3: cumulative ram-face AO fluence over the 2-year active phase for constant
F10.7 = 70/140/200 and along the SWPC Cycle 25 forecast (predicted, 75 % bounds), with the
fluence that erodes 25 um of Kapton H. Data: analysis/ch10_ao_fluence.out.json."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
j = st.load_json("ch10_ao_fluence.out.json")
fig, ax = plt.subplots(figsize=(7.0, 4.0))
yrs = np.linspace(0, 2, 50)
for k, f in enumerate((70, 140, 200)):
    F = j["10c_fluence_constant"][f"F{f}"]["+X (ram)"]
    ax.plot(yrs, F * yrs / 2 / 1e21, color=st.C["grey"], ls=[":", "-.", "--"][k], lw=1.2, label=f"constant F10.7 = {f}")
for key, col, lab in (("predicted_f10.7", st.C["blue"], "SWPC forecast, predicted"),
                      ("high75_f10.7", st.C["orange"], "SWPC forecast, high 75 %"),
                      ("low75_f10.7", st.C["green"], "SWPC forecast, low 75 %")):
    c = j["10c_fluence_forecast"][key]["curve"]
    ax.plot([0] + [(i + 1) / 12 for i in range(len(c))], [0] + [x[3] / 1e21 for x in c], color=col, label=lab)
kap = 25e-4 / 3.0e-24
ax.axhline(kap / 1e21, color=st.C["purple"], lw=1)
ax.text(0.05, kap / 1e21 * 1.03, "fluence that erodes 25 µm Kapton H", fontsize=8.5, color=st.C["purple"])
ax.set_xlabel("Years from 2026-08-20")
ax.set_ylabel("Ram-face AO fluence (10²¹ atoms/cm²)")
ax.set_xlim(0, 2); ax.set_ylim(0, 1.9)
ax.legend(loc="upper left", fontsize=8, bbox_to_anchor=(0.0, 0.93))
st.save(fig, "fig_d3_10_3_fluence")
