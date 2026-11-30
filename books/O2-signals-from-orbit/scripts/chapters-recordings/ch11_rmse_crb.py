"""ch11_rmse_crb: Worked example 11.2 -- the x^2 line-pair carrier estimator on simulated GMSK bursts
(BT 0.3, h = 0.5, 853 symbols, 10 samples/symbol, random offset in +-1 kHz and random phase, complex AWGN of
variance sps/(Es/N0), +-12 kHz FFT filter), 250 bursts per point (seed 11), against the MCRB."""
import sys; sys.path.insert(0, "scripts/chapters-recordings")
from sfo_data import *
import matplotlib.pyplot as plt
apply_style()
Rs, sps, Nsym, h, BT = 9600.0, 10, 853, 0.5, 0.3
fs = Rs * sps
rng = np.random.default_rng(11)
tg = np.arange(-2 * sps, 2 * sps + 1) / sps
sig = np.sqrt(np.log(2)) / (2 * np.pi * BT)
gk = np.exp(-tg ** 2 / (2 * sig ** 2)); gk /= gk.sum()
NFFT = 1 << 18
df = fs / NFFT; hb = int(round(Rs / 2 / df))
kc = np.arange(int(-4000 / df), int(4000 / df))          # candidate 2fc within +-2 kHz of carrier


def burst(f0, ph):
    a = rng.choice([-1.0, 1.0], Nsym)
    fr = np.convolve(np.repeat(a, sps), gk, "same")
    phase = np.pi * h / sps * np.cumsum(fr)
    n = np.arange(len(phase))
    return np.exp(1j * (phase + 2 * np.pi * f0 * n / fs + ph))


def estimate(z):
    X2 = np.abs(np.fft.fft(z ** 2, NFFT)) ** 2
    s = np.log(np.sqrt(X2[(kc - hb) % NFFT] * X2[(kc + hb) % NFFT]))
    j = int(np.clip(s.argmax(), 1, len(s) - 2))
    d = 0.5 * (s[j - 1] - s[j + 1]) / (s[j - 1] - 2 * s[j] + s[j + 1])
    return (kc[j] + d) * df / 2


snr = np.arange(-2, 16.1, 2.0)
rms, outl, bound = [], [], []
for e in snr:
    esn0 = 10 ** (e / 10); err = []
    for _ in range(250):
        f0 = rng.uniform(-1000, 1000)
        z = burst(f0, rng.uniform(0, 2 * np.pi))
        z = z + np.sqrt(sps / esn0 / 2) * (rng.standard_normal(z.size) + 1j * rng.standard_normal(z.size))
        Z = np.fft.fft(z); Z[np.abs(np.fft.fftfreq(z.size, 1 / fs)) > 12000] = 0
        z = np.fft.ifft(Z)
        err.append(estimate(z) - f0)
    err = np.array(err); inl = np.abs(err) <= 50
    rms.append(np.sqrt(np.mean(err[inl] ** 2))); outl.append(np.mean(~inl))
    bound.append(np.sqrt(3 / (2 * np.pi ** 2 * (1 / Rs) ** 2 * Nsym ** 3 * esn0)))
    print("%5.1f dB: rms %.3f Hz, bound %.3f Hz, ratio %.2f, outliers %.1f %%" % (e, rms[-1], bound[-1], rms[-1] / bound[-1], 100 * outl[-1]))
rms, outl, bound = map(np.array, (rms, outl, bound))
fig, (a, b) = plt.subplots(2, 1, figsize=(4.43, 3.1), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
a.semilogy(snr, rms, "-o", color=TEAL, ms=3.5, label="x² line-pair estimator (inliers)")
a.semilogy(snr, bound, "--", color=INK, lw=1.1, label="MCRB, N = 853 symbols")
a.set_ylabel("RMS error (Hz)")
from matplotlib.ticker import NullFormatter
a.yaxis.set_minor_formatter(NullFormatter())
a.legend(loc="upper right", handlelength=1.8, borderaxespad=0.1)
b.plot(snr, 100 * outl, "-s", color=MAG, ms=3.5)
b.set_ylabel("outliers (%)\n|error| > 50 Hz", linespacing=1.1)
b.set_xlabel("Es/N0 (dB)")
b.set_xticks(np.arange(-2, 17, 2))
fig.tight_layout(h_pad=0.5)
fig.savefig("fig_src/ch11_rmse_crb.png", dpi=300)
