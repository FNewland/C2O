#!/usr/bin/env python3
"""Figure 4.2: power spectral density against frequency normalised to the symbol rate for
unfiltered BPSK, SRRC (alpha 0.35) BPSK/QPSK, OQPSK and GMSK BT 0.5; occupied bandwidth
(1+alpha)Rs and the +/-250 % out-of-band/spurious boundary of the occupied bandwidth marked.
Data: analysis/ch04_occupied_bw.py --psd analysis/ch04_psd.npz (rerun here)."""
import sys, subprocess
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
npz = VOL / "analysis" / "ch04_psd.npz"
subprocess.run([sys.executable, str(VOL / "analysis" / "ch04_occupied_bw.py"), "--psd", str(npz)], check=True, capture_output=True)
d = np.load(npz)
apply_style()
fig, ax = plt.subplots(figsize=(8.0, 4.0))
for k, lab, c in (("bpsk_nrz", "BPSK, unfiltered NRZ", COLORS["grey"]), ("qpsk", "BPSK or QPSK, SRRC 0.35", COLORS["accent"]),
                  ("oqpsk", "OQPSK, SRRC 0.35", COLORS["accent_3"]), ("gmsk", "GMSK BT 0.5 (per bit rate)", COLORS["accent_2"])):
    f, p = d[f"{k}_f"], d[f"{k}_p"]
    ref = np.max(p)
    ax.plot(f, 10 * np.log10(np.maximum(p / ref, 1e-12)), color=c, lw=1.2, label=lab, ls="--" if k == "oqpsk" else "-")
bw = 1.35
for v in (bw / 2, -bw / 2):
    ax.axvline(v, color=COLORS["ink"], lw=0.8)
for v in (2.5 * bw, -2.5 * bw):
    ax.axvline(v, color=COLORS["accent_4"], lw=0.8, ls=":")
ax.text(bw / 2 + 0.05, -5, "occupied\n(1+α)Rs", fontsize=7)
ax.text(2.5 * bw - 0.05, -5, "±250 % of\noccupied BW", fontsize=7, ha="right", color=COLORS["accent_4"])
ax.set_xlim(-4, 4); ax.set_ylim(-80, 3)
ax.set_xlabel("Frequency offset / symbol rate"); ax.set_ylabel("PSD relative to peak (dB)")
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=4)
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_04_2_psd.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
