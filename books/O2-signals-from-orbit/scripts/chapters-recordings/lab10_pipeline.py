"""Lab 10 detection pipeline (code as printed in lab10.tex), cached to tmp/lab10.npz."""
import os
import numpy as np
from sfo_data import rec
CACHE = "build/script_cache/lab10.npz"


def run():
    if os.path.exists(CACHE):
        d = np.load(CACHE); return {k: d[k] for k in d.files}
    fs, L = 100_000, 2048
    x, _ = rec("tms")
    nfr = len(x) // L
    P = np.empty((nfr, L), np.float32)
    for i in range(0, nfr, 2000):
        seg = np.asarray(x[i * L:min(nfr, i + 2000) * L]).reshape(-1, L)
        P[i:i + len(seg)] = np.abs(np.fft.fftshift(np.fft.fft(seg, axis=1), axes=1)) ** 2
    t = (np.arange(nfr) + 0.5) * L / fs
    f = np.fft.fftshift(np.fft.fftfreq(L, 1 / fs))
    half = int(5 / (L / fs))
    idx = np.arange(0, nfr, 25)
    fl = np.array([np.median(P[max(0, i - half):i + half + 1], axis=0) for i in idx])
    floor = np.empty_like(P)
    for j in range(L):
        floor[:, j] = np.interp(np.arange(nfr), idx, fl[:, j])
    Z = P / floor * np.log(2)
    qf = np.median(floor[(t > 2) & (t < 28)], axis=0)
    nb = int(round(12000 / (fs / L)))
    band = np.abs(f) < 35000
    cs = np.cumsum(np.concatenate([np.zeros((nfr, 1), np.float32), Z[:, band]], axis=1), axis=1)
    S = cs[:, nb:] - cs[:, :-nb]
    z = (S.max(axis=1) - nb) / np.sqrt(nb)
    i0, i1 = np.searchsorted(t, 34.3), np.searchsorted(t, 38.3)
    out = dict(t=t, f=f, z=z, qf=qf, Zcut=Z[i0:i1], tcut=t[i0:i1], nb=nb)
    np.savez(CACHE, **out)
    return out
