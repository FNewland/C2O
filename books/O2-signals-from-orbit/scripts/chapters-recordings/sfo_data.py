"""Shared helpers for SR2's rebuilt data plots (Signals from Orbit rev 4, series pass)."""
import sys
import numpy as np
sys.path.insert(0, "tools")
from sfo_series_style import *  # noqa

REC = "data/recordings/"
WF = "data/recordings/waterfalls/"
FILES = {"tms": ("tmicrosat2_chan100k.cf32", 100e3), "canvas": ("canvas_chan100k.cf32", 100e3),
         "funcube": ("funcube_chan20k.cf32", 20e3)}
OUT = "fig_src/"


def rec(name):
    f, fs = FILES[name]
    return np.memmap(REC + f, dtype=np.complex64, mode="r"), fs


def seg(name, t0, t1):
    x, fs = rec(name)
    return np.asarray(x[int(t0 * fs):int(t1 * fs)]).astype(np.complex128), fs


def psd(z, n=256, win=np.hanning):
    k = len(z) // n
    w = z[:k * n].reshape(k, n) * win(n)
    return (np.abs(np.fft.fftshift(np.fft.fft(w, axis=1), axes=1)) ** 2).mean(0)


def block_power_db(name, t0, t1, blk_s=1e-3):
    z, fs = seg(name, t0, t1)
    b = int(blk_s * fs)
    p = (np.abs(z[:len(z) // b * b]) ** 2).reshape(-1, b).mean(1)
    return t0 + np.arange(len(p)) * blk_s, 10 * np.log10(p / np.median(p))


def bursts(name, t0, t1, thr_db=1.5, blk_s=1e-3, min_len=0.02, gap=0.005):
    t, pdb = block_power_db(name, t0, t1, blk_s)
    on = pdb > thr_db
    out, i = [], 0
    idx = np.flatnonzero(on)
    if len(idx) == 0:
        return out
    s = p = idx[0]
    for k in idx[1:]:
        if (k - p) * blk_s > gap:
            out.append((t[s], t[p] + blk_s)); s = k
        p = k
    out.append((t[s], t[p] + blk_s))
    return [(a, b) for a, b in out if b - a >= min_len]


def save(fig, name):
    fig.savefig(OUT + name + ".png", dpi=300)


def stft_rows(name, N=1024):
    """|FFT|^2 of consecutive Hann-windowed N-sample rows over the whole file (cached)."""
    import os
    cache = f"build/script_cache/stft_{name}_{N}.npy"
    if os.path.exists(cache):
        return np.load(cache, mmap_mode="r")
    x, fs = rec(name); w = np.hanning(N); nrow = x.size // N
    S = np.zeros((nrow, N), np.float32)
    for r0 in range(0, nrow, 2000):
        r1 = min(r0 + 2000, nrow); y = np.asarray(x[r0 * N:r1 * N]).reshape(-1, N)
        S[r0:r1] = np.abs(np.fft.fftshift(np.fft.fft(y * w, axis=1), axes=1)) ** 2
    np.save(cache, S)
    return S


def burst_rows_tms(S, fs=100e3, band=25e3, thr_db=1.5, guard_s=1.0):
    """Rows whose power in |f| < band is > thr_db above the median row; noise rows are >= guard_s from any."""
    from scipy.ndimage import binary_dilation
    N = S.shape[1]; f = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs))
    pr = np.asarray(S[:, np.abs(f) < band]).sum(1)
    on = 10 * np.log10(pr / np.median(pr)) > thr_db
    near = binary_dilation(on, iterations=int(round(guard_s * fs / N)))
    return on, ~near


def um(s):
    """Typographic minus for numbers in figure text."""
    return s.replace("-", "−")
