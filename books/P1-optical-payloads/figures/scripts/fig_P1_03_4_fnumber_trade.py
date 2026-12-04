#!/usr/bin/env python3
"""Figure 3.4 -- f-number trade: SNR(865), diffraction and system MTF at Nyquist,
aperture and depth of focus versus N (analysis/ch03_fnumber_trade.json)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

r = json.load(open(VOL / "analysis" / "ch03_fnumber_trade.json"))
cv = r["curve"]
N = [c["N"] for c in cv]
fig, axs = plt.subplots(1, 3, figsize=(11, 3.8))
a = axs[0]
a.plot(N, [c["865"]["snr"] for c in cv], label="865 nm, full resolution", color=cp.COLORS["accent_2"])
a.plot(N, [c["443"]["snr"] for c in cv], label="443 nm, full resolution", color=cp.COLORS["accent"])
a.set_ylabel("SNR at Ltyp")
a2 = a.twinx()
a2.plot(N, [c["865"]["snr_1km"] for c in cv], ls="--", color=cp.COLORS["accent_2"], lw=1.2)
a2.axhline(600, color=cp.COLORS["grey"], lw=0.8, ls=":")
a2.set_ylabel("SNR(865) at 1 km (dashed)")
a2.spines["right"].set_visible(True)
a2.grid(False)
a.legend(fontsize=7.5)
a = axs[1]
a.plot(N, [c["443"]["mtf_diff"] for c in cv], label="diffraction, 443 nm", color=cp.COLORS["accent"])
a.plot(N, [c["865"]["mtf_diff"] for c in cv], label="diffraction, 865 nm", color=cp.COLORS["accent_2"])
a.plot(N, [c["865"]["mtf_sys"] for c in cv], label="system across track, 865 nm", color=cp.COLORS["accent_2"], ls="--")
a.set_ylabel("MTF at Nyquist (90.9 cy/mm)")
a.legend(fontsize=7.5)
a = axs[2]
a.plot(N, [c["D_mm"] for c in cv], label="aperture D (mm)", color=cp.COLORS["accent_3"])
a.plot(N, [c["443"]["dof_um"] for c in cv], label="depth of focus 443 nm (± µm)", color=cp.COLORS["accent_4"])
a.legend(fontsize=7.5)
for a in axs:
    a.axvline(2.8, color=cp.COLORS["grey"], lw=0.8)
    a.set_xlabel("Working f-number N")
fig.tight_layout()
cp.save(fig, "fig_P1_03_4_fnumber_trade", VOL / "figures" / "out")
