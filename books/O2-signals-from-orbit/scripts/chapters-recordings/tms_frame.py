"""Worked example 15.3 / Lab 14 chain on the burst at t = 102.33 s: soft values at a given timing offset,
then G3RUH descramble, NRZI decode, flag search, destuff, CRC-16 (X.25)."""
import numpy as np
from scipy import signal
from sfo_data import rec
fs, Rs = 100e3, 9600.0
sps = fs / Rs


def disc():
    x, _ = rec("tms")
    t0 = 102.3344
    z = np.asarray(x[int(t0 * fs):int((t0 + 0.172) * fs)]).astype(complex)
    N = 1 << 20
    Y = np.abs(np.fft.fft(z ** 2, N)) ** 2
    f = np.fft.fftfreq(N, 1 / fs)
    k = int(round(Rs / (fs / N)))
    m = np.flatnonzero(np.abs(f) < 15000); m = m[np.argsort(f[m])]
    j = int(np.argmax(Y[m][:-k] * Y[m][k:]))
    fc = (f[m][j] + f[m][j + k]) / 4
    zz = z * np.exp(-2j * np.pi * fc * np.arange(len(z)) / fs)
    zz = signal.lfilter(signal.firwin(81, 7000, fs=fs), 1, zz)
    fq = np.angle(zz[1:] * np.conj(zz[:-1])) * fs / (2 * np.pi)
    return np.convolve(fq, np.ones(round(sps)) / round(sps), "same"), fc


def soft_at(fi, offset):
    n = int(len(fi) / sps)
    pos = offset + np.arange(n) * sps
    pos = pos[pos <= len(fi) - 1]
    return np.interp(pos, np.arange(len(fi)), fi)


def chain(hard):
    h = np.r_[np.zeros(17, np.uint8), hard]
    d = h[17:] ^ h[5:-12] ^ h[:-17]
    nr = 1 ^ (d ^ np.r_[0, d[:-1]])
    w = np.lib.stride_tricks.sliding_window_view(nr, 8)
    fl = np.flatnonzero((w == [0, 1, 1, 1, 1, 1, 1, 0]).all(1))
    return d, nr, fl


def crc16_x25(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0x8408 if crc & 1 else crc >> 1
    return crc ^ 0xFFFF


def destuff(bits):
    out, ones, nstuff = [], 0, 0
    for v in bits:
        if ones == 5:
            ones = 0
            if v:
                return None, nstuff
            nstuff += 1
            continue
        out.append(int(v)); ones = ones + 1 if v else 0
    return np.array(out, np.uint8), nstuff
