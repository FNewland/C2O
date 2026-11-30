"""Lab 3, step 6: crude demodulation of the burst at 42.92 s and the sliding match against the 82-byte frame."""
import numpy as np
from sfo_data import rec
from carrier_pipeline import carrier_x2
fs, rs = 100_000, 9600
FRAME = bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4064e103f0b3110133f60501510001215c3e3e2222000000000000000000000000"
                      "00000f0f0f00000201018f3d65570d0a6400032c00000000000000000000000000000000983f")
FLAG = [0, 1, 1, 1, 1, 1, 1, 0]


def stuffed_bits(b):
    bits, ones, n = [], 0, 0
    for byte in b:
        for k in range(8):
            v = (byte >> k) & 1
            bits.append(v); ones = ones + 1 if v else 0
            if ones == 5:
                bits.append(0); ones = 0; n += 1
    return bits, n


def pattern():
    bits, n = stuffed_bits(FRAME)
    return np.array(FLAG + bits + FLAG, np.uint8), n


def demod(t0=42.86, dur=0.2, lp=5000, smooth=None, phases=10):
    x, _ = rec("tms")
    seg = np.asarray(x[int(t0 * fs):int((t0 + dur) * fs)]).astype(complex)
    fc = carrier_x2(seg)
    y = seg * np.exp(-2j * np.pi * fc * np.arange(len(seg)) / fs)
    Y = np.fft.fft(y); Y[np.abs(np.fft.fftfreq(len(y), 1 / fs)) > lp] = 0
    y = np.fft.ifft(Y)
    d = np.angle(y[1:] * np.conj(y[:-1])) * fs / (2 * np.pi)
    sps = fs / rs
    best = None
    for p in np.arange(phases) * sps / phases:
        n = int((len(d) - p) / sps) - 1
        edges = p + np.arange(n + 1) * sps
        cs = np.r_[0, np.cumsum(d)]
        v = (np.interp(edges[1:], np.arange(len(cs)), cs) - np.interp(edges[:-1], np.arange(len(cs)), cs)) / sps
        if best is None or np.mean(np.abs(v - np.median(v))) > best[0]:
            best = (np.mean(np.abs(v - np.median(v))), p, v)
    return best[1], best[2], d, fc


def descr_nrzi(hard):
    xx = hard[17:] ^ hard[5:-12] ^ hard[:-17]
    return (xx[1:] == xx[:-1]).astype(np.uint8)


def match(bits, pat):
    L = len(pat)
    sc = np.array([np.sum(bits[i:i + L] == pat) for i in range(len(bits) - L + 1)])
    return sc
