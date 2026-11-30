"""Worked example 4.4 track: 1024-pt Hann rows of the T-MicroSat-2 file, groups of rows whose power in +-20 kHz
is > 1 dB above its median, noise-subtracted burst spectra, power-weighted centroid within +-5 kHz of the peak
(iterated three times)."""
import numpy as np
from scipy.optimize import least_squares
from sfo_data import stft_rows, burst_rows_tms


def track(gap=0, min_rows=1, noise="quiet"):
    S = stft_rows("tms"); N = 1024; fs = 100e3
    f = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs))
    pr = np.asarray(S[:, np.abs(f) < 20e3]).sum(1)
    on = 10 * np.log10(pr / np.median(pr)) > 1.0
    idx = np.flatnonzero(on)
    groups = [g for g in np.split(idx, np.flatnonzero(np.diff(idx) > gap + 1) + 1) if len(g) >= min_rows]
    _, quiet = burst_rows_tms(S)
    Pn = np.asarray(S[quiet]).mean(0) if noise == "quiet" else np.median(np.asarray(S), 0) / np.log(2)
    T, FC = [], []
    for g in groups:
        P = np.asarray(S[g[0]:g[-1] + 1]).mean(0) - Pn
        P = np.clip(P, 0, None)
        c = f[np.argmax(np.convolve(P, np.ones(5) / 5, "same"))]
        for _ in range(3):
            m = np.abs(f - c) <= 5000
            c = np.sum(P[m] * f[m]) / np.sum(P[m])
        T.append((g[0] + g[-1] + 1) / 2 * N / fs); FC.append(c)
    return np.array(T), np.array(FC), groups


def scurve(p, t):
    foff, A, B, t0 = p
    u = B * (t - t0)
    return foff - A * u / np.sqrt(1 + u * u)


def fit(T, FC):
    best = None
    for A0 in (8e3, 9e3, 10e3):
        for t00 in (130, 150, 170):
            r = least_squares(lambda p: scurve(p, T) - FC, [-5000, A0, 0.013, t00], loss="soft_l1", f_scale=200)
            if best is None or r.cost < best.cost:
                best = r
    res = FC - scurve(best.x, T)
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    keep = np.abs(res) < 3.5 * s
    r = least_squares(lambda p: scurve(p, T[keep]) - FC[keep], best.x, loss="soft_l1", f_scale=200)
    return r.x, keep
