"""Synthetic: the rev 3 script is not available, so this is a new realisation of the same model
(400 half-second blocks, a smooth pass profile, exponential (Rayleigh-power) fading, an unbiased but noisy
per-block estimator that can return negative values). The seed is chosen so that 87 blocks are negative,
as in the rev 3 caption; the two peak values differ slightly and are printed for the caption."""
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
def realise(seed):
    rng = np.random.default_rng(seed)
    t = np.arange(400)*0.5
    prof_db = 5.0 - 4.0*((t-100)/100)**2                     # pass profile, 1 dB at the ends, 5 dB at the top
    true = 10**(prof_db/10)*rng.exponential(1.0, t.size)       # fading
    est = true + rng.normal(0, 1.2, t.size)                    # unbiased, noisy estimate (linear)
    return t, est
seed = next(s for s in range(5000) if (realise(s)[1] <= 0).sum() == 87)
t, est = realise(seed)
win = 10
lin = np.convolve(est, np.ones(win)/win, "valid"); lin_db = 10*np.log10(np.where(lin > 0, lin, np.nan))
blk_db = np.where(est > 0, 10*np.log10(np.clip(est, 1e-12, None)), -99.0)
dbav = np.convolve(blk_db, np.ones(win)/win, "valid"); tc = t[win-1:]
print("seed", seed, "negative blocks", (est <= 0).sum(), "peak linear-avg %.2f dB, peak dB-avg %.2f dB" % (np.nanmax(lin_db), dbav.max()))
fig, axs = plt.subplots(1, 2, figsize=(W, 2.6), width_ratios=[1.9, 1])
ax = axs[0]
ax.plot(t[est > 0], blk_db[est > 0], ".", color=GREY, ms=1.8, label="0.5 s block estimates (dB)")
ax.plot(tc, lin_db, color=TEAL, lw=1.0, label="5 s average, linear, then dB")
ax.plot(tc, dbav, color=MAG, lw=0.9, label="5 s average of dB, −99 for gaps")
ax.axhline(3, color=INK, ls="--", lw=0.6)
ax.set_ylim(-20, 15); ax.set_xlim(0, 200); ax.set_xlabel("time (s)"); ax.set_ylabel("Es/N0 (dB)")
ax.set_title("Synthetic fading pass")
ax.text(198, 13.8, "dashed: an example decoder floor", fontsize=7, ha="right", va="top")
ax = axs[1]
vals = [0, 10, 5.0, 10*np.log10(5.5)]; cols = [GREY, GREY, MAG, TEAL]
ax.bar(range(4), vals, 0.6, color=cols)
for i, v in enumerate(vals): ax.text(i, v+0.25, f"{v:.1f}", ha="center", fontsize=7.5)
ax.set_xticks(range(4), ["1st\nblock", "2nd\nblock", "mean\nof dB", "dB of\nmean"], fontsize=7)
ax.tick_params(axis="x", length=0); ax.grid(axis="x", visible=False); ax.set_ylim(0, 12); ax.set_ylabel("dB")
ax.set_title("0 dB and 10 dB")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=2, columnspacing=0.8, handlelength=1.2, markerscale=3)
save(fig, "ch06_db_averaging")
