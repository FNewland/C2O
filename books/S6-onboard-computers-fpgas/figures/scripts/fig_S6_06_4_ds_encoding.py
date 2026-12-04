#!/usr/bin/env python3
"""Fig 6.4 -- SpaceWire data-strobe encoding of a data character (0x5A after a preceding data
character 0x00): D carries the bits, S toggles whenever D does not, so D xor S toggles every bit."""
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt

apply()
prev, byte = 0x00, 0x5A
data_lsb = [(byte >> i) & 1 for i in range(8)]
flag = 0
# odd parity over previous data bits + this parity + this flag
p = 1 ^ ((bin(prev).count("1") + flag) & 1)
bits = [p, flag] + data_lsb
names = ["P", "F"] + [f"d{i}" for i in range(8)]
D, S = [], []
d_prev, s_prev = 0, 0
for b in bits:
    if b == d_prev: s_prev ^= 1
    D.append(b); S.append(s_prev); d_prev = b
clk = [d ^ s for d, s in zip(D, S)]
fig, axs = plt.subplots(3, 1, figsize=(6.6, 3.0), sharex=True)
for ax, sig, lab, col in zip(axs, (D, S, clk), ("Data D", "Strobe S", "D xor S (recovered clock)"), (C["blue"], C["orange"], C["grey"])):
    x = []; y = []
    for i, v in enumerate(sig): x += [i, i + 1]; y += [v, v]
    ax.plot(x, y, color=col, lw=1.6); ax.set_ylim(-0.3, 1.4); ax.set_yticks([])
    ax.set_ylabel(lab, rotation=0, ha="right", va="center", fontsize=8)
    ax.spines["left"].set_visible(False)
    for i in range(len(bits) + 1): ax.axvline(i, color=C["light"], lw=0.4)
for i, n in enumerate(names):
    axs[0].text(i + 0.5, 1.15, f"{n}={bits[i]}", ha="center", fontsize=7)
axs[2].set_xticks([]); axs[2].set_xlabel("Bit periods: parity, data/control flag, then data bits LSB first")
save(fig, "fig_S6_06_4_ds_encoding")
