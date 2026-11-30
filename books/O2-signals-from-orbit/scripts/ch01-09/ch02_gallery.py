"""ch02_gallery: six downlink formats on the same waterfall scale (Fig. 2.15). Simulated at 192 kS/s, 512-point FFTs
(Hann, no overlap), 2 s tall, time upwards, complex white noise added. Formats: CW (Morse OOK, 20 wpm, +1 kHz),
FM voice (synthetic voiced speech, +-5 kHz peak deviation), AFSK 1200 on FM (+-3 kHz), 9600 Bd GMSK bursts
(h 0.5, BT 0.5, 120 ms every 0.5 s), 1200 Bd BPSK (RRC 0.35, continuous), LoRa SF8 at 62.5 kHz (two packets)."""
import numpy as np
# --- series style (Signals from Orbit, open space book series) ---
import os, sys, logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # silence DejaVu "semibold" fallback notes
sys.path.insert(0, "tools")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sfo_series_style import *          # Montserrat (+DejaVu fallback), series palette, print sizes
W = 4.43                                 # text width, in
OUT = os.path.dirname(os.path.abspath(__file__))
GREEN, BLUE = COLORS["accent_3"], COLORS["accent_4"]   # extra series colours (green, purple)
def setup():
    apply_style()
    plt.rcParams.update({"figure.constrained_layout.use": True, "figure.constrained_layout.h_pad": 0.03,
        "figure.constrained_layout.w_pad": 0.03, "axes.titlepad": 4, "axes.labelpad": 2,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
        "legend.handlelength": 1.6, "legend.borderaxespad": 0.3, "axes.titlecolor": INK})
def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300)   # no bbox tight: keeps the exact 4.43 in width
    plt.close(fig)
setup()
# --- end series style ---
setup()
fs = 192000; T = 2.0; N = int(fs*T); t = np.arange(N)/fs
rng = np.random.default_rng(11)
def fm(audio, dev): return np.exp(2j*np.pi*dev*np.cumsum(audio)/fs)
def gauss(BT, sps, span=3):
    tt = np.arange(-span*sps, span*sps + 1)/sps; s = np.sqrt(np.log(2))/(2*np.pi*BT); g = np.exp(-tt**2/(2*s**2)); return g/g.sum()
# CW: Morse "CQ CQ DE" at 20 wpm (dot 60 ms), carrier at +1 kHz
morse = {"C": "-.-.", "Q": "--.-", "D": "-..", "E": "."}
keys = []
for w in "CQ CQ DE".split():
    for ch in w:
        for s in morse[ch]: keys += [1]*(1 if s == "." else 3) + [0]
        keys += [0]*2
    keys += [0]*4
dot = int(0.06*fs); env = np.repeat(keys, dot)[:N]; env = np.r_[env, np.zeros(N - len(env))]
cw = env*np.exp(2j*np.pi*1000*t)
# FM voice: pitch 110-160 Hz with harmonics to 3 kHz, syllable envelope ~4 Hz, pauses
f0 = 130 + 25*np.sin(2*np.pi*0.7*t); ph0 = 2*np.pi*np.cumsum(f0)/fs
aud = sum((1/k)*np.sin(k*ph0) for k in range(1, 23))
syl = 0.25 + 0.75*np.abs(np.sin(2*np.pi*1.9*t + 0.6*np.sin(2*np.pi*0.9*t)))
gate = 1 - 0.85*((t > 1.25) & (t < 1.42))
aud = aud*syl*gate; aud /= np.abs(aud).max()
voice = fm(aud, 5000)
# AFSK 1200 on FM, +-3 kHz deviation, packet for the whole window
sp = fs//1200; b = rng.integers(0, 2, N//sp + 1)
fa = np.repeat(np.where(b == 1, 1200, 2200), sp)[:N]
afsk_audio = np.cos(2*np.pi*np.cumsum(fa)/fs)
afsk = fm(afsk_audio, 3000)
# 9600 Bd GMSK bursts (h 0.5 -> +-2.4 kHz), 120 ms every 0.5 s
sps = fs//9600; nb = N//sps + 1
fr = np.convolve(np.repeat(2*rng.integers(0, 2, nb) - 1, sps).astype(float), gauss(0.5, sps), mode="same")[:N]
gmsk = np.exp(1j*np.pi*0.5*np.cumsum(fr)/sps)*(((t - 0.05) % 0.5) < 0.12)
# 1200 Bd BPSK, RRC 0.35
def rrc(beta, span, sps):
    x = np.arange(-span*sps/2, span*sps/2 + 1)/sps; h = np.zeros_like(x)
    for i, v in enumerate(x):
        if abs(v) < 1e-9: h[i] = 1 - beta + 4*beta/np.pi
        elif abs(abs(4*beta*v) - 1) < 1e-9: h[i] = beta/np.sqrt(2)*((1+2/np.pi)*np.sin(np.pi/(4*beta)) + (1-2/np.pi)*np.cos(np.pi/(4*beta)))
        else: h[i] = (np.sin(np.pi*v*(1-beta)) + 4*beta*v*np.cos(np.pi*v*(1+beta)))/(np.pi*v*(1-(4*beta*v)**2))
    return h
sp2 = fs//1200; up = np.zeros(N); up[::sp2] = 2*rng.integers(0, 2, len(up[::sp2])) - 1
bpsk = np.convolve(up, rrc(0.35, 12, sp2), mode="same"); bpsk /= np.sqrt((bpsk**2).mean())
# LoRa SF8, 62.5 kHz: two packets of chirps
SF, BW = 8, 62500; Ts = 2**SF/BW; ns = int(round(Ts*fs))
lora = np.zeros(N, complex)
for start, nsym in [(0.05, 170), (1.15, 100)]:
    i0 = int(start*fs)
    for k in range(nsym):
        sym = 0 if k < 8 else rng.integers(0, 2**SF)
        tt = np.arange(ns)/fs; frac = (sym/2**SF + tt/Ts) % 1
        f = -BW/2 + BW*frac; ph = 2*np.pi*np.cumsum(f)/fs
        a = i0 + k*ns
        if a + ns > N: break
        lora[a:a + ns] = np.exp(1j*ph)
panels = [("CW beacon", cw, 1.0), ("FM voice", voice, 1.0), ("AFSK 1200 on FM", afsk, 1.0),
          ("9600 Bd GMSK bursts", gmsk, 1.0), ("1200 Bd BPSK", bpsk, 0.6), ("LoRa SF8, 62.5 kHz", lora, 1.0)]
nfft = 512; win = np.hanning(nfft); rows = N//nfft
fig, axs = plt.subplots(2, 3, figsize=(W, 3.1), sharex=True, sharey=True)
for a, (name, s, amp) in zip(axs.ravel(), panels):
    x = amp*s + (rng.normal(size=N) + 1j*rng.normal(size=N))*0.9
    X = np.fft.fftshift(np.fft.fft(x[:rows*nfft].reshape(rows, nfft)*win, axis=1), axes=1)
    P = 10*np.log10(np.abs(X)**2 + 1e-12); P -= np.median(P)
    a.imshow(P, origin="upper", aspect="auto", cmap="viridis", vmin=-8, vmax=22,
             extent=[-fs/2e3, fs/2e3, rows*nfft/fs, 0], interpolation="antialiased")
    a.set_xlim(-50, 50); a.set_title(name, fontsize=7.5); a.grid(False)
    a.set_xticks([-40, 0, 40]); a.set_yticks([0, 1, 2])
for a in axs[1]: a.set_xlabel("offset (kHz)")
for a in axs[:, 0]: a.set_ylabel("time (s)")
save(fig, "ch02_gallery")
