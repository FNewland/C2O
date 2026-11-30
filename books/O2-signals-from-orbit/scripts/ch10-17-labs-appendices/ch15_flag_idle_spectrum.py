"""ch15_flag_idle_spectrum: 2000 flags after NRZI, without and with the G3RUH scrambler, 8 samples per bit."""
import numpy as np
from scipy.signal import welch
from chain import *
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
d = np.tile(bytes_to_bits([0x7E]), 2000)
lv = nrzi_enc(d); sc = scramble(lv); sps = 8
x1 = np.repeat(2.0 * lv - 1, sps); x2 = np.repeat(2.0 * sc - 1, sps)
f, P1 = welch(x1, fs=sps, nperseg=1024, detrend=False, return_onesided=False, window="hann")
f, P2 = welch(x2, fs=sps, nperseg=1024, detrend=False, return_onesided=False, window="hann")
m = (f >= 0) & (f <= 1.5); f, P1, P2 = f[m], P1[m], P2[m]
ref = np.median(P2[(f > 0.02) & (f < 0.1)])
fig, ax = plt.subplots(figsize=(W, 2.35))
ax.plot(f, 10 * np.log10(P1 / ref + 1e-12), color=MAG, lw=0.9, label="flag idle, NRZI only")
ax.plot(f, 10 * np.log10(P2 / ref + 1e-12), color=TEAL, lw=1.1, label="flag idle, NRZI + G3RUH")
ax.set_xlim(0, 1.5); ax.set_ylim(-40, 25)
ax.set_xlabel("frequency / bit rate"); ax.set_ylabel("PSD rel. to scrambled (dB)")
ax.legend(loc="upper right", labelspacing=0.2, handlelength=1.6)
save(fig, "ch15_flag_idle_spectrum")
