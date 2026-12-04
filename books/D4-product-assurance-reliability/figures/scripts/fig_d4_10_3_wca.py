#!/usr/bin/env python3
"""Fig 10.3 -- Monte Carlo distribution of the bus-voltage telemetry error at 26.1 V (aocs_safe_v),
with the extreme-value and RSS bounds. Samples written by analysis/ch10_wca.py."""
import json, subprocess, sys
import numpy as np
import matplotlib.pyplot as plt
import style_ch09_12 as S
S.apply()
A = S.ROOT / "books/D4-product-assurance-reliability/analysis"
R = json.loads(subprocess.check_output([sys.executable, str(A / "ch10_wca.py"), "--json"]))
x = np.load(A / "data/ch10_wca_samples.npy") * 1000
fig, ax = plt.subplots(figsize=(6.6, 3.3))
ax.hist(x, bins=80, color=S.BLUE, alpha=0.75)
for v, lab, c, ls in ((R["aocs_safe_eva_low_V"], "EVA", S.ORANGE, "-"), (R["aocs_safe_eva_high_V"], None, S.ORANGE, "-"),
                      (-R["aocs_safe_rss_3sigma_V"], "RSS 3σ", S.GREEN, "--"), (R["aocs_safe_rss_3sigma_V"], None, S.GREEN, "--"),
                      (-R["gap_aocs_cascade_V"] / 2, "half the 0.2 V gap", S.PURPLE, ":"), (R["gap_aocs_cascade_V"] / 2, None, S.PURPLE, ":")):
    ax.axvline(v * 1000, color=c, ls=ls, lw=1.4, label=lab)
ax.set_xlabel("Telemetry error at 26.1 V (mV)"); ax.set_ylabel("Samples (of 50 000)")
ax.legend(fontsize=7.5, loc="upper right")
S.save(fig, "fig_d4_10_3_wca")
