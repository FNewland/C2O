#!/usr/bin/env python3
"""Figure 15.3 - RSSI as the simulator defines it, and the AGC reading, against elevation, with thresholds."""
import json, math
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
Re, h, C, f = 6371.0, 513.0, 299792458.0, 2200e6
def rng(e):
    e = np.radians(e); r = Re+h
    return np.sqrt(r*r-(Re*np.cos(e))**2) - Re*np.sin(e)
el = np.linspace(5, 90, 200)
rssi = 6.0103 - 20*np.log10(4*np.pi*rng(el)*1e3*f/C) + 30
fig, ax = plt.subplots(figsize=(6.2, 3.7))
ax.plot(el, rssi, color="#1f4e79", lw=2, label="RSSI = EIRP - FSPL + 30 (dBm)")
ax.axhline(-105, color="#c55a11", ls="--", lw=1.4); ax.text(60, -104.3, "cmd_loss_rssi_threshold -105 dBm", fontsize=7.5, color="#c55a11")
ax.axhline(-100, color="#6e6e6e", ls=":", lw=1.2); ax.text(60, -99.3, "manual 05 marginal -100 dBm", fontsize=7.5, color="#6e6e6e")
ax.axhline(-126, color="#6a1b9a", ls="--", lw=1.2); ax.text(52, -125.3, "AGC yellow-low -66 dB (RSSI -126 dBm)", fontsize=7.5, color="#6a1b9a")
ax.axhline(-130, color="#b8860b", ls="--", lw=1.2); ax.text(52, -132.0, "AGC red-low -70 dB (RSSI -130 dBm)", fontsize=7.5, color="#b8860b")
ax.set_xlabel("Elevation (deg)"); ax.set_ylabel("RSSI (dBm)"); ax.set_xlim(5, 90); ax.set_ylim(-134, -96)
ax.grid(alpha=0.3, lw=0.5); ax.legend(fontsize=8, frameon=False, loc="center right")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_15_3_rssi_agc.png", dpi=200)
