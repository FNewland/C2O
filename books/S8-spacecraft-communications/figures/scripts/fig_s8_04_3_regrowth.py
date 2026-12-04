#!/usr/bin/env python3
"""Figure 4.3: (a) output spectra of SRRC QPSK through a Rapp p=2 PA at 20, 3 and 0 dB input
back-off; (b) adjacent-channel power ratio against output back-off for QPSK, OQPSK and GMSK.
Data: analysis/ch04_pa_regrowth.py --series analysis/ch04_regrowth.npz (rerun here)."""
import sys, subprocess
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
npz = VOL / "analysis" / "ch04_regrowth.npz"
subprocess.run([sys.executable, str(VOL / "analysis" / "ch04_pa_regrowth.py"), "--series", str(npz)], check=True, capture_output=True)
d = np.load(npz)
apply_style()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.4, 3.8))
for ibo, c in ((20, COLORS["accent"]), (3, COLORS["accent_5"]), (0, COLORS["accent_2"])):
    f, p = d[f"qpsk_{ibo}_f"], d[f"qpsk_{ibo}_p"]
    ref = np.median(p[np.abs(f) < 0.3])
    a1.plot(f, 10 * np.log10(np.maximum(p / ref, 1e-12)), color=c, lw=1.1, label=f"IBO {ibo} dB")
a1.axvspan(-0.675, 0.675, color=COLORS["band"], lw=0)
a1.set_xlim(-3, 3); a1.set_ylim(-75, 5)
a1.set_xlabel("Frequency offset / symbol rate"); a1.set_ylabel("PSD relative to in-band (dB)")
a1.legend(fontsize=7, loc="upper right"); a1.set_title("QPSK, SRRC 0.35, Rapp p = 2", fontsize=9)
a2.plot(d["qpsk_obo"], d["qpsk_acpr"], "o-", color=COLORS["accent"], ms=3, label="QPSK")
a2.plot(d["oqpsk_obo"], d["oqpsk_acpr"], "s--", color=COLORS["accent_3"], ms=3, label="OQPSK")
a2.plot(d["qpsk_obo"], d["gmsk_acpr"], "-", color=COLORS["accent_2"], label="GMSK BT 0.5 (constant)")
a2.axhline(-30, color=COLORS["grey"], lw=0.8, ls=":")
a2.set_xlabel("Output back-off from saturation (dB)"); a2.set_ylabel("Adjacent-channel power ratio (dB)")
a2.set_xlim(0, 12.5); a2.set_ylim(-55, -15); a2.legend(fontsize=7, loc="upper right")
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_04_3_regrowth.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
