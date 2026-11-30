"""ch11_tms_x2: Worked example 11.1 -- one 88.8 ms T-MicroSat-2 burst (samples 10386818 + 8884). Top: |X(f)|^2
(smoothed). Bottom: |FFT(x^2)|^2 with a 2^18-point FFT; the line pair at 2fc +- Rs/2 gives fc."""
from sfo_data import *
import matplotlib.pyplot as plt
apply_style()
x, fs = rec("tms")
s = np.asarray(x[10386818:10386818 + 8884]).astype(complex)
N = 1 << 18
X2 = np.fft.fftshift(np.abs(np.fft.fft(s ** 2, N)) ** 2); f2 = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs))
h = int(round(4800 / (fs / N)))
k = np.arange(h, N - h); sc = np.sqrt(X2[k - h] * X2[k + h]); m = np.abs(f2[k]) < 5000
i = np.flatnonzero(m)[np.argmax(sc[m])]
d = 0.5 * (sc[i - 1] - sc[i + 1]) / (sc[i - 1] - 2 * sc[i] + sc[i + 1])
two_fc = f2[k[i]] + d * fs / N; fc = two_fc / 2
lines = []
for lo, hi in [(-8000, -4000), (1500, 6000)]:
    mm = (f2 > lo) & (f2 < hi); lines.append(f2[np.flatnonzero(mm)[np.argmax(X2[mm])]])
print("lines %.1f %.1f Hz, spacing %.1f, 2fc %.1f, fc %.2f Hz" % (lines[0], lines[1], lines[1] - lines[0], two_fc, fc))
# top: |X(f)|^2, 8884-point FFT, 5-bin moving average
X = np.fft.fftshift(np.abs(np.fft.fft(s)) ** 2); f1 = np.fft.fftshift(np.fft.fftfreq(len(s), 1 / fs))
Xs = np.convolve(X, np.ones(5) / 5, "same")
# bottom: show the 2^18-point spectrum as the max of each 8-bin group (3 Hz), so the lines survive printing
g = 8; X2g = X2[:N // g * g].reshape(-1, g).max(1); f2g = f2[:N // g * g].reshape(-1, g).mean(1)
fig, (a, b) = plt.subplots(2, 1, figsize=(4.43, 3.3))
a.plot(f1 / 1e3, 10 * np.log10(Xs / np.median(Xs)), color=TEAL, lw=0.7)
a.axvline(fc / 1e3, color=MAG, ls="--", lw=1.0)
a.set_xlim(-15, 15); a.set_ylim(-6, 22); a.set_ylabel("dB re median")
a.set_title("x(t): one burst, 88.8 ms; no line marks the carrier")
a.text(fc / 1e3 + 0.4, 19, um("$f_c$ = %.1f Hz" % fc), color=MAG, fontsize=7.5)
b.plot(f2g / 1e3, 10 * np.log10(X2g / np.median(X2g)), color=TEAL, lw=0.5)
b.axvline(two_fc / 1e3, color=MAG, ls="--", lw=1.0)
for L in lines:
    b.annotate(um("%+.1f Hz" % L), xy=(L / 1e3, 10 * np.log10(X2g.max() / np.median(X2g)) - 1),
               xytext=(L / 1e3 + (0.4 if L > 0 else -0.4), 25.5), fontsize=7.5, ha="left" if L > 0 else "right")
b.text(two_fc / 1e3 + 0.4, 26, "$2f_c$", color=MAG, fontsize=7.5)
b.set_xlim(-15, 15); b.set_ylim(-5, 32); b.set_ylabel("dB re median")
b.set_xlabel("frequency (kHz)")
b.set_title("x²(t): two lines 9600 Hz apart, midpoint $2f_c$")
fig.tight_layout(h_pad=0.8)
save(fig, "ch11_tms_x2")
