#!/usr/bin/env python3
"""Figure 3.4 -- I-V and P-V curves of the EOSAT-1 cell (single-diode fit to the AZUR 3G30-Adv
datasheet point, EXT-S3-01/02/09) at 28, 65 and -60 degC (analysis/ch03_cell.py)."""
import numpy as np
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch03_cell.json")["_curves"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 3.5))
for (k, lab), col in zip([("+28", "28 °C (reference)"), ("+65", "65 °C (sunlit, eps.yaml)"), ("-60", "−60 °C (eclipse exit, EXT-S3-07)")],
                         [st.C[0], st.C[1], st.C[5]]):
    V = np.array(d[k]["V"]); I = np.array(d[k]["I"])
    a1.plot(V, I * 1000, color=col, label=lab)
    P = V * I; i = int(np.argmax(P))
    a2.plot(V, P, color=col, label=lab); a2.plot(V[i], P[i], "o", color=col, ms=4)
    a2.annotate(f"{P[i]:.2f} W\n@ {V[i]:.2f} V", (V[i], P[i]), textcoords="offset points", xytext=(-48, 4), fontsize=7.4, color=col)
a1.set_xlabel("cell voltage (V)"); a1.set_ylabel("cell current (mA)"); a1.set_xlim(0, 3.4); a1.set_ylim(0, 600)
a2.set_xlabel("cell voltage (V)"); a2.set_ylabel("cell power (W)"); a2.set_xlim(0, 3.4); a2.set_ylim(0, 1.6)
a1.legend(loc="lower left", fontsize=7.6)
st.save(fig, "fig_s3_03_4_iv_temp")
