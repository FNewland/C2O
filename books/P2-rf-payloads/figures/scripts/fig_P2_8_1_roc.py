#!/usr/bin/env python3
"""Fig 8.1 -- energy-detector ROC in a 25 kHz bandwidth for a 26.7 ms burst and a 100 ms dwell
(exact chi-square statistics, as ch08_geoloc.py)."""
import numpy as np
from scipy import stats
import p2style as S
import matplotlib.pyplot as plt

S.apply()
pfa = np.logspace(-8, 0, 300)
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for T, ls in ((26.667e-3, "-"), (0.1, "--")):
    m = int(25e3 * T)
    for snr_db, c in ((-12, S.COL["grey"]), (-9, S.COL["blue"]), (-6, S.COL["orange"])):
        thr = stats.chi2.isf(pfa, 2 * m)
        pdv = stats.ncx2.sf(thr, 2 * m, 2 * m * 10 ** (snr_db / 10))
        ax.semilogx(pfa, pdv, color=c, ls=ls, label=f"{T*1e3:.1f} ms, SNR {snr_db} dB")
ax.set_xlabel("Probability of false alarm"); ax.set_ylabel("Probability of detection")
ax.set_ylim(0, 1.02); ax.legend(fontsize=7, ncol=2, loc="lower right")
fig.tight_layout()
S.save(fig, "fig_P2_8_1_roc")
