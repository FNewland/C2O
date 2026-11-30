"""ch05_spur: a receiver spur in the signal-free rows of the CANVAS (437 MHz) recording. Left: 1024-pt Hann
spectrum (98 Hz bins) averaged over rows >= 1 s from any burst. Right: one 2^20-point (10.5 s, 0.095 Hz bins)
Hann FFT of the first 10.5 s, smoothed over 1 Hz, around the spur."""
from sfo_data import *
import matplotlib.pyplot as plt
apply_style()
S = stft_rows("canvas"); N = 1024; fs = 100e3
f = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs))
on, quiet = burst_rows_tms(S)
P = np.asarray(S[quiet]).mean(0); Pdb = 10 * np.log10(P / np.median(P))
i = np.argmax(np.where(f < -40e3, Pdb, -99))
x, _ = rec("canvas"); L = 1 << 20
z = np.asarray(x[:L]).astype(complex)
ff = np.fft.fftshift(np.fft.fftfreq(L, 1 / fs))
Z = np.abs(np.fft.fftshift(np.fft.fft(z * np.hanning(L)))) ** 2
Zs = np.convolve(Z, np.ones(10) / 10, "same")
m = np.abs(ff + 43343) < 200; j = np.flatnonzero(m)[np.argmax(Zs[m])]
ref = np.median(Zs[(np.abs(ff - ff[j]) > 150) & (np.abs(ff - ff[j]) < 400)])
above = Zs > Zs[j] / 10; a = b = j
while above[a - 1]: a -= 1
while above[b + 1]: b += 1
print("quiet rows %.1f s; spur %.1f dB in 98 Hz bins at %.1f Hz; fine peak %.2f Hz, %.1f dB, -10 dB width %.1f Hz"
      % (quiet.sum() * N / fs, Pdb[i], f[i], ff[j], 10 * np.log10(Zs[j] / ref), ff[b] - ff[a]))
fig, (l, r) = plt.subplots(1, 2, figsize=(4.43, 2.3))
l.plot(f / 1e3, Pdb, color=ORANGE, lw=0.9)
l.set_xlim(-52, 52); l.set_ylim(-4, 21); l.set_xticks([-40, -20, 0, 20, 40])
l.set_xlabel("offset (kHz)"); l.set_ylabel("noise density (dB re median)")
l.set_title("Signal-free rows, 98 Hz bins")
l.annotate("steady tone\n−43.3 kHz", xy=(-42.8, 17.3), xytext=(-30, 12), fontsize=7.5,
           arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
k = np.abs(ff - ff[j]) <= 100
r.plot(ff[k] - ff[j], 10 * np.log10(Zs[k] / ref), color=ORANGE, lw=0.8)
r.set_xlim(-100, 100); r.set_xticks([-100, -50, 0, 50, 100])
r.set_xlabel("Hz from −43 343 Hz"); r.set_ylabel("dB re noise (1 Hz smoothing)")
r.set_title("10.5 s FFT: a smeared line")
fig.tight_layout(w_pad=1.0)
save(fig, "ch05_spur")
