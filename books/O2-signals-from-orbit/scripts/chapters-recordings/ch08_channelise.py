"""ch08_channelise: Worked example 8.4 -- channelise 2 s of T-MicroSat-2 (t = 150-152 s) from 100 kS/s to
25 kS/s, with a synthetic +33 kHz test tone added; filtered vs unfiltered decimation (code as in ch08.tex)."""
from sfo_data import *
import matplotlib.pyplot as plt
apply_style()
seg_, fs = seg("tms", 150, 152)
n = np.arange(seg_.size)
s = seg_ + 0.05 * np.exp(2j * np.pi * 33e3 * n / fs)          # test tone, added
mixed = s * np.exp(-2j * np.pi * (-6e3) * n / fs)              # burst now at 0 Hz
D, ntap, cut = 4, 129, 0.8 * fs / 4 / 2                        # 10 kHz
k = np.arange(ntap) - (ntap - 1) / 2
h = np.sinc(2 * cut / fs * k) * np.blackman(ntap); h /= h.sum()
good = np.convolve(mixed, h, "same")[::D]
bad = mixed[::D]


def spec(z, n, fs):
    P = psd(z, n); f = np.fft.fftshift(np.fft.fftfreq(n, 1 / fs)) / 1e3
    return f, 10 * np.log10(P / np.median(P))


f0, P0 = spec(s, 1024, fs); f1, P1 = spec(good, 256, fs / D); f2, P2 = spec(bad, 256, fs / D)
pk = f2[np.argmax(np.where(np.abs(f2) > 7, P2, -99))]
print("aliased tone at %.2f kHz" % pk)
fig, axs = plt.subplots(1, 3, figsize=(4.43, 2.2), sharey=True,
                        gridspec_kw=dict(width_ratios=[1.25, 1, 1]))
axs[0].plot(f0, P0, color=TEAL, lw=0.8)
axs[0].set_title("input, 100 kS/s"); axs[0].set_xticks([-40, 0, 40]); axs[0].set_xlim(-50, 50)
axs[0].annotate("tone\n+33 kHz", xy=(33, 24), xytext=(10, 31), fontsize=7.5, ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
axs[0].annotate("burst\n−6 kHz", xy=(-7, 19), xytext=(-33, 26), fontsize=7.5, ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
axs[1].plot(f1, P1, color=TEAL, lw=0.8)
axs[1].set_title("filter, then ÷4"); axs[1].set_xticks([-10, 0, 10])
axs[2].plot(f2, P2, color=MAG, lw=0.8)
axs[2].set_title("÷4, no filter"); axs[2].set_xticks([-10, 0, 10])
axs[2].annotate("tone at\n−11 kHz", xy=(-11, 19.5), xytext=(1.5, 30), fontsize=7.5, ha="left",
                arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
for a in axs:
    a.set_xlabel("offset (kHz)")
axs[1].set_xlim(-13, 13); axs[2].set_xlim(-13, 13)
axs[0].set_ylim(-8, 38); axs[0].set_ylabel("power (dB re median)")
fig.tight_layout(w_pad=0.5)
save(fig, "ch08_channelise")
