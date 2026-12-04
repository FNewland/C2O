#!/usr/bin/env python3
"""S8 Chapter 4: baseband waveforms, envelopes and occupied bandwidth.

An independent numpy modulator (no simulator code) generating complex baseband
for: unfiltered (NRZ) BPSK, SRRC BPSK, SRRC QPSK, SRRC OQPSK (alpha = 0.35 from
rfsim.yaml), and GMSK (BT 0.5, h = 0.5). For each it computes:

  * the 99 % power bandwidth (normalised to the symbol or bit rate) from a
    Welch PSD,
  * the peak-to-average power ratio (PAPR, 99.99th percentile) and the minimum
    of the normalised envelope,
  * the occupied bandwidth of the three EOSAT-1 rungs by both definitions,
  * PCM/PM residual-carrier power split for several modulation indices.

Checks: SRRC 99 % bandwidth against the closed-form raised-cosine integral
(ch02_frequency_plan.bw_fraction); NRZ BPSK 99 % bandwidth against the sinc^2
integral; GMSK constant envelope (PAPR = 0 dB).

Run: python3 analysis/ch04_occupied_bw.py [--json f] [--psd out.npz]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from scipy import signal, special

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("fp", HERE.parent / "ch02_frequency_plan.py")
fp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fp)

SPS = 16
ALPHA = 0.35
SPAN = 16


def srrc(alpha=ALPHA, sps=SPS, span=SPAN):
    t = np.arange(-span * sps / 2, span * sps / 2 + 1) / sps
    h = np.zeros_like(t)
    for i, ti in enumerate(t):
        if abs(ti) < 1e-12:
            h[i] = 1 - alpha + 4 * alpha / math.pi
        elif abs(abs(ti) - 1 / (4 * alpha)) < 1e-9:
            h[i] = alpha / math.sqrt(2) * ((1 + 2 / math.pi) * math.sin(math.pi / (4 * alpha))
                                           + (1 - 2 / math.pi) * math.cos(math.pi / (4 * alpha)))
        else:
            h[i] = (math.sin(math.pi * ti * (1 - alpha)) + 4 * alpha * ti * math.cos(math.pi * ti * (1 + alpha))) \
                / (math.pi * ti * (1 - (4 * alpha * ti) ** 2))
    return h / math.sqrt(np.sum(h ** 2))


def upsample(sym, sps=SPS):
    x = np.zeros(len(sym) * sps, dtype=complex)
    x[::sps] = sym
    return x


def waveform(kind, nsym=40000, seed=3):
    rng = np.random.default_rng(seed)
    if kind == "bpsk_nrz":
        b = rng.integers(0, 2, nsym) * 2 - 1
        return np.repeat(b.astype(complex), SPS)
    if kind == "bpsk":
        b = rng.integers(0, 2, nsym) * 2 - 1
        return np.convolve(upsample(b.astype(complex)), srrc(), mode="same")
    if kind in ("qpsk", "oqpsk"):
        i = rng.integers(0, 2, nsym) * 2 - 1
        q = rng.integers(0, 2, nsym) * 2 - 1
        h = srrc()
        xi = np.convolve(upsample(i.astype(float)), h, mode="same")
        xq = np.convolve(upsample(q.astype(float)), h, mode="same")
        if kind == "oqpsk":
            xq = np.roll(xq, SPS // 2)
        return (xi + 1j * xq) / math.sqrt(2)
    if kind == "gmsk":
        bt = 0.5
        b = rng.integers(0, 2, nsym) * 2 - 1
        t = np.arange(-2 * SPS, 2 * SPS + 1) / SPS
        sig = math.sqrt(math.log(2)) / (2 * math.pi * bt)
        g = np.exp(-t ** 2 / (2 * sig ** 2))
        g = g / g.sum()
        f = np.convolve(np.repeat(b.astype(float), SPS), g, mode="same")
        phase = math.pi * 0.5 * np.cumsum(f) / SPS
        return np.exp(1j * phase)
    raise ValueError(kind)


def psd(x):
    f, p = signal.welch(x, fs=SPS, nperseg=4096, return_onesided=False, scaling="density", detrend=False)
    o = np.argsort(f)
    return f[o], p[o]


def bw99(f, p, frac=0.99):
    c = np.cumsum(p) / np.sum(p)
    lo = f[np.searchsorted(c, (1 - frac) / 2)]
    hi = f[np.searchsorted(c, 1 - (1 - frac) / 2)]
    return hi - lo


def envelope_stats(x, kind):
    core = x[SPAN * SPS: -SPAN * SPS]
    pw = np.abs(core) ** 2
    papr = 10 * np.log10(np.percentile(pw, 99.99) / pw.mean())
    env = np.abs(core) / math.sqrt(pw.mean())
    return float(papr), float(env.min()), float(np.percentile(env, 0.1))


def main(psd_out=None):
    out = {"alpha": ALPHA, "sps": SPS}
    spectra = {}
    for k in ("bpsk_nrz", "bpsk", "qpsk", "oqpsk", "gmsk"):
        x = waveform(k)
        f, p = psd(x)
        spectra[k] = (f, p)
        papr, emin, e01 = envelope_stats(x, k)
        out[k] = {"bw99_per_symbol_rate": float(bw99(f, p)), "papr_9999_db": papr,
                  "env_min": emin, "env_p0p1": e01}
    # closed-form checks
    out["check_rc_closed_form_bw99"] = float(fp.bw_fraction(1.0, ALPHA))
    ff = np.linspace(0, 200, 2_000_001)
    s2 = np.sinc(ff) ** 2
    c = np.cumsum(s2) / (np.sum(s2) + 0.0)
    # integral of sinc^2 over all f is 1 (unit symbol rate); half is 0.5
    cum = np.cumsum(s2) * (ff[1] - ff[0])
    out["check_nrz_closed_form_bw99"] = float(2 * ff[np.searchsorted(cum, 0.495)])
    # the Welch estimate of NRZ is capped by the +/-8 Rs simulation bandwidth; use the closed form
    out["bpsk_nrz"]["bw99_welch_capped_by_fs"] = out["bpsk_nrz"]["bw99_per_symbol_rate"]
    out["bpsk_nrz"]["bw99_per_symbol_rate"] = out["check_nrz_closed_form_bw99"]
    # EOSAT-1 rungs
    rungs = {"SAFE": (1000, 2, 1), "LOW": (16000, 2, 1), "HIGH": (128000, 1, 2)}
    rr = {}
    for name, (bps, conv, bits) in rungs.items():
        rs = bps * 255 / 223 * 1115 / 1107 * conv / bits
        mod = "bpsk" if bits == 1 else "qpsk"
        rr[name] = {"coded_symbol_rate_sps": rs,
                    "occupied_1plusalpha_khz": rs * (1 + ALPHA) / 1e3,
                    "bw99_khz": rs * out[mod]["bw99_per_symbol_rate"] / 1e3,
                    "high_as_bpsk_occupied_khz": (rs * 2 * (1 + ALPHA) / 1e3) if name == "HIGH" else None,
                    "high_as_gmsk_bw99_khz": (rs * 2 * out["gmsk"]["bw99_per_symbol_rate"] / 1e3) if name == "HIGH" else None,
                    "bandwidth_ratio_occupied_to_info": rs * (1 + ALPHA) / bps}
    out["rungs"] = rr
    # PCM/PM residual carrier (NRZ data directly on carrier): Pc = cos^2 b, Pd = sin^2 b
    out["pcm_pm"] = {f"{b:.1f}": {"carrier_frac_db": 20 * math.log10(math.cos(b)),
                                  "data_frac_db": 20 * math.log10(math.sin(b))}
                     for b in (0.8, 1.0, 1.1, 1.2, 1.3)}
    # BER: BPSK and QPSK share Eb/N0 for 1e-5; GMSK coherent ~ BPSK with small loss
    out["ebn0_1e5_bpsk_db"] = float(10 * np.log10(special.erfcinv(2e-5) ** 2))
    if psd_out:
        np.savez(psd_out, **{f"{k}_f": v[0] for k, v in spectra.items()},
                 **{f"{k}_p": v[1] for k, v in spectra.items()})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--psd")
    a = ap.parse_args()
    r = main(a.psd)
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
