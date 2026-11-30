"""ch12_gardner_real: a Gardner loop (cubic interpolator, B_nT = 0.005) on the FM-discriminator output of the
real burst of worked example 11.1 (t = 103.868 s, 8884 samples), nominal 9600 Bd only. Code as in Lab 12,
steps 2-3 (carrier from the x^2 line pair, +-5 kHz FFT mask, discriminator, 6-sample smoothing)."""
from sfo_data import *
from carrier_pipeline import carrier_x2
import matplotlib.pyplot as plt
apply_style()
fs, rs = 100_000, 9600


def cubic(y, n, mu):
    ym1, y0, y1, y2 = y[n - 1], y[n], y[n + 1], y[n + 2]
    c1 = y1 - ym1 / 3 - y0 / 2 - y2 / 6; c2 = (ym1 + y1) / 2 - y0
    c3 = (y2 - ym1) / 6 + (y0 - y1) / 2
    return ((c3 * mu + c2) * mu + c1) * mu + y0


def gardner(y, sps, bnt=0.01, zeta=0.7071):
    th = bnt / (zeta + 1 / (4 * zeta))
    k1 = 4 * zeta * th / (1 + 2 * zeta * th + th * th); k2 = 4 * th * th / (1 + 2 * zeta * th + th * th)
    power = np.mean(y ** 2); pos, integ, prev, out, where = 2.0 + sps, 0.0, None, [], []
    while pos < len(y) - 3:
        cur = cubic(y, int(pos), pos % 1)
        mid = cubic(y, int(pos - sps / 2), (pos - sps / 2) % 1)
        e = 0.0 if prev is None else (prev - cur) * mid / power
        integ += k2 * e
        out.append(cur); where.append(pos); prev = cur
        pos += sps + k1 * e + integ
    return np.array(out), np.array(where)


def discriminator(seg, bw):
    y = seg * np.exp(-2j * np.pi * carrier_x2(seg) * np.arange(len(seg)) / fs)
    Y = np.fft.fft(y); Y[np.abs(np.fft.fftfreq(len(y), 1 / fs)) > bw] = 0
    y = np.fft.ifft(Y)
    return np.angle(y[1:] * np.conj(y[:-1])) * fs / (2 * np.pi)


x, _ = rec("tms")
one = np.asarray(x[10386818:10386818 + 8884]).astype(complex)
d = discriminator(one, 5000)
d = np.convolve(d - np.median(d), np.ones(6) / 6, "same")
sps = fs / rs
v, where = gardner(d, sps, bnt=0.005)
b = (v > 0).astype(np.uint8)
s = b.copy(); s[17:] = b[17:] ^ b[5:-12] ^ b[:-17]; s[:17] = 0
nr = np.r_[1, (s[1:] == s[:-1]).astype(np.uint8)]
w = np.lib.stride_tricks.sliding_window_view(nr, 8)
flags = np.flatnonzero((w == [0, 1, 1, 1, 1, 1, 1, 0]).all(axis=1))
print("%d symbols, mean spacing %.4f samples (%.1f Bd); flags at %s"
      % (len(v), np.mean(np.diff(where[100:])), fs / np.mean(np.diff(where[100:])), flags))
fig, axs = plt.subplots(1, 3, figsize=(4.43, 2.15), sharey=True, gridspec_kw=dict(width_ratios=[1.5, 0.8, 1.1]))
k = np.arange(len(v))
axs[0].plot(k, v / 1e3, ".", ms=1.6, color=TEAL, mec="none")
axs[0].set_xlabel("symbol index"); axs[0].set_ylabel("strobe (kHz)")
axs[0].set_title("Loop strobes")
axs[1].hist(v[100:] / 1e3, bins=np.arange(-5, 5.01, 0.25), orientation="horizontal", color=TEAL)
axs[1].set_xlabel("count"); axs[1].set_title("After 100")
tt = np.arange(-sps, sps + 0.01, 0.25)
for p in where[100:-2]:
    if p - sps < 1 or p + sps > len(d) - 3:
        continue
    axs[2].plot(tt / sps, np.interp(p + tt, np.arange(len(d)), d) / 1e3, color=TEAL, lw=0.25, alpha=0.18)
axs[2].axvline(0, color=MAG, lw=1.0)
axs[2].set_xlabel("time (symbols)"); axs[2].set_title("Eye at strobes")
axs[2].set_xlim(-1, 1); axs[2].set_xticks([-1, 0, 1])
axs[0].set_ylim(-5, 5)
fig.tight_layout(w_pad=0.4)
save(fig, "ch12_gardner_real")
