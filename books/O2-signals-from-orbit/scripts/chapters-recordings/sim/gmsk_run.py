import sys, json; sys.path.insert(0, 'scripts/chapters-recordings/sim')
from gmsk import *
rng = np.random.default_rng(1414)
NB = 40000
out = {}
for BT in [0.3, 0.5]:
    a = rng.choice([-1., 1.], NB); s, g, L = modulate(a, BT)
    C0 = laurent_c0(g, L)
    S = np.cumsum(a); p = np.round(np.real(1j ** (S - np.arange(1, NB + 1)))).astype(int)
    rot = (1j ** (-(np.arange(NB) + 1))).astype(complex)
    # genie delays (noise-free)
    y0 = np.convolve(s, C0[::-1]); kk = np.arange(10, NB - 10)
    dl = min(range(80), key=lambda d: (lambda u: np.std(u) / max(np.mean(u), 1e-9))((y0[d + kk * SPS] * rot[kk]).real * p[kk]))
    # discriminator genie offset
    f = np.fft.fftfreq(len(s), 1 / SPS)
    def disc(z):
        Z = np.fft.fft(z); Z[np.abs(f) > 0.6] = 0; return np.fft.ifft(Z)
    z0 = disc(s); bestd = None
    for d in range(SPS * 4):
        idx = d + np.arange(NB - 6) * SPS
        v = np.angle(z0[idx + SPS] * np.conj(z0[idx]))
        for lag in range(-3, 4):
            ref = a[np.arange(NB - 6) + lag] if lag >= 0 else None
            if ref is None: continue
            m = np.mean(v * ref) / np.std(v * ref)
            if bestd is None or m > bestd[0]: bestd = (m, d, lag)
    _, dd, lag = bestd
    res = []
    for eb in np.arange(0, 18.01, 1.0):
        n0 = SPS / 10 ** (eb / 10)
        r = s + np.sqrt(n0 / 2) * (rng.standard_normal(len(s)) + 1j * rng.standard_normal(len(s)))
        y = np.convolve(r, C0[::-1])
        v = (y[dl + np.arange(NB) * SPS] * rot).real
        ph = np.sign(v).astype(int)
        pe = np.mean(ph != p); ah = ph[1:] * ph[:-1]; de = np.mean(ah != a[1:])
        z = disc(r); idx = dd + np.arange(NB - 6) * SPS
        vd = np.angle(z[idx + SPS] * np.conj(z[idx]))
        ee = np.mean(np.sign(vd) != a[np.arange(NB - 6) + lag])
        res.append((float(eb), float(pe), float(de), float(ee)))
        print(BT, eb, '%.2e %.2e %.2e' % (pe, de, ee), flush=True)
    out[str(BT)] = dict(res=res, disc_offset=int(dd), lag=int(lag))
json.dump(out, open('gmsk_res.json', 'w'), indent=1)
