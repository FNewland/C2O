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
fig, axs = plt.subplots(1, 2, figsize=(W, 2.4))
ax = axs[0]; t = np.linspace(0, 1, 2000); ts = np.arange(11)/10
ax.plot(t, np.cos(2*np.pi*9*t), color=GREY, lw=0.7, label="true signal, 9 Hz")
ax.plot(t, np.cos(2*np.pi*1*t), color=MAG, ls="--", label="what the samples imply, 1 Hz")
ax.plot(ts, np.cos(2*np.pi*9*ts), "o", color=TEAL, ms=3.5, label="samples at fs = 10 Hz")
ax.set_xlabel("time (s)"); ax.set_ylim(-1.1, 1.1); ax.set_title("9 Hz sampled at 10 Hz")
ax = axs[1]; f = np.linspace(0, 30, 3001); fs = 10
real = np.abs(((f + fs/2) % fs) - fs/2); cplx = ((f + fs/2) % fs) - fs/2
cp = cplx.copy(); cp[np.abs(np.diff(cplx, prepend=cplx[0])) > 1] = np.nan
ax.plot(f, real, color=TEAL, label="real samples:\nfold into 0…fs/2"); ax.plot(f, cp, color=MAG, ls="--", label="complex samples:\nwrap into ±fs/2")
ax.axhline(0, color=INK, lw=0.6); ax.set_xlabel("true frequency (Hz)"); ax.set_ylabel("apparent frequency (Hz)"); ax.set_title("Where it lands, fs = 10 Hz")
ax.set_ylim(-5.5, 5.5); ax.set_xticks([0, 10, 20, 30])
h0, l0 = axs[0].get_legend_handles_labels(); h1, l1 = ax.get_legend_handles_labels()
fig.legend(h0 + h1, ["true 9 Hz", "implied 1 Hz", "samples, fs = 10 Hz", "real: fold into 0…fs/2", "complex: wrap into ±fs/2"],
           loc="outside lower center", ncol=3, fontsize=7, columnspacing=0.7, handlelength=1.4)
save(fig, "ch08_aliasing")
