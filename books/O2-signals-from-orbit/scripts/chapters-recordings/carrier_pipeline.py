"""Chapter 10/11 burst list and per-burst x^2 carrier estimates (code as printed in Lab 10 and Lab 11)."""
import os
import numpy as np
from sfo_data import rec
from lab10_pipeline import run
fs, L = 100_000, 2048


def events():
    d = run(); t, z = d["t"], d["z"]
    quiet = (t > 2) & (t < 28)
    thr = np.quantile(z[quiet], 1 - 2e-3)
    det = z > thr
    edge = np.flatnonzero(np.diff(np.r_[0, det.astype(int), 0]))
    a, b = edge[::2], edge[1::2] - 1
    peak = np.array([z[i:j + 1].max() for i, j in zip(a, b)])
    return t, z, thr, a, b, peak


def carrier_x2(seg, rs=9600):
    n = 1 << 18
    X2 = np.abs(np.fft.fft(seg ** 2, n)) ** 2
    df = fs / n; h = int(round(rs / 2 / df))
    k = np.arange(int(-40000 / df), int(40000 / df))
    s = np.log(np.sqrt(X2[(k - h) % n] * X2[(k + h) % n]))
    j = int(np.clip(s.argmax(), 1, len(s) - 2))
    d = 0.5 * (s[j - 1] - s[j + 1]) / (s[j - 1] - 2 * s[j] + s[j + 1])
    return (k[j] + d) * df / 2


def flyby(p, t):
    foff, A, B, t0 = p
    u = B * (t - t0)
    return foff - A * u / np.sqrt(1 + u * u)


def carriers(include_weak=False):
    """Per-burst x^2 carrier for Lab 10 events < 1 s (padded one frame each side, as bursts.npy)."""
    cache = "build/script_cache/carriers.npz"
    if os.path.exists(cache):
        d = np.load(cache); out = {k: d[k] for k in d.files}
    else:
        t, z, thr, a, b, peak = events()
        s = t[a] - L / fs; e = t[b] + L / fs
        x, _ = rec("tms")
        F = np.array([carrier_x2(np.asarray(x[int(p * fs):int(q * fs)], complex)) for p, q in zip(s, e)])
        out = dict(s=s, e=e, peak=peak, F=F)
        np.savez(cache, **out)
    return out
