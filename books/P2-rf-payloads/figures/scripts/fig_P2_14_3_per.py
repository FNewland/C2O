#!/usr/bin/env python3
"""Fig 14.3 -- simulated AIS packet-error rate against C/N in 25 kHz (data: analysis/ch14_per_curve.json)."""
import json
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch14_per_curve.json"))
cn = np.array([float(k) for k in d["per"]])
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for key, lab, c, ls in (("per_coh", "Ideal coherent reference (MSK, genie sync)", S.COL["grey"], "--"),
                        ("per_diff_clean", "GMSK BT 0.4, differential detector, no impairments", S.COL["blue"], "-"),
                        ("per_diff", "Same, with Doppler, ship oscillator and IQ imbalance", S.COL["orange"], "-")):
    y = np.array([d["per"][k][key] for k in d["per"]])
    m = y > 0
    ax.semilogy(cn[m], y[m], ls=ls, marker="o", ms=3, color=c, label=lab)
ax.axhline(0.2, color=S.COL["ink"], lw=0.8, ls=":")
ax.text(14.2, 0.23, "PER 20 %", fontsize=7.5)
x20 = d["cn_for_per_diff_20pct_db"]
ax.axvline(x20, color=S.COL["orange"], lw=0.8, ls=":")
ax.text(x20 + 0.2, 2e-3, f"{x20:.1f} dB", color=S.COL["orange"], fontsize=7.5)
ax.axvline(18.6, color=S.COL["green"], lw=0.8, ls=":")
ax.text(15.3, 4e-3, "horizon C/N\nwith pre-LNA\nfilter 18.6 dB", color=S.COL["green"], fontsize=7.2)
ax.set_xlabel("C/N in the 25 kHz channel (dB)")
ax.set_ylabel("Packet-error rate")
ax.set_ylim(5e-4, 1.2)
ax.set_xlim(-0.5, 20)
ax.legend(loc="lower left", fontsize=7.4)
fig.tight_layout()
S.save(fig, "fig_P2_14_3_per")
