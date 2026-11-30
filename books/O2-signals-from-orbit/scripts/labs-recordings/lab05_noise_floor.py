"""Lab 5 (rebuild of the lost scripts/lab05_noise.py), split into two figures of two panels:
  lab05_noise_floor.png  : (a) signal-free rows, (b) N0(f) bin by bin
  lab05_noise_floor2.png : (c) stability in 0.1 s blocks, (d) SatNOGS FM audio power in 0.1 s blocks
Code as in chapters/lab05.tex steps 1-7. Panel (d) uses SatNOGS observation 15108081 (third-party data);
set SR3_SATNOGS to the folder holding satnogs_15108081.ogg (or canvas.ogg)."""
import os
from sr3_common import *
apply_style()
fs, N = 100e3, 1024
x, _, _ = load("tms")
nrow = x.size // N
w = np.hanning(N)
F = np.empty((nrow, N), np.float32)
for r0 in range(0, nrow, 2000):
    y = np.asarray(x[r0*N:min(r0+2000, nrow)*N]).reshape(-1, N)
    F[r0:r0+y.shape[0]] = np.abs(np.fft.fftshift(np.fft.fft(y*w, axis=1), axes=1))**2 / (fs*np.sum(w**2))
f = np.fft.fftshift(np.fft.fftfreq(N, 1/fs))
t = np.arange(nrow) * N / fs
p = F[:, np.abs(f) < 20e3].mean(1)
p = np.convolve(p, np.ones(9)/9, "same")
busy = 10*np.log10(p / np.median(p)) > 1.0
quiet = ~np.convolve(busy, np.ones(200), "same").astype(bool)
N0 = F[quiet].mean(0)
mid = np.abs(f) < 0.4*fs
rows = np.flatnonzero(quiet)
n0 = np.median(N0[mid]); d = 10*np.log10(N0[mid])
print("signal-free rows %d (%.1f s); N0 %.3e per Hz = %.1f dB; tilt %.2f dB p-p"
      % (quiet.sum(), quiet.sum()*N/fs, n0, 10*np.log10(n0), d.max()-d.min()))
blk = 10
nb = rows.size // blk
bp = F[rows[:nb*blk]][:, mid].mean(1).reshape(nb, blk).mean(1)
tb = t[rows[:nb*blk]].reshape(nb, blk).mean(1)
print("0.1 s blocks: std/mean %.3f; last 50 s vs first 200 s %.2f dB"
      % (bp.std()/bp.mean(), 10*np.log10(bp[tb > 250].mean() / bp[tb < 200].mean())))

# ---- figure 1: (a), (b)
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.35), layout="constrained")
pdb = 10*np.log10(p/np.median(p))
a.plot(t, pdb, color=GREY, lw=0.4, label="all rows")
a.plot(t[quiet], pdb[quiet], ".", ms=0.8, color=TEAL, mec="none", label="signal-free", rasterized=True)
a.set_xlabel("time (s)"); a.set_ylabel("power, |f| < 20 kHz (dB re median)", fontsize=7)
a.set_ylim(-1.5, 10.5); a.set_xticks([0, 100, 200, 300])
a.set_title("(a) Choose signal-free rows", fontsize=8)
a.legend(loc="upper left", ncol=2, markerscale=6, handlelength=1.0, columnspacing=0.8, borderaxespad=0.1, fontsize=7)
b.plot(f/1e3, 10*np.log10(N0), color=TEAL, lw=0.9)
b.axhline(10*np.log10(n0), color=MAG, lw=0.9, ls="--")
b.text(0, 10*np.log10(n0)-1.7, f"$N_0$ = {n0/1e-8:.2f}$\\times10^{{-8}}$ per Hz\n(−{abs(10*np.log10(n0)):.1f} dB)", ha="center", va="top", fontsize=7.5, color=MAG)
b.set_xlim(-50, 50); b.set_ylim(-84, -71.5); b.set_xticks([-40, -20, 0, 20, 40])
b.set_xlabel("frequency (kHz)"); b.set_ylabel("$N_0$ (dB re 1 file unit per Hz)", fontsize=7.5)
b.set_title("(b) The noise floor, bin by bin", fontsize=8)
save(fig, "lab05_noise_floor")

# ---- figure 2: (c), (d)
DL = os.environ.get("SR3_SATNOGS", "data/satnogs")
ogg = next(os.path.join(DL, n) for n in ("satnogs_15108081.ogg", "canvas.ogg") if os.path.exists(os.path.join(DL, n)))
import soundfile as sf
au, fa = sf.read(ogg)
seg = int(0.1*fa); nba = au.size // seg
ap = 10*np.log10((au[:nba*seg].reshape(nba, seg)**2).mean(1))
med = np.median(ap)
print("audio %.1f s; block power median %.2f dB, 5th pct %.2f dB; blocks > 2 dB below median: %d"
      % (au.size/fa, med, np.percentile(ap, 5), (ap < med-2).sum()))
ta = (np.arange(nba)+0.5)*0.1
fig, (c, dd) = plt.subplots(1, 2, figsize=(W, 2.35), layout="constrained")
c.plot(tb, 10*np.log10(bp/np.median(bp)), ".", ms=1.6, color=TEAL, mec="none", rasterized=True)
c.set_ylim(-0.6, 0.5); c.set_xticks([0, 100, 200, 300])
c.set_xlabel("time (s)"); c.set_ylabel("noise, 0.1 s blocks (dB re median)", fontsize=7.5)
c.set_title("(c) A small step late in the pass", fontsize=8)
m = (ta >= 40) & (ta <= 120)
dd.plot(ta[m], ap[m]-med, color=ORANGE, lw=0.7)
dd.set_xlim(40, 120); dd.set_ylim(-8, 2)
dd.set_xlabel("time in SatNOGS audio (s)"); dd.set_ylabel("audio, 0.1 s blocks (dB re median)", fontsize=7.5)
dd.set_title("(d) FM audio quiets in bursts", fontsize=8)
save(fig, "lab05_noise_floor2")
