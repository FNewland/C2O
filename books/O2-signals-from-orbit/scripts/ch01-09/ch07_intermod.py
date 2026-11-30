"""Two tones through a cubic non-linearity y = x + a3 x^3 (simulated), as in rev 3. Left: spectrum; right: sweep."""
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
import numpy as np
setup()
rng = np.random.default_rng(1)
N = 2**16; n = np.arange(N); f1, f2 = 0.2, 0.23; a3 = -0.1
def amp(A, noise=1e-5):
    x = A*(np.cos(2*np.pi*f1*n) + np.cos(2*np.pi*f2*n)); y = x + a3*x**3
    return y + noise*rng.normal(size=N)
w = np.hanning(N)
def spec(y): S = np.abs(np.fft.rfft(y*w))**2; return S
y = amp(0.3, noise=3e-4); S = spec(y); f = np.fft.rfftfreq(N)
SdB = 10*np.log10(S/S.max())
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3))
ax = axs[0]; ax.plot(f, SdB, color=TEAL, lw=0.5)
for fx, lab, c in ((f1, "f₁", INK), (f2, "f₂", INK), (2*f1-f2, "2f₁−f₂", MAG), (2*f2-f1, "2f₂−f₁", MAG)):
    k = np.argmin(abs(f-fx)); ax.text(fx, SdB[k-3:k+4].max()+3, lab, ha="center", fontsize=7, color=c)
ax.set_xlim(0.12, 0.30); ax.set_ylim(-110, 12); ax.set_xlabel("frequency (cycles/sample)"); ax.set_ylabel("power (dB re. strongest)")
ax.set_title("Two strong carriers"); ax.set_xticks([0.15, 0.2, 0.25, 0.3])
ax = axs[1]; Pin = np.arange(-50, -5, 2.0); wt = []; im = []
k1 = np.argmin(abs(f-f1)); k3 = np.argmin(abs(f-(2*f1-f2))); ref = np.sum(w**2)*N/4
for p in Pin:
    A = 10**(p/20); S = spec(amp(A, noise=0)); wt.append(10*np.log10(S[k1-2:k1+3].sum()/ref*2)); im.append(10*np.log10(S[k3-2:k3+3].sum()/ref*2))
wt, im = np.array(wt), np.array(im)
print("slopes", np.polyfit(Pin[:10], wt[:10], 1)[0], np.polyfit(Pin[:10], im[:10], 1)[0])
ax.plot(Pin, wt, color=TEAL, label="wanted (slope 1)"); ax.plot(Pin, im, color=MAG, label="IM3 (slope 3)")
ax.set_xlabel("input power per tone (dB)"); ax.set_ylabel("output power (dB)"); ax.set_title("IM3 grows 3 dB per dB")
ax.legend(loc="lower right", fontsize=7, handlelength=1.0)
save(fig, "ch07_intermod")
