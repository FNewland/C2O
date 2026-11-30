"""ch15_nrz_manchester_psd: Welch PSD of 40 000 random bits, NRZ and Manchester, against the closed forms."""
import numpy as np
from scipy.signal import welch
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng = np.random.default_rng(152); nb = 40000; sps = 16
b = rng.integers(0, 2, nb); a = 1 - 2 * b
nrz = np.repeat(a, sps)
man = np.repeat(np.stack([-a, a], 1).ravel(), sps // 2)        # 1 = low-then-high (IEEE 802.3)
f, Pn = welch(nrz, fs=sps, nperseg=1024, detrend=False, return_onesided=False); f, Pm = welch(man, fs=sps, nperseg=1024, detrend=False, return_onesided=False)
m = (f >= 0) & (f <= 3); f, Pn, Pm = f[m], Pn[m], Pm[m]
ff = np.linspace(1e-4, 3, 1500)
Sn = np.sinc(ff) ** 2; Sm = np.sinc(ff / 2) ** 2 * np.sin(np.pi * ff / 2) ** 2
k = np.mean(Pn[(f > 0.05) & (f < 0.3)] / np.sinc(f[(f > 0.05) & (f < 0.3)]) ** 2)   # common scale
db = lambda x: 10 * np.log10(np.maximum(x, 1e-12))
fig, ax = plt.subplots(figsize=(W, 2.75))
ax.plot(f, db(Pn / k), color=TEAL, lw=0.8, alpha=0.6, label="NRZ, simulated")
ax.plot(ff, db(Sn), color=TEAL, ls="--", lw=1.2, label="NRZ: sinc²(fT)")
ax.plot(f, db(Pm / k), color=MAG, lw=0.8, alpha=0.6, label="Manchester, simulated")
ax.plot(ff, db(Sm), color=MAG, ls="--", lw=1.2, label="Manchester: sinc²(fT/2)·sin²(πfT/2)")
ax.set_ylim(-40, 3); ax.set_xlim(0, 3)
ax.set_xlabel("frequency / bit rate (f·T)"); ax.set_ylabel("PSD (dB)")
fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=2, fontsize=7.5, labelspacing=0.2, handlelength=1.6, columnspacing=1.0)
fig.subplots_adjust(bottom=0.34)
save(fig, "ch15_nrz_manchester_psd")
