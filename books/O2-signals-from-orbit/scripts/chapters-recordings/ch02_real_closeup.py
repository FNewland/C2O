"""ch02_real_closeup: inside one T-MicroSat-2 burst (42.92 s). Instantaneous frequency after removing the
carrier offset (+2.16 kHz), 6 kHz low-pass (Lab 2, step 3 code); histogram over 60 ms."""
from sfo_data import *
import matplotlib.pyplot as plt
apply_style()
z, fs = seg("tms", 42.92, 42.98)
z = z * np.exp(-2j * np.pi * 2160 * np.arange(len(z)) / fs)
h = np.sinc(2 * 6000 / fs * (np.arange(101) - 50)) * np.hamming(101); h /= h.sum()
z = np.convolve(z, h, "same")
fi = np.angle(z[1:] * np.conj(z[:-1])) * fs / (2 * np.pi) / 1e3      # kHz
fi = np.convolve(fi, np.ones(5) / 5, "same")                         # half a symbol, as in Lab 2
t = np.arange(len(fi)) / fs * 1e3
k = t <= 6
fig, (a, b) = plt.subplots(1, 2, figsize=(4.43, 2.2), sharey=True, gridspec_kw=dict(width_ratios=[2.3, 1]))
a.plot(t[k], fi[k], color=MAG, lw=0.9)
for v in (2.4, -2.4):
    a.axhline(v, color=GREY, ls="--", lw=0.7); b.axhline(v, color=GREY, ls="--", lw=0.7)
a.set_xlabel("time (ms)"); a.set_ylabel("inst. frequency (kHz)")
a.set_title("First 6 ms (about 58 symbols)")
a.set_ylim(-6, 6); a.set_xlim(0, 6)
b.hist(fi, bins=60, range=(-6, 6), orientation="horizontal", color=TEAL)
b.set_xlabel("samples"); b.set_title("60 ms histogram")
fig.tight_layout(w_pad=0.6)
save(fig, "ch02_real_closeup")
