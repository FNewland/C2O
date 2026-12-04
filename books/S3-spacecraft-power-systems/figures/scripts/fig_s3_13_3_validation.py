#!/usr/bin/env python3
"""Figure 13.3 -- closed-form orbit-average generation (Chapter 2) against the
simulator over a year at EOL (25 dates), and the attribution of the
difference. Data: out/ch13_validation.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch13_validation.json")["rows"]
day = np.array([r["day"] for r in d])
fig, (a, b) = plt.subplots(2, 1, figsize=(6.8, 5.4), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
a.plot(day, [r["closed_an"] for r in d], color=C[0], marker="o", ms=3, label="closed form, analytic beta")
a.plot(day, [r["sim"] for r in d], color=C[1], marker="s", ms=3, label="simulator (eps_basic, SGP4)")
a.plot(day, [r["rep_track"] for r in d], color=C[2], ls="--", lw=1.2, label="simulator replica, drive tracking through eclipse")
a.set_ylabel("generation (W)"); a.legend(loc="lower left", fontsize=7.6)
a.set_title("EOSAT-1 orbit-average generation, 3-year EOL, nominal attitude", loc="left")
keys = [("d_sada", "SADA parked in eclipse", C[3]), ("d_beta", "beta difference", C[0]),
        ("d_shadow", "shadow model", C[5]), ("d_noise", "noise", C[6])]
w = 9
pos = np.zeros(len(d)); neg = np.zeros(len(d))
for k, lab, col in keys:
    v = np.array([r[k] for r in d])
    base = np.where(v >= 0, pos, neg)
    b.bar(day, v, w, bottom=base, color=col, label=lab)
    pos += np.where(v >= 0, v, 0); neg += np.where(v < 0, v, 0)
b.plot(day, [r["closed_an"] - r["sim"] for r in d], color="black", lw=1.2, marker=".", label="total difference")
b.axhline(0, color="black", lw=0.6)
b.set_ylabel("closed form - simulator (W)"); b.set_xlabel("days after the TLE epoch (2026-08-20)")
b.legend(ncol=3, fontsize=7.2, loc="upper center", bbox_to_anchor=(0.5, -0.28))
save(fig, "fig_s3_13_3_validation")
