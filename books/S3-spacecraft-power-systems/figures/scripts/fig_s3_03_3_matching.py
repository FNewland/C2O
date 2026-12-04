#!/usr/bin/env python3
"""Figure 3.3 -- photocurrent available to each junction of an InGaP/GaAs/Ge stack from AM0
(ideal QE = 1 in each band) and after top-cell thinning to match top and middle
(analysis/ch03_cell.py)."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch03_cell.json")
Jt, Jm, Jb = (d[f"J_ideal_{k}_mA_cm2"]["value"] for k in ("InGaP", "GaAs", "Ge"))
Jmat = d["J_matched_ideal_mA_cm2"]["value"]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
x = [0, 1, 2]
ax.bar([i - 0.2 for i in x], [Jt, Jm, Jb], width=0.38, color=[st.C[1], st.C[2], st.C[4]], label="thick top cell (absorbs all above-gap light)")
ax.bar([i + 0.2 for i in x], [Jmat, Jmat, Jb], width=0.38, color="white", edgecolor=[st.C[1], st.C[2], st.C[4]], hatch="///", label="top cell thinned to match top and middle")
ax.axhline(17.2, color=st.C[0], ls="--", lw=1.2); ax.text(2.45, 17.9, "3G30-Adv Jsc 17.2 mA/cm²", fontsize=7.8, color=st.C[0], ha="right")
for i, (a, b) in enumerate(zip([Jt, Jm, Jb], [Jmat, Jmat, Jb])):
    ax.text(i - 0.2, a + 0.6, f"{a:.1f}", ha="center", fontsize=8); ax.text(i + 0.2, b + 0.6, f"{b:.1f}", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(["InGaP top", "GaAs middle", "Ge bottom"])
ax.set_ylabel("ideal photocurrent (mA/cm²)"); ax.set_ylim(0, 48); ax.legend(loc="upper left", fontsize=7.8)
ax.grid(axis="x", visible=False)
st.save(fig, "fig_s3_03_3_matching")
