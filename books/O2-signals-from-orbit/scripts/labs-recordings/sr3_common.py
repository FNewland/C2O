"""Shared helpers for agent SR3's rebuilt lab plots (Signals from Orbit, series style, 4.43 in).

Waterfall convention used in every SR3 figure: TIME RUNS DOWN the page (earliest at the top),
FREQUENCY RUNS ACROSS (offset from the nominal downlink, kHz). Colormap viridis (dark = low power),
which is what the labs' own code uses.
"""
import os, sys
sys.path.insert(0, "tools")
from sfo_series_style import *          # noqa: F401,F403  apply_style, TEAL, MAG, ORANGE, GREY, INK, COLORS, SERIES, LIGHT
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = 4.43
REC = os.environ.get("SATLINK_REC_DIR", "data/recordings")
OUT = os.path.dirname(os.path.abspath(__file__))
FILES = {"tms": ("tmicrosat2_chan100k.cf32", 100_000, 401.025),
         "canvas": ("canvas_chan100k.cf32", 100_000, 437.250),
         "funcube": ("funcube_chan20k.cf32", 20_000, 145.935)}


def load(key):
    name, fs, f0 = FILES[key]
    return np.memmap(os.path.join(REC, name), dtype=np.complex64, mode="r"), fs, f0


def waterfall_rows(seg, nfft, avg=1):
    rows = len(seg) // nfft
    blocks = np.asarray(seg[:rows * nfft]).reshape(rows, nfft) * np.hanning(nfft)
    S = np.abs(np.fft.fftshift(np.fft.fft(blocks, axis=1), axes=1)) ** 2
    if avg > 1:
        S = S[:rows // avg * avg].reshape(-1, avg, nfft).mean(1)
    return S


def show_waterfall(ax, Sdb, f_khz, t0, t1, vmin, vmax, cmap="viridis", interpolation="antialiased"):
    """Time runs DOWN: first row at the top."""
    return ax.imshow(Sdb, aspect="auto", origin="upper", cmap=cmap, interpolation=interpolation,
                     extent=[f_khz[0], f_khz[-1], t1, t0], vmin=vmin, vmax=vmax, rasterized=True)


def save(fig, name):
    p = os.path.join(OUT, name + ".png")
    fig.savefig(p, dpi=300)
    plt.close(fig)
    print("wrote", p)
