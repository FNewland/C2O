"""ch14_tms_soft: the real T-MicroSat-2 burst at t = 102.33 s (Lab 14 code): carrier from the z^2 line pair
(-572 Hz), 7 kHz low-pass, discriminator averaged over one symbol, best of 48 sampling offsets.
Left: eye diagram on a grid locked to the chosen instants. Right: the soft values at those instants."""
from sfo_data import *
from scipy import signal
import matplotlib.pyplot as plt
apply_style()
fs, Rs = 100e3, 9600.0
x, _ = rec("tms")
t0 = 102.3344
z = np.asarray(x[int(t0 * fs):int((t0 + 0.172) * fs)]).astype(complex)
N = 1 << 20
Y = np.abs(np.fft.fft(z ** 2, N)) ** 2
f = np.fft.fftfreq(N, 1 / fs)
k = int(round(Rs / (fs / N)))
m = np.flatnonzero(np.abs(f) < 15000); m = m[np.argsort(f[m])]
j = int(np.argmax(Y[m][:-k] * Y[m][k:]))
lo, hi = f[m][j], f[m][j + k]
fc = (lo + hi) / 4
zz = z * np.exp(-2j * np.pi * fc * np.arange(len(z)) / fs)
zz = signal.lfilter(signal.firwin(81, 7000, fs=fs), 1, zz)
fq = np.angle(zz[1:] * np.conj(zz[:-1])) * fs / (2 * np.pi)
sps = fs / Rs
fi = np.convolve(fq, np.ones(round(sps)) / round(sps), "same")


def sample(offset, n=None):
    n = int((len(fi) - 2) / sps) if n is None else n
    return np.interp(offset + np.arange(n) * sps, np.arange(len(fi)), fi)


offs = np.linspace(0, sps, 48, endpoint=False)
metric = np.array([np.mean(np.abs(sample(o))) for o in offs])
o_best = offs[np.argmax(metric)]
soft = sample(o_best, int(len(fi) / sps))   # every whole symbol in the record: 1651 (Lab 14 keeps 1650)
print("lines %.0f %.0f Hz, carrier %.0f Hz, disc rms %.0f Hz, offset %.2f, %d soft values"
      % (lo, hi, fc, np.std(fi), o_best, len(soft)))
fig, (a, b) = plt.subplots(1, 2, figsize=(4.43, 2.3), gridspec_kw=dict(width_ratios=[1.15, 1]))
tt = np.arange(0, 2 * sps, 0.25)
n0 = o_best - 0.5 * sps
while n0 + 2 * sps < len(fi) - 1:
    if n0 >= 0:
        a.plot(tt / sps, np.interp(n0 + tt, np.arange(len(fi)), fi) / 1e3, color=TEAL, lw=0.25, alpha=0.12)
    n0 += sps
for v in (0.5, 1.5):
    a.axvline(v, color=MAG, ls="--", lw=0.9)
a.set_xlim(0, 2); a.set_ylim(-8, 8); a.set_xticks([0, 0.5, 1, 1.5, 2])
a.set_xlabel("time (symbols)"); a.set_ylabel("discriminator (kHz)")
a.set_title("Eye; dashed: sampling instants")
b.hist(soft / 1e3, bins=np.arange(-10, 10.01, 0.25), color=GREY)
b.set_xlabel("soft value (kHz)"); b.set_ylabel("symbols")
b.set_title("%d soft values" % len(soft))
b.set_xlim(-10, 10)
fig.tight_layout(w_pad=0.8)
save(fig, "ch14_tms_soft")
