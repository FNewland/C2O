#!/usr/bin/env python3
"""Fig 5.3 -- CIC decimator response, passband droop and alias bands (parameters from ch05_adc_sdr.json)."""
import json
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
e = json.load(open(S.ANALYSIS / "ch05_adc_sdr.json"))["E_ddc"]
fs, R, N = e["fs_in"], e["R_cic"], e["N_cic"]
f = np.linspace(1, fs / 2, 20000)
x = np.pi * f / fs
h = np.abs(np.sin(R * x) / (R * np.sin(x))) ** N
fig, ax = plt.subplots(figsize=(7.0, 3.3))
ax.plot(f / 1e3, 20 * np.log10(np.maximum(h, 1e-12)), color=S.COL["blue"])
fo = fs / R
for k in range(1, R // 2 + 1):
    ax.axvspan((k * fo - 12.5e3) / 1e3, (k * fo + 12.5e3) / 1e3, color=S.COL["band2"], lw=0)
ax.axvspan(0, 12.5, color=S.COL["band"], lw=0)
ax.annotate(f"droop at 12.5 kHz: {e['cic_droop_12k5_db']:.2f} dB", xy=(12.5, -1), xytext=(60, -25), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.annotate(f"worst alias band: {e['cic_alias_att_db']:.0f} dB", xy=(fo / 1e3 - 12.5, e["cic_alias_att_db"]),
            xytext=(260, -60), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
ax.set_ylim(-160, 5)
ax.set_xlim(0, fs / 2e3)
ax.set_xlabel("Input frequency offset from the channel centre (kHz)")
ax.set_ylabel("CIC response (dB)")
fig.tight_layout()
S.save(fig, "fig_P2_5_3_cic")
