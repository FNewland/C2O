#!/usr/bin/env python3
"""Figure 3.1 -- schematic band diagram of an illuminated p-n junction (not to scale)."""
import numpy as np
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
fig, ax = plt.subplots(figsize=(7.4, 3.4))
x = np.linspace(-3, 3, 400)
step = 0.6 * (1 + np.tanh(x / 0.45)) / 2          # band bending across the depletion region
Ec, Ev = 1.6 + step, 0.0 + step
ax.plot(x, Ec, color=st.C[0]); ax.plot(x, Ev, color=st.C[0])
ax.axvspan(-0.6, 0.6, color=st.BAND, lw=0)
ax.text(0, -0.55, "depletion region\n(built-in field)", ha="center", fontsize=8, color=st.C[0])
ax.text(-2.4, 2.4, "n-side emitter", fontsize=8.5); ax.text(1.6, 2.4, "p-side base", fontsize=8.5)
ax.text(2.95, 2.27, "$E_c$", fontsize=9, ha="right"); ax.text(2.95, 0.66, "$E_v$", fontsize=9, ha="right")
ax.plot([-2.9, -0.7], [1.45, 1.45], color=st.C[6], ls=":", lw=1); ax.text(-2.9, 1.28, "$E_{F,n}$", fontsize=8.5, color=st.C[6])
ax.plot([0.7, 2.9], [0.75, 0.75], color=st.C[6], ls=":", lw=1); ax.text(0.75, 0.80, "$E_{F,p}$", fontsize=8.5, color=st.C[6])
ax.text(-2.5, 1.99, "", fontsize=8)
# photon creates pair in base, electron drifts to n side
ax.annotate("", xy=(1.5, 2.2), xytext=(1.5, 0.6), arrowprops=dict(arrowstyle="-|>", color=st.C[1], lw=1.4))
ax.text(1.58, 1.25, "photon $h\\nu > E_g$\ncreates e⁻–h⁺ pair", fontsize=7.8, color=st.C[1])
ax.annotate("", xy=(-1.0, 1.62), xytext=(1.45, 2.22), arrowprops=dict(arrowstyle="-|>", color=st.C[2], lw=1.4))
ax.text(-1.3, 2.05, "electron diffuses, then\nis swept to the n side", fontsize=7.8, color=st.C[2], ha="center")
ax.annotate("", xy=(2.4, 0.57), xytext=(1.55, 0.57), arrowprops=dict(arrowstyle="-|>", color=st.C[3], lw=1.4))
ax.text(2.3, 0.2, "hole stays\nin the base", fontsize=7.8, color=st.C[3])
ax.annotate("", xy=(-0.4, 1.45), xytext=(-0.4, 0.75), arrowprops=dict(arrowstyle="<|-|>", color=st.C[6]))
ax.text(-0.33, 1.05, "$qV$", fontsize=7.8, ha="center", color=st.C[6])
ax.set_xlim(-3, 3); ax.set_ylim(-0.9, 2.7); ax.axis("off")
st.save(fig, "fig_s3_03_1_band")
