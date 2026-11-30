"""Lab 2 step 4: squared spectra. FUNcube-1 (BPSK), 1 s at 110 s, n=1024 -> one line at 2 fc;
T-MicroSat-2 burst (samples 4291700-4300300), n=4096 -> two lines one symbol rate apart. Code from lab02.tex."""
from sr3_common import *
apply_style()
def squared_spectrum(z, fs, n):
    z2 = z.astype(complex)**2
    k = len(z2) // n
    P = (np.abs(np.fft.fftshift(np.fft.fft(z2[:k*n].reshape(k, n)*np.hanning(n), axis=1), axes=1))**2).mean(0)
    return np.fft.fftshift(np.fft.fftfreq(n, 1/fs)), P
y, _, _ = load("funcube"); x, _, _ = load("tms")
f1, P1 = squared_spectrum(y[110*20000:111*20000], 20e3, 1024)
f2, P2 = squared_spectrum(x[4291700:4300300], 100e3, 4096)
d1 = 10*np.log10(P1/np.median(P1)); d2 = 10*np.log10(P2/np.median(P2))
k1 = np.argmax(P1); print("FUNcube line %.1f Hz %.1f dB" % (f1[k1], d1[k1]))
i = np.argsort(P2)[::-1]; a = i[0]; b = next(j for j in i[1:] if abs(f2[j]-f2[a]) > 2000)
fa, fb = sorted([f2[a], f2[b]]); print("TMS lines %.1f, %.1f Hz (%.1f, %.1f dB); spacing %.0f Hz; carrier %.0f Hz"
                                       % (fa, fb, d2[a], d2[b], fb-fa, (fa+fb)/4))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(W, 2.35), layout="constrained")
ax1.plot(f1/1e3, d1, color=TEAL, lw=0.7)
ax1.annotate(f"one line at\n2$f_c$ = {f1[k1]:.1f} Hz", xy=(f1[k1]/1e3, d1[k1]), xytext=(2.2, 10.0),
             fontsize=7.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkB=1))
ax1.set_xlim(-10, 10); ax1.set_ylim(-6, 15); ax1.set_xticks([-10, -5, 0, 5, 10])
ax1.set_xlabel("frequency of $x^2$ (kHz)"); ax1.set_ylabel("dB re median")
ax1.set_title("FUNcube-1 (BPSK), 1 s", fontsize=8)
ax2.plot(f2/1e3, d2, color=MAG, lw=0.5)
ax2.annotate("", xy=(fa/1e3, 23.5), xytext=(fb/1e3, 23.5),
             arrowprops=dict(arrowstyle="<->", color=INK, lw=0.7, shrinkA=0, shrinkB=0))
ax2.text((fa+fb)/2e3, 25, f"{fb-fa:.0f} Hz", ha="center", va="bottom", fontsize=7.5)
ax2.set_xlim(-20, 25); ax2.set_ylim(-22, 30)
ax2.set_xlabel("frequency of $x^2$ (kHz)")
ax2.set_title("T-MicroSat-2 (GMSK), 1 burst", fontsize=8)
save(fig, "lab02_squaring")
