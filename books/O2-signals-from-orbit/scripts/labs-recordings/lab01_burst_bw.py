"""Lab 1 step 4: one 86 ms T-MicroSat-2 burst against the noise floor; -3 dB and -10 dB widths of the
noise-subtracted, 3-bin-smoothed spectrum. Code as in chapters/lab01.tex step 4."""
from sr3_common import *
apply_style()
x, fs, f0 = load("tms")
def psd(z, n=256):
    k = len(z) // n
    w = z[:k*n].reshape(k, n) * np.hanning(n)
    return (np.abs(np.fft.fftshift(np.fft.fft(w, axis=1), axes=1))**2).mean(0)
fb = np.fft.fftshift(np.fft.fftfreq(256, 1/fs))
Pb = psd(np.asarray(x[int(42.917*fs):int(43.003*fs)]).astype(complex))
Pn = psd(np.asarray(x[int(60*fs):int(62*fs)]).astype(complex))
Ps = np.convolve(np.clip(Pb - Pn, 1e-30, None), np.ones(3)/3, 'same')
k = np.argmax(Ps)
ref = np.median(Pn)
widths = {}
for level in (3, 10):
    above = Ps > Ps[k] * 10**(-level/10)
    a = b = k
    while above[a-1]: a -= 1
    while above[b+1]: b += 1
    widths[level] = (fb[a], fb[b])
    print(f'-{level} dB width: {(fb[b]-fb[a])/1e3:.1f} kHz')
fig, ax = plt.subplots(figsize=(W, 2.5), layout="constrained")
ax.plot(fb/1e3, 10*np.log10(Pb/ref), color=MAG, lw=1.1, label="burst (signal + noise)")
ax.plot(fb/1e3, 10*np.log10(Pn/ref), color=GREY, lw=1.0, ls="--", label="noise only (60–62 s)")
for level, col in ((3, TEAL), (10, ORANGE)):
    a, b = widths[level]
    y = 10*np.log10(Ps[k]*10**(-level/10)/ref + 1)     # level on the burst trace (signal + noise floor)
    ax.annotate("", xy=(a/1e3, y), xytext=(b/1e3, y),
                arrowprops=dict(arrowstyle="<->", color=col, lw=1.1, shrinkA=0, shrinkB=0))
    ax.text(b/1e3 + 1.0, y, f"−{level} dB: {(b-a)/1e3:.1f} kHz", color=col, va="center", fontsize=7.5)
ax.set_xlim(-25, 30); ax.set_ylim(-4, 18)
ax.set_xlabel("offset from 401.025 MHz (kHz)"); ax.set_ylabel("dB re noise floor")
ax.set_title("One burst: 86 ms starting at 42.92 s, 256-point FFTs")
ax.legend(loc="upper left")
save(fig, "lab01_burst_bw")
