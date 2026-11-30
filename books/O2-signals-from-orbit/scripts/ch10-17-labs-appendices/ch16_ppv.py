"""ch16_ppv: PPV normal approximation, rate 1/2, binary-input AWGN: k = nC - sqrt(nV) Qinv(eps) + 0.5 log2 n."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
gx, gw = np.polynomial.hermite.hermgauss(120)
def CV(esn0):
    s2 = 1 / (2 * esn0); y = 1 + np.sqrt(2 * s2) * gx
    i = 1 - np.log2(1 + np.exp(-2 * y / s2))            # information density, BI-AWGN
    C = np.sum(gw * i) / np.sqrt(np.pi); V = np.sum(gw * (i - C) ** 2) / np.sqrt(np.pi); return C, V
def ebn0_req(n, eps, R=0.5):
    k = R * n
    f = lambda db: n * CV(10 ** (db / 10) * R)[0] - np.sqrt(n * CV(10 ** (db / 10) * R)[1]) * norm.isf(eps) + 0.5 * np.log2(n) - k
    return brentq(f, -3, 10)
for n in (256, 2048): print(n, "FER 1e-4:", round(ebn0_req(n, 1e-4), 2), "dB")
ns = np.logspace(np.log10(60), np.log10(60000), 60)
fig, ax = plt.subplots(figsize=(W, 2.6))
for eps, c, lab in ((0.5, TEAL, "FER 0.5"), (1e-2, ORANGE, "FER 0.01"), (1e-4, MAG, "FER 0.0001")):
    ax.semilogx(ns, [ebn0_req(n, eps) for n in ns], color=c, label=lab)
ax.axhline(0.19, color=INK, ls=":", lw=0.8)
ax.text(250, -0.42, "capacity limit, rate-1/2 BPSK (0.19 dB)", fontsize=7.5, va="center")
ax.axvline(2128, ymin=0.12, color=GREY, ls="--", lw=0.8)
ax.text(2300, 4.1, "n = 2128\n(one CANVAS frame,\nif it were coded)", fontsize=7.5, color=GREY, va="top")
ax.set_ylim(-0.6, 4.2); ax.set_xlabel("blocklength n (coded bits), rate k/n = 1/2"); ax.set_ylabel("minimum Eb/N0 (dB)")
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.5), title="normal approximation", title_fontsize=7.5, labelspacing=0.2)
save(fig, "ch16_ppv")
