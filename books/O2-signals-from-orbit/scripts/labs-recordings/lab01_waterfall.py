"""Lab 1 step 2: waterfall of T-MicroSat-2, 35-46 s, 1024-pt Hann FFTs, pairs of rows averaged (20.5 ms/row).
Follows chapters/lab01.tex step 2 exactly, except that time runs down (series waterfall convention)."""
from sr3_common import *
apply_style()
x, fs, f0 = load("tms")
t0, t1, nfft = 35.0, 46.0, 1024
seg = np.asarray(x[int(t0*fs):int(t1*fs)])
S = waterfall_rows(seg, nfft, avg=2)
Sdb = 10*np.log10(S)
f = np.fft.fftshift(np.fft.fftfreq(nfft, 1/fs))
fig, ax = plt.subplots(figsize=(W, 2.75), layout="constrained")
med = np.median(Sdb)
show_waterfall(ax, Sdb, f/1e3, t0, t1, med-3, med+15)
ax.set_xlabel("offset from 401.025 MHz (kHz)"); ax.set_ylabel("time in recording (s)")
ax.set_title("T-MicroSat-2, 35–46 s: 1024-point FFTs, 2 averaged per row")
ax.grid(False); ax.set_yticks(np.arange(36, 47, 2))
save(fig, "lab01_waterfall")
