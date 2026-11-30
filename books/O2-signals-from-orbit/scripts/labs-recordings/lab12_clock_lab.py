"""The code of chapters/lab12.tex steps 1-4, extracted verbatim (recording path changed). Needs bursts.npy."""
import os
import numpy as np
fs, rs = 100_000, 9600
x = np.memmap(os.path.join(os.environ.get('SATLINK_REC_DIR', 'data/recordings'), 'tmicrosat2_chan100k.cf32'), dtype=np.complex64, mode='r')
bursts = np.load('bursts.npy')                               # from Lab 10
bursts = bursts[(bursts[:, 1] - bursts[:, 0]) < 0.2]  # the ordinary beacon bursts

def carrier_x2(seg):
    n = 1 << 18
    X2 = np.abs(np.fft.fft(seg**2, n))**2
    df = fs / n; h = int(round(rs/2/df))
    k = np.arange(int(-40000/df), int(40000/df))
    return k[np.sqrt(X2[(k-h) % n] * X2[(k+h) % n]).argmax()] * df / 2

def discriminator(seg, bw=7000):
    y = seg * np.exp(-2j*np.pi*carrier_x2(seg)*np.arange(len(seg))/fs)
    Y = np.fft.fft(y); Y[np.abs(np.fft.fftfreq(len(y), 1/fs)) > bw] = 0
    y = np.fft.ifft(Y)
    return np.angle(y[1:] * np.conj(y[:-1])) * fs / (2*np.pi)   # Hz

nfft = 1 << 20
fr = np.fft.rfftfreq(nfft, 1/fs)
def rate_spectrum(seg):
    e = discriminator(seg)**2
    P = np.abs(np.fft.rfft((e - e.mean()) * np.hanning(len(e)), nfft))**2
    return P / np.median(P[(fr > 600) & (fr < 14000)])

segs = [np.asarray(x[int(a*fs):int(b*fs)], complex) for a, b in bursts]
one = segs[np.argmin(abs(bursts[:, 0] - 103.85))]
P1 = rate_spectrum(one)
Pall = np.mean([rate_spectrum(s) for s in segs], axis=0)
m = (fr > 9000) & (fr < 10200)
for name, P in [('one burst', P1), ('%d bursts' % len(segs), Pall)]:
    print('%s: line at %.1f Hz, %.1f dB above the median'
          % (name, fr[m][P[m].argmax()], 10*np.log10(P[m].max())))

def rrc(beta, sps, span=8):
    t = np.arange(-span*sps, span*sps + 1) / sps
    with np.errstate(divide='ignore', invalid='ignore'):
        h = ((np.sin(np.pi*t*(1-beta)) + 4*beta*t*np.cos(np.pi*t*(1+beta)))
             / (np.pi*t*(1 - (4*beta*t)**2)))
    h[t == 0] = 1 - beta + 4*beta/np.pi
    edge = np.isclose(np.abs(t), 1/(4*beta))
    h[edge] = beta/np.sqrt(2) * ((1 + 2/np.pi)*np.sin(np.pi/(4*beta))
                                 + (1 - 2/np.pi)*np.cos(np.pi/(4*beta)))
    return h / np.sqrt(np.sum(h**2))

def cubic(y, n, mu):                                         # value at n + mu
    ym1, y0, y1, y2 = y[n-1], y[n], y[n+1], y[n+2]
    c1 = y1 - ym1/3 - y0/2 - y2/6; c2 = (ym1 + y1)/2 - y0
    c3 = (y2 - ym1)/6 + (y0 - y1)/2
    return ((c3*mu + c2)*mu + c1)*mu + y0

def gardner(y, sps, bnt=0.01, zeta=0.7071):
    th = bnt / (zeta + 1/(4*zeta))
    k1 = 4*zeta*th / (1 + 2*zeta*th + th*th); k2 = 4*th*th / (1 + 2*zeta*th + th*th)
    power = np.mean(y**2); pos, integ, prev, out = 2.0 + sps, 0.0, None, []
    while pos < len(y) - 3:
        cur = cubic(y, int(pos), pos % 1)
        mid = cubic(y, int(pos - sps/2), (pos - sps/2) % 1)
        e = 0.0 if prev is None else (prev - cur) * mid / power
        integ += k2 * e
        out.append(cur); prev = cur
        pos += sps + k1*e + integ
    return np.array(out)

rng = np.random.default_rng(3)
sps, a = 4, rng.choice([-1.0, 1.0], 3000)
up = np.zeros(len(a)*sps); up[::sps] = a
tx = np.convolve(up, rrc(0.35, sps), 'same')
# start 0.37 symbol off
tx = np.interp(np.arange(len(tx) - 8) + 0.37*sps, np.arange(len(tx)), tx)
rx = np.convolve(tx + np.sqrt(1/(2*10**(10/10))) * rng.standard_normal(len(tx)),
                 rrc(0.35, sps), 'same')
v = gardner(rx, sps)
print('simulation: |strobe| mean/sd after symbol 300 = %.1f'
      % (np.mean(abs(v[300:])) / np.std(abs(v[300:]))))

d = discriminator(one, bw=5000)
d = np.convolve(d - np.median(d), np.ones(6)/6, 'same')  # post-detection smoothing
v = gardner(d, fs/rs, bnt=0.005)
b = (v > 0).astype(np.uint8)

def descramble_nrzi(b):
    s = b.copy(); s[17:] = b[17:] ^ b[5:-12] ^ b[:-17]; s[:17] = 0
    return np.r_[1, (s[1:] == s[:-1]).astype(np.uint8)]

w = np.lib.stride_tricks.sliding_window_view(descramble_nrzi(b), 8)
flags = np.flatnonzero((w == [0, 1, 1, 1, 1, 1, 1, 0]).all(axis=1))
print('%d symbols; flags at bits %s' % (len(v), flags[:10]))
w = np.lib.stride_tricks.sliding_window_view(descramble_nrzi(1 - b), 8)
print('with every bit inverted, flags at %s'
      % np.flatnonzero((w == [0, 1, 1, 1, 1, 1, 1, 0]).all(axis=1))[:10])

def costas(r, phi, bnt=0.02, zeta=0.7071):
    th = bnt / (zeta + 1/(4*zeta))
    k1 = 4*zeta*th / (1 + 2*zeta*th + th*th); k2 = 4*th*th / (1 + 2*zeta*th + th*th)
    integ = 0.0
    for rn in r:
        y = rn * np.exp(-1j*phi)
        e = np.sign(y.real) * y.imag  # decision-directed BPSK detector
        integ += k2*e; phi += k1*e + integ
    return phi

a = rng.choice([-1.0, 1.0], 400); theta = 0.7          # true carrier phase, rad
r = a*np.exp(1j*theta) + np.sqrt(1/10**(8/10)) * (
    rng.standard_normal(400) + 1j*rng.standard_normal(400)) / np.sqrt(2)
starts = np.linspace(-np.pi, np.pi, 181)
final = np.array([np.angle(np.exp(1j*(costas(r, s0) - theta))) for s0 in starts])
flipped = np.abs(final) > np.pi/2
print('locked at 0 deg from %d starts, at 180 deg from %d'
      % ((~flipped).sum(), flipped.sum()))
