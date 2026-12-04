#!/usr/bin/env python3
"""Figure 2.2 -- EOSAT-1 beta angle and eclipse fraction over a year from the TLE epoch
(analysis/ch02_geometry.py, analytic J2 node + low-precision Sun), with the simulator's
SGP4/conical year-sweep range (power_budget.py, NUMBERS H1.4/H1.6) as bands."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch02_geometry.json")["_day_series"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.6, 4.8), sharex=True)
a1.axhspan(-31.2, -20.8, color=st.BAND, label="simulator range (SGP4)")
a1.plot(d["day"], d["beta"], color=st.C[0], label="analytic (this chapter)")
a1.set_ylabel("β (deg)"); a1.legend(loc="lower right"); a1.set_ylim(-34, -18)
a2.axhspan(0.351, 0.372, color=st.BAND, label="simulator range (conical)")
a2.plot(d["day"], d["frac"], color=st.C[1], label="analytic, cylindrical shadow")
a2.set_ylabel("eclipse fraction"); a2.set_xlabel("days from TLE epoch 2026-08-20")
a2.legend(loc="lower right"); a2.set_ylim(0.345, 0.378)
st.save(fig, "fig_s3_02_2_beta_year")
