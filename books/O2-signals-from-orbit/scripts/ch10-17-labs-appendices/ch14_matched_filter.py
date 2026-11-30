"""ch14_matched_filter: integrate-and-dump on a noisy rectangular pulse; SNR loss of RC and ideal low-pass filters."""
import numpy as np
from scipy.special import sici
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng = np.random.default_rng(14)
ns = 40; t = np.arange(0, 6 * ns + 1) / ns
s = ((t >= 1) & (t < 2)).astype(float)
r = s + rng.normal(0, 0.75, t.size)
y = np.convolve(r, np.ones(ns) / ns)[:t.size]          # integrate over the last symbol (matched filter)
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.85), gridspec_kw=dict(wspace=0.4))
a.plot(t, r, color=GREY, lw=0.5, label="received r(t)")
a.plot(t, s, color=MAG, lw=1.2, label="transmitted pulse")
a.plot(t, y, color=TEAL, lw=1.4, label="matched-filter output")
a.axvline(2, color=INK, ls=":", lw=0.9)
a.text(2.12, 2.55, "sample at t = T", fontsize=7.5, va="center")
a.set_xlim(0, 6); a.set_ylim(-4.9, 3.0); a.set_xlabel("time (symbols)")
a.set_title("Integrate-and-dump on\na rectangular pulse")
a.legend(loc="lower left", fontsize=7.5, handlelength=1.4, labelspacing=0.2, borderaxespad=0.2)
bt = np.logspace(-2, 1, 4000)
x = 2 * np.pi * bt                                      # T/tau for an RC filter with 3 dB bandwidth B
rc = 10 * np.log10(2 * (1 - np.exp(-x)) ** 2 / x)
lp = 10 * np.log10((4 / np.pi ** 2) * sici(np.pi * bt)[0] ** 2 / (2 * bt))
b.semilogx(bt, rc, color=TEAL, label="RC low-pass, sampled at T")
b.semilogx(bt, lp, color=MAG, label="ideal low-pass, sampled at centre")
b.axhline(0, color=INK, lw=0.9, label="matched filter")
i, j = rc.argmax(), lp.argmax()
b.plot(bt[i], rc[i], "o", color=TEAL, ms=4); b.plot(bt[j], lp[j], "o", color=MAG, ms=4)
b.text(bt[i] * 0.85, -0.42, f"−{-rc[i]:.2f} dB", fontsize=7.5, color=TEAL, ha="right", va="center")
b.text(bt[j] * 1.15, -0.42, f"−{-lp[j]:.2f} dB", fontsize=7.5, color=MAG, ha="left", va="center")
fig.legend(*b.get_legend_handles_labels(), loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.02),
           fontsize=7.5, handlelength=1.6, columnspacing=1.2, labelspacing=0.2)
fig.subplots_adjust(bottom=0.3)
b.set_ylim(-8, 1.2); b.set_xlim(0.01, 10)
b.set_xlabel("bandwidth × symbol period, BT"); b.set_ylabel("SNR loss (dB)")
b.set_title("Other filters lose SNR")
save(fig, "ch14_matched_filter")
