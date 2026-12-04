"""Fig 2.2 -- received AIS power at EOSAT-1 from nadir to the horizon (H1 model):
Class A (12.5 W) and Class B (2 W) ships, noise floor and the 10 dB C/N requirement."""
import math

import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
lb = S.load_module("ch02_link_budget")
els = np.linspace(0, 90, 361)
gr, prA, prB, L = [], [], [], []
for e in els:
    d, eta, lc = lb.geometry(e)
    fs = lb.fspl_db(lb.F_AIS, d * 1e3)
    gr.append(lb.RE * math.radians(lc)); L.append(fs)
    prA.append(lb.R["budget_line_items"]["eirp_dbm"] - lb.L_POL - fs)
    prB.append(lb.P_SHIP_B_DBM - lb.FEEDER - lb.L_POL - fs)
gr = np.array(gr)
N = lb.R["noise"]["n_dbm"]
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.plot(gr, prA, color=S.COL["blue"], label="Class A ship, 12.5 W")
ax.plot(gr, prB, color=S.COL["orange"], label="Class B ship, 2 W")
ax.axhline(N, color=S.COL["grey"], lw=1, ls=":")
ax.text(30, N + 0.6, f"noise in 25 kHz, T_sys = {lb.R['noise']['t_sys_k']:.0f} K: {N:.1f} dBm", fontsize=7.8, color=S.COL["grey"])
ax.axhline(N + 10, color=S.COL["purple"], lw=1, ls="--")
ax.text(30, N + 10.6, f"required C/N 10 dB: {N + 10:.1f} dBm", fontsize=7.8, color=S.COL["purple"])
ax.annotate(f"nadir {prA[-1]:.1f} dBm", xy=(0, prA[-1]), xytext=(300, prA[-1] + 1.5), fontsize=7.8,
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate(f"horizon {prA[0]:.1f} dBm\n(14.1 dB below nadir)", xy=(gr[0], prA[0]), xytext=(1700, -100.5), fontsize=7.8,
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.set_xlabel("Ground range from the sub-satellite point (km)")
ax.set_ylabel("Received power at the antenna port (dBm)")
ax.set_xlim(0, 2500); ax.set_ylim(-132, -92)
ax.legend(loc="center right", fontsize=8)
S.save(fig, "fig_P2_2_3_ais_budget")
