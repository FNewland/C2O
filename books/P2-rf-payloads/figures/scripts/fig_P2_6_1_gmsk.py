#!/usr/bin/env python3
"""Fig 6.1 -- simulated AIS GMSK burst (BT 0.4, 9600 bit/s): spectrum with and without the maximum
EOSAT-1 Doppler, and the eye of the frequency discriminator output."""
import json
import math
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
G = json.load(open(S.ANALYSIS / "ch06_ais.json"))["G_gmsk"]
rng = np.random.default_rng(4)
sps = 32
bits = rng.integers(0, 2, 4000)
tb = np.arange(-3, 3, 1 / sps)
sig = math.sqrt(math.log(2)) / (2 * math.pi * 0.4)
g = np.exp(-tb**2 / (2 * sig**2)); g = g / g.sum() * 0.5 * math.pi / sps
f_inst = np.convolve(np.repeat(2 * bits - 1, sps), g, mode="same")
x = np.exp(1j * np.cumsum(f_inst))
fs = 9600 * sps
fd = 3810.0
xd = x * np.exp(2j * np.pi * fd * np.arange(x.size) / fs)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.2))
for sig_, lab, c in ((x, "No Doppler", S.COL["blue"]), (xd, "+3.81 kHz (EOSAT-1 maximum)", S.COL["orange"])):
    n = 2048
    segs = sig_[: (sig_.size // n) * n].reshape(-1, n) * np.hanning(n)
    P = np.mean(np.abs(np.fft.fftshift(np.fft.fft(segs, axis=1), axes=1)) ** 2, 0)
    f = np.fft.fftshift(np.fft.fftfreq(n, 1 / fs))
    a1.plot(f / 1e3, 10 * np.log10(P / P.max()), color=c, label=lab, lw=1.1)
a1.axvspan(-12.5, 12.5, color=S.COL["band"], lw=0)
a1.set_xlim(-30, 30); a1.set_ylim(-70, 12)
a1.set_xlabel("Frequency offset (kHz)"); a1.set_ylabel("PSD (dB, normalised)")
a1.legend(fontsize=7, loc="upper left")
a1.text(0, -67, "25 kHz channel", ha="center", fontsize=7, color=S.COL["grey"])
inst = f_inst * fs / (2 * np.pi) / 1e3
for k in range(100, 400):
    a2.plot(np.arange(2 * sps) / sps, inst[k * sps + sps // 2: k * sps + sps // 2 + 2 * sps], color=S.COL["blue"], lw=0.4, alpha=0.4)
a2.set_xlabel("Time (bit periods)"); a2.set_ylabel("Instantaneous frequency (kHz)")
a2.set_title(f"Eye, BT 0.4 (99 % bandwidth {G['obw99_hz']['0.4']/1e3:.2f} kHz)", fontsize=8.5)
fig.tight_layout()
S.save(fig, "fig_P2_6_1_gmsk")
