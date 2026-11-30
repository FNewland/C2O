"""appD_funcube_coherence: the FUNcube 1200 Hz symbol-clock line against its two controls, peak/noise vs integration
length. Data: docs/v3/INTEGRITY.md section 4 (FUNcube-1 table; satlink.cli.integrity --baud 1200, 60-200 s).
The rising line (+10 dB per decade from the measured 0.5 s point) is illustrative only."""
from _sr1 import *
import numpy as np
L = np.array([0.5, 1, 2, 5, 10, 20])
line = [8.1, 9.0, 9.4, 10.7, 11.3, 11.6]; off = [7.7, 8.4, 9.2, 9.7, 10.4, 10.6]; sim = [7.8, 8.7, 9.4, 9.8, 10.8, 10.2]
fig, ax = plt.subplots(figsize=(W, 2.6))
ax.semilogx(L, line[0] + 10 * np.log10(L / L[0]), "-", color=GREEN, lw=0.9,
            label="illustrative: +10 dB per decade (a recording that keeps time)")
ax.semilogx(L, line, "-o", color=MAG, ms=3.5, lw=1.3, label="1200 Hz symbol-clock line (60–200 s)")
ax.semilogx(L, off, "--s", color=GREY, ms=3.2, lw=1.1, label="off-line control (10 search widths away)")
ax.semilogx(L, sim, ":^", color=TEAL, ms=3.5, lw=1.2, label="noise-only simulation, same processing")
ax.set_xlabel("integration length L (s)"); ax.set_ylabel("peak / noise (dB)")
ax.set_xticks(L); ax.set_xticklabels(["0.5", "1", "2", "5", "10", "20"]); ax.minorticks_off()
ax.set_ylim(6, 25.5)
ax.legend(loc="upper left", fontsize=7, handlelength=2.2, borderaxespad=0.1)
fig.tight_layout()
save(fig, "appD_funcube_coherence")
