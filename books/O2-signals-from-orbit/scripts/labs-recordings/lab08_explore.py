"""Reconstruction of the lost lab08_explore.py (Lab 8 steps 1-5 on canvas_chan100k.cf32). Run it to print the
lab's numbers; the lab08_*.py plot scripts import it."""
import os, numpy as np
fs, N = 100_000, 1024
path = os.path.join(os.environ.get("SATLINK_DATA", os.environ.get("SATLINK_REC_DIR", "data/recordings")),
                    "canvas_chan100k.cf32")
x = np.memmap(path, dtype=np.complex64, mode="r")
f = np.fft.fftshift(np.fft.fftfreq(N, 1/fs))
_cache = {}

def rows():
    """|FFT|^2 of every 1024-sample Hann block (10.24 ms rows)."""
    if "rows" not in _cache:
        nb = x.size // N; w = np.hanning(N); R = np.empty((nb, N), np.float32)
        for r0 in range(0, nb, 2000):
            b = np.asarray(x[r0*N:min(r0+2000, nb)*N]).reshape(-1, N)
            R[r0:r0+len(b)] = np.abs(np.fft.fftshift(np.fft.fft(b*w, axis=1), axes=1))**2
        _cache["rows"] = R
    return _cache["rows"]

def step2():
    R = rows(); P = R.mean(0)
    m = np.abs(f) >= 30e3; k = np.flatnonzero(m)[np.argmax(P[m])]
    return P, f[k], 10*np.log10(P[k]/np.median(P)), len(R)

def step3():
    R = rows(); t = np.arange(len(R))*N/fs
    rowpow = R[:, np.abs(f) < 20e3].mean(1)
    sm = np.convolve(rowpow, np.ones(9)/9, "same")
    z = 10*np.log10(sm/np.median(sm))
    on = np.r_[0, (z > 3).astype(int), 0]
    st, en = np.flatnonzero(np.diff(on) == 1), np.flatnonzero(np.diff(on) == -1)
    pk = np.array([z[a:b].max() for a, b in zip(st, en)]); i = int(np.argmax(pk))
    tc = t + N/fs/2                                       # row centres
    return dict(t=t, starts=t[st], st=st, en=en, t0=tc[st[i]], t1=tc[en[i]-1], peak=pk[i])

def spectrum(z, fs2, n=1024):
    k = len(z)//n; W = z[:k*n].reshape(k, n)*np.hanning(n)
    return np.fft.fftshift(np.fft.fftfreq(n, 1/fs2)), (np.abs(np.fft.fftshift(np.fft.fft(W, axis=1), axes=1))**2).mean(0)

_n = np.arange(129) - 64
h = np.sinc(2*10e3/fs*_n)*np.hamming(129); h /= h.sum()          # 129-tap windowed sinc, cut-off 10 kHz

def step4(t0=30.0, fspur=None):
    seg = np.asarray(x[int(t0*fs):int((t0+2)*fs)]).astype(complex)          # 2 s with no burst
    raw, filt = seg[::4], np.convolve(seg, h, "same")[::4]
    f2, Pr = spectrum(raw, fs/4); _, Pf = spectrum(filt, fs/4)
    return f2, Pf, Pr, f2[np.argmax(Pr)]

def step5(b3):
    s0 = int(round(b3["t0"]*fs)); cnt = int((b3["t1"]-b3["t0"])*fs)
    burst = np.asarray(x[s0-5000:s0+cnt+5000]).astype(complex)             # 50 ms margin each side
    fb, Pb = spectrum(burst, fs)
    m = np.abs(fb) < 30e3; E = np.clip(Pb - np.median(Pb), 0, None)
    fc = (fb[m]*E[m]).sum()/E[m].sum()                                     # power-weighted centre
    n = np.arange(len(burst))
    bb = np.convolve(burst*np.exp(-2j*np.pi*fc*n/fs), h, "same")[::4]
    fs2 = fs/4
    inst = np.angle(bb[1:]*np.conj(bb[:-1]))*fs2/(2*np.pi)
    return dict(fc=fc, bb=bb, fs2=fs2, inst=inst, s0=s0, cnt=cnt)

if __name__ == "__main__":
    print("step 1: %d bytes / 8 = %d samples = %.2f s" % (os.path.getsize(path), x.size, x.size/fs))
    y = np.asarray(x[:1_000_000]); print("        first samples:", np.round(x[:3], 3))
    print("        rms %.4f, max |I| %.3f, max |Q| %.3f" % (np.sqrt(np.mean(np.abs(y)**2)), np.abs(y.real).max(), np.abs(y.imag).max()))
    P, fsp, lvl, nfft = step2()
    print("step 2: %d FFTs averaged; strongest line outside |f|<30 kHz: %.0f Hz, %.1f dB above the floor" % (nfft, fsp, lvl))
    b3 = step3()
    print("step 3: %d bursts above 3 dB; starts (s):" % len(b3["starts"]), " ".join("%.1f" % v for v in b3["starts"]))
    print("        gaps:", " ".join("%.2f" % v for v in np.diff(b3["starts"])))
    print("        strongest burst: %.2f-%.2f s (peak %.1f dB)" % (b3["t0"], b3["t1"], b3["peak"]))
    f2, Pf, Pr, fm = step4()
    print("step 4: predicted %+.0f Hz; measured %+.0f Hz" % (((fsp + 12500) % 25000) - 12500, fm))
    s5 = step5(b3)
    print("step 5: burst centre %.0f Hz; %d samples after decimation; discriminator rms %.0f Hz"
          % (s5["fc"], len(s5["bb"]), np.sqrt(np.mean(s5["inst"]**2))))
    print("        annotation sample_start %d count %d" % (s5["s0"], s5["cnt"]))
