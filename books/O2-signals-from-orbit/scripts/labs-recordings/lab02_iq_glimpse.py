"""Lab 2 step 5: I/Q plot of the T-MicroSat-2 burst at 42.92 s (60 ms) after step 3's carrier removal (2160 Hz) and
6 kHz low-pass, against 60 ms of noise at 60.0 s processed identically. Both scaled by the burst's RMS amplitude."""
from sr3_common import *
apply_style()
x, fs, _ = load("tms")
h = np.sinc(2*6000/fs*(np.arange(101)-50)) * np.hamming(101); h /= h.sum()
def prep(t):
    z = x[int(t*fs):int((t+0.06)*fs)].astype(complex)
    z *= np.exp(-2j*np.pi*2160*np.arange(len(z))/fs)
    return np.convolve(z, h, 'same')
z = prep(42.92); n = prep(60.0)
s = np.sqrt(np.mean(np.abs(z)**2))
print("burst |z|/s mean %.2f std %.2f" % (np.mean(np.abs(z)/s), np.std(np.abs(z)/s)))
fig, axs = plt.subplots(1, 2, figsize=(W, 2.45), layout="constrained")
for ax, d, col, title in ((axs[0], n, GREY, "noise only (60 s)"), (axs[1], z, TEAL, "inside the burst (42.92 s)")):
    ax.plot(d.real/s, d.imag/s, ".", ms=1.6, alpha=0.5, color=col, mec="none", rasterized=True)
    ax.set_xlim(-2, 2); ax.set_ylim(-2, 2); ax.set_aspect("equal")
    ax.set_xticks([-2, -1, 0, 1, 2]); ax.set_yticks([-2, -1, 0, 1, 2])
    ax.set_xlabel("I / burst RMS"); ax.set_title(title, fontsize=8)
th = np.linspace(0, 2*np.pi, 200)
axs[1].plot(np.cos(th), np.sin(th), color=MAG, lw=0.9, ls="--", label="unit circle")
axs[0].set_ylabel("Q / burst RMS")
save(fig, "lab02_iq_glimpse")
