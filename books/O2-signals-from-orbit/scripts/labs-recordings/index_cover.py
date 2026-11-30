"""Front matter figure: the whole T-MicroSat-2 pass. 512-point FFTs (195 Hz bins); each row is the largest power
over 24 FFTs (123 ms) in each bin, in dB relative to the median; |f| < 20 kHz.
Time runs down, frequency across (series waterfall convention)."""
from sr3_common import *
apply_style()
x, fs, _ = load("tms")
N, K = 512, 24
nrow = x.size // (N*K)
f = np.fft.fftshift(np.fft.fftfreq(N, 1/fs)); m = np.abs(f) < 20e3
w = np.hanning(N)
M = np.empty((nrow, m.sum()), np.float32)
for r0 in range(0, nrow, 200):
    r1 = min(nrow, r0+200)
    b = np.asarray(x[r0*N*K:r1*N*K]).reshape(r1-r0, K, N)
    S = np.abs(np.fft.fftshift(np.fft.fft(b*w, axis=2), axes=2))**2
    M[r0:r1] = S.max(1)[:, m]
D = 10*np.log10(M/np.median(M))
Dp = D[:len(D)//3*3].reshape(-1, 3, D.shape[1]).max(1)        # max-pool rows to about the print resolution
print("rows %d of %.1f ms, bin %.1f Hz" % (nrow, N*K/fs*1e3, fs/N))
fig, ax = plt.subplots(figsize=(W, 3.3), layout="constrained")
show_waterfall(ax, Dp, f[m]/1e3, 0, len(Dp)*3*N*K/fs, 4, 17, cmap="viridis", interpolation="nearest")
ax.grid(False); ax.set_xticks([-15, -10, -5, 0, 5, 10, 15])
ax.set_xlabel("offset from 401.025 MHz (kHz)"); ax.set_ylabel("time since start of recording (s)")
save(fig, "index_cover")
