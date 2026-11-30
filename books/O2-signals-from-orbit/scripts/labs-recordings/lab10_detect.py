"""The code of chapters/lab10.tex steps 1-6, extracted verbatim (only the recording path is changed).
Run from any folder; writes bursts.npy there. Reproduces every number the lab prints."""
import os
import numpy as np
fs, L = 100_000, 2048                       # 20.48 ms frames, 48.8 Hz bins
x = np.memmap(os.path.join(os.environ.get('SATLINK_REC_DIR', 'data/recordings'), 'tmicrosat2_chan100k.cf32'), dtype=np.complex64, mode='r')
nfr = len(x) // L
P = np.empty((nfr, L), np.float32)
for i in range(0, nfr, 2000):  # 2000 frames at a time keeps memory small
    seg = np.asarray(x[i*L:min(nfr, i+2000)*L]).reshape(-1, L)
    P[i:i+len(seg)] = np.abs(np.fft.fftshift(np.fft.fft(seg, axis=1), axes=1))**2
t = (np.arange(nfr) + 0.5) * L / fs         # frame centres, s
f = np.fft.fftshift(np.fft.fftfreq(L, 1/fs))
print(nfr, 'frames')

half = int(5 / (L/fs))                      # +-5 s of frames
# compute every 25th frame, interpolate between
idx = np.arange(0, nfr, 25)
fl = np.array([np.median(P[max(0, i-half):i+half+1], axis=0) for i in idx])
floor = np.empty_like(P)
for j in range(L):
    floor[:, j] = np.interp(np.arange(nfr), idx, fl[:, j])
Z = P / floor * np.log(2)                   # noise-only cells now have mean 1
qf = np.median(floor[(t > 2) & (t < 28)], axis=0)
print('floor at 48 kHz: %.1f dB re centre'
      % (10*np.log10(qf[np.argmin(abs(f - 48e3))] / np.median(qf))))

nb = int(round(12000 / (fs/L)))             # 246 bins = 12 kHz
band = np.abs(f) < 35000
cs = np.cumsum(np.concatenate([np.zeros((nfr, 1), np.float32), Z[:, band]], axis=1),
               axis=1)
S = cs[:, nb:] - cs[:, :-nb]                # every 12 kHz window in every frame
z = (S.max(axis=1) - nb) / np.sqrt(nb)      # z-score of the best window
print(nb, 'bins per window; median z %.2f' % np.median(z))

first = (t > 2) & (t < 32)
print('largest z in 2-32 s: %.1f at t = %.2f s'
      % (z[first].max(), t[first][z[first].argmax()]))
quiet = (t > 2) & (t < 28)
print('noise-only: %d frames, z mean %.2f, sd %.2f, %.1f %% above 3'
      % (quiet.sum(), z[quiet].mean(), z[quiet].std(), 100*np.mean(z[quiet] > 3)))
# 2e-3 per frame = 0.1 false alarms per second
thr = np.quantile(z[quiet], 1 - 2e-3)
print('threshold z = %.2f (from 2-32 s it would be %.2f)'
      % (thr, np.quantile(z[first], 1 - 2e-3)))

det = z > thr
edge = np.flatnonzero(np.diff(np.r_[0, det.astype(int), 0]))
a, b = edge[::2], edge[1::2] - 1            # first and last frame of each event
peak = np.array([z[i:j+1].max() for i, j in zip(a, b)])
strong = peak >= 10
print('%d events: %d with peak z >= 10 (lowest %.1f), %d below (highest %.1f)'
      % (len(a), strong.sum(), peak[strong].min(),
         (~strong).sum(), peak[~strong].max()))
busy = np.zeros(nfr, bool)
for i, j in zip(a[strong], b[strong]):
    busy[i:j+1] = True
print('expected noise crossings: %.1f' % ((~busy).sum() * 2e-3))
# start, end in seconds, padded one frame
bursts = np.c_[t[a[strong]] - L/fs, t[b[strong]] + L/fs]
np.save('bursts.npy', bursts)

def carrier_x2(seg, rs=9600):
    n = 1 << 18
    X2 = np.abs(np.fft.fft(seg**2, n))**2
    df = fs / n; h = int(round(rs/2/df))
    k = np.arange(int(-40000/df), int(40000/df))        # candidate 2fc
    score = np.sqrt(X2[(k-h) % n] * X2[(k+h) % n])      # both lines must be there
    return k[score.argmax()] * df / 2

def bits(seg, rs=9600):
    fc = carrier_x2(seg)
    y = seg * np.exp(-2j*np.pi*fc*np.arange(len(seg))/fs)
    Y = np.fft.fft(y); Y[np.abs(np.fft.fftfreq(len(y), 1/fs)) > 5000] = 0
    y = np.fft.ifft(Y)
    d = np.angle(y[1:] * np.conj(y[:-1]))               # FM discriminator
    d = np.convolve(d - np.median(d), np.ones(6)/6, 'same')
    sps = fs / rs
    cands = [np.interp(p + sps*np.arange(int((len(d)-3-p)/sps)),
                       np.arange(len(d)), d)
             for p in np.arange(10)*sps/10]              # 10 timing phases
    v = max(cands, key=lambda c: np.mean(np.abs(c)))     # keep the most open one
    return (v > 0).astype(np.uint8)

def descramble_nrzi(b):
    # G3RUH: 1 + x^12 + x^17
    s = b.copy(); s[17:] = b[17:] ^ b[5:-12] ^ b[:-17]; s[:17] = 0
    return np.r_[1, (s[1:] == s[:-1]).astype(np.uint8)]  # NRZI: no change = 1

def flag_run(b):
    w = np.lib.stride_tricks.sliding_window_view(b, 8)
    pos = set(np.flatnonzero((w == [0, 1, 1, 1, 1, 1, 1, 0]).all(axis=1)))
    best = 0
    for p in pos:
        n = 0
        while p + 8*n in pos:
            n += 1
        best = max(best, n)
    return best

rng = np.random.default_rng(1)
sig, ctl = [], []
for s0, s1 in bursts[(bursts[:, 1] - bursts[:, 0]) < 1.0]:
    sig.append(flag_run(descramble_nrzi(bits(
        np.asarray(x[int(s0*fs):int(s1*fs)])))))
    while True:  # a quiet segment of the same length
        q0 = rng.uniform(1, len(x)/fs - 2)
        if not np.any((q0 + s1 - s0 > bursts[:, 0] - 0.3)
                      & (q0 < bursts[:, 1] + 0.3)):
            break
    ctl.append(flag_run(descramble_nrzi(bits(
        np.asarray(x[int(q0*fs):int((q0 + s1 - s0)*fs)])))))
sig, ctl = np.array(sig), np.array(ctl)
print('bursts: %d of %d with >= 3 flags, %d with >= 6'
      % (np.sum(sig >= 3), len(sig), np.sum(sig >= 6)))
print('control: %d of %d with >= 3 flags, longest run %d'
      % (np.sum(ctl >= 3), len(ctl), ctl.max()))
nbits = int(np.sum(bursts[(bursts[:, 1] - bursts[:, 0]) < 1.0] @ [-1, 1]) * 9600)
print('chance of >= 3 flags in the control: %.3f' % (nbits * 2.0**-24))
