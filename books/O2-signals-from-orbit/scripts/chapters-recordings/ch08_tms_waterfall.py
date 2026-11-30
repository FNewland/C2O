"""ch08_tms_waterfall: waterfall from the T-MicroSat-2 IQ file, 1024-pt Hann FFTs, 10 averaged per row
(102.4 ms per row), first 120 s; time runs down, frequency across (book convention)."""
from sfo_data import *
import matplotlib.pyplot as plt
apply_style()
S = np.asarray(stft_rows("tms")); N = 1024; fs = 100e3
nrow = int(120 / (N / fs)) // 10 * 10
R = S[:nrow].reshape(-1, 10, N).mean(1)
Rdb = 10 * np.log10(R / np.median(R, axis=0))      # each bin relative to its own median
f = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs)) / 1e3
m = np.abs(f) <= 30
fig, ax = plt.subplots(figsize=(4.43, 3.2))
ax.imshow(Rdb[:, m], origin="upper", aspect="auto", cmap="viridis", vmin=-1.5, vmax=6,
          extent=[f[m][0], f[m][-1], nrow * N / fs, 0], interpolation="nearest", rasterized=True)
ax.grid(False)
ax.set_ylabel("time in recording (s)"); ax.set_xlabel("frequency offset (kHz)")
ax.set_xticks([-30, -20, -10, 0, 10, 20, 30])
fig.tight_layout()
save(fig, "ch08_tms_waterfall")
