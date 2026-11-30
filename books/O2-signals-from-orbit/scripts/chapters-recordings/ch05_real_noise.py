"""ch05_real_noise: the noise of the real recordings (method of Lab 5). Signal-free rows of the 401 MHz file:
1024-pt Hann density-scaled rows, central +-20 kHz smoothed over 9 rows, > 1 dB above median = busy, keep rows
>= 100 rows from anything busy. (a) floor shape of the three files (146 MHz: 25th percentile per bin, since the
beacon is continuous; 437 MHz: same signal-free rule); (b) I-sample density; (c) autocorrelation; (d) floor in
0.1 s blocks against a white-noise control through the same estimator (seed 5)."""
from sfo_data import *
from scipy import stats
import matplotlib.pyplot as plt
apply_style()
N = 1024; w = np.hanning(N)


def quiet_rows(S, fs):
    f = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs))
    p = np.asarray(S[:, np.abs(f) < 20e3]).mean(1)
    p = np.convolve(p, np.ones(9) / 9, "same")
    busy = 10 * np.log10(p / np.median(p)) > 1.0
    return ~np.convolve(busy, np.ones(200), "same").astype(bool)


fs = 100e3
S = np.asarray(stft_rows("tms")) / (fs * np.sum(w ** 2))
f = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs)); t = np.arange(S.shape[0]) * N / fs
quiet = quiet_rows(S, fs); rows = np.flatnonzero(quiet)
N0 = S[quiet].mean(0); mid = np.abs(f) < 0.4 * fs
x, _ = rec("tms")
q = np.concatenate([np.asarray(x[r * N:(r + 1) * N]) for r in rows])
tilt = 10 * np.log10(N0[mid].max() / N0[mid].min())
r = np.array([np.real(np.vdot(q[:len(q) - k], q[k:]) / np.vdot(q, q)) for k in range(16)])
blk = 10; nb = rows.size // blk
bp = S[rows[:nb * blk]][:, mid].mean(1).reshape(nb, blk).mean(1)
tb = t[rows[:nb * blk]].reshape(nb, blk).mean(1)
rng = np.random.default_rng(5)
wn = np.empty(nb)
for i in range(nb):
    z = (rng.standard_normal((blk, N)) + 1j * rng.standard_normal((blk, N))).astype(np.complex64)
    wn[i] = (np.abs(np.fft.fftshift(np.fft.fft(z * w, axis=1), axes=1)) ** 2)[:, mid].mean()
print("signal-free %.1f s; N0 %.3e /Hz; tilt over +-40 kHz %.2f dB; lag-1 %.3f; spread %.3f vs white %.3f; step %.2f dB"
      % (quiet.sum() * N / fs, np.median(N0[mid]), tilt, r[1], bp.std() / bp.mean(), wn.std() / wn.mean(),
         10 * np.log10(bp[tb > 250].mean() / bp[tb < 200].mean())))
# (a) other files
Sc = np.asarray(stft_rows("canvas")); qc = quiet_rows(Sc, 100e3); Pc = Sc[qc].mean(0)
Sf = np.asarray(stft_rows("funcube")); Pf = np.percentile(Sf, 25, axis=0)
fn = np.fft.fftshift(np.fft.fftfreq(N, 1.0))
fig, axs = plt.subplots(2, 2, figsize=(4.43, 4.6))
a, b, c, d = axs.ravel()
a.plot(fn, 10 * np.log10(N0 / np.median(N0)), color=TEAL, lw=0.8, label="401 MHz, 100 kS/s")
a.plot(fn, 10 * np.log10(Pc / np.median(Pc)), color=ORANGE, lw=0.8, ls="--", label="437 MHz, 100 kS/s")
a.plot(fn, 10 * np.log10(Pf / np.median(Pf)), color=MAG, lw=0.8, label="146 MHz, 20 kS/s")
a.set_ylim(-14, 4); a.set_xlim(-0.5, 0.5); a.set_xticks([-0.4, 0, 0.4])
a.set_xlabel("frequency / sample rate"); a.set_ylabel("noise density (dB)")
a.set_title("(a) Floor shape")
a.legend(loc="lower center", handlelength=1.3, borderaxespad=0.1, fontsize=7)
sig = q.real.std()
hb = np.linspace(-6, 6, 97); hh, _ = np.histogram(q.real / sig, bins=hb, density=True)
hc = 0.5 * (hb[1:] + hb[:-1]); ok = hh > 0
b.semilogy(hc[ok], hh[ok], "o", ms=2.0, color=TEAL, mec="none", label="I samples, 230 s")
u = np.linspace(-6, 6, 300); b.semilogy(u, stats.norm.pdf(u), color=INK, lw=0.9, label="Gaussian")
b.set_ylim(1e-8, 1); b.set_xlim(-6.2, 6.2); b.set_xlabel("I / σ"); b.set_ylabel("probability density")
b.set_title("(b) Amplitude"); b.legend(loc="lower center", handlelength=1.2, borderaxespad=0.1, fontsize=7)
lag = np.arange(16)
c.vlines(lag, 0, r, color=TEAL, lw=1.0); c.plot(lag, r, "o", ms=3, color=TEAL, label="recording")
c.plot(lag + 0.25, np.r_[1, np.zeros(15)], "s", ms=2.6, color=MAG, label="white noise")
c.set_xlabel("lag (samples, 10 µs)"); c.set_ylabel("autocorrelation (real)")
c.set_title("(c) Whiteness"); c.legend(loc="upper right", handlelength=1.0, borderaxespad=0.1, fontsize=7)
c.set_ylim(-0.2, 1.08)
d.plot(tb, 10 * np.log10(bp / np.median(bp)), ".", ms=1.4, color=TEAL, label="recording, %.1f %%" % (100 * bp.std() / bp.mean()))
d.plot(tb, 10 * np.log10(wn / np.median(wn)) - 1, ".", ms=1.4, color=MAG, label="white sim (−1 dB), %.1f %%" % (100 * wn.std() / wn.mean()))
d.set_ylim(-1.6, 1.3); d.set_xlabel("time in recording (s)"); d.set_ylabel("power in 0.1 s (dB)")
d.set_title("(d) Stability"); d.legend(loc="upper center", markerscale=3, handlelength=0.8, borderaxespad=0.1, fontsize=7)
fig.tight_layout(h_pad=0.9, w_pad=0.8)
save(fig, "ch05_real_noise")
