"""Eb/N0 vs BER for common modulations (AWGN, theoretical) and a coded curve."""
from math import erfc
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, save

apply_style()
fig, ax = plt.subplots(figsize=(6.0, 5.0))

erfc_v = np.vectorize(erfc)


def Q(x):
    return 0.5 * erfc_v(x / np.sqrt(2))


EbN0_dB = np.linspace(0, 14, 561)
EbN0 = 10 ** (EbN0_dB / 10)

ber_bpsk = Q(np.sqrt(2 * EbN0))                                  # BPSK / Gray QPSK
M = 8
ber_8psk = (2 / np.log2(M)) * Q(np.sqrt(2 * np.log2(M) * EbN0) * np.sin(np.pi / M))  # Gray 8-PSK
ber_fsk = 0.5 * np.exp(-EbN0 / 2)                                 # non-coherent binary FSK
# Coded curves approximated as the BPSK curve shifted by the §11.6.2 coding gains at BER 1e-6
G_CONV, G_CONCAT = 5.5, 7.5
ber_conv = Q(np.sqrt(2 * 10 ** ((EbN0_dB + G_CONV) / 10)))
ber_cat = Q(np.sqrt(2 * 10 ** ((EbN0_dB + G_CONCAT) / 10)))

ax.semilogy(EbN0_dB, ber_bpsk, lw=2.0, color=COLORS["accent"], label="BPSK / QPSK, uncoded")
ax.semilogy(EbN0_dB, ber_8psk, lw=2.0, color=COLORS["accent_2"], label="8-PSK, uncoded")
ax.semilogy(EbN0_dB, ber_fsk, lw=2.0, color=COLORS["grey"], label="Non-coherent FSK")
ax.semilogy(EbN0_dB, ber_conv, lw=2.0, color=COLORS["accent_4"], ls="--",
            label="+ convolutional (K = 7, r = 1/2)")
ax.semilogy(EbN0_dB, ber_cat, lw=2.0, color=COLORS["accent_3"], ls="--",
            label="+ conv. + RS(255,223)")

REF = 1e-6
ax.axhline(REF, color=COLORS["grey"], lw=0.9, ls=":")
ax.text(0.15, REF * 1.4, "BER = 10⁻⁶", fontsize=9, color=COLORS["grey"], ha="left",
        va="bottom", clip_on=True)


def x_at(ber_curve, level):
    return float(np.interp(np.log10(level), np.log10(ber_curve[::-1]), EbN0_dB[::-1]))


# Coding-gain arrows, each drawn between the coded and uncoded curves at one BER level
for g, curve, level, col in [(G_CONV, ber_conv, REF, COLORS["accent_4"]),
                             (G_CONCAT, ber_cat, 1e-8, COLORS["accent_3"])]:
    x0, x1 = x_at(curve, level), x_at(ber_bpsk, level)
    ax.annotate("", xy=(x0, level), xytext=(x1, level),
                arrowprops=dict(arrowstyle="<->", color=col, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2 + (0.6 if g == G_CONV else 1.5), level * 0.55, f"coding gain {g:.1f} dB", ha="center", va="top",
            fontsize=9, color=col, clip_on=True,
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.5))

ax.set_xlabel("Eb/N₀ (dB)")
ax.set_ylabel("Bit error rate")
ax.set_title("BER versus Eb/N₀ (theoretical, AWGN channel)", fontsize=11)
ax.set_xlim(0, 14)
ax.set_ylim(1e-9, 0.5)
ax.grid(True, which="major", alpha=0.35)
ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=2, fontsize=8.5,
          columnspacing=1.0, handlelength=2.0)
save(fig, Path(__file__).stem)
