#!/usr/bin/env python3
"""P2 Chapter 14 -- WE14.3: packet-error rate of the EOSAT-1/AIS demodulator against input C/N,
from synthesised AIS bursts with Doppler, oscillator offset and IQ imbalance.

Signal (ITU-M1371 physical layer as summarised in Chapter 6): 9600 bit/s GMSK, BT = 0.4,
modulation index 0.5, NRZI coding, HDLC framing: 24-bit training sequence (0101...), start
flag 0x7E, 168 data bits, 16-bit FCS (CRC-16/X-25), end flag. Bit stuffing is omitted (it
changes the burst length by a few bits and nothing else that matters here).

Receivers
  coherent  the same frames sent as MSK (BT -> infinity) with genie carrier phase and
            frequency, I/Q half-sine correlators over 2T: the reference curve of an ideal
            coherent receiver without Gaussian ISI;
  diff_clean GMSK BT 0.4, 1-bit differential detector, no impairments (known frequency);
  diff      1-bit differential detector after a Gaussian pre-detection filter, with the
            frequency offset estimated from the known training sequence and start flag
            (data-aided, phase-slope fit) and removed; this is the realistic payload case.
Impairments (Chapter 2 and 4 values): Doppler uniform in +-3.81 kHz with a 56.5 Hz/s rate,
ship oscillator +-324 Hz (2 ppm), receiver IQ imbalance 0.2 dB / 1 deg.
Noise: complex AWGN with C/N defined in the 25 kHz channel (E3); Eb/N0 = C/N + 10 log(B/Rb).

Checks: (1) CRC-16/X-25 of "123456789" = 0x906E (published check value of the algorithm);
(2) MSK limiting case (BT -> infinity) through the coherent receiver: decision error rate
against Q(sqrt(2 Eb/N0)); (3) PER from measured bit error rate, 1-(1-Pb)^n, against the
measured PER.
Run: python3 analysis/ch14_per_curve.py  -> stdout + ch14_per_curve.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.special import erfc

HERE = Path(__file__).resolve().parent
RB = 9600.0
SPS = 8
FS = RB * SPS
BCH = 25e3
BT = 0.4
RNG = np.random.default_rng(20261201)
FD_MAX = 3810.0           # NUMBERS H3
FD_RATE = 56.5            # NUMBERS_ch02 Doppler rate at TCA, Hz/s
F_OSC = 324.0             # NUMBERS_ch04 TCXO 2 ppm at 162 MHz
IQ_G_DB, IQ_PH_DEG = 0.2, 1.0


def crc16_x25(bits: np.ndarray) -> np.ndarray:
    """CRC-16/X-25 (HDLC FCS) over a bit array, LSB-first bit order; returns 16 FCS bits."""
    crc = 0xFFFF
    for b in bits:
        x = (crc ^ int(b)) & 1
        crc >>= 1
        if x:
            crc ^= 0x8408
    crc ^= 0xFFFF
    return np.array([(crc >> i) & 1 for i in range(16)], dtype=np.int8)


def bytes_to_bits_lsb(bs: bytes) -> np.ndarray:
    return np.array([(c >> i) & 1 for c in bs for i in range(8)], dtype=np.int8)


def bits_to_int_lsb(bits) -> int:
    return sum(int(b) << i for i, b in enumerate(bits))


CHECK_CRC = bits_to_int_lsb(crc16_x25(bytes_to_bits_lsb(b"123456789")))

TRAIN = np.array([0, 1] * 12, dtype=np.int8)
FLAG = np.array([0, 1, 1, 1, 1, 1, 1, 0], dtype=np.int8)
N_DATA = 168
PAD = 8


def make_frames(n: int):
    data = RNG.integers(0, 2, size=(n, N_DATA), dtype=np.int8)
    fcs = np.array([crc16_x25(d) for d in data])
    pre = np.concatenate([TRAIN, FLAG])
    frames = np.concatenate([np.tile(pre, (n, 1)), data, fcs, np.tile(FLAG, (n, 1))], axis=1)
    pad_a = RNG.integers(0, 2, size=(n, PAD), dtype=np.int8)
    pad_b = RNG.integers(0, 2, size=(n, PAD), dtype=np.int8)
    return np.concatenate([pad_a, frames, pad_b], axis=1), data, fcs


def nrzi(bits: np.ndarray) -> np.ndarray:
    """NRZI as in AIS/HDLC: a 0 toggles the level, a 1 keeps it. Returns +-1 levels."""
    toggles = (bits == 0).astype(np.int64)
    lev = np.cumsum(toggles, axis=1) % 2
    return 1 - 2 * lev


def freq_pulse(bt: float | None):
    """Rectangular pulse of one bit convolved with a Gaussian of bandwidth-time product bt."""
    if bt is None:
        return np.ones(SPS) / SPS
    tt = np.arange(-2 * SPS, 2 * SPS + SPS) / SPS            # in bit periods
    b = bt
    h = np.sqrt(2 * np.pi / np.log(2)) * b * np.exp(-2 * np.pi ** 2 * b ** 2 * (tt - 0.5) ** 2 / np.log(2))
    g = np.convolve(h, np.ones(SPS), mode="same") / SPS
    return g / g.sum()


def modulate(levels: np.ndarray, bt: float | None) -> np.ndarray:
    """Complex-envelope GMSK (or MSK for bt=None). Phase at sample index (k+1)*SPS-1 is the
    phase at the end of bit k for both pulse shapes."""
    n, nb = levels.shape
    up = np.zeros((n, nb * SPS))
    up[:, ::SPS] = levels
    g = freq_pulse(bt)
    f = np.array([np.convolve(u, g, mode="full")[: nb * SPS + 4 * SPS] for u in up])
    shift = 0 if bt is None else 2 * SPS + 1
    f = f[:, shift: shift + nb * SPS]
    phase = np.pi * 0.5 * np.cumsum(f, axis=1)                 # h = 0.5 -> +-pi/2 per bit
    return np.exp(1j * phase)


def add_noise(s: np.ndarray, cn_db: float) -> np.ndarray:
    sigma2 = FS / (BCH * 10 ** (cn_db / 10))
    w = (RNG.standard_normal(s.shape) + 1j * RNG.standard_normal(s.shape)) * math.sqrt(sigma2 / 2)
    return s + w


def impair(s: np.ndarray):
    n, L = s.shape
    t = np.arange(L) / FS
    f0 = RNG.uniform(-FD_MAX, FD_MAX, n) + RNG.uniform(-F_OSC, F_OSC, n)
    ph0 = RNG.uniform(0, 2 * np.pi, n)
    ph = 2 * np.pi * (f0[:, None] * t + 0.5 * FD_RATE * t ** 2) + ph0[:, None]
    r = s * np.exp(1j * ph)
    g = 10 ** (IQ_G_DB / 20); e = math.radians(IQ_PH_DEG)
    r = r.real * g + 1j * (r.imag * math.cos(e) + r.real * math.sin(e))
    return r, f0


# ------------------------------------------------------------------ coherent MSK-type receiver
def boundary(k):
    return (k + 1) * SPS - 1


_II = np.arange(-SPS + 1, SPS)
_W = np.cos(np.pi * (_II / SPS) / 2)


def coherent_stats(r: np.ndarray, nb: int) -> np.ndarray:
    """Half-sine-weighted correlations over 2T centred on each bit boundary k = 0..nb-2
    (complex; the real or the imaginary part carries the phase state, alternately)."""
    idx = boundary(np.arange(nb - 1))[:, None] + _II[None, :]
    idx = np.clip(idx, 0, r.shape[1] - 1)
    return (r[:, idx] * _W[None, None, :]).sum(axis=2)


def genie_sync(s_clean: np.ndarray, nb: int):
    """Genie carrier reference from the noiseless burst: the constant phase offset (mod pi/2)
    and, per boundary, which axis carries the phase state."""
    z = s_clean[:, boundary(np.arange(nb - 1))]           # noiseless phase states at the boundaries
    off = np.angle((z ** 4).sum(axis=1)) / 4
    zr = z * np.exp(-1j * off)[:, None]
    parity = np.abs(zr.real) > np.abs(zr.imag)
    return off, parity


def coherent_decisions(r: np.ndarray, nb: int, off: np.ndarray, parity: np.ndarray) -> np.ndarray:
    z = coherent_stats(r * np.exp(-1j * off)[:, None], nb)
    return np.sign(np.where(parity, z.real, z.imag))


def coherent_levels(d: np.ndarray, parity: np.ndarray) -> np.ndarray:
    """Level of bit k from phase states at boundaries k-1 and k: real->imag is +d d, imag->real -d d."""
    sgn = np.where(parity[:, :-1], 1.0, -1.0)
    return d[:, 1:] * d[:, :-1] * sgn


def data_from_levels(a: np.ndarray) -> np.ndarray:
    """Inverse NRZI: bit = 1 if the level is unchanged from the previous bit."""
    return (a[:, 1:] == a[:, :-1]).astype(np.int8)


# ------------------------------------------------------------------ differential detector
def gauss_lpf(bt_rx: float):
    tt = np.arange(-2 * SPS, 2 * SPS + 1) / SPS
    h = np.exp(-2 * np.pi ** 2 * bt_rx ** 2 * tt ** 2 / np.log(2))
    return h / h.sum()


BT_RX = 0.5
H_RX = gauss_lpf(BT_RX)


def diff_detect(r: np.ndarray, nb: int, levels_known_pre: np.ndarray, est_freq: bool = True):
    """Data-aided frequency estimate on training + start flag, derotate, Gaussian filter,
    1-bit differential detection between bit boundaries. Returns level decisions for bits
    1..nb-1 (+-1) and the frequency estimate."""
    n, L = r.shape
    t = np.arange(L) / FS
    f_hat = np.zeros(n)
    if est_freq:
        npre = (PAD + 32) * SPS
        ref = modulate(levels_known_pre, BT)[:, :npre]
        z = (r[:, :npre] * np.conj(ref))[:, PAD * SPS:]
        ac = (z[:, SPS:] * np.conj(z[:, :-SPS])).sum(axis=1)   # lag of one bit: unambiguous to +-RB/2
        f_hat = np.angle(ac) / (2 * np.pi * SPS / FS)
        r = r * np.exp(-1j * 2 * np.pi * f_hat[:, None] * t)
    y = np.array([np.convolve(row, H_RX, mode="same") for row in r])
    ys = y[:, boundary(np.arange(nb))]
    a = np.sign((ys[:, 1:] * np.conj(ys[:, :-1])).imag)
    return a, f_hat


def run(cn_list, n_pkts=2000, bt=BT):
    frames, data, fcs = make_frames(n_pkts)
    nb = frames.shape[1]
    lev = nrzi(frames)
    s = modulate(lev, bt)
    s_msk = modulate(lev, None)                               # reference: same frames as MSK
    off, parity = genie_sync(s_msk, nb)
    dref = coherent_decisions(s_msk, nb, off, parity)         # noiseless phase-state decisions
    res = {}
    for cn in cn_list:
        rc = add_noise(s_msk, cn)
        dc = coherent_decisions(rc, nb, off, parity)
        sym_err = float(np.mean(dc != dref))
        lev_c = coherent_levels(dc, parity)                   # levels of bits 1..nb-2
        dat_c = data_from_levels(lev_c)                       # data bits 2..nb-2
        ok_c = _frame_ok(dat_c, frames, offset=2)
        ber_c = _ber(dat_c, frames, offset=2)
        lev_0, _ = diff_detect(add_noise(s, cn), nb, lev[:, : PAD + 32], est_freq=False)
        dat_0 = data_from_levels(lev_0)
        ok_0 = _frame_ok(dat_0, frames, offset=2)
        ri, f0 = impair(s)
        ri = add_noise(ri, cn)
        lev_d, f_hat = diff_detect(ri, nb, lev[:, : PAD + 32])  # levels of bits 1..nb-1
        dat_d = data_from_levels(lev_d)                       # data bits 2..nb-1
        ok_d = _frame_ok(dat_d, frames, offset=2)
        ber_d = _ber(dat_d, frames, offset=2)
        ebn0 = cn + 10 * math.log10(BCH / RB)
        res[cn] = dict(ebn0_db=ebn0, per_coh=float(1 - ok_c.mean()), per_diff=float(1 - ok_d.mean()),
                       per_diff_clean=float(1 - ok_0.mean()),
                       ber_coh=ber_c, ber_diff=ber_d, sym_err_coh=sym_err,
                       f_err_rms_hz=float(np.sqrt(np.mean((f_hat - f0) ** 2))))
    return res


def _ber(dat_hat, frames, offset):
    a = PAD + 32 - offset
    return float(np.mean(dat_hat[:, a: a + N_DATA + 16] != frames[:, PAD + 32: PAD + 32 + N_DATA + 16]))


def _frame_ok(dat_hat, frames, offset):
    """CRC check of the 168 data bits + 16 FCS bits recovered from dat_hat (which starts at
    frame bit index `offset`)."""
    a = PAD + 32 - offset
    blk = dat_hat[:, a: a + N_DATA + 16]
    ok = np.zeros(blk.shape[0], dtype=bool)
    for i, row in enumerate(blk):
        ok[i] = np.array_equal(crc16_x25(row[:N_DATA]), row[N_DATA:])
    return ok


def qfun(x):
    return 0.5 * erfc(x / math.sqrt(2))


if __name__ == "__main__":
    R = {"check_crc16_x25_123456789": hex(CHECK_CRC), "check_crc_expected": "0x906e"}
    # MSK limiting case through the coherent receiver
    msk = {}
    frames, _, _ = make_frames(3000)
    lev = nrzi(frames); nb = frames.shape[1]
    s = modulate(lev, None)
    off, parity = genie_sync(s, nb)
    dref = coherent_decisions(s, nb, off, parity)
    for ebn0 in (2.0, 4.0, 6.0, 8.0):
        cn = ebn0 - 10 * math.log10(BCH / RB)
        d = coherent_decisions(add_noise(s, cn), nb, off, parity)
        msk[ebn0] = dict(sim=float(np.mean(d != dref)), theory=float(qfun(math.sqrt(2 * 10 ** (ebn0 / 10)))))
    R["msk_check"] = msk
    cns = [float(x) for x in np.arange(0.0, 16.5, 1.0)]
    res = run(cns, n_pkts=1500)
    R["per"] = {f"{k:.1f}": v for k, v in res.items()}
    # interpolate C/N for PER 20 % and 10 % and 1 %
    def cn_at(key, target):
        xs = np.array(cns); ys = np.array([res[c][key] for c in cns])
        for i in range(len(xs) - 1):
            if ys[i] >= target > ys[i + 1]:
                f = (math.log10(ys[i]) - math.log10(target)) / (math.log10(ys[i]) - math.log10(max(ys[i + 1], 1e-6)))
                return float(xs[i] + f * (xs[i + 1] - xs[i]))
        return float("nan")
    for key in ("per_coh", "per_diff_clean", "per_diff"):
        for tgt in (0.2, 0.1, 0.01):
            R[f"cn_for_{key}_{int(tgt*100)}pct_db"] = cn_at(key, tgt)
    R["ebn0_minus_cn_db"] = 10 * math.log10(BCH / RB)
    R["assumed_required_cn_db_A3"] = 10.0
    R["margin_change_vs_A3_diff_db"] = 10.0 - R["cn_for_per_diff_20pct_db"]
    R["H1_horizon_cn_db"] = 19.3
    R["ch04_horizon_cn_with_lpf_db"] = 18.6
    R["horizon_margin_diff_20pct_db"] = 18.6 - R["cn_for_per_diff_20pct_db"]
    # PER from BER (independent errors) at the 20 % point
    nbits = N_DATA + 16
    k20 = min(res, key=lambda c: abs(res[c]["per_diff"] - 0.2))
    R["check_per_from_ber_at"] = k20
    R["check_per_from_ber"] = 1 - (1 - res[k20]["ber_diff"]) ** nbits
    R["check_per_measured"] = res[k20]["per_diff"]
    # errors of a differential detector followed by NRZI decoding come in adjacent pairs, so
    # the number of independent error events per frame is about half the bit errors
    R["check_per_from_ber_paired"] = 1 - (1 - 0.5 * res[k20]["ber_diff"]) ** nbits
    R["n_pkts_per_point"] = 1500
    R["bt_rx"] = BT_RX
    (HERE / "ch14_per_curve.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    print(json.dumps(R, indent=1))
