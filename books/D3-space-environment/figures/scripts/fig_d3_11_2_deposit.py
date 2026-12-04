#!/usr/bin/env python3
"""Figure 11.2: molecular deposit on the EOSAT-1 FPA window over the 2-year phase for three
contamination-control plans (desorption energy 100 kJ/mol) and two at 110 kJ/mol, against the
proposed X-8 allocation (1 % loss at 443 nm = 10 nm). Data: analysis/data/ch11_deposit.npy."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch11_deposit.npy")
j = st.load_json("ch11_contamination.out.json")
t = d[:, 0] / 365.25
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.plot(t, d[:, 1], color=st.C["blue"], label="A: no bake-out ($E_d$ 100)")
ax.plot(t, d[:, 2], color=st.C["green"], label="B: parts bake 125 °C, 24 h ($E_d$ 100)")
ax.plot(t, d[:, 3], color=st.C["orange"], lw=1.2, label="C: no bake, 6 h at +50 °C every 90 days ($E_d$ 100)")
ax.plot(t, d[:, 5], color=st.C["blue"], ls="--", label="A at $E_d$ 110")
ax.plot(t, d[:, 4], color=st.C["orange"], ls="--", lw=1.2, label="C at $E_d$ 110")
lim = j["11c_alloc_max_deposit_nm"]
ax.axhline(lim, color=st.C["purple"], lw=1.2)
ax.text(0.02, lim * 1.05, "X-8 allocation: 1 % loss at 443 nm", fontsize=8.5, color=st.C["purple"])
ax.set_xlim(0, 2); ax.set_ylim(0, 26)
ax.set_xlabel("Years in orbit")
ax.set_ylabel("Deposit on FPA window (nm)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=8)
st.save(fig, "fig_d3_11_2_deposit")
