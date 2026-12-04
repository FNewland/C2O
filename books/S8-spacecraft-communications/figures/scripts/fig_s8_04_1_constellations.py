#!/usr/bin/env python3
"""Figure 4.1: trajectories in the I/Q plane and envelope against time for SRRC BPSK, QPSK,
OQPSK (alpha 0.35) and GMSK (BT 0.5). Waveforms from analysis/ch04_occupied_bw.py."""
import sys, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
s = importlib.util.spec_from_file_location("ob", VOL / "analysis" / "ch04_occupied_bw.py")
ob = importlib.util.module_from_spec(s); s.loader.exec_module(ob)
apply_style()
kinds = [("bpsk", "BPSK (SRRC 0.35)"), ("qpsk", "QPSK (SRRC 0.35)"), ("oqpsk", "OQPSK (SRRC 0.35)"), ("gmsk", "GMSK (BT 0.5)")]
fig, axs = plt.subplots(2, 4, figsize=(10.0, 4.8), gridspec_kw={"height_ratios": [1.3, 1]})
for j, (k, t) in enumerate(kinds):
    x = ob.waveform(k, nsym=600, seed=11)
    x = x / np.sqrt(np.mean(np.abs(x) ** 2))
    core = x[20 * ob.SPS: -20 * ob.SPS]
    a = axs[0, j]
    a.plot(core.real, core.imag, color=COLORS["accent"], lw=0.4, alpha=0.6)
    a.set_aspect("equal"); a.set_xlim(-2, 2); a.set_ylim(-2, 2); a.set_title(t, fontsize=8.5)
    a.set_xticks([-1, 0, 1]); a.set_yticks([-1, 0, 1])
    b = axs[1, j]
    n = 40 * ob.SPS
    tt = np.arange(n) / ob.SPS
    b.plot(tt, np.abs(core[:n]), color=COLORS["accent_2"], lw=1.0)
    b.set_ylim(0, 2.0); b.set_xlabel("Time (symbols)", fontsize=8)
    if j == 0:
        b.set_ylabel("Envelope |s(t)| / rms", fontsize=8); a.set_ylabel("Q", fontsize=8)
    a.set_xlabel("I", fontsize=8)
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_04_1_constellations.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
